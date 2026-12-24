# Lesson 4: Comprehensions, exceptions, file I/O, JSON

**Exercises:** `ex1.py` to `ex4.py`, `bonus.py` in this folder.

**How to study this one:** it's a big lesson, so split it over two sittings.
- Sitting 1: quiz, Part A (comprehensions), Part B (exceptions), then `ex1.py` and `ex2.py`.
- Sitting 2: Part C (files), Part D (JSON), then `ex3.py`, `ex4.py`, `bonus.py`.

Type every example into a scratch file and run it yourself. Reading code is not the same as writing it.

---

## Quiz on Lessons 1–3 (answer before reading on)

1. What does a function return if it has no `return` statement?
2. `config = {"model": "gpt-4o-mini"}`. What happens with `config["top_p"]`? And with `config.get("top_p", 1.0)`? Does either one change the dict?
3. Why is `def add(item, items=[])` a bug, and how do you fix it?

---

## The big picture

So far, your data was written directly in the program, and everything went well. In reality, data comes from files and services, and things go wrong all the time: a file is missing, a line is broken, a model answers with half a JSON object. This lesson makes your programs ready for that.

```mermaid
flowchart LR
    F["questions.jsonl<br/>(Part C and D)"] --> R["read line by line"]
    R --> T{"Is the line<br/>valid? (Part B)"}
    T -->|"no"| L["note the error,<br/>go on with the next"]
    T -->|"yes"| C["clean and filter<br/>(Part A)"]
    C --> S["report.json<br/>(Part D)"]
    L --> S
```

You'll build exactly this pipeline in the worked example at the end. Most programs for preparing data for a RAG system or for an evaluation have the same shape.

---

# Part A: Comprehensions

## A1. The problem comprehensions solve

You've already written this pattern many times: start with an empty list, loop, add things to it.

```python
scores = [0.72, 0.88, 0.65, 0.91]

percentages = []                 # 1. empty list
for s in scores:                 # 2. loop
    percentages.append(s * 100)  # 3. add the transformed item

print(percentages)   # [72.0, 88.0, 65.0, 91.0]
```

That's 3 lines to say one simple thing: "give me every score times 100".
A **list comprehension** says it in one line:

```python
percentages = [s * 100 for s in scores]
```

Same result. Nothing new is happening underneath; it's just a shorter way to write that exact loop.

## A2. How to read one

Read it left to right as a sentence:

```python
[s * 100   for s in scores]
#  ↑            ↑
#  what to     where the items
#  put in the  come from
#  new list
```

"Make a list of `s * 100`, for each `s` in `scores`."

A trick for writing one: write the normal loop first, then move the `append(...)` part to the front.

```python
for s in scores:
    result.append(s * 100)
#                 ^^^^^^^  this moves to the front

[s * 100 for s in scores]
```

## A3. Filtering: keep only some items

Add `if condition` at the end to keep only items where the condition is True.

```python
scores = [0.72, 0.88, 0.65, 0.91]

high = [s for s in scores if s > 0.75]
print(high)   # [0.88, 0.91]
```

The loop version, so you can see they're the same:

```python
high = []
for s in scores:
    if s > 0.75:
        high.append(s)
```

**Counting with a comprehension** (this is what L1 Ex 4 part 4 needed):
```python
count = len([s for s in scores if s > 0.75])   # 2
```

## A4. Transform and filter together

```python
words = ["RAG", "  agents ", "", "LLM", "   "]

clean = [w.strip().lower() for w in words if w.strip()]
print(clean)   # ['rag', 'agents', 'llm']
```
Read it: "for each `w` in `words`, **if** `w.strip()` is not empty, put `w.strip().lower()` in the list."
Remember, an empty string is falsy, so `if w.strip()` drops blanks.

## A5. if/else inside a comprehension (different position!)

This catches everyone at first. There are two different "ifs":

| You want to... | Where the `if` goes | Example |
|---|---|---|
| **drop** some items | at the **end** | `[x for x in nums if x > 0]` |
| **change** items, keeping all of them | at the **front**, with `else` | `[x if x > 0 else 0 for x in nums]` |

