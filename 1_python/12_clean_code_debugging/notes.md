# Lesson 12: Project structure, clean code, design patterns and debugging

**Exercises:** at the end of this page.

**How to study this one:** three sittings.
- Sitting 1: Part A (project structure) and Part B (clean code), then exercises 1 and 2.
- Sitting 2: Part C (design patterns), then exercise 3.
- Sitting 3: Part D (debugging), then exercises 4 and 5.

---

## Quiz on earlier lessons (answer before reading on)

1. What's composition?
2. Why do you pass the model into a class from outside, instead of creating it inside?
3. What does the GIL prevent?

<details>
<summary>Answers</summary>

1. One object contains another one and uses it ("has a").
2. So that you can exchange it, above all for a fake one in tests.
3. That several threads of a process run Python code at the same time.

</details>

---

## The big picture

A program is written once and read many times: by colleagues, by reviewers, and by you in half a year. This lesson is about making that easy. In interviews for people with some years of experience, there's often a task to take home, and then it's not only judged whether it works but also how it's built.

```mermaid
flowchart LR
    S["Structure<br/>where is what?"] --> C["Clean code<br/>what does it do?"]
    C --> P["Patterns<br/>how can I exchange<br/>or extend something?"]
    P --> D["Debugging<br/>why doesn't it work?"]
```

---

# Part A: Project structure

## A1. From one file to a project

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

## A2. Who may know whom?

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

The arrows only point **downwards**. `service.py` doesn't know whether the question came from a website or from the terminal. `prompts.py` knows nothing about a database. This gives you three advantages: you can test the logic without a web server, you can add a second way in without changing the logic, and there are no circular imports.

A sign that something is wrong: `service.py` suddenly returns an HTTP status code. That belongs in the outer layer.

## A3. pyproject.toml: the identity card of a project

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

---

# Part B: Clean code

## B1. Before and after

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

## B2. The rules that bring the most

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

**Handle special cases first.** Early `return` instead of `if` within `if` (Lesson 3).

**Don't repeat yourself, but don't overdo it either.** If the same rule appears three times, make a function of it. But two pieces of code that only happen to look alike can stay separate. A wrong abstraction is harder to get rid of than a few repeated lines.

**Don't build for a future that may never come.** A second provider, a plugin system, a configuration for everything: build it when you need it.

## B3. Your own error types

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

## B4. Let tools do the boring part

```powershell
uv run ruff check . --fix     # finds mistakes: unused imports, unknown names
uv run ruff format .          # formats all files in the same way
uv run mypy src               # checks the type hints
uv run pytest -q
```

Nobody should have to discuss spaces and line breaks in a review. A tool does that. Set up your editor so that it formats when you save.

---

# Part C: Design patterns

A **design pattern** is a proven solution with a name. The names are useful in conversation: "let's use an adapter there" says in five words what would otherwise take five minutes. In AI applications, you need above all three of them.

## C1. Strategy: exchangeable behaviour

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

## C2. Factory: one place that creates the right thing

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

## C3. Adapter: making foreign things fit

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

If a provider changes its library, you change **one** class. This is why changing the model takes one team an afternoon and another team three weeks.

## C4. Others that you should recognise

| Pattern | Idea | Where you've already seen it |
|---|---|---|
| Decorator | Wraps something and adds to it | `@retry`, `@lru_cache` (Lesson 6) |
| Iterator | Go through without knowing the inside | Every `for` loop (Lesson 9) |
| Singleton | Only one object of a class | In Python: simply a variable in a module |
| Observer | Others are informed when something happens | Callbacks in LangChain, tracing |
| Repository | Hides the database behind methods such as `get` and `save` | Storage for chat histories |
| Chain of responsibility | One step after the other, each may stop | Middleware in FastAPI, guardrails |

And a warning: patterns are answers to problems. If you don't have the problem, you don't need the pattern. A script of 80 lines with a factory and three adapters is worse, not better.

---

# Part D: Debugging

## D1. Reading a long traceback

```text
Traceback (most recent call last):
  File "C:\app\src\hr_assistant\api.py", line 31, in ask
    return service.answer(question)
  File "C:\app\src\hr_assistant\service.py", line 18, in answer
    context = self.search(question)
  File "C:\app\src\hr_assistant\retrieval.py", line 44, in search
    vector = response["embedding"]
KeyError: 'embedding'
```

Three steps:

1. **Read the last line first.** It says **what** happened: the key `embedding` doesn't exist.
2. **Then go upwards to the first line that's from your own code.** With real libraries, there are often 20 lines from `site-packages` in between. They're hardly ever to blame. Here it's `retrieval.py`, line 44.
3. **Ask what you expected there.** You expected that `response` contains an embedding. So what does it contain instead? Print it. Very often, it's an error message from the service that nobody had checked for.

If it says `During handling of the above exception, another exception occurred`, there are two tracebacks. A second error happened while the first one was being handled. The original cause is the **upper** one. With `The above exception was the direct cause of...`, somebody wrote `raise ... from ...`, and the upper one is again the cause.

## D2. Stopping the program and looking around

`print` is fine for a quick look. But for the second question, you have to change the code and start again. With a **debugger**, you stop the program and look at everything you want.

Write this line where you want to stop:

```python
def search(question):
    response = call_embedding_service(question)
    breakpoint()                    # the program stops here
    return response["embedding"]
```

