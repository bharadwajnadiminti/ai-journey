# Exercises for Topic 25: Environments, uv and logging

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Settings and logging | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | Choose the right level | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | Never show the secret | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | One ID for the whole request | [`ex4.py`](ex4.py) | to do |
| Bonus | A real project with uv | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: Settings and logging

**File:** [`ex1.py`](ex1.py)

Replace print with logging in a small program, and move the key from the code into the environment.

The full task, with all the details and the starting data, is in the file.

---

## Exercise 2: Choose the right level

**File:** [`ex2.py`](ex2.py)

1. Write one log call for each of the ten events, with the level that suits it.
2. Set up logging so that only WARNING and above appears in the terminal, but everything goes to the file app.log.
3. In a comment, explain two decisions that you weren't sure about.

**Hints**

- One logger, two handlers: a StreamHandler and a FileHandler, each with its own level.
- The logger itself has to be set to DEBUG, otherwise nothing gets as far as the file.

**You're done when**

- The file has 10 lines, and the terminal shows only the important ones.

---

## Exercise 3: Never show the secret

**File:** [`ex3.py`](ex3.py)

1. Write a class Secret(value). print and repr show only "Secret(***)".
2. reveal() returns the real value. That's the only way to it.
3. Write a logging.Filter that replaces the secret with *** if it appears in a log message anyway.
4. Show three cases: print, an f-string, and a log message with the real key in it.

**Hints**

- __repr__ is also used when the object is inside a list or a dict.
- A filter can change record.msg and record.args. record.getMessage() gives the complete text.

**You're done when**

- The text "sk-test-4711" doesn't appear anywhere in the output.

---

## Exercise 4: One ID for the whole request

**File:** [`ex4.py`](ex4.py)

1. Every log line of a request must contain the same request ID, without passing it to every function.
2. Handle three requests one after the other. Each one gets a new ID.
3. Outside a request, the ID is "-".

**Hints**

- contextvars.ContextVar("request_id", default="-") holds the value.
- A logging.Filter can add it to every record: record.request_id = request_id.get(), and the format uses %(request_id)s.

**You're done when**

- All the lines from search and answer show the right ID, although these functions don't know anything about it.

---

## Bonus: A real project with uv

**File:** [`bonus.py`](bonus.py)

Build a small command line tool as a uv project of its own, with settings, logging and tests.

The full task, with all the details and the starting data, is in the file.
