# 10: Exceptions

**[Topic 3: Data and errors](../README.md#topic-3-data-and-errors)** · **Sub-topic 10 of 19** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [9: Comprehensions](09_comprehensions.md) · **Next:** [11: Files and paths](11_files_and_paths.md)

---

## Overview

Things go wrong: a file is missing, a model answers with something unexpected, a network connection breaks. An **exception** is Python's way of saying so. This sub-topic shows how to read these messages, how to react to them, and how to raise your own.

**After this sub-topic you can**

- read a traceback and find the line that matters
- catch exactly the errors that you can do something about
- raise errors with a helpful message
- decide between `assert` and `raise`

**Why an AI Engineer needs it:** a model call is a call over the network to a service that's sometimes overloaded. If a job with 10,000 documents stops at document 7,312 because of one timeout, half a night is lost. Good error handling is the difference between a demo and an application.

```mermaid
flowchart TD
    T["try:<br/>the line that can fail"] --> Q{"Did an error happen?"}
    Q -->|"no"| E["else:<br/>runs only without an error"]
    Q -->|"yes, and an except fits"| X["except:<br/>deal with it"]
    Q -->|"yes, and none fits"| U["the error goes on<br/>to the caller"]
    E --> F["finally:<br/>runs in every case"]
    X --> F
    U --> F
```

**How to read this diagram**

Start at the top. The `try` block contains the line that can fail, for example a call to a model.

1. **No error:** the `else` block runs. This is where you continue with the result.
2. **An error, and one of your `except` lines fits:** this block runs. You could try again or show a message.
3. **An error, and none of them fits:** it isn't dealt with here. It goes on to the caller, that is, to the function that called this one.
4. **All three ways lead through `finally`.** It runs in every case. This is the place for tidying up, such as closing a connection.

`else` and `finally` are optional. In daily work, you'll mostly see only `try` and `except`.

## 1. What is an exception?

When Python hits something it can't do, it **stops the program** and shows an error. That error is called an **exception**.

```python
print("start")
x = 10 / 0          # Python can't divide by zero
print("end")        # never runs
```
Output:
```
start
Traceback (most recent call last):
  File "demo.py", line 2, in <module>
    x = 10 / 0
        ~~~^~~
ZeroDivisionError: division by zero
```

Think of it like a fire alarm. Something went wrong, the alarm goes off, and everything stops, unless someone has a plan for that exact situation. `try/except` is that plan.

**An error travels up** through the functions, until one of them handles it. If nobody does, the program stops.

```mermaid
flowchart BT
    C["read_file()<br/>the error starts here"] -->|"no try: pass it on"| B["ask_model()"]
    B -->|"no try: pass it on"| A{"main()<br/>try / except?"}
    A -->|"yes, it fits"| OK["error is handled,<br/>the program continues"]
    A -->|"no"| X["traceback,<br/>the program stops"]
```

**How to read this diagram**

Read it from the bottom upwards. `main()` has called `ask_model()`, and that has called `read_file()`.

1. **The error starts at the bottom,** in `read_file()`, for example because the file doesn't exist.
2. **There's no `try` there.** So `read_file()` stops immediately, and the error goes up to `ask_model()`.
3. **There's no `try` there either.** This function also stops, and the error moves up another level.
4. **`main()` is the last chance.** If there's a `try` with an `except` that fits, the error is handled, and the program goes on. If not, the program ends, and you see the traceback.

This has a practical advantage: you don't have to handle an error where it occurs. You handle it at the level that knows what to do about it.

## 2. How to read a traceback (very important skill)

Read a traceback **from the bottom up**:

1. **Last line**: the error type and message. `ZeroDivisionError: division by zero`. This tells you *what* went wrong.
2. **Lines just above**: the file, line number and the actual code. This tells you *where*.
3. **Higher lines**: the chain of function calls that led there (useful when the error happens deep inside a function).

```
Traceback (most recent call last):
  File "main.py", line 7, in <module>
    total = average([])
  File "main.py", line 3, in average
    return sum(nums) / len(nums)
ZeroDivisionError: division by zero
```
Reading bottom-up: "Division by zero, on line 3 inside `average`, which was called from line 7 with an empty list." Now you know exactly what to fix.

## 3. Errors you'll see all the time

| Exception | What it means | Example that causes it |
|---|---|---|
| `SyntaxError` | the code isn't valid Python (it won't even start) | `print("hi"` |
| `IndentationError` | spaces/tabs are wrong | a line not indented under `if` |
| `NameError` | you used a name that doesn't exist | `print(totl)` (typo) |
| `TypeError` | wrong type for that operation | `"5" + 3` |
| `ValueError` | right type, but a bad value | `int("abc")` |
| `ZeroDivisionError` | dividing by zero | `10 / 0` |
| `IndexError` | list position doesn't exist | `[1, 2][5]` |
| `KeyError` | dict key doesn't exist | `{"a": 1}["b"]` |
| `AttributeError` | that object has no such method | `[1, 2].upper()` |
| `FileNotFoundError` | the file isn't there | `open("missing.txt")` |
| `ModuleNotFoundError` | import can't find the module | `import requestss` |

