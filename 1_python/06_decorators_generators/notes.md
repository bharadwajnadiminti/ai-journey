# Lesson 6: Decorators, generators, context managers and type hints

**Exercises:** `ex1.py` to `ex4.py`, `bonus.py` in this folder.

**How to study this one:** three sittings. Each part is a new idea, so don't rush.
- Sitting 1: quiz, Part A (functions as values), Part B (decorators), then `ex1.py`.
- Sitting 2: Part C (generators), then `ex2.py`.
- Sitting 3: Part D (context managers), Part E (type hints), the worked example, then `ex3.py`, `ex4.py`, `bonus.py`.

Type every example yourself and run it. For decorators, add extra `print` lines and watch the order in which they appear. That's the fastest way to understand them.

---

## Quiz on Lessons 1–5 (answer before reading on)

1. A class has `messages = []` written directly under `class Conversation:`. Two objects are created and one message is added to the first. What does the second one see, and why?
2. What does `@dataclass` write for you?
3. What's the difference between `d["key"]` and `d.get("key")` when the key is missing?

<details>
<summary>Answers</summary>

1. The second one sees the message too. The list belongs to the class, so there's only one list and both objects share it. Create it in `__init__` with `self.messages = []`.
2. `__init__`, `__repr__` and `__eq__`, based on the fields with type hints.
3. `d["key"]` raises a `KeyError`. `d.get("key")` returns `None` (or the default you pass) and doesn't add the key to the dict.

</details>

---

## The big picture

These four tools have one thing in common: they separate **what your code does** from **everything around it**.

```mermaid
flowchart LR
    subgraph around["Everything around it"]
        D["Decorator<br/>measure time, repeat, cache"]
        C["Context manager<br/>open and close safely"]
        T["Type hints<br/>say what goes in and out"]
        G["Generator<br/>deliver data bit by bit"]
    end
    around --> F["Your function<br/>answer the question"]
```

You'll meet all of them in the first AI framework you use. `@tool` makes a function available to an agent (decorator). `for chunk in stream` shows an answer word by word (generator). `with client:` closes the connection (context manager). And from the type hints, the framework knows which arguments the tool needs.

---

# Part A: Functions are values

Decorators look like magic until you've understood one thing. So we'll look at that first and take our time.

## A1. A function can be stored in a variable

You know that a variable can hold a number, a string or a list. It can also hold a **function**:

```python
def shout(text):
    return text.upper() + "!"

print(shout("hello"))   # HELLO!

speak = shout           # no brackets!
print(speak("hello"))   # HELLO!
```

Look closely at `speak = shout`. There are no brackets after `shout`. That's the important difference:

- `shout("hello")` means: **run** the function and give me the result.
- `shout` means: give me the **function itself**, without running it.

After `speak = shout`, both names point to the same function. Nothing was copied, and nothing was run.

## A2. A function can be passed to another function

Because a function is a value, you can hand it over as an argument, just like a number:

```python
def apply_to_all(function, items):
    results = []
    for item in items:
        results.append(function(item))
    return results

print(apply_to_all(shout, ["rag", "agents"]))   # ['RAG!', 'AGENTS!']
print(apply_to_all(len, ["rag", "agents"]))     # [3, 6]
```

`apply_to_all` doesn't know what `function` does. It only knows that it can call it. We used this before without talking about it: `sorted(models, key=len)` and `max(reports, key=...)` both receive a function.

In AI work, you see this all the time. An agent gets a list of **tools**, and each tool is simply a function that you hand over. An evaluation gets a **scoring function**. You pass in "exact match" today and "ask another model" tomorrow, and the rest of the code stays the same.

## A3. A function can be created inside another function

```python
def make_greeting(name):
    def greet():
        return f"Hello {name}"
    return greet            # return the function, don't call it

hello_asha = make_greeting("Asha")
hello_ravi = make_greeting("Ravi")

print(hello_asha())   # Hello Asha
print(hello_ravi())   # Hello Ravi
```

