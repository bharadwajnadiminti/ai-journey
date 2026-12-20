# Lesson 5: Object-oriented programming (classes, dataclasses, inheritance)

**Exercises:** `ex1.py` to `ex4.py`, `bonus.py` in this folder.

**How to study this one:** two sittings again.
- Sitting 1: quiz, Part A (classes and objects), then `ex1.py` and `ex2.py`.
- Sitting 2: Part B (dataclasses), Part C (inheritance), Part D (special methods), the worked example, then `ex3.py`, `ex4.py`, `bonus.py`.

Type every example yourself and run it. Change things and see what breaks. OOP only clicks when you play with it.

---

## Quiz on Lessons 1–4 (answer before reading on)

1. What's wrong with `def add(item, items=[])`, and how do you fix it? (Yes, again. It matters even more in this lesson.)
2. What's the difference between `json.load` and `json.loads`?
3. What does `[x if x > 0 else 0 for x in [-1, 2, -3]]` produce?

---

# Part A: Classes and objects

## A1. The problem classes solve

So far you've stored things in dicts and written functions that work on them:

```python
conversation = {"system": "You are helpful.", "messages": []}

def add_user_message(conv, text):
    conv["messages"].append({"role": "user", "content": text})

def message_count(conv):
    return len(conv["messages"])

add_user_message(conversation, "What is RAG?")
print(message_count(conversation))   # 1
```

This works, but there are problems as code grows:
- The data (the dict) and the functions that use it live separately. Nothing ties them together.
- Anyone can type `conversation["mesages"]` (typo) and get a `KeyError` at runtime.
- Nothing stops someone passing a completely different dict into `add_user_message`.
- With 20 such functions, it's hard to know which ones belong to "conversation".

A **class** bundles the data and the functions that work on it into one unit.

## A2. Class vs object: the blueprint analogy

- A **class** is a **blueprint** (or a cookie cutter). It describes what something has and what it can do.
- An **object** (also called an **instance**) is one actual thing built from that blueprint (one cookie).

One `House` blueprint → many actual houses, each with its own address and paint colour.
One `Conversation` class → many conversation objects, each with its own messages.

You've used objects all along without knowing it:
```python
name = "rag"          # name is an object of class str
name.upper()          # upper is a method defined in the str class
type(name)            # <class 'str'>

scores = [0.9, 0.7]   # an object of class list
scores.append(0.8)    # append is a method of list
```
Now you'll write your own classes.

## A3. Your first class

```python
class Dog:
    pass

rex = Dog()        # create an object (an instance) of Dog
print(type(rex))   # <class '__main__.Dog'>
```
- `class Dog:` starts the blueprint. Class names use **CapitalizedWords** (`ChatMessage`, `TokenBudget`), unlike functions and variables (`snake_case`).
- `pass` means "nothing here yet".
- `Dog()` with brackets **creates** a new object. Each call makes a separate one.

## A4. `__init__` and `self`: the two things that confuse everyone

```python
class Dog:
    def __init__(self, name, age):
        self.name = name
        self.age = age

rex = Dog("Rex", 3)
bella = Dog("Bella", 5)

print(rex.name)     # Rex
print(bella.age)    # 5
```

### What is `__init__`?
`__init__` is a special method that runs **automatically** every time you create an object. Its job is to set up the new object's starting data. (The double underscores on each side are pronounced "dunder", so this is "dunder init".)

When you write `Dog("Rex", 3)`, Python:
1. Creates a brand new, empty Dog object.
2. Calls `__init__` on it, passing `"Rex"` and `3`.
3. Hands you back the finished object.

### What is `self`?
`self` is **the object being worked on right now**.

Inside `__init__`, `self` is the brand new dog being built. `self.name = name` means "store this name **on this particular dog**".

When Python runs `Dog("Rex", 3)`, it really calls `Dog.__init__(new_dog, "Rex", 3)`. The new object is passed in automatically as the first argument, and by convention we call that first parameter `self`.

Think of `self` as the word "my" on a form: "**my** name is ___, **my** age is ___". Each dog fills in its own form.