`SyntaxError` and `IndentationError` happen before the program runs, so `try/except` can't catch them. You fix those by correcting the code.

## 4. try / except: your first error handler

```python
try:
    # code that MIGHT fail
    age = int(input("Age: "))
    print(f"Next year you'll be {age + 1}")
except ValueError:
    # runs ONLY if a ValueError happened inside try
    print("Please type a number, like 28")

print("program keeps going")
```

What happens step by step:
- User types `28`: the `try` block finishes normally, the `except` block is **skipped**.
- User types `abc`: `int("abc")` raises `ValueError`. Python **jumps straight** to the matching `except` block. The rest of the `try` block (the `print`) is skipped. Then the program continues after the whole try/except.

Without `try/except`, typing `abc` would crash the whole program.

## 5. Catch specific errors, not everything

```python
# BAD: hides every possible problem, including your own bugs
try:
    result = do_something()
except:
    pass

# ALSO BAD: same problem
try:
    result = do_something()
except Exception:
    pass

# GOOD: catch only what you expect and know how to handle
try:
    value = int(text)
except ValueError:
    value = 0
```
If you catch everything, a typo like `NameError` gets silently swallowed and you'll spend hours wondering why the program "does nothing". Only catch errors you have a real plan for.

```mermaid
flowchart TB
    E["Exception<br/>catches everything below"] --> V["ValueError"]
    E --> T["TypeError"]
    E --> L["LookupError"]
    E --> O["OSError"]
    L --> K["KeyError"]
    L --> I["IndexError"]
    O --> F["FileNotFoundError"]
    V --> J["json.JSONDecodeError"]
```

**How to read this diagram**

This is a family tree. At the top is the most general class, and further down they get more precise.

1. **`Exception`** is at the top. It catches everything below it.
2. **The second row** contains groups. `LookupError` stands for "not found in a collection", and `OSError` for problems with files and the network.
3. **The bottom row** contains the exact cases. `KeyError` is a missing key in a dict, `IndexError` a position that a list doesn't have.

`except` catches the class you name **and all of its children**. So `except LookupError` catches both a `KeyError` and an `IndexError`. And `except ValueError` also catches a `JSONDecodeError`, because it's a child of it.

The lower you go in the tree, the more precisely you say what you're expecting. `except Exception` also catches your own typing mistakes, and then you search for a long time.

## 6. Getting the error message: `as`

```python
try:
    value = int("abc")
except ValueError as error:
    print(f"Could not convert: {error}")
# Could not convert: invalid literal for int() with base 10: 'abc'
```
`error` is just a variable name (people often write `e` or `err`). It holds the exception object, and printing it shows the message.

## 7. Handling several kinds of errors

```python
def safe_average(nums):
    try:
        return sum(nums) / len(nums)
    except ZeroDivisionError:
        print("Empty list, returning 0")
        return 0.0
    except TypeError:
        print("List contains something that isn't a number")
        return None

safe_average([1, 2, 3])     # 2.0
safe_average([])            # prints: Empty list, returning 0, and returns 0.0
safe_average([1, "two"])    # prints: List contains something..., and returns None
```
Python checks the `except` blocks top to bottom and runs the first one that matches.

Same handling for two errors? Put them in a tuple:
```python
except (ValueError, TypeError):
    ...
```

## 8. else and finally

```mermaid
flowchart TD
    T["try: run this"] --> Q{"Error?"}
    Q -->|"no"| E["else"]
    Q -->|"yes, and it matches"| X["except"]
    Q -->|"yes, but nothing matches"| U["not handled here"]
    E --> F["finally: always runs<br/>(after it, an unhandled error<br/>goes to the caller)"]
    X --> F
    U --> F
```

**How to read this diagram**

This is the same process as in the overview, but now watch the order. Follow each of the three ways once with your finger.

