# 14: Dataclasses

**[Topic 4: Object-oriented programming](../README.md#topic-4-object-oriented-programming)** · **Sub-topic 14 of 19** · [All topics](../README.md) · [Exercises for Topic 4](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [13: Classes and objects](13_classes_and_objects.md) · **Next:** [15: Inheritance and composition](15_inheritance_and_composition.md)

---

## Overview

Many classes only hold data: a document with its source, a search hit with its score, a test case with question and answer. For these, `@dataclass` writes the repetitive code for you.

**After this sub-topic you can**

- define a class for data in a few lines
- use default values, including lists, without the shared-list trap
- check values after creation
- convert to a dict and to JSON and back

**Why an AI Engineer needs it:** data flows through an AI application in many steps. With dicts, a typo such as `hit["scroe"]` is only noticed when the line runs. With a dataclass, your editor knows the fields, completes them, and marks the typo immediately.

```mermaid
flowchart LR
    W["You write:<br/>the fields with their types"] --> D["@dataclass"]
    D --> I["__init__<br/>creating objects"]
    D --> R["__repr__<br/>readable output"]
    D --> E["__eq__<br/>comparing by content"]
```

**How to read this diagram**

On the left is what you write, and on the right is what you get for it.

1. **You write only the fields and their types**, for example `title: str` and `pages: int`.
2. **`@dataclass`** reads this list and writes three methods for you.
3. **`__init__`** lets you create objects with `Document("Leave policy", 12)`.
4. **`__repr__`** gives you a readable output when you print the object, with all the fields and values.
5. **`__eq__`** compares the content. Two documents with the same title and the same number of pages are equal.

Without `@dataclass`, you'd write these three methods by hand, and you'd have to change all of them whenever a field is added. With it, you change one line.

## 1. The boilerplate problem

Lots of classes are mainly **containers for data**. Writing them by hand is repetitive:

```python
class Document:
    def __init__(self, doc_id, source, text):
        self.doc_id = doc_id
        self.source = source
        self.text = text

    def __repr__(self):
        return f"Document(doc_id={self.doc_id!r}, source={self.source!r}, text={self.text!r})"

    def __eq__(self, other):
        return (self.doc_id, self.source, self.text) == (other.doc_id, other.source, other.text)
```
Every attribute name is typed three or four times.

## 2. `@dataclass` writes it for you

```python
from dataclasses import dataclass

@dataclass
class Document:
    doc_id: str
    source: str
    text: str

doc = Document("d1", "hr_policy.pdf", "Employees get 24 days of leave.")
print(doc)
# Document(doc_id='d1', source='hr_policy.pdf', text='Employees get 24 days of leave.')
print(doc.source)    # hr_policy.pdf

same = Document("d1", "hr_policy.pdf", "Employees get 24 days of leave.")
print(doc == same)   # True, compares the values
```
From those three lines with type hints, `@dataclass` generates `__init__`, `__repr__` and `__eq__`.
- The type hints (`: str`) are **required** here: they're how dataclass knows which attributes you want. (Python still doesn't enforce the types at runtime.)
- You can still add your own methods, exactly like a normal class.

```mermaid
flowchart LR
    Y["You write<br/>names and types<br/>title: str<br/>pages: int"] --> D["@dataclass"]
    D --> A["__init__<br/>stores the values"]
    D --> B["__repr__<br/>readable when printed"]
    D --> C["__eq__<br/>compares the contents"]
```

**How to read this diagram**

This is the same idea with a concrete example. The box on the left is your complete code: two lines.

1. **`__init__` stores the values.** Python creates the method with the parameters `title` and `pages`, in exactly the order in which you wrote the fields.
2. **`__repr__` makes it readable.** `print(doc)` shows `Document(title='Leave policy', pages=12)`. Without it, you'd see something like `<Document object at 0x7f3a>`, which doesn't help you when you're looking for a mistake.
3. **`__eq__` compares the contents.** Without it, two objects with the same values would count as different, because they're two separate objects in memory. In tests, you nearly always want to compare the contents.

**One thing to know:** the types are only a note for people and for tools. `@dataclass` doesn't check them. `Document("Leave policy", "twelve")` works without an error.

## 3. Default values

```python
@dataclass
class ChatMessage:
    content: str
    role: str = "user"          # default

m1 = ChatMessage("What is RAG?")
m2 = ChatMessage("RAG is...", role="assistant")
print(m1)   # ChatMessage(content='What is RAG?', role='user')
```
Same rule as functions: fields **with** defaults must come after fields **without** defaults.

## 4. Lists as defaults: `field(default_factory=...)`

