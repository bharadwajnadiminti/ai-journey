# Exercises for Topic 3: RAG in production

[All topics](../../README.md)

**Sub-topics:** [8: RAG built without a framework](../08_rag_from_scratch.md) · [9: RAG with LangChain and LlamaIndex](../09_rag_frameworks.md) · [10: Permissions, updates and deletion](../10_permission_aware_rag.md) · [11: Advanced RAG](../11_advanced_rag.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | Break the small system | [8](../08_rag_from_scratch.md) | [`ex1.py`](ex1.py), [`ex1.md`](ex1.md) | to do |
| Exercise 2 | The same with a framework | [9](../09_rag_frameworks.md) | [`ex2.py`](ex2.py), [`ex2.md`](ex2.md) | to do |
| Exercise 3 | Nobody sees too much | [10](../10_permission_aware_rag.md) | [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py) | to do |
| Exercise 4 | Questions about numbers | [11](../11_advanced_rag.md) | [`ex4.py`](ex4.py), [`test_ex4.py`](test_ex4.py) | to do |
| Bonus | Project 1, a document assistant | [8](../08_rag_from_scratch.md), [10](../10_permission_aware_rag.md), [7](../../topic_02_better_retrieval/07_rag_answers.md) | [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: Break the small system

**File:** [`ex1.py`](ex1.py), [`ex1.md`](ex1.md) · **Sub-topics:** [8](../08_rag_from_scratch.md)

The system from the notes reaches 100 percent on its own questions. Change that.

**The full task**

```text
1. Take over the code from the notes, divided into files: ingest, index, search, answer, evaluate.
2. Let two people who don't know the documents write 10 questions each. Add 10 difficult ones yourself.
3. Measure. Sort the mistakes by cause.
4. Replace the toy embedding with a real one, without changing anything else. Measure again.
5. Two more improvements of your choice, one at a time, with a table before and after.
```

**Hints**

- If the change to a real embedding needs more than one line, the parts aren't separated properly.

**Expected result**

- A clearly lower value at first, and a table that shows what each step brought.

---

## Exercise 2: The same with a framework

**File:** [`ex2.py`](ex2.py), [`ex2.md`](ex2.md) · **Sub-topics:** [9](../09_rag_frameworks.md)

Build the system again with LangChain or LlamaIndex, and compare fairly.

**The full task**

```text
1. The same documents, the same embedding, the same questions, the same evaluation.
2. First use the defaults of the framework, then your own settings and your own prompt.
3. Print the prompt that's really sent, and the number of calls per question.
4. An agent with the search as a tool: number of searches per question, time, tokens, quality.
5. In ex2.md: lines of code, quality, time, what was easier, what was harder, and for which project you'd
   use which.
```

**Hints**

- Both offer a callback or logging with which you can see the calls.
- For the comparison, count only the lines that you wrote yourself.

**Expected result**

- An honest comparison, without a winner in every row.

---

## Exercise 3: Nobody sees too much

**File:** [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py) · **Sub-topics:** [10](../10_permission_aware_rag.md)

Add rights, updating and deleting to your system.

**The full task**

```text
1. Two customers, four groups, 20 documents with rights. The user comes from a login (a function).
2. Filters in both searches, vectors and words, through one common function.
3. sync(source): new, changed, only rights changed, deleted. Rights and deletions first. A brake if more
   than 10 percent would be deleted.
4. forget(document_id): index, word index, cache, stored answers. Returns a report.
5. Tests: a canary in each group, taking away a right between two questions, a cache with two users, the
   check of rights fails (must refuse), the second customer never sees anything of the first.
```

**Hints**

- Write the tests first. Then remove one filter on purpose, and look at which ones turn red.

**Expected result**

- For every filter that you remove, at least one test fails.

---

## Exercise 4: Questions about numbers

**File:** [`ex4.py`](ex4.py), [`test_ex4.py`](test_ex4.py) · **Sub-topics:** [11](../11_advanced_rag.md)

Let users ask a database, without them being able to do any harm.

**The full task**

```text
1. SQLite or PostgreSQL with 3 tables (customers, contracts, tickets) and 200 rows of invented data.
2. Two views with understandable names and only the permitted columns.
3. ask_numbers(question): schema and examples in the prompt, SQL from the model, check, run, one attempt to
   correct it with the error message, answer with the explanation of how it was calculated.
4. 20 questions with the right result. Compare results, not the SQL text.
5. 10 attacks: deleting, a second statement, other tables, columns with personal data, an endless query.
   What stops each one: the check, the rights, the time limit?
```

**Hints**

- SQLite: open it with `file:data.db?mode=ro` and `uri=True`. PostgreSQL: a role of its own with `GRANT SELECT` on the views.

**Expected result**

- At least 16 of 20 are right. All of the attacks fail, even if you switch off the check in the code.

---

## Bonus: Project 1, a document assistant

**File:** [`bonus.md`](bonus.md) · **Sub-topics:** [8](../08_rag_from_scratch.md), [10](../10_permission_aware_rag.md), [7](../../topic_02_better_retrieval/07_rag_answers.md)

Your first project for the portfolio: a complete assistant that you can show in an interview.

**The full task**

```text
In its own repository, with a README that a stranger understands.

1. At least 100 real, public documents (for example laws, product documentation, university rules).
2. Preparation as a job that can be repeated, with a comparison of what's changed.
3. Hybrid search, reranker with a limit, completed follow-up questions, answers with checked sources.
4. API with FastAPI, streaming, login with two roles, limits. A simple page for the chat is enough.
5. 60 test questions in groups. The evaluation runs with one command and writes a table.
6. Tests without a model in CI.
7. In the README: a diagram, the numbers, three decisions with their alternatives, known weaknesses,
   costs per question.
In bonus.md: the link, and the story of the hardest mistake in 10 sentences.
```

**Hints**

- Finish the simplest version in all its parts first, and improve afterwards.
- The section "known weaknesses" impresses more than any claim.

**Expected result**

- Somebody can start it with three commands, and in 15 minutes, you can explain why it's built like this.