1. **No error:** `try`, then `else`, then `finally`.
2. **An error that matches:** `try` is interrupted, then `except`, then `finally`.
3. **An error that doesn't match:** `try` is interrupted, no `except` runs, but `finally` still does. Only after that does the error go on to the caller.

So why put something in `else` and not simply at the end of `try`? Because `except` only watches over the `try` block. If the code that processes the answer has a mistake of its own, you don't want it to look like a failed model call.

**Remember:** in `try` belongs only the one line that may fail.

```python
try:
    number = int("42")
except ValueError:
    print("not a number")
else:
    print(f"converted fine: {number}")   # runs only if NO error happened
finally:
    print("this ALWAYS runs")            # error or not
```

| Block | When it runs |
|---|---|
| `try` | always starts |
| `except` | only if a matching error happened |
| `else` | only if **no** error happened |
| `finally` | **always**, at the very end |

`finally` is for clean-up that must happen no matter what: closing a connection, releasing a lock. For files you'll use `with` instead ([11: Files and paths](11_files_and_paths.md)), which does this for you.

## 9. raise: creating your own errors

Sometimes *your* function should refuse bad input. You did this in [exercise 3 of Topic 2](../topic_02_functions_and_modules/exercises/tasks.md), which belongs to [06: Functions and arguments](../topic_02_functions_and_modules/06_functions_and_arguments.md):

```python
def build_prompt(question):
    if not question.strip():
        raise ValueError("question must not be empty")
    return f"Question: {question.strip()}"
```
`raise` creates an exception on purpose. The function stops right there, and the error travels up to whoever called it. The caller can catch it:

```python
try:
    build_prompt("   ")
except ValueError as e:
    print(f"Bad input: {e}")     # Bad input: question must not be empty
```

Why raise instead of returning something like `None` or `""`? Because a quiet bad value travels on and causes a confusing problem much later. A loud error at the exact spot is far easier to fix. This idea is called **fail fast**.

Pick the error type that fits:
- `ValueError`: the value is wrong (empty string, negative tokens).
- `TypeError`: the type is wrong (got a list, expected a string).

## 10. Re-raising: log it, then let it continue

```python
try:
    response = call_llm(prompt)
except TimeoutError:
    print("LLM call timed out")   # in real code: logging, sub-topic 18
    raise                         # bare raise = send the same error on up
```

**Read more:** [18: Environments, uv and logging](../topic_05_environments_and_debugging/18_environments_uv_logging.md)

Use this when you want to record that something happened but can't actually fix it here.

## 11. assert: a self-check for things that must be true

`assert` means: "I'm sure this is True. If it isn't, stop immediately."

```python
total = 2 + 2
assert total == 4                       # True, nothing happens
assert total == 5, "maths is broken"    # False, so AssertionError: maths is broken
```

How it reads: `assert <condition>, <optional message>`.
- If the condition is True, nothing happens, and the program continues.
- If the condition is False, Python raises an `AssertionError` with your message.

**When to use it:**
- Quick self-tests, like the one in `llm_utils.py`: `assert estimate_tokens("Hello") == 2`.
- Tests. `pytest` ([Testing with pytest](../../03_professional_python/topic_03_testing_and_design/08_pytest.md)) is built entirely around `assert`.
- Checking your own assumptions while developing.

**When NOT to use it:**
- Don't use it to check **user input** or data from outside. Asserts can be switched off (`python -O`), and the error message is not friendly. For input checks, use `if ...: raise ValueError(...)`.

```python
# Wrong tool for user input
assert age > 0, "age must be positive"

# Right tool for user input
if age <= 0:
    raise ValueError("age must be positive")
```

## 12. Why `math.isclose()` exists: comparing floats

From [02: Numbers and strings](../topic_01_fundamentals/02_numbers_and_strings.md): floats are stored in binary, so most decimals are **approximately** right, not exactly right.

```python
0.1 + 0.2              # 0.30000000000000004
0.1 + 0.2 == 0.3       # False!
```
So comparing floats with `==` is risky. `math.isclose()` asks "are these two numbers close enough to count as equal?"

```python
import math

math.isclose(0.1 + 0.2, 0.3)          # True
cost = 3_500 / 1_000_000 * 0.15 + 800 / 1_000_000 * 0.60
cost == 0.001005                      # might be False because of tiny float error
math.isclose(cost, 0.001005)          # True, the safe way
```
That's why it appeared in the `llm_utils.py` self-test. By default it allows a tiny relative difference (about 0.0000001%). You can also use `round(a, 6) == round(b, 6)` for simple cases.