```python
rex = Dog("Rex", 3)     # inside __init__, self is rex
bella = Dog("Bella", 5) # inside __init__, self is bella
```
That's why `rex.name` and `bella.name` are different: each object has its own storage.

### Attributes
`self.name` and `self.age` are called **attributes**: variables that belong to an object. Read them with a dot: `rex.name`. You can also change them:
```python
rex.age = 4
print(rex.age)   # 4
```

## A5. Methods: functions that belong to a class

```python
class Dog:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def bark(self):
        return f"{self.name} says woof!"

    def have_birthday(self):
        self.age += 1

rex = Dog("Rex", 3)
print(rex.bark())       # Rex says woof!
rex.have_birthday()
print(rex.age)          # 4
```
- A **method** is a function defined inside a class.
- Its first parameter is always `self`, so it can reach the object's attributes.
- You call it with a dot: `rex.bark()`. You **don't** pass `self` yourself; Python does it. `rex.bark()` is really `Dog.bark(rex)`.

Two kinds of methods, same as with functions:
- Methods that **return** something (`bark`) answer a question.
- Methods that **change** the object (`have_birthday`) do an action. They usually return nothing.

## A6. A real example: Conversation as a class

Let's rebuild the dict-based conversation from A1.

```python
class Conversation:
    def __init__(self, system_prompt):
        self.system_prompt = system_prompt
        self.messages = []                 # each conversation gets its OWN new list

    def add_user(self, text):
        self.messages.append({"role": "user", "content": text})

    def add_assistant(self, text):
        self.messages.append({"role": "assistant", "content": text})

    def message_count(self):
        return len(self.messages)

    def to_api_format(self):
        """The list of messages a chat API expects, system prompt first."""
        return [{"role": "system", "content": self.system_prompt}] + self.messages


chat = Conversation("You are a helpful AI tutor.")
chat.add_user("What is RAG?")
chat.add_assistant("RAG means retrieval-augmented generation...")
print(chat.message_count())   # 2
print(chat.to_api_format()[0])   # {'role': 'system', 'content': 'You are a helpful AI tutor.'}

other = Conversation("You are a SQL expert.")
print(other.message_count())  # 0, completely separate from chat
```
Now the data and everything you can do with it live together. Typing `chat.mesages` gives a clear `AttributeError`, and your editor will autocomplete `chat.` for you.

## A7. Printing objects: `__str__` and `__repr__`

```python
rex = Dog("Rex", 3)
print(rex)    # <__main__.Dog object at 0x000001F2A3B4C5D0>   not very useful
```
Add `__str__` to control what `print()` shows:

```python
class Dog:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def __str__(self):
        return f"{self.name} ({self.age} years)"

    def __repr__(self):
        return f"Dog(name={self.name!r}, age={self.age})"

rex = Dog("Rex", 3)
print(rex)       # Rex (3 years)         uses __str__
print([rex])     # [Dog(name='Rex', age=3)]   lists show items with __repr__
```
- `__str__`: friendly text for users (`print`, `str()`, f-strings).
- `__repr__`: unambiguous text for developers (the shell, debugging, inside lists). Ideally it looks like the code that would recreate the object.
- `!r` in an f-string uses `repr()`, which adds quotes around strings.

If you only write one, write `__repr__`. (Dataclasses, in Part B, write it for you.)

## A8. Class attributes vs instance attributes

```python
class LLMClient:
    provider = "openai"            # CLASS attribute: shared by all objects

    def __init__(self, model):
        self.model = model         # INSTANCE attribute: one per object

a = LLMClient("gpt-4o-mini")
b = LLMClient("gpt-4o")

print(a.provider, b.provider)   # openai openai   (shared)
print(a.model, b.model)         # gpt-4o-mini gpt-4o   (separate)
```
Use class attributes for constants that are the same for every object, like a default value or a fixed setting.

### The shared-list trap (same bug as the mutable default!)
```python
class BadConversation:
    messages = []                       # class attribute, shared by EVERY object

    def add(self, text):
        self.messages.append(text)

c1 = BadConversation()
c2 = BadConversation()
c1.add("hello")
print(c2.messages)   # ['hello']   c2 sees c1's message!
```
Lists, dicts and sets that each object should own **must** be created inside `__init__` with `self.messages = []`. It's the class version of the `items=[]` default-argument bug from Lesson 3.

