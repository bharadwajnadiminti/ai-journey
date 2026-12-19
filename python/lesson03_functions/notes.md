# Lesson 3: Functions and modules

**Exercises:** `ex1.py`, `ex2.py`, `ex3.py`, `llm_utils.py` + `ex4_main.py`, `bonus.py` in this folder.

---

## 1. Functions

A function is a recipe card: write it once, give it ingredients (parameters), get a dish back (return value).

```python
import math

def estimate_tokens(text: str, chars_per_token: int = 4) -> int:
    """Estimate token count, rounding up."""
    return math.ceil(len(text) / chars_per_token)

n = estimate_tokens("What is RAG?")   # 3
```

- `def name(parameters):` then an indented body.
- `return` sends a value back and **ends the function right there**.
- No `return` → the function returns `None`.
- `: str` and `-> int` are **type hints**. Python doesn't enforce them, but editors use them to catch mistakes, and FastAPI / Pydantic / agent frameworks read them.
- The `"""docstring"""` explains what it does. One line is enough for small functions.

### return vs print

```python
def bad(x):
    print(x * 2)     # shows on screen, returns None

def good(x):
    return x * 2     # hands the value back

bad(5) + 1    # TypeError: None + 1
good(5) + 1   # 11
```
**Rule: functions return, only the outer layer prints.**

### Returning several values
```python
def min_max(scores):
    return min(scores), max(scores)   # a tuple

low, high = min_max([0.7, 0.9, 0.6])
```

### Early return
```python
def route_model(tokens, is_urgent, user_tier="free"):
    if tokens > 8000:
        return "large-context-model"
    if is_urgent:
        return "fast-model"
    if user_tier == "premium":
        return "best-model"
    return "cheap-model"
```
Each `return` exits, so plain `if`s work here and the code stays flat.

---

## 2. Arguments

```python
def call_llm(prompt, model="gpt-4o-mini", temperature=0.2):
    ...

call_llm("Hi")                               # defaults used
call_llm("Hi", temperature=0.9)              # keyword arg, skip model
call_llm(prompt="Hi", model="claude-haiku")  # all keywords, any order
```
- Positional arguments first, keyword arguments after.
- Parameters with defaults come after the ones without.
- Use keywords whenever the meaning isn't obvious: `call_llm("Hi", stream=True)` beats `call_llm("Hi", "x", 0.9, True)`.

### *args and **kwargs (recognise them for now)
```python
def log(*args, **kwargs):
    print(args)     # tuple of extra positional args
    print(kwargs)   # dict of extra keyword args

log(1, 2, level="info")   # (1, 2)  {'level': 'info'}
```
SDKs pass `**kwargs` around all the time, e.g. forwarding options to an API call.

### Raising errors
```python
def build_prompt(role, question):
    question = question.strip()
    if not question:
        raise ValueError("question must not be empty")
    ...
```
Fail loudly on bad input instead of quietly producing garbage. Handling errors with `try/except` is Lesson 4.

---

## 3. Scope

Variables created inside a function only exist inside it, like notes on a meeting-room whiteboard that get wiped when the meeting ends. Pass data in through parameters, get it out with `return`. Avoid `global`.

```python
def f():
    secret = 42
f()
print(secret)   # NameError
```

## 4. The mutable default trap (interview favourite)

```python
def add_chunk(chunk, chunks=[]):   # the default list is created ONCE
    chunks.append(chunk)
    return chunks

add_chunk("a")   # ['a']
add_chunk("b")   # ['a', 'b']   same list reused!
```
Fix: use `None` and create a fresh list inside.
```python
def add_chunk(chunk, chunks=None):
    if chunks is None:
        chunks = []
    chunks.append(chunk)
    return chunks
```
Same applies to dicts and sets as defaults.

---

## 5. Modules

A module is just a `.py` file you can import, like a recipe book other kitchens can borrow from.

```python
# llm_utils.py
def estimate_tokens(text, chars_per_token=4):
    ...

if __name__ == "__main__":
    print(estimate_tokens("test"))   # self-test, only when run directly
```
```python
# ex4_main.py (same folder)
from llm_utils import estimate_tokens
import math          # standard library
```

- `__name__` is `"__main__"` when you run the file directly, and the module's name (`"llm_utils"`) when it's imported. That's why the self-test doesn't fire on import.
- Run scripts from the folder they live in so Python can find your own modules.
- Import styles: `import math` → `math.ceil()`; `from math import ceil` → `ceil()`. Avoid `from x import *`.

**Where it shows up:** real projects are split into modules like `prompts.py`, `retrieval.py`, `llm_client.py`, `evals.py`. Small functions with clear inputs and outputs are what you unit-test (pytest), what FastAPI routes call, and what agents use as **tools**: an agent tool is a Python function plus a description built from its name, type hints and docstring.

---

## Checklist for a good function

- [ ] Does one job, and the name says what (`estimate_tokens`, not `process`)
- [ ] Returns a value, doesn't print (unless printing is the job)
- [ ] Type hints on parameters and return
- [ ] One-line docstring
- [ ] No mutable default arguments
- [ ] Handles edge cases: empty string, empty list, zero
- [ ] Short enough to read without scrolling

## Quick self-check

1. What does a function without `return` give back?
2. Why is `def f(items=[])` a bug?
3. When does code under `if __name__ == "__main__":` run?
4. Fix this: `def total(xs): print(sum(xs))` so `total([1, 2]) + 1` works.
5. In `call_llm("Hi", temperature=0.9)`, which argument is positional and which is keyword?

<details>
<summary>Answers</summary>

1. `None`.
2. The default list is created once and shared by every call, so items pile up between calls.
3. Only when that file is run directly, not when it's imported.
4. `def total(xs): return sum(xs)`
5. `"Hi"` is positional, `temperature=0.9` is keyword.

</details>
