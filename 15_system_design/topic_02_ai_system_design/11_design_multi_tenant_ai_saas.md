# 11: Design: a multi-tenant AI product

**[Topic 2: AI system design](../README.md#topic-2-ai-system-design)** · **Sub-topic 11 of 11** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [10: Design: an LLM inference platform](10_design_llm_inference.md) · **Next:** [How AI Engineer interviews work (Interview preparation)](../../16_interview_preparation/topic_01_interview_topics/01_ai_engineer_interviews.md)

---

## Overview

You sell your AI assistant to 500 companies. All use the same system, but none may see or slow down another, and at the end of the month, each one gets its own bill. In this sub-topic, you design such a product and combine everything from this subject: separation, limits, costs, configuration, growth.

**After this sub-topic you can**

- choose between shared and separate resources, and mix them
- build separation in several layers
- prevent one customer from slowing down the others
- record usage and turn it into prices
- plan configuration, onboarding and deletion per customer

**Why an AI Engineer needs it:** most AI startups and nearly all software companies build exactly this. The question combines security, costs and AI, and is a favourite for more senior positions.

## 1. Clarify

An assistant that answers customers' questions from the company's documents, as a widget on their website.

- **Who?** 500 companies: 450 small, 45 medium, 5 very large. The largest one has 30% of the traffic.
- **Per company:** own documents, own tone, own domain, own tools, own limits.
- **Separation:** contractually guaranteed. Three large ones demand their own database, two demand the EU as the location.
- **Price:** basic fee plus usage.
- **Growth:** 20 new companies a week, without manual work.

## 2. Estimate

```python
import random

rng = random.Random(0)
plans = {"small": (450, 49, 300), "medium": (45, 499, 8_000), "large": (5, 12_000, 400_000)}      # number, price, questions a month
cost_per_question = 0.02                                                                          # model, search, storage
print(f"{'':7} {'income':>9} {'costs':>8} {'left over':>10}")
for name, (n, price, questions) in plans.items():
    income = n * price; costs = n * questions * cost_per_question
    print(f"{name:7} {income:9,} {costs:8,.0f} {1 - costs / income:10.0%}")

heavy = [rng.lognormvariate(0, 1.6) * 300 * 0.28 for _ in range(450)]                             # same average, unevenly distributed
print("small customers who cost more than they pay:", sum(q * cost_per_question > 49 for q in heavy),
      "| the most active 5% cause", f"{sum(sorted(heavy)[-22:]) / sum(heavy):.0%} of the costs")
```

```text
           income    costs  left over
small      22,050    2,700        88%
medium     22,455    7,200        68%
large      60,000   40,000        33%
small customers who cost more than they pay: 6 | the most active 5% cause 38% of the costs
```

With classical software, one more user costs next to nothing. With AI, every question costs money: the largest customers bring the least profit per dollar, and a few small ones even cost more than they pay. **That's why limits and accounting belong to the core of the design** and not to the end.

## 3. Shared or separate?

| | Everything shared (pool) | Own database, shared service | Everything separate (silo) |
|---|---|---|---|
| Costs per customer | Cents | Dozens of dollars | Hundreds of dollars |
| Separation | By code and database rules | Strong for data | Strongest |
| Noisy neighbour | Has to be prevented | Partly | No problem |
| New customer | Seconds | Minutes | Hours, automated |
| Update | Once | Once, many migrations | 500 times |
| Deletion | By ID | Delete the database | Delete everything |

The answer is nearly always **mixed**: small ones in the pool, large ones with their own data storage, and special cases separately. For this, one component has to know which customer lives where: the **tenant directory**.

```mermaid
flowchart LR
    W["Widget"] --> G["Gateway<br/>recognises the tenant"]
    G --> T[("Tenant directory<br/>plan, location, limits")]
    G --> P["Shared service, EU"]
    G --> P2["Shared service, US"]
    P --> D1[("Pool database<br/>450 small ones")]
    P --> D2[("Own database<br/>customer A")]
    P --> V[("Vector index<br/>partition per tenant")]
    P --> M["Model gateway<br/>limits, accounting"]
    M --> U[("Usage events")] --> B["Bill"]
```

**How to read this diagram**

Many customers (tenants) use the same product. Follow a request from the widget on a customer's website.

1. **The gateway recognises the tenant** and looks up in the directory which plan they have, where their data must lie, and which limits apply.
2. **It's then sent to the service in the right region,** EU or US.
3. **The database:** 450 small customers share one, and the large customer A has their own.
4. **The vector index** has a separate area for each tenant.
5. **The model gateway** counts every call.
6. **Usage events become the bill.**

So most of it is shared, because that's cheap. Only where it's really necessary is it separated: for large customers, and for data that must stay in a certain country.

The tenant is determined once, at the gateway, and then passed on. No service in the back asks the user who they are.

## 4. Going deeper: separation in layers

One forgotten `WHERE` may not be enough to show somebody else's data. So several layers, each of which would be enough by itself ([Separating customers](../../10_auth_and_ai_security/topic_02_authorization/07_multi_tenant_isolation.md)):

1. **Identity**: the tenant comes from the signed token or the key, never from a parameter of the request.
2. **Database**: row-level security. Without a tenant set, there are no rows.
3. **Vector index**: a partition or a namespace per tenant, not only a filter.
4. **Storage**: folder per tenant, rights limited to it.
5. **Cache**: tenant in every key.
6. **Encryption**: own key per large customer. If it's deleted, the data are unreadable.
7. **Tools of the agent**: receive the tenant from the program, not from the model.
8. **Traces and logs**: also separated, and with the same deletion.

A small trick that prevents many mistakes: the code never gets access to "the" database, but only to one that's already tied to the tenant:

```python
class Store:
    def __init__(self): self._rows = []
    def for_tenant(self, tenant): return TenantStore(self, tenant)

class TenantStore:
    def __init__(self, store, tenant):
        if not tenant: raise PermissionError("no tenant, no access")
        self._store, self._tenant = store, tenant
    def add(self, **row): self._store._rows.append({**row, "tenant": self._tenant})
    def find(self, **where): return [r for r in self._store._rows if r["tenant"] == self._tenant and all(r.get(k) == v for k, v in where.items())]

store = Store()
store.for_tenant("acme").add(doc="price list"); store.for_tenant("globex").add(doc="price list")
print(store.for_tenant("acme").find(doc="price list"))
print("trick:", store.for_tenant("acme").find(tenant="globex"))
try: store.for_tenant(None)
except PermissionError as error: print("refused:", error)
```

```text
[{'doc': 'price list', 'tenant': 'acme'}]
trick: []
refused: no tenant, no access
```

And a test that runs at every release: two tenants, all the endpoints, each one tries to reach the data of the other.

## 5. Going deeper: the noisy neighbour

Customer A imports 200,000 documents and starts an advertising campaign. The other 499 shouldn't notice.

- **Limits per tenant**: requests per minute, tokens per minute, simultaneous jobs, documents. Depending on the plan.
- **Fair queues**: not in order of arrival, but in turn by tenant.

```python
from collections import defaultdict, deque

jobs = [("big", i) for i in range(1_000)] + [("small-1", 0), ("small-2", 0), ("small-1", 1)]

def fifo(jobs): return [t for t, _ in jobs]
def fair(jobs):
    queues, order = defaultdict(deque), []
    for t, i in jobs: queues[t].append(i)
    while queues:
        for t in list(queues):
            queues[t].popleft(); order.append(t)
            if not queues[t]: del queues[t]
    return order

for name, order in (("in order of arrival", fifo(jobs)), ("fair", fair(jobs))):
    last = max(i for i, t in enumerate(order) if t.startswith("small"))
    print(f"{name:20} the small ones are finished after {last + 1:5} jobs")
```

```text
in order of arrival  the small ones are finished after  1003 jobs
fair                 the small ones are finished after     5 jobs
```

- **Model limit**: the provider's limit is shared by all. So divide it: a guaranteed share per plan, and the rest for whoever needs it.
- **Expensive single queries**: maximum number of steps for agents, maximum length of documents.
- **The largest** in their own copy, if necessary.

```text
in order of arrival     big big big big big big big ... (1,000) ... small-1 small-2 small-1
in turn by tenant       big small-1 small-2 big small-1 big big big ...

The small ones are finished straight away, and the big one hardly notices.
```

**How to read this diagram**

A large customer sends 1,000 documents at once, and shortly afterwards two small ones send a few.

1. **In order of arrival:** the 1,000 are at the front. The small ones wait for hours, although their work would take a minute. From their point of view, your product is broken.
2. **In turn by tenant:** one from the large one, one from small-1, one from small-2, and then from the beginning. After a few rounds, the small ones are finished, and the large one continues alone.

For the large customer, it takes practically the same time: 1,003 instead of 1,000 documents. For the small ones, it's the difference between hours and a minute.

This is called **fair queueing**. In practice, you build a queue for each tenant and go round them in turn.

## 6. Going deeper: usage and price

Every model call creates a **usage event**: tenant, function, model, tokens, costs, time, unique ID. These go through a queue into a column store. Never add directly to a counter: then you can't correct or explain anything.

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE usage(event_id TEXT PRIMARY KEY, tenant, feature, micro_dollars INTEGER, day)")
events = [("e1", "acme", "chat", 3_200, "2026-12-01"), ("e2", "acme", "import", 91_000, "2026-12-01"), ("e2", "acme", "import", 91_000, "2026-12-01"), ("e3", "globex", "chat", 2_900, "2026-12-02")]
db.executemany("INSERT INTO usage VALUES (?,?,?,?,?) ON CONFLICT DO NOTHING", events)                 # e2 was delivered twice
for row in db.execute("SELECT tenant, feature, count(*), sum(micro_dollars) FROM usage GROUP BY 1, 2 ORDER BY 1, 2"): print(row)

def budget(spent, limit):
    share = spent / limit
    return "stop, offer more" if share >= 1 else "hint to the admin" if share >= 0.8 else "ok"
print([budget(s, 10_000) for s in (5_000, 8_500, 10_000)])
```

```text
('acme', 'chat', 1, 3200)
('acme', 'import', 1, 91000)
('globex', 'chat', 1, 2900)
['ok', 'hint to the admin', 'stop, offer more']
```

**What do you charge for?** Not tokens: no customer understands those, and your price would have to follow every model. Better a unit that has value: solved request, processed document, active user. With a quantity included, then a price per additional one. And for each customer, the display "costs against income", which only you see.

Upper limits protect both sides: a loop in an agent mustn't cost 4,000 dollars overnight.

## 7. Configuration per tenant

500 customers with special wishes can't become 500 versions of the code. So settings:

```json
{"tenant": "acme", "plan": "medium", "region": "eu", "assistant": {"name": "Ada", "tone": "formal", "languages": ["de", "en"]},
 "prompt_additions": "Always mention our hotline for returns.", "tools": ["order_status"], "model": "default",
 "limits": {"questions_per_month": 8000, "documents": 5000}, "features": {"voice": false}}
```

- The **basic prompt** belongs to you and has a version. The customer's text goes into a marked section, after your rules. It's checked: customers write prompt injections too, mostly by mistake.
- **Evals per tenant**: 20 to 50 questions from their documents. Before each release, all of them run. This way you notice that the new prompt is better on average, but worse for customer 217.
- **Feature flags** for gradual rollout: first your own company, then 5% of the small ones, then everybody, the largest last.

## 8. Life cycle

- **Beginning**: registration creates the tenant, limits, folder, key and example questions. Without a person, in seconds.
- **Move** from the pool to an own database: copy, follow up changes, switch over in the directory, check, delete the old. Practise this before the first large customer demands it.
- **Export**: the customer gets their data in a common format.
- **Deletion**: database, vectors, files, caches, traces, usage data (as far as the law permits), and at subcontractors. As a job with a protocol, not as a list in a wiki.

```mermaid
flowchart LR
    A["registration"] --> B["shared pool"] -->|"becomes large"| C["own database:<br/>copy, follow up, switch,<br/>check, delete the old"]
    B --> D["export"]
    C --> D
    D --> E["deletion everywhere,<br/>with a protocol"]
```

**How to read this diagram**

This is the life of a customer in your system, from left to right.

1. **Registration:** they land in the shared pool. That takes seconds and costs hardly anything.
2. **They become large:** then they move to their own database. That's done in five steps: copy everything, follow up on what has changed in the meantime, switch over, check, and only then delete the old one. So the customer doesn't notice anything.
3. **Export:** they can take their data with them at any time.
4. **Deletion everywhere,** with a protocol. "Everywhere" also means vectors, caches, traces and backups.

The last box is planned too late most often. If you only store the tenant's name in some places and not in others, you can't find all of their data later. So the tenant ID belongs to every single thing you store, from the first day on.

## 9. Weak points

- **A mistake in the shared service affects all 500**: canary, and possibly several copies (cells) with 100 customers each.
- **Model provider**: second provider, and a contract that covers data protection for all regions.
- **Support** has to see problems without reading customer data: numbers and errors without contents, access to contents only with permission and a protocol ([Personal data, budgets and audit logs](../../10_auth_and_ai_security/topic_03_api_and_ai_security/12_privacy_and_audit.md)).
- **A customer with 30% of the traffic** is a risk to the business and the technology.
- **Costs of the free plan**: a small model, tight limits, protection against mass registration.

## How an AI Engineer uses this

Your startup has 12 customers, and each one was set up by hand: its own prompt in the code, its own folder, `if tenant == "acme"` in seven places. The 13th is about to sign, with 40 more in the pipeline.

You ask for two weeks and do only the following:

1. A `tenants` table with settings. The seven `if`s become settings. Two of them turn out to be requests that nobody needs any more.
2. `for_tenant()` in the data layer, plus row-level security. During the change, you find an endpoint that delivered documents without a tenant filter. Nobody had noticed.
3. Usage events with a unique ID.
4. Limits per plan.
5. A script `create_tenant`, 4 seconds instead of half a day.

Not done: own databases, cells, several regions. It's written down in the design document with the trigger: "as soon as a customer asks for it in the contract".

The first evaluation of usage surprises everyone: the smallest customer costs 210 dollars a month and pays 49. Their widget was on a page that a search engine called 9,000 times a day. A limit per IP address, and the matter was solved. Without the usage events, it would've been "AI is just expensive".

## Common mistakes

- Taking the tenant from the request instead of the token.
- Separation in only one place.
- Special cases as `if` in the code.
- Adding usage to a counter instead of storing events.
- No upper limits for costs.
- One queue in order of arrival.
- Building everything separately from the beginning, for customers who don't exist yet.

## Interview questions with answers

**Question 1: How do you make sure that one customer never sees another one's data?**

**Answer:** With several independent layers. The tenant comes only from the verified token. The data layer is always tied to a tenant, and the database enforces it with row-level security as well. The vector index has a partition per tenant, and cache keys and folders contain it. Tools of an agent get it from the program and not from the model. In addition, automatic tests with two tenants across all endpoints, and an alarm if a query returns foreign rows. For customers with particular requirements, an own database with their own key.

**Why it matters:** The most important question for B2B. They listen for whether you think of vectors, caches, traces and tools.

**Real example:** During the conversion, we found an endpoint without a filter. RLS would have caught it by itself.

**Follow-up:** Are models trained with customer data? **Answer:** Not without explicit agreement, and never one model for several customers with data of one of them. A LoRA per customer would be possible.

---

**Question 2: A new customer brings ten times the load of all the others together. What do you do?**

**Answer:** First look at which load: questions, documents or both. In the short term, limits and fair queues, so that the others don't notice. For the import, their own queue with limited parallelism. Then I check the provider's limit and negotiate it. With this size, their own copy is worthwhile: own database, own index, own limit, but the same code and the same release process. The tenant directory points there. And I calculate whether the price covers the costs.

**Why it matters:** Technology, planning and business in one question.

**Real example:** We moved the largest customer to their own database on a weekend. The move had been practised with our own tenant three times.

**Follow-up:** What stays shared nevertheless? **Answer:** Code, deployment, monitoring and the gateway. Otherwise you soon run two products.

### More questions, short answers

1. **Pool or silo?** Pool for many small ones, silo for a few with special requirements.
2. **What's a noisy neighbour?** A customer whose load slows down others.
3. **By what do you charge?** By a unit with value for the customer, with costs in the background as a check.
4. **What's a cell?** A complete copy of the system for part of the customers.

## Quick revision

- Tenant from the token, access only via `for_tenant`.
- Separation in the database, vectors, cache, files, tools, traces.
- Limits and fair queues.
- Usage as events with an ID.
- Settings instead of `if`.
- Mixed: pool plus own copies for a few.

## Quick self-check

1. Why should the agent not hand over the tenant ID as a tool argument?
2. A customer cancels. Where are their data everywhere?
3. Your average costs per customer are fine, but the margin is falling. Where do you look?

<details>
<summary>Answers</summary>

1. The model can be persuaded to name another one. The program has to set it.
2. Database, vectors, files, caches, traces, logs, backups, evals, and at providers.
3. At the distribution: a few very active customers can eat up the profit of all.

</details>

## Resources

- [AWS: SaaS tenant isolation strategies](https://docs.aws.amazon.com/whitepapers/latest/saas-tenant-isolation-strategies/saas-tenant-isolation-strategies.html): silo, pool, bridge
- [Azure: architecting multitenant solutions](https://learn.microsoft.com/en-us/azure/architecture/guide/multitenant/overview): very complete
- [PostgreSQL: row security policies](https://www.postgresql.org/docs/current/ddl-rowsecurity.html): the rules in the database

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of AI system design.

**Previous:** [10: Design: an LLM inference platform](10_design_llm_inference.md) · **Next:** [How AI Engineer interviews work (Interview preparation)](../../16_interview_preparation/topic_01_interview_topics/01_ai_engineer_interviews.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2015_system_design/topic_02_ai_system_design/11_design_multi_tenant_ai_saas.md)*