Here's the mutable default problem one more time. Dataclasses actually **refuse** it:
```python
@dataclass
class Conversation:
    user: str
    messages: list = []     # ValueError: mutable default <class 'list'> for field messages is not allowed: use default_factory
```
The fix:
```python
from dataclasses import dataclass, field

@dataclass
class Conversation:
    user: str
    messages: list[str] = field(default_factory=list)

a = Conversation("asha")
b = Conversation("ben")
a.messages.append("What is RAG?")
print(a.messages, b.messages)   # ['What is RAG?'] []   each object got its own new list
```
`default_factory=list` means "call `list()` to make a **fresh** empty list for every new object". Use `default_factory=dict` for dicts.

## 5. Validation with `__post_init__`

The generated `__init__` just stores values. To check or clean them, add `__post_init__`, which runs right after:

```python
@dataclass
class ModelConfig:
    name: str
    max_tokens: int = 500

    def __post_init__(self):
        self.name = self.name.lower()
        if self.max_tokens <= 0:
            raise ValueError(f"max_tokens must be positive, not {self.max_tokens}")

    def is_short(self):
        return self.max_tokens <= 200

config = ModelConfig("Small-Model", 150)
print(config.name)          # small-model
print(config.is_short())    # True
ModelConfig("small-model", 0)    # ValueError: max_tokens must be positive, not 0
```

```mermaid
flowchart LR
    A["ModelConfig('Small-Model', 0)"] --> B["generated __init__<br/>stores the values"] --> C{"your __post_init__<br/>are they valid?"}
    C -->|"yes"| D["finished object"]
    C -->|"no"| E["ValueError<br/>no broken object gets out"]
```

**How to read this diagram**

Read it from left to right. The example is a configuration that allows an answer of 0 tokens.

1. **You write `ModelConfig('Small-Model', 0)`.**
2. **The generated `__init__`** stores both values. It doesn't check anything.
3. **Your `__post_init__`** runs automatically right after that. Here, you write your own rules. In this example, it changes the name to lower case and checks that the number of tokens is positive.
4. **If everything fits,** you get the finished object.
5. **If not,** you raise a `ValueError`. The object never gets out, so nobody can go on working with it.

**Why check it so early?** Without the check, the 0 would travel through your program and cause a strange error somewhere else, for example a refusal by the API of the model in the middle of a conversation. With the check, the error message appears exactly where the wrong value came from.

## 6. Frozen (read-only) dataclasses

```python
@dataclass(frozen=True)
class ModelConfig:
    name: str
    temperature: float = 0.2
    max_tokens: int = 500

config = ModelConfig("gpt-4o-mini")
config.temperature = 0.9   # FrozenInstanceError: cannot assign to field 'temperature'
```
Use `frozen=True` for settings that should never change after creation. Frozen dataclasses can also be dict keys and set items.

## 7. Converting to a dict and to JSON

```python
from dataclasses import dataclass, asdict
import json

@dataclass
class EvalResult:
    question: str
    expected: str
    predicted: str
    correct: bool

r = EvalResult("Capital of France?", "Paris", "paris", True)
print(asdict(r))
# {'question': 'Capital of France?', 'expected': 'Paris', 'predicted': 'paris', 'correct': True}
print(json.dumps(asdict(r)))
```
And back from a dict, using `**` unpacking from [06: Functions and arguments](../topic_02_functions_and_modules/06_functions_and_arguments.md):
```python
data = {"question": "2 + 2?", "expected": "4", "predicted": "5", "correct": False}
r2 = EvalResult(**data)
```
First load the JSON, then you have a dict, and from the dict you make an object. That's how you'll handle datasets and API responses.

## 8. Normal class or dataclass?

| Use a dataclass when... | Use a normal class when... |
|---|---|
| it's mostly data with a few helper methods | it's mostly behaviour (doing things) |
| you want free `__repr__` and `==` | `__init__` needs complex setup |
| For example `Document`, `ChatMessage`, `EvalResult`, `Config` | For example `LLMClient`, `Retriever`, `Agent` |

Later you'll meet **Pydantic** models, which look just like dataclasses but also **check the types** at runtime. FastAPI is built on them.

## 9. Changing one field: replace

Frozen dataclasses can't be changed. To get a slightly different version, make a copy with `replace`:

```python
from dataclasses import dataclass, replace

@dataclass(frozen=True)
class RunConfig:
    model: str
    temperature: float = 0.2
    top_k: int = 5

baseline = RunConfig(model="small")
variant = replace(baseline, top_k=10)

print(baseline)     # RunConfig(model='small', temperature=0.2, top_k=5)
print(variant)      # RunConfig(model='small', temperature=0.2, top_k=10)
```

This is exactly how you describe experiments: a baseline and variants in which **one** thing is different. And because the baseline can't be changed, it's certain that all the variants were compared with the same thing.

Frozen objects have another advantage: they can be used as keys in a dict.

```python
results = {baseline: 0.84, variant: 0.88}
best = max(results, key=results.get)
print(best.top_k)      # 10
```

## 10. Options that you'll see

