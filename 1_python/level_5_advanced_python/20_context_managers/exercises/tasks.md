# Exercises for Topic 20: Context managers

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Steps, temporary files and a usage meter | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | Environment variables for a moment | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | All or nothing | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Suppress, but not everything | [`ex4.py`](ex4.py) | to do |
| Bonus | Nested steps | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: Steps, temporary files and a usage meter

**File:** [`ex1.py`](ex1.py)

Write two context managers with @contextmanager and one as a class, and show what happens when there's an error.

The full task, with all the details and the starting data, is in the file.

---

## Exercise 2: Environment variables for a moment

**File:** [`ex2.py`](ex2.py)

1. Write temporary_env(**values). It sets environment variables for the duration of the block and restores the old state afterwards.
2. Variables that didn't exist before must not exist afterwards either.
3. It also works if there's an error in the block.
4. Show all three cases.

**Hints**

- os.environ.get(name) returns None if the variable doesn't exist.
- os.environ.pop(name, None) removes it without an error.

**You're done when**

- After the block, LLM_MODEL has its old value again and LLM_DEBUG doesn't exist.

---

## Exercise 3: All or nothing

**File:** [`ex3.py`](ex3.py)

1. Write a context manager transaction(data) for a dict. If the block ends without an error, the changes stay. If there's an error, the dict is exactly as it was before.
2. The error is passed on.
3. It must also work for changes inside nested values.

**Hints**

- Make a copy before the block. Is a shallow copy enough here?
- data.clear() and data.update(old) change the same object, which is important, because others have a name for it too.

**You're done when**

- After the failed block, index still has the version 1 and the tags ["hr"].

---

## Exercise 4: Suppress, but not everything

**File:** [`ex4.py`](ex4.py)

1. Write your own version of contextlib.suppress as a class: Ignore(*error_types).
2. It counts how many errors were ignored: ignore.count
3. Errors of other types are passed on.
4. Go through the list below and add up the numbers that can be converted. Use one Ignore object for the whole loop.

**Hints**

- __exit__ gets the type of the error as its first argument. It's None if there was no error.
- Return True only if issubclass(error_type, self.error_types).

**You're done when**

- The sum is 60, and count is 2.

---

## Bonus: Nested steps

**File:** [`bonus.py`](bonus.py)

1. Write a class Tracer with a context manager span(name).
2. Spans can be nested. At the end, report() prints them as a tree, indented, with the time of each one.
3. If there's an error in an inner span, it's marked with FAILED, and so are all the outer ones through which the error passes.
4. Show it with: request > search > embedding, and request > model.

**Hints**

- Keep the current depth in the object: up at the start, down at the end.
- Enter the span into the list at the START, so that the order in the report is right, and add the time later.

**You're done when**

- The time of the outer span is at least as long as the sum of the inner ones.
