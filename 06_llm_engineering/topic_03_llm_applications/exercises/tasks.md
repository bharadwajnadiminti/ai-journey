# Exercises for Topic 3: Building LLM applications

[All topics](../../README.md)

**Sub-topics:** [8: Reliability and errors](../08_reliability_and_errors.md) · [9: Caching and model routing](../09_caching_and_model_routing.md) · [10: Images, PDFs and audio](../10_multimodal_input.md) · [11: Open models](../11_open_models.md) · [12: A first LLM application with simple evals](../12_first_llm_app_and_evals.md) · [13: A chat page with Streamlit](../13_streamlit_chat.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File |
|---|---|---|---|
| Exercise 1 | The robust client | [8](../08_reliability_and_errors.md) | [`ex1.py`](ex1.py), [`test_ex1.py`](test_ex1.py) |
| Exercise 2 | Save money without losing quality | [9](../09_caching_and_model_routing.md), [3](../../topic_01_llm_foundations/03_tokens_cost_latency.md) | [`ex2.py`](ex2.py), [`ex2.md`](ex2.md) |
| Exercise 3 | Documents of all kinds | [10](../10_multimodal_input.md), [6](../../topic_02_prompts_and_context/06_structured_output.md) | [`ex3.py`](ex3.py), [`ex3.md`](ex3.md) |
| Exercise 4 | Your own model at home | [11](../11_open_models.md), [12](../12_first_llm_app_and_evals.md) | [`ex4.py`](ex4.py), [`ex4.md`](ex4.md) |
| Bonus | A support assistant, complete | [12](../12_first_llm_app_and_evals.md), [8](../08_reliability_and_errors.md), [7](../../topic_02_prompts_and_context/07_tool_calling.md) | [`bonus.py`](bonus.py), [`test_bonus.py`](test_bonus.py), [`bonus.md`](bonus.md) |

---

## Exercise 1: The robust client

**File:** [`ex1.py`](ex1.py), [`test_ex1.py`](test_ex1.py) · **Sub-topics:** [8](../08_reliability_and_errors.md)

Extend your client so that it survives a bad day of the provider.

**The full task**

```text
RobustLLM(models, attempts, time_budget, breaker)

1. Repeats only temporary errors, with growing random pauses, and respects retry_after.
2. A time budget for the whole request, including pauses and the second model.
3. A circuit breaker for each model.
4. Falls back to the next model, and marks the answer as degraded.
5. The end reasons max_tokens and refusal are cases of their own, not successes.
Simulate a day: 1,000 calls. From 300 to 500, the main model fails completely; otherwise 2 percent of the
calls fail temporarily. Clock and sleep are passed in, so that it runs in a second.
Print: answered, degraded, failed, calls to the main model during the outage, p95 of the waiting time.
```

**Hints**

- A `FakeClock` with `now()` and `sleep(s)` that only counts up.
- Compare with and without the breaker.

**Expected result**

- With the breaker, only a few calls reach the main model during the outage, and the p95 stays small.

---

## Exercise 2: Save money without losing quality

**File:** [`ex2.py`](ex2.py), [`ex2.md`](ex2.md) · **Sub-topics:** [9](../09_caching_and_model_routing.md), [3](../../topic_01_llm_foundations/03_tokens_cost_latency.md)

Make an expensive application cheap, and prove at each step that it hasn't become worse.

**The full task**

```text
Starting point: a function that answers questions about a handbook of 6,000 tokens. The date is at the
top of the prompt, the whole handbook is always sent, and a large model answers everything.

1. 30 questions with key facts that must be in the answer. Measure quality, tokens, costs.
2. Rearrange the prompt for caching. Show with the usage numbers (or with a function that compares the
   common beginning of two prompts) how much can be reused.
3. A small model for easy questions, with rules for routing.
4. An answer cache for exactly the same questions. The key contains everything that's needed.
5. After each step, a row in ex2.md: measure, quality, costs per 1,000 questions, p95.
6. Which step would you leave out, and why?
```

**Hints**

- `os.path.commonprefix([a, b])` finds the common beginning.
- Without a real API, you can calculate the costs from the token counts.

**Expected result**

- At least 70 percent lower costs, with at most one more wrong answer.

---

## Exercise 3: Documents of all kinds

**File:** [`ex3.py`](ex3.py), [`ex3.md`](ex3.md) · **Sub-topics:** [10](../10_multimodal_input.md), [6](../../topic_02_prompts_and_context/06_structured_output.md)

Read a pile of mixed documents, and choose the right way for each page.

**The full task**

```text
1. Collect 10 documents: normal PDFs, one with a table, a scan (print something and photograph it), a
   screenshot, a crooked photo.
2. A function that decides per page: text, layout tool, or image to a model. Log the reason.
3. Extract from each document: kind, date, sender, amount (each may be null).
4. Compare two ways for the scan: OCR (for example Tesseract) and a model that sees.
5. In ex3.md: per document the way, costs, time, and whether each field is right. Which mistakes looked
   plausible?
Don't use documents with personal data of other people.
```

**Hints**

- `pypdf` returns the text of a page. Fewer than 50 characters is a sign of a scan.
- Reduce photos to 1,500 pixels first.

**Expected result**

- A table, and a rule for which way you'd choose in a project for which kind of document.

---

## Exercise 4: Your own model at home

**File:** [`ex4.py`](ex4.py), [`ex4.md`](ex4.md) · **Sub-topics:** [11](../11_open_models.md), [12](../12_first_llm_app_and_evals.md)

Run an open model and find out what it's good enough for.

**The full task**

```text
1. Calculate which size fits on your computer. Install Ollama and load a suitable model.
2. Run your ticket test set from the previous topic with it. Compare with an API model if you have one.
3. Adapt the prompt for the small model (shorter, one more example, forced format). Measure again.
4. Measure tokens per second and the memory used. How does this change with a prompt of 4,000 tokens?
5. In ex4.md: licence (what may you do, what not?), quality, speed, and a recommendation for a company
   with 50 employees that asks whether it should run a model itself.
```

**Hints**

- With little memory, take a model with 1 to 4 billion parameters.
- `ollama ps` shows how much memory is used.

**Expected result**

- An honest recommendation with a calculation, not a statement of belief.

---

## Bonus: A support assistant, complete

**File:** [`bonus.py`](bonus.py), [`test_bonus.py`](test_bonus.py), [`bonus.md`](bonus.md) · **Sub-topics:** [12](../12_first_llm_app_and_evals.md), [8](../08_reliability_and_errors.md), [7](../../topic_02_prompts_and_context/07_tool_calling.md)

Build the assistant from the notes for a subject of your own, and prepare it for going live.

**The full task**

```text
1. A subject that you know (a software, a club, your study programme): 15 help texts.
2. API with POST /suggest, GET /suggestions/{id} and POST /suggestions/{id}/decision
   (accepted, changed with the new text, rejected with a reason).
3. Checks as in the notes, fallback, limits per user, logs without contents.
4. 40 test cases, 5 of them attacks. An evaluation as a command, with a report per kind of check.
5. A page of statistics: share accepted, changed, rejected, most frequent reasons, costs per suggestion.
6. In bonus.md, the report to your manager: half a page, with no word about models.
```

**Hints**

- Take the structure from the FastAPI section: api, services, adapters.
- How much a person changed can be measured with `difflib.SequenceMatcher`.

**Expected result**

- Somebody else can start it with your README, run the evaluation, and understands the report.
