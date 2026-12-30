# 15: Inheritance and composition

**[Topic 4: Object-oriented programming](../README.md#topic-4-object-oriented-programming)** · **Sub-topic 15 of 19** · [All topics](../README.md) · [Exercises for Topic 4](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [14: Dataclasses](14_dataclasses.md) · **Next:** [16: Dunder methods](16_dunder_methods.md)

---

## Overview

Two classes often have something in common. There are two ways to share it: **inheritance** ("a `CachedModel` **is a** `Model`") and **composition** ("a `Chatbot` **has a** `Model`"). This sub-topic shows both, and why composition is usually the better choice.

**After this sub-topic you can**

- derive a class from another one and extend it with `super()`
- write code that works with any model, whatever its class
- define with an abstract class what every version must be able to do
- decide between inheritance and composition, and give a reason

**Why an AI Engineer needs it:** models change every few months. If your application knows only "something with a `generate` method", you can exchange the provider without touching the rest. And in tests, a fake model takes the place of the real one, without costs.

## 1. The idea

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
print(d.describe())   # I am Rex   (inherited from Animal, not written in Dog)
print(d.speak())      # Woof       (Dog's own version)
print(Cat("Tom").speak())   # Meow
```
- `class Dog(Animal):` means "Dog is a kind of Animal".
- Dog didn't define `__init__` or `describe`, so it uses Animal's.
- Dog defines `speak`, so its version **overrides** (replaces) Animal's.

## 2. `super()`: extending instead of replacing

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

**Where does Python find the method?** It starts at the object's own class and goes up. The first one found wins.

```mermaid
flowchart BT
    C["child class<br/>has its own speak()?<br/>then this one is used"] -->|"not found there:<br/>look in the parent"| P["parent class<br/>speak(), name"]
    P -->|"not found either"| O["object<br/>the parent of all classes"]
    O --> E["AttributeError"]
```

**How to read this diagram**

The arrows go from the bottom upwards, from the child to its parent. You call `speak()` on an object of the child class.

1. **Python starts at the child.** If the child has its own `speak()`, this one is used, and the search is over.
2. **If not, it looks in the parent class.** That's inheritance: the child can do everything that its parent can do, without you copying the code.
3. **The last stop is `object`,** the parent of all classes.
4. **If it isn't there either,** you get an `AttributeError`.

Because of step 1, a child can replace a method. But sometimes you only want to add something. `super().speak()` means: "I have my own version, but please run the one above me as well." It starts the search one level higher.

## 3. isinstance and the "is-a" test

```python
d = Dog("Rex", "Labrador")
isinstance(d, Dog)      # True
isinstance(d, Animal)   # True, a Dog IS an Animal
isinstance(d, str)      # False
```
Use inheritance only when "child **is a** parent" is genuinely true: a `Dog` is an `Animal`; an `OpenAIClient` is an `LLMClient`.

## 4. Polymorphism: same method name, different behaviour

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

```mermaid
flowchart LR
    A["your code<br/>llm.generate(prompt)"] --> B{"which object<br/>is in llm?"}
    B --> C["cloud model<br/>calls an API"]
    B --> D["local model<br/>uses the graphics card"]
    B --> E["fake model in tests<br/>returns a fixed text"]
```

**How to read this diagram**

On the left is one line of code, and on the right are three objects that could be meant by it.

1. **Your code writes `llm.generate(prompt)`.** It doesn't say which model that is.
2. **The diamond:** Python looks at which object is in `llm` at this moment.
3. **The cloud model** sends a request to a provider. **The local model** calculates on your own graphics card. **The fake model** returns a fixed text and costs nothing.

All three have a method called `generate`, but each one does something different in it. That's what **polymorphism** means.

The line on the left never changes. Only the object that you pass in does. So you don't need a long chain of `if model == "cloud"` that has to be extended for every new model.

## 5. Abstract base classes (recognise them)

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

## 6. Composition: "has-a" is often better than "is-a"

Not everything should inherit. If A **has** a B, store B as an attribute instead. This example uses `EchoClient` from above and the class `Conversation` from [13: Classes and objects](13_classes_and_objects.md):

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

**Rule of thumb:** prefer composition; use inheritance for a genuine "is-a" with a shared interface. Keep inheritance shallow (one or two levels). Deep chains like `A(B)`, `B(C)`, `C(D)` become very hard to follow.

```mermaid
flowchart LR
    subgraph I["is-a: inheritance"]
        K["EchoClient"] -->|"is an"| P["LLMClient"]
    end
    subgraph H["has-a: composition"]
        B["Chatbot"] -->|"has a"| L["client"]
        B -->|"has a"| T["conversation"]
    end
```

**How to read this diagram**

The upper box shows inheritance, and the lower one composition. The words on the arrows are what matters.

1. **Is-a:** `EchoClient` is an `LLMClient`. It can be used everywhere where an `LLMClient` is expected. So it inherits.
2. **Has-a:** the `Chatbot` has a client and has a conversation. It stores both as attributes and uses them, but it isn't one of them.

Say the sentence aloud. "A chatbot **is an** LLM client" sounds wrong, "a chatbot **has an** LLM client" sounds right. So it's composition.

**Why it matters:** with composition, you can exchange a part. You give the chatbot a different client when you create it. If it inherited from a certain client, it would be tied to it for ever.

## Worked example: a tiny chatbot with a token budget

Everything from the last three sub-topics working together.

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

## How an AI Engineer uses this

Suppose you want to add a cache, a retry and a log to any model. With inheritance, you'd need `CachedModel`, `RetryModel`, `CachedRetryModel` and so on: a class for each combination. With composition, each addition is one small class that wraps **any** model:

```python
class FakeModel:
    def __init__(self):
        self.calls = 0

    def generate(self, prompt):
        self.calls += 1
        return f"answer to {prompt!r}"

class WithCache:
    def __init__(self, model):
        self.model = model
        self.answers = {}

    def generate(self, prompt):
        if prompt not in self.answers:
            self.answers[prompt] = self.model.generate(prompt)
        return self.answers[prompt]

class WithLog:
    def __init__(self, model):
        self.model = model
        self.lines = []

    def generate(self, prompt):
        answer = self.model.generate(prompt)
        self.lines.append(f"{len(prompt)} characters in, {len(answer)} out")
        return answer

real = FakeModel()
model = WithLog(WithCache(real))
model.generate("What is RAG?")
model.generate("What is RAG?")
print(real.calls)          # 1
print(len(model.lines))    # 2
```

```mermaid
flowchart LR
    A["Your application"] -->|"generate"| L["WithLog"]
    L -->|"generate"| C["WithCache"]
    C -->|"generate, only if new"| M["the real model"]
```

**How to read this diagram**

Read it from left to right. Your application calls `generate`, and the call passes through several layers.

1. **`WithLog`** writes down that a request came in and how long it took. Then it calls `generate` on the next layer.
2. **`WithCache`** checks whether the same question has been asked before. If so, it returns the stored answer, and the way ends here. If not, it passes the question on.
3. **The real model** is only called when the answer is new. That's the only place that costs money.

All three have the same method, so they can be combined in any order. Each layer **has** the next one inside it, which is composition. The application doesn't know how many layers there are. Libraries for AI applications are built in the same way.

## Common mistakes

- Writing `__init__` in a subclass and forgetting `super().__init__(...)`.
- Using inheritance where composition fits ("a Chatbot is an LLMClient" is false).
- Building several levels of inheritance. After the third level, nobody knows any more where a method comes from.
- Checking the type with `if isinstance(model, OpenAIModel)` in many places. Give all the models the same method instead.
- Changing the arguments of a method in a subclass. Then the subclass can't be used in place of the parent any more.

## Interview questions with answers

**Question 1: Inheritance or composition?**

**Answer:** Inheritance expresses "is a", composition expresses "has a". I use inheritance if several classes really share the same interface, for example different model clients with `generate`. In all other cases, I put one object into another.

**Why it matters:** With inheritance, the child depends on the inner workings of the parent. A change at the top can break all the classes below. With composition, you can exchange a part without touching the rest.

**Follow-up:** Your chatbot has to support two kinds of memory. How do you build it?

**Answer:** The chatbot gets a memory object from outside, with methods such as `add` and `load`. One version keeps the messages in memory, the other in a database. The chatbot stays the same.

---

**Question 2: What's polymorphism? Give an example from an AI application.**

**Answer:** Different classes have a method with the same name, and the calling code doesn't need to know which class it has. An evaluation calls `model.generate(question)` for every model in a list, no matter which provider is behind it.

**Why it matters:** New variants can be added without changing the existing code.

**Real example:** To compare three providers, there are three classes with `generate`. The evaluation loop stays the same, and the fourth provider is only one more class.

**Follow-up:** Do the classes need a common parent for that? **Answer:** Not in Python. It's enough that the method exists. This is called duck typing. An abstract class or a Protocol only makes the expectation visible and checkable.

---

**Question 3: What's an abstract base class for?**

**Answer:** It defines which methods a subclass must have. If one is missing, Python refuses to create the object.

**Why it matters:** The mistake is noticed when the program starts, and not when the method is called for the first time, perhaps weeks later.

**Real example:** `BaseRetriever` requires `search(query, k)`. A colleague writes a new one and calls the method `find`. Creating the object fails immediately with a message that names `search`.

**Follow-up:** What's the alternative? **Answer:** `typing.Protocol`. The classes then don't have to inherit from anything, and mypy checks whether they fit. More in [Type hints](../../03_professional_python/topic_01_advanced_python/04_type_hints.md).

### More questions, short answers

1. **What does `super()` do?** Gives access to the parent class's methods, mainly to call its `__init__`.
2. **Inheritance vs composition?** Is-a vs has-a. Prefer composition; inherit for a real shared interface.

## Quick revision

| Question | Inheritance | Composition |
|---|---|---|
| Sentence | "is a" | "has a" |
| Code | `class B(A):` | `self.model = model` |
| Change at runtime | no | yes, pass in another object |
| Combine several | complicated | simple, layer by layer |
| Use it for | Real special cases, base classes of frameworks | Almost everything else |

## Quick self-check

1. You write `__init__` in a subclass. What must you usually call first?
2. Is "a `Retriever` is a `Conversation`" a good reason to inherit? What should you do instead if a retriever needs a conversation?
3. What happens if you create an object of an abstract class?
4. How do you test a chatbot without a real model?

<details>
<summary>Answers</summary>

1. `super().__init__(...)`.
2. No, it isn't a genuine is-a. Use composition: give the retriever a `self.conversation` attribute.
3. A `TypeError` that names the missing methods.
4. Give it a fake model with the same `generate` method.

</details>

## Resources

- [Inheritance](https://docs.python.org/3/tutorial/classes.html#inheritance): the official tutorial
- [abc: abstract base classes](https://docs.python.org/3/library/abc.html): the reference
- [super](https://docs.python.org/3/builtins/functions.html#super): how it finds the parent

---

**Practise:** [the exercises for Topic 4](exercises/tasks.md) cover all the sub-topics of Object-oriented programming.

**Previous:** [14: Dataclasses](14_dataclasses.md) · **Next:** [16: Dunder methods](16_dunder_methods.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2001_python_basics/topic_04_oop/15_inheritance_and_composition.md)*
