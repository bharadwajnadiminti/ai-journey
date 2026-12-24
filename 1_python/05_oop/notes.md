# Lesson 5: Object-oriented programming (classes, dataclasses, inheritance)

**Exercises:** `ex1.py` to `ex4.py`, `bonus.py` in this folder.

**How to study this one:** three sittings.
- Sitting 1: quiz, Part A (classes and objects), then `ex1.py` and `ex2.py`.
- Sitting 2: Part B (dataclasses), Part C (inheritance), then `ex3.py` and `ex4.py`.
- Sitting 3: Part D (dunder methods), the worked example, then `bonus.py`.

Type every example yourself and run it. Change things and see what breaks. OOP only clicks when you play with it.

---

## Quiz on Lessons 1–4 (answer before reading on)

1. What's wrong with `def add(item, items=[])`, and how do you fix it? (Yes, again. It matters even more in this lesson.)
2. What's the difference between `json.load` and `json.loads`?
3. What does `[x if x > 0 else 0 for x in [-1, 2, -3]]` produce?

---

## The big picture

You already know functions, and you know dicts. An AI application, however, consists of things that have **both**: data and abilities. A chat has messages and can add new ones. A model client has settings and can send a request. A class keeps the two together.

```mermaid
classDiagram
    class BaseLLM {
        name
        generate(prompt)*
    }
    class LargeModel {
        generate(prompt)
    }
    class FakeModel {
        generate(prompt)
    }
    class Chatbot {
        llm
        history
        ask(question)
    }
    BaseLLM <|-- LargeModel : is a
    BaseLLM <|-- FakeModel : is a
    Chatbot o-- BaseLLM : has a
```

Read the diagram like this: `LargeModel` and `FakeModel` **are** both language models, so they inherit from `BaseLLM`. The `Chatbot` isn't a model, but it **has** one. It doesn't care which one it is. In the tests, you give it the fake one, and in operation the real one. When you've finished this lesson, you'll be able to build all of it.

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

- A **class** is a **blueprint**. It describes what something has and what it can do.
- An **object** (also called an **instance**) is one actual thing built from that blueprint.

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

# Part D: Dunder methods

## D1. What they are

You've been using them since Part A. `__init__`, `__str__`, `__repr__` and `__post_init__` all have two underscores at the front and two at the end. "Dunder" is short for **d**ouble **under**score. They're also called **special methods** or **magic methods**, but there's no magic in them.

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

And here's what matters to you: if **your own** class has a method with this name, the normal syntax works with your objects as well. You never call dunder methods directly. You write them, and Python calls them.

You see this everywhere in AI libraries. In PyTorch, you write `dataset[5]` and `model(x)`. In LangChain, you connect steps with `prompt | model`. All three are dunder methods, and at the end of this part, you'll have built each of them yourself.

## D2. Behaving like a collection: `__len__`, `__getitem__`, `__contains__`, `__iter__`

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

## D3. Calling an object like a function: `__call__`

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

## D4. When are two objects equal? `__eq__` and `__hash__`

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

**`__hash__`** gives the number that sets and dicts use to find the storage place (Lesson 2, Part C). The rule is: **objects that are equal must have the same hash.** That's why both methods use the same fields.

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

## D5. Comparing and sorting: `__lt__`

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

## D6. Calculating with objects: `__add__` and its relatives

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

## D7. `with` for your own objects: `__enter__` and `__exit__`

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

`__enter__` runs at the start of the block. `__exit__` runs at the end, **even if there was an error**. Files, database connections and HTTP clients work this way. If `__exit__` returns `True`, the error is swallowed. You almost never want that. Lesson 6 has more about it, and a shorter way to write it.

## D8. Access to attributes: `__getattr__`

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

## D9. How an object is created: `__new__` and `__init__`

```mermaid
flowchart LR
    C["Chat()"] --> N["__new__<br/>creates the empty object"] --> I["__init__<br/>fills it with values"] --> O["finished object"]
```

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

## D10. Overview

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
| `await x`, `async with x` | `__await__`, `__aenter__`, `__aexit__` | Async, Lesson 8 |

**Three rules for your own classes:**

1. Always write a `__repr__`. When you're debugging, `Hit('it.pdf', 0.9)` helps you, and `<Hit object at 0x7f3a>` doesn't.
2. Only add the others if they do what everybody expects. `chat1 + chat2` is understandable. `chat - 5` isn't, so a method with a proper name is better.
3. Never invent your own names with double underscores at both ends. They belong to Python.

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

## Interview questions with full answers

**Question 1: Inheritance or composition?**

**Answer:** Inheritance expresses "is a", composition expresses "has a". I use inheritance if several classes really share the same interface, for example different model clients with `generate`. In all other cases, I put one object into another.

**Why it matters:** With inheritance, the child depends on the inner workings of the parent. A change at the top can break all the classes below. With composition, you can exchange a part without touching the rest.

**Follow-up:** Your chatbot has to support two kinds of memory. How do you build it?

**Answer:** The chatbot gets a memory object from outside, with methods such as `add` and `load`. One version keeps the messages in memory, the other in a database. The chatbot stays the same.

---

**Question 2: What's the difference between a class attribute and an instance attribute?**

**Answer:** A class attribute exists once and is shared by all objects. An instance attribute is created in `__init__` with `self.` and belongs to one object.

**Why it matters:** If a list is a class attribute, all objects write to the same list. In a chatbot, users would then see each other's messages.

**Follow-up:** What happens with `self.count += 1` if `count` is a class attribute?

**Answer:** Python reads the value from the class and then writes the result to the object. From then on, the object has its own `count`, and the one in the class stays the same.

---

**Question 3: What's the difference between `__str__` and `__repr__`?**

**Answer:** `__str__` is for users and should be easy to read. `__repr__` is for developers and should be unambiguous, ideally like the code that would create the object. `print` uses `__str__` and falls back on `__repr__`. In a list, `__repr__` is always used.

**Why it matters:** In a log, `Hit('it.pdf', 0.9)` tells you everything. `<Hit object at 0x7f3a>` tells you nothing.

**Follow-up:** If you can only write one of them?

**Answer:** `__repr__`, because it also takes over the job of `__str__`.

---

**Question 4: Why do you have to write `__hash__` when you write `__eq__`?**

**Answer:** Sets and dicts first look for the storage place by using the hash and then compare with `__eq__`. Equal objects must therefore have the same hash. If a class defines only `__eq__`, Python sets `__hash__` to `None`, and the object can't be put into a set.

**Why it matters:** When duplicates are removed from search results with a set, this is what decides whether two passages count as the same.

**Follow-up:** What's the simplest way to get both right?

**Answer:** `@dataclass(frozen=True)`. It creates both from the same fields and prevents them from being changed later.

---

## More interview questions, short answers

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
11. **How do you make an object callable?** With `__call__`. In PyTorch, `model(x)` works this way.
12. **Which method makes `for x in obj` work?** `__iter__`. If it's missing, Python tries `__getitem__` with 0, 1, 2 and so on.
13. **`__new__` or `__init__`?** The first creates the object, the second fills it.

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

**Previous:** [Lesson 4](../04_comprehensions_errors_files/notes.md) · **Next:** [Lesson 6](../06_decorators_generators/notes.md)
