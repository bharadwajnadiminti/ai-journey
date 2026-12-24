# Lesson 9: Iterators, class methods, static methods and MRO

**Exercises:** at the end of this page.

**How to study this one:** two sittings.
- Sitting 1: Part A (iterators), then exercises 1 and 2.
- Sitting 2: Part B (class methods and static methods) and Part C (method resolution order), then exercises 3 to 5.

---

## Quiz on earlier lessons (answer before reading on)

1. What happens if you go through a generator a second time?
2. Which dunder method does `len(x)` call?
3. What does `super().__init__()` do?

<details>
<summary>Answers</summary>

1. Nothing comes out, because it's used up.
2. `__len__`.
3. It runs the `__init__` of the parent class, so that the attributes from there exist as well.

</details>

---

## The big picture

You've written `for` hundreds of times. In this lesson, you'll look behind it, and you'll see why the same loop works for a list, a file, a dict and the streamed answer of a model.

After that, you'll take a second look at classes. Some methods don't belong to one object but to the whole class. And when a class has several parents, Python needs a rule for which method to take.

```mermaid
flowchart LR
    F["for item in something"] --> L["list"]
    F --> D["dict"]
    F --> T["file"]
    F --> S["streamed answer"]
    F --> O["your own class"]
    L & D & T & S & O --> P["all follow the same<br/>small set of rules:<br/>the iterator protocol"]
```

---

# Part A: Iterators

## A1. What `for` really does

```python
chunks = ["Leave policy", "VPN setup"]

for chunk in chunks:
    print(chunk)
```

Python turns this into something like the following. You can write it yourself:

```python
walker = iter(chunks)              # 1. ask the list for an iterator
while True:
    try:
        chunk = next(walker)       # 2. ask for the next element
    except StopIteration:          # 3. there are none left
        break
    print(chunk)
```

```mermaid
sequenceDiagram
    participant F as for loop
    participant L as list
    participant I as iterator
    F->>L: iter(chunks)
    L-->>F: here's an iterator
    F->>I: next()
    I-->>F: "Leave policy"
    F->>I: next()
    I-->>F: "VPN setup"
    F->>I: next()
    I-->>F: StopIteration
    Note over F: the loop ends
```

There are two different roles here, and interviewers like to ask about the difference:

- An **iterable** is something you can go through, such as a list. It can hand out an iterator. For this, it has the method `__iter__`.
- An **iterator** is the thing that remembers **where you are**. It has `__next__`, which gives the next element or raises `StopIteration` at the end.

Think of a video on a server. The video is the iterable. Each viewer has a player with their own position. That's the iterator. Many people can watch the same video at different places.

```python
first = iter(chunks)
second = iter(chunks)
print(next(first))      # Leave policy
print(next(first))      # VPN setup
print(next(second))     # Leave policy    has its own position
```

## A2. Why an iterator is empty after one round

```python
numbers = iter([1, 2, 3])
print(list(numbers))     # [1, 2, 3]
print(list(numbers))     # []
```

The iterator has arrived at the end and stays there. It can't go back. A list, on the other hand, creates a new iterator each time, so you can go through it as often as you like.

This causes a well-known bug. `map`, `filter`, `zip`, `enumerate`, open files and generators are all **iterators**:

```python
scores = map(float, ["0.8", "0.9"])
print(max(scores))              # 0.9
print(list(scores))             # []     already used up by max
```

If you need the values more than once, turn them into a list first: `scores = list(map(...))`.

## A3. Writing your own iterator

Suppose an API returns documents page by page. You want to write `for document in ...` without thinking about pages:

```python
FAKE_API = {1: ["d1", "d2"], 2: ["d3", "d4"], 3: ["d5"], 4: []}

class DocumentPages:
    def __init__(self):
        self.page = 0
        self.waiting = []

    def __iter__(self):
        return self

    def __next__(self):
        if not self.waiting:                       # nothing left from the last page
            self.page += 1
            self.waiting = list(FAKE_API[self.page])
            if not self.waiting:                   # an empty page means the end
                raise StopIteration
        return self.waiting.pop(0)


print(list(DocumentPages()))     # ['d1', 'd2', 'd3', 'd4', 'd5']
```

An iterator returns **itself** from `__iter__`. That's why you can use it directly in a `for` loop.

Now look at the same thing as a generator:

```python
def document_pages():
    page = 1
    while FAKE_API[page]:
        yield from FAKE_API[page]
        page += 1

print(list(document_pages()))    # ['d1', 'd2', 'd3', 'd4', 'd5']
```

