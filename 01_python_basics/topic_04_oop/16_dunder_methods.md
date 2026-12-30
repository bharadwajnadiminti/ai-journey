# 16: Dunder methods

**[Topic 4: Object-oriented programming](../README.md#topic-4-object-oriented-programming)** · **Sub-topic 16 of 19** · [All topics](../README.md) · [Exercises for Topic 4](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [15: Inheritance and composition](15_inheritance_and_composition.md) · **Next:** [17: Class methods, static methods and the MRO](17_class_static_methods_mro.md)

---

## Overview

Why does `len()` work for lists and strings, and `+` for numbers and text? Because these classes have special methods with two underscores on each side. If you give your own class these methods, it behaves like a built-in type.

**After this sub-topic you can**

- say which method is behind `len(x)`, `x[0]`, `x == y`, `x()` and `with x`
- write a class that can be compared, sorted and used in a set
- read the source code of AI libraries, which use these methods everywhere
- answer the usual interview questions about `__eq__`, `__hash__`, `__new__` and `__call__`

**Why an AI Engineer needs it:** a dataset in PyTorch needs `__len__` and `__getitem__`. A layer of a neural network is called like a function through `__call__`. And LangChain connects its steps with `|`, which is nothing more than the method `__or__`.

**What you write on the left, and the method that Python calls on the right:**

```text
you write                 Python calls

len(data)      ------->   data.__len__()
data[0]        ------->   data.__getitem__(0)
x in data      ------->   data.__contains__(x)
a == b         ------->   a.__eq__(b)
a + b          ------->   a.__add__(b)
model(text)    ------->   model.__call__(text)
with x:        ------->   x.__enter__()  and at the end  x.__exit__()
```

**How to read this diagram**

On the left is what you write every day. On the right is what Python really does with it.

1. `len(data)` calls the method `__len__` of the object.
2. `data[0]` calls `__getitem__` with the 0.
3. `x in data` calls `__contains__`.
4. `a == b` calls `__eq__` on the left object and passes the right one in.
5. `a + b` calls `__add__` in the same way.
6. `model(text)` calls `__call__`. So an object can behave like a function. That's how PyTorch models work.
7. `with x:` calls `__enter__` at the beginning and `__exit__` at the end.

You don't have to memorise the list. The idea is enough: every bit of short syntax in Python is a call to a method with two underscores on each side.

## 1. What they are

You've been using them since [13: Classes and objects](13_classes_and_objects.md). `__init__`, `__str__`, `__repr__` and `__post_init__` all have two underscores at the front and two at the end. "Dunder" is short for **d**ouble **under**score. They're also called **special methods** or **magic methods**, but there's no magic in them.

The idea is simple: when you use normal Python syntax, Python calls a method with a fixed name behind the scenes.

```python
numbers = [10, 20, 30]
print(len(numbers), numbers.__len__())              # 3 3
print(numbers[0], numbers.__getitem__(0))           # 10 10
print(20 in numbers, numbers.__contains__(20))      # True True
print(5 + 3, (5).__add__(3))                        # 8 8
```

The left and the right side do the same thing. `len(numbers)` is the pretty form, and `__len__` is what's behind it.

```mermaid
flowchart LR
    Y["You write<br/>len(chat)"] --> P["Python looks in the class<br/>of chat for __len__"]
    P -->|"found"| C["calls it and gives you the result"]
    P -->|"not found"| E["TypeError: object of type 'Chat'<br/>has no len()"]
```

**How to read this diagram**

Read it from left to right. You've written a class `Chat` and now call `len(chat)`.

1. **Python takes the object** and looks in its class for a method called `__len__`.
2. **If it's there (upper way),** Python calls it and gives you the number that it returns.
3. **If it isn't there (lower way),** you get a `TypeError`: object of type 'Chat' has no len().

So the error message really means "you haven't written `__len__` for this class".

And here's what matters to you: if **your own** class has a method with this name, the normal syntax works with your objects as well. You never call dunder methods directly. You write them, and Python calls them.

You see this everywhere in AI libraries. In PyTorch, you write `dataset[5]` and `model(x)`. In LangChain, you connect steps with `prompt | model`. All three are dunder methods, and at the end of this part, you'll have built each of them yourself.

## 2. Behaving like a collection: `__len__`, `__getitem__`, `__contains__`, `__iter__`

A chat consists of messages. So it would be natural to ask `len(chat)`, or to go through it with `for`:

```python
class Chat:
    def __init__(self):
        self.messages = []

    def add(self, role, text):
        self.messages.append({"role": role, "content": text})

    def __len__(self):                    # len(chat)
        return len(self.messages)

    def __getitem__(self, position):      # chat[0], chat[-1], chat[1:]
        return self.messages[position]

    def __contains__(self, word):         # "rag" in chat
        return any(word in m["content"].lower() for m in self.messages)

    def __iter__(self):                   # for message in chat
        return iter(self.messages)

chat = Chat()
chat.add("user", "What is RAG?")
chat.add("assistant", "It looks things up first.")

print(len(chat))               # 2
print(chat[-1]["role"])        # assistant
print("rag" in chat)           # True
for message in chat:
    print(message["content"])
```

Go through them one at a time:

- `__len__` has to return a whole number that isn't negative.
- `__getitem__` receives what's in the square brackets. We pass it on to the list, so negative positions and slices work for free.
- `__contains__` decides what `in` means. Here we chose "does the word appear in a message?".
- `__iter__` returns something that gives out one element after another. `iter(self.messages)` hands over this job to the list.

`any(...)` is true if at least one element is true. There's also `all(...)`.

**A side effect to know about:** once a class has `__len__`, an object with length 0 counts as false in an `if`.

```python
empty = Chat()
if not empty:
    print("counts as False")       # counts as False
```

So `if chat:` no longer means "is there a chat?" but "does it have messages?". If you want to know whether it exists, write `if chat is not None`. If you want to decide it yourself, define `__bool__`.

### In real life: a PyTorch dataset

To train a model, PyTorch needs to know two things about your data: how many examples are there, and what's example number 5? That's `__len__` and `__getitem__`, nothing more:

```python
class QuestionDataset:
    def __init__(self, rows):
        self.rows = rows

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, index):
        question, answer = self.rows[index]
        return {"question": question.lower(), "answer": answer}

data = QuestionDataset([("What is RAG?", "Retrieval"), ("What is MCP?", "A protocol")])
print(len(data), data[1])      # 2 {'question': 'what is mcp?', 'answer': 'A protocol'}
```

In real code, the class would inherit from `torch.utils.data.Dataset`. Everything else would look the same.

## 3. Calling an object like a function: `__call__`

```python
class Shortener:
    def __init__(self, max_words):
        self.max_words = max_words
        self.calls = 0

    def __call__(self, text):             # shorten("...")
        self.calls += 1
        return " ".join(text.split()[: self.max_words])

shorten = Shortener(max_words=3)
print(shorten("RAG looks things up before answering"))   # RAG looks things
print(shorten("one two three four"))                     # one two three
print(shorten.calls)                                     # 2
print(callable(shorten))                                 # True
```

`shorten` is an object, but you use it like a function. The advantage over a normal function: it **remembers** something, here the setting and the number of calls.

This is how neural networks in PyTorch work. `model(x)` calls `__call__`, which does some preparation and then calls your `forward` method.

## 4. When are two objects equal? `__eq__` and `__hash__`

Without your help, Python only considers an object equal to itself:

```python
class Chunk:
    def __init__(self, source, text):
        self.source = source
        self.text = text

print(Chunk("hr.pdf", "24 days") == Chunk("hr.pdf", "24 days"))    # False
```

The content is the same, but they're two objects. You define what "equal" should mean:

```python
class Chunk:
    def __init__(self, source, text):
        self.source = source
        self.text = text

    def __eq__(self, other):
        if not isinstance(other, Chunk):
            return NotImplemented
        return (self.source, self.text) == (other.source, other.text)

    def __hash__(self):
        return hash((self.source, self.text))

a = Chunk("hr.pdf", "24 days")
b = Chunk("hr.pdf", "24 days")
print(a == b)            # True
print(len({a, b}))       # 1     the set recognises the duplicate
print(a == "24 days")    # False
```

Three things to understand here:

**`NotImplemented`** tells Python: "I can't compare myself with that. Ask the other side." If neither side knows, the result is `False`. It's a special value that you **return**. Don't confuse it with the error `NotImplementedError`.

**`__hash__`** gives the number that sets and dicts use to find the storage place ([05: Dicts, tuples and sets](../topic_01_fundamentals/05_dicts_tuples_sets.md)). The rule is: **objects that are equal must have the same hash.** That's why both methods use the same fields.

**If you write only `__eq__`, the object can no longer be put in a set.** Python switches the hash off, because the old one wouldn't match your new idea of equality:

```python
class OnlyEq:
    def __eq__(self, other):
        return True

try:
    {OnlyEq()}
except TypeError as error:
    print(type(error).__name__)      # TypeError
```

And the fields that go into the hash shouldn't change afterwards. Otherwise, the set looks in the wrong place.

You don't have to write all of this by hand. `@dataclass(frozen=True)` creates both methods and makes the object unchangeable at the same time. In interviews, though, you'll be asked how it works.

**How a set or dict finds an object:**

```mermaid
flowchart LR
    A["x in my_set"] --> B["__hash__<br/>which drawer?"] --> C{"is something<br/>in that drawer?"}
    C -->|"no"| N["not in it"]
    C -->|"yes"| D["__eq__<br/>really the same?"] --> E["yes or no"]
```

**How to read this diagram**

The question is whether `x` is in a set. Python answers it in two steps.

1. **`__hash__` finds the drawer.** Python calculates a number from `x` and looks only in the drawer with that number. All the others are skipped, and that's why a set is so fast.
2. **Is the drawer empty?** Then the answer is no, and it's finished.
3. **If something is in it, `__eq__` decides.** Different objects can have the same number by chance, so Python checks whether they're really equal.

So objects that are equal must have the same hash. Otherwise Python looks in the wrong drawer, finds nothing there, and says no, although an equal object is in the set. That's why you always write both methods together and use the same fields in both of them.

## 5. Comparing and sorting: `__lt__`

`sorted` needs to know which of two objects is smaller. For this, it asks `__lt__` ("less than", so `<`):

```python
from functools import total_ordering

@total_ordering
class Hit:
    def __init__(self, document, score):
        self.document = document
        self.score = score

    def __eq__(self, other):
        return self.score == other.score

    def __lt__(self, other):
        return self.score < other.score

    def __repr__(self):
        return f"Hit({self.document!r}, {self.score})"

hits = [Hit("hr.pdf", 0.7), Hit("it.pdf", 0.9), Hit("faq.pdf", 0.8)]
print(max(hits))                          # Hit('it.pdf', 0.9)
print(sorted(hits, reverse=True)[:2])     # [Hit('it.pdf', 0.9), Hit('faq.pdf', 0.8)]
print(hits[0] <= hits[1])                 # True
```

There's a separate method for each comparison sign: `__lt__` (`<`), `__le__` (`<=`), `__gt__` (`>`), `__ge__` (`>=`). `@total_ordering` creates the missing ones from `__eq__` and one of the others.

Often, you don't need any of it. `sorted(hits, key=lambda h: h.score)` is shorter and shows at once what's being sorted by. Write `__lt__` only if there's one natural order for your objects.

## 6. Calculating with objects: `__add__` and its relatives

Every request to a model uses tokens. You want to add up the usage of several requests:

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Usage:
    input_tokens: int = 0
    output_tokens: int = 0

    def __add__(self, other):             # usage + usage
        if not isinstance(other, Usage):
            return NotImplemented
        return Usage(self.input_tokens + other.input_tokens,
                     self.output_tokens + other.output_tokens)

    def __mul__(self, factor):            # usage * 30
        return Usage(self.input_tokens * factor, self.output_tokens * factor)

first = Usage(120, 45)
second = Usage(80, 30)
print(first + second)                  # Usage(input_tokens=200, output_tokens=75)
print(first * 30)                      # Usage(input_tokens=3600, output_tokens=1350)
print(sum([first, second], Usage()))   # Usage(input_tokens=200, output_tokens=75)
```

`__add__` returns a **new** object and leaves both of the old ones alone. You'd expect that from `+`: after `5 + 3`, the 5 is still a 5.

`sum` starts with 0 by default, and `0 + Usage(...)` wouldn't work. So we give it an empty `Usage()` as the starting value.

For the case that your object is on the **right**, as in `30 * first`, there's `__radd__`, `__rmul__` and so on (r for "right"). And `+=` first looks for `__iadd__` and then uses `__add__`.

### In real life: the `|` in LangChain

```python
class Step:
    def __init__(self, function):
        self.function = function

    def __or__(self, next_step):          # step | step
        return Step(lambda value: next_step.function(self.function(value)))

    def __call__(self, value):
        return self.function(value)

clean = Step(str.strip)
prompt = Step(lambda question: f"Answer briefly: {question}")
fake_model = Step(lambda text: f"[model received: {text}]")

chain = clean | prompt | fake_model
print(chain("  What is RAG? "))     # [model received: Answer briefly: What is RAG?]
```

`|` calls `__or__`. This returns a new step that first runs the left one and then the right one. LangChain's version can do much more, but the principle is the same. If you ever wonder what `prompt | model | parser` means, now you know.

## 7. `with` for your own objects: `__enter__` and `__exit__`

```python
class Timer:
    def __enter__(self):
        import time
        self.clock = time.perf_counter
        self.start = self.clock()
        return self                       # this is what "as" receives

    def __exit__(self, error_type, error, traceback):
        self.seconds = self.clock() - self.start
        return False                      # don't swallow errors

with Timer() as timer:
    total = sum(range(100_000))
print(timer.seconds > 0)       # True
```

`__enter__` runs at the start of the block. `__exit__` runs at the end, **even if there was an error**. Files, database connections and HTTP clients work this way. If `__exit__` returns `True`, the error is swallowed. You almost never want that. [Context managers](../../03_professional_python/topic_01_advanced_python/03_context_managers.md) has more about it, and a shorter way to write it.

```mermaid
flowchart LR
    A["with Timer() as t:"] --> B["__enter__<br/>prepare, returns t"] --> C["your indented block"]
    C -->|"normal end"| D["__exit__<br/>tidy up"]
    C -->|"an error"| D
    D --> E["continue below,<br/>or the error travels up"]
```

**How to read this diagram**

Follow the arrows from left to right.

1. **`with Timer() as t:`** creates the timer.
2. **`__enter__`** runs first. It starts the clock and returns the object that you then know as `t`.
3. **Your indented block** runs. This is the code that you want to measure.
4. **There are two ways out of the block.** Either it reaches its end normally, or an error occurs in the middle.
5. **Both ways lead through `__exit__`.** It stops the clock in every case. That's the whole point of `with`.
6. After a normal end, your program continues below. After an error, the error travels up to the caller once everything is tidied up.

The same thing happens with files: they're closed, even if your code crashes while reading.

## 8. Access to attributes: `__getattr__`

`__getattr__` is called only if an attribute **isn't found** in the normal way:

```python
class Settings:
    def __init__(self, values):
        self._values = values

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        try:
            return self._values[name]
        except KeyError:
            raise AttributeError(f"no setting called {name!r}") from None

settings = Settings({"model": "small", "temperature": 0.2})
print(settings.model)                    # small
print(hasattr(settings, "top_p"))        # False
```

It's important that it raises an `AttributeError`, because functions such as `hasattr` rely on that. The check for `_` prevents an endless loop: if `_values` itself were missing, for example while the object is being copied, looking it up would call `__getattr__` again and again.

Use this rarely. The editor can no longer suggest the attributes, and typing mistakes are only noticed at runtime. It's good to be able to recognise it, because some libraries work this way.

## 9. How an object is created: `__new__` and `__init__`

```mermaid
flowchart LR
    C["Chat()"] --> N["__new__<br/>creates the empty object"] --> I["__init__<br/>fills it with values"] --> O["finished object"]
```

**How to read this diagram**

The single call `Chat()` consists of two steps. Read it from left to right.

1. **`__new__` creates the object.** After this, there's an object of the class `Chat`, but there's nothing in it.
2. **`__init__` fills it.** It gets this empty object as `self` and sets the values, such as `self.messages = []`.
3. **The finished object** comes back to you.

So `__init__` doesn't create the object, although many people say so. When it runs, the object already exists. This is a popular interview question.

You practically always write only `__init__`. `__new__` is needed in special cases, for example if a class should have only one object (a **singleton**):

```python
class Config:
    _only_one = None

    def __new__(cls):
        if cls._only_one is None:
            cls._only_one = super().__new__(cls)
        return cls._only_one

print(Config() is Config())      # True
```

In your own code, a variable at the top level of a module is nearly always the simpler solution, because a module is only loaded once.

There's also `__del__`, which runs when an object is removed from memory. Don't rely on it for tidying up, since you don't know exactly when that happens. Use `with`.

## 10. Overview

| You write | Python calls | What for |
|---|---|---|
| `Thing(...)` | `__new__`, then `__init__` | Create |
| `print(x)`, `str(x)` | `__str__`, otherwise `__repr__` | Text for users |
| `repr(x)`, a list of objects | `__repr__` | Text for developers |
| `len(x)` | `__len__` | Length |
| `x[key]` | `__getitem__` | Read |
| `x[key] = v`, `del x[key]` | `__setitem__`, `__delitem__` | Write, delete |
| `v in x` | `__contains__`, otherwise it searches with `__iter__` | Contained? |
| `for v in x` | `__iter__`, then `__next__` for each element | Go through |
| `if x:` | `__bool__`, otherwise `__len__` | True or false |
| `x == y` | `__eq__` | Equal? |
| `hash(x)`, set, dict key | `__hash__` | Find quickly |
| `x < y`, `sorted` | `__lt__` | Order |
| `x + y`, `x * y`, `x \| y` | `__add__`, `__mul__`, `__or__` | Calculate, connect |
| `x(...)` | `__call__` | Use like a function |
| `with x as y:` | `__enter__`, `__exit__` | Set up, tidy up |
| `x.unknown` | `__getattr__` | Missing attribute |
| `await x`, `async with x` | `__await__`, `__aenter__`, `__aexit__` | [async and await](../../03_professional_python/topic_04_performance_and_data/12_async.md) |

**Three rules for your own classes:**

1. Always write a `__repr__`. When you're debugging, `Hit('it.pdf', 0.9)` helps you, and `<Hit object at 0x7f3a>` doesn't.
2. Only add the others if they do what everybody expects. `chat1 + chat2` is understandable. `chat - 5` isn't, so a method with a proper name is better.
3. Never invent your own names with double underscores at both ends. They belong to Python.

## How an AI Engineer uses this

A dataset for an evaluation that behaves like a list, but always knows which file it comes from:

```python
class EvalDataset:
    """A named collection of test cases."""

    def __init__(self, name, cases):
        self.name = name
        self._cases = list(cases)

    def __len__(self):
        return len(self._cases)

    def __getitem__(self, position):
        if isinstance(position, slice):
            return EvalDataset(f"{self.name}[part]", self._cases[position])
        return self._cases[position]

    def __add__(self, other):
        return EvalDataset(f"{self.name}+{other.name}", self._cases + other._cases)

    def __repr__(self):
        return f"EvalDataset({self.name!r}, {len(self)} cases)"

hr = EvalDataset("hr", ["leave?", "notice?", "salary day?"])
it = EvalDataset("it", ["vpn?"])

print(hr + it)            # EvalDataset('hr+it', 4 cases)
print(hr[:2])             # EvalDataset('hr[part]', 2 cases)
print("vpn?" in it)       # True
print([c for c in hr])    # ['leave?', 'notice?', 'salary day?']
```

The last two lines may surprise you: `in` and `for` work, although the class has neither `__contains__` nor `__iter__`. If they're missing, Python uses `__getitem__` with 0, 1, 2 and so on until there's an `IndexError`.

`hr[:2]` for a quick test, and the whole dataset for the real run: with this class, both look exactly as they would with a list.

## Common mistakes

- Writing `__eq__` without `__hash__`. The objects then can't be put into a set or used as a key.
- Returning `False` in `__eq__` for a foreign type. Return `NotImplemented`, so that Python can ask the other object.
- Letting `__repr__` do something expensive, such as loading data. It's called by debuggers and logs, often without you noticing.
- Changing `self` in `__add__`. `a + b` must create something new.
- Calling dunder methods directly. Write `len(x)` and not `x.__len__()`.
- Inventing your own names with two underscores. They belong to Python.

## Interview questions with answers

**Question 1: Why do you have to write `__hash__` when you write `__eq__`?**

**Answer:** Sets and dicts first look for the storage place by using the hash and then compare with `__eq__`. Equal objects must therefore have the same hash. If a class defines only `__eq__`, Python sets `__hash__` to `None`, and the object can't be put into a set.

**Why it matters:** When duplicates are removed from search results with a set, this is what decides whether two passages count as the same.

**Follow-up:** What's the simplest way to get both right?

**Answer:** `@dataclass(frozen=True)`. It creates both from the same fields and prevents them from being changed later.

---

**Question 2: What happens when Python runs `a + b`?**

**Answer:** Python calls `a.__add__(b)`. If the result is `NotImplemented`, it tries `b.__radd__(a)`. If that doesn't work either, there's a `TypeError`.

**Why it matters:** That's why `sum()` with your own objects needs `__radd__`: it starts with `0 + first_object`.

**Real example:** A class `Usage` adds up the tokens of several calls. `sum(usages)` only works once `__radd__` knows how to handle the 0 at the beginning.

**Follow-up:** How do you avoid `__radd__`? **Answer:** Give `sum` a suitable starting value: `sum(usages, Usage(0, 0))`.

---

**Question 3: What's the difference between `__str__` and `__repr__`?**

**Answer:** `__repr__` is for developers and should be unambiguous, ideally like the code that creates the object. `__str__` is for people who use the program. If `__str__` is missing, Python uses `__repr__`.

**Why it matters:** Lists show their elements with `__repr__`. Without it, you only see `<Document object at 0x...>` in the log.

**Real example:** When debugging a search, `[Document('hr.pdf', score=0.91), ...]` tells you at a glance what was found.

**Follow-up:** Which one do you write first? **Answer:** `__repr__`, because it's used for both.

---

**Question 4: What are `__getattr__` and `__getattribute__`?**

**Answer:** `__getattr__` is only called when an attribute wasn't found in the normal way. `__getattribute__` is called for **every** access and is almost never needed.

**Why it matters:** `__getattr__` allows wrappers that pass everything they don't know on to the inner object.

**Real example:** A client is wrapped in order to count calls. The wrapper defines only `generate`, and `__getattr__` passes on all the other methods.

**Follow-up:** What's the danger? **Answer:** A typo in an attribute name inside `__getattr__` calls the method again, and you get an endless recursion.

### More questions, short answers

1. **`__str__` vs `__repr__`?** User-friendly vs developer/unambiguous; containers use `__repr__`.
2. **How do you make an object callable?** With `__call__`. In PyTorch, `model(x)` works this way.
3. **Which method makes `for x in obj` work?** `__iter__`. If it's missing, Python tries `__getitem__` with 0, 1, 2 and so on.
4. **`__new__` or `__init__`?** The first creates the object, the second fills it.

## Quick revision

| You write | Python calls |
|---|---|
| `len(x)` | `x.__len__()` |
| `x[3]` | `x.__getitem__(3)` |
| `x in y` | `y.__contains__(x)` |
| `x == y` | `x.__eq__(y)` |
| `x < y` | `x.__lt__(y)` |
| `x + y` | `x.__add__(y)` |
| `x(5)` | `x.__call__(5)` |
| `for e in x` | `x.__iter__()` |
| `with x:` | `x.__enter__()` and `x.__exit__(...)` |

## Quick self-check

1. What do you call so that `len(my_obj)` works?
2. Your class has `__eq__` but no `__hash__`. What happens with `{obj}`?
3. Which method do you need for `sorted(objects)` without `key`?
4. What does `NotImplemented` tell Python?

<details>
<summary>Answers</summary>

1. Define a `__len__(self)` method.
2. `TypeError: unhashable type`. Python removes the hash as soon as you write your own `__eq__`.
3. `__lt__`.
4. "I can't do this, ask the other object."

</details>

## Resources

- [Data model: special method names](https://docs.python.org/3/reference/datamodel.html#special-method-names): the complete official list
- [functools.total_ordering](https://docs.python.org/3/library/functools.html#functools.total_ordering): all the comparisons from two methods
- [operator](https://docs.python.org/3/library/operator.html): a table of which operator belongs to which method

---

**Practise:** [the exercises for Topic 4](exercises/tasks.md) cover all the sub-topics of Object-oriented programming.

**Previous:** [15: Inheritance and composition](15_inheritance_and_composition.md) · **Next:** [17: Class methods, static methods and the MRO](17_class_static_methods_mro.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2001_python_basics/topic_04_oop/16_dunder_methods.md)*
