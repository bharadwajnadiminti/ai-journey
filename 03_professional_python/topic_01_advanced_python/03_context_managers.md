# 3: Context managers

**[Topic 1: Advanced Python](../README.md#topic-1-advanced-python)** · **Sub-topic 3 of 18** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [2: Decorators](02_decorators.md) · **Next:** [4: Type hints](04_type_hints.md)

---

## Overview

`with` makes sure that something is tidied up at the end, whatever happens in between. You've used it for files. In this sub-topic, you'll write your own context managers.

**After this sub-topic you can**

- explain what `with` guarantees
- write a context manager with `@contextmanager` and as a class
- decide what should happen with an error in the block
- use the ready-made ones from the standard library

**Why an AI Engineer needs it:** connections to databases, HTTP clients and temporary folders all have to be closed again. Measuring the time and the cost of one step of an application is also a typical case: start before, stop after.

```mermaid
sequenceDiagram
    participant W as with
    participant C as context manager
    participant B as your block
    W->>C: __enter__ (open, start)
    C-->>W: value for "as"
    W->>B: run the block
    B-->>W: finished, or an error
    W->>C: __exit__ (close, stop)
    Note over C: runs in both cases
```

**How to read this diagram**

Time runs from top to bottom. There are three participants: the `with` statement, the context manager and your own block.

1. **`with` calls `__enter__`.** The context manager opens or starts something, for example a file or a connection.
2. **It returns a value.** You get it under the name after `as`.
3. **Your block runs.**
4. **It finishes, or an error occurs in it.** Both are the same for the next step.
5. **`with` calls `__exit__`,** and the context manager closes or stops what it had opened.

The note at the end is the most important part: `__exit__` runs in both cases. That's the promise of `with`. If you closed the connection yourself in the last line of your code, this line would be skipped in the event of an error, and the connection would stay open.

## 1. The problem: tidying up, even when something goes wrong

You know this from [Files and paths](../../01_python_basics/topic_03_data_and_errors/11_files_and_paths.md):

```python
from pathlib import Path
Path("notes.txt").write_text("RAG\nLoRA\n", encoding="utf-8")

with open("notes.txt", encoding="utf-8") as file:
    print(file.read().split())   # ['RAG', 'LoRA']
# here the file is closed, whatever happened
```

`with` guarantees that the file is closed at the end, even if an error occurs in the middle. There are many things in programming that have to be tidied up afterwards: files, database connections, network connections, temporary folders, locks. Forgetting it often causes no problem at first. Then, after three days, the server stops because 1,000 connections are still open.

A **context manager** is an object that knows what has to be done **before** and **after**. `with` makes sure that both really happen.

## 2. Writing your own with `@contextmanager`

The easiest way uses a decorator and a generator, so everything that you've just learned:

```python
import time
from contextlib import contextmanager

@contextmanager
def timer(label):
    start = time.perf_counter()              # before
    try:
        yield                                # here, the code inside "with" runs
    finally:
        seconds = time.perf_counter() - start    # after, in any case
        print(f"{label}: {seconds:.2f}s")

with timer("search"):
    time.sleep(0.05)                         # search: 0.05s
```

Read it like this: everything **before** `yield` runs at the beginning. Then the generator pauses, and the code in your `with` block runs. When that's finished, it continues **after** `yield`.

`try` / `finally` is the important part. `finally` always runs, even if there's an error in the `with` block. Without it, your tidying up would be skipped in exactly the case where it matters most.

If you want to give something to the block, write it after `yield`:

```python
@contextmanager
def temporary_setting(config, key, value):
    old = config[key]
    config[key] = value
    try:
        yield config
    finally:
        config[key] = old                    # always put it back

settings = {"model": "large", "temperature": 0.7}
with temporary_setting(settings, "temperature", 0.0) as current:
    print(current["temperature"])            # 0.0
print(settings["temperature"])               # 0.7
```

You can use this, for example, to run an evaluation with temperature 0 and then automatically have the old setting back.

```mermaid
flowchart LR
    A["before yield<br/>prepare"] --> B["yield<br/>the value goes to 'as'"] --> C["your with block<br/>runs"] --> D["finally, after yield<br/>tidy up"]
```

**How to read this diagram**

With `@contextmanager`, you write everything in one function. `yield` divides it into two halves. Read it from left to right.

1. **Before `yield`:** you prepare something, for example start the clock.
2. **`yield`:** your function pauses here. The value after it goes to the name behind `as`.
3. **Now the block of the person using it runs.** Your function is waiting during this time.
4. **After `yield`, in `finally`:** your function continues and tidies up, for example stops the clock and prints the time.

The `finally` isn't decoration. If an error occurs in the block, it arrives in your function at exactly the place of the `yield`. Without `try` and `finally`, your function would stop there, and the tidying up would never happen.

## 3. The long form as a class

Underneath, a context manager is an object with two special methods:

```python
class CostTracker:
    def __enter__(self):
        self.total = 0.0
        return self                  # this is what "as tracker" receives

    def add(self, tokens, price_per_million):
        self.total += tokens * price_per_million / 1_000_000

    def __exit__(self, error_type, error, traceback):
        print(f"total cost: ${self.total:.4f}")
        return False                 # False: don't swallow errors

with CostTracker() as tracker:
    tracker.add(2_000, 3.0)
    tracker.add(500, 15.0)
# total cost: $0.0135
```

- `__enter__` runs at the beginning. What it returns ends up after `as`.
- `__exit__` runs at the end. If there was an error, it receives the details. If it returned `True`, the error would be swallowed. You almost never want that.

When do you use which? `@contextmanager` for simple things. A class if the object needs its own methods, such as `add` here.

## 4. What happens with an error in the block?

Three things are possible, and you should decide on one of them deliberately:

```python
from contextlib import contextmanager

@contextmanager
def transaction(name):
    try:
        yield
    except ValueError as error:
        print(f"{name}: undone because of: {error}")
        raise                              # tell the caller as well
    else:
        print(f"{name}: saved")
    finally:
        print(f"{name}: connection closed")

with transaction("new user"):
    pass
# new user: saved
# new user: connection closed

try:
    with transaction("new order"):
        raise ValueError("broken line")
except ValueError:
    print("the caller knows about it")
# new order: undone because of: broken line
# new order: connection closed
# the caller knows about it
```

1. **Pass it on.** This is the normal case: tidy up, and let the error continue. With `try` and `finally`, it happens by itself.
2. **Note it and pass it on**, as above with a single `raise`.
3. **Swallow it.** Leave out the `raise`, or return `True` in `__exit__`. Do this only for errors that are really unimportant.

```mermaid
flowchart TB
    A["error inside the with block"] --> B["your code after yield runs<br/>and tidies up"] --> C{"what do you decide?"}
    C -->|"normal case"| D["pass it on<br/>the caller sees it"]
    C -->|"own error type"| E["raise a clearer one<br/>with 'from error'"]
    C -->|"rarely"| F["swallow it<br/>the program goes on"]
```

**How to read this diagram**

An error occurs inside the `with` block. Read from top to bottom what your context manager can do with it.

1. **Your code after `yield` runs in any case** and tidies up.
2. **Then you decide.** The diamond has three ways.
3. **Pass it on (normal case):** you do nothing more, and the caller sees the error. That's nearly always right.
4. **Your own error type:** you raise a clearer one, for example `IndexingError("document 17") from error`. The original is kept, and the message says what was going on.
5. **Swallow it (rarely):** the program goes on as if nothing had happened. This is only right if the error really doesn't matter, such as when deleting a temporary file that's already gone.

If you swallow all errors, the user gets an empty answer, and nobody finds out why.

## 5. Ready-made ones from the standard library

You don't have to write everything yourself. These three save work:

```python
import contextlib
import tempfile
from pathlib import Path

# 1. ignore one particular error, in a visible way
with contextlib.suppress(FileNotFoundError):
    Path("does_not_exist.tmp").unlink()

# 2. a folder that deletes itself
with tempfile.TemporaryDirectory() as folder:
    file = Path(folder) / "upload.txt"
    file.write_text("content", encoding="utf-8")
    print(file.exists())          # True
print(file.exists())              # False

# 3. close anything that has a close() method
class Connection:
    def close(self):
        print("connection closed")

with contextlib.closing(Connection()) as connection:
    print("working")
# working
# connection closed
```

`TemporaryDirectory` is practical when users upload documents. The file is processed and then disappears, even if the processing fails. No confidential document stays on the server by accident.

## 6. Several at once

You can open several context managers in one `with`. They're closed in the opposite order, so the one that was opened last is closed first:

```python
@contextmanager
def resource(name):
    print("open", name)
    try:
        yield name
    finally:
        print("close", name)

with resource("database") as db, resource("cursor") as cursor:
    print("using", db, "and", cursor)
# open database
# open cursor
# using database and cursor
# close cursor
# close database
```

That's the right order, because the cursor needs the database until the end.

## How an AI Engineer uses this

Where does the time go in a RAG application? In the search or in the model? A small context manager answers this question for every request:

```python
import time

class Trace:
    """Collects how long each step of a request took."""

    def __init__(self):
        self.steps = []

    @contextmanager
    def step(self, name):
        start = time.perf_counter()
        ok = False
        try:
            yield
            ok = True
        finally:
            seconds = time.perf_counter() - start
            self.steps.append((name, round(seconds, 2), ok))

trace = Trace()
with trace.step("search"):
    time.sleep(0.02)
with trace.step("model"):
    time.sleep(0.11)

for name, seconds, ok in trace.steps:
    print(f"{name:<8} {seconds:.2f}s {'ok' if ok else 'FAILED'}")
# search   0.02s ok
# model    0.11s ok
```

Tools such as Langfuse and OpenTelemetry work with the same idea. There, a step is called a **span**, and you write `with tracer.start_as_current_span("search"):`.

## Common mistakes

- A context manager without `try` / `finally`.
- Forgetting `return self` in `__enter__`. After `as`, you then have `None`.
- Returning `True` in `__exit__` by accident. All the errors in the block then disappear silently.
- Using the object after the `with` block, although it's already closed.

## Interview questions with answers

**Question 1: What does `with` do, and how do you write your own context manager?**

**Answer:** It guarantees that the tidying up happens, even after an error. Either with `@contextmanager` and a `yield` inside `try`/`finally`, or as a class with `__enter__` and `__exit__`.

**Why it matters:** Connections that are never closed add up. After some hours, the database refuses new ones, and the application stops working.

**Follow-up:** What happens if you forget `try`/`finally` around the `yield`?

**Answer:** If there's an error in the block, it's raised at the `yield`, and the lines after it don't run. So the tidying up is missing precisely when you need it.

---

**Question 2: Why is `with` better than calling `close()` at the end?**

**Answer:** Because `close()` is skipped if an error happens before it, or if the function returns earlier. `with` tidies up on every way out of the block.

**Why it matters:** Connections that stay open add up. A database allows only a limited number, and then no user gets through any more.

**Real example:** A service opened one database connection per request and closed it at the end of the function. For requests with an error, it stayed open. After a day with many bad requests, all 100 connections were used up.

**Follow-up:** What would the same thing look like without `with`? **Answer:** `try:` around the work, and `finally: connection.close()`.

---

**Question 3: What's the difference between `@contextmanager` and a class with `__enter__` and `__exit__`?**

**Answer:** They do the same thing. `@contextmanager` is shorter and turns a generator with one `yield` into a context manager. A class is better if the object has several methods or its own data.

**Why it matters:** You'll find both forms in libraries, so you should be able to read both.

**Real example:** A timer is three lines with `@contextmanager`. An HTTP client with ten methods that also works with `with` is a class.

**Follow-up:** What happens if there's no `try` and `finally` around the `yield`? **Answer:** After an error in the block, the code behind `yield` is skipped, so nothing is tidied up.

### More questions, short answers

1. **What does `with` do?** It guarantees setup and cleanup, even when there's an error. It calls `__enter__` and `__exit__`.
2. **How would you write a context manager?** With `@contextmanager`, one `yield`, and `try` / `finally` around it. Or as a class with `__enter__` and `__exit__`.

## Quick revision

```python
from contextlib import contextmanager

@contextmanager
def my_context():
    # open
    try:
        yield "value for as"
    finally:
        pass   # close, in every case
```

| Tool | Purpose |
|---|---|
| `contextlib.suppress(Error)` | Ignore one particular error |
| `tempfile.TemporaryDirectory()` | A folder that deletes itself |
| `contextlib.closing(obj)` | Calls `obj.close()` at the end |

## Quick self-check

1. Why does `finally` belong in a context manager?
2. What does the name after `as` receive?
3. In which order are two resources in one `with` closed?

<details>
<summary>Answers</summary>

1. So that the cleanup also happens if there's an error inside the `with` block.
2. What `__enter__` returns, or what stands after `yield`.
3. In the opposite order: the last one opened is closed first.

</details>

## Resources

- [contextlib](https://docs.python.org/3/library/contextlib.html): `contextmanager`, `suppress`, `closing`
- [The with statement](https://docs.python.org/3/reference/compound_stmts.html#the-with-statement): the exact rules
- [tempfile](https://docs.python.org/3/library/tempfile.html): temporary files and folders

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Advanced Python.

**Previous:** [2: Decorators](02_decorators.md) · **Next:** [4: Type hints](04_type_hints.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2003_professional_python/topic_01_advanced_python/03_context_managers.md)*