```python
nums = [5, -2, 8, -1]

[x for x in nums if x > 0]          # [5, 8]          2 items dropped
[x if x > 0 else 0 for x in nums]   # [5, 0, 8, 0]    all 4 kept, some changed

labels = ["pass" if s >= 0.75 else "fail" for s in [0.9, 0.6, 0.8]]
# ['pass', 'fail', 'pass']
```

## A6. Dict comprehensions

Same idea, but with curly braces and `key: value`.

```python
words = ["rag", "embedding", "llm"]

lengths = {w: len(w) for w in words}
print(lengths)   # {'rag': 3, 'embedding': 9, 'llm': 3}
```

Very common: transform or filter an existing dict with `.items()`.

```python
prices = {"gpt-4o-mini": 0.15, "big-model": 5.00, "small-model": 0.10}

cheap = {name: p for name, p in prices.items() if p < 1}
# {'gpt-4o-mini': 0.15, 'small-model': 0.1}

in_rupees = {name: round(p * 85, 2) for name, p in prices.items()}
# {'gpt-4o-mini': 12.75, 'big-model': 425.0, 'small-model': 8.5}
```

## A7. Set comprehensions

Curly braces with just a value (no colon) give a set, so duplicates disappear.

```python
chunks = [
    {"source": "hr.pdf", "text": "..."},
    {"source": "it.pdf", "text": "..."},
    {"source": "hr.pdf", "text": "..."},
]
sources = {c["source"] for c in chunks}
print(sources)   # {'hr.pdf', 'it.pdf'}  (order may differ, sets have no order)
```

## A8. Generator expressions (just recognise them for now)

Round brackets instead of square ones give a **generator**: it produces items one at a time instead of building the whole list in memory.

```python
total = sum(len(w) for w in words)   # no [] needed inside a function call
```
For a few items it makes no difference. For millions of rows it saves a lot of memory. Generators are covered properly in Lesson 6.

## A9. Nested loops in a comprehension

```python
models = ["small", "large"]
temps = [0.0, 0.7]

runs = [(m, t) for m in models for t in temps]
# [('small', 0.0), ('small', 0.7), ('large', 0.0), ('large', 0.7)]
```
The `for`s are in the same order as normal nested loops (outer first).

Flattening a list of lists:
```python
batches = [["c1", "c2"], ["c3"], ["c4", "c5"]]
all_chunks = [c for batch in batches for c in batch]
# ['c1', 'c2', 'c3', 'c4', 'c5']
```

## A10. When NOT to use a comprehension

- If it no longer fits on one readable line, use a normal loop.
- If you need `print`, multiple steps, or `try/except` per item, use a normal loop.
- Never use a comprehension just for side effects: `[print(x) for x in items]` builds a useless list of `None`s. Write a `for` loop.

**Rule of thumb:** comprehensions are for **building a new collection** from an existing one. That's it.

## A11. Where this shows up in AI work

```python
# Strip and drop empty chunks before embedding
clean_chunks = [c.strip() for c in raw_chunks if c.strip()]

# Pull the text out of retrieved results
texts = [hit["text"] for hit in search_results]

# Keep only confident results
good = [hit for hit in search_results if hit["score"] >= 0.8]

# Build chat messages from a list of questions
messages = [{"role": "user", "content": q} for q in questions]

# Map document id -> metadata for quick lookup
by_id = {doc["id"]: doc for doc in documents}
```

---

# Part B: Exceptions (errors) and how to handle them

## B1. What is an exception?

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

## B2. How to read a traceback (very important skill)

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

## B3. Errors you'll see all the time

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

## B4. try / except: your first error handler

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

## B5. Catch specific errors, not everything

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

## B6. Getting the error message: `as`

```python
try:
    value = int("abc")
except ValueError as error:
    print(f"Could not convert: {error}")
# Could not convert: invalid literal for int() with base 10: 'abc'
```
`error` is just a variable name (people often write `e` or `err`). It holds the exception object, and printing it shows the message.

## B7. Handling several kinds of errors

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
safe_average([])            # Empty list, returning 0  → 0.0
safe_average([1, "two"])    # List contains something... → None
```
Python checks the `except` blocks top to bottom and runs the first one that matches.

Same handling for two errors? Put them in a tuple:
```python
except (ValueError, TypeError):
    ...
