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

## 6. Deep dive: how a function call works

```python
def add_tax(amount, rate=0.18):
    total = amount * (1 + rate)
    return round(total, 2)

price = add_tax(100)
```
1. Python creates a fresh local scope for this call.
2. `amount` is bound to `100`, `rate` falls back to `0.18`.
3. The body runs; `total` lives only in this call.
4. `return` hands back `118.0` and the local scope is thrown away.
5. `price` now points at `118.0`.

### Passing a list into a function
Arguments are passed as references to the same object. If the function **changes** a mutable object, the caller sees it.
```python
def add_system_prompt(messages):
    messages.insert(0, {"role": "system", "content": "Be concise."})

msgs = [{"role": "user", "content": "Hi"}]
add_system_prompt(msgs)
len(msgs)   # 2, the original list was changed
```
To avoid surprises, either document that the function modifies its input, or return a new list:
```python
def with_system_prompt(messages):
    return [{"role": "system", "content": "Be concise."}] + messages
```

---

## 7. Deep dive: scope (LEGB)

When you use a name, Python looks it up in this order:
1. **L**ocal: inside the current function
2. **E**nclosing: inside any outer function (for nested functions)
3. **G**lobal: the top level of the file
4. **B**uilt-in: `len`, `print`, `sum`, ...

```python
model = "global-model"

def outer():
    model = "outer-model"
    def inner():
        return model        # finds "outer-model" (Enclosing)
    return inner()

outer()     # 'outer-model'
model       # 'global-model', untouched
```
Shadowing a built-in breaks it for the rest of the scope:
```python
sum = 10
sum([1, 2])   # TypeError: 'int' object is not callable
```

### Constants
Module-level values that never change are written in CAPS by convention:
```python
DEFAULT_MODEL = "gpt-4o-mini"
MAX_RETRIES = 3
```

---

## 8. Deep dive: more on arguments

### Unpacking when calling
```python
def make_request(model, temperature, max_tokens):
    ...

args = ["gpt-4o-mini", 0.2, 500]
make_request(*args)            # same as make_request("gpt-4o-mini", 0.2, 500)

config = {"model": "gpt-4o-mini", "temperature": 0.2, "max_tokens": 500}
make_request(**config)         # same as the keyword version
```
`**config` is used constantly: load settings into a dict, then pass them straight into an SDK call.

### Keyword-only arguments
Anything after a bare `*` must be passed by name:
```python
def search(query, *, top_k=5, min_score=0.0):
    ...

search("refund policy", top_k=3)   # fine
search("refund policy", 3)         # TypeError, forces readable calls
```

### Type hints you'll see often
```python
def chunk(text: str, size: int = 500) -> list[str]: ...
def score(results: list[dict]) -> dict[str, float]: ...
def find_user(user_id: int) -> dict | None: ...       # may return None
```

---

## 9. Deep dive: functions are values

A function is an object like any other. You can store it, pass it, return it.

```python
def shout(text):
    return text.upper()

def whisper(text):
    return text.lower()

style = shout
style("hi")     # 'HI'

def apply(func, text):
    return func(text)

apply(whisper, "HELLO")   # 'hello'
```

### lambda: tiny one-line functions
```python
scores = {"rag": 0.91, "llm": 0.75, "agents": 0.88}
sorted(scores.items(), key=lambda pair: pair[1], reverse=True)
# [('rag', 0.91), ('agents', 0.88), ('llm', 0.75)]
```
`key=` takes a function that says what to sort by. Same for `max` and `min`:
```python
max(scores, key=scores.get)   # 'rag'
```

### A tool registry, the core idea behind agents
```python
def get_weather(city: str) -> str:
    """Return the current weather for a city."""
    return f"Sunny in {city}"

def calculate(expression: str) -> str:
    """Evaluate a simple maths expression like '2 + 2'."""
    a, op, b = expression.split()
    a, b = float(a), float(b)
    if op == "+":
        return str(a + b)
    if op == "-":
        return str(a - b)
    raise ValueError(f"unsupported operator: {op}")

TOOLS = {"get_weather": get_weather, "calculate": calculate}

# Pretend the LLM decided to call this:
llm_choice = {"tool": "calculate", "args": {"expression": "2 + 3"}}

tool = TOOLS[llm_choice["tool"]]
result = tool(**llm_choice["args"])
print(result)    # 5.0
```
That's an agent's tool-calling step in miniature: the model picks a tool name and arguments, your code looks up the function and calls it with `**args`.

