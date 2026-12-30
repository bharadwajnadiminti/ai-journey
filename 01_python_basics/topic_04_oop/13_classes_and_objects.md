# 13: Classes and objects

**[Topic 4: Object-oriented programming](../README.md#topic-4-object-oriented-programming)** · **Sub-topic 13 of 19** · [All topics](../README.md) · [Exercises for Topic 4](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [12: JSON and JSONL](../topic_03_data_and_errors/12_json_and_jsonl.md) · **Next:** [14: Dataclasses](14_dataclasses.md)

---

## Overview

A class bundles data with the functions that work on it. Instead of passing a dict with a chat history from function to function, you have a `Conversation` that knows its messages and can add new ones.

**After this sub-topic you can**

- write a class with `__init__`, attributes and methods
- explain what `self` is
- avoid the trap in which all objects share one list
- check values when an object is created, and use properties

**Why an AI Engineer needs it:** every library that you'll use consists of classes. `client = OpenAI()`, `agent = Agent(...)`, `retriever = Retriever(...)`: in each case, you create an object that remembers its settings and offers methods. If you understand classes, you can read these libraries instead of only copying from them.

## Warm-up quiz (answer before reading on)

1. What's wrong with `def add(item, items=[])`, and how do you fix it? (Yes, again. It matters even more with classes.)
2. What's the difference between `json.load` and `json.loads`?
3. What does `[x if x > 0 else 0 for x in [-1, 2, -3]]` produce?

<details>
<summary>Answers</summary>

1. The list is created only once, so all calls share it. Use `items=None` and create the list inside. In classes, you'll meet the same trap in a new form.
2. `json.load` reads from a file, `json.loads` from a text (the `s` stands for string).
3. `[0, 2, 0]`. The `if`/`else` is at the front, so every element stays, and only its value is chosen.

</details>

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

**How to read this diagram**

Each box is a class. In the upper part is what it stores, and in the lower part is what it can do. There are two kinds of connections.

1. **"is a" (the triangle):** `LargeModel` and `FakeModel` both are language models. They inherit from `BaseLLM`, and each writes its own version of `generate`. The star after `generate(prompt)` in `BaseLLM` means that this class only demands the method and doesn't contain it.
2. **"has a" (the diamond shape):** the `Chatbot` isn't a model, but it has one, stored in `llm`. It also has a `history` with the previous messages.

The chatbot only knows that its `llm` has a method called `generate`. It doesn't care which one it is. In your tests, you give it the `FakeModel`, which costs nothing. In operation, you give it the real one. The code of the chatbot stays the same.

## 1. The problem classes solve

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

## 2. Class vs object: the blueprint analogy

- A **class** is a **blueprint**. It describes what something has and what it can do.
- An **object** (also called an **instance**) is one actual thing built from that blueprint.

One `House` blueprint gives you many actual houses, each with its own address and paint colour.
One `Conversation` class gives you many conversation objects, each with its own messages.

You've used objects all along without knowing it:
```python
name = "rag"          # name is an object of class str
name.upper()          # upper is a method defined in the str class
type(name)            # <class 'str'>

scores = [0.9, 0.7]   # an object of class list
scores.append(0.8)    # append is a method of list
```
Now you'll write your own classes.

**One class describes what every conversation has. Each object has its own values:**

```text
     the class                              the objects

+----------------------+          +---------------------------+
| class Conversation   |          | chat_asha                 |
|                      |  ------> |   messages: ["Hi"]        |
|   messages           |          |   model:    "small"       |
|   model              |          +---------------------------+
|                      |
|   add(text)          |          +---------------------------+
|   last()             |          | chat_ravi                 |
|                      |  ------> |   messages: []            |
+----------------------+          |   model:    "large"       |
                                  +---------------------------+
   one description                 two objects, each with its own values
```

**How to read this diagram**

On the left is the class, on the right are two objects that were created from it.

1. **The class `Conversation`** is only a description. It says: every conversation has `messages` and a `model`, and it can do `add` and `last`. No text is stored in it.
2. **`chat_asha`** is one object. It has its own list with "Hi" in it, and it uses the small model.
3. **`chat_ravi`** is a second object. Its list is empty, and it uses the large model.

If Asha writes another message, only the upper box on the right changes. Ravi's list stays empty. That's what a chatbot with thousands of users needs: the code exists once, and the data exists once for each user.

## 3. Your first class

```python
class Dog:
    pass

rex = Dog()        # create an object (an instance) of Dog
print(type(rex))   # <class '__main__.Dog'>
```
- `class Dog:` starts the blueprint. Class names use **CapitalizedWords** (`ChatMessage`, `TokenBudget`), unlike functions and variables (`snake_case`).
- `pass` means "nothing here yet".
- `Dog()` with brackets **creates** a new object. Each call makes a separate one.

## 4. `__init__` and `self`: the two things that confuse everyone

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

**What happens step by step with `rex = Dog("Rex", 3)`:**

```mermaid
flowchart LR
    A["Dog('Rex', 3)"] --> B["Python creates<br/>an empty object"]
    B --> C["__init__ gets it as self<br/>self.name = 'Rex'<br/>self.age = 3"]
    C --> D["the finished object<br/>gets the name rex"]
```

**How to read this diagram**

Follow the arrows from left to right. All of this happens in the single line `rex = Dog('Rex', 3)`.

1. **You call the class** with two values.
2. **Python creates an empty object.** It belongs to the class `Dog`, but it has no name and no age yet.
3. **Python calls `__init__`** and passes this empty object in as `self`. The two lines `self.name = 'Rex'` and `self.age = 3` write the values into it.
4. **The finished object comes back**, and the variable `rex` now points to it.

So `self` isn't magic. It's the name that the object has inside its own methods. Outside, the same object is called `rex`.

### Attributes
`self.name` and `self.age` are called **attributes**: variables that belong to an object. Read them with a dot: `rex.name`. You can also change them:
```python
rex.age = 4
print(rex.age)   # 4
```

## 5. Methods: functions that belong to a class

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

**`self` is whatever stands in front of the dot:**

```text
rex.have_birthday()     is the same as     Dog.have_birthday(rex)
 |                                                            |
 +------------------------ self = rex ------------------------+

rex:    age 3 -> 4       changed
bella:  age 5            not touched
```

**How to read this diagram**

The first line shows two ways of writing the same call. The line below connects the object `rex` with the parameter `self`.

1. You write `rex.have_birthday()`.
2. Python turns this into `Dog.have_birthday(rex)`. The object in front of the dot becomes the first argument.
3. Inside the method, this argument is called `self`. So `self.age += 1` changes the age of `rex`.

The last two lines show the effect: Rex goes from 3 to 4, and Bella stays at 5, because she wasn't in front of the dot.

**The usual mistake:** if you forget `self` in `def have_birthday():`, you get the error "takes 0 positional arguments but 1 was given". The 1 is `rex`, which Python passed in for you.

## 6. A real example: Conversation as a class

Let's rebuild the dict-based conversation from the beginning of this page.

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

## 7. Printing objects: `__str__` and `__repr__`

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

If you only write one, write `__repr__`. (Dataclasses, in [14: Dataclasses](14_dataclasses.md), write it for you.)

## 8. Class attributes vs instance attributes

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
Lists, dicts and sets that each object should own **must** be created inside `__init__` with `self.messages = []`. It's the class version of the `items=[]` default-argument bug from [06: Functions and arguments](../topic_02_functions_and_modules/06_functions_and_arguments.md).

```text
messages = [] in the class                self.messages = [] in __init__

c1     ---+                               c1     ---> ["hi"]
          +---> ["hi", "bye"]
c2     ---+                               c2     ---> ["bye"]

one list for all: private data            each object has its own
of one user appears with another one
```

**How to read this diagram**

The left half shows the mistake, and the right half the correct version. In both, there are two objects, `c1` and `c2`.

1. **On the left**, `messages = []` stands directly in the class. This line runs only once, so there's only one list. Both arrows lead to it. `c1` adds "hi", `c2` adds "bye", and both see both messages.
2. **On the right**, `self.messages = []` stands in `__init__`. This runs again for every new object, so each one gets its own list.

In a chatbot, the left version means that a user sees messages from a stranger. In a test with only one user, you wouldn't notice anything. The mistake only shows when the second user arrives.

**Remember:** values that belong to one object are always set with `self.` in `__init__`.

## 9. Validating in `__init__`

An object should never be built in a broken state. So check the inputs when it's created. The example is a small chunker. It cuts a long text into overlapping pieces, as you need them for a search over documents:

```python
class Chunker:
    def __init__(self, size, overlap=0):
        if size <= 0:
            raise ValueError("size must be positive")
        if not 0 <= overlap < size:
            raise ValueError(f"overlap must be between 0 and {size - 1}, not {overlap}")
        self.size = size
        self.overlap = overlap

    def split(self, text):
        if not text.strip():
            raise ValueError("text must not be empty")
        step = self.size - self.overlap
        return [text[i:i + self.size] for i in range(0, len(text), step)]

chunker = Chunker(size=20, overlap=5)
print(chunker.split("Employees get 24 days of paid leave per year."))
# ['Employees get 24 day', '4 days of paid leave', 'leave per year.']
Chunker(size=20, overlap=20)   # ValueError: overlap must be between 0 and 19, not 20
```

What would happen without the check? An overlap of 20 gives a step of 0, and `split` crashes later with `range() arg 3 must not be zero`. This message says nothing about the overlap, and it appears far away from the line with the mistake. With the check, the error appears exactly where the wrong value came in.

Methods can check their arguments in the same way. `split` refuses an empty text before it does anything. This order matters most in methods that change the object: **check first, change afterwards**. If the check fails, the object is still exactly as it was.

This is the "fail fast" idea from [10: Exceptions](../topic_03_data_and_errors/10_exceptions.md), applied to objects.

## 10. "Private" attributes and properties

Python has no truly private attributes. Instead there's a convention: a name starting with **one underscore** means "internal, please don't touch from outside".

```python
class LatencyLog:
    def __init__(self):
        self._seconds = []           # internal: change it only through add()

    def add(self, seconds):
        self._seconds.append(seconds)

    @property
    def average(self):
        if not self._seconds:
            return 0.0
        return sum(self._seconds) / len(self._seconds)

log = LatencyLog()
log.add(1.2)
log.add(1.8)
print(log.average)    # 1.5, no brackets!
```
`@property` turns a method into something you read like an attribute. Use it for values that are **calculated** from other attributes, so they can never get out of sync. (The `@` syntax is a "decorator", covered properly in [Decorators](../../03_professional_python/topic_01_advanced_python/02_decorators.md). For now, treat `@property` as "read this like a value".)

## 11. Where classes show up in AI work

You'll use classes from libraries constantly, and write your own:
```python
client = OpenAI()                                  # an object of class OpenAI
response = client.chat.completions.create(...)     # calling a method
response.choices[0].message.content                # reading attributes
```
Your own code will have classes like `Conversation`, `Retriever`, `EvalRunner`, `Agent`, `Tool`. FastAPI request/response models and Pydantic models ([Pydantic](../../03_professional_python/topic_03_testing_and_design/09_pydantic.md)) are classes too.

## How an AI Engineer uses this

A client for a model is the most typical class in an AI project. It remembers its settings and counts what was used:

```python
class ModelClient:
    """Calls a model and keeps track of the tokens used."""

    def __init__(self, model: str, price_per_million: float):
        if price_per_million < 0:
            raise ValueError("price can't be negative")
        self.model = model
        self.price_per_million = price_per_million
        self.tokens_used = 0

    def generate(self, prompt: str) -> str:
        reply = f"answer to: {prompt}"             # here, the real call would happen
        self.tokens_used += (len(prompt) + len(reply)) // 4
        return reply

    @property
    def cost(self) -> float:
        return self.tokens_used * self.price_per_million / 1_000_000

    def __repr__(self) -> str:
        return f"ModelClient({self.model!r}, tokens_used={self.tokens_used})"

client = ModelClient("small", price_per_million=2.0)
client.generate("What is RAG?")
client.generate("What is LoRA?")
print(client)                        # ModelClient('small', tokens_used=17)
print(f"${client.cost:.6f}")         # $0.000034
```

The settings are given once, in the constructor. After that, every call only needs the prompt. And because `cost` is calculated from `tokens_used` each time, the two can never contradict each other.

## Common mistakes

- Forgetting `self` as the first parameter of a method. You get `TypeError: ... takes 1 positional argument but 2 were given`.
- Forgetting `self.` inside a method (`name` instead of `self.name`). You get a `NameError`.
- Creating lists/dicts as **class** attributes instead of in `__init__`. They're then shared between all objects.
- Calling a method without brackets: `rex.bark` gives the method itself, `rex.bark()` calls it. (The opposite with `@property`: no brackets.)
- Building a class when a simple function would do. Not everything needs to be a class.

## Interview questions with answers

**Question 1: What's the difference between a class attribute and an instance attribute?**

**Answer:** A class attribute exists once and is shared by all objects. An instance attribute is created in `__init__` with `self.` and belongs to one object.

**Why it matters:** If a list is a class attribute, all objects write to the same list. In a chatbot, users would then see each other's messages.

**Follow-up:** What happens with `self.count += 1` if `count` is a class attribute?

**Answer:** Python reads the value from the class and then writes the result to the object. From then on, the object has its own `count`, and the one in the class stays the same.

---

**Question 2: What's the difference between `__str__` and `__repr__`?**

**Answer:** `__str__` is for users and should be easy to read. `__repr__` is for developers and should be unambiguous, ideally like the code that would create the object. `print` uses `__str__` and falls back on `__repr__`. In a list, `__repr__` is always used.

**Why it matters:** In a log, `Hit('it.pdf', 0.9)` tells you everything. `<Hit object at 0x7f3a>` tells you nothing.

**Follow-up:** If you can only write one of them?

**Answer:** `__repr__`, because it also takes over the job of `__str__`.

---

**Question 3: What is `self`?**

**Answer:** The object on which the method was called. `client.generate("Hi")` is the same as `ModelClient.generate(client, "Hi")`. Python passes the object as the first argument automatically.

**Why it matters:** It explains the most common error message for beginners: `takes 1 positional argument but 2 were given`. The second one is the object that Python passes without you seeing it.

**Real example:** Somebody writes `def generate(prompt)` in a class. The call `client.generate("Hi")` fails, because Python passes two arguments: the object and the text.

**Follow-up:** Does it have to be called `self`? **Answer:** No, it's only a convention. But everybody follows it, so you should too.

---

**Question 4: When do you write a class, and when are functions enough?**

**Answer:** A class when data and functions belong together and the data lives for some time, such as a connection or a chat history. A function when something goes in and something comes out.

**Why it matters:** A class with only `__init__` and one method is usually a function in disguise.

**Real example:** `estimate_tokens(text)` stays a function. A budget that remembers for each user what has been used becomes a class.

**Follow-up:** How do you recognise a missing class? **Answer:** Several functions always pass the same three or four values to each other.

### More questions, short answers

1. **What's the difference between a class and an object?** Blueprint vs a thing built from it.
2. **What is `self`?** The instance the method is being called on; Python passes it automatically.
3. **What does `__init__` do? Is it a constructor?** It initialises a newly created object. (Technically `__new__` creates it and `__init__` sets it up, but "constructor" is fine in conversation.)
4. **Class attribute vs instance attribute?** Shared by all instances vs one per instance.
5. **What are the four pillars of OOP?** Encapsulation (bundle data + behaviour, hide internals), abstraction (expose a simple interface), inheritance (reuse via is-a), polymorphism (same interface, different behaviour).

## Quick revision

| Word | Meaning |
|---|---|
| Class | The description: which data and which methods |
| Object, instance | One concrete thing made from it, with its own values |
| `__init__` | Runs when an object is created and sets the attributes |
| `self` | The object itself |
| Class attribute | One value, shared by all the objects |
| `@property` | A calculated value that's read like an attribute |
| `_name` | "Please don't touch this from outside" |

```mermaid
flowchart LR
    C["class<br/>blueprint"] -->|"calling it"| I["__init__(self, ...)<br/>stores and checks the start values"]
    I --> O["object<br/>has its own attributes"]
    O -->|"object.method()"| M["method(self, ...)<br/>reads and changes them"]
    M --> O
    O -->|"print(object)"| S["__str__(self)<br/>text for people"]
```

**How to read this diagram**

This picture is a summary of the whole sub-topic. Read it from left to right.

1. **The class** is the blueprint. You call it like a function.
2. **`__init__`** runs automatically. It checks and stores the start values.
3. **The object** is the result, with its own attributes.
4. **The loop between object and method** is the normal life of an object: you call a method, it reads or changes the attributes, and the object remembers the result until the next call.
5. **`__str__`** runs when you print the object, and returns a text that people can read.

If you can explain each of these five boxes in your own words, you've understood this sub-topic.

## Quick self-check

1. In `rex = Dog("Rex", 3)`, what is `self` inside `__init__`?
2. Why does `c2.messages` show `c1`'s message in the `BadConversation` example?
3. What's printed: `print(ChatMessage("hi"))` for a `@dataclass` with `content: str` and `role: str = "user"`? (A look ahead at the next sub-topic.)

<details>
<summary>Answers</summary>

1. The new Dog object being created (which then becomes `rex`).
2. `messages = []` is a class attribute, created once and shared by every object. Create it in `__init__` with `self.messages = []`.
3. `ChatMessage(content='hi', role='user')`

</details>

## Resources

- [Classes](https://docs.python.org/3/tutorial/classes.html): the official tutorial
- [property](https://docs.python.org/3/builtins/functions.html#property): calculated attributes
- [Python Tutor](https://pythontutor.com/): watch how objects are created, step by step

---

**Practise:** [the exercises for Topic 4](exercises/tasks.md) cover all the sub-topics of Object-oriented programming.

**Previous:** [12: JSON and JSONL](../topic_03_data_and_errors/12_json_and_jsonl.md) · **Next:** [14: Dataclasses](14_dataclasses.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2001_python_basics/topic_04_oop/13_classes_and_objects.md)*