```

## B8. else and finally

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

`finally` is for clean-up that must happen no matter what: closing a connection, releasing a lock. For files you'll use `with` instead (Part C), which does this for you.

## B9. raise: creating your own errors

Sometimes *your* function should refuse bad input. You did this in L3 Ex 3:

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

## B10. Re-raising: log it, then let it continue

```python
try:
    response = call_llm(prompt)
except TimeoutError:
    print("LLM call timed out")   # in real code: logging, Lesson 7
    raise                         # bare raise = send the same error on up
```
Use this when you want to record that something happened but can't actually fix it here.

## B11. assert: a self-check for things that must be true

`assert` means: "I'm sure this is True. If it isn't, stop immediately."

```python
total = 2 + 2
assert total == 4                       # True, nothing happens
assert total == 5, "maths is broken"    # False → AssertionError: maths is broken
```

How it reads: `assert <condition>, <optional message>`.
- Condition True → nothing happens, the program continues.
- Condition False → Python raises `AssertionError` with your message.

**When to use it:**
- Quick self-tests, like the one in `llm_utils.py`: `assert estimate_tokens("Hello") == 2`.
- Tests. `pytest` (Lesson 7) is built entirely around `assert`.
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

## B12. Why `math.isclose()` exists: comparing floats

From Lesson 1: floats are stored in binary, so most decimals are **approximately** right, not exactly right.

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

## B13. Two styles: check first, or try and handle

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

## B14. Where this shows up in AI work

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
- The LLM returns text that isn't valid JSON → catch `json.JSONDecodeError` (Part D).
- An API key is missing → `raise ValueError("OPENAI_API_KEY is not set")` at startup.
- A user uploads an empty document → validate and raise before you waste money embedding it.

---

# Part C: Reading and writing files

## C1. Why files?

So far everything vanished when the program ended. Files let you **save** data and **load** it later: prompts, datasets, eval results, logs, config.

## C2. Opening a file: `with open(...)`

```python
with open("notes.txt", "w", encoding="utf-8") as f:
    f.write("Hello file\n")
```

Piece by piece:
- `open("notes.txt", "w", encoding="utf-8")` opens the file.
  - `"notes.txt"` is the path (here: in the folder you run the script from).
  - `"w"` is the **mode** (write).
  - `encoding="utf-8"` says how to turn text into bytes. **Always pass it on Windows**, otherwise characters like ₹ or emojis can break.
- `as f` gives the open file a name, `f`.
- Everything indented under `with` can use `f`.
- When the indented block ends, Python **closes the file automatically**, even if an error happened inside.

Think of `with` as a library book that returns itself to the shelf when you walk out, so you can never forget.

The old way (avoid it):
```python
f = open("notes.txt", "w", encoding="utf-8")
f.write("Hello\n")
f.close()          # easy to forget, and skipped entirely if an error happens before it
```

## C3. File modes

| Mode | Meaning | If the file exists | If it doesn't exist |
|---|---|---|---|
| `"r"` | read (default) | reads it | `FileNotFoundError` |
| `"w"` | write | **wipes it**, starts empty | creates it |
| `"a"` | append | adds to the end | creates it |
| `"x"` | create | `FileExistsError` | creates it |

`"w"` deletes what was there. Use `"a"` when you want to add to an existing file (like a log).

## C4. Writing

```python
prompts = ["What is RAG?", "Explain embeddings", "Why chunk documents?"]

with open("prompts.txt", "w", encoding="utf-8") as f:
    for p in prompts:
        f.write(p + "\n")       # write does NOT add a newline for you
```
`write()` writes exactly the string you give it. Forget the `"\n"` and everything ends up on one line.

Appending one more line later:
```python
with open("prompts.txt", "a", encoding="utf-8") as f:
    f.write("What is an agent?\n")
```

## C5. Reading

Three common ways:

```python
# 1. The whole file as one string
with open("prompts.txt", "r", encoding="utf-8") as f:
    text = f.read()
print(text)

# 2. Line by line (best for big files: only one line in memory at a time)
with open("prompts.txt", encoding="utf-8") as f:
    for line in f:
        print(line.strip())     # each line ends with "\n", strip removes it

