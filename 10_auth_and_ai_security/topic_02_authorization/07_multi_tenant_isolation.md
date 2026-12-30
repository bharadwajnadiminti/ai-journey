# 7: Separating customers

**[Topic 2: Authorisation: what may you do?](../README.md#topic-2-authorisation-what-may-you-do)** · **Sub-topic 7 of 12** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [6: Roles, attributes and scopes](06_rbac_abac_scopes.md) · **Next:** [8: Login and roles in FastAPI](08_fastapi_auth_project.md)

---

## Overview

When several companies use the same application, each one is a **tenant**. They share servers, database and code, but must never see each other's data. One forgotten `WHERE` is enough, and customer A reads the contracts of customer B. In this sub-topic, you build the separation in such a way that a forgotten `WHERE` doesn't matter.

**After this sub-topic you can**

- compare three ways of separating
- determine the tenant safely, and pass it on through the whole application
- set up row-level security in PostgreSQL
- also separate the vector search, caches, files and queues
- prove the separation with tests

**Why an AI Engineer needs it:** nearly every AI product for companies has several customers. A leak between customers is the incident that ends contracts. And in AI applications, there are more places for this than in ordinary ones: vectors, caches, memories, traces, training data.

## 1. Three ways

```mermaid
flowchart LR
    subgraph A["Shared tables"]
        T["rows with tenant_id"]
    end
    subgraph B["Own schema"]
        S1["schema acme"]
        S2["schema globex"]
    end
    subgraph C["Own database or account"]
        D1[("acme")]
        D2[("globex")]
    end
```

**How to read this diagram**

Two customers, Acme and Globex, use your application. The boxes show three ways to keep their data apart, from weak to strong.

1. **Shared tables:** all the rows are together, and a column says who each one belongs to. That's cheap and simple. But a single forgotten `WHERE tenant_id = ...` shows Acme the data of Globex.
2. **Own schema:** each customer has their own tables in the same database. It's harder to mix them up. With 1,000 customers, though, every change to the tables has to be made 1,000 times.
3. **Own database or own account:** complete separation. It's the most expensive, and large customers with strict rules often demand it.

Many companies combine them: the first for everybody, and the third for the few customers who pay for it.

| | Shared tables | Own schema | Own database |
|---|---|---|---|
| Separation | By conditions | By namespace | By the system |
| Costs per customer | Almost nothing | Small | High |
| Change to a table | Once | Once per customer | Once per customer |
| Fits | Up to many thousand customers | Dozens | Few, large, with strict demands |

Most begin with shared tables, and offer an own database for large customers with special demands. Plan for this from the beginning: if the code asks one function "which database belongs to this tenant?", the change is simple later.

## 2. The tenant comes from the login

Never from the address, a field in the request or a header that the browser sends:

```python
from contextvars import ContextVar

tenant: ContextVar[str | None] = ContextVar("tenant", default=None)

def current_tenant() -> str:
    t = tenant.get()
    if t is None:
        raise RuntimeError("no tenant set, so nothing may be read")
    return t

def handle_request(claims: dict, path_tenant: str) -> str:
    if claims["tenant"] != path_tenant:
        return "404 not found"
    token = tenant.set(claims["tenant"])
    try:
        return f"data for {current_tenant()}"
    finally:
        tenant.reset(token)

print(handle_request({"sub": "u1", "tenant": "acme"}, "acme"), "|", handle_request({"sub": "u1", "tenant": "acme"}, "globex"))
try:
    current_tenant()
except RuntimeError as error:
    print(error)
```

```text
data for acme | 404 not found
no tenant set, so nothing may be read
```

A `ContextVar` belongs to exactly one request, also with `async`. A global variable would be a disaster: with two requests at the same time, one would overwrite the tenant of the other.

And the missing value leads to an **error** and not to "all data".

## 3. Row-level security: the database helps

The rule "always add `WHERE tenant_id = ...`" depends on nobody ever forgetting it. PostgreSQL can enforce it itself. With **row-level security** (RLS), you attach a rule to the table that applies to every query:

```sql
CREATE TABLE documents (
    id        bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    tenant_id text NOT NULL,
    title     text NOT NULL
);
ALTER TABLE documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE documents FORCE ROW LEVEL SECURITY;                  -- also for the owner of the table

CREATE POLICY tenant_only ON documents
  USING (tenant_id = current_setting('app.tenant', true))        -- which rows are visible
  WITH CHECK (tenant_id = current_setting('app.tenant', true));  -- which rows may be written

CREATE ROLE app_user LOGIN PASSWORD '...' NOBYPASSRLS;           -- the application logs in as this one
GRANT SELECT, INSERT, UPDATE, DELETE ON documents TO app_user;
```

Now in Python, with a real PostgreSQL. You need the database `bot` from [installing PostgreSQL](../../04_sql_and_data/topic_01_sql_queries/00_sql_from_zero.md#2-installing-postgresql), and your password in the variable `PGPASSWORD` ([how that works](../../04_sql_and_data/topic_02_postgres_for_applications/06_postgres_from_python.md#1-the-first-query)):

```python
import os
import psycopg
from contextlib import contextmanager

URL = os.environ.get("DATABASE_URL", "postgresql://postgres@localhost:5432/bot")
admin = psycopg.connect(URL, autocommit=True)
admin.execute("DROP TABLE IF EXISTS rls_documents")
admin.execute("DO $$ BEGIN CREATE ROLE rls_app NOLOGIN NOBYPASSRLS; EXCEPTION WHEN duplicate_object THEN NULL; END $$")
admin.execute("""
CREATE TABLE rls_documents (id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, tenant_id text NOT NULL, title text NOT NULL);
ALTER TABLE rls_documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE rls_documents FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_only ON rls_documents USING (tenant_id = current_setting('app.tenant', true))
                                           WITH CHECK (tenant_id = current_setting('app.tenant', true));
GRANT SELECT, INSERT, UPDATE, DELETE ON rls_documents TO rls_app;""")

@contextmanager
def tenant_connection(tenant_id: str | None):
    with psycopg.connect(URL) as conn, conn.transaction():
        conn.execute("SET LOCAL ROLE rls_app")
        if tenant_id is not None:
            conn.execute("SELECT set_config('app.tenant', %s, true)", (tenant_id,))    # true: only for this transaction
        yield conn

for t, title in (("acme", "Acme contract"), ("globex", "Globex contract")):
    with tenant_connection(t) as conn:
        conn.execute("INSERT INTO rls_documents (tenant_id, title) VALUES (%s, %s)", (t, title))

forgotten_where = "SELECT title FROM rls_documents"
for t in ("acme", "globex", None):
    with tenant_connection(t) as conn:
        print(t, conn.execute(forgotten_where).fetchall())
try:
    with tenant_connection("acme") as conn:
        conn.execute("INSERT INTO rls_documents (tenant_id, title) VALUES ('globex', 'foisted')")
except psycopg.errors.InsufficientPrivilege as error:
    print(str(error).splitlines()[0])
admin.execute("DROP TABLE rls_documents")
```

```text
acme [('Acme contract',)]
globex [('Globex contract',)]
None []
new row violates row-level security policy for table "rls_documents"
```

The query contained **no** `WHERE`, and everyone nevertheless only sees their own. Without a tenant, nothing comes at all. And nobody can write into the area of another.

Three traps that make RLS ineffective without an error message:

- **Superusers** and roles with `BYPASSRLS` ignore all rules. The application needs its own role.
- **The owner** of the table ignores them too, without `FORCE`.
- **Connection pools:** with `SET` instead of `SET LOCAL`, the tenant sticks to the connection, and the next request gets it. That's why `set_config(..., true)` within a transaction.

Write `WHERE tenant_id = ...` nevertheless. It helps the index, and it's the first of two layers.

Put `tenant_id` at the front of your indexes: `(tenant_id, created_at)`. Nearly every query filters by it.

```mermaid
flowchart LR
    A["SELECT * FROM documents<br/>the WHERE was forgotten"] --> B["PostgreSQL adds the rule:<br/>tenant_id = current tenant"] --> C["only rows of Acme"]
```

**How to read this diagram**

Somebody has written a query and forgotten the condition for the customer. Read from left to right why nothing bad happens.

1. **The query is `SELECT * FROM documents`,** so it asks for everything.
2. **PostgreSQL itself adds a rule:** only rows whose `tenant_id` is the current customer. This rule was set up once for the table.
3. **The result only contains rows of Acme.**

So the protection no longer depends on every developer thinking of it every time. It's in the place that all the queries have to pass through.

Two things have to be right for this: your program has to tell the database at the beginning of each request which customer it's working for. And it mustn't log in as the owner of the table, because the rule doesn't apply to the owner by default.

## 4. All the other places

| Place | How it's separated |
|---|---|
| Vector search | A filter by tenant in every query, or a collection or namespace of its own per tenant ([Vector databases](../../07_rag/topic_01_retrieval_basics/04_vector_databases.md)) |
| Cache | Tenant in the key: `acme:answer:3f9a` |
| Semantic cache | Tenant as a hard filter, not only similarity |
| Files | Prefix `acme/...`, and the rights check it |
| Queue | Tenant in the message, and the worker sets it before the work |
| Memory of the assistant | Tenant and user in the key |
| Logs and traces | Tenant as a field, contents protected |
| Test data and prompts | No examples from real customers |
| Fine-tuning | Never train a common model with data of individual customers without permission |

Keys for caches are never put together by hand, but always through one function that can't forget the tenant:

```python
import hashlib
import json

def cache_key(kind: str, **parts) -> str:
    t = current_tenant()                                       # raises an error if it's missing
    return f"{t}:{kind}:{hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()[:12]}"

tenant.set("acme"); a = cache_key("answer", question="How much leave?", groups=["everyone"])
tenant.set("globex"); b = cache_key("answer", question="How much leave?", groups=["everyone"])
print(a != b, a.split(":")[0], b.split(":")[0])                # True acme globex
```

For background jobs, there's no request and no login. So the tenant is in the message, and the worker sets it. If it's missing: error, and not "then for all".

## 5. The noisy neighbour

Separation doesn't only concern data. If Acme uploads 200,000 documents, Globex shouldn't wait for hours:

```python
from collections import deque

def fair_order(jobs: list[tuple[str, int]]) -> list[tuple[str, int]]:
    """One job per tenant in turn, instead of first come, first served."""
    queues: dict[str, deque] = {}
    for t, n in jobs:
        queues.setdefault(t, deque()).append((t, n))
    order, waiting = [], deque(queues.values())
    while waiting:
        q = waiting.popleft()
        order.append(q.popleft())
        if q:
            waiting.append(q)
    return order

jobs = [("acme", n) for n in range(5)] + [("globex", 0), ("initech", 0)]
print([f"{t}{n}" for t, n in fair_order(jobs)])
# ['acme0', 'globex0', 'initech0', 'acme1', 'acme2', 'acme3', 'acme4']
```

In addition, limits per tenant: requests per minute, tokens per day, jobs at the same time ([Caching with Redis](../../05_fastapi/topic_03_ai_api_patterns/10_redis_caching.md)). And the limit of your model provider applies to **all** your customers together. Reserve a part for each one, so that one alone can't use it up.

Record costs per tenant as well. Usually, there's one that uses half of everything and pays the smallest price.

## 6. Testing

The most valuable test in a multi-tenant system: two tenants, and one tries to get at everything of the other.

```python
class Api:
    """A tiny API with one mistake in it."""
    def __init__(self):
        self.docs = {1: ("acme", "plan"), 2: ("globex", "secret")}
    def get(self, t, i): return self.docs[i][1] if i in self.docs and self.docs[i][0] == t else None
    def search(self, t, q): return [title for owner, title in self.docs.values() if q in title and owner == t]
    def export(self, t): return [title for _, title in self.docs.values()]          # the filter was forgotten

def leaks(api: Api) -> list[str]:
    attempts = {"get": lambda: api.get("acme", 2), "search": lambda: api.search("acme", "s"), "export": lambda: api.export("acme")}
    return [name for name, attempt in attempts.items() if "secret" in str(attempt())]

print(leaks(Api()))                # ['export']
```

Write this test in such a way that it goes through **all** endpoints automatically. In FastAPI, `app.routes` gives you the list. A new endpoint without protection then makes the test fail, even if nobody has thought of it.

In production, two test tenants with canaries are helpful, exactly as in [Permissions, updates and deletion](../../07_rag/topic_03_production_rag/10_permission_aware_rag.md#7-testing).

## 7. When a customer leaves

Contract over, "please delete everything". With a tenant ID everywhere, this is one list and one job. Without it, it's a week. Plan for it at the beginning: where are data everywhere, how are they exported, how are they deleted, and how do you prove it?

## How an AI Engineer uses this

Your start-up has 12 customers in one database, all queries with `WHERE tenant_id`. The 13th is a bank and wants to know how you guarantee the separation. "We always think of it" isn't an answer they accept.

You need two weeks:

- **RLS** on all 23 tables, and a role of its own for the application. In doing so, you find two queries in which the filter was missing. One of them was the export.
- **One function** each for cache keys, file paths and vector searches, which demand the tenant.
- **A test** that goes through all 61 endpoints with two tenants, with every commit.
- **For the bank**, on request, its own database. Because the code asks a function for the connection, that's configuration.

In the questionnaire of the bank, instead of "we always think of it", there's now: "enforced by the database, tested automatically with every change, here's the report."

## Common mistakes

- The tenant from the address or from a header of the browser.
- The application logs in to the database as the owner or superuser. RLS then does nothing.
- `SET` instead of `SET LOCAL` with a connection pool.
- Vector search without a filter, "because the vectors are only numbers".
- A cache key without the tenant.
- Background jobs without a tenant.
- Tests with only one tenant.

## Interview questions with answers

**Question 1: How do you separate the data of several customers in one application?**

**Answer:** The tenant comes from the verified login and is bound to the request. In the database, I use shared tables with `tenant_id` and row-level security in addition to the filter in the query, so that a forgotten filter returns nothing instead of everything. The application uses a role that can't avoid the rules. The same tenant goes into cache keys, file paths, vector filters and messages, each time through a function that demands it. Two test tenants check all endpoints with every change. For customers with strict requirements, there's a database of their own.

**Why it matters:** The interviewer pays attention to whether you think of more than the database.

**Real example:** We'd secured the database perfectly. The leak was in the semantic cache: a similar question from another customer delivered the stored answer.

**Follow-up:** What are the disadvantages of RLS? **Answer:** Errors are harder to find, because rows are simply missing. The rules cost a little time, so the tenant has to be in the index. And with pools, one has to pay attention to `SET LOCAL`.

---

**Question 2: One customer slows down everybody else. What do you do?**

**Answer:** In the short term, I limit this customer. Then I introduce limits per tenant for requests, tokens and simultaneous jobs, and process the queue in turn instead of in the order of arrival. Large jobs get their own queue. Because the limit at the model provider applies to all together, I reserve shares. And I measure per tenant, to see it before the others complain.

**Why it matters:** Separation also means performance. Many only think of data.

**Real example:** An import of 200,000 documents blocked the queue for nine hours. With processing in turn, the others noticed nothing.

**Follow-up:** When does a customer get their own infrastructure? **Answer:** If they pay for it, have legal requirements, or permanently make up a large part of the load.

### More questions, short answers

1. **What does `FORCE ROW LEVEL SECURITY` do?** The rules also apply to the owner of the table.
2. **Why `ContextVar` and not a global variable?** Requests running at the same time would overwrite it.
3. **What happens without a set tenant?** An error or no rows, never all rows.
4. **What's a noisy neighbour?** A customer whose load slows down the others.

## Quick revision

- The tenant from the login, bound to the request.
- `tenant_id` everywhere, RLS as the second layer.
- Own role, FORCE, SET LOCAL.
- Cache, vectors, files, queue, memory, logs.
- Limits and processing in turn per tenant.
- Two tenants in every test.

## Quick self-check

1. RLS is switched on, and yet the application sees everything. What do you check?
2. Where's the tenant in a background job?
3. Why is a semantic cache particularly dangerous here?

<details>
<summary>Answers</summary>

1. The role with which it logs in: superuser, `BYPASSRLS`, or owner without `FORCE`.
2. In the message. The worker sets it before it begins.
3. It finds similar questions, regardless of who asked them. Without a hard filter, it returns the answer of another customer.

</details>

## Resources

- [PostgreSQL: row security policies](https://www.postgresql.org/docs/current/ddl-rowsecurity.html): the official documentation
- [AWS: SaaS tenant isolation strategies](https://docs.aws.amazon.com/whitepapers/latest/saas-tenant-isolation-strategies/saas-tenant-isolation-strategies.html): the ways in comparison
- [OWASP: multi-tenant security](https://cheatsheetseries.owasp.org/cheatsheets/Multi_Tenant_Security_Cheat_Sheet.html): a checklist

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Authorisation: what may you do?.

**Previous:** [6: Roles, attributes and scopes](06_rbac_abac_scopes.md) · **Next:** [8: Login and roles in FastAPI](08_fastapi_auth_project.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2010_auth_and_ai_security/topic_02_authorization/07_multi_tenant_isolation.md)*
