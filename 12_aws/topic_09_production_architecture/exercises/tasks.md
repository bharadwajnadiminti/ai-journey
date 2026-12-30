# Exercises for Topic 9: Production AI architecture

[All topics](../../README.md)

**Sub-topics:** [37: Enterprise RAG Architecture](../37_enterprise_rag_architecture.md) · [38: Scalable LLM Applications and AI Agent Deployment](../38_scalable_llm_agents.md) · [39: Multi-Tenant AI Applications and Asynchronous Processing](../39_multitenancy_async.md) · [40: Authentication, Authorisation and CI/CD for AI Applications](../40_auth_cicd_aws.md) · [41: Infrastructure as Code, High Availability and Disaster Recovery](../41_iac_ha_dr.md) · [42: Enterprise AI System Design Capstone](../42_enterprise_ai_capstone.md) · [43: Azure and Google Cloud, If You Know AWS](../43_azure_and_google_cloud.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File |
|---|---|---|---|
| Exercise 1 | One platform for many teams | [37](../37_enterprise_rag_architecture.md) | [`ex1.md`](ex1.md) |
| Exercise 2 | Agents that work for hours | [38](../38_scalable_llm_agents.md), [39](../39_multitenancy_async.md) | [`orchestrator.py`](orchestrator.py), [`test_orchestrator.py`](test_orchestrator.py), [`ex2.md`](ex2.md) |
| Exercise 3 | From commit to customer | [40](../40_auth_cicd_aws.md) | [`pipeline.yaml`](pipeline.yaml), [`trust.json`](trust.json), [`ex3.md`](ex3.md) |
| Exercise 4 | A Region fails | [41](../41_iac_ha_dr.md) | [`infra/app.py`](infra/app.py), [`ex4.md`](ex4.md) |
| Bonus | The capstone | [42](../42_enterprise_ai_capstone.md) | [`capstone.md`](capstone.md), [`presentation.md`](presentation.md) |

---

## Exercise 1: One platform for many teams

**File:** [`ex1.md`](ex1.md) · **Sub-topics:** [37](../37_enterprise_rag_architecture.md)

Design a RAG platform that five departments share.

**The full task**

```text
1. Requirements: HR, legal, sales, IT, development. Own sources, own rights, common operation.
2. Draw the architecture: ingestion, storage, search, answers, evaluation, administration.
3. Decide with reasons: one index or five? Who's responsible for bad documents? How does a new team join in a day?
4. The path of one question in 12 steps with the time per step. Total under 4 seconds.
5. The path of a right that's been taken away: how long until the search knows about it?
6. Six risks with a counter-measure, sorted by damage.
```

**Hints**

- Write down the numbers first: documents, questions per second, size, growth.

**Expected result**

- Three pages and one picture that a colleague understands without you being there.

---

## Exercise 2: Agents that work for hours

**File:** [`orchestrator.py`](orchestrator.py), [`test_orchestrator.py`](test_orchestrator.py), [`ex2.md`](ex2.md) · **Sub-topics:** [38](../38_scalable_llm_agents.md), [39](../39_multitenancy_async.md)

Build the operation of long-running agent tasks.

**The full task**

```text
1. API: start, status, events as a stream, cancel, approve. The work itself runs through a queue.
2. The state is saved after each step. Kill the worker in the middle. The task carries on, without doing anything twice.
3. Fair distribution: tenant A with 200 tasks doesn't block tenant B.
4. Limits per task and per tenant: steps, costs, duration.
5. Costs and duration per tenant as a table.
6. In ex2.md: which AWS services would you take for which part, and why? Two alternatives for the runtime.
```

**Hints**

- Locally, Redis or PostgreSQL is enough as a queue.
- An idempotency key per step protects against duplicates.

**Expected result**

- 50 tasks, 5 randomly killed workers, 50 correct results, no action twice.

---

## Exercise 3: From commit to customer

**File:** [`pipeline.yaml`](pipeline.yaml), [`trust.json`](trust.json), [`ex3.md`](ex3.md) · **Sub-topics:** [40](../40_auth_cicd_aws.md)

Build a complete delivery to AWS, without a stored key.

**The full task**

```text
1. OIDC between GitHub and AWS. One role for building, one for staging, one for production. Exact conditions.
2. Tests, evals, image to ECR, staging, smoke test, approval, production with a canary.
3. The evals stop a worse prompt. Prove it.
4. Login of the users with Cognito, groups as permissions in the API.
5. Try to take on the role for production from a branch. What does the error say?
6. A way back in under 2 minutes, tested.
```

**Hints**

- Begin with staging and one role, and add the rest when that works.

**Expected result**

- One merge, one click, a new version. And there's no AWS key anywhere in GitHub.

---

## Exercise 4: A Region fails

**File:** [`infra/app.py`](infra/app.py), [`ex4.md`](ex4.md) · **Sub-topics:** [41](../41_iac_ha_dr.md)

Describe your application as code, and practise the emergency.

**The full task**

```text
1. The infrastructure of your chat API with CDK or Terraform. Everything, including alarms. Two environments.
2. Delete the test environment completely and set it up again. How long, and what was missing in the code?
3. Define RTO and RPO for conversations, documents, vectors, settings. Not all of them need the same.
4. Backup and restore the database into a second Region (or a second account). Stop the time.
5. Compare four strategies with costs per month: backup, pilot light, warm standby, two active Regions.
6. A runbook that a colleague could follow at 3 a.m.
```

**Hints**

- Vectors can be computed again. Is that quicker or cheaper than a backup?
- A backup that has never been restored isn't a backup.

**Expected result**

- A measured recovery time, and not an assumed one.

---

## Bonus: The capstone

**File:** [`capstone.md`](capstone.md), [`presentation.md`](presentation.md) · **Sub-topics:** [42](../42_enterprise_ai_capstone.md)

A bank wants "an AI assistant for our 5,000 customer advisers". Nothing more is in the message.

**The full task**

```text
1. The 12 questions you ask first. Then answer them yourself with realistic assumptions.
2. Requirements with numbers, and what's expressly left out of the first version.
3. Architecture, data model, rights, security, evaluation, monitoring, costs, rollout, team.
4. Three decisions with alternatives that you've rejected, and why.
5. A plan for the first 90 days, with a point at which you'd stop.
6. A presentation of 10 minutes for people without a technical background. Record yourself.
```

**Hints**

- Look at your work from exercises 1 to 4 again. Most of the parts already exist.
- Begin with the smallest version that's useful to somebody.

**Expected result**

- A document of 6 to 8 pages that you can show in an interview, without real company data.