# 3. All lines as a list
with open("prompts.txt", encoding="utf-8") as f:
    lines = f.read().splitlines()   # ['What is RAG?', 'Explain embeddings', ...]
```

Clean lines and skip blanks, with a comprehension from Part A:
```python
with open("prompts.txt", encoding="utf-8") as f:
    prompts = [line.strip() for line in f if line.strip()]
```

## C6. Paths and pathlib (the modern way)

```python
from pathlib import Path

data_dir = Path("data")
data_dir.mkdir(exist_ok=True)         # create the folder if it isn't there

file_path = data_dir / "prompts.txt"  # "/" joins paths, works on Windows too
print(file_path)                      # data\prompts.txt on Windows

file_path.write_text("line 1\nline 2\n", encoding="utf-8")
content = file_path.read_text(encoding="utf-8")

file_path.exists()      # True
file_path.name          # 'prompts.txt'
file_path.suffix        # '.txt'
file_path.stem          # 'prompts'

for p in data_dir.glob("*.txt"):     # every .txt file in the folder
    print(p.name)
```
`Path` handles Windows backslashes vs Mac/Linux slashes for you. Prefer it over building paths with strings.

**Relative paths depend on where you run the script from.** `open("data.txt")` looks in your terminal's current folder, not necessarily the script's folder. To always mean "next to this script":
```python
HERE = Path(__file__).parent
data_file = HERE / "data.txt"
```

## C7. Files + exceptions together

```python
from pathlib import Path

