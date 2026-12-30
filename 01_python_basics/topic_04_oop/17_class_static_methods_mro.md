# 17: Class methods, static methods and the MRO

**[Topic 4: Object-oriented programming](../README.md#topic-4-object-oriented-programming)** · **Sub-topic 17 of 19** · [All topics](../README.md) · [Exercises for Topic 4](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [16: Dunder methods](16_dunder_methods.md) · **Next:** [18: Environments, uv and logging](../topic_05_environments_and_debugging/18_environments_uv_logging.md)

---

## Overview

Most methods belong to an object and get `self`. There are two other kinds: **class methods**, which belong to the class and are used as additional constructors, and **static methods**, which are just functions inside a class. The second half explains in which order Python searches when a class has several parents: the **MRO**.

**After this sub-topic you can**

- write constructors such as `Config.from_json(...)`
- choose between normal, class and static methods
- predict which method is called with several parents
- explain what `super()` really does

**Why an AI Engineer needs it:** `from_pretrained(...)` in Hugging Face is a class method. `Model.from_file(...)` and `Settings.from_env()` are too. And if you ever write `class MyModel(BaseModel, SomeMixin)`, the MRO decides what happens.

## Warm-up quiz (answer before reading on)

1. What happens if you go through a generator a second time?
2. Which dunder method does `len(x)` call?
3. What does `super().__init__()` do?

<details>
<summary>Answers</summary>

1. Nothing comes out, because it's used up.
2. `__len__`.
3. It runs the `__init__` of the parent class, so that the attributes from there exist as well.

</details>

## The big picture

A method can belong to one object, to the whole class, or to neither of them:

```mermaid
flowchart LR
    O["one object<br/>config"] -->|"self"| N["normal method<br/>works with its data"]
    C["the class<br/>LLMConfig"] -->|"cls"| K["class method<br/>creates new objects"]
    X["nothing"] --> S["static method<br/>a helper function"]
```

**How to read this diagram**

There are three rows, one for each kind of method. The word on the arrow is what the method receives as its first argument.

1. **Top row, normal method:** you call it on an object, such as `config`. Python passes that object in as `self`, so the method can read and change the data of this one object.
2. **Middle row, class method:** you call it on the class, such as `LLMConfig`. Python passes in the class itself as `cls`. There's no object yet, and that's exactly the point: the method uses `cls` to create one.
3. **Bottom row, static method:** nothing is passed in automatically. It's a normal helper function that lives inside the class only because it belongs to the same subject.

**Remember:** first ask what the method needs. The object, the class, or neither of them.

And when a class has several parents, Python needs a rule for which method to take. That's the second half of this sub-topic.

## 1. The normal method belongs to an object

```python
class Prompt:
    def __init__(self, text):
        self.text = text

    def length(self):           # self = this one prompt
        return len(self.text)

print(Prompt("What is RAG?").length())     # 12
```

The method needs an object, because it works with its data.

## 2. `@classmethod`: belongs to the class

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

```text
                        who is passed in first?      can it create an object of the right class?
obj.method()            self = the object            it already has one
Class.from_file(...)    cls = the class              yes, with cls(...)
Class.is_valid(...)     nobody                       no, it's only a helper
```

**How to read this diagram**

Read it as a small table. Each line is one kind of call, and the two columns answer two questions about it.

1. **`obj.method()`:** Python passes the object in first, as `self`. You're working with an object that exists already.
2. **`Class.from_file(...)`:** Python passes the class in first, as `cls`. The method can create a new object with `cls(...)`. If a child class calls it, `cls` is the child class, so you get an object of the right kind without changing the code.
3. **`Class.is_valid(...)`:** Python passes in nothing. The function only sees the arguments that you wrote. It can't know which class it was called on.

This is why ways of creating an object, such as "read the settings from a file" or "read them from the environment", are written as class methods.

## 3. `@staticmethod`: just a function that lives here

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

## 4. Which one do I take?

```mermaid
flowchart TD
    Q{"What does the<br/>method need?"} -->|"data of one object"| I["normal method<br/>def f(self)"]
    Q -->|"only the class, for example<br/>to create an object"| C["@classmethod<br/>def f(cls)"]
    Q -->|"neither"| S["@staticmethod or a<br/>normal function"]
```

**How to read this diagram**

Start at the diamond at the top and ask yourself what the code inside your method really uses.

1. **It uses data of one object**, such as `self.model` or `self.temperature`: write a normal method. This is by far the most common case.
2. **It only needs the class**, for example to create an object from a dict or a file: write a `@classmethod`.
3. **It uses neither of them**, for example a check whether a temperature lies between 0 and 1: write a `@staticmethod`, or simply a function outside the class.

**A practical check:** if you never use `self` in a method that you've written, you're on the wrong path in this diagram, and one of the other two fits better.

| | Normal | `@classmethod` | `@staticmethod` |
|---|---|---|---|
| First parameter | `self` (object) | `cls` (class) | none |
| Called on | an object | the class | the class |
| Typical use | work with the data | create objects in other ways | small helper |

## 5. The question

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

**How to read this diagram**

Read it from left to right. It's the list in which Python searches when you call a method on a `MyModel` object.

1. Python first looks in `MyModel` itself.
2. If the method isn't there, it looks in `Logging`, then in `Caching`, then in `Model`.
3. The last stop is `object`, the parent of every class in Python. If the method isn't there either, you get an `AttributeError`.

Python takes the **first** class that has the method and stops searching. If both `Logging` and `Caching` have a `generate` method, the one in `Logging` runs, because it's further to the left.

This list is called the **MRO** (method resolution order). You can print it at any time with `MyModel.__mro__`, so you never have to guess.

## 6. What `super()` really means

Most people say that `super()` calls the parent class. This is only half true. `super()` calls the **next class in the MRO**.

Look at the example again. `Logging` has no parent except `object`, and `object` has no `generate`. Yet `super().generate()` works in `Logging`, because in the MRO of `MyModel`, the next one after `Logging` is `Caching`.

Such small classes, which add only one ability, are called **mixins**. The order matters: with `class MyModel(Model, Logging)`, `Model` would come first, and since it doesn't call `super()`, `Logging` would never have its turn.

**The search order in a diamond: the class itself, then its parents from left to right, then the common grandparent:**

```text
                  +------------+
                  |  (4) Base  |
                  +------------+
                    ^        ^
                   /          \
       +------------+        +-------------+
       |  (2) Left  |        |  (3) Right  |
       +------------+        +-------------+
                   ^          ^
                    \        /
                  +------------+
                  |  (1) Both  |      class Both(Left, Right)
                  +------------+

Python searches in the order 1, 2, 3, 4.
```

**How to read this diagram**

The arrows point upwards, from a child to its parents. The numbers in brackets show the order in which Python searches.

1. **(1) Both** is the class of your object, so Python starts here.
2. **(2) Left** comes next, because it's written first in `class Both(Left, Right)`.
3. **(3) Right** comes after that. This is the surprise: Python goes sideways to `Right` before it goes up to `Base`.
4. **(4) Base** comes last, because a parent is only searched when all of its children have had their turn.

Now `super()`. Inside `Left`, it doesn't mean "my parent". It means "the next one in this list". So for an object of `Both`, `super()` in `Left` leads to `Right`, and not to `Base`.

## 7. The diamond

```mermaid
flowchart BT
    B["Search"] --> A["Base"]
    C["Memory"] --> A
    D["Agent"] --> B
    D --> C
```

**How to read this diagram**

The arrows go from the child up to the parent. Start at the bottom.

1. `Agent` has two parents: `Search` and `Memory`.
2. Both of them have the same parent, `Base`. That gives the shape of a diamond.
3. So there are two ways from `Agent` to `Base`, one on the left and one on the right.

The question is whether `Base.__init__` runs twice, once for each way. That would be bad if it opened a connection or reset a counter. The answer is no, as long as every class calls `super().__init__()`. Python then goes through one list, `Agent`, `Search`, `Memory`, `Base`, and each class appears in it only once.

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

## 8. Should you use this?

Rarely. For your own code, composition is nearly always clearer ([15: Inheritance and composition](15_inheritance_and_composition.md)): the model **has** a cache, rather than **being** one. You have to know the MRO so that you can read other people's code. PyTorch, Django and many libraries use mixins.

## Worked example: a dataset for an evaluation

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

## How an AI Engineer uses this

And here are all three kinds of methods once more, in the class that you'll need most often, the settings:

```python
import json
import os
from dataclasses import dataclass

@dataclass
class LLMConfig:
    model: str
    temperature: float = 0.2

    @classmethod
    def from_json(cls, text: str) -> "LLMConfig":
        """Create a config from JSON, for example from a file."""
        return cls(**json.loads(text))

    @classmethod
    def from_env(cls) -> "LLMConfig":
        """Create a config from environment variables, for example on a server."""
        return cls(
            model=os.environ.get("LLM_MODEL", "small"),
            temperature=float(os.environ.get("LLM_TEMPERATURE", "0.2")),
        )

    @staticmethod
    def is_valid_name(name: str) -> bool:
        return bool(name) and " " not in name

    def describe(self) -> str:
        return f"{self.model} at temperature {self.temperature}"

print(LLMConfig.from_json('{"model": "large", "temperature": 0.0}').describe())
# large at temperature 0.0
print(LLMConfig.from_env().describe())          # small at temperature 0.2
print(LLMConfig.is_valid_name("my model"))      # False
```

On your computer, you start with a file, and on the server with environment variables. The rest of the program doesn't notice the difference, because in both cases it receives an `LLMConfig`.

## Common mistakes

- Writing the class name in a class method instead of `cls`.
- Making everything static "because it works". Then you don't need a class.
- With several parents, forgetting `super()` in one of them.
- Expecting `super()` to always call the parent. It calls the **next class in the MRO**, and with several parents that can be a sibling.

## Interview questions with answers

**Question 1: When do you use `@classmethod`, and when `@staticmethod`?**

**Answer:** `@classmethod` when the method needs the class, typically for alternative constructors such as `from_json`. `@staticmethod` for a helper that needs neither the object nor the class.

**Real example:** `AutoModel.from_pretrained("name")` in Hugging Face is a class method. It loads the files and returns a finished object.

**Follow-up:** Why `cls(...)` and not the name of the class?

**Answer:** So that child classes get objects of their own type.

---

**Question 2: What's the MRO, and how does `super()` relate to it?**

**Answer:** The method resolution order is the order in which Python searches the classes for a method. You can see it with `ClassName.__mro__`. `super()` calls the next class in this order, which with several parents isn't necessarily the direct parent.

**Follow-up:** What's the diamond problem?

**Answer:** Two parents have the same grandparent. Without a rule, the grandparent would run twice. Python's C3 linearisation puts every class in the order exactly once.

---

**Question 3: Why does a class method use `cls` and not the name of the class?**

**Answer:** So that it also works for subclasses. `cls` is the class on which the method was called.

**Why it matters:** With a fixed name, `SpecialConfig.from_json(...)` would return a normal `Config`, and the additions of the subclass would be lost.

**Real example:** A test uses `FakeSettings.from_env()`, a subclass with other defaults. Thanks to `cls`, it gets a `FakeSettings` object.

**Follow-up:** Can a class method access attributes of an object? **Answer:** No. There's no object yet. It can only access attributes of the class.

---

**Question 4: What's a mixin?**

**Answer:** A small class that adds one ability, such as logging or conversion to JSON. It isn't meant to be used alone. It's combined with a real class by inheriting from both.

**Why it matters:** Mixins explain why frameworks have classes with three or four parents.

**Real example:** `class SearchTool(JsonMixin, BaseTool)` gets `to_json` from the mixin and everything else from `BaseTool`. The mixin comes first, so that it's found first.

**Follow-up:** What do you use instead in your own code? **Answer:** Usually composition or a function. Mixins are practical in frameworks, but hard to follow in applications.

### More questions, short answers

1. **`@classmethod` vs `@staticmethod`?** The first receives the class and is often used for alternative constructors. The second receives nothing and is just a function that belongs to the topic.

## Quick revision

| Kind | First argument | Call | Use |
|---|---|---|---|
| Normal method | `self`, the object | `obj.method()` | Works with the data of the object |
| `@classmethod` | `cls`, the class | `Class.method()` | Additional constructors |
| `@staticmethod` | none | `Class.method()` | A helper function that belongs here |

The MRO: the class itself, then the parents from left to right, and a common grandparent last. You can see it with `Class.__mro__`.

## Quick self-check

1. What does a class method receive as its first argument?
2. `class C(A, B)`: both have `run`. Which one is called?
3. How do you look at the search order of a class?
4. Which kind of method is `from_pretrained`?

<details>
<summary>Answers</summary>

1. The class (`cls`).
2. The one from `A`, because it comes first in the MRO.
3. `ClassName.__mro__` or `ClassName.mro()`
4. A class method that's used as an additional constructor.

</details>

## Resources

- [classmethod](https://docs.python.org/3/builtins/functions.html#classmethod) and [staticmethod](https://docs.python.org/3/builtins/functions.html#staticmethod): the official reference
- [Multiple inheritance](https://docs.python.org/3/tutorial/classes.html#multiple-inheritance): the official tutorial
- [The Python 2.3 method resolution order](https://docs.python.org/3/howto/mro.html): the exact rules of the MRO, for the curious

---

**Practise:** [the exercises for Topic 4](exercises/tasks.md) cover all the sub-topics of Object-oriented programming.

**Previous:** [16: Dunder methods](16_dunder_methods.md) · **Next:** [18: Environments, uv and logging](../topic_05_environments_and_debugging/18_environments_uv_logging.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2001_python_basics/topic_04_oop/17_class_static_methods_mro.md)*
