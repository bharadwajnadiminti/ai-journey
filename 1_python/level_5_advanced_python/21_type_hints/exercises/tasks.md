# Exercises for Topic 21: Type hints

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Type hints and a tool registry | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | Add the hints | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | One Protocol, three models | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Only what's allowed | [`ex4.py`](ex4.py) | to do |
| Bonus | A checker at runtime | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: Type hints and a tool registry

**File:** [`ex1.py`](ex1.py)

Build a registry for tools with complete type hints, including a Protocol for the model.

The full task, with all the details and the starting data, is in the file.

---

## Exercise 2: Add the hints

**File:** [`ex2.py`](ex2.py)

1. Add type hints to all the functions below, for the arguments and the return value.
2. Don't change the code itself.
3. Run mypy --strict ex2.py until it reports no errors.
4. One function has a real bug that the hints bring to light. Describe it in a comment and repair it.

**Hints**

- pip install mypy
- What does find return if nothing fits?

**You're done when**

- mypy reports: Success: no issues found

---

## Exercise 3: One Protocol, three models

**File:** [`ex3.py`](ex3.py)

1. Write a Protocol Embedder with the method embed(texts: list[str]) -> list[list[float]].
2. Write two classes that fit it without inheriting: LengthEmbedder (length and number of words) and VowelEmbedder (number of each vowel).
3. Write a wrapper CachedEmbedder that takes any Embedder and fits the Protocol itself. It only passes on texts that it doesn't know yet.
4. Write index(texts, embedder: Embedder) -> dict[str, list[float]] and use it with all three.
5. Write a class with a wrong method and see what mypy says about it. Copy the message into a comment.

**Hints**

- The wrapper has to return the vectors in the order of the texts.

**You're done when**

- mypy accepts the three right ones and refuses the wrong one.

---

## Exercise 4: Only what's allowed

**File:** [`ex4.py`](ex4.py)

1. Write make_message(role, content) in which role can only be "system", "user" or "assistant", with Literal.
2. mypy finds make_message("usr", "Hi"). Python doesn't. So also check it at runtime and raise a ValueError.
3. Don't write the allowed roles a second time for this check.
4. Write a type name History for a list of messages, and count_roles(history: History) -> dict[Role, int].

**Hints**

- typing.get_args(Role) returns the allowed values as a tuple.

**You're done when**

- If a fourth role is added, you change exactly one line.

---

## Bonus: A checker at runtime

**File:** [`bonus.py`](bonus.py)

1. Write a decorator checked that checks the arguments of a function against its type hints when it's called.
2. It supports str, int, float, bool, X | None, and list[...] of these.
3. A wrong type raises a TypeError with the name of the argument, the expected type and the type received.
4. Unknown hints are skipped, not reported.
5. Explain in a comment why you'd use Pydantic for this in a real project.

**Hints**

- inspect.signature(function).bind(*args, **kwargs).arguments gives you names and values.
- typing.get_origin and typing.get_args take a hint apart. For X | None, get_origin is types.UnionType.

**You're done when**

- search(query=5) and search("x", limit="3") give a clear error, and search("x", limit=None) works.