def load_prompts(path):
    """Read non-empty lines from a text file. Return [] if the file is missing."""
    try:
        with open(path, encoding="utf-8") as f:
            return [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print(f"{path} not found, starting with no prompts")
        return []

load_prompts("does_not_exist.txt")   # prints the message, returns []
```

## C8. Where this shows up in AI work

- Loading documents to chunk and embed for RAG.
- Saving prompts as `.txt` files so they can be edited without touching code.
- Reading eval datasets and writing eval reports.
- Logs: appending one line per request.

---

# Part D: JSON

## D1. What is JSON?

JSON (JavaScript Object Notation) is a **text format** for structured data. It looks almost exactly like Python dicts and lists:

```json
{
  "model": "gpt-4o-mini",
  "temperature": 0.2,
  "stream": false,
  "stop": null,
  "messages": [
    {"role": "user", "content": "What is RAG?"}
  ]
}
```
It's the language APIs speak. Every LLM API request you send and every response you get back is JSON. Config files, datasets and structured LLM outputs are JSON too.

## D2. JSON vs Python: the small differences

| JSON | Python |
|---|---|
| `{"a": 1}` object | `dict` |
| `[1, 2]` array | `list` |
| `"text"` (double quotes only!) | `str` |
| `1`, `2.5` | `int`, `float` |
| `true` / `false` | `True` / `False` |
| `null` | `None` |

Watch out:
- JSON needs **double quotes**. `{'a': 1}` is valid Python but **invalid JSON**.
- JSON has no trailing commas: `[1, 2,]` is invalid.
- JSON keys are always strings.

## D3. The four functions you need

```python
import json
```

| Function | Direction | Works with |
|---|---|---|
| `json.dumps(obj)` | Python → JSON **string** | strings ("dump **s**tring") |
| `json.loads(text)` | JSON string → Python | strings ("load **s**tring") |
| `json.dump(obj, f)` | Python → JSON **file** | open files |
| `json.load(f)` | JSON file → Python | open files |

Memory trick: the **s** stands for **string**.

## D4. Strings: dumps and loads

```python
import json

request = {"model": "gpt-4o-mini", "temperature": 0.2, "stream": False, "stop": None}

text = json.dumps(request)
print(text)          # {"model": "gpt-4o-mini", "temperature": 0.2, "stream": false, "stop": null}
print(type(text))    # <class 'str'>   it's just text now

pretty = json.dumps(request, indent=2)   # human-readable, one key per line
print(pretty)

back = json.loads(text)
print(back["model"])   # gpt-4o-mini
print(type(back))      # <class 'dict'>
```
Notice `False` became `false` and `None` became `null`, and back again on the way in.

## D5. Files: dump and load

```python
import json

results = {"accuracy": 0.6, "correct": 3, "total": 5, "failures": ["What is 2 + 2?"]}

# Save
with open("report.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

# Load
with open("report.json", encoding="utf-8") as f:
    loaded = json.load(f)

print(loaded["accuracy"])   # 0.6
```
- `indent=2` makes the file readable.
- `ensure_ascii=False` keeps characters like ₹ or Hindi text readable in the file instead of turning them into `\u20b9`.

## D6. When JSON is broken: JSONDecodeError

LLMs are asked to "reply in JSON" all the time, and sometimes they don't: they add extra text, use single quotes, or stop halfway.

```python
import json

llm_output = "Sure! Here is the JSON: {'answer': 'Paris'}"

try:
    data = json.loads(llm_output)
except json.JSONDecodeError as e:
    print(f"Model did not return valid JSON: {e}")
    data = None
```
**Never assume model output is valid JSON.** Always parse inside `try/except`, then check the keys you need are actually there:

```python
def parse_answer(text):
    """Parse an LLM reply like {"answer": ..., "confidence": ...}. Return dict or None."""
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict) or "answer" not in data:
        return None
    return data

parse_answer('{"answer": "Paris", "confidence": 0.9}')   # {'answer': 'Paris', 'confidence': 0.9}
parse_answer("Paris")                                     # None
parse_answer('{"confidence": 0.9}')                       # None (no answer key)
```
`isinstance(data, dict)` checks the type: valid JSON could also be a list or a number.

Later, Pydantic (Lesson 7) does this validation for you, and LLM APIs offer "structured output" modes. But the idea is exactly this.

## D7. JSON Lines (.jsonl): one record per line

Eval datasets and fine-tuning data usually use **JSONL**: each line is its own complete JSON object.

```
{"question": "Capital of France?", "expected": "Paris"}
{"question": "2 + 2?", "expected": "4"}
```
Why? You can read huge files line by line, and append new records without rewriting the file.

```python
import json

rows = [
    {"question": "Capital of France?", "expected": "Paris"},
    {"question": "2 + 2?", "expected": "4"},
]

# Write: one json.dumps per line
with open("eval.jsonl", "w", encoding="utf-8") as f:
    for row in rows:
        f.write(json.dumps(row) + "\n")

# Read: one json.loads per line
with open("eval.jsonl", encoding="utf-8") as f:
    loaded = [json.loads(line) for line in f if line.strip()]

print(loaded[1]["expected"])   # 4
```

---

# Worked example: a mini eval pipeline using everything

Read the dataset from a file, score it with comprehensions, survive bad data, save a JSON report.

```python
import json
from pathlib import Path

DATA = Path("eval_data.jsonl")
REPORT = Path("eval_report.json")

# 1. Create a small dataset file (normally it already exists)
rows = [
    {"question": "Capital of France?", "expected": "Paris", "predicted": " paris"},
    {"question": "2 + 2?", "expected": "4", "predicted": "five"},
    {"question": "Largest planet?", "expected": "Jupiter", "predicted": "Jupiter"},
]
with open(DATA, "w", encoding="utf-8") as f:
    for row in rows:
        f.write(json.dumps(row) + "\n")
    f.write("this line is broken\n")          # a bad line, on purpose


def load_jsonl(path):
    """Load a JSONL file, skipping lines that aren't valid JSON."""
    records, bad_lines = [], 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                bad_lines += 1
    return records, bad_lines


def normalize(text):
    return text.strip().lower()


# 2. Load and score
records, bad_lines = load_jsonl(DATA)
results = [normalize(r["predicted"]) == normalize(r["expected"]) for r in records]
correct = sum(results)                          # True counts as 1, False as 0
accuracy = correct / len(records) if records else 0.0
failures = [r["question"] for r, ok in zip(records, results) if not ok]

# 3. Save the report
report = {
    "total": len(records),
    "correct": correct,
    "accuracy": round(accuracy, 4),
    "failures": failures,
    "skipped_bad_lines": bad_lines,
}
with open(REPORT, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)

print(json.dumps(report, indent=2))
```
Output:
```json
{
  "total": 3,
  "correct": 2,
  "accuracy": 0.6667,
  "failures": [
    "2 + 2?"
  ],
  "skipped_bad_lines": 1
}
```
Things to notice: `sum()` on a list of booleans counts the `True`s; `zip` pairs each record with its result; one broken line didn't crash the run; the report is saved as JSON so a dashboard (or you, next week) can read it.

---

## Common beginner mistakes

- Putting the `if` in the wrong place in a comprehension (A5).
- Writing a comprehension so long nobody can read it. Use a loop.
- `except:` with no error type, or `except Exception: pass`. It hides real bugs.
- Wrapping huge blocks of code in one `try`. Keep the `try` block small, only around the line that can fail.
- Using `assert` to validate user input instead of `raise ValueError`.
- Comparing floats with `==`.
- Opening a file with `"w"` when you meant `"a"`, and wiping it.
- Forgetting `"\n"` with `write()`.
- Leaving out `encoding="utf-8"` on Windows.
- Mixing up `json.load` (file) and `json.loads` (string).
- Trusting LLM output to be valid JSON.

## Interview questions with full answers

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

**Question 3: A 20 GB JSONL file has to be processed. How do you read it?**

**Answer:** Line by line, with `for line in file`. Only one line is in memory at a time. `file.read()` or `json.load` would load everything at once.

**Why it matters:** A server often has less memory than the file needs. The program then slows down or is stopped by the operating system.

**Follow-up:** Why JSONL and not one large JSON file?

**Answer:** In JSONL, every line is complete in itself. I can read it piece by piece, append to it, and a broken line only affects itself. A normal JSON file has to be read to the end before it's valid.

---

## More interview questions, short answers

1. **List comprehension vs a for loop?** Same result; a comprehension is a shorter way to build a new list. Use a loop when the logic is complex or has side effects.
2. **List comprehension vs generator expression?** `[]` builds the whole list in memory; `()` produces items one at a time, using little memory.
3. **What's the difference between `except Exception` and a bare `except:`?** Bare `except` also catches things like Ctrl+C (`KeyboardInterrupt`). Both are too broad; catch specific errors.
4. **What do `else` and `finally` do in try/except?** `else` runs if no error happened; `finally` always runs.
5. **When would you `raise` an exception?** When a function gets input it can't sensibly handle: fail fast with a clear message.
6. **Why use `with` to open files?** It closes the file automatically, even if an error happens.
7. **`json.load` vs `json.loads`?** File vs string.
8. **Why might `0.1 + 0.2 == 0.3` be False, and how do you compare floats?** Binary floating point is approximate; use `math.isclose`.
9. **What's JSONL and why use it?** One JSON object per line; easy to stream and append, common for datasets.
10. **How do you handle an LLM that sometimes returns invalid JSON?** Parse inside try/except, validate the keys/types, and retry or fall back if it fails.

## Quick self-check

1. Rewrite as a comprehension: `out = []` / `for w in words:` / `if len(w) > 3:` / `out.append(w.upper())`
2. What's the output of `[x if x % 2 == 0 else -x for x in [1, 2, 3]]`?
3. What does `{c["source"] for c in chunks}` produce, a list, dict or set?
4. In try/except/else/finally, which block runs when there is **no** error?
5. What's wrong with `assert user_age > 0` for checking a form field?
6. Which mode do you use to add a line to the end of an existing log file?
7. Which function turns a Python dict into a JSON string?
8. `json.loads("{'a': 1}")`. Does this work? Why?

<details>
<summary>Answers</summary>

1. `out = [w.upper() for w in words if len(w) > 3]`
2. `[-1, 2, -3]`
3. A set (curly braces, no colon).
4. `try`, then `else`, then `finally`.
5. Asserts can be disabled with `python -O`, and they're meant for your own assumptions, not user input. Use `if user_age <= 0: raise ValueError(...)`.
6. `"a"` (append).
7. `json.dumps`.
8. No, it raises `JSONDecodeError`. JSON requires double quotes: `'{"a": 1}'`.

</details>

**Previous:** [Lesson 3](../03_functions/notes.md) · **Next:** [Lesson 5](../05_oop/notes.md)