Let's go through it slowly:

1. `make_greeting("Asha")` runs. `name` is `"Asha"`.
2. Inside, a new function `greet` is created. It isn't run yet.
3. `return greet` hands this new function back.
4. We store it in `hello_asha`.
5. Later, `hello_asha()` runs it.

Now comes the surprising part. When we call `hello_asha()`, the function `make_greeting` finished long ago. Its variable `name` should be gone. But `greet` still knows it's `"Asha"`.

An inner function **remembers the variables** from the place where it was created. This is called a **closure**. You don't have to do anything for it. Python does it by itself.

This is useful when you want to prepare something once and use it many times:

```python
def make_prompt_builder(system_prompt):
    def build(question):
        return [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question},
        ]
    return build

ask_tutor = make_prompt_builder("You are a patient AI tutor.")
print(ask_tutor("What is RAG?")[0]["content"])   # You are a patient AI tutor.
print(ask_tutor("What is RAG?")[1]["content"])   # What is RAG?
```

You set the system prompt once. After that, `ask_tutor` only needs the question.

---

# Part B: Decorators

## B1. The problem they solve

You have three functions that call a model, and you want to know how long each of them takes. The obvious way:

```python
import time

def summarise(text):
    start = time.perf_counter()
    time.sleep(0.05)                       # pretend this is a model call
    result = text[:20]
    print(f"summarise took {time.perf_counter() - start:.2f}s")
    return result
```

It works. But you have to write the same three lines in every function. If you want to log to a file instead of printing, you have to change all of them. And the actual job of the function (one line!) is hidden among the measuring code.

What we want is this: keep the function as it is and put the measuring **around it**, from the outside.

## B2. Building one step by step

We already know everything we need. A function that receives a function, creates a new one, and returns it:

```python
def timed(function):
    def wrapper(text):
        start = time.perf_counter()
        result = function(text)            # run the original
        print(f"{function.__name__} took {time.perf_counter() - start:.2f}s")
        return result
    return wrapper

def summarise(text):
    time.sleep(0.05)
    return text[:20]

summarise = timed(summarise)               # replace it with the wrapped version
print(summarise("Employees get 24 days of paid leave."))
```
Output:
```
summarise took 0.05s
Employees get 24 day
```

What happened in `summarise = timed(summarise)`?

