# Exercises for Topic 15: Inheritance and composition

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Swappable fake LLMs | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | A required method | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | From inheritance to composition | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Layers around a model | [`ex4.py`](ex4.py) | to do |
| Bonus | EvalRunner | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: Swappable fake LLMs

**File:** [`ex1.py`](ex1.py)

Write a base class and three models that all have the same method, and use them in one loop.

The full task, with all the details and the starting data, is in the file.

---

## Exercise 2: A required method

**File:** [`ex2.py`](ex2.py)

1. Write an abstract class BaseRetriever with the abstract method search(query, k).
2. It also has a normal method context(query, k), which joins the texts found with line breaks. It's the same for all.
3. Write KeywordRetriever (counts common words) and FixedRetriever (always returns the same texts, for tests).
4. Write a class without search and show the error when you create an object of it.

**Hints**

- from abc import ABC, abstractmethod
- context calls self.search, without knowing which class is behind it.

**You're done when**

- Both retrievers use the same context method, and the incomplete class can't be created.

---

## Exercise 3: From inheritance to composition

**File:** [`ex3.py`](ex3.py)

1. The class below inherits from list. Name three list methods in a comment that cause trouble here, and why.
2. Rewrite it with composition: the history HAS a list.
3. Only allow what makes sense: add, last(n), len() and going through it with for.
4. Show that the limit can't be bypassed any more.

**Hints**

- With the first version, try history.extend(["x"] * 100).
- __len__ and __iter__ can pass the work on to the inner list.

**You're done when**

- After 100 calls of add, there are exactly 5 messages.

---

## Exercise 4: Layers around a model

**File:** [`ex4.py`](ex4.py)

1. Write WithRetry(model, attempts) and WithLimit(model, max_calls). Both have generate(prompt).
2. WithRetry repeats after a ConnectionError. WithLimit raises a RuntimeError after max_calls calls.
3. Combine both around FlakyModel, once in each order.
4. Explain in a comment why the order matters for the number of calls that are counted.

**Hints**

- Neither of the classes inherits from anything. They keep the model in self.model.

**You're done when**

- In one order, a retry counts towards the limit, and in the other one it doesn't.

---

## Bonus: EvalRunner

**File:** [`bonus.py`](bonus.py)

Write an evaluation that has a model and test cases, and find the better one of two models.

The full task, with all the details and the starting data, is in the file.