For real money calculations (billing), professionals use `decimal.Decimal`, which stores decimals exactly.

## 13. Two styles: check first, or try and handle

```python
config = {"model": "gpt-4o-mini"}

# Style 1: Look Before You Leap (LBYL)
if "temperature" in config:
    temp = config["temperature"]
else:
    temp = 0.2

# Style 2: Easier to Ask Forgiveness than Permission (EAFP), very "Pythonic"
try:
    temp = config["temperature"]
except KeyError:
    temp = 0.2

# For dicts, the simplest of all:
temp = config.get("temperature", 0.2)
```
Both styles are fine. Use whichever reads more clearly. For files and network calls, EAFP is usually better, because the situation can change between your check and your action (the file could be deleted in between).

## 14. Keeping the original cause: raise ... from

Often you want to turn a technical error into one that makes sense to the caller. With `from`, the original stays visible:

```python
def load_limit(text):
    try:
        return int(text)
    except ValueError as error:
        raise RuntimeError(f"MAX_TOKENS must be a whole number, got {text!r}") from error

try:
    load_limit("many")
except RuntimeError as error:
    print(error)                             # MAX_TOKENS must be a whole number, got 'many'
    print(type(error.__cause__).__name__)    # ValueError
```

In the traceback, you then see both errors, with the sentence "The above exception was the direct cause of the following exception" between them. The caller gets the clear message, and you still have the technical detail for debugging.

## 15. Where this shows up in AI work

LLM apps talk to the outside world constantly, and the outside world fails:

```python
import time

def call_with_retry(func, max_attempts=3):
    """Call func(), retrying on timeouts with a growing wait."""
    for attempt in range(1, max_attempts + 1):
        try:
            return func()                     # success: return straight away
        except TimeoutError:
            if attempt == max_attempts:
                raise                         # out of attempts: give up loudly
            wait = 2 ** attempt               # 2s, 4s, ...
            print(f"Timeout on attempt {attempt}, retrying in {wait}s")
            time.sleep(wait)
```
Other real cases:
- The LLM returns text that isn't valid JSON. Catch `json.JSONDecodeError` ([12: JSON and JSONL](12_json_and_jsonl.md)).
- An API key is missing. Use `raise ValueError("OPENAI_API_KEY is not set")` at startup.
- A user uploads an empty document. Check it and raise an error before you waste money embedding it.

## How an AI Engineer uses this

A job that processes many documents needs a clear rule for what happens to a broken one: note it, go on, and report it at the end.

```python
def embed(text):
    """Pretends to call an embedding model."""
    if not text.strip():
        raise ValueError("empty text")
    return [len(text), text.count(" ")]

documents = {"a.txt": "RAG adds documents", "b.txt": "   ", "c.txt": "LoRA is a method"}

vectors, failed = {}, {}
for name, text in documents.items():
    try:
        vectors[name] = embed(text)
    except ValueError as error:
        failed[name] = str(error)

print(f"{len(vectors)} ok, {len(failed)} failed: {failed}")
# 2 ok, 1 failed: {'b.txt': 'empty text'}
```

Look at how small the `try` block is: one line. And only `ValueError` is caught. If there were a typo in the loop, a `NameError` would stop the program immediately, and that's what you want. An `except Exception` would have reported all the documents as broken instead.

## Common mistakes

- `except:` with no error type, or `except Exception: pass`. It hides real bugs.
- Wrapping huge blocks of code in one `try`. Keep the `try` block small, only around the line that can fail.
- Using `assert` to validate user input instead of `raise ValueError`.
- Comparing floats with `==`.
- Returning `None` in the `except` block without telling anybody. The error then appears later, somewhere else, as `'NoneType' object has no attribute ...`.
- Repeating a call for errors that can never go away, such as a wrong API key.

## Interview questions with answers

**Question 1: Your program processes 10,000 documents overnight, and one of them is broken. How do you design it?**

**Answer:** I put the `try` around the processing of **one** document, inside the loop. If there's an error, I log the ID of the document and the reason, add it to a list of failures, and go on. At the end, I report how many worked and how many didn't, and the program can be started again for the failed ones only.

**Why it matters:** If the `try` is around the whole loop, one broken document stops the other 9,999. If I catch errors and say nothing, documents are missing from the search index and nobody knows about it.

**Follow-up:** Do you catch every kind of error there?