Five lines instead of fifteen. A generator **is** an iterator. Python writes `__iter__`, `__next__` and `StopIteration` for you. So in practice you nearly always take the generator. You need the class if the object has to offer more, such as methods for pausing or for asking about the progress.

## A4. A class that can be gone through several times

If you want your own class to behave like a list, don't return `self`. Create a **new** iterator each time. The simplest way is `yield` directly in `__iter__`:

```python
class Conversation:
    def __init__(self, texts):
        self.texts = texts

    def __iter__(self):
        for number, text in enumerate(self.texts, start=1):
            yield f"{number}: {text}"


talk = Conversation(["Hi", "What is RAG?"])
print(list(talk))     # ['1: Hi', '2: What is RAG?']
print(list(talk))     # ['1: Hi', '2: What is RAG?']    works again
```

## A5. Useful details

```python
walker = iter(["only one"])
print(next(walker, "nothing"))     # only one
print(next(walker, "nothing"))     # nothing       a default instead of an error

# the first hit that matches, or None
hits = [("a", 0.4), ("b", 0.8), ("c", 0.9)]
print(next((name for name, score in hits if score > 0.7), None))    # b
```

The last form is very practical. It stops at the first hit instead of checking all of them.

---

# Part B: Three kinds of methods

## B1. The normal method belongs to an object

```python
class Prompt:
    def __init__(self, text):
        self.text = text

    def length(self):           # self = this one prompt
        return len(self.text)

print(Prompt("What is RAG?").length())     # 12
```

The method needs an object, because it works with its data.

## B2. `@classmethod`: belongs to the class

Sometimes you want to **create** an object in another way than with `__init__`. Settings, for example, can come from a dict, from a JSON text or from environment variables:

```python
import json

class ModelConfig:
    def __init__(self, model, temperature=0.2):
        self.model = model
        self.temperature = temperature

    @classmethod
    def from_json(cls, text):
        data = json.loads(text)
        return cls(data["model"], data.get("temperature", 0.2))

    @classmethod
    def for_testing(cls):
        return cls("fake-model", temperature=0.0)

    def __repr__(self):
        return f"{type(self).__name__}({self.model!r}, {self.temperature})"


print(ModelConfig.from_json('{"model": "large", "temperature": 0.7}'))   # ModelConfig('large', 0.7)
print(ModelConfig.for_testing())                                         # ModelConfig('fake-model', 0.0)
```

Instead of `self`, the method receives `cls`, and that's the **class** itself. You call it on the class, without having an object first. It's logical, because the object is only just being created.

Such methods are called **alternative constructors**. You know some already: `dict.fromkeys(...)`, `datetime.now()`, and in AI libraries `AutoModel.from_pretrained(...)`.

Why `cls(...)` and not `ModelConfig(...)`? Because of inheritance:

```python
class SpecialConfig(ModelConfig):
    pass

print(SpecialConfig.for_testing())     # SpecialConfig('fake-model', 0.0)
```

`cls` is the class on which the method was called. With a fixed `ModelConfig(...)`, you'd have got an object of the wrong class.

## B3. `@staticmethod`: just a function that lives here

```python
class Chunker:
    def __init__(self, size):
        self.size = size

    def split(self, text):
        words = self.clean(text).split()
        return [" ".join(words[i:i + self.size]) for i in range(0, len(words), self.size)]

    @staticmethod
    def clean(text):
        return " ".join(text.split())


print(Chunker(2).split("one   two\nthree"))    # ['one two', 'three']
print(Chunker.clean("  a   b "))               # a b
```

`clean` uses neither the object nor the class. It's only in the class because it belongs to the topic. A normal function outside the class would be just as good, and often even better.

## B4. Which one do I take?

```mermaid
flowchart TD
    Q{"What does the<br/>method need?"} -->|"data of one object"| I["normal method<br/>def f(self)"]
    Q -->|"only the class, e.g.<br/>to create an object"| C["@classmethod<br/>def f(cls)"]
    Q -->|"neither"| S["@staticmethod or a<br/>normal function"]
```

| | Normal | `@classmethod` | `@staticmethod` |
|---|---|---|---|
| First parameter | `self` (object) | `cls` (class) | none |
| Called on | an object | the class | the class |
| Typical use | work with the data | create objects in other ways | small helper |

---

# Part C: Several parents and the MRO