| Option | Effect | When |
|---|---|---|
| `frozen=True` | Fields can't be changed | Settings, keys in a dict |
| `order=True` | `<` and `sorted` work, field by field | Versions, priorities |
| `kw_only=True` | Fields must be named: `Config(model="x")` | Many fields of the same type |
| `field(repr=False)` | The field isn't shown by `print` | Keys, long texts |

`field(repr=False)` is important for keys. Otherwise, the secret ends up in the log as soon as somebody prints the object:

```python
from dataclasses import field

@dataclass
class ApiSettings:
    url: str
    key: str = field(repr=False)

print(ApiSettings("https://api.example.com", "secret-123"))
# ApiSettings(url='https://api.example.com')
```

## How an AI Engineer uses this

In a RAG system, one type usually goes through the whole application: the passage that was found.

```python
@dataclass(frozen=True)
class Passage:
    text: str
    source: str
    score: float

    def as_context(self, number: int) -> str:
        return f"[{number}] ({self.source}) {self.text}"

passages = [
    Passage("Employees get 24 days of leave.", "hr.pdf", 0.91),
    Passage("The office is closed on Sunday.", "faq.pdf", 0.44),
]
useful = [p for p in passages if p.score >= 0.7]
print("\n".join(p.as_context(n) for n, p in enumerate(useful, start=1)))
# [1] (hr.pdf) Employees get 24 days of leave.
```

The search returns `Passage` objects, the prompt builder receives them, and the evaluation reads `p.source`. Everybody who reads the code sees at once what a search result consists of. If a field is added later, there's one place for it.

## Common mistakes

- Writing `tags: list = []` in a dataclass. Use `field(default_factory=list)` instead.
- Believing that the types are checked. `Passage(text=5, source=None, score="high")` works without an error. For data from outside, use Pydantic.
- Writing a field with a default before a field without one. This gives a `TypeError` when the class is defined.
- Forgetting the type: `score = 0.0` without `: float` isn't a field but a class attribute that's shared.

## Interview questions with answers

**Question 1: What does `@dataclass` generate, and what doesn't it do?**

**Answer:** It writes `__init__`, `__repr__` and `__eq__` from the fields with type hints. It doesn't check whether the values have these types.

**Why it matters:** Many people expect the type hints to be checked and are surprised when a text ends up in a number field.

**Real example:** `score="0.9"` comes from a CSV file and goes unnoticed. Only the comparison `score > 0.7` fails, far away from the cause.

**Follow-up:** How do you add a check? **Answer:** In `__post_init__`, which runs directly after the generated `__init__`. For data from outside, Pydantic is the better choice.

---

**Question 2: Dataclass, dict, named tuple or Pydantic model: which one do you take?**

**Answer:** A dict for data with changing keys. A dataclass for my own data inside the program. Pydantic for data from outside, because it checks and converts. A named tuple only for small, fixed values, or where existing code expects a tuple.

**Why it matters:** The choice shows whether you think about where the data comes from.

**Real example:** The answer of a model is read with Pydantic at the edge of the application. Inside, the passages are simple dataclasses.

**Follow-up:** Why not Pydantic everywhere? **Answer:** It would work. But checking the same data again and again costs time, and inside the program the values have already been checked.

### More questions, short answers

1. **What does `@dataclass` generate?** `__init__`, `__repr__`, `__eq__` (and more with options like `frozen=True`, `order=True`).
2. **Why `field(default_factory=list)`?** So each instance gets its own new list instead of sharing one.

## Quick revision

| Task | Code |
|---|---|
| Define | `@dataclass` above the class, fields as `name: type` |
| List as default | `field(default_factory=list)` |
| Check values | `__post_init__` |
| Read-only | `@dataclass(frozen=True)` |
| Changed copy | `replace(obj, field=value)` |
| To a dict | `asdict(obj)` |
| From a dict | `MyClass(**data)` |

## Quick self-check

1. Fix this dataclass: `tags: list = []`.
2. Two dataclass objects have the same values. What does `==` give?
3. How do you keep a key out of the output of `print`?

<details>
<summary>Answers</summary>

1. `tags: list[str] = field(default_factory=list)` (and `from dataclasses import field`).
2. `True`. Dataclasses compare by content.
3. `key: str = field(repr=False)`

</details>

## Resources

- [dataclasses](https://docs.python.org/3/library/dataclasses.html): the official reference with all the options
- [PEP 557](https://peps.python.org/pep-0557/): why dataclasses were added to Python

---

**Practise:** [the exercises for Topic 4](exercises/tasks.md) cover all the sub-topics of Object-oriented programming.

**Previous:** [13: Classes and objects](13_classes_and_objects.md) · **Next:** [15: Inheritance and composition](15_inheritance_and_composition.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2001_python_basics/topic_04_oop/14_dataclasses.md)*
