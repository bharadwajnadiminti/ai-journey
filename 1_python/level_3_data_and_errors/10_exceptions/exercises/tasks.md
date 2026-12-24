# Exercises for Topic 10: Exceptions

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Surviving bad data | [`ex1.py`](ex1.py) | solved and reviewed |
| Exercise 2 | Catch the right error | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | Retry with a limit | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Check settings at the start | [`ex4.py`](ex4.py) | to do |
| Bonus | A job that can be continued | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: Surviving bad data

**File:** [`ex1.py`](ex1.py)

Convert a list of messy values, react to each kind of error in the right way, and calculate the sum of the good ones.

The file contains the finished solution with comments. Cover it, write your own version from memory, and then compare.

---

## Exercise 2: Catch the right error

**File:** [`ex2.py`](ex2.py)

1. For each call below, find out which exception it raises, by running it.
2. Write one try/except per call that catches exactly this type and prints a helpful sentence.
3. In the end, all six sentences are printed and the program doesn't stop.

**Hints**

- Run one line at a time, and read the last line of the traceback.
- Two of them are easy to confuse: a missing key in a dict and a missing position in a list.

**You're done when**

- Six different exception types are caught, and none of them is Exception.

---

## Exercise 3: Retry with a limit

**File:** [`ex3.py`](ex3.py)

1. Write call_with_retry(function, attempts=3).
2. It repeats after a TimeoutError. After the last attempt, it passes the error on.
3. Any other error isn't repeated.
4. It prints a line for every failed attempt.
5. Show three cases: works at the third attempt, never works, and a ValueError that isn't repeated.

**Hints**

- for attempt in range(1, attempts + 1), and return straight away when it works.
- A bare raise passes on the current error.

**You're done when**

- The three cases need 3, 3 and 1 attempts.

---

## Exercise 4: Check settings at the start

**File:** [`ex4.py`](ex4.py)

1. Write check_settings(settings). It raises a ValueError if something is wrong.
2. Rules: model is a text that isn't empty, temperature is between 0 and 2, max_tokens is a whole number above 0.
3. The message names the setting, the rule and the value that was found.
4. Collect ALL the problems and report them together, not only the first one.
5. Check the three settings below.

**Hints**

- Build a list of problems, and raise at the end if it isn't empty.
- isinstance(True, int) is True in Python! Think about whether you want to allow that.

**You're done when**

- The second one reports three problems in one message, and the third one reports a missing setting without a KeyError.

---

## Bonus: A job that can be continued

**File:** [`bonus.py`](bonus.py)

1. Process the documents in order. After each one, add its name to the list done.
2. The job is interrupted at doc_3 by a ConnectionError. Print how far it got, and pass the error on.
3. Start the job a second time with the same list done. It must skip what's finished.
4. In every case, finally prints how many documents are done.

**Hints**

- Check "if name in done: continue" at the start of each round.
- The second time, broken_service["is_down"] is False.

**You're done when**

- The first run stops after 2 documents, the second one processes 3, and none is processed twice.
