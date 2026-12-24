# Exercises for Topic 19: Decorators

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Three decorators | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | Check the arguments | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | A cache that expires | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Your own mini framework | [`ex4.py`](ex4.py) | to do |
| Bonus | A caching, rate-limited, streaming model | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: Three decorators

**File:** [`ex1.py`](ex1.py)

Write a decorator that logs, one that counts, and one that repeats and has a setting.

The full task, with all the details and the starting data, is in the file.

---

## Exercise 2: Check the arguments

**File:** [`ex2.py`](ex2.py)

1. Write a decorator not_empty. It raises a ValueError if one of the text arguments is empty or contains only spaces.
2. It checks arguments by position and by name. Other types are ignored.
3. The message contains the name of the function.
4. Use it on two functions with different arguments.
5. Show that __name__ and __doc__ are kept.

**Hints**

- Go through [*args, *kwargs.values()].
- isinstance(value, str) and not value.strip()

**You're done when**

- summarise("  ") gives an error that names "summarise", and summarise("text", max_words=0) works.

---

## Exercise 3: A cache that expires

**File:** [`ex3.py`](ex3.py)

1. Write a decorator with a setting: cache_for(seconds).
2. For the same arguments, the stored result is returned until it's older than `seconds`.
3. The wrapper gets the method clear(), which empties the cache.
4. Show with a counter that the function runs again after the time is over.

**Hints**

- Store (time, result) for each key. The key can be (args, tuple(sorted(kwargs.items()))).
- time.monotonic() is the right clock for this.
- A function can have attributes: wrapper.clear = ...

**You're done when**

- Three calls with a pause of 0.15 s before the last one, and cache_for(0.1): the function runs twice.

---

## Exercise 4: Your own mini framework

**File:** [`ex4.py`](ex4.py)

1. Write a class App with a dict of routes and two decorators as methods: get(path) and post(path).
2. app.handle("GET", "/health") finds the right function and returns its result.
3. An unknown address returns {"error": "not found"}, and a wrong method for a known path returns {"error": "method not allowed"}.
4. The decorator returns the function unchanged, so that it can still be called normally.
5. app.handle("POST", "/chat", question="What is RAG?") passes the named arguments on.

**Hints**

- Use (method, path) as the key.
- get(path) returns a decorator. That's the same shape as retry(times).

**You're done when**

- All five points are shown with one example each. You've now built the basic idea of FastAPI.

---

## Bonus: A caching, rate-limited, streaming model

**File:** [`bonus.py`](bonus.py)

Combine a cache on disk, a limit on calls per second, a generator and a context manager.

The full task, with all the details and the starting data, is in the file.