Now you can type commands in the terminal:

| Command | What it does |
|---|---|
| `p response` | Print a value |
| `pp response` | The same, nicely formatted |
| `n` (next) | Run the next line |
| `s` (step) | Go **into** the function that's called |
| `c` (continue) | Go on until the next stop |
| `l` (list) | Show the code around this place |
| `w` (where) | How did I get here? |
| `u` / `d` | One level up or down in the calls |
| `q` | Quit |

In VS Code, it's more comfortable: click to the left of a line number so that a red dot appears, and press F5. On the left, you see all the variables, and you go on with F10 (next line) and F11 (into the function).

With a right click on the red dot, you can add a condition such as `score < 0.1`. Then the program only stops in the case that interests you, and not 5,000 times.

With tests, `pytest --pdb` opens the debugger exactly at the place where a test has failed.

Remember to remove `breakpoint()` again. Ruff can find forgotten ones (rule `T100`).

## D3. A method for difficult bugs

```mermaid
flowchart TD
    A["Step 1: Reproduce it<br/>which input triggers it?"] --> B["Step 2: Make it smaller<br/>until 10 lines are left"]
    B --> C["Step 3: Have ONE guess"]
    C --> D["Step 4: Test the guess<br/>change only one thing"]
    D --> E{"Right?"}
    E -->|"no"| C
    E -->|"yes"| F["Step 5: Fix the cause,<br/>not the symptom"]
    F --> G["Step 6: Write a test that would<br/>have found the bug"]
```

- **Halving:** if you don't know where it goes wrong, check in the middle. Is the data still right there? Then the bug is in the second half. After 10 steps, you've narrowed 1,000 lines down to one.
- **What's changed?** It worked yesterday. What's different today: code, data, library versions, settings? `git diff` often gives the answer.
- **Explain it to somebody**, even if it's only a rubber duck on your desk. While you're explaining, you notice what you had silently assumed.

## D4. When the answers of an AI application are wrong

With normal code, there's an error message. With a RAG application, there's often just a bad answer. Go through it from front to back, and look at the data at each point:

| Question | If not |
|---|---|
| Is the answer in the documents at all? | Nothing will help here. The document is missing |
| Was the right passage found? | Problem with the search: chunks, embeddings, filter |
| Does it really appear in the finished prompt? | It was cut off, or there's a mistake when assembling it. **Print the complete prompt!** |
| Did the model use it? | Problem with the instructions or the model |

The third point is skipped most often. Print the exact text that's sent to the model. In surprisingly many cases, you'll see the problem straight away: an empty context, a placeholder that wasn't replaced, or half a document missing.

---

# Worked example: the three patterns together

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

---

## Common beginner mistakes

- One file for everything, or 30 files with 10 lines each. Both are hard to read.
- Files called `utils.py` or `helpers.py` in which everything ends up.
- Creating the model or the database connection deep inside a function.
- Comments that repeat the code.
- Patterns without a problem.
- Reading a traceback from the top and giving up.
- Changing five things at once when searching for a bug.
- Fixing the symptom: a `try/except` around it, and the error is no longer visible.

---

## Interview questions with full answers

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

**Question 4: Your RAG application gives a wrong answer. How do you find the cause?**

**Answer:** I go through the steps one at a time: is the information in the documents? Was the right passage found? Is it in the finished prompt? Did the model use it? I look at the real data at each step. After fixing it, I add the question to the evaluation set, so that the mistake doesn't come back unnoticed.

**Follow-up:** And if it only happens to some users?

**Answer:** Then I look for what's different about them: permissions that filter documents, language, a long chat history that pushes the context out. For this, I need traces with a request ID.

---

## Exercises

Create the files in this folder.

1. **`ex1.py`: tidy up.** Take your solution for the bonus exercise of Lesson 4 and improve it with the rules from Part B. Write in a comment at the top which three changes brought the most.
2. **`ex2/`: structure.** Turn the program from exercise 1 into a small project with `src/`, `tests/` and `pyproject.toml`. It must start with one command. *Hint: `uv init`.*
3. **`ex3.py`: patterns.** Write adapters for two invented providers with different methods, a factory for them, and a class `FallbackLLM` that tries the second one if the first one fails. *Hint: `FallbackLLM` also has `generate`.*
4. **`ex4.py`: debugger.** Copy the function `proc` from B1, build in a bug, and find it with `breakpoint()`. Write the commands that you used in a comment.
5. **`bonus.py`: tracing.** Write a class `Trace` that records for each step of a RAG call what went in, what came out, and how long it took. At the end, print it as a readable list. Build it in without changing the functions themselves. *Hint: a decorator or a context manager.*

---

## Quick self-check

1. Which line of a traceback do you read first?
2. Why do you pass the model into a class?
3. What does an adapter do?
4. What should a comment explain?
5. Your RAG answer is wrong. What do people most often forget to look at?

<details>
<summary>Answers</summary>

1. The last one. It says what happened.
2. So that it can be exchanged, for example for a fake one in tests.
3. It translates a foreign interface into the one that your program expects.
4. The why, not the what.
5. The complete prompt that was really sent to the model.

</details>

**Previous:** [Lesson 11](../11_python_internals/notes.md) · **Next:** [Lesson 13: interview preparation](../13_interview_prep/notes.md)
