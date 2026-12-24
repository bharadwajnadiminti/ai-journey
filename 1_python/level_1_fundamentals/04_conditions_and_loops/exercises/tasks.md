# Exercises for Topic 04: Conditions and loops

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Model router | [`ex1.py`](ex1.py) | solved and reviewed |
| Exercise 2 | Batch token report | [`ex2.py`](ex2.py) | solved and reviewed |
| Exercise 3 | An agent loop with a limit | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Batches for an API | [`ex4.py`](ex4.py) | to do |
| Bonus | Chat history loop | [`bonus.py`](bonus.py) | solved and reviewed |

---

## Exercise 1: Model router

**File:** [`ex1.py`](ex1.py)

Choose a model for a request, depending on its length and on whether it's urgent.

The file contains the finished solution with comments. Cover it, write your own version from memory, and then compare.

---

## Exercise 2: Batch token report

**File:** [`ex2.py`](ex2.py)

Go through a list of prompts and print a report with the tokens, the total and the longest prompt.

The file contains the finished solution with comments. Cover it, write your own version from memory, and then compare.

---

## Exercise 3: An agent loop with a limit

**File:** [`ex3.py`](ex3.py)

1. Go through the planned replies one after the other with a while loop, as if they came from a model.
2. "tool: ..." is counted and printed. "final: ..." ends the loop with break.
3. Stop after at most max_steps rounds and print "limit reached" in that case.
4. Run the loop for both lists.

**Hints**

- while has an else that only runs if there was no break.
- The step counter goes up in every round, before you decide anything.

**You're done when**

- The first list prints the final answer, the second prints "limit reached" after 4 steps.

---

## Exercise 4: Batches for an API

**File:** [`ex4.py`](ex4.py)

1. An embedding API accepts at most 4 texts per call. Split the 10 texts into batches of 4.
2. Print for each batch: "batch 1: 4 texts, text 0 to text 3".
3. Count the calls and print the number at the end.
4. Skip empty texts BEFORE you build the batches, and print how many you skipped.

**Hints**

- range(0, len(texts), 4) gives you the start positions.
- Never remove elements from a list while you're looping over it. Build a new list.

**You're done when**

- 2 texts are skipped, and 8 texts become exactly 2 batches.

---

## Bonus: Chat history loop

**File:** [`bonus.py`](bonus.py)

Write a chat in the terminal that remembers its messages and ends when the person types exit.

The file contains the finished solution with comments. Cover it, write your own version from memory, and then compare.
