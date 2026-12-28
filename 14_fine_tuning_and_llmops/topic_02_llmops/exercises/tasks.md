# Exercises for Topic 2: LLMOps

[All topics](../../README.md)

**Sub-topics:** [5: Quantization](../05_quantization.md) · [6: Serving models with vLLM](../06_serving_with_vllm.md) · [7: The LLMOps lifecycle](../07_llmops_lifecycle.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | Quantization, measured | [5](../05_quantization.md) | [`quant.py`](quant.py), [`test_ex1.py`](test_ex1.py), [`measure.py`](measure.py), [`ex1.md`](ex1.md) | to do |
| Exercise 2 | A server under load | [6](../06_serving_with_vllm.md) | [`simulate.py`](simulate.py), [`load_test.py`](load_test.py), [`test_ex2.py`](test_ex2.py), [`ex2.md`](ex2.md) | to do |
| Exercise 3 | A prompt register | [7](../07_llmops_lifecycle.md) | [`registry.py`](registry.py), [`app.py`](app.py), [`test_ex3.py`](test_ex3.py) | to do |
| Exercise 4 | The model is being switched off | [7](../07_llmops_lifecycle.md), [1](../../../08_evals_and_observability/topic_01_measuring_quality/01_why_evals.md) | [`migrate.py`](migrate.py), [`report.md`](report.md) | to do |
| Bonus | Find the drift | [7](../07_llmops_lifecycle.md), [8](../../../08_evals_and_observability/topic_03_evals_in_production/08_tracing_and_monitoring.md) | [`generate.py`](generate.py), [`monitor.py`](monitor.py), [`test_bonus.py`](test_bonus.py), [`report.md`](report.md) | to do |

---

## Exercise 1: Quantization, measured

**File:** [`quant.py`](quant.py), [`test_ex1.py`](test_ex1.py), [`measure.py`](measure.py), [`ex1.md`](ex1.md) · **Sub-topics:** [5](../05_quantization.md)

First with your own code, then with a real model.

**The full task**

```text
1. quantize and dequantize with any number of bits, symmetrically, per matrix, per row or per group.
2. Tests: 8 bits have an error under 2% on bell-shaped weights, an outlier only harms its own group.
3. Take the weights of a small model from the Hub. Error for each layer with 8, 4 and 3 bits. Which layers are sensitive?
4. Put the quantized weights back into the model and measure the perplexity on 50 texts: 16, 8, 4, 3 bits, per matrix and per group of 32.
5. measure.py: the same questions to a 4-bit and an 8-bit version, locally with Ollama or llama.cpp.
   Memory, tokens per second and accuracy with 50 questions of your own.
```

**Hints**

- For point 4, it's enough to replace `weight.data` with the value rounded and calculated back.

**Expected result**

- A table: per matrix with 4 bits, the model breaks. Per group, it remains usable.

---

## Exercise 2: A server under load

**File:** [`simulate.py`](simulate.py), [`load_test.py`](load_test.py), [`test_ex2.py`](test_ex2.py), [`ex2.md`](ex2.md) · **Sub-topics:** [6](../06_serving_with_vllm.md)

Understand continuous batching by building it, and then measure a real server.

**The full task**

```text
1. simulate.py: requests arrive at random times, with random input and output lengths. A server with N places and limited cache memory.
   Two strategies: static and continuous.
2. Output: throughput, TTFT at p50 and p95, ITL, average use of the places.
3. Tests: no request is lost, the cache limit is never exceeded, continuous is never slower than static in throughput.
4. Raise the arrival rate step by step. At which point does the p95 of the TTFT tip over? Draw it as a text diagram.
5. load_test.py with httpx and asyncio against any server with the OpenAI interface (vLLM, Ollama, llama.cpp), streaming, with 1, 4, 16 users.
6. Work out: how many conversations fit onto a card with 24 GB, for a model of your choice, with 4,000 and 32,000 tokens?
```

**Hints**

- Measure TTFT at the first piece with content and not at the first line.

**Expected result**

- You can name the capacity: "x requests per second with a p95 TTFT under 2 seconds".

---

## Exercise 3: A prompt register

**File:** [`registry.py`](registry.py), [`app.py`](app.py), [`test_ex3.py`](test_ex3.py) · **Sub-topics:** [7](../07_llmops_lifecycle.md)

Build the register from the note as a small service with a database.

**The full task**

```text
1. FastAPI and PostgreSQL or SQLite: create a version, read, compare two versions, set a label, history.
2. Versions can't be changed or deleted.
3. "production" only with evals, only through a second person, only without a step backwards of more than 1 point.
4. A client with a cache of 60 seconds and a built-in fallback, in case the service fails.
5. Rollback with one call, in under a second.
6. Every trace of your assistant carries the release ID (code, prompt, model, settings, index).
```

**Hints**

- The rules belong into the database or the service, not into the interface.

**Expected result**

- At least 12 tests, among them: service switched off and the assistant answers nevertheless.

---

## Exercise 4: The model is being switched off

**File:** [`migrate.py`](migrate.py), [`report.md`](report.md) · **Sub-topics:** [7](../07_llmops_lifecycle.md), [1](../../../08_evals_and_observability/topic_01_measuring_quality/01_why_evals.md)

Play through a change of model, with one of your own projects.

**The full task**

```text
1. Inventory: where are models called? Write a script that finds all model names in the repository.
2. Choose a successor and a cheaper model.
3. Run the evals: old model, successor with the old prompt, successor with a prompt cut by half, cheaper model.
4. Table: accuracy with uncertainty, costs per 1,000 calls, p95, share of format errors.
5. Read 15 cases in which old and new differ. Group them.
6. A plan for the rollout with steps, limits for stopping and the way back.
```

**Hints**

- Think of the judge: if it also changes, first calibrate it on old answers.

**Expected result**

- A report of one page that a manager can use to decide.

---

## Bonus: Find the drift

**File:** [`generate.py`](generate.py), [`monitor.py`](monitor.py), [`test_bonus.py`](test_bonus.py), [`report.md`](report.md) · **Sub-topics:** [7](../07_llmops_lifecycle.md), [8](../../../08_evals_and_observability/topic_03_evals_in_production/08_tracing_and_monitoring.md)

Simulate three months of operation, hide changes in it, and find them again.

```text
1. generate.py: 90 days with 300 requests each: topic, language, length, search score, refusal, feedback, costs, release ID.
2. Hidden in it: a new topic from day 40, a slow fall of the search score from day 55, a bad release on day 70, a more expensive prompt from day 80.
3. monitor.py checks every day with a sliding window and reports what's noticeable, with the affected group.
4. Test: all four are found, on average within 5 days. On 90 quiet days, at most 2 false alarms.
5. For each alarm, print 10 suitable conversations to read.
```

**Expected result**

- A table: change, begun on, found on, by which signal.