## A9. Validating in `__init__`

An object should never be built in a broken state. Check inputs at creation time:

```python
class TokenBudget:
    def __init__(self, limit):
        if limit <= 0:
            raise ValueError("limit must be positive")
        self.limit = limit
        self.used = 0

    def spend(self, tokens):
        if tokens < 0:
            raise ValueError("tokens can't be negative")
        if self.used + tokens > self.limit:
            raise ValueError(f"over budget: {self.used + tokens} > {self.limit}")
        self.used += tokens

    def remaining(self):
        return self.limit - self.used


budget = TokenBudget(1000)
budget.spend(400)
print(budget.remaining())   # 600
budget.spend(700)           # ValueError: over budget: 1100 > 1000
```
This is the "fail fast" idea from Lesson 4, applied to objects.

## A10. "Private" attributes and properties

Python has no truly private attributes. Instead there's a convention: a name starting with **one underscore** means "internal, please don't touch from outside".

```python
class TokenBudget:
    def __init__(self, limit):
        self.limit = limit
        self._used = 0           # internal: change it only through spend()

    def spend(self, tokens):
        self._used += tokens

    @property
    def remaining(self):
        return self.limit - self._used


b = TokenBudget(1000)
b.spend(250)
print(b.remaining)    # 750, no brackets!
```
`@property` turns a method into something you read like an attribute. Use it for values that are **calculated** from other attributes, so they can never get out of sync. (The `@` syntax is a "decorator", covered properly in Lesson 6. For now, treat `@property` as "read this like a value".)

## A11. Where classes show up in AI work

You'll use classes from libraries constantly, and write your own:
```python
client = OpenAI()                                  # an object of class OpenAI
response = client.chat.completions.create(...)     # calling a method
response.choices[0].message.content                # reading attributes
```
Your own code will have classes like `Conversation`, `Retriever`, `EvalRunner`, `Agent`, `Tool`. FastAPI request/response models and Pydantic models (Lesson 7, Month 2) are classes too.

---

# Part B: Dataclasses

## B1. The boilerplate problem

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

## B2. `@dataclass` writes it for you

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

## B3. Default values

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

## B4. Lists as defaults: `field(default_factory=...)`

Here's the mutable default problem one more time. Dataclasses actually **refuse** it:
```python
@dataclass
class Document:
    text: str
    tags: list = []     # ValueError: mutable default <class 'list'> for field tags is not allowed: use default_factory
```
The fix:
```python
from dataclasses import dataclass, field

@dataclass
class Document:
    text: str
    tags: list[str] = field(default_factory=list)

a = Document("leave policy")
b = Document("vpn guide")
a.tags.append("hr")
print(a.tags, b.tags)   # ['hr'] []   each object got its own new list
```
`default_factory=list` means "call `list()` to make a **fresh** empty list for every new object". Use `default_factory=dict` for dicts.

## B5. Validation with `__post_init__`

The generated `__init__` just stores values. To check or clean them, add `__post_init__`, which runs right after:

```python
@dataclass
class Document:
    doc_id: str
    text: str

    def __post_init__(self):
        self.text = self.text.strip()
        if not self.text:
            raise ValueError(f"document {self.doc_id} has no text")

    def word_count(self):
        return len(self.text.split())

d = Document("d1", "   Notice period is 60 days.  ")
print(repr(d.text))      # 'Notice period is 60 days.'
print(d.word_count())    # 5
Document("d2", "   ")    # ValueError: document d2 has no text
```

## B6. Frozen (read-only) dataclasses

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

## B7. Converting to a dict and to JSON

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
And back from a dict, using `**` unpacking from Lesson 3:
```python
data = {"question": "2 + 2?", "expected": "4", "predicted": "5", "correct": False}
r2 = EvalResult(**data)
```
This "load JSON → dict → object" path is how you'll handle datasets and API responses.

## B8. Normal class or dataclass?

