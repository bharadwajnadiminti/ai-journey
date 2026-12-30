# 4: Type hints

**[Topic 1: Advanced Python](../README.md#topic-1-advanced-python)** · **Sub-topic 4 of 18** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [3: Context managers](03_context_managers.md) · **Next:** [5: collections, itertools and functools](../topic_02_standard_library/05_collections_itertools_functools.md)

---

## Overview

Type hints say which types go into a function and which one comes out. Python doesn't check them, but your editor, tools such as mypy, and libraries such as FastAPI and Pydantic use them.

**After this sub-topic you can**

- write type hints for functions, lists, dicts and functions as arguments
- express "this may be missing" and "only these values"
- describe with a `Protocol` what an object must be able to do
- let mypy check your code

**Why an AI Engineer needs it:** a framework for agents reads the type hints of your function and turns them into the description of the tool for the model. If they're missing or wrong, the model passes the wrong arguments.

```mermaid
flowchart LR
    H["def search(query: str, limit: int = 5)"] --> E["Editor<br/>completes and warns"]
    H --> M["mypy<br/>checks the whole project"]
    H --> F["FastAPI, Pydantic<br/>check real data"]
    H --> A["Agent framework<br/>describes the tool for the model"]
```

**How to read this diagram**

On the left is one single line of code with type hints. On the right are four tools that all read this same line.

1. **Your editor** suggests methods that fit a string, and it warns you while you're typing if you pass in a number.
2. **mypy** checks the whole project before it runs, also the places you've forgotten.
3. **FastAPI and Pydantic** use it to check real data while the program is running.
4. **An agent framework** makes a description for the model from it: there's a tool called `search`, it needs a text `query` and optionally a number `limit`.

You write it once, and it's used four times. But Python itself isn't in the picture. It ignores the hints. `search(123)` starts without complaint and fails somewhere inside, if none of the four tools has warned you before.

## 1. What they are

You've already seen them in functions and dataclasses:

```python
def count_tokens(text: str, chars_per_token: int = 4) -> int:
    return len(text) // chars_per_token

print(count_tokens("What is RAG?"))   # 3
```

`text: str` means "a string is expected here". `-> int` means "an int comes back".

**Python doesn't check this when it runs.** `count_tokens(123)` starts happily and then fails at `len`. So why bother?

1. **Your editor helps you.** It knows what's inside a variable, suggests the right methods, and underlines mistakes while you're typing.
2. **Others can read it.** You see immediately what goes in and what comes out, without reading the code.
3. **Tools find mistakes.** `mypy` or `pyright` check the whole project before it runs.
4. **AI libraries use them.** This is the most important reason for you. FastAPI, Pydantic and `@tool` in LangChain read your type hints and turn them into a description for the model. Without type hints, the model doesn't know that `city` has to be a string.

## 2. The ones you need

```python
def average(scores: list[float]) -> float:
    return sum(scores) / len(scores)

def count_labels(labels: list[str]) -> dict[str, int]:
    return {label: labels.count(label) for label in labels}

def best(results: list[tuple[str, float]]) -> tuple[str, float]:
    return max(results, key=lambda pair: pair[1])

print(count_labels(["spam", "ok", "spam"]))            # {'spam': 2, 'ok': 1}
print(best([("small", 0.81), ("large", 0.93)]))        # ('large', 0.93)
```

The square brackets say what's inside: `list[float]` is a list of floats, and `dict[str, int]` has strings as keys and ints as values.

**Something may be missing.** This is the most useful hint of all:

```python
def find_document(doc_id: str, documents: dict[str, str]) -> str | None:
    return documents.get(doc_id)

text = find_document("d9", {"d1": "Leave policy"})
if text is None:
    print("not found")         # not found
else:
    print(text.upper())
```

`str | None` means "a string or nothing". If you now write `text.upper()` without checking first, your type checker complains. That's the most frequent error in Python (`'NoneType' object has no attribute ...`), and here it's found before the program has even started. In older code, you'll see `Optional[str]`. It means the same thing.

**Only certain values are allowed:**

```python
from typing import Literal

Role = Literal["system", "user", "assistant"]

def make_message(role: Role, content: str) -> dict[str, str]:
    return {"role": role, "content": content}

print(make_message("user", "hi"))
```

If you type `"usr"` by mistake, the editor underlines it straight away.

**Functions as arguments:**

```python
from collections.abc import Callable, Iterable, Iterator

def score_all(answers: Iterable[str], scorer: Callable[[str], float]) -> list[float]:
    return [scorer(answer) for answer in answers]

def words(text: str) -> Iterator[str]:
    yield from text.split()

print(score_all(words("a bb ccc"), lambda answer: float(len(answer))))   # [1.0, 2.0, 3.0]
```

- `Callable[[str], float]` is a function that takes a string and returns a float.
- `Iterable[str]` is anything you can loop over: a list, a tuple, a generator. For arguments, it's better than `list[str]`, because then your function also accepts generators.
- `Iterator[str]` is the right return type for a simple generator function.

## 3. Protocol: "it only has to be able to do this"

In [Inheritance and composition](../../01_python_basics/topic_04_oop/15_inheritance_and_composition.md), we had a base class `LLMClient`, and all models had to inherit from it. There's a second way, in which nobody has to inherit from anything:

```python
from typing import Protocol

class Model(Protocol):
    def generate(self, prompt: str) -> str: ...

class EchoModel:                          # doesn't inherit from Model!
    def generate(self, prompt: str) -> str:
        return f"echo: {prompt}"

def ask(model: Model, prompt: str) -> str:
    return model.generate(prompt)

print(ask(EchoModel(), "hi"))   # echo: hi
```

`Protocol` says: "I'll accept any object that has a method `generate` of this form." This is practical if the class comes from a library that you can't change. The capstone of the [AWS track](../../12_aws/topic_09_production_architecture/42_enterprise_ai_capstone.md) is built entirely in this way.

```mermaid
flowchart LR
    subgraph I["Base class: you have to belong to the family"]
        A["class MyModel(LLMClient)"] --> B["accepted"]
    end
    subgraph P["Protocol: you only have to be able to do it"]
        C["any class with<br/>generate(prompt) -> str"] --> D["accepted"]
    end
```

**How to read this diagram**

The two boxes show two ways of saying which objects are allowed.

1. **Upper box, base class:** your class has to say explicitly that it belongs to the family, `class MyModel(LLMClient)`. A class that has everything needed but doesn't inherit is rejected.
2. **Lower box, Protocol:** only the ability counts. Any class with a method `generate` that takes a string and returns a string is accepted. It doesn't even need to know that the Protocol exists.

The second one is practical if you can't change the class, because it comes from a library. It also makes tests simple: your fake client only needs the one method and no inheritance.

If you want to share finished code with all the children, take the base class. If you only want to say what you need, take the Protocol.

## 4. Checking with mypy

```shell
pip install mypy
mypy my_file.py
```

If your file contains `count_tokens(123)`, mypy reports:

```text
error: Argument 1 to "count_tokens" has incompatible type "int"; expected "str"  [arg-type]
```

Start with type hints on functions: arguments and the return value. You rarely need them on normal variables, because the tools can work those out by themselves.

## 5. Your own names for types

If a type becomes long, give it a name. The code is then easier to read, and you change it in only one place:

```python
type Message = dict[str, str]
type Vector = list[float]

def last_answer(history: list[Message]) -> str | None:
    """Return the last text of the assistant, or None."""
    for message in reversed(history):
        if message["role"] == "assistant":
            return message["content"]
    return None

print(last_answer([{"role": "user", "content": "Hi"}, {"role": "assistant", "content": "Hello!"}]))
# Hello!
print(last_answer([]))      # None
```

The keyword `type` exists since Python 3.12. In older code, you'll see `Message = dict[str, str]`, which works as well.

## 6. Any: the emergency exit

`Any` switches the check off for a value. It's right at the edge of the program, where you really don't know what's coming, for example directly after `json.loads`. After that, turn the data into something with a fixed type as early as possible.

```python
import json
from dataclasses import dataclass
from typing import Any

@dataclass
class Usage:
    input_tokens: int
    output_tokens: int

def read_usage(text: str) -> Usage:
    data: dict[str, Any] = json.loads(text)
    return Usage(int(data["input"]), int(data["output"]))

print(read_usage('{"input": "120", "output": 30}'))     # Usage(input_tokens=120, output_tokens=30)
```

`object` is the stricter alternative. It also accepts everything, but mypy doesn't let you do anything with the value until you've checked it with `isinstance`.

## Worked example: a document pipeline

Everything from this topic in one program. It reads documents, cuts them into chunks, and "embeds" them in batches, with retry, time measurement and type hints.

```python
import functools
import time
from collections.abc import Callable, Iterable, Iterator
from contextlib import contextmanager

def retry(times: int = 3) -> Callable:
    def decorator(function: Callable) -> Callable:
        @functools.wraps(function)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return function(*args, **kwargs)
                except ConnectionError:
                    print(f"  retry {attempt}")
                    if attempt == times:
                        raise
        return wrapper
    return decorator

@contextmanager
def timer(label: str) -> Iterator[None]:
    start = time.perf_counter()
    try:
        yield
    finally:
        print(f"{label} finished in {time.perf_counter() - start:.1f}s")

def chunk(texts: Iterable[str], size: int) -> Iterator[str]:
    for text in texts:
        for start in range(0, len(text), size):
            yield text[start:start + size]

def batched(items: Iterable[str], size: int) -> Iterator[list[str]]:
    batch: list[str] = []
    for item in items:
        batch.append(item)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:
        yield batch

class FakeEmbedder:
    def __init__(self) -> None:
        self.calls = 0

    @retry(times=3)
    def embed(self, texts: list[str]) -> list[int]:
        self.calls += 1
        if self.calls == 2:                      # the second call fails once
            raise ConnectionError("busy")
        return [len(text) for text in texts]

embedder = FakeEmbedder()
documents = ["Employees get 24 days of paid leave.", "Use the VPN when working remotely."]
index: dict[str, int] = {}

with timer("indexing"):
    for batch in batched(chunk(documents, size=15), size=2):
        for text, vector in zip(batch, embedder.embed(batch)):
            index[text] = vector

print(len(index), "chunks in", embedder.calls, "calls")
```
Output:
```
  retry 1
indexing finished in 0.0s
6 chunks in 4 calls
```

Six chunks in groups of two are three calls. One failed and was repeated, so four in total. Notice how short the main part is: the actual work is only four lines, because each problem was solved in its own place.

If you replace `FakeEmbedder` with a real service, you have the first half of a RAG system.

## How an AI Engineer uses this

This is roughly how an agent framework turns a function into a description for the model:

```python
import inspect
from typing import get_type_hints

def describe(function) -> dict[str, object]:
    """Build a tool description from the signature and the docstring."""
    names = {str: "string", int: "integer", float: "number", bool: "boolean"}
    hints = get_type_hints(function)
    parameters = inspect.signature(function).parameters
    return {
        "name": function.__name__,
        "description": inspect.getdoc(function),
        "parameters": {name: names[hints[name]] for name in parameters},
        "required": [n for n, p in parameters.items() if p.default is inspect.Parameter.empty],
    }

def search_docs(query: str, limit: int = 5) -> str:
    """Search the company documents."""
    return ""

print(describe(search_docs))
# {'name': 'search_docs', 'description': 'Search the company documents.', 'parameters': {'query': 'string', 'limit': 'integer'}, 'required': ['query']}
```

Now you see why the hints must be right. If you'd written `limit: str`, the model would send `"5"` as text, and your search would fail.

## Common mistakes

- Believing that type hints check anything at runtime. They don't. For that, there's Pydantic ([09: Pydantic](../topic_03_testing_and_design/09_pydantic.md)).
- Writing `def f(limit: int = None)`. It has to be `int | None`.
- Using `Any` everywhere to silence mypy. Then you could leave out the hints.
- Writing `list` without its content. `list[str]` helps, `list` hardly does.
- Asking for `list[str]` as an argument when any `Iterable[str]` would do.

## Interview questions with answers

**Question 1: What are type hints good for if Python doesn't check them?**

**Answer:** They're checked by tools before the program runs. The editor completes and warns, mypy checks the whole project, and frameworks use them at runtime to check data or describe tools.

**Why it matters:** Many errors are found while writing and not by a user. And they're documentation that can't get out of date without anybody noticing.

**Real example:** A function changes its return value from `str` to `str | None`. mypy lists all the places that don't yet handle `None`, in 200 files within seconds.

**Follow-up:** Do you need them in a small script? **Answer:** Not necessarily. They pay off as soon as a second person or your future self has to read the code.

---

**Question 2: What's a Protocol, and how is it different from an abstract class?**

**Answer:** A Protocol describes what an object must be able to do. Classes don't have to inherit from it, they only need the right methods. With an abstract class, the subclass has to name its parent.

**Why it matters:** You can also describe classes from other people's libraries that you can't change.

**Real example:** The application expects something with `generate(prompt) -> str`. The real client, a fake for tests and a wrapper with a cache all fit, without having anything in common.

**Follow-up:** Is a Protocol checked at runtime? **Answer:** Normally not. With `@runtime_checkable`, `isinstance` works, but it only checks whether the methods exist, not their arguments.

---

**Question 3: What does `str | None` mean, and why is it so useful?**

**Answer:** The value is a text or it's missing. The type checker then forces you to deal with the second case before you use the text.

**Why it matters:** `'NoneType' object has no attribute` is one of the most frequent errors in Python programs.

**Real example:** `find_user(id) -> User | None`. Without a check, `find_user(7).name` is marked in the editor, long before user 7 is deleted.

**Follow-up:** What's `Optional[str]`? **Answer:** The older way of writing exactly the same thing.

### More questions, short answers

1. **Does Python enforce type hints?** No. They're for editors, type checkers and libraries that read them, such as FastAPI and Pydantic.

## Quick revision

| Hint | Meaning |
|---|---|
| `list[str]`, `dict[str, int]` | With contents |
| `str \| None` | May be missing |
| `Literal["user", "assistant"]` | Only these values |
| `Callable[[str], float]` | A function: text in, number out |
| `Iterable[str]` | Anything you can loop over |
| `Protocol` | An object with certain methods |
| `Any` | No check |

## Quick self-check

1. What does `-> str | None` tell the person calling the function?
2. Does `count("abc")` with `def count(n: int)` raise an error because of the hint?
3. How do you describe a function as an argument that takes two numbers and returns a truth value?

<details>
<summary>Answers</summary>

1. There may be no result. They have to check for `None` before using it.
2. No. Python ignores the hint. mypy would report it.
3. `Callable[[float, float], bool]`

</details>

## Resources

- [typing](https://docs.python.org/3/library/typing.html): the official reference
- [mypy: type hints cheat sheet](https://mypy.readthedocs.io/en/stable/cheat_sheet_py3.html): the most important hints on one page
- [PEP 544: Protocols](https://peps.python.org/pep-0544/): the idea behind `Protocol`

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Advanced Python.

**Previous:** [3: Context managers](03_context_managers.md) · **Next:** [5: collections, itertools and functools](../topic_02_standard_library/05_collections_itertools_functools.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2003_professional_python/topic_01_advanced_python/04_type_hints.md)*
