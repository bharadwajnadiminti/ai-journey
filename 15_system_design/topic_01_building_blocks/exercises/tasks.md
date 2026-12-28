# Exercises for Topic 1: Building blocks

[All topics](../../README.md)

**Sub-topics:** [1: A method for design questions](../01_design_method.md) · [2: Scaling and load balancing](../02_scaling_and_load_balancing.md) · [3: Databases at scale](../03_databases_at_scale.md) · [4: Caching strategies](../04_caching_strategies.md) · [5: Queues and events](../05_queues_and_events.md) · [6: Reliability](../06_reliability.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | Estimating without a calculator | [1](../01_design_method.md), [3](../03_databases_at_scale.md) | [`ex1.md`](ex1.md), [`check_estimates.py`](check_estimates.py) | to do |
| Exercise 2 | A load balancer in Python | [2](../02_scaling_and_load_balancing.md) | [`balancer.py`](balancer.py), [`backend.py`](backend.py), [`load_test.py`](load_test.py), [`test_ex2.py`](test_ex2.py), [`ex2.md`](ex2.md) | to do |
| Exercise 3 | A cache that doesn't lie | [4](../04_caching_strategies.md) | [`cache.py`](cache.py), [`test_ex3.py`](test_ex3.py), [`ex3.md`](ex3.md) | to do |
| Exercise 4 | Survive the outage | [6](../06_reliability.md), [5](../05_queues_and_events.md) | [`service.py`](service.py), [`chaos.py`](chaos.py), [`test_ex4.py`](test_ex4.py), [`runbook.md`](runbook.md) | to do |
| Bonus | A small distributed queue | [5](../05_queues_and_events.md), [3](../03_databases_at_scale.md) | [`queue.py`](queue.py), [`worker.py`](worker.py), [`test_bonus.py`](test_bonus.py), [`report.md`](report.md) | to do |

---

## Exercise 1: Estimating without a calculator

**File:** [`ex1.md`](ex1.md), [`check_estimates.py`](check_estimates.py) · **Sub-topics:** [1](../01_design_method.md), [3](../03_databases_at_scale.md)

Estimate first on paper, with round numbers. Only then write the program that checks you.

**The full task**

```text
Estimate for each system: requests per second (average and peak), storage per year, tokens and model costs per month.
1. An assistant for 3,000 employees, 5 questions per workday each.
2. A keyboard app with AI suggestions, 2 million users, 40 suggestions a day.
3. A service that writes minutes for 10,000 meetings of 45 minutes each per day.
4. An image search over 200 million photos with embeddings.
5. A coding assistant for 500 developers with agents that read 2 million tokens per task, 6 tasks a day.
For each one: write down the assumptions, take no longer than 5 minutes, then name the bottleneck in one sentence.
check_estimates.py calculates it exactly and shows by which factor you were off.
```

**Hints**

- A day has around 100,000 seconds. An hour of speech is around 9,000 words.
- Being off by a factor of 2 is good. By a factor of 10, one assumption was wrong. Find out which.

**Expected result**

- For at least two of the five, the bottleneck is the model bill or the provider's limit and not a server.

---

## Exercise 2: A load balancer in Python

**File:** [`balancer.py`](balancer.py), [`backend.py`](backend.py), [`load_test.py`](load_test.py), [`test_ex2.py`](test_ex2.py), [`ex2.md`](ex2.md) · **Sub-topics:** [2](../02_scaling_and_load_balancing.md)

Small, but real: with processes that you can switch off.

**The full task**

```text
1. backend.py: FastAPI service that answers after a random time (90% short, 10% ten times as long). Start 4 of them.
2. balancer.py with FastAPI and httpx: passes on requests, including streaming.
3. Methods: round robin, two random ones, least running requests. Can be switched over.
4. Health checks every 2 seconds. A backend that fails twice gets nothing more, and comes back after two successes.
5. If a backend dies during a request that hasn't sent anything yet, try another one, once.
6. load_test.py: p50, p95, p99 for each method, and the number of errors when you kill a backend in the middle.
```

**Hints**

- For streaming: `client.send(request, stream=True)` and a `StreamingResponse`.

**Expected result**

- A table in which least running requests has the best p99, and 0 to very few errors when a backend is killed.

---

## Exercise 3: A cache that doesn't lie

**File:** [`cache.py`](cache.py), [`test_ex3.py`](test_ex3.py), [`ex3.md`](ex3.md) · **Sub-topics:** [4](../04_caching_strategies.md)

Build a cache layer for an AI service, with Redis or a dictionary as the storage.

**The full task**

```text
1. cached(key_parts, ttl, load): asynchronous, with a key from everything that influences the result.
2. Single flight: 500 simultaneous requests, one calculation.
3. Stale while revalidate: up to an hour after expiry, the old value is delivered and renewed in the background.
4. TTL with +-10% randomness. Errors aren't stored. "Doesn't exist" is stored for 30 seconds.
5. If the storage fails, everything continues without a cache, with at most 20 simultaneous calculations.
6. Tests for each point, among them: two tenants with the same question never get the same entry.
7. Numbers: hit rate, average and p95 for a skewed distribution of questions with 3 cache sizes.
```

**Hints**

- For tests with time, hand over a clock as a parameter instead of using `sleep`.

**Expected result**

- All tests run in under 5 seconds.

---

## Exercise 4: Survive the outage

**File:** [`service.py`](service.py), [`chaos.py`](chaos.py), [`test_ex4.py`](test_ex4.py), [`runbook.md`](runbook.md) · **Sub-topics:** [6](../06_reliability.md), [5](../05_queues_and_events.md)

A small assistant with three dependencies that you break on purpose.

**The full task**

```text
1. service.py: question -> search -> model -> answer. Dependencies as interchangeable functions, with simulated times.
2. Build in: timeouts with a common remaining time, one retry with jitter, circuit breaker, bulkhead, fallbacks (second model, results without an answer).
3. chaos.py switches on: 30% errors, 20 seconds of delay, complete failure, empty answers, answers in the wrong format.
4. For each disturbance, 500 requests: share of useful answers, share of limited answers, p95.
5. Set an SLO and calculate how much of the monthly error budget a disturbance of 20 minutes uses up.
6. runbook.md: for each alarm, what does one see, what does one do first?
```

**Hints**

- Empty and wrongly formatted answers have to count as errors, or the breaker won't notice anything.

**Expected result**

- With every disturbance, at least 95% of the requests get something useful, and the p95 stays under your limit.

---

## Bonus: A small distributed queue

**File:** [`queue.py`](queue.py), [`worker.py`](worker.py), [`test_bonus.py`](test_bonus.py), [`report.md`](report.md) · **Sub-topics:** [5](../05_queues_and_events.md), [3](../03_databases_at_scale.md)

Build a queue on PostgreSQL or SQLite that keeps its promises.

```text
1. Put in, take out with visibility, confirm, extend, retry with growing waiting times, dead letter queue.
2. Fair by tenant, with priorities, and an upper limit of simultaneous jobs per tenant.
3. Several workers as processes. Kill them at random during the work (kill -9).
4. Proof with 5,000 jobs: none is lost, and the effect of each one is there exactly once.
5. Outbox: a job and the matching data are created in one transaction.
6. Measure: jobs per second with 1, 4 and 16 workers. Where's the limit, and why?
```

**Expected result**

- A test that kills workers for a minute and checks all 5,000 effects at the end.
