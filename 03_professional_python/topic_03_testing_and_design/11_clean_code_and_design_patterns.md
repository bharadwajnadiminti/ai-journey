# 11: Clean code and design patterns

**[Topic 3: Testing, validation and design](../README.md#topic-3-testing-validation-and-design)** · **Sub-topic 11 of 18** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [10: HTTP with httpx](10_http_with_httpx.md) · **Next:** [12: async and await](../topic_04_performance_and_data/12_async.md)

---

## Overview

Code is written once and read many times. This sub-topic is about code that others understand quickly and that can be changed without fear: a clear structure, simple functions, and a handful of patterns with a name.

**After this sub-topic you can**

- divide a project into files and folders in a sensible way
- recognise and improve code that's hard to read
- use strategy, factory and adapter in an AI application
- let ruff do the boring part

**Why an AI Engineer needs it:** many companies give you a task to take home as part of the interview. It's then not only judged whether it works, but also how it's built. And in daily work, model providers change so often that a clean separation pays off within months.

## Warm-up quiz (answer before reading on)

1. What's composition?
2. Why do you pass the model into a class from outside, instead of creating it inside?
3. What does the GIL prevent?

<details>
<summary>Answers</summary>

1. One object contains another one and uses it ("has a").
2. So that you can exchange it, above all for a fake one in tests.
3. That several threads of a process run Python code at the same time.

</details>

## The big picture

A program is written once and read many times: by colleagues, by reviewers, and by you in half a year. This sub-topic is about making that easy. In interviews for people with some years of experience, there's often a task to take home, and then it's not only judged whether it works but also how it's built.

```mermaid
flowchart LR
    S["Structure<br/>where is what?"] --> C["Clean code<br/>what does it do?"]
    C --> P["Patterns<br/>how can I exchange<br/>or extend something?"]
    P --> D["Debugging<br/>why doesn't it work?"]
```

**How to read this diagram**

These are the four questions that you ask about a growing project. Read them from left to right, because each one builds on the previous one.

1. **Structure: where is what?** If you have to search for the prompt for ten minutes, nothing else helps.
2. **Clean code: what does it do?** Good names and short functions let you understand a place without running it.
3. **Patterns: how can I exchange or extend something?** For example, use another model without changing the whole project.
4. **Debugging: why doesn't it work?** If the first three are right, you find the place quickly.

Many people begin with step 3 because patterns sound clever. In a project without structure, they only make things more complicated. So keep the order.

## 1. From one file to a project

Everybody starts with one file, `app.py`. That's fine. It becomes a problem when it has 1,500 lines and contains the settings, the prompts, the database, the calls to the model and the website all at once. If you want to change the prompt, you scroll past everything else, and two people can hardly work on it at the same time.

A layout that's used by many teams:

```text
hr-assistant/
├── pyproject.toml          name, version, libraries, settings of the tools
├── uv.lock                 exact versions
├── README.md               what is it, how do I start it?
├── .env.example            which variables are needed, without real values
├── .gitignore
├── src/
│   └── hr_assistant/
│       ├── __init__.py
│       ├── settings.py     reads environment variables (Pydantic)
│       ├── prompts.py      only texts and their assembly
│       ├── retrieval.py    search in the documents
│       ├── llm.py          calls to the model
│       ├── service.py      the actual logic: question in, answer out
│       └── api.py          the outer layer: website or command line
├── tests/
│   ├── test_prompts.py
│   └── test_service.py
└── evals/
    └── questions.jsonl     test questions for the quality of the answers
```

Why the folder `src`? Without it, Python would find your package merely because you happen to be in the project folder. With `src`, it only works if the package is really installed. So you notice mistakes on your computer and not on the server. `uv init` creates this layout for you.

## 2. Who may know whom?

More important than the names of the files is the direction in which they use each other:

```mermaid
flowchart TD
    A["api.py<br/>outer layer"] --> S["service.py<br/>your logic"]
    S --> R["retrieval.py"]
    S --> L["llm.py"]
    S --> P["prompts.py"]
    R --> DB["OpenSearch, pgvector"]
    L --> M["Bedrock, other providers"]
```

**How to read this diagram**

Each arrow means "knows and uses". Read it from top to bottom.

1. **`api.py` at the top** is the outer layer. It accepts a question and calls `service.py`.
2. **`service.py`** contains your actual logic: search first, then build the prompt, then ask the model. For each of these steps, it uses one file below it.
3. **`retrieval.py` and `llm.py`** talk to the outside world, that is, to the database and to the model provider.
4. **`prompts.py`** only contains texts and doesn't need anybody.

The arrows only ever point downwards. If you ever feel like importing something from `api.py` in `prompts.py`, something is in the wrong place. Python would also complain about a circular import sooner or later.

The arrows only point **downwards**. `service.py` doesn't know whether the question came from a website or from the terminal. `prompts.py` knows nothing about a database. This gives you three advantages: you can test the logic without a web server, you can add a second way in without changing the logic, and there are no circular imports.

A sign that something is wrong: `service.py` suddenly returns an HTTP status code. That belongs in the outer layer.

## 3. pyproject.toml: the identity card of a project

```toml
[project]
name = "hr-assistant"
version = "0.1.0"
requires-python = ">=3.13"
dependencies = ["httpx>=0.28", "pydantic>=2.10"]

[project.scripts]
hr-assistant = "hr_assistant.cli:main"

[dependency-groups]
dev = ["pytest>=8", "ruff>=0.9"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.ruff]
line-length = 100
```

- `[project]` says what the project is called and what it needs.
- `[project.scripts]` creates a command. After the installation, you can type `hr-assistant` in the terminal, and the function `main` in `cli.py` runs.
- `[dependency-groups]` contains what's only needed for development.
- `[build-system]` says which tool turns the project into an installable package. This package is a file ending in `.whl` (a **wheel**), and `uv build` creates it.

When do you need a package? If two applications in your company use the same code, for example for access to the model. Then you don't copy it but install it in both.

## 4. Before and after

This function works. Read it and try to say what it does:

```python
def proc(d, f=True):
    r = []
    for x in d:
        if x["s"] > 0.7:
            if f:
                if len(x["t"]) > 0:
                    r.append(x["t"].strip()[:500])
            else:
                r.append(x["t"])
    return r

print(proc([{"s": 0.9, "t": " Leave: 24 days "}, {"s": 0.2, "t": "VPN"}]))   # ['Leave: 24 days']
```

Now the same thing, written for people:

```python
from dataclasses import dataclass

MIN_SCORE = 0.7
MAX_CHARS = 500

@dataclass(frozen=True)
class Hit:
    text: str
    score: float

def select_context(hits: list[Hit]) -> list[str]:
    """Return the trimmed texts of all sufficiently similar hits."""
    texts = [hit.text.strip() for hit in hits if hit.score > MIN_SCORE]
    return [text[:MAX_CHARS] for text in texts if text]

print(select_context([Hit(" Leave: 24 days ", 0.9), Hit("VPN", 0.2)]))    # ['Leave: 24 days']
```

What has changed?

- The **name** says what it does, and the type hints say what goes in and comes out.
- The numbers have **names**. You know what 0.7 means, and you change it in one place.
- The unclear switch `f=True` is gone. A yes/no parameter often means that there are really two functions in one.
- There's a proper type instead of a dict with one-letter keys. If you mistype a field, the editor tells you.

## 5. The rules that bring the most

**One function, one job.** If you need the word "and" to describe it, split it.

**Separate calculating from talking to the outside.** Building the prompt is calculation: the same input always gives the same output, so it's easy to test. Calling the model is contact with the outside. Keep the two apart:

```python
def build_messages(question: str, context: list[str]) -> list[dict]:
    """Pure calculation: easy to test."""
    joined = "\n---\n".join(context)
    return [
        {"role": "system", "content": f"Answer only from this context:\n{joined}"},
        {"role": "user", "content": question.strip()},
    ]

def answer(question: str, search, llm) -> str:
    """Connects the parts. search and llm come from outside."""
    context = search(question)
    if not context:
        return "I don't know."
    return llm(build_messages(question, context))

print(answer("How many days?", search=lambda q: ["24 days"], llm=lambda m: f"{len(m)} messages"))  # 2 messages
print(answer("Weather?", search=lambda q: [], llm=lambda m: "never called"))                      # I don't know.
```

The last two lines show what you gain: you can test the whole process without a database and without a model.

**Comments explain why, not what.** `# add 1 to counter` is useless, because the code already says so. `# the provider counts the system message twice` is valuable, because nobody could guess it.

**Handle special cases first.** Early `return` instead of `if` within `if` ([Functions and arguments](../../01_python_basics/topic_02_functions_and_modules/06_functions_and_arguments.md)).

**Don't repeat yourself, but don't overdo it either.** If the same rule appears three times, make a function of it. But two pieces of code that only happen to look alike can stay separate. A wrong abstraction is harder to get rid of than a few repeated lines.

**Don't build for a future that may never come.** A second provider, a plugin system, a configuration for everything: build it when you need it.

## 6. Your own error types

If something goes wrong in the library for the model, your logic shouldn't have to know which library it was:

```python
class AssistantError(Exception):
    """Base for all errors of this application."""

class ModelUnavailable(AssistantError):
    """The model didn't answer in time."""

def call_model(prompt):
    try:
        raise TimeoutError("read timed out after 20 s")      # pretend this is the library
    except TimeoutError as error:
        raise ModelUnavailable("the model didn't answer") from error

try:
    call_model("Hi")
except AssistantError as error:
    print(error, "| cause:", repr(error.__cause__))
# the model didn't answer | cause: TimeoutError('read timed out after 20 s')
```

`from error` keeps the original cause. You'll see both in the log. The outer layer catches `AssistantError` and turns it into a friendly message.

## 7. Let tools do the boring part

| Command | What it does |
|---|---|
| `uv run ruff check . --fix` | Finds mistakes: unused imports, unknown names |
| `uv run ruff format .` | Formats all files in the same way |
| `uv run mypy src` | Checks the type hints |
| `uv run pytest -q` | Runs the tests |

Nobody should have to discuss spaces and line breaks in a review. A tool does that. Set up your editor so that it formats when you save.

## 8. Improving code in small, safe steps

Changing the structure without changing the behaviour is called **refactoring**. The danger is to break something unnoticed. This order protects you:

```mermaid
flowchart LR
    A["Step 1: tests<br/>that describe today's<br/>behaviour"] --> B["Step 2: one small change,<br/>such as a better name"]
    B --> C["Step 3: run the tests"]
    C -->|"green"| D["Step 4: commit"]
    D --> B
    C -->|"red"| E["undo the change"]
    E --> B
```

**How to read this diagram**

Here you improve existing code without changing what it does. Read from left to right and then follow the circle.

1. **Tests first.** They describe what the code does today. If there are none, write a few before you touch anything.
2. **One small change,** for example a better name for a variable.
3. **Run the tests.**
4. **Green:** commit, and go back to step 2 with the next small change.
5. **Red:** undo the change. Don't search for the mistake for a long time. It was only one small step, so little is lost.

The value is in the small steps. If you rebuild everything for two days and then 14 tests are red, you don't know which of your 50 changes it was. This way, it's always the last one.

A typical first step is to pull a rule out of a long function and give it a name:

```python
# before: the condition has to be decoded each time
def visible_before(doc, user):
    if (doc["owner"] == user["id"] or doc["team"] in user["teams"]) and not doc["deleted"]:
        return True
    return False

# after: the names explain the rule
def visible(doc, user):
    is_owner = doc["owner"] == user["id"]
    is_in_team = doc["team"] in user["teams"]
    return (is_owner or is_in_team) and not doc["deleted"]

doc = {"owner": 7, "team": "hr", "deleted": False}
for user in [{"id": 7, "teams": []}, {"id": 8, "teams": ["hr"]}, {"id": 9, "teams": ["it"]}]:
    assert visible(doc, user) == visible_before(doc, user)
print("same behaviour")          # same behaviour
```

Never mix two things in one step: improving the structure and adding a function. If something breaks, you won't know which of the two it was.

## 9. Strategy: exchangeable behaviour

There are different ways to cut up a document. You want to try out which one gives the best answers. The bad way is a long chain of `if method == "words" ... elif method == "sentences"` in the middle of the pipeline. Instead, every way becomes its own function with the **same form**:

```python
import re
from collections.abc import Callable

Chunker = Callable[[str], list[str]]

def by_words(text: str, size: int = 5) -> list[str]:
    words = text.split()
    return [" ".join(words[i:i + size]) for i in range(0, len(words), size)]

def by_sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]

def index_document(text: str, chunker: Chunker) -> int:
    chunks = chunker(text)
    return len(chunks)                 # in reality: create and store embeddings

text = "Employees get 24 days of leave. Unused days expire in March."
print(index_document(text, by_words))        # 3
print(index_document(text, by_sentences))    # 2
```

`index_document` doesn't know which method it's using. A new one can be added without touching it. In Python, a function is often enough for this. If the strategy needs its own settings or a memory, use a class.

You already know this pattern: `sorted(items, key=...)` is a strategy as well.

```mermaid
flowchart LR
    A["your program<br/>split(text)"] --> B{"chosen strategy"}
    B --> C["by words"]
    B --> D["by sentences"]
    B --> E["by headings"]
```

**How to read this diagram**

On the left is your program, and on the right are three ways to split a text. The diamond in the middle is the only place where they differ.

1. **Your program** only calls `split(text)`. It doesn't know which way is used.
2. **The chosen strategy** is passed in from outside, for example as a function.
3. **By words, by sentences or by headings:** all three take a text and return a list of passages. That's why they can be exchanged.

This is useful in RAG projects, because nobody knows in advance which way of splitting works best for your documents. You run the same evaluation three times, each time with a different strategy, and then compare the scores. You don't change a line in your program for it.

In Python, a simple function is usually enough for this. You don't need classes.

## 10. Factory: one place that creates the right thing

Which model is used is decided by a setting. Somebody has to turn the word `"fake"` into the right object. If you do this in ten places, you'll have to change ten places. A **factory** does it in one:

```python
from typing import Protocol

class LLM(Protocol):
    def generate(self, prompt: str) -> str: ...

class FakeLLM:
    def generate(self, prompt: str) -> str:
        return f"[fake] {prompt}"

class EchoLLM:
    def generate(self, prompt: str) -> str:
        return prompt.upper()

PROVIDERS: dict[str, Callable[[], LLM]] = {"fake": FakeLLM, "echo": EchoLLM}

def create_llm(name: str) -> LLM:
    try:
        return PROVIDERS[name]()
    except KeyError:
        raise ValueError(f"unknown provider {name!r}, choose from {sorted(PROVIDERS)}") from None

print(create_llm("fake").generate("hi"))     # [fake] hi
try:
    create_llm("gtp")
except ValueError as error:
    print(error)                             # unknown provider 'gtp', choose from ['echo', 'fake']
```

Notice the error message: it says what was wrong **and** what would be allowed.

```mermaid
flowchart LR
    S["setting: 'fake'"] --> F["create_model(name)<br/>the only place that decides"]
    F --> A["FakeModel"]
    F --> B["small cloud model"]
    F --> C["large cloud model"]
```

**How to read this diagram**

Read it from left to right. In the settings, there's only a word, for example `'fake'`.

1. **The setting** comes from a file or an environment variable, so it's a text.
2. **`create_model(name)`** turns the text into a real object. This function is the factory.
3. **Depending on the word,** you get the fake model, the small one or the large one. All three have the same `generate` method.

The point is in the middle box: it's **the only place that decides**. Without it, there'd be an `if name == "fake"` in the API, in the nightly job and in the evaluation. If a new model was added, you'd have to find all of these places.

In the tests, you set the word to `fake`, and on the server to the real model. The rest of the program doesn't notice.

## 11. Adapter: making foreign things fit

Provider A has the method `complete(text=...)` and returns a dict. Provider B has `chat(messages=[...])` and returns an object. You don't want your whole program to know these differences. An **adapter** translates, like a plug adapter when you travel:

```python
class ProviderA:                                   # foreign library, can't be changed
    def complete(self, text):
        return {"output": f"A says: {text}"}

class ProviderB:                                   # foreign library, completely different
    def chat(self, messages):
        return type("Reply", (), {"content": f"B says: {messages[-1]['content']}"})()

class AdapterA:
    def __init__(self, client):
        self.client = client

    def generate(self, prompt: str) -> str:
        return self.client.complete(text=prompt)["output"]

class AdapterB:
    def __init__(self, client):
        self.client = client

    def generate(self, prompt: str) -> str:
        return self.client.chat(messages=[{"role": "user", "content": prompt}]).content

for llm in [AdapterA(ProviderA()), AdapterB(ProviderB())]:
    print(llm.generate("hi"))
# A says: hi
# B says: hi
```

```mermaid
flowchart LR
    S["Your logic<br/>only knows generate(prompt)"] --> A["AdapterA"] --> PA["Provider A<br/>complete(text)"]
    S --> B["AdapterB"] --> PB["Provider B<br/>chat(messages)"]
    S --> F["FakeLLM<br/>for tests"]
```

**How to read this diagram**

On the right are two providers whose libraries look different. One wants `complete(text)`, and the other `chat(messages)`. On the left is your logic, which only knows `generate(prompt)`.

1. **In between are the adapters.** Each of them has a `generate` method on the outside. Inside, it translates the call into the language of its provider.
2. **`AdapterA`** passes the text on directly.
3. **`AdapterB`** first builds a list of messages out of it and then takes the text out of the answer.
4. **`FakeLLM`** has the same method and doesn't call anybody. That's for tests.

It works like an adapter for a plug: your device stays the same, and only the piece in between changes.

If a provider changes its library, you change **one** class. This is why changing the model takes one team an afternoon and another team three weeks.

## 12. Others that you should recognise

| Pattern | Idea | Where you've already seen it |
|---|---|---|
| Decorator | Wraps something and adds to it | `@retry`, `@lru_cache` ([02: Decorators](../topic_01_advanced_python/02_decorators.md)) |
| Iterator | Go through without knowing the inside | Every `for` loop ([01: Iterators and generators](../topic_01_advanced_python/01_iterators_and_generators.md)) |
| Singleton | Only one object of a class | In Python: simply a variable in a module |
| Observer | Others are informed when something happens | Callbacks in LangChain, tracing |
| Repository | Hides the database behind methods such as `get` and `save` | Storage for chat histories |
| Chain of responsibility | One step after the other, each may stop | Middleware in FastAPI, guardrails |

And a warning: patterns are answers to problems. If you don't have the problem, you don't need the pattern. A script of 80 lines with a factory and three adapters is worse, not better.

## Worked example: the three patterns together

```python
from dataclasses import dataclass, field

@dataclass
class Assistant:
    llm: LLM                          # adapter or fake
    chunker: Chunker                  # strategy
    chunks: list[str] = field(default_factory=list)

    def add(self, text: str) -> None:
        self.chunks.extend(self.chunker(text))

    def search(self, question: str) -> list[str]:
        words = set(re.findall(r"\w+", question.lower()))
        scored = [(len(words & set(re.findall(r"\w+", c.lower()))), c) for c in self.chunks]
        return [chunk for score, chunk in sorted(scored, reverse=True)[:1] if score > 0]

    def ask(self, question: str) -> str:
        context = self.search(question)
        if not context:
            return "I don't know."
        return self.llm.generate(f"{question} | {context[0]}")

def create_assistant(provider: str) -> Assistant:      # factory
    return Assistant(llm=create_llm(provider), chunker=by_sentences)

assistant = create_assistant("fake")
assistant.add("Employees get 24 days of leave. Unused days expire in March.")
print(assistant.ask("When do unused days expire?"))
# [fake] When do unused days expire? | Unused days expire in March.
print(assistant.ask("Weather tomorrow?"))        # I don't know.
```

What to take from it:

- `Assistant` doesn't know which model and which way of cutting it's working with.
- It can be tested completely without the internet.
- If you replace the simple word search with a vector search next month, only `search` changes. If you then want to compare the two, turn it into a strategy as well. **Then**, not now.

## 13. SOLID in one sentence each

This abbreviation is asked about in many interviews. You already know most of it from this sub-topic:

| Letter | Principle | In an AI application |
|---|---|---|
| S | One class, one responsibility | The search doesn't build prompts |
| O | Extend without changing what exists | A new provider is a new class |
| L | A subclass can replace its parent | Every model accepts any text and returns text |
| I | Small interfaces are better than large ones | A scorer needs only `generate`, and not the whole client |
| D | Depend on descriptions, not on concrete classes | The service receives "something with `generate`" |

## How an AI Engineer uses this

When you review code, your own or somebody else's, go through these questions. They find most of the problems in an AI project:

1. Can I see from the names what's happening?
2. Can this function be tested without calling a model?
3. If the provider changes tomorrow, how many files are affected?
4. Where are prompts, limits and model names? In one place, or scattered?
5. What happens with an empty result, a timeout, and a broken answer?
6. Is there something here that nobody needs yet?

The last question is as important as the others. A pattern that solves a problem you don't have only makes the code longer. Start simple, and add the structure when the second case really appears.

## Common mistakes

- One file for everything, or 30 files with 10 lines each. Both are hard to read.
- Files called `utils.py` or `helpers.py` in which everything ends up.
- Creating the model or the database connection deep inside a function.
- Comments that repeat the code.
- Patterns without a problem.

## Interview questions with answers

**Question 1: How would you structure a RAG project?**

**Answer:** In layers. The outer one (API or command line) only takes requests. The logic in the middle connects search and model. Below it, there are separate modules for search, model and prompts. The dependencies only point downwards, and the model and the search are passed in from outside.

**Why it matters:** each part can be tested and exchanged on its own.

**Follow-up:** Where do the prompts go?

**Answer:** In their own module or their own files with a version, not scattered through the code. A change to a prompt is then visible in the review and can be checked with an evaluation.

---

**Question 2: What does SOLID mean?**

**Answer:** Five principles for classes:

| | Principle | In simple words |
|---|---|---|
| S | Single responsibility | A class has one job |
| O | Open/closed | You can extend it without changing the existing code |
| L | Liskov substitution | A child can be used wherever the parent is expected |
| I | Interface segregation | Small interfaces rather than one huge one |
| D | Dependency inversion | Depend on an interface, not on a concrete class |

**Real example:** my chatbot expects anything that has `generate(prompt)`. That's the D. I add a new provider as a new class without changing the chatbot. That's the O.

**Follow-up:** Which one is most important to you?

**Answer:** The D, because it makes tests without a real model possible.

---

**Question 3: Which design patterns have you used in an AI application?**

**Answer:** An adapter for the different providers, so that the rest of the program only knows one interface. A strategy for ways of cutting documents, so that I can compare them. A factory that creates the right object from the settings. And decorators for retries and timing.

**Follow-up:** When would you not use a pattern?

**Answer:** If there's only one variant, and no second one in sight. It would only add more layers to read through.

---

**Question 4: What do you look at first in a code review?**

**Answer:** Whether it solves the right problem and handles the difficult cases: empty input, errors, limits. Then tests and structure. Names and details come last, and formatting is the job of a tool.

**Why it matters:** Reviews that only discuss spaces and quotation marks miss the real problems.

**Real example:** A pull request had perfect style, but the new retry also repeated a payment. That's worth more than ten comments on names.

**Follow-up:** How do you give feedback? **Answer:** About the code and not the person, with a reason and a suggestion. And I say clearly what has to be changed and what's only an idea.

## Quick revision

| Rule | Example |
|---|---|
| Names say what something is | `overdue_invoices` and not `data2` |
| One function, one task | If you need "and" to describe it, divide it |
| Special cases first | `if not hits: return "I don't know."` |
| No numbers without a name | `MIN_SCORE = 0.7` |
| Dependencies from outside | `def __init__(self, model, search):` |

| Pattern | In one sentence |
|---|---|
| Strategy | Pass in behaviour that can be exchanged |
| Factory | One place that creates the right object |
| Adapter | Makes a foreign interface fit yours |

## Quick self-check

1. Why do you pass the model into a class?
2. What does an adapter do?
3. What should a comment explain?
4. What's refactoring?
5. What's the danger of too many patterns?

<details>
<summary>Answers</summary>

1. So that it can be exchanged, for example for a fake one in tests.
2. It translates a foreign interface into the one that your program expects.
3. The why, not the what.
4. Improving the structure without changing the behaviour.
5. The code becomes longer and harder to follow, without solving a real problem.

</details>

## Resources

- [PEP 8](https://peps.python.org/pep-0008/): the style guide
- [Python packaging user guide](https://packaging.python.org/en/latest/tutorials/packaging-projects/): structure of a project and `pyproject.toml`
- [ruff](https://docs.astral.sh/ruff/): checks and formats your code
- [Refactoring.Guru: design patterns](https://refactoring.guru/design-patterns/python): all the classic patterns with Python examples

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Testing, validation and design.

**Previous:** [10: HTTP with httpx](10_http_with_httpx.md) · **Next:** [12: async and await](../topic_04_performance_and_data/12_async.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2003_professional_python/topic_03_testing_and_design/11_clean_code_and_design_patterns.md)*
