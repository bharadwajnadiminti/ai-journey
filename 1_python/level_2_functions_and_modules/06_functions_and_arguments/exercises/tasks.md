# Exercises for Topic 06: Functions and arguments

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Token helpers | [`ex1.py`](ex1.py) | solved and reviewed |
| Exercise 2 | Model router as a function | [`ex2.py`](ex2.py) | solved and reviewed |
| Exercise 3 | Prompt builder function | [`ex3.py`](ex3.py) | solved and reviewed |
| Exercise 4 | A wrapper that passes everything on | [`ex4.py`](ex4.py) | to do |
| Bonus | Eval harness as functions | [`bonus.py`](bonus.py) | solved and reviewed |

---

## Exercise 1: Token helpers

**File:** [`ex1.py`](ex1.py)

Write two small functions that estimate tokens and calculate costs, with docstrings.

The file contains the finished solution with comments. Cover it, write your own version from memory, and then compare.

---

## Exercise 2: Model router as a function

**File:** [`ex2.py`](ex2.py)

Turn the model router from Topic 04 into a function that returns the model name.

The file contains the finished solution with comments. Cover it, write your own version from memory, and then compare.

---

## Exercise 3: Prompt builder function

**File:** [`ex3.py`](ex3.py)

Write a function that builds a prompt from its parts, with defaults, and refuses bad input.

The file contains the finished solution with comments. Cover it, write your own version from memory, and then compare.

---

## Exercise 4: A wrapper that passes everything on

**File:** [`ex4.py`](ex4.py)

1. Write call_with_log(function, *args, **kwargs).
2. It prints the name of the function and all the arguments, calls the function, prints the result and returns it.
3. Use it for both functions below, once with arguments by position and once by name.
4. Explain in a comment why the wrapper doesn't need to know the arguments of the functions.

**Hints**

- function.__name__ is the name as text.
- Collect with * and ** in the def line, and pass on with * and ** in the call.

**You're done when**

- call_with_log(cost, 1000, price=3.0) prints and returns 0.003.

---

## Bonus: Eval harness as functions

**File:** [`bonus.py`](bonus.py)

Turn the eval harness from Topic 05 into two functions that can be used for any dataset.

The file contains the finished solution with comments. Cover it, write your own version from memory, and then compare.
