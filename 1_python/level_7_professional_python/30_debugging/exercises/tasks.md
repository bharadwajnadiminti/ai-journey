# Exercises for Topic 30: Debugging

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Use the debugger | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | Read three tracebacks | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | Halve it | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Why is the answer wrong? | [`ex4.py`](ex4.py) | to do |
| Bonus | Look inside a RAG call | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: Use the debugger

**File:** [`ex1.py`](ex1.py)

1. The function below returns a wrong result for the example. Find the reason with breakpoint(), without adding a single print.
2. Write the commands that you used and what you saw in a comment.
3. Repair it, and write a test that would have found the bug.
4. Do the same again with the debugger of VS Code, with a condition on the breakpoint.

**Hints**

- p kept and p hit show the values, n goes to the next line.
- How many of the hits should be left over?

**You're done when**

- You can name the line and the reason in one sentence.

---

## Exercise 2: Read three tracebacks

**File:** [`ex2.py`](ex2.py)

1. For each traceback: what happened, in which line of your own code, and what's the most likely cause?
2. What would you look at first in order to check your guess?
3. Which one can't be repaired by changing the line that's named?

**Hints**

- site-packages means that it's a library.

**You're done when**

- You have three answers with two or three sentences each.

---

## Exercise 3: Halve it

**File:** [`ex3.py`](ex3.py)

1. broken_step is one of 1,000 steps that damages the data: after it, the checksum is wrong. You may only call state_after(n) to look at the state.
2. Find the first bad step with as few calls as possible.
3. Write it as a general function first_bad(low, high, is_bad).
4. Compare the number of calls with a search from the beginning.
5. In a comment, explain what this has to do with git bisect.

**Hints**

- Look in the middle. If it's good there, the bug is in the second half.

**You're done when**

- At most 10 calls are needed.

---

## Exercise 4: Why is the answer wrong?

**File:** [`ex4.py`](ex4.py)

1. The small RAG application below gives a wrong answer to every question. There are three independent bugs in it.
2. Go through it from front to back with the table from the notes: is it in the documents, was it found, is it in the prompt, was it used?
3. Write down for each bug how you found it.
4. Repair them one at a time, and write a test for each.

**Hints**

- Print the complete prompt first.

**You're done when**

- answer("How many days of leave?") contains "24", and your three tests fail with the old code.

---

## Bonus: Look inside a RAG call

**File:** [`bonus.py`](bonus.py)

1. Write a class Trace that records for every step what went in, what came out, how long it took, and whether there was an error.
2. Build it in without changing the functions themselves.
3. report() prints it as a readable list, with long texts shortened to 60 characters.
4. If a step fails, it's in the report, and the error is passed on.
5. Save the trace as JSONL, one line per step, with the same request ID.

**Hints**

- A decorator or a context manager. Which one can see the arguments?

**You're done when**

- The report shows search, build_prompt and model in the right order.