## C1. The question

A class may have more than one parent. What happens if both have a method with the same name?

```python
class Logging:
    def generate(self, prompt):
        return "Logging: " + super().generate(prompt)

class Caching:
    def generate(self, prompt):
        return "Caching: " + super().generate(prompt)

class Model:
    def generate(self, prompt):
        return f"answer to {prompt}"

class MyModel(Logging, Caching, Model):
    pass

print(MyModel().generate("RAG?"))     # Logging: Caching: answer to RAG?
```

Python has a fixed order in which it searches the classes. It's called the **method resolution order**, or **MRO**. You can look at it:

```python
print([c.__name__ for c in MyModel.__mro__])
# ['MyModel', 'Logging', 'Caching', 'Model', 'object']
```

```mermaid
flowchart LR
    A["MyModel"] --> B["Logging"] --> C["Caching"] --> D["Model"] --> E["object"]
```

Python goes through this list from left to right and takes the first class that has the method.

## C2. What `super()` really means

Most people say that `super()` calls the parent class. This is only half true. `super()` calls the **next class in the MRO**.

Look at the example again. `Logging` has no parent except `object`, and `object` has no `generate`. Yet `super().generate()` works in `Logging`, because in the MRO of `MyModel`, the next one after `Logging` is `Caching`.

Such small classes, which add only one ability, are called **mixins**. The order matters: with `class MyModel(Model, Logging)`, `Model` would come first, and since it doesn't call `super()`, `Logging` would never have its turn.

## C3. The diamond

```mermaid
flowchart BT
    B["Search"] --> A["Base"]
    C["Memory"] --> A
    D["Agent"] --> B
    D --> C
```

`Agent` has two parents, and both have the same grandparent. Is `Base` run twice?

```python
class Base:
    def __init__(self):
        print("Base")

class Search(Base):
    def __init__(self):
        print("Search")
        super().__init__()

class Memory(Base):
    def __init__(self):
        print("Memory")
        super().__init__()

class Agent(Search, Memory):
    def __init__(self):
        print("Agent")
        super().__init__()

Agent()
# Agent
# Search
# Memory
# Base
```

No, only once. That's the advantage of the MRO: every class appears exactly once, children come before their parents, and the order from the brackets is kept. The method behind it is called **C3 linearisation**. You should know the name but don't have to be able to calculate it.

It only works if **every** class calls `super().__init__()`. If you wrote `Base.__init__(self)` in `Search`, then `Memory` would be skipped.

If there's no sensible order, Python refuses to create the class:

```python
try:
    class Broken(Base, Search):
        pass
except TypeError as error:
    print(str(error)[:55])     # Cannot create a consistent method resolution order (MRO
```

`Base` is supposed to come before `Search` (order in the brackets) and after it (parent after child). Both at once isn't possible.

## C4. Should you use this?

Rarely. For your own code, composition is nearly always clearer (Lesson 5): the model **has** a cache, rather than **being** one. You have to know the MRO so that you can read other people's code. PyTorch, Django and many libraries use mixins.

---

# Worked example: a dataset for an evaluation

Here, everything comes together. The class can be gone through several times, has several ways of being created, and a small static helper.

```python
import json

class EvalDataset:
    def __init__(self, cases):
        self.cases = [self.normalise(case) for case in cases]

    @classmethod
    def from_jsonl(cls, text):
        return cls([json.loads(line) for line in text.splitlines() if line.strip()])

    @classmethod
    def from_pairs(cls, *pairs):
        return cls([{"question": q, "expected": e} for q, e in pairs])

    @staticmethod
    def normalise(case):
        return {"question": case["question"].strip(), "expected": case["expected"].strip().lower()}

    def __len__(self):
        return len(self.cases)

    def __iter__(self):
        yield from self.cases

    def batches(self, size):
        for start in range(0, len(self), size):
            yield self.cases[start:start + size]


text = '{"question": "Capital of France? ", "expected": "Paris"}\n\n{"question": "2+2?", "expected": "4"}\n'
data = EvalDataset.from_jsonl(text)
print(len(data), [case["expected"] for case in data])     # 2 ['paris', '4']

more = EvalDataset.from_pairs(("a?", "A"), ("b?", "B"), ("c?", "C"))
print([len(batch) for batch in more.batches(2)])          # [2, 1]
```

What to take from it: `__init__` knows only one form of data. All the different sources are translated into this form by the class methods. If a CSV source is added next month, you write one new class method, and nothing else changes.