---

## 10. Deep dive: modules and packages

### Ways to import
```python
import math                    # math.ceil(2.1)
from math import ceil          # ceil(2.1)
from math import ceil, floor
import numpy as np             # alias, a common convention
```

### Packages
A folder of modules is a **package**:
```
my_app/
  __init__.py        # marks the folder as a package (can be empty)
  prompts.py
  llm_client.py
main.py
```
```python
# main.py
from my_app.prompts import build_prompt
```

### Standard library highlights (no install needed)
| Module | Use |
|---|---|
| `math` | `ceil`, `floor`, `sqrt`, `isclose` |
| `random` | random choices, shuffling test data |
| `json` | read/write JSON (Lesson 4) |
| `os` / `pathlib` | files, folders, environment variables |
| `datetime` | dates and times |
| `time` | `sleep`, timing code |
| `collections` | `Counter`, `defaultdict` |
| `logging` | proper logs instead of print (Lesson 7) |

```python
from collections import Counter
Counter("the model reads the docs the end".split()).most_common(1)   # [('the', 3)]
```
You built this by hand in L2 Ex 3. In real code, reach for `Counter`.

### Installed packages
Third-party libraries come from PyPI with `pip install requests` inside your activated venv. `pip freeze > requirements.txt` records versions so others can rebuild the same environment.

### Common import errors
| Error | Usual cause |
|---|---|
| `ModuleNotFoundError: No module named 'llm_utils'` | running from a different folder, or a typo |
| `ModuleNotFoundError: No module named 'requests'` | not installed, or venv not activated |
| `ImportError: cannot import name 'x'` | the function name is misspelled or doesn't exist in that module |
| Your file called `json.py` or `random.py` | it hides the real standard library module. Never name files after stdlib modules |

---

## 11. Worked example: a mini prompt toolkit as a module

`prompt_tools.py`
```python
"""Small helpers for building and sizing prompts."""
import math

CHARS_PER_TOKEN = 4


def estimate_tokens(text: str) -> int:
    """Estimate tokens, rounding up."""
    return math.ceil(len(text) / CHARS_PER_TOKEN)


def build_prompt(role: str, question: str, rules: list[str] | None = None) -> str:
    """Build a prompt with an optional rules section."""
    question = question.strip()
    if not question:
        raise ValueError("question must not be empty")
    if not question.endswith("?"):
        question += "?"

    lines = [f"You are a {role.strip()}."]
    if rules:
        lines.append("Rules:")
        for rule in rules:
            lines.append(f"- {rule}")
    lines.append("")
    lines.append(f"Question: {question}")
    return "\n".join(lines)


def fits(text: str, limit: int) -> bool:
    """True if the estimated tokens are within the limit."""
    return estimate_tokens(text) <= limit


if __name__ == "__main__":
    p = build_prompt("SQL expert", "what is a CTE", ["Answer in 3 bullets"])
    print(p)
    print(estimate_tokens(p), fits(p, 50))
```
`app.py`
```python
from prompt_tools import build_prompt, fits

prompt = build_prompt("data analyst", "How do window functions work")
print("OK to send" if fits(prompt, 100) else "Too long, trim it")
```
Notice: constants in CAPS, one job per function, type hints, docstrings, a self-test guarded by `__name__`, and the caller only imports what it needs.

---

## Interview questions on this lesson

1. **What's the difference between a parameter and an argument?** Parameter is the name in the `def`; argument is the value passed in the call.
2. **What are `*args` and `**kwargs`?** Extra positional arguments as a tuple, extra keyword arguments as a dict.
3. **Explain the mutable default argument problem.** Defaults are evaluated once at definition time, so a list default is shared across calls. Use `None`.
4. **What does `if __name__ == "__main__":` do?** Runs code only when the file is executed directly, not on import.
5. **What is LEGB?** The scope lookup order: Local, Enclosing, Global, Built-in.
6. **Are Python arguments passed by value or by reference?** Neither exactly: "by object reference". The function gets the same object; mutating it is visible outside, rebinding the name isn't.
7. **What is a lambda and when would you use one?** A one-expression anonymous function, mostly for `key=` in `sorted`, `max`, `min`.
8. **Module vs package?** A module is a `.py` file; a package is a folder of modules (usually with `__init__.py`).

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