1. The original function goes into `timed`.
2. `timed` creates `wrapper`. It remembers the original as `function` (that's the closure from A3).
3. `wrapper` comes back and is stored under the old name `summarise`.

From now on, anybody who calls `summarise(...)` is really calling `wrapper(...)`. It starts the clock, runs the original, stops the clock and passes the result on. The original function has no idea that it's being measured.

```mermaid
sequenceDiagram
    participant Y as Your call
    participant W as wrapper
    participant F as original function
    Y->>W: call with arguments
    Note over W: before: start the clock
    W->>F: pass the arguments on
    F-->>W: result
    Note over W: after: stop the clock, print
    W-->>Y: pass the result on
```

You think you're calling your function. In fact, you're calling the wrapper, which stands in between.

## B3. The `@` sign

Because this pattern is used so often, Python has a short way of writing it:

```python
@timed
def classify(text):
    time.sleep(0.05)
    return "invoice"

print(classify("Total amount: 4,500"))
```

`@timed` above a function means **exactly** the same as `classify = timed(classify)` below it. It's nothing more than that. If a decorator ever confuses you, rewrite it in the long form in your head.

A **decorator** is a function that takes a function and gives back a new one, usually with something added.

## B4. Making it work for every function

Our `wrapper(text)` accepts exactly one argument. That breaks as soon as a function needs two:

```python
@timed
def translate(text, language):
    return f"[{language}] {text}"

translate("hello", "hi")
# TypeError: timed.<locals>.wrapper() takes 1 positional argument but 2 were given
```

The solution is something from Lesson 3: `*args` and `**kwargs`. They collect everything that comes in, and pass it on unchanged:

```python
import functools

def timed(function):
    @functools.wraps(function)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = function(*args, **kwargs)
        print(f"{function.__name__} took {time.perf_counter() - start:.2f}s")
        return result
    return wrapper

@timed
def translate(text, language="en"):
    """Translate a text."""
    return f"[{language}] {text}"

print(translate("hello", language="hi"))
print(translate.__name__, "|", translate.__doc__)   # translate | Translate a text.
```

There's a second new thing: `@functools.wraps(function)`. Without it, the wrapped function would be called `wrapper` and would have lost its docstring. `wraps` copies the name and docstring from the original.

This isn't just cosmetic. In LangChain, the `@tool` decorator reads the **name and docstring** of your function and sends them to the model, so that it knows what the tool is for. If they're lost, the model sees a tool called "wrapper" with no description.

**This is the shape you should know by heart.** Almost every decorator looks like this:

```python
def my_decorator(function):
    @functools.wraps(function)
    def wrapper(*args, **kwargs):
        # something before
        result = function(*args, **kwargs)
        # something after
        return result
    return wrapper
```

## B5. A decorator that's really useful: retry

Calls to a model fail sometimes. The network has a problem, or the service is overloaded. In most cases, it works on the second attempt. So let's build a decorator that tries again:

```python
def retry(function):
    @functools.wraps(function)
    def wrapper(*args, **kwargs):
        for attempt in range(1, 4):
            try:
                return function(*args, **kwargs)
            except ConnectionError as error:
                print(f"attempt {attempt} failed: {error}")
                if attempt == 3:
                    raise                     # give up and pass the error on
                time.sleep(0.01 * attempt)    # wait a little longer each time
    return wrapper

calls = {"count": 0}

@retry
def ask_model(prompt):
    calls["count"] += 1
    if calls["count"] < 3:
        raise ConnectionError("service busy")
    return f"answer to: {prompt}"

print(ask_model("What is RAG?"))
```
Output:
```
attempt 1 failed: service busy
attempt 2 failed: service busy
answer to: What is RAG?
```

Notice two decisions in here:

- It catches only `ConnectionError`. If there's a bug in your code, such as a `KeyError`, trying again won't help. It would only hide the bug.
- After the last attempt, `raise` passes the error on. A retry that silently returns `None` would be much worse, because then the program would continue with a wrong value.

## B6. Decorators with settings

What if you want to choose the number of attempts yourself: `@retry(times=5)`? Look at the brackets. This **calls** `retry` first, and the result of this call has to be the decorator. So we need one more layer:

```python
def retry(times=3, wait=0.01, errors=(ConnectionError,)):
    def decorator(function):
        @functools.wraps(function)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return function(*args, **kwargs)
                except errors:
                    if attempt == times:
                        raise
                    time.sleep(wait * attempt)
        return wrapper
    return decorator

@retry(times=5, errors=(ConnectionError, TimeoutError))
def ask_model(prompt):
    return f"answer to: {prompt}"

print(ask_model("What is LoRA?"))   # answer to: What is LoRA?
```

Three layers, and each has one job:

1. `retry(...)` receives the **settings**.
2. `decorator(function)` receives the **function**.
3. `wrapper(*args, **kwargs)` receives the **arguments** of each call.

Don't try to memorise it. Remember the question that each layer answers: which settings? Which function? Which arguments?

In real projects, you'll usually take a finished library for this, called `tenacity`. But interviewers like to ask for a retry decorator, and now you know what's inside the library.

## B7. Several decorators on one function

```python
def add_a(function):
    @functools.wraps(function)
    def wrapper():
        return "A(" + function() + ")"
    return wrapper

def add_b(function):
    @functools.wraps(function)
    def wrapper():
        return "B(" + function() + ")"
    return wrapper

@add_a
@add_b
def text():
    return "text"

print(text())   # A(B(text))
```

The one closest to the function is applied first. The one at the top is on the outside. So the order can matter: with `@timed` above `@retry`, you measure all the attempts together. The other way round, you measure each attempt on its own.

## B8. Finished decorators that you'll meet

You've already used two: `@dataclass` and `@property`. Here are some more.

**`@functools.lru_cache`** remembers results. If the function is called again with the same arguments, the stored result comes back without running the function:

```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def embed(text):
    print(f"  computing embedding for {text!r}")
    return (len(text), len(text.split()))    # pretend these are numbers from a model

embed("what is rag")
embed("what is rag")      # nothing printed: it came from the cache
print(embed.cache_info())  # CacheInfo(hits=1, misses=1, maxsize=1000, currsize=1)
```

Every embedding costs money, so not computing the same one twice makes sense. There are two rules. The arguments must be hashable (strings and numbers yes, lists no). And the function must always give the same result for the same input. Don't put it on a function that asks "what's in the database right now?"

**`@staticmethod` and `@classmethod`** belong in classes:

```python
class ModelConfig:
    def __init__(self, name, temperature):
        self.name = name
        self.temperature = temperature

    @classmethod
    def from_dict(cls, data):            # cls is the class itself
        return cls(data["name"], data.get("temperature", 0.0))

    @staticmethod
    def is_valid_temperature(value):     # needs neither self nor cls
        return 0 <= value <= 1

config = ModelConfig.from_dict({"name": "small-model"})
print(config.name, config.temperature)               # small-model 0.0
print(ModelConfig.is_valid_temperature(3))           # False
```

- A normal method gets the **object** (`self`).
- A class method gets the **class** (`cls`). It's mostly used for a second way of creating an object, as with `from_dict` here.
- A static method gets neither. It's a normal function that lives in the class because it belongs to the topic.

**In frameworks**, decorators usually **register** something. In FastAPI, `@app.get("/health")` means "when somebody opens this address, run this function". In LangChain, `@tool` means "the model may use this function". In pytest, `@pytest.fixture` means "tests may ask for this". The function isn't changed much. It's added to a list.

This is how that works inside, and it's surprisingly simple:

```python
TOOLS = {}

def tool(function):
    TOOLS[function.__name__] = function    # remember it
    return function                        # give it back unchanged

@tool
def get_weather(city):
    """Current weather for a city."""
    return f"28 degrees in {city}"

@tool
def add(a, b):
    """Add two numbers."""
    return a + b

print(list(TOOLS))                       # ['get_weather', 'add']
print(TOOLS["get_weather"]("Delhi"))      # 28 degrees in Delhi
```

When a model answers "please call `get_weather` with city = Delhi", the agent looks up the name in exactly such a dict and runs the function. That's the core of every agent framework.

---

# Part C: Generators

## C1. The problem: everything at once

You want to process a file with 2 million documents. This is how you've done it so far:

```python
def load_all(count):
    documents = []
    for number in range(count):
        documents.append(f"document {number}")
    return documents
```

This function creates **all** the documents, puts them in a list, and only then gives you the list. With 2 million long texts, your memory is full before you've processed the first one. And if you only wanted to look at the first five, you've waited for nothing.

## C2. `yield`: one at a time

```python
def load_one_by_one(count):
    for number in range(count):
        print(f"  (loading {number})")
        yield f"document {number}"

for document in load_one_by_one(3):
    print("processing", document)
```
Output:
```
  (loading 0)
processing document 0
  (loading 1)
processing document 1
  (loading 2)
processing document 2
```

Look at the order. Loading and processing **alternate**. At no time is there more than one document in memory.

The word that does this is `yield`. Compare it with `return`:

- `return` gives back a value, and the function is **finished**. All its variables are gone.
- `yield` gives back a value, and the function is **paused**. It remembers where it was. The next time a value is needed, it continues from there.

A function with `yield` in it is called a **generator function**. When you call it, it doesn't run at all at first. You get a **generator**, an object that delivers values when asked:

```python
documents = load_one_by_one(3)
print(type(documents))      # <class 'generator'>
print(next(documents))      # "(loading 0)" is printed first, then: document 0
print(next(documents))      # continues: document 1
```

`next(...)` asks for the next value. A `for` loop does nothing else: it keeps calling `next` until there are no more.

```mermaid
sequenceDiagram
    participant L as for loop
    participant G as generator
    L->>G: next value, please
    Note over G: runs until yield
    G-->>L: first value, then pauses
    L->>G: next value, please
    Note over G: goes on after the yield
    G-->>L: second value, then pauses
    L->>G: next value, please
    G-->>L: finished (StopIteration)
```

## C3. A generator can only be used once

This is the trap that everybody falls into:

```python
def numbers():
    yield 1
    yield 2
    yield 3

values = numbers()
print(sum(values))    # 6
print(sum(values))    # 0   it's empty now!
```

After the first pass, the generator is used up. There's no error, just nothing more. If you need the values several times, either call the function again (`numbers()`) or turn it into a list once with `list(numbers())`.

## C4. Generator expressions

You know list comprehensions from Lesson 4. With round brackets instead of square ones, you get a generator:

```python
import sys

as_list = [n * n for n in range(100_000)]
as_generator = (n * n for n in range(100_000))

print(sys.getsizeof(as_list) > 500_000)        # True, more than half a megabyte
print(sys.getsizeof(as_generator) < 500)       # True, a few hundred bytes at most

print(sum(n * n for n in range(100_000)))      # no extra brackets needed inside sum()
```

The list contains all 100,000 results. The generator only contains the instructions for calculating them. For `sum`, `max`, `any` and `all`, a generator is usually the better choice, because they only need one value at a time anyway.

## C5. Pipelines: connecting generators

This is where it gets really useful for AI work. Every step takes documents from the previous one and passes them on:

```python
def read_lines(lines):
    for line in lines:
        yield line.strip()

def skip_empty(lines):
    for line in lines:
        if line:
            yield line

def add_length(lines):
    for line in lines:
        yield {"text": line, "chars": len(line)}

raw = ["  Leave policy  ", "", "VPN guide", "   "]
pipeline = add_length(skip_empty(read_lines(raw)))

for item in pipeline:
    print(item)
# {'text': 'Leave policy', 'chars': 12}
# {'text': 'VPN guide', 'chars': 9}
```

Each document travels through all the steps before the next one is even read. You can put 50 GB through this with almost no memory. And every step is a small function that you can test on its own.

A file opened with `open(...)` already works like this. `for line in file:` reads one line at a time.

## C6. Batches

Many embedding services accept, for example, 96 texts in one call. That's much faster than 96 separate calls. So you need a function that cuts a stream into groups:

```python
def batched(items, size):
    batch = []
    for item in items:
        batch.append(item)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:                 # don't forget the leftover!
        yield batch

for batch in batched(["a", "b", "c", "d", "e"], size=2):
    print(batch)
# ['a', 'b']
# ['c', 'd']
# ['e']
```

The last two lines get forgotten very often. Then the last few documents are missing from the index, and nobody notices, because there's no error message. If you ever write a batch function, always test it with a number that **doesn't** divide evenly.

Python has had this built in since version 3.12: `itertools.batched(items, 2)`. It returns tuples instead of lists. Still, write it yourself once. It's a popular interview question.

## C7. Streaming: why an answer appears word by word

When a chatbot types its answer in front of your eyes, there's a generator behind it. The model produces one piece after the other, and every piece is passed on immediately:

```python
def fake_stream(answer):
    for word in answer.split():
        time.sleep(0.01)          # the model is "thinking"
        yield word + " "

full_text = ""
for piece in fake_stream("RAG looks things up first"):
    print(piece, end="", flush=True)
    full_text += piece
print()
print(len(full_text.split()), "words")   # 5 words
```

- `end=""` prevents a new line after every piece.
- `flush=True` makes it appear immediately instead of being collected first.
- `full_text` collects the pieces, because you'll need the complete answer afterwards for the conversation history.

The real libraries work in the same way: `for chunk in client.stream(...)`. When you use them, you'll recognise the pattern.

## C8. `yield from`

If a generator wants to pass on everything from another one, there's a short form:

```python
def all_documents(sources):
    for source in sources:
        yield from source         # same as: for item in source: yield item

print(list(all_documents([["d1", "d2"], ["d3"]])))   # ['d1', 'd2', 'd3']
```

---

# Part D: Context managers

## D1. The problem: tidying up, even when something goes wrong

You know this from Lesson 4:

```python
from pathlib import Path
Path("notes.txt").write_text("RAG\nLoRA\n", encoding="utf-8")

with open("notes.txt", encoding="utf-8") as file:
    print(file.read().split())   # ['RAG', 'LoRA']
# here the file is closed, whatever happened
```

`with` guarantees that the file is closed at the end, even if an error occurs in the middle. There are many things in programming that have to be tidied up afterwards: files, database connections, network connections, temporary folders, locks. Forgetting it often causes no problem at first. Then, after three days, the server stops because 1,000 connections are still open.

A **context manager** is an object that knows what has to be done **before** and **after**. `with` makes sure that both really happen.

## D2. Writing your own with `@contextmanager`

The easiest way uses a decorator and a generator, so everything that you've just learned:

```python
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

## D3. The long form as a class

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

---

# Part E: Type hints

## E1. What they are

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

## E2. The ones you need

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

## E3. Protocol: "it only has to be able to do this"

In Lesson 5, we had a base class `LLMClient`, and all models had to inherit from it. There's a second way, in which nobody has to inherit from anything:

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

`Protocol` says: "I'll accept any object that has a method `generate` of this form." This is practical if the class comes from a library that you can't change. The capstone of the [AWS track](../../2_aws/level_8_production_ai_architecture/42-enterprise-ai-capstone.md) is built entirely in this way.

## E4. Checking with mypy

```powershell
pip install mypy
mypy my_file.py
```

If your file contains `count_tokens(123)`, mypy reports:

```text
error: Argument 1 to "count_tokens" has incompatible type "int"; expected "str"  [arg-type]
```

Start with type hints on functions: arguments and the return value. You rarely need them on normal variables, because the tools can work those out by themselves.

---

# Worked example: a document pipeline

Everything from this lesson in one program. It reads documents, cuts them into chunks, and "embeds" them in batches, with retry, time measurement and type hints.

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

---

## Common beginner mistakes

- `speak = shout()` instead of `speak = shout`. With brackets, you store the result and not the function.
- Forgetting `return result` in the wrapper. Then every decorated function suddenly returns `None`.
- Forgetting `return wrapper` at the end of the decorator → `TypeError: 'NoneType' object is not callable`.
- Writing `@retry` although the decorator expects settings. Then it has to be `@retry()`, with brackets.
- Leaving out `@functools.wraps`.
- Using a generator twice and wondering why it's empty the second time.
- Forgetting the leftover in a batch function.
- Calling a generator function and expecting something to happen. Nothing runs until somebody asks for a value.
- A context manager without `try` / `finally`.
- Believing that type hints check anything at runtime. They don't. For that, there's Pydantic (Lesson 7).

## Interview questions with full answers

**Question 1: Write a decorator that repeats a function when there's an error. What do you have to look out for?**

**Answer:** Three layers: the outer function takes the settings, the middle one the function, and the inner one the call with `*args, **kwargs`. I repeat only for certain errors, wait longer each time, raise the last error at the end, and use `functools.wraps`.

**Why it matters:** A retry for **every** error hides mistakes and costs money. If the API key is wrong, ten attempts won't help either.

**Follow-up:** When is a retry dangerous?

**Answer:** If the action has an effect that mustn't happen twice, such as a payment or an e-mail. The first attempt may have worked, and only the answer was lost. For this, you need an idempotency key, so that the other side recognises the repetition.

---

**Question 2: When do you use a generator instead of a list?**

**Answer:** When there's a lot of data and I only go through it once, or when the values arrive over time, such as the answer of a model. A generator holds only one value in memory.

**Why it matters:** For 5 million text passages, a list needs many gigabytes. A generator processes them one at a time, or in batches.

**Follow-up:** What are the disadvantages?

**Answer:** It can only be used once, it has no `len`, and you can't jump to a position. Errors also appear later, only when the value is requested.

---

**Question 3: What does `with` do, and how do you write your own context manager?**

**Answer:** It guarantees that the tidying up happens, even after an error. Either with `@contextmanager` and a `yield` inside `try`/`finally`, or as a class with `__enter__` and `__exit__`.

**Why it matters:** Connections that are never closed add up. After some hours, the database refuses new ones, and the application stops working.

**Follow-up:** What happens if you forget `try`/`finally` around the `yield`?

**Answer:** If there's an error in the block, it's raised at the `yield`, and the lines after it don't run. So the tidying up is missing precisely when you need it.

---

## More interview questions, short answers

1. **What is a decorator?** A function that takes a function and returns a new one, usually with extra behaviour. `@timed` above `def f` is short for `f = timed(f)`.
2. **Why `functools.wraps`?** It copies the name and docstring to the wrapper. Otherwise debugging gets harder, and tools that read the docstring (such as LangChain's `@tool`) break.
3. **What's a closure?** An inner function that remembers variables from the function in which it was created, even after that one has finished.
4. **`yield` vs `return`?** `return` ends the function. `yield` pauses it and continues at the same place when the next value is requested.
5. **List vs generator: when do you use which?** A generator for large or endless data and when you go through it once. A list when you need it several times, need its length or need access by position.
6. **What happens if you loop over a generator twice?** The second time, nothing comes out. It's used up.
7. **What does `with` do?** It guarantees setup and cleanup, even when there's an error. It calls `__enter__` and `__exit__`.
8. **How would you write a context manager?** With `@contextmanager`, one `yield`, and `try` / `finally` around it. Or as a class with `__enter__` and `__exit__`.
9. **Does Python enforce type hints?** No. They're for editors, type checkers and libraries that read them, such as FastAPI and Pydantic.
10. **`lru_cache`: when is it dangerous?** If the function's result can change, if the arguments aren't hashable, or if it holds large objects in memory for a long time.
11. **`@classmethod` vs `@staticmethod`?** The first receives the class and is often used for alternative constructors. The second receives nothing and is just a function that belongs to the topic.

## Quick self-check

1. What's the difference between `f` and `f()`?
2. Write `@timed` above `def ask():` in the long form.
3. A decorated function suddenly returns `None`. What did you forget?
4. `gen = (x for x in [1, 2])`. What does `list(gen)` give the first time, and what the second time?
5. How many batches does `batched(range(7), 3)` produce, and how long is the last one?
6. Why does `finally` belong in a context manager?
7. What does `-> str | None` tell the person calling the function?

<details>
<summary>Answers</summary>

1. `f` is the function itself. `f()` runs it and gives the result.
2. `ask = timed(ask)` after the definition.
3. `return result` in the wrapper.
4. `[1, 2]` first, then `[]`, because the generator is used up.
5. Three batches. The last one has length 1.
6. So that the cleanup also happens if there's an error inside the `with` block.
7. There may be no result. They have to check for `None` before using it.

</details>

**Previous:** [Lesson 5](../05_oop/notes.md) · **Next:** [Lesson 7](../07_tooling_and_testing/notes.md)