**Answer:** Only the ones that have to do with the document, such as `ValueError` or `UnicodeDecodeError`. If the password for the database is wrong, every document will fail, so the program should stop at once. A limit such as "stop if more than 5 percent fail" helps as well.

---

**Question 2: What's the difference between `except Exception` and a bare `except:`?**

**Answer:** A bare `except:` catches everything, including `KeyboardInterrupt` (Ctrl+C) and `SystemExit`. So you may not even be able to stop the program. `except Exception` leaves those two alone, but it's still very broad. It's best to name the specific errors that I expect and can handle.

**Why it matters:** A broad `except` also hides your own mistakes. A typing error in a variable name becomes "document could not be read", and you search in the wrong place for hours.

**Follow-up:** When is `except Exception` acceptable?

**Answer:** At the outermost edge of a program, for example in the main loop of a worker, if the error is logged with its traceback.

---

**Question 3: How do you decide whether to catch an error or let it go on?**

**Answer:** I catch it where I can do something sensible: try again, use a default, or tell the user. If I can't, I let it go on, because the caller may know more.

**Why it matters:** Errors that are caught too early disappear. Errors that are never caught stop everything.

**Real example:** The function that calls the model repeats after a timeout. After the third attempt, it passes the error on, and the web service turns it into "The assistant is busy, please try again."

**Follow-up:** Is it good to catch `Exception` anywhere? **Answer:** At the outermost edge of a program, yes: log the error with its traceback, and give the user a friendly message. In the middle of the code, no.

### More questions, short answers

1. **What's the difference between `except Exception` and a bare `except:`?** Bare `except` also catches things like Ctrl+C (`KeyboardInterrupt`). Both are too broad; catch specific errors.
2. **What do `else` and `finally` do in try/except?** `else` runs if no error happened; `finally` always runs.
3. **When would you `raise` an exception?** When a function gets input it can't sensibly handle: fail fast with a clear message.
4. **Why might `0.1 + 0.2 == 0.3` be False, and how do you compare floats?** Binary floating point is approximate; use `math.isclose`.

## Quick revision

| Word | Meaning |
|---|---|
| `try` | The line that can fail, as short as possible |
| `except ValueError as e` | React to exactly this error |
| `else` | Runs if there was no error |
| `finally` | Runs in every case, for tidying up |
| `raise ValueError("...")` | Report bad input yourself |
| `raise` alone | Pass on the error that you've just caught |
| `raise X from e` | A new error that keeps the cause |
| `assert` | For your own assumptions and tests, never for input |

```mermaid
flowchart TB
    A{"Can I do something useful<br/>about the error here?"} -->|"yes"| B["catch the specific error:<br/>repeat, default value, message"]
    A -->|"no, but I know more about it"| C["log it, or raise your own error<br/>with 'from' the original one"]
    A -->|"no"| D["don't catch it,<br/>let it travel up"]
```

**How to read this diagram**

This is the decision you make whenever you think about writing a `try`. Start at the diamond: can I do something useful about the error here?

1. **Yes:** catch the specific error and do it. Try again if the network failed, use a default value if a setting is missing, or show the user a clear message.
2. **No, but I know more about it:** for example, you know which document was being processed. Write that into the log, or raise your own error with `from`. Then the original cause is kept, and yours adds what was going on.
3. **No:** don't catch it. Let it go up to a place that can do something.

The most common bad answer isn't in the picture: `except: pass`. It makes the error disappear, and with it every chance of finding the cause.

## Quick self-check

1. In try/except/else/finally, which block runs when there is **no** error?
2. What's wrong with `assert user_age > 0` for checking a form field?
3. You see a traceback with 30 lines. Where do you start?
4. What does `raise NewError(...) from error` add?

<details>
<summary>Answers</summary>

1. `try`, then `else`, then `finally`.
2. Asserts can be disabled with `python -O`, and they're meant for your own assumptions, not user input. Use `if user_age <= 0: raise ValueError(...)`.
3. At the last line. It has the type of the error and the message.
4. The original error stays visible as the cause.

</details>

## Resources

- [Errors and exceptions](https://docs.python.org/3/tutorial/errors.html): the official tutorial
- [Built-in exceptions](https://docs.python.org/3/builtins/exceptions.html): all the errors and how they're related
- [traceback](https://docs.python.org/3/library/traceback.html): getting a traceback as text, for logs

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Data and errors.

**Previous:** [9: Comprehensions](09_comprehensions.md) · **Next:** [11: Files and paths](11_files_and_paths.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2001_python_basics/topic_03_data_and_errors/10_exceptions.md)*
