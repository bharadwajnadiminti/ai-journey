# Exercises for Topic 02: Numbers and strings

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Token cost calculator | [`ex1.py`](ex1.py) | solved and reviewed |
| Exercise 2 | Prompt builder | [`ex2.py`](ex2.py) | solved and reviewed |
| Exercise 3 | Split an answer from its source | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | A receipt with aligned columns | [`ex4.py`](ex4.py) | to do |
| Bonus | Rough token estimator | [`bonus.py`](bonus.py) | solved and reviewed |

---

## Exercise 1: Token cost calculator

**File:** [`ex1.py`](ex1.py)

Calculate what one request, one day and one month cost, with separate prices for input and output.

The file contains the finished solution with comments. Cover it, write your own version from memory, and then compare.

---

## Exercise 2: Prompt builder

**File:** [`ex2.py`](ex2.py)

Clean a role, a context and a question, and put them together into one prompt with clear sections.

The file contains the finished solution with comments. Cover it, write your own version from memory, and then compare.

---

## Exercise 3: Split an answer from its source

**File:** [`ex3.py`](ex3.py)

1. Each reply below ends with "Source: <file>", but one of them has no source.
2. Print the answer and the source separately. Print "no source" if there isn't one.
3. Also print the file type (pdf, txt), without the dot.

**Hints**

- partition always returns three parts.
- An empty string counts as "no" in a condition: source or "no source".

**You're done when**

- The second reply shows "no source" and nothing crashes.

---

## Exercise 4: A receipt with aligned columns

**File:** [`ex4.py`](ex4.py)

1. Print a table with the columns model, tokens and cost for the three requests below.
2. The names are aligned on the left, the numbers on the right.
3. Tokens have a thousands separator, costs have 4 decimal places.
4. Print a line with the total at the end.

**Hints**

- f"{name:<10}" fills up to 10 characters on the right, f"{number:>10,}" on the left.

**You're done when**

- All the columns are exactly below each other, including the total.

---

## Bonus: Rough token estimator

**File:** [`bonus.py`](bonus.py)

Estimate the tokens of a prompt in two ways, by characters and by words, and compare the results.

The file contains the finished solution with comments. Cover it, write your own version from memory, and then compare.
