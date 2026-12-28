# Exercises for Topic 3: Evals in production

[All topics](../../README.md)

**Sub-topics:** [7: Evals in CI](../07_evals_in_ci.md) · [8: Tracing and monitoring](../08_tracing_and_monitoring.md) · [9: A/B tests and user feedback](../09_ab_tests_and_feedback.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | Evals in a pull request | [7](../07_evals_in_ci.md) | [`ex1.md`](ex1.md), [`evals.yml`](evals.yml), [`gate.py`](gate.py), [`test_gate.py`](test_gate.py) | to do |
| Exercise 2 | See inside | [8](../08_tracing_and_monitoring.md) | [`ex2.py`](ex2.py), [`docker-compose.yml`](docker-compose.yml), [`ex2.md`](ex2.md) | to do |
| Exercise 3 | Numbers and alarms | [8](../08_tracing_and_monitoring.md) | [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py), [`ex3.md`](ex3.md) | to do |
| Exercise 4 | Plan and evaluate an A/B test | [9](../09_ab_tests_and_feedback.md) | [`ex4.py`](ex4.py), [`test_ex4.py`](test_ex4.py), [`ex4.md`](ex4.md) | to do |
| Bonus | From feedback to a repair | [8](../08_tracing_and_monitoring.md), [9](../09_ab_tests_and_feedback.md), [2](../../topic_01_measuring_quality/02_eval_datasets.md) | [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: Evals in a pull request

**File:** [`ex1.md`](ex1.md), [`evals.yml`](evals.yml), [`gate.py`](gate.py), [`test_gate.py`](test_gate.py) · **Sub-topics:** [7](../07_evals_in_ci.md)

Make it impossible to break your assistant without anybody noticing.

**The full task**

```text
1. A GitHub workflow that runs when prompts, code of the assistant or cases change.
2. 30 to 40 selected cases, in parallel, with a cache, with a cost limit that stops the program.
3. gate.py: hard limits, comparison with main, minimum. Tests for: better, worse by chance, clearly worse, hard
   violation, 10 percent network errors.
4. A comment in the pull request that's updated, with quality, cost, p95 and the broken cases.
5. Three pull requests as proof: an improvement, a harmless change, and one that breaks a source.
```

**Hints**

- You can store the results of main as an artifact or as a file, and don't have to calculate them every time.
- Without an API key in the repository: use a fake model that depends on the prompt. The process is the same.

**Expected result**

- The third pull request is blocked, and the comment names the case.

---

## Exercise 2: See inside

**File:** [`ex2.py`](ex2.py), [`docker-compose.yml`](docker-compose.yml), [`ex2.md`](ex2.md) · **Sub-topics:** [8](../08_tracing_and_monitoring.md)

Equip your RAG system with traces.

**The full task**

```text
1. A span for each step with OpenTelemetry, with the gen_ai names in one module.
2. Attributes: version, tokens, cache, costs, hits with scores, stop reason, session.
3. Send them to Langfuse or Phoenix (locally or as a free account) or to Jaeger.
4. A function safe() that cleans contents before they leave the program. Tests for it.
5. Switch off the receiver. The assistant must work on without delay. Prove it with a measurement.
6. In ex2.md: a trace that surprised you, and what you changed because of it.
```

**Hints**

- `BatchSpanProcessor` sends in the background.
- Traces of streaming answers only end when the last piece has been sent.

**Expected result**

- For any answer, you can find the prompt and the passages in less than a minute.

---

## Exercise 3: Numbers and alarms

**File:** [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py), [`ex3.md`](ex3.md) · **Sub-topics:** [8](../08_tracing_and_monitoring.md)

Calculate from raw traces what's shown in a dashboard, and raise useful alarms.

**The full task**

```text
1. Generate 14 days of invented traces (5,000 per day, with a daily rhythm). Build in 4 incidents: slower from
   day 6, cache stops working on day 8, index half empty on day 11, one user with 3,000 requests on day 13.
2. Per hour: number, error rate, p50, p95, cost, share from the cache, share without hits.
3. Alarms with a minimum number and a comparison with the previous week.
4. Your alarms should find all 4 incidents, with at most 2 false alarms in 14 days.
5. For each alarm in ex3.md: what does it mean, where do I look first, what do I do?
```

**Hints**

- DuckDB or Pandas are enough. Calculate percentiles from the raw values and not from the hourly ones.

**Expected result**

- 4 of 4 found, and you know after how many minutes each time.

---

## Exercise 4: Plan and evaluate an A/B test

**File:** [`ex4.py`](ex4.py), [`test_ex4.py`](test_ex4.py), [`ex4.md`](ex4.md) · **Sub-topics:** [9](../09_ab_tests_and_feedback.md)

Plan a test on one page, simulate it, and evaluate it.

**The full task**

```text
1. ex4.md, before programming: hypothesis, main measure, three guards, number of users, duration, when you'd
   stop early.
2. group(user, experiment), with tests: stable, evenly distributed, independent of a second experiment.
3. Simulate 14 days with a true improvement of 2 points. Evaluate: interval, p-value, division.
4. Simulate 1,000 such tests. How often is the improvement found? And with no improvement, how often a wrong one?
   And if you look every day?
5. Build in a mistake: 5 percent of the slow requests of B aren't counted. Does your check of the division find it?
```

**Hints**

- numpy's `rng.binomial` replaces millions of single random numbers.

**Expected result**

- About 80 percent found if the number was calculated properly, about 5 percent false ones, and clearly more with daily looks.

---

## Bonus: From feedback to a repair

**File:** [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) · **Sub-topics:** [8](../08_tracing_and_monitoring.md), [9](../09_ab_tests_and_feedback.md), [2](../../topic_01_measuring_quality/02_eval_datasets.md)

Close the circle: signals from use turn into cases automatically.

**The full task**

```text
1. Collect thumbs with a reason, repeated questions, and requests for a person, connected with the trace ID.
2. Every night: group negative cases by similarity (embeddings), name each group with a model, count them.
3. For each group, a suggestion for an eval case: input without personal data, what was expected, trace.
4. A person approves with one key. Approved ones land in cases.jsonl as a pull request.
5. A weekly report on half a page: the three largest groups, new ones, ones that have disappeared.
```

**Hints**

- The approval is important. Without it, the dataset fills up with misunderstandings.

**Expected result**

- A report that a product manager reads voluntarily.
