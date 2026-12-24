# Exercises for Topic 07: Scope, lambda and functions as values

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Repair the scope errors | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | Rank the search results | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | A safe tool registry | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | A counter that limits itself | [`ex4.py`](ex4.py) | to do |
| Bonus | A chain of steps | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: Repair the scope errors

**File:** [`ex1.py`](ex1.py)

1. Each of the three functions below has a problem with scope. Call them one at a time and read the error or the wrong result.
2. Write in a comment what Python sees as local.
3. Repair all three without using the word global.

**Hints**

- Pass values in as arguments and return the new value.
- One of the names hides a built-in function.

**You're done when**

- All three calls work, and none of the functions changes anything outside itself.

---

## Exercise 2: Rank the search results

**File:** [`ex2.py`](ex2.py)

1. Sort the hits by score, the highest first.
2. Sort by source name, and within the same source by score with the highest first.
3. Print the newest document with max and a lambda.
4. Print the hits that have a score of at least 0.8, sorted by date.

**Hints**

- key may return a tuple. A minus sign turns the order of a number around.
- Dates written as year-month-day sort correctly as text.

**You're done when**

- In part 2, the order is faq 0.70, hr 0.92, hr 0.81, it 0.88.

---

## Exercise 3: A safe tool registry

**File:** [`ex3.py`](ex3.py)

1. Write three small tools with docstrings: add(a, b), word_count(text) and today().
2. Put them into a dict TOOLS.
3. Write run_tool(name, arguments), which never crashes. Unknown tools and wrong arguments give a text that starts with "Error:".
4. Write describe_tools(), which returns one line per tool with its name and its docstring.
5. Run all the requests below and print the results.

**Hints**

- function.__doc__ is the docstring.
- Wrong arguments raise a TypeError.

**You're done when**

- Two of the four requests give a result, and two give a text with "Error:".

---

## Exercise 4: A counter that limits itself

**File:** [`ex4.py`](ex4.py)

1. Write make_limiter(max_calls). It returns a function allow().
2. allow() returns True for the first max_calls calls and False after that.
3. Create two limiters for two users with the limits 2 and 3. Show that they don't influence each other.
4. Use no class and no global variable.

**Hints**

- The counter lives in the outer function. The inner one needs nonlocal.

**You're done when**

- Four calls for the first user give True, True, False, False.

---

## Bonus: A chain of steps

**File:** [`bonus.py`](bonus.py)

1. Write make_pipeline(*steps). It returns a function that sends a text through all the steps in order.
2. Build a pipeline from str.strip, str.lower and your own function that shortens a text to 20 characters.
3. Create a second pipeline with one additional step, without changing the first one.
4. Create the prefix steps for "Q: " and "A: " in a loop, and show that each keeps its own prefix.

**Hints**

- Inside, a for loop is enough: text = step(text).
- Watch out for late binding in part 4.

**You're done when**

- The first pipeline turns "  What Is RETRIEVAL Augmented Generation?  " into "what is retrieval au".