---

## Common beginner mistakes

- Using the result of `map` or `zip` twice.
- Returning `self` from `__iter__` in a class that should be usable several times.
- Forgetting `StopIteration`, so that the loop never ends.
- Writing the class name in a class method instead of `cls`.
- Making everything static "because it works". Then you don't need a class.
- With several parents, forgetting `super()` in one of them.

---

## Interview questions with full answers

**Question 1: What's the difference between an iterable and an iterator?**

**Answer:** An iterable can hand out an iterator and has `__iter__`. An iterator remembers the position and has `__next__` as well as `__iter__`, which returns itself. A list is an iterable, `iter(list)` is an iterator.

**Why it matters:** an iterable such as a list can be gone through many times, an iterator only once. This explains why the second loop over a generator is empty.

**Follow-up:** Is a generator an iterable or an iterator?

**Answer:** Both. Every iterator is also an iterable.

---

**Question 2: When do you use `@classmethod`, and when `@staticmethod`?**

**Answer:** `@classmethod` when the method needs the class, typically for alternative constructors such as `from_json`. `@staticmethod` for a helper that needs neither the object nor the class.

**Real example:** `AutoModel.from_pretrained("name")` in Hugging Face is a class method. It loads the files and returns a finished object.

**Follow-up:** Why `cls(...)` and not the name of the class?

**Answer:** So that child classes get objects of their own type.

---

**Question 3: What's the MRO, and how does `super()` relate to it?**

**Answer:** The method resolution order is the order in which Python searches the classes for a method. You can see it with `ClassName.__mro__`. `super()` calls the next class in this order, which with several parents isn't necessarily the direct parent.

**Follow-up:** What's the diamond problem?

**Answer:** Two parents have the same grandparent. Without a rule, the grandparent would run twice. Python's C3 linearisation puts every class in the order exactly once.

---

**Question 4: How would you make a paginated API usable with a `for` loop?**

**Answer:** With a generator that loads a page, returns its elements with `yield from`, and continues until there's no next page. The caller doesn't see the pages.

**Why it matters:** the next page is only loaded when it's needed. If the caller stops after 10 elements, the other pages are never requested.

**Follow-up:** What do you have to watch out for?

**Answer:** A limit on the number of pages, a retry for each page, and that the end is recognised reliably. Otherwise, the loop runs forever.

---

## Exercises

Create the files `ex1.py` to `ex4.py` and `bonus.py` in this folder. Hints are given, solutions come after the review.

1. **`ex1.py`: countdown.** Write a class `Countdown(start)` that delivers `3, 2, 1` in a `for` loop. First as an iterator with `__next__`, then as a class that works several times. Show the difference by running two loops over the same object. *Hint: the second version has `yield` in `__iter__`.*
2. **`ex2.py`: pages.** Write a generator `all_documents(fetch_page)`. `fetch_page(cursor)` returns a dict with `items` and `next_cursor` (`None` at the end). Write a fake version with three pages. Show with a counter that only one page is loaded if you take only the first element. *Hint: `next(...)`.*
3. **`ex3.py`: constructors.** Write a dataclass `ModelConfig` with `from_dict`, `from_json` and `from_env`. Unknown keys raise a `ValueError` that names them. *Hint: the class methods can call each other.*
4. **`ex4.py`: mixins.** Write `TimingMixin` and `RetryMixin` for a class with `generate(prompt)`. Print the MRO. Swap the two parents and explain in a comment what changes in the measured time.
5. **`bonus.py`: peek.** Write a class `Peekable` that wraps any iterator and offers `peek()`: it shows the next element without using it up. It must still work in a `for` loop.

---

## Quick self-check

1. Which two methods does an iterator have?
2. Why does `list(zip(a, b))` give a result, and a second `list(...)` on the same `zip` object an empty list?
3. What does a class method receive as its first argument?
4. `class C(A, B)`: both have `run`. Which one is called?
5. What does `next(iterator, None)` do at the end?

<details>
<summary>Answers</summary>

1. `__iter__` and `__next__`.
2. `zip` returns an iterator, and it's used up after the first time.
3. The class (`cls`).
4. The one from `A`, because it comes first in the MRO.
5. It returns `None` instead of raising `StopIteration`.

</details>

**Previous:** [Lesson 8](../08_async_pandas_project/notes.md) · **Next:** [Lesson 10: Python's built-in tools](../10_builtin_tools/notes.md)
