# Exercises for Topic 2: AI system design

[All topics](../../README.md)

**Sub-topics:** [7: Design: a support chatbot](../07_design_chatbot.md) · [8: Design: enterprise search with permissions](../08_design_enterprise_search.md) · [9: Design: a document processing pipeline](../09_design_document_pipeline.md) · [10: Design: an LLM inference platform](../10_design_llm_inference.md) · [11: Design: a multi-tenant AI product](../11_design_multi_tenant_ai_saas.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | Three designs against the clock | [1](../../topic_01_building_blocks/01_design_method.md), [7](../07_design_chatbot.md) | [`design_1.md`](design_1.md), [`design_2.md`](design_2.md), [`design_3.md`](design_3.md), [`review.md`](review.md) | to do |
| Exercise 2 | Enterprise search in miniature | [8](../08_design_enterprise_search.md) | [`connectors.py`](connectors.py), [`index.py`](index.py), [`search.py`](search.py), [`test_ex2.py`](test_ex2.py), [`design.md`](design.md) | to do |
| Exercise 3 | Invoices with a check and a person | [9](../09_design_document_pipeline.md) | [`pipeline.py`](pipeline.py), [`rules.py`](rules.py), [`review.py`](review.py), [`evaluate.py`](evaluate.py), [`test_ex3.py`](test_ex3.py), [`report.md`](report.md) | to do |
| Exercise 4 | A gateway for several teams | [10](../10_design_llm_inference.md), [11](../11_design_multi_tenant_ai_saas.md) | [`gateway.py`](gateway.py), [`limits.py`](limits.py), [`usage.py`](usage.py), [`test_ex4.py`](test_ex4.py), [`ex4.md`](ex4.md) | to do |
| Bonus | Turn a design into a decision | [1](../../topic_01_building_blocks/01_design_method.md), [11](../11_design_multi_tenant_ai_saas.md) | [`design_doc.md`](design_doc.md), [`prototype.py`](prototype.py), [`load_test.py`](load_test.py), [`decision.md`](decision.md) | to do |

---

## Exercise 1: Three designs against the clock

**File:** [`design_1.md`](design_1.md), [`design_2.md`](design_2.md), [`design_3.md`](design_3.md), [`review.md`](review.md) · **Sub-topics:** [1](../../topic_01_building_blocks/01_design_method.md), [7](../07_design_chatbot.md)

40 minutes per design, with a clock, aloud. That's exactly what the interview is like.

**The full task**

```text
Design, one per day:
1. An assistant that helps doctors to find information in guidelines.
2. A service that translates live subtitles for video calls into 5 languages.
3. An AI function in an online shop that answers questions about products, 50 million visitors a month.
For each one, on one or two pages: questions and assumptions, estimate, interface, data, diagram (Mermaid), two things in depth with alternatives, weak points, evaluation, costs.
Record yourself. Listen to it the next day and write down in review.md: where was I silent, where did I not name a number, what did I forget?
```

**Hints**

- Keep to the times: 5 minutes of clarifying, 3 of estimating. Most people go deeper far too late.

**Expected result**

- The third design covers everything on your own list. The first one doesn't yet, and that's normal.

---

## Exercise 2: Enterprise search in miniature

**File:** [`connectors.py`](connectors.py), [`index.py`](index.py), [`search.py`](search.py), [`test_ex2.py`](test_ex2.py), [`design.md`](design.md) · **Sub-topics:** [8](../08_design_enterprise_search.md)

The critical parts of the design as working code: synchronisation and rights.

**The full task**

```text
1. Two simulated sources with 500 documents each: folders with groups, nested groups, versions, deletions.
2. A connector for each: everything, changes since a time, deletions, rights. Carries on after an interruption.
3. Index with hybrid search and rights in the filter. SQLite or PostgreSQL is enough.
4. Tests: a changed right without a new embedding, a deleted document disappears, a protection against mass deletion,
   30 people x 30 secret documents = 0 hits, a withdrawn group membership takes effect within the agreed time.
5. "No access" and "doesn't exist" look the same to the user.
6. design.md: what would be different with 50 million documents? At least five points with a reason.
```

**Hints**

- Resolve nested groups once at login, and test a cycle too (A in B, B in A).

**Expected result**

- All tests green, and you can explain in 5 minutes how a right gets from the source to the answer.

---

## Exercise 3: Invoices with a check and a person

**File:** [`pipeline.py`](pipeline.py), [`rules.py`](rules.py), [`review.py`](review.py), [`evaluate.py`](evaluate.py), [`test_ex3.py`](test_ex3.py), [`report.md`](report.md) · **Sub-topics:** [9](../09_design_document_pipeline.md)

A pipeline that knows when it doesn't know something.

**The full task**

```text
1. Create 100 invoices as PDF or text with a program: 10 suppliers, different layouts, 15 with planted problems (wrong sum, duplicate, new IBAN, not an invoice).
2. Pipeline with states in a database. Each step can be repeated, and the original is never changed.
3. Extraction with structured output, amounts as Decimal.
4. rules.py: sums, date, supplier, duplicate, bank details. One retry with the error message to the model.
5. A score from at least 3 signals. Curve: share automatic against share wrong. Choose the threshold by costs.
6. review.py: a list of the unsure cases, with only the unsure fields. Corrections go into the eval dataset.
```

**Hints**

- You know the right values, because you created the invoices yourself. So evaluating is free.

**Expected result**

- All 15 problems are found or go to a person. Changed bank details never go through automatically.

---

## Exercise 4: A gateway for several teams

**File:** [`gateway.py`](gateway.py), [`limits.py`](limits.py), [`usage.py`](usage.py), [`test_ex4.py`](test_ex4.py), [`ex4.md`](ex4.md) · **Sub-topics:** [10](../10_design_llm_inference.md), [11](../11_design_multi_tenant_ai_saas.md)

One place through which all model calls go. Many companies build exactly this first.

**The full task**

```text
1. FastAPI with the OpenAI interface for chat, with and without streaming. Behind it, two providers or local stand-ins.
2. Keys per team, stored as a hash. Aliases for models from a configuration.
3. Limits by tokens (token bucket), reserving and settling afterwards. 429 with Retry-After.
4. Usage events with a unique ID, evaluation by team, function and day. Monthly budget with a hint at 80% and a stop at 100%.
5. Switching over to the second provider on failure, with a circuit breaker.
6. Load test: one team sends 20 times as much. The p95 of the other teams changes by less than 20%.
```

**Hints**

- With streaming, the token numbers only come at the end. Test an interrupted stream too.

**Expected result**

- Your projects from earlier subjects run through the gateway if you only change `base_url`.

---

## Bonus: Turn a design into a decision

**File:** [`design_doc.md`](design_doc.md), [`prototype.py`](prototype.py), [`load_test.py`](load_test.py), [`decision.md`](decision.md) · **Sub-topics:** [1](../../topic_01_building_blocks/01_design_method.md), [11](../11_design_multi_tenant_ai_saas.md)

Choose a system that you'd really like to build, and write the document that a company would expect.

```text
1. Design document, 3 to 5 pages: problem, aims, non-aims, numbers, design, alternatives with reasons for rejecting them, risks, evaluation, rollout, costs.
2. Name the riskiest assumption. Build a prototype in one day that checks only this one.
3. Measure. Was the assumption right?
4. decision.md: build, build differently, or don't build. In 10 sentences.
5. Give the document to somebody and collect three questions that you hadn't thought of.
```

**Expected result**

- A document that you can show in an interview when they ask "tell me about a system that you designed".