| Use a dataclass when... | Use a normal class when... |
|---|---|
| it's mostly data with a few helper methods | it's mostly behaviour (doing things) |
| you want free `__repr__` and `==` | `__init__` needs complex setup |
| e.g. `Document`, `ChatMessage`, `EvalResult`, `Config` | e.g. `LLMClient`, `Retriever`, `Agent` |

Later you'll meet **Pydantic** models, which look just like dataclasses but also **check the types** at runtime. FastAPI is built on them.

---

# Part C: Inheritance

## C1. The idea

**Inheritance** lets one class build on another. The new class (the **child** or **subclass**) gets everything the original (the **parent** or **base class**) has, and can add or change things.

Analogy: a "vehicle" has wheels and can move. A "car" **is a** vehicle, plus it has a boot. A "bike" **is a** vehicle, plus it has a bell. You don't redefine "has wheels, can move" for each one.

```python
class Animal:
    def __init__(self, name):
        self.name = name

    def describe(self):
        return f"I am {self.name}"

    def speak(self):
        return "..."


class Dog(Animal):            # Dog inherits from Animal
    def speak(self):          # override: replace the parent's version
        return "Woof"


class Cat(Animal):
    def speak(self):
        return "Meow"


d = Dog("Rex")
print(d.describe())   # I am Rex   ← inherited from Animal, not written in Dog
print(d.speak())      # Woof       ← Dog's own version
print(Cat("Tom").speak())   # Meow
```
- `class Dog(Animal):` means "Dog is a kind of Animal".
- Dog didn't define `__init__` or `describe`, so it uses Animal's.
- Dog defines `speak`, so its version **overrides** (replaces) Animal's.

## C2. `super()`: extending instead of replacing

Often the child needs everything the parent's `__init__` does, **plus** a bit more:

```python
class Animal:
    def __init__(self, name):
        self.name = name


class Dog(Animal):
    def __init__(self, name, breed):
        super().__init__(name)      # run Animal's __init__ first (sets self.name)
        self.breed = breed          # then add Dog's own attribute


d = Dog("Rex", "Labrador")
print(d.name, d.breed)   # Rex Labrador
```
`super()` means "the parent class". `super().__init__(name)` runs the parent's setup so you don't repeat it. **If you write `__init__` in a child, remember to call `super().__init__(...)`**, or the parent's attributes never get set.

Works for any method, not just `__init__`:
```python
class LoudDog(Dog):
    def speak(self):
        return super().speak().upper() + "!!!"
```

## C3. isinstance and the "is-a" test

```python
d = Dog("Rex", "Labrador")
isinstance(d, Dog)      # True
isinstance(d, Animal)   # True, a Dog IS an Animal
isinstance(d, str)      # False
```
Use inheritance only when "child **is a** parent" is genuinely true: a `Dog` is an `Animal`; an `OpenAIClient` is an `LLMClient`.

## C4. Polymorphism: same method name, different behaviour

This is where inheritance gets really useful. Code can work with **any** subclass without knowing which one it has:

```python
class LLMClient:
    def __init__(self, model):
        self.model = model

    def generate(self, prompt):
        raise NotImplementedError("subclasses must implement generate()")


class EchoClient(LLMClient):
    """A fake model for testing: repeats the prompt."""
    def generate(self, prompt):
        return f"echo: {prompt}"


class ShoutClient(LLMClient):
    """Another fake model: shouts the prompt back."""
    def generate(self, prompt):
        return prompt.upper()


def ask_all(clients, prompt):
    for client in clients:
        print(f"{client.model}: {client.generate(prompt)}")   # doesn't care which kind


ask_all([EchoClient("echo-1"), ShoutClient("shout-1")], "what is rag?")
# echo-1: echo: what is rag?
# shout-1: WHAT IS RAG?
```
- The base class defines **what** every client can do (`generate`), and raises `NotImplementedError` to force subclasses to fill it in.
- Each subclass defines **how**.
- `ask_all` works with any client, including ones written next year.

That's exactly how LangChain and similar libraries let you swap OpenAI for Anthropic or Gemini with one line: they all share one base interface. It's also how you **test** LLM apps without paying for API calls: swap in a fake client.

## C5. Abstract base classes (recognise them)

