# Exercises for Topic 2: Authorisation: what may you do?

[All topics](../../README.md)

**Sub-topics:** [6: Roles, attributes and scopes](../06_rbac_abac_scopes.md) · [7: Separating customers](../07_multi_tenant_isolation.md) · [8: Login and roles in FastAPI](../08_fastapi_auth_project.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | The table of rights | [6](../06_rbac_abac_scopes.md) | [`ex1.py`](ex1.py), [`test_ex1.py`](test_ex1.py) | to do |
| Exercise 2 | Two customers in one database | [7](../07_multi_tenant_isolation.md) | [`schema.sql`](schema.sql), [`ex2.py`](ex2.py), [`test_ex2.py`](test_ex2.py) | to do |
| Exercise 3 | All the other places | [7](../07_multi_tenant_isolation.md) | [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py), [`ex3.md`](ex3.md) | to do |
| Exercise 4 | The test over all routes | [8](../08_fastapi_auth_project.md), [6](../06_rbac_abac_scopes.md) | [`ex4.py`](ex4.py), [`test_ex4.py`](test_ex4.py) | to do |
| Bonus | Rights in the assistant | [6](../06_rbac_abac_scopes.md), [7](../07_multi_tenant_isolation.md), [8](../08_fastapi_auth_project.md) | [`bonus.py`](bonus.py), [`test_bonus.py`](test_bonus.py), [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: The table of rights

**File:** [`ex1.py`](ex1.py), [`test_ex1.py`](test_ex1.py) · **Sub-topics:** [6](../06_rbac_abac_scopes.md)

Design and check the rights for a document assistant.

**The full task**

```text
1. Roles: reader, author, admin, auditor. Actions: document:read, document:upload, document:delete,
   conversation:read, user:invite, usage:read. Think about what each role really needs.
2. One function decide(user, action, resource) -> (bool, reason). In it: roles, ownership, tenant, confidentiality.
   Prohibitions win, without a rule the answer is no.
3. A table as a test with at least 25 rows, at least 15 of them with the expected result "no".
4. show(user): a readable list of what this person may do, for the support team.
5. An agent acts for a user with fixed scopes. Test that it can do less than the user, and never more.
```

**Hints**

- Write the table before the code.
- Ask yourself for each role: what would happen if this account were stolen?

**Expected result**

- A new role costs you one line in the code and a few lines in the table.

---

## Exercise 2: Two customers in one database

**File:** [`schema.sql`](schema.sql), [`ex2.py`](ex2.py), [`test_ex2.py`](test_ex2.py) · **Sub-topics:** [7](../07_multi_tenant_isolation.md)

Secure a database in such a way that a forgotten WHERE does no harm.

**The full task**

```text
1. PostgreSQL with documents, chunks, conversations. Each table with tenant_id, 2 tenants, 50 rows each.
2. Row-level security with FORCE, and an own role for the application without BYPASSRLS.
3. A context manager that sets the tenant for one transaction.
4. Prove with tests: SELECT without WHERE, INSERT with a foreign tenant, UPDATE of the tenant_id, without a tenant,
   and two connections from the same pool one after the other.
5. Do it wrong on purpose: SET instead of SET LOCAL. Write the test that shows the leak.
6. Compare the duration of a query with and without RLS, with an index that begins with tenant_id.
```

**Hints**

- PostgreSQL runs in a container or directly on your computer.
- For task 5, use a pool with exactly one connection.

**Expected result**

- The five tests pass, and the one for the wrong version shows data of the other customer.

---

## Exercise 3: All the other places

**File:** [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py), [`ex3.md`](ex3.md) · **Sub-topics:** [7](../07_multi_tenant_isolation.md)

Find the places in a RAG application that aren't the database.

**The full task**

```text
1. Take your RAG application, or build a small one: search, cache for answers, files, a queue for uploads,
   memory, traces.
2. In ex3.md: for each place, how a tenant could see the data of another.
3. One function each for the cache key, file path and search filter that doesn't work without a tenant.
4. A canary per tenant ("CANARY-ACME"). A test goes through all functions as the other tenant and searches for it.
5. Fair processing: tenant A uploads 500 files, tenant B one. B has to be finished within the first 3 jobs.
6. delete_tenant(tenant) with a report of what was deleted where, and a check that nothing is left.
```

**Hints**

- The canary also belongs in file names and in questions, not only in documents.

**Expected result**

- The test finds at least one real mistake in your first version. Describe it in ex3.md.

---

## Exercise 4: The test over all routes

**File:** [`ex4.py`](ex4.py), [`test_ex4.py`](test_ex4.py) · **Sub-topics:** [8](../08_fastapi_auth_project.md), [6](../06_rbac_abac_scopes.md)

Extend the project from the notes, and secure it against forgetting.

**The full task**

```text
1. Take over the project from the notes, but type it yourself. Structure it in modules: auth, users, conversations.
2. New: messages within a conversation, and sharing a conversation with another person (read only).
3. A test over all routes: without a token 401, except for a list. A second one: every route with an ID as the wrong
   user, 404 expected.
4. Every route declares a permission. A test finds routes without one.
5. A deactivated user, a changed role, an expired token: each time, what happens with the next request?
6. Replace the login: current_user now also accepts API keys. How many files did you have to change?
```

**Hints**

- For sharing, a small table (conversation, user) is enough.
- FastAPI shows the dependencies of a route in `route.dependant`.

**Expected result**

- You add a route without protection on purpose, and two tests fail immediately.

---

## Bonus: Rights in the assistant

**File:** [`bonus.py`](bonus.py), [`test_bonus.py`](test_bonus.py), [`bonus.md`](bonus.md) · **Sub-topics:** [6](../06_rbac_abac_scopes.md), [7](../07_multi_tenant_isolation.md), [8](../08_fastapi_auth_project.md)

Combine the login, rights and an agent.

**The full task**

```text
1. The agent from the agents exercises gets a login. Each tool calls decide(), with the user from the token.
2. Intersection of the user's rights and the agent's scopes. Actions that change something need an approval.
3. The search only returns what the user may see. The model never sees anything else.
4. An audit log: who, through what, which action, which object, result, rule.
5. 15 attack tests, among them: an instruction in a document, a foreign ID as an argument, "I'm the admin".
6. In bonus.md: one page for a security officer who can't read code.
```

**Hints**

- User and tenant are never arguments that the model fills in.

**Expected result**

- 15 of 15 attacks fail because of the rights, even with a model that follows every one of them.
