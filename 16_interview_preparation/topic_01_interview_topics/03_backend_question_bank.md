# 3: Question bank: backend, data and cloud

**[Topic 1: Preparing for interviews](../README.md#topic-1-preparing-for-interviews)** · **Sub-topic 3 of 5** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [2: Question bank: LLMs, RAG, agents and evals](02_ai_question_bank.md) · **Next:** [4: Talking about projects and behaviour](04_project_and_behavioural.md)

---

## Overview

38 questions about Python, SQL, APIs, security, Docker and AWS, each with a complete answer directly below it. In interviews for AI Engineers, around half the questions aren't about AI at all, but about whether you can build a reliable service around it.

**After this sub-topic you can**

- answer the most frequent backend questions aloud
- write three typical SQL tasks from memory
- connect each answer with an AI application
- find your gaps and fill them in a targeted way

**Why an AI Engineer needs it:** the model call is one line. Everything around it is backend. Companies prefer somebody who knows this and learns AI to the other way round.

## 1. Python

**1. What's the difference between a list and a tuple, and when does it matter?**

**Answer:** A list can be changed, a tuple can't. That's why a tuple can be a key in a dictionary, for example `(user_id, day)`, and a list can't. I use tuples for things that belong together with a fixed meaning, and lists for collections of the same kind. More: [Dicts, tuples and sets](../../01_python_basics/topic_01_fundamentals/05_dicts_tuples_sets.md)

**2. What's wrong with `def add(x, items=[])`?**

**Answer:** The default value is created once, when defining the function, and not with each call. So all the calls without an argument share the same list, and it keeps growing. Right: `items=None`, and inside `items = [] if items is None else items`. In a service, such a mistake can carry data from one user to the next. More: [Functions and arguments](../../01_python_basics/topic_02_functions_and_modules/06_functions_and_arguments.md)

**3. What's a generator, and where do you use it?**

**Answer:** A function with `yield` that delivers values one after the other, instead of building everything in memory. For large files, for reading in documents in batches, and for streaming tokens of a model. It can only be run through once. More: [Iterators and generators](../../03_professional_python/topic_01_advanced_python/01_iterators_and_generators.md)

**4. What does a decorator do?**

**Answer:** It takes a function and returns a new one that does something in addition, for example measuring time, repeating, caching or checking rights. `@retry` above a function is the same as `f = retry(f)`. With `functools.wraps`, the name and description are kept. FastAPI is built on them. More: [Decorators](../../03_professional_python/topic_01_advanced_python/02_decorators.md)

**5. When async, when threads, when processes?**

**Answer:** Async for a lot of waiting with libraries that support it: model calls, databases, HTTP. One process manages thousands at the same time. Threads for waiting with libraries that don't support async. Processes for computing, because the GIL only lets one thread run Python code at a time. NumPy and PyTorch release it for their calculations. And a blocking call in async code stops everything. More: [Threads, processes and the GIL](../../03_professional_python/topic_04_performance_and_data/13_threads_processes_gil.md)

**6. What does `with` do?**

**Answer:** It guarantees that tidying up happens, also in the case of an error: close a file, give a connection back, release a lock. Behind it are `__enter__` and `__exit__`, or a generator with `@contextmanager`. More: [Context managers](../../03_professional_python/topic_01_advanced_python/03_context_managers.md)

**7. Why type hints, if Python doesn't check them?**

**Answer:** The editor and tools such as mypy or pyright find mistakes before running, and the code explains itself. Pydantic and FastAPI go further: there, they become real checks at runtime, documentation, and the schema for structured output and tools. More: [Type hints](../../03_professional_python/topic_01_advanced_python/04_type_hints.md)

**8. How do you find out why a Python program is slow?**

**Answer:** Measure, not guess: a profiler such as py-spy or cProfile shows where the time goes. In AI services, it's usually waiting for the network or database, then concurrency helps. If it's computing: a better data structure, NumPy instead of loops, a cache. After that, measure again. More: [Memory and speed](../../03_professional_python/topic_04_performance_and_data/14_memory_and_speed.md)

## 2. SQL and databases

**9. The difference between WHERE and HAVING?**

**Answer:** `WHERE` filters rows before grouping, `HAVING` filters groups afterwards. "Customers with more than 5 orders since January": the date in `WHERE`, `count(*) > 5` in `HAVING`. More: [Joins, grouping and subqueries](../../04_sql_and_data/topic_01_sql_queries/01_joins_and_grouping.md)

**10. The difference between INNER JOIN and LEFT JOIN, and what's the usual trap?**

**Answer:** `INNER` only keeps rows with a match on both sides, `LEFT` keeps all from the left and fills up with NULL. The trap: a condition on the right table in `WHERE` turns the `LEFT JOIN` back into an inner one. It belongs in `ON`. And if there are several matches, rows are multiplied and sums become wrong. More: [Joins, grouping and subqueries](../../04_sql_and_data/topic_01_sql_queries/01_joins_and_grouping.md)

**11. The latest message of each conversation: how?**

**Answer:** With a window function: number the messages per conversation, newest first, and keep number 1. Here, together with two other classics:

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE messages(id INTEGER PRIMARY KEY, conversation, author, day, cost REAL);
INSERT INTO messages(conversation, author, day, cost) VALUES
 ('c1','asha','2026-12-01',0.02),('c1','bot','2026-12-02',0.05),('c2','ben','2026-12-01',0.01),('c2','bot','2026-12-03',0.04),('c3','asha','2026-12-03',0.03);
""")
latest = """SELECT conversation, author, day FROM (
  SELECT *, row_number() OVER (PARTITION BY conversation ORDER BY day DESC) AS n FROM messages) WHERE n = 1 ORDER BY 1"""
running = "SELECT day, round(sum(cost), 2), round(sum(sum(cost)) OVER (ORDER BY day), 2) FROM messages GROUP BY day"
second = "SELECT max(cost) FROM messages WHERE cost < (SELECT max(cost) FROM messages)"
print("latest per conversation:", db.execute(latest).fetchall())
print("running total          :", db.execute(running).fetchall())
print("second highest         :", db.execute(second).fetchone())
```

```text
latest per conversation: [('c1', 'bot', '2026-12-02'), ('c2', 'bot', '2026-12-03'), ('c3', 'asha', '2026-12-03')]
running total          : [('2026-12-01', 0.03, 0.03), ('2026-12-02', 0.05, 0.08), ('2026-12-03', 0.07, 0.15)]
second highest         : (0.04,)
```

More: [CTEs and window functions](../../04_sql_and_data/topic_01_sql_queries/02_ctes_and_window_functions.md)

**12. How does an index work, and what does it cost?**

**Answer:** A sorted tree over one or more columns, so that the database finds rows in a few steps instead of reading everything. It costs storage and time for each write operation. It helps with filters, joins and sorting, and doesn't help if the column is packed into a function or nearly all rows match. With several columns, the order counts: first those with equality. I check with `EXPLAIN ANALYZE`. More: [Indexes and query plans](../../04_sql_and_data/topic_02_postgres_for_applications/04_indexes_and_query_plans.md)

**13. A query has suddenly become slow. What do you do?**

**Answer:** `EXPLAIN (ANALYZE, BUFFERS)` and compare estimated with real rows. Frequent causes: a missing index, outdated statistics, much more data than before, a lock that's being waited for, or N+1 queries from the application, that each are fast. Then correct one thing and measure. More: [Indexes and query plans](../../04_sql_and_data/topic_02_postgres_for_applications/04_indexes_and_query_plans.md)

**14. What does ACID mean?**

**Answer:** Atomicity: everything or nothing. Consistency: rules are kept. Isolation: simultaneous transactions don't disturb each other. Durability: what's confirmed stays. The classic is a transfer: deduct and add together. Isolation has levels, and in PostgreSQL "read committed" is the default, so with "read, calculate, write" I need a lock or a conditional update. More: [Transactions and locks](../../04_sql_and_data/topic_02_postgres_for_applications/05_transactions_and_locks.md)

**15. What's the N+1 problem?**

**Answer:** One query for the list and then one more for each entry: 1 + 100 queries instead of one or two. In development unnoticeable, in production slow. Solution: a join, or fetch all the related rows with `WHERE id = ANY(...)`. One finds it by counting the queries per request. More: [PostgreSQL from Python](../../04_sql_and_data/topic_02_postgres_for_applications/06_postgres_from_python.md)

**16. When Redis and when PostgreSQL?**

**Answer:** PostgreSQL is the truth: relations, transactions, durable. Redis is for short-lived things with very quick access: cache, limits, sessions, locks. I assume that Redis can lose its contents, and the application has to survive that. More: [Caching with Redis](../../05_fastapi/topic_03_ai_api_patterns/10_redis_caching.md)

## 3. APIs

**17. What makes an operation idempotent, and why is it important?**

**Answer:** Repeating has the same effect as doing it once. GET, PUT and DELETE should be, POST isn't. Because networks fail and clients repeat, every POST with consequences needs an idempotency key, which is stored together with the result. Without it, a customer pays twice, or an expensive agent job runs twice. More: [REST design](../../05_fastapi/topic_01_http_and_rest/02_rest_design.md)

**18. Explain 401, 403, 404, 409, 422 and 429.**

**Answer:** 401: not logged in. 403: logged in, but not allowed. 404: doesn't exist, or should look like it so as not to give anything away. 409: conflict with the current state. 422: understood, but the content is invalid. 429: too many requests, with `Retry-After`. More: [HTTP methods and status codes](../../05_fastapi/topic_01_http_and_rest/01_http_methods_and_status_codes.md)

**19. `def` or `async def` in FastAPI?**

**Answer:** `async def` if everything inside is asynchronous. `def` if I use a blocking library: then FastAPI runs it in a thread pool. The mistake is a blocking call inside `async def`: it stops all the other requests of this process. More: [async endpoints and streaming](../../05_fastapi/topic_03_ai_api_patterns/08_async_and_streaming.md)

**20. How do you build an endpoint for a task that takes 5 minutes?**

**Answer:** Accept, store a job, put it in a queue, and answer 202 with an ID. A worker does it and updates the status. The client asks or gets progress by SSE or a webhook. The worker is idempotent, with retries and a dead letter queue. More: [Background jobs and queues](../../05_fastapi/topic_03_ai_api_patterns/09_background_jobs_and_queues.md)

**21. Offset or cursor pagination?**

**Answer:** With offset, the database has to skip all the earlier rows, so late pages are slow, and new entries shift everything. A cursor says "after this entry", uses the index, and stays stable. Disadvantage: no jumping to page 50. For feeds and large tables cursor, for small admin lists offset is enough. More: [Database and pagination](../../05_fastapi/topic_02_structure_and_data/06_database_and_pagination.md)

**22. How do you test an API that calls an LLM?**

**Answer:** The model behind an interface that I replace in tests: fixed answers, errors, slow streams. So I test my code quickly and for free. Then a few contract tests against the real provider, and separately, evals for the quality. The database for tests is a real PostgreSQL with a rollback after each test. More: [Testing APIs](../../05_fastapi/topic_02_structure_and_data/07_testing_apis.md)

## 4. Security

**23. The difference between authentication and authorisation?**

**Answer:** Authentication: who are you? Authorisation: what may you do? Logging in with OAuth is the first one. Whether Asha may see invoice 42 is the second, and it has to be checked at **every** access, in the backend. The most frequent hole of all is that an ID in the address is changed and nobody checks. More: [Authentication and authorisation basics](../../10_auth_and_ai_security/topic_01_authentication/01_auth_basics.md)

**24. How does a JWT work, and what are its weaknesses?**

**Answer:** Three parts: header, contents, signature. The server can check it without a database. The contents are readable, only not changeable, so no secrets in it. Weakness: it can't be recalled before it expires. So short validity, 5 to 15 minutes, plus a refresh token that can be revoked. When checking: fix the algorithm, check issuer, audience and expiry. More: [JWT access and refresh tokens](../../10_auth_and_ai_security/topic_01_authentication/04_jwt.md)

**25. How do you store passwords?**

**Answer:** Best not at all, but with an identity provider. Otherwise with Argon2id: slow on purpose, needs memory, with a random salt per password. Never encrypted, never SHA-256, because graphics cards calculate billions of those per second. More: [Passwords, sessions and cookies](../../10_auth_and_ai_security/topic_01_authentication/02_passwords_sessions_cookies.md)

**26. What's SQL injection, and does it still exist?**

**Answer:** User input becomes part of the command. Protection: always parameters, never build strings. It has come back with LLMs: if a model writes SQL, that's foreign code. So its own database user with read rights to a few views, limits for time and rows, row-level security. More: [API security and OWASP](../../10_auth_and_ai_security/topic_03_api_and_ai_security/09_api_security.md)

**27. What do you do if an API key got into Git?**

**Answer:** Revoke it immediately and create a new one. Deleting it from the history isn't enough, because bots find keys within minutes. Then check whether it was used, find the cause, and set up a scanner in the pre-commit hook and in CI. In the long run: no fixed keys, but roles and OIDC. More: [Managing secrets](../../10_auth_and_ai_security/topic_03_api_and_ai_security/10_secrets_management.md)

**28. What's CORS?**

**Answer:** A rule of the browser: JavaScript from page A may only read answers from server B if B permits it with a header. It protects users of browsers, and isn't access protection for the API: curl doesn't care about it. So never `*` together with cookies, and don't "solve" security with it. More: [API security and OWASP](../../10_auth_and_ai_security/topic_03_api_and_ai_security/09_api_security.md)

## 5. Docker, CI and operation

**29. The difference between an image and a container?**

**Answer:** The image is the unchangeable template with program and dependencies, the container a running process from it. From one image, many containers can run. What a container writes is gone when it's deleted, so data belong in volumes or services outside. More: [Containers and images](../../11_docker_and_cicd/topic_01_docker/01_docker_basics.md)

**30. How do you make an image small and the build quick?**

**Answer:** Order by frequency of change: first dependencies, then code, so that the cache applies. Multi-stage: build in one, take over only the result. A slim base image, `.dockerignore`, no development tools. For AI: the CPU version of PyTorch if there's no GPU, and models not in the image. And no root user. More: [A good Dockerfile for an AI application](../../11_docker_and_cicd/topic_01_docker/02_dockerfile_for_ai_apps.md)

**31. What happens in your CI pipeline?**

**Answer:** For every pull request: formatting and linting, types, tests with a real database, secrets scan, build the image. If prompts or retrieval change, additionally evals with a limit. After merging: image with the commit's hash, into the test environment, smoke test, then production gradually. The same image everywhere. More: [CI with GitHub Actions](../../11_docker_and_cicd/topic_02_cicd_and_kubernetes/04_github_actions.md)

**32. How do you change a database column without an interruption?**

**Answer:** In steps that are each compatible with the old and the new code: add the new column, write to both, fill in old rows in batches, read from the new one, and only then remove the old one. During a rollout, both versions run at the same time, so renaming in one step breaks one of them. More: [Deployment and releases](../../11_docker_and_cicd/topic_02_cicd_and_kubernetes/05_deployment_strategies.md)

**33. A service is slow in production. How do you look for the cause?**

**Answer:** Since when, for whom, which endpoint? Compare with releases. Then a trace of a slow request: where does the time go? Database, model, waiting for a connection, computing? Check utilisation and limits. First limit the damage, for example by going back, and then look for the cause. Finally, an alarm that would have reported it earlier. More: [Services and production](../../05_fastapi/topic_03_ai_api_patterns/11_services_and_production.md)

## 6. AWS

**34. The difference between an IAM user and a role?**

**Answer:** A user has permanent access data, a role gives out temporary ones to whoever may assume it: a Lambda, a container, a person after SSO. Services always use roles, never stored keys. Policies say what's allowed, with as few rights as possible. An explicit prohibition always wins. More: [IAM: Users, Roles, Policies and Permissions](../../12_aws/topic_01_foundations_and_iam/02_iam_fundamentals.md)

**35. Lambda or containers for an AI API?**

**Answer:** Lambda for short, irregular work and events: no idling costs, scales by itself. Limits are 15 minutes, cold starts and paying while waiting for the model. Containers on Fargate for permanent traffic, streaming and many simultaneous requests, because one process can wait for hundreds at the same time. I often use both: Fargate for the chat, Lambda for processing uploaded files. More: [AWS Lambda](../../12_aws/topic_03_serverless_applications/10_lambda.md) and [Amazon ECS and AWS Fargate](../../12_aws/topic_06_containers_on_aws/27_ecs_fargate.md)

**36. How does a container in a private subnet reach Bedrock or S3?**

**Answer:** Through a VPC endpoint: the traffic stays in the AWS network, without a NAT gateway. For S3, the gateway endpoint is free, for Bedrock there's an interface endpoint. Alternatively through a NAT gateway, which costs per GB. In addition, the security group and the role have to permit it. More: [Amazon VPC](../../12_aws/topic_02_storage_compute_network/06_amazon_vpc.md)

**37. What's the difference between SQS, SNS and EventBridge?**

**Answer:** SQS is a queue: one recipient processes each message, with retries and a dead letter queue. SNS distributes a message to many at once. EventBridge distributes events by rules based on their contents, also from AWS services and by schedule. Often together: EventBridge recognises the upload, SQS buffers it for the worker. More: [Amazon SQS, SNS and EventBridge](../../12_aws/topic_03_serverless_applications/13_messaging_events.md)

**38. How do you control AI costs on AWS?**

**Answer:** Make them visible: tags and inference profiles per application, budgets with alarms, tokens per function in my own metrics. Then reduce: smaller model, prompt caching, batch at half the price, limits per user. Then the rest: NAT gateway, idling GPUs and databases, logs without an expiry date. More: [Cost Optimisation, Fault Tolerance and Resilience](../../12_aws/topic_08_monitoring_and_security/36_cost_resilience.md)

## How an AI Engineer uses this

A practical round: "Here's a small FastAPI service with an LLM. Find what bothers you." No AI question at all, and everything from this list:

- `async def` with `requests.post` inside (19)
- `f"SELECT ... WHERE id = {id}"` (26)
- no check whether the document belongs to the user (23)
- the API key as a constant (27)
- no timeout (33)
- the list with 1 + N queries (15)
- an answer that takes 90 seconds, in the request itself (20)

Whoever finds five of the seven and says which one they'd fix **first** (the missing check of rights) has passed the round. The order by damage was more important than the completeness.

## Common mistakes

- Only learning AI questions and stumbling over a `LEFT JOIN`.
- Definitions without "when".
- Naming services without knowing their limits.
- Mixing up 401 and 403.
- With security, only naming one layer.

## Interview questions with answers

**Question 1: Explain what happens when you type a question into a chat and press Enter.**

**Answer:** The browser sends an HTTPS request, after DNS and a TLS handshake. The load balancer ends the encryption and chooses a healthy instance. The service checks the token, limits and input, saves the message, and loads the history. Then it searches for suitable sections with the user's rights, builds the prompt and calls the model with streaming. The tokens come back piece by piece as server-sent events through the load balancer into the browser. At the end, the answer, tokens and trace are saved, and background jobs start. I can go deeper at every point. Where would you like to?

**Why it matters:** A favourite question, because it shows at once how wide and how deep your knowledge is.

**Real example:** Practise it with your own project, with real names of the services and real times.

**Follow-up:** Where's the time lost? **Answer:** Nearly everything until the first token of the model, one to two seconds. The rest together is under 200 milliseconds.

---

**Question 2: What would you check first in a review of somebody else's service?**

**Answer:** In the order of damage: rights at every access to data, secrets in the code, injections. Then data loss: transactions, idempotency, backups. Then stability: timeouts, retries, limits, blocking calls. Then operation: logs, metrics, health checks, tests. Style last, and that's done by a tool. I explain what can happen, and suggest a solution, instead of only criticising.

**Why it matters:** Priorities show experience.

**Real example:** In the first review of a service, I'd overlooked a missing check of rights and noted down twelve matters of style. Since then, I have a list.

**Follow-up:** How do you deal with AI-generated code in a review? **Answer:** Exactly the same, only with more attention to invented functions, missing edge cases and tests that check nothing.

### More questions, short answers

1. **What does `git rebase` do?** Replays your commits on a new basis. Not on shared branches.
2. **What's a health check?** An endpoint that says whether the instance may receive traffic.
3. **What's a migration?** A versioned change to the database schema.
4. **What's connection pooling?** Reusing open database connections instead of opening a new one each time.

## Quick revision

- Rights, then data, then stability, then operation, then style.
- "When" belongs to every answer.
- SQL from memory: latest per group, running total, second highest.
- Half of the interview is backend.

## Quick self-check

1. Write "the latest message of each conversation" without looking.
2. Why is `requests.post` in `async def` a problem?
3. Which three questions from this list couldn't you answer aloud?

<details>
<summary>Answers</summary>

1. `row_number() OVER (PARTITION BY conversation ORDER BY day DESC)` and then keep number 1.
2. It blocks the event loop, so that all the other requests of the process wait.
3. Open the linked notes for exactly these three today.

</details>

## Resources

- [FastAPI documentation](https://fastapi.tiangolo.com/): the tutorial covers half of the API questions
- [PostgreSQL exercises](https://pgexercises.com/): SQL tasks with solutions
- [OWASP: API security top 10](https://owasp.org/API-Security/editions/2023/en/0x11-t10/): the most frequent holes

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Preparing for interviews.

**Previous:** [2: Question bank: LLMs, RAG, agents and evals](02_ai_question_bank.md) · **Next:** [4: Talking about projects and behaviour](04_project_and_behavioural.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2016_interview_preparation/topic_01_interview_topics/03_backend_question_bank.md)*