The `NotImplementedError` trick only fails when `generate()` is called. `abc` can make Python refuse to even create an incomplete subclass:

```python
from abc import ABC, abstractmethod

class LLMClient(ABC):
    @abstractmethod
    def generate(self, prompt: str) -> str:
        ...

class Broken(LLMClient):
    pass

Broken()   # TypeError: Can't instantiate abstract class Broken without an implementation for abstract method 'generate'
```

## C6. Composition: "has-a" is often better than "is-a"

Not everything should inherit. If A **has** a B, store B as an attribute instead:

```python
class Chatbot:
    def __init__(self, client, system_prompt):
        self.client = client                              # a Chatbot HAS an LLM client
        self.conversation = Conversation(system_prompt)   # and HAS a conversation

    def ask(self, text):
        self.conversation.add_user(text)
        reply = self.client.generate(text)
        self.conversation.add_assistant(reply)
        return reply

bot = Chatbot(EchoClient("echo-1"), "You are helpful.")
print(bot.ask("hi"))                     # echo: hi
print(bot.conversation.message_count())  # 2
```
A chatbot isn't a kind of LLM client, so it shouldn't inherit from one. It **uses** one.

**Rule of thumb:** prefer composition; use inheritance for a genuine "is-a" with a shared interface. Keep inheritance shallow (one or two levels). Deep chains like `A → B → C → D` become very hard to follow.

---

# Part D: A few more special methods

Special ("dunder") methods let your objects work with Python's built-in syntax.

```python
class Conversation:
    def __init__(self, system_prompt):
        self.system_prompt = system_prompt
        self.messages = []

    def add_user(self, text):
        self.messages.append({"role": "user", "content": text})

    def __len__(self):                 # len(conv)
        return len(self.messages)

    def __iter__(self):                # for m in conv
        return iter(self.messages)

    def __contains__(self, text):      # "hi" in conv
        return any(m["content"] == text for m in self.messages)

    def __repr__(self):
        return f"Conversation({len(self)} messages)"


c = Conversation("You are helpful.")
c.add_user("hi")
c.add_user("what is RAG?")
print(len(c))          # 2
print("hi" in c)       # True
for m in c:
    print(m["content"])
print(c)               # Conversation(2 messages)
```

| Method | Lets you write |
|---|---|
| `__init__` | `Thing(...)` |
| `__str__` | `print(thing)`, `str(thing)` |
| `__repr__` | shell/list display, `repr(thing)` |
| `__len__` | `len(thing)` |
| `__eq__` | `thing1 == thing2` |
| `__iter__` | `for x in thing` |
| `__contains__` | `x in thing` |
| `__getitem__` | `thing[0]` |

