# Exercises for Topic 2: Structure, data and tests

[All topics](../../README.md)

**Sub-topics:** [5: Dependencies and project structure](../05_dependencies_and_structure.md) · [6: Database and pagination](../06_database_and_pagination.md) · [7: Testing APIs](../07_testing_apis.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | From one file to a project | [5](../05_dependencies_and_structure.md) | [`ex1.md`](ex1.md) | to do |
| Exercise 2 | With a database | [6](../06_database_and_pagination.md) | [`ex2.py`](ex2.py), [`test_ex2.py`](test_ex2.py) | to do |
| Exercise 3 | Pages that don't jump | [6](../06_database_and_pagination.md) | [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py) | to do |
| Exercise 4 | Tests with a fake model | [7](../07_testing_apis.md), [5](../05_dependencies_and_structure.md) | [`ex4.py`](ex4.py), [`test_ex4.py`](test_ex4.py) | to do |
| Bonus | Find the gaps | [6](../06_database_and_pagination.md), [7](../07_testing_apis.md) | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: From one file to a project

**File:** [`ex1.md`](ex1.md) · **Sub-topics:** [5](../05_dependencies_and_structure.md)

Turn the articles API from the previous exercises into a project with a sensible structure.

**The full task**

```text
Create a folder ex1_project with: main, settings, dependencies, errors, api/, services/, adapters/ and tests/.

1. The routes contain no logic: read, call, answer.
2. services/ imports nothing from FastAPI. Prove it with a test that searches the files.
3. Settings with pydantic-settings; the start fails if API_KEY is missing.
4. current_user as a dependency on the router, not on each endpoint.
5. In the lifespan, a fake LLM client is created and closed at the end.
In ex1.md: the tree of folders, one sentence for each file, and what you'd have to change to switch
the provider of the model.
```

**Hints**

- Move first, improve afterwards. Run the tests after each step.
- If two files import each other, something is in the wrong layer.

**Expected result**

- The tests from the previous exercise run without changes to their content.

---

## Exercise 2: With a database

**File:** [`ex2.py`](ex2.py), [`test_ex2.py`](test_ex2.py) · **Sub-topics:** [6](../06_database_and_pagination.md)

Replace the dict with tables, and separate the data of the users.

**The full task**

```text
1. Tables conversations and messages (role, content, created_at) with SQLAlchemy.
2. POST /conversations, GET /conversations/{id}, POST /conversations/{id}/messages,
   DELETE /conversations/{id} (with its messages)
3. One single function loads a conversation of the logged-in user. All endpoints use it.
4. A test for every endpoint in which a second user tries to get in: always 404.
5. If storing the second of two messages fails, the first mustn't be stored either. Test it.
SQLite in memory is enough. Write down in a comment what you couldn't test with it.
```

**Hints**

- `ForeignKey(..., ondelete="CASCADE")`. SQLite only respects it after `PRAGMA foreign_keys=ON`.
- One `commit` at the end instead of one after every step.

**Expected result**

- If you remove the condition on the owner from the common function, at least four tests turn red.

---

## Exercise 3: Pages that don't jump

**File:** [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py) · **Sub-topics:** [6](../06_database_and_pagination.md)

Build paging with a cursor, and prove that it's better than an offset.

**The full task**

```text
1. GET /messages?limit=&cursor= : newest first, sorted by (created_at, id).
2. The answer contains items and next_cursor (null on the last page).
3. Fill in 1,000 messages. Every 10 have the same time.
4. Test: walk through all pages with limit 7. Every message appears exactly once.
5. Test: insert a new message after every page. Still, none of the old ones is missing or appears twice.
6. Do 5 with an offset as well, and count how many appear twice.
7. A damaged cursor gives 400, not 500.
```

**Hints**

- Get one row more than needed.
- In 4, compare the list of IDs with the set of IDs.

**Expected result**

- 0 duplicates with the cursor. With the offset, about 143, one for each page.

---

## Exercise 4: Tests with a fake model

**File:** [`ex4.py`](ex4.py), [`test_ex4.py`](test_ex4.py) · **Sub-topics:** [7](../07_testing_apis.md), [5](../05_dependencies_and_structure.md)

Write an endpoint that asks a model, and test everything that can happen, without calling one.

**The full task**

```text
POST /ask {question, conversation_id?}
  - loads the last 6 messages, builds the prompt, calls llm.generate, stores question and answer
  - 503 with Retry-After if the model isn't available; 502 for an empty answer

FakeLLM remembers its prompts and can answer, raise an exception, or answer differently in turn.

Tests:
1. The prompt contains the system rules, the history in the right order, and the question at the end.
2. Only the last 6 messages are included, even if there are 20.
3. Invalid input never reaches the model.
4. If the model fails, the question is stored with status "failed", but no answer.
5. Another user's conversation: 404, and the model isn't called.
6. Break the code on purpose in three places, and write down which test noticed it.
```

**Hints**

- `app.dependency_overrides[get_llm] = lambda: fake`, and clear it afterwards.
- For point 6: for example, turn the order of the history round.

**Expected result**

- All tests together take less than two seconds. Each of the three mistakes is noticed.

---

## Bonus: Find the gaps

**File:** [`bonus.py`](bonus.py) · **Sub-topics:** [6](../06_database_and_pagination.md), [7](../07_testing_apis.md)

This API works, and it has eight problems. Find them.

**The full task**

```text
1. Read bonus.py and list all the problems you find, with the consequence in one sentence each.
   Think of: rights, limits, injection, connections, error messages, response models, blocking code.
2. Write a test for each one that shows the problem (it's red).
3. Repair them one by one until all tests are green.
```

**Hints**

- Try `user=x' OR '1'='1`.
- Which status code does a note that doesn't exist return?

**Expected result**

- At least eight problems with a test each. All tests are green at the end.
