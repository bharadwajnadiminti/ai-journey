# Exercises for Topic 1: How LLMs work and first calls

[All topics](../../README.md)

**Sub-topics:** [1: How LLMs work](../01_how_llms_work.md) · [2: Calling LLM APIs](../02_calling_llm_apis.md) · [3: Tokens, cost and latency](../03_tokens_cost_latency.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | A tiny language model | [1](../01_how_llms_work.md) | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | One interface, three models | [2](../02_calling_llm_apis.md) | [`ex2.py`](ex2.py), [`test_ex2.py`](test_ex2.py) | to do |
| Exercise 3 | What will it cost? | [3](../03_tokens_cost_latency.md) | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Measure two models | [3](../03_tokens_cost_latency.md), [2](../02_calling_llm_apis.md) | [`ex4.py`](ex4.py), [`ex4.md`](ex4.md) | to do |
| Bonus | Tokens under the microscope | [1](../01_how_llms_work.md), [3](../03_tokens_cost_latency.md) | [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: A tiny language model

**File:** [`ex1.py`](ex1.py) · **Sub-topics:** [1](../01_how_llms_work.md)

Extend the small model from the notes until you can see with your own eyes why large ones invent things.

**The full task**

```text
1. Train on at least 30 sentences that you write yourself (rules of a company, for example).
2. train(texts, n): looks at the last n words instead of only one. Compare n = 1, 2 and 3.
3. generate(start, temperature, seed) with the temperature from the notes.
4. Generate 200 sentences for each n, and count:
     a) how many appear word for word in the training
     b) how many are new and right
     c) how many are new and wrong (a small hallucination)
5. Print a table with n, a, b, c, and explain in a comment what happens when n gets larger.
```

**Hints**

- As a key for `n` words, use a tuple: `tuple(words[-n:])`.
- What does the model do if it has never seen the last n words? Decide on something, and write it down.

**Expected result**

- With a larger n, more is copied and less is invented. You can say in one sentence why a large model needs both.

---

## Exercise 2: One interface, three models

**File:** [`ex2.py`](ex2.py), [`test_ex2.py`](test_ex2.py) · **Sub-topics:** [2](../02_calling_llm_apis.md)

Write the thin layer that you'll use in all later projects.

**The full task**

```text
1. Reply (frozen dataclass): text, model, input_tokens, output_tokens, complete, duration_ms
2. An interface LLM with generate(messages, system, max_tokens)
3. Three implementations: one real provider (or Ollama on your computer), FakeLLM with a list of
   answers, and LoggingLLM, which wraps another one and writes one JSON line per call
   (purpose, model, tokens, duration, complete; NOT the content)
4. A chat in the terminal with history. /cost shows the tokens so far, /new begins a new conversation.
5. If an answer was cut off, the user sees this.
Test 1 to 4 with FakeLLM: at least 8 tests, without any network.
```

**Hints**

- `LoggingLLM(inner)` has the same methods as `inner` and calls it.
- For Ollama: the `openai` library with `base_url="http://localhost:11434/v1"`.

**Expected result**

- Changing the provider is one line. The tests take less than a second.

---

## Exercise 3: What will it cost?

**File:** [`ex3.py`](ex3.py) · **Sub-topics:** [3](../03_tokens_cost_latency.md)

Calculate the costs of three real projects, and find the largest item in each.

**The full task**

```text
Write cost_report(steps, prices), where a step has: name, calls per month, input tokens, cached tokens,
output tokens, model, batch yes or no. It prints costs and shares, sorted, and the total.

a) Chat assistant: 3,000 users, 4 questions per working day, rewriting + answer + title
b) Contracts: 20,000 documents once, 12 pages each, extraction into fields, 10 percent twice
c) Agent: 500 tasks a day, 14 steps on average, 2,000 tokens at the start, 1,200 more per step

1. Look up current prices and write the date next to them.
2. For each project: total, costs per useful unit (question, contract, task), the largest item.
3. Two measures for each project, and calculate what they bring.
4. In (c): how does the total change with 7 and with 28 steps? Explain it.
```

**Hints**

- An A4 page has about 600 tokens.
- In (c), the whole history is sent again with each step.

**Expected result**

- Three tables, and for each project, one sentence that you could say to a manager.

---

## Exercise 4: Measure two models

**File:** [`ex4.py`](ex4.py), [`ex4.md`](ex4.md) · **Sub-topics:** [3](../03_tokens_cost_latency.md), [2](../02_calling_llm_apis.md)

Compare two models with your own numbers instead of a ranking.

**The full task**

```text
1. Choose two models: a small and a large one, from a provider or from Ollama.
2. 15 questions of three kinds: 5 easy (classify), 5 medium (summarise a text in 2 sentences),
   5 difficult (find a contradiction in two paragraphs).
3. Per call: time to first token, total time, tokens per second, tokens, costs, complete or not.
   Call each question 3 times.
4. Note for every answer: good, acceptable or wrong. Decide before you see which model it's from.
5. In ex4.md: a table with p50 and p95, the quality per kind, and your recommendation for each.
```

**Hints**

- For point 4: mix the answers with `random.shuffle`, and keep the solution in a separate file.
- Set a spending limit first. 90 short calls cost a few cents with small models.

**Expected result**

- A recommendation such as "small for easy and medium, large for difficult", supported by your numbers.

---

## Bonus: Tokens under the microscope

**File:** [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) · **Sub-topics:** [1](../01_how_llms_work.md), [3](../03_tokens_cost_latency.md)

Find out how differently the same content is divided.

**The full task**

```text
1. Count the tokens of the same content in: English, Hindi (or your first language), German, Python
   code, JSON with indentation, compact JSON, CSV, and a Markdown table.
2. For each: characters per token. Draw a bar chart in the terminal.
3. Build your own byte-pair encoding: start with single characters and join the most frequent
   neighbouring pair 200 times. Print the 20 longest tokens that arise from an English text.
4. In bonus.md: what follows for the costs of an assistant in Hindi, and for the format in which you
   give tables to a model?
```

**Hints**

- For counting: `count_tokens` of a provider, `tiktoken`, or a tokenizer from Hugging Face.
- For 3: `Counter(zip(tokens, tokens[1:]))`.

**Expected result**

- Your own encoding finds pieces such as " the" and "ing". You can say by which factor a language is more expensive than English.