`any(...)` returns True if at least one item is True (there's also `all(...)`).

---

# Worked example: a tiny chatbot with a token budget

Everything from this lesson working together.

```python
from dataclasses import dataclass, field
import math


@dataclass
class Message:
    role: str
    content: str

    def tokens(self) -> int:
        return math.ceil(len(self.content) / 4)


@dataclass
class Conversation:
    system_prompt: str
    messages: list[Message] = field(default_factory=list)

    def add(self, role: str, content: str) -> None:
        self.messages.append(Message(role, content))

    def total_tokens(self) -> int:
        return math.ceil(len(self.system_prompt) / 4) + sum(m.tokens() for m in self.messages)

    def to_api_format(self) -> list[dict]:
        system = [{"role": "system", "content": self.system_prompt}]
        return system + [{"role": m.role, "content": m.content} for m in self.messages]


class LLMClient:
    def __init__(self, model: str):
        self.model = model

    def generate(self, messages: list[dict]) -> str:
        raise NotImplementedError


class FakeTutor(LLMClient):
    """Pretends to be a model: answers from a small lookup table."""
    ANSWERS = {"what is rag?": "Retrieval-augmented generation: look things up, then answer."}

    def generate(self, messages: list[dict]) -> str:
        question = messages[-1]["content"].strip().lower()
        return self.ANSWERS.get(question, "I don't know yet.")


class Chatbot:
    def __init__(self, client: LLMClient, system_prompt: str, max_tokens: int = 100):
        self.client = client
        self.conversation = Conversation(system_prompt)
        self.max_tokens = max_tokens

    def ask(self, text: str) -> str:
        self.conversation.add("user", text)
        if self.conversation.total_tokens() > self.max_tokens:
            raise ValueError("conversation is over the token budget")
        reply = self.client.generate(self.conversation.to_api_format())
        self.conversation.add("assistant", reply)
        return reply


bot = Chatbot(FakeTutor("fake-tutor"), "You are a patient AI tutor.")
print(bot.ask("What is RAG?"))
print(bot.ask("What is LoRA?"))
print(f"Tokens used so far: {bot.conversation.total_tokens()}")
```
Output:
```
Retrieval-augmented generation: look things up, then answer.
I don't know yet.
Tokens used so far: 34
```
Notice: dataclasses for the data (`Message`, `Conversation`), a base class + subclass for the swappable model (`LLMClient`, `FakeTutor`), composition for the thing that ties it together (`Chatbot` **has** a client and a conversation). Swap `FakeTutor` for a real OpenAI client later and nothing else changes.

---

## Common beginner mistakes

- Forgetting `self` as the first parameter of a method → `TypeError: ... takes 1 positional argument but 2 were given`.
- Forgetting `self.` inside a method (`name` instead of `self.name`) → `NameError`.
- Creating lists/dicts as **class** attributes instead of in `__init__` → shared between all objects.
- `tags: list = []` in a dataclass → use `field(default_factory=list)`.
- Writing `__init__` in a subclass and forgetting `super().__init__(...)`.
- Using inheritance where composition fits ("a Chatbot is an LLMClient" is false).
- Calling a method without brackets: `rex.bark` gives the method itself, `rex.bark()` calls it. (The opposite with `@property`: no brackets.)
- Building a class when a simple function would do. Not everything needs to be a class.

## Interview questions on this lesson

1. **What's the difference between a class and an object?** Blueprint vs a thing built from it.
2. **What is `self`?** The instance the method is being called on; Python passes it automatically.
3. **What does `__init__` do? Is it a constructor?** It initialises a newly created object. (Technically `__new__` creates it and `__init__` sets it up, but "constructor" is fine in conversation.)
4. **Class attribute vs instance attribute?** Shared by all instances vs one per instance.
5. **What are the four pillars of OOP?** Encapsulation (bundle data + behaviour, hide internals), abstraction (expose a simple interface), inheritance (reuse via is-a), polymorphism (same interface, different behaviour).
6. **What does `super()` do?** Gives access to the parent class's methods, mainly to call its `__init__`.
7. **Inheritance vs composition?** Is-a vs has-a. Prefer composition; inherit for a real shared interface.
8. **What does `@dataclass` generate?** `__init__`, `__repr__`, `__eq__` (and more with options like `frozen=True`, `order=True`).
9. **Why `field(default_factory=list)`?** So each instance gets its own new list instead of sharing one.
10. **`__str__` vs `__repr__`?** User-friendly vs developer/unambiguous; containers use `__repr__`.

## Quick self-check

1. In `rex = Dog("Rex", 3)`, what is `self` inside `__init__`?
2. Why does `c2.messages` show `c1`'s message in the `BadConversation` example?
3. Fix this dataclass: `tags: list = []`.
4. You write `__init__` in a subclass. What must you usually call first?
5. Is "a `Retriever` is a `Conversation`" a good reason to inherit? What should you do instead if a retriever needs a conversation?
6. What do you call so that `len(my_obj)` works?
7. What's printed: `print(ChatMessage("hi"))` for the dataclass in B3?

<details>
<summary>Answers</summary>

1. The new Dog object being created (which then becomes `rex`).
2. `messages = []` is a class attribute, created once and shared by every object. Create it in `__init__` with `self.messages = []`.
3. `tags: list[str] = field(default_factory=list)` (and `from dataclasses import field`).
4. `super().__init__(...)`.
5. No, it isn't a genuine is-a. Use composition: give the retriever a `self.conversation` attribute.
6. Define a `__len__(self)` method.
7. `ChatMessage(content='hi', role='user')`

</details>
