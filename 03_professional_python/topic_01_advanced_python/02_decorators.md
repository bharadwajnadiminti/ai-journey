# 2: Decorators

**[Topic 1: Advanced Python](../README.md#topic-1-advanced-python)** · **Sub-topic 2 of 18** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [1: Iterators and generators](01_iterators_and_generators.md) · **Next:** [3: Context managers](03_context_managers.md)

---

## Overview

A decorator adds something to a function without changing its code: measuring the time, trying again, remembering results. You recognise it by the `@` above the `def`.

**After this sub-topic you can**

- explain what `@something` stands for in the long form
- write a decorator for any function, with and without settings
- use `functools.wraps` and say what goes wrong without it
- understand `@tool`, `@app.get` and `@pytest.fixture`

**Why an AI Engineer needs it:** `@tool` turns a function into a tool for an agent. `@retry` repeats a call to a model. `@app.post("/chat")` turns a function into an address of a web service. Decorators are the usual way in which frameworks connect your code with theirs.

## Warm-up quiz (answer before reading on)

1. A class has `messages = []` written directly under `class Conversation:`. Two objects are created and one message is added to the first. What does the second one see, and why?
2. What does `@dataclass` write for you?
3. What's the difference between `d["key"]` and `d.get("key")` when the key is missing?

<details>
<summary>Answers</summary>

1. The second one sees the message too. The list belongs to the class, so there's only one list and both objects share it. Create it in `__init__` with `self.messages = []`.
2. `__init__`, `__repr__` and `__eq__`, based on the fields with type hints.
3. `d["key"]` raises a `KeyError`. `d.get("key")` returns `None` (or the default you pass) and doesn't add the key to the dict.

</details>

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

**How to read this diagram**

On the right is your function with the real task: answer the question. On the left are four tools that deal with everything around it.

1. **Decorator:** adds something to a function without changing its code, for example measuring the time, repeating or caching.
2. **Context manager:** opens something and closes it again safely.
3. **Type hints:** say what goes into the function and what comes out.
4. **Generator:** delivers data bit by bit instead of all at once.

They have one idea in common: your function stays small and does only its own job. If measuring, repeating and closing were all inside it, three lines of real work would disappear among thirty other lines.

You'll meet all of them in the first AI framework you use. `@tool` makes a function available to an agent (decorator). `for chunk in stream` shows an answer word by word (generator). `with client:` closes the connection (context manager). And from the type hints, the framework knows which arguments the tool needs.

## 1. A function can be stored in a variable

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

## 2. A function can be passed to another function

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

## 3. A function can be created inside another function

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

## 4. The problem they solve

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

## 5. Building one step by step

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
2. `timed` creates `wrapper`. It remembers the original as `function` (that's the closure from [section 3](#3-a-function-can-be-created-inside-another-function)).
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

**How to read this diagram**

Time runs from top to bottom. On the left is your call, in the middle the wrapper, and on the right your original function.

1. **You call the function** as always, with its arguments.
2. **The call arrives at the wrapper,** not at your function. It starts the clock.
3. **The wrapper calls the original function** and passes the arguments on.
4. **The original does its work** and returns the result to the wrapper.
5. **The wrapper stops the clock** and prints the time.
6. **It passes the result on to you.** If it forgot this, you'd always get `None`. That's the most common mistake when writing a decorator.

You think you're calling your function. In fact, you're calling the wrapper, which stands in between.

**A decorator puts a second function around yours. The call goes through it on the way in and on the way out:**

```text
                 +------------------ @timed: wrapper ------------------+
                 |                                                     |
                 |  before:          +---------------+   after:        |
your call -----> |  start clock ---> |     ask()     | ---> stop clock | -----> result
                 |                   | your function |                 |
                 |                   +---------------+                 |
                 |                                                     |
                 +-----------------------------------------------------+
```

**How to read this diagram**

This is the same thing as before, but drawn as a shell. The outer box is the wrapper, and the inner one is your function `ask()`.

1. **Your call comes from the left** and first meets the outer box.
2. **"before":** the clock is started.
3. **The inner box:** your function runs, without knowing anything about the clock.
4. **"after":** the clock is stopped.
5. **The result leaves on the right.**

You can put anything into the places "before" and "after". Before: check whether the answer is already in the cache, or whether the user has the right to do this. After: write into the log, count the tokens. The wrapper can even call the inner function several times. That's exactly what the next decorator does, `retry`.

## 6. The `@` sign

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

## 7. Making it work for every function

Our `wrapper(text)` accepts exactly one argument. That breaks as soon as a function needs two:

```python
@timed
def translate(text, language):
    return f"[{language}] {text}"

translate("hello", "hi")
# TypeError: timed.<locals>.wrapper() takes 1 positional argument but 2 were given
```

The solution is something from [Functions and arguments](../../01_python_basics/topic_02_functions_and_modules/06_functions_and_arguments.md): `*args` and `**kwargs`. They collect everything that comes in, and pass it on unchanged:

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

## 8. A decorator that's really useful: retry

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

## 9. Decorators with settings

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

**Three layers, and each one has its own job:**

```text
@retry(times=5)
def ask(text): ...

retry(times=5)             1. takes the settings,   returns  decorator
  decorator(ask)           2. takes the function,   returns  wrapper
    wrapper("Hi")          3. takes the arguments,  runs on every call
```

**How to read this diagram**

A decorator with settings has one level more. The indentation shows three functions, one inside the other.

1. **`retry(times=5)`** is called first. It only takes the setting and returns the real decorator.
2. **`decorator(ask)`** is called next, automatically because of the `@`. It gets your function and returns the wrapper.
3. **`wrapper("Hi")`** runs every time you call `ask("Hi")`. It knows the 5 from the first level and the function from the second.

The first two happen only once, when Python reads the file. Only the third happens with every call.

**A help for reading:** `@timed` without brackets has two levels, because it gets the function directly. `@retry(times=5)` with brackets has three, because something has to accept the 5 first.

## 10. Several decorators on one function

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

```text
@timed                 timed    start the clock
@retry                   retry    first attempt, second attempt ...
def ask(text):             ask      the real work
                         retry    done, or give up
                       timed    stop the clock

Read it like layers: the top one is on the outside and sees everything inside it.
```

**How to read this diagram**

On the left is the code with two decorators, and on the right is what happens during a call, from top to bottom.

1. **`@timed` is at the top,** so it's on the very outside. It starts the clock first.
2. **`@retry` is below it.** It starts the first attempt and, if necessary, further ones.
3. **`ask` is on the inside** and does the real work.
4. **On the way back,** it's the other way round: first `retry` is finished, and then `timed` stops the clock.

So the time that you see contains all attempts together with the pauses. If you swapped the two lines, you'd get a separate time for each attempt. Both can be useful, but you should know which one you're looking at.

## 11. Finished decorators that you'll meet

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

## How an AI Engineer uses this

The function that calls a model gets three layers in many projects: count, try again, and remember. The function itself stays two lines long.

```python
import functools

stats = {"calls": 0}

def counted(function):
    @functools.wraps(function)
    def wrapper(*args, **kwargs):
        stats["calls"] += 1
        return function(*args, **kwargs)
    return wrapper

@functools.lru_cache(maxsize=500)
@counted
def classify(text: str) -> str:
    """Return the category of a support message."""
    return "refund" if "money" in text.lower() else "other"

for message in ["I want my money back", "Where's my order?", "I want my money back"]:
    classify(message)

print(stats["calls"])          # 2
print(classify.__name__)       # classify
```

The order matters. `lru_cache` is on the outside, so the third message is answered from memory and `counted` never sees it. The other way round, the counter would show 3, and your cost report would be wrong.

## Common mistakes

- `speak = shout()` instead of `speak = shout`. With brackets, you store the result and not the function.
- Forgetting `return result` in the wrapper. Then every decorated function suddenly returns `None`.
- Forgetting `return wrapper` at the end of the decorator. You get `TypeError: 'NoneType' object is not callable`.
- Writing `@retry` although the decorator expects settings. Then it has to be `@retry()`, with brackets.
- Leaving out `@functools.wraps`.
- Putting `lru_cache` on a method. The cache then keeps every object alive, and the memory fills up.
- Changing the arguments or the result in a decorator without saying so. Whoever calls the function doesn't see it.

## Interview questions with answers

**Question 1: Write a decorator that repeats a function when there's an error. What do you have to look out for?**

**Answer:** Three layers: the outer function takes the settings, the middle one the function, and the inner one the call with `*args, **kwargs`. I repeat only for certain errors, wait longer each time, raise the last error at the end, and use `functools.wraps`.

**Why it matters:** A retry for **every** error hides mistakes and costs money. If the API key is wrong, ten attempts won't help either.

**Follow-up:** When is a retry dangerous?

**Answer:** If the action has an effect that mustn't happen twice, such as a payment or an e-mail. The first attempt may have worked, and only the answer was lost. For this, you need an idempotency key, so that the other side recognises the repetition.

---

**Question 2: What does a decorator do, in one sentence and in the long form?**

**Answer:** It takes a function and returns another one, usually a wrapper around the first. `@timed` above `def ask()` is the same as `ask = timed(ask)` below it.

**Why it matters:** Whoever knows the long form can explain every decorator, including those with settings: `ask = retry(times=3)(ask)`.

**Real example:** In FastAPI, `@app.get("/health")` calls `app.get("/health")`, which returns a decorator. This decorator enters your function in the table of addresses and gives it back unchanged.

**Follow-up:** When is the decorator run? **Answer:** Once, when the function is defined, so usually during the import. The wrapper runs with every call.

---

**Question 3: Two decorators are on top of each other. Which one runs first?**

**Answer:** They're applied from bottom to top, so the lower one is closest to the function. During the call, the upper one runs first.

**Why it matters:** The order can change the result, for example with a cache and a rate limit.

**Real example:** With `@cache` above `@rate_limit`, answers from the cache don't count towards the limit. The other way round, they do, and users are blocked although no model was called.

**Follow-up:** How do you test the function without its decorators? **Answer:** With `functools.wraps`, the original is available as `function.__wrapped__`.

### More questions, short answers

1. **What is a decorator?** A function that takes a function and returns a new one, usually with extra behaviour. `@timed` above `def f` is short for `f = timed(f)`.
2. **Why `functools.wraps`?** It copies the name and docstring to the wrapper. Otherwise debugging gets harder, and tools that read the docstring (such as LangChain's `@tool`) break.
3. **What's a closure?** An inner function that remembers variables from the function in which it was created, even after that one has finished.
4. **`lru_cache`: when is it dangerous?** If the function's result can change, if the arguments aren't hashable, or if it holds large objects in memory for a long time.

## Quick revision

```python
import functools

def my_decorator(function):
    @functools.wraps(function)
    def wrapper(*args, **kwargs):
        # before
        result = function(*args, **kwargs)
        # after
        return result
    return wrapper
```

- Learn this shape by heart. Everything else is a variation of it.
- With settings, there's one more layer around it: `def my_decorator(times):` and `def decorate(function):`.
- Forgotten `return result`: the function suddenly returns `None`.

## Quick self-check

1. What's the difference between `f` and `f()`?
2. Write `@timed` above `def ask():` in the long form.
3. A decorated function suddenly returns `None`. What did you forget?
4. What does `functools.wraps` do?
5. Why does `@retry(times=3)` need three functions inside each other?

<details>
<summary>Answers</summary>

1. `f` is the function itself. `f()` runs it and gives the result.
2. `ask = timed(ask)` after the definition.
3. `return result` in the wrapper.
4. It copies the name and the docstring of the original to the wrapper.
5. One receives the settings, one the function, and one the arguments of the call.

</details>

## Resources

- [Glossary: decorator](https://docs.python.org/3/glossary.html#term-decorator): the official short explanation
- [functools](https://docs.python.org/3/library/functools.html): `wraps`, `lru_cache` and `cache`
- [PEP 318](https://peps.python.org/pep-0318/): how decorators came into Python, with many examples

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Advanced Python.

**Previous:** [1: Iterators and generators](01_iterators_and_generators.md) · **Next:** [3: Context managers](03_context_managers.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2003_professional_python/topic_01_advanced_python/02_decorators.md)*
