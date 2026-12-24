# Lesson 7: uv, logging, pytest, httpx and Pydantic

**Exercises:** `ex1.py`, `ex2_cleaner.py` with `test_ex2.py`, `ex3.py`, `ex4.py`, `bonus.py` in this folder.

**How to study this one:** four short sittings. The parts hardly depend on each other.
- Sitting 1: quiz, Part A (environments and uv), Part B (logging), then `ex1.py`.
- Sitting 2: Part C (pytest), then `ex2_cleaner.py` and `test_ex2.py`.
- Sitting 3: Part D (Pydantic), then `ex3.py`.
- Sitting 4: Part E (httpx), the worked example, then `ex4.py` and `bonus.py`.

For the exercises, install the libraries once into the environment of this repo (with `.venv` switched on):

```powershell
pip install pytest httpx pydantic pydantic-settings
```

Until now, you've learned the language. This lesson is about the tools that turn a script on your computer into something a team can work with. You'll use all five of them practically every day.

---

## Quiz on Lessons 1–6 (answer before reading on)

1. What does `@timed` above `def ask():` do, written without the `@`?
2. `gen = (x * 2 for x in [1, 2])`. What does `sum(gen)` give the first time, and what the second?
3. Why does a dataclass refuse `tags: list = []`?

<details>
<summary>Answers</summary>

1. `ask = timed(ask)`.
2. 6, then 0. A generator can only be used once.
3. All objects would share the same list. The right way is `field(default_factory=list)`.

</details>

---

## The big picture

There's a big difference between code that works on your laptop and code that a team can rely on. The five tools in this lesson close that gap. Each one answers a question that somebody will ask you sooner or later:

```mermaid
flowchart TD
    C["Your code works<br/>on your laptop"] --> A["Does it run on my computer too?<br/>uv and lock file"]
    A --> B["What happened last night at 3?<br/>logging"]
    B --> T["Does it still work after your change?<br/>pytest"]
    T --> P["What if the model returns nonsense?<br/>Pydantic"]
    P --> H["What if the service doesn't answer?<br/>httpx with timeout and retry"]
    H --> R["Code that a team can rely on"]
```

In interviews for people with some professional experience, it's often this part that decides, and not the knowledge of the newest model.

---

# Part A: Environments and uv

## A1. Why every project needs its own environment

Imagine two projects on your computer. The first one was built a year ago with version 1 of a library. The second needs version 3. If you install both into the same Python, only one version can be there. You install version 3, and the old project stops working.

The solution is a **virtual environment**: every project gets its own folder with its own libraries. They can't get in each other's way.

You've already used the built-in way of doing this:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
pip install httpx
```

- The first line creates the folder `.venv` with its own Python.
- The second line switches it on. You can see `(.venv)` in front of your prompt.
- After that, `pip install` installs only into this folder.

The folder `.venv` never goes into Git. It's large, and it can be created again at any time.

## A2. The second problem: "It works on my computer"

A colleague wants to run your project. They need the same libraries in the same versions. The classic solution is a list:

```powershell
pip freeze > requirements.txt
pip install -r requirements.txt
```

This works, but it has a weakness. `pip freeze` writes down everything, including the 30 libraries that your 3 libraries need. After half a year, nobody knows which ones you really wanted.

## A3. uv: one tool for all of this

**uv** is a newer tool that takes over all these jobs: installing Python, creating environments, installing libraries and writing down the exact versions. It's very fast, and many teams have switched to it.

Install it on Windows with one of these:

```powershell
winget install --id=astral-sh.uv -e
```
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Then start a project:

```powershell
uv init ask-docs
cd ask-docs
uv add httpx pydantic
uv add --dev pytest ruff
uv run ask-docs
```

What happens there?

- `uv init` creates a folder with the basic files. Your code goes into `src/ask_docs/`.
- `uv add` installs a library **and** writes it into the project file.
- `uv add --dev` is for tools that only you need while developing, not the finished application.
- `uv run` runs something in the right environment. You don't have to activate anything any more.

If you only want a simple folder with a `main.py`, use `uv init --no-package my-script`.

## A4. The two files that matter

**`pyproject.toml`** is what you **want**:

```toml
[project]
name = "ask-docs"
version = "0.1.0"
requires-python = ">=3.13"
dependencies = [
    "httpx>=0.29.0",
    "pydantic>=2.14.4",
]

[dependency-groups]
dev = [
    "pytest>=9.2.0",
]
```

Only your own libraries are listed there, not the ones they bring along. It's short, and everybody understands it.

**`uv.lock`** is what you **got**: the exact version of every single library, including the indirect ones. You never edit it by hand.

Both files go into Git. A colleague then only needs one command:

```powershell
uv sync
```

And they have exactly the same environment as you. The same command runs in your Docker image and in the CI pipeline. This is how you prevent "it works on my computer".

To move an existing project over: `uv init` in the folder, then `uv add -r requirements.txt`.

## A5. Secrets don't belong in the code

An API key in the code ends up on GitHub sooner or later. Bots search there for keys around the clock. So the key goes into an **environment variable**, and the code reads it from there:

```python
import os

os.environ["LLM_API_KEY"] = "test-key"        # only for this example
key = os.environ["LLM_API_KEY"]               # KeyError if it's missing
model = os.environ.get("LLM_MODEL", "small")  # with a default
print(model)   # small
```

On your own computer, you put them in a file called `.env`, and this file is in `.gitignore`:

```text
LLM_API_KEY=your-key-here
LLM_MODEL=small
```

`uv run --env-file .env ask-docs` loads it at the start. On a server, the values come from somewhere safe, such as AWS Secrets Manager.

---

# Part B: Logging

## B1. What's wrong with `print`?

Nothing, as long as you're sitting in front of it. But when your program is running on a server at night, `print` is missing a lot of things:

- **When** did it happen?
- Is it **important**, or just information?
- **Where** in the code did it come from?
- How do I switch off the details without deleting 40 lines?

The `logging` module answers all four.

## B2. The basics

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("ask_docs")

logger.debug("chunk size is 500")                 # not shown
logger.info("index loaded")
logger.warning("model slow, trying again")
logger.error("no answer after 3 attempts")
```
Output:
```text
2026-12-22 21:45:10,123 INFO ask_docs: index loaded
2026-12-22 21:45:10,124 WARNING ask_docs: model slow, trying again
2026-12-22 21:45:10,124 ERROR ask_docs: no answer after 3 attempts
```

There are five levels, from unimportant to important:

| Level | Use it for | Example |
|---|---|---|
| `DEBUG` | Details for troubleshooting | "Found 5 chunks: ids 3, 8, ..." |
| `INFO` | Normal, important events | "Question answered in 2.1 s" |
| `WARNING` | Strange, but it goes on | "First attempt failed, retrying" |
| `ERROR` | A task has failed | "No answer for request 42" |
| `CRITICAL` | The whole program can't go on | "Database not reachable" |

`level=logging.INFO` means: show everything from `INFO` upwards. When you're looking for a bug, switch to `DEBUG`, and all the details appear. You don't change a single line in the rest of the code.

## B3. The right way in a real project

There are two rules.

**Rule 1: `basicConfig` is called once,** at the start of the program. Not in every file.

**Rule 2: every file gets its own logger** with this line at the top:

```python
logger = logging.getLogger(__name__)
```

`__name__` is the name of the file as a module, such as `ask_docs.search`. So you can see in every line where it came from.

Libraries do this too. httpx, for example, logs every request at the level `INFO`, including the address. If that's too much for you, make only this one quieter: `logging.getLogger("httpx").setLevel(logging.WARNING)`.

## B4. Logging errors properly

```python
def parse_score(text):
    try:
        return float(text)
    except ValueError:
        logger.exception("can't read the score %r", text)
        return None

parse_score("high")
```

`logger.exception` works like `logger.error`, but it adds the complete error message with the line numbers. Use it only inside an `except` block.

You may have noticed `%r` and the comma instead of an f-string. With `logger.debug("text: %s", text)`, the text is only put together if the line is really shown. With an f-string, that always happens. For most lines, the difference doesn't matter, but this is the usual style in professional code.

## B5. What never belongs in a log

API keys, passwords, tokens, and as a rule also the complete questions of your users. They might contain names, salaries or illnesses. Many people can read logs, and they're kept for a long time. Log the **length** of a question, the duration, the model and the number of tokens. That's nearly always enough to find a problem.

---

# Part C: Testing with pytest

## C1. Why write tests?

You already test. You run your program, look at the output, and think: "Looks right." The problem is that you have to do this again after **every** change, for **everything** that could have been affected. Nobody does that.

An automatic test does it for you, in one second, as often as you like. The real benefit comes later. In three months, you'll want to change something in your own code and won't remember all the details. If the tests are green afterwards, you can be calm about it.

## C2. Your first test

Two files in the same folder. The code:

```python
# cleaner.py
def clean(text):
    return " ".join(text.split())

def chunk(text, size):
    if size <= 0:
        raise ValueError("size must be positive")
    words = text.split()
    return [" ".join(words[i:i + size]) for i in range(0, len(words), size)]
```

And the test:

```python
# test_cleaner.py
import pytest

from cleaner import chunk, clean

def test_clean_removes_extra_spaces():
    assert clean("  hello   world ") == "hello world"

def test_chunk_keeps_the_leftover():
    assert chunk("a b c d e", size=2) == ["a b", "c d", "e"]

def test_chunk_rejects_a_size_of_zero():
    with pytest.raises(ValueError, match="positive"):
        chunk("a b", size=0)
```

Run it:

```powershell
uv run pytest -q
```
```text
...                                                                      [100%]
3 passed in 0.01s
```

pytest finds the tests by their names: files called `test_...py`, and in them, functions called `test_...`. There's nothing to register.

`pytest.raises` checks that an error **does** occur. The test fails if there's no error.

## C3. What it looks like when something breaks

Let's say somebody forgets the leftover in `chunk`:

```text
    def test_chunk_keeps_the_leftover():
>       assert chunk("a b c d e", size=2) == ["a b", "c d", "e"]
E       AssertionError: assert ['a b', 'c d'] == ['a b', 'c d', 'e']
E         
E         Right contains one more item: 'e'
```

You see immediately what came out, what was expected, and what the difference is. That's why you give tests long, clear names. When `test_chunk_keeps_the_leftover` fails, you already know what's broken before you've read a single line.

## C4. A good test has three steps

```python
from cleaner import chunk

def test_chunks_have_the_right_size():
    text = "one two three four"                       # 1. prepare
    chunks = chunk(text, size=2)                      # 2. do it
    assert all(len(c.split()) <= 2 for c in chunks)   # 3. check
```

And think about **which** cases you test. The normal case is the least interesting. Mistakes hide at the edges: an empty text, exactly one element, a size that doesn't divide evenly, a value of 0, strange characters.

## C5. Many cases in one test

```python
import pytest

from cleaner import clean

@pytest.mark.parametrize("raw, expected", [
    ("hello", "hello"),
    ("  hello  ", "hello"),
    ("a\n\nb", "a b"),
    ("", ""),
])
def test_clean(raw, expected):
    assert clean(raw) == expected
```

This is **one** function but four tests. If the third fails, you're told exactly that, and the others still run. The `@pytest.mark.parametrize` is a decorator with settings, as in Lesson 6.

## C6. Fixtures: preparing things for tests

If several tests need the same preparation, write it once as a **fixture**:

```python
import json
import pytest

@pytest.fixture
def eval_file(tmp_path):
    path = tmp_path / "cases.json"
    path.write_text(json.dumps([{"question": "2+2?", "expected": "4"}]), encoding="utf-8")
    return path

def test_loads_the_cases(eval_file):
    cases = json.loads(eval_file.read_text(encoding="utf-8"))
    assert cases[0]["expected"] == "4"
```

A test asks for a fixture by using its name as a parameter. pytest sees `eval_file`, runs the fixture, and passes in the result.

`tmp_path` is a finished fixture from pytest: a fresh, empty folder for each test. So your tests never leave files lying around.

If something has to be tidied up afterwards, use `yield` instead of `return`. Everything after `yield` runs at the end. You know the principle from the context managers.

## C7. Testing code that calls a model

This is the most important section for AI work. A real model call in a test is **slow**, costs **money**, needs a **key** and gives a **different answer** every time. So in tests, you replace the model with a fake one.

This only works if the function receives the model from outside:

```python
# answering.py
def answer(question, search, model):
    passages = search(question)
    if not passages:
        return "I don't know."
    return model(f"Answer from these passages: {passages}\n\n{question}")
```

```python
from answering import answer

def test_no_model_call_without_passages():
    calls = []

    def fake_model(prompt):
        calls.append(prompt)
        return "invented answer"

    result = answer("What is X?", search=lambda q: [], model=fake_model)

    assert result == "I don't know."
    assert calls == []                      # the model was never asked!

def test_the_passages_are_in_the_prompt():
    prompts = []
    answer("How many days?", search=lambda q: ["24 days of leave"], model=lambda p: prompts.append(p))
    assert "24 days of leave" in prompts[0]
```

Look at what's being tested here. It isn't "is the model clever?". It's **your** code: does it ask the model at the right time, with the right content? The quality of the answers is measured separately, with an evaluation.

Passing things in from outside is called **dependency injection**. The name sounds complicated, but it's only that: a parameter.

If you can't pass it in, `monkeypatch` helps. It replaces something for the duration of one test and puts it back afterwards:

```python
import os

def test_reads_the_model_from_the_environment(monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "large")
    assert os.environ["LLM_MODEL"] == "large"
```

## C8. Commands you need

| Command | What it does |
|---|---|
| `uv run pytest -q` | Runs everything, short output |
| `uv run pytest test_cleaner.py` | Only this file |
| `uv run pytest -k leftover` | Only tests with "leftover" in the name |
| `uv run pytest -x` | Stops at the first failure |
| `uv run pytest --lf` | Only the ones that failed last time |
| `uv run pytest -s` | Also shows your `print` output |

---

# Part D: Pydantic

## D1. The problem: data from outside

As long as data comes from your own code, you know what's in it. But data from outside can contain anything: a request from a browser, a JSON file, and above all, **the answer of a model**. You ask for `{"score": 4}` and get `{"score": "four"}`, or `{"Score": 4}`, or a friendly sentence with JSON somewhere in the middle.

With what you know so far, you'd write 20 lines of `if`. **Pydantic** does it for you: you describe what the data should look like, and Pydantic checks it.

## D2. Your first model

```python
from pydantic import BaseModel

class Ticket(BaseModel):
    title: str
    priority: int
    tags: list[str] = []

ticket = Ticket(title="VPN broken", priority="2")
print(ticket)                  # title='VPN broken' priority=2 tags=[]
print(type(ticket.priority))   # <class 'int'>
```

It looks like a dataclass, but there are two differences.

First, Pydantic **checks the types when the program runs**. And second, it **converts** where it makes sense: the text `"2"` became the number `2`.

(Does `tags: list[str] = []` give you a bad feeling? Good! In a normal class, it would be the shared-list trap. Pydantic copies the default for each object, so here it's allowed.)

When something doesn't fit, you get an error that tells you everything at once:

```python
from pydantic import ValidationError

try:
    Ticket(priority="high")
except ValidationError as error:
    for problem in error.errors():
        print(problem["loc"], problem["msg"])
# ('title',) Field required
# ('priority',) Input should be a valid integer, unable to parse string as an integer
```

## D3. Setting limits with `Field`

```python
from typing import Literal
from pydantic import Field

class Review(BaseModel):
    sentiment: Literal["positive", "neutral", "negative"]
    score: int = Field(ge=1, le=5, description="1 is terrible, 5 is excellent")
    summary: str = Field(min_length=1, max_length=200)

print(Review(sentiment="positive", score=5, summary="Great."))
```

- `ge` means "greater than or equal", `le` means "less than or equal".
- `Literal` only allows these three words.
- `description` explains the field. It's not checked. But it's sent to the model when you ask for structured output, so write it as if for a person.

## D4. Your own rules

```python
from pydantic import field_validator

class Question(BaseModel):
    text: str

    @field_validator("text")
    @classmethod
    def not_empty(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("the question is empty")
        return value

print(repr(Question(text="  What is RAG?  ").text))   # 'What is RAG?'
```

The function receives the value, and may check and change it. What it returns gets stored. If it raises a `ValueError`, Pydantic turns it into a clear error message.

## D5. From JSON and back

```python
text = '{"sentiment": "negative", "score": 2, "summary": "Delivery was late."}'

review = Review.model_validate_json(text)      # JSON text -> object
print(review.score)                            # 2
print(review.model_dump())                     # object -> dict
print(review.model_dump_json())                # object -> JSON text
```

| You have | You want | Method |
|---|---|---|
| JSON text | an object | `Review.model_validate_json(text)` |
| a dict | an object | `Review.model_validate(data)` |
| an object | a dict | `review.model_dump()` |
| an object | JSON text | `review.model_dump_json()` |

Models can also contain each other. That's how you describe larger structures:

```python
class Source(BaseModel):
    document: str
    page: int

class Answer(BaseModel):
    text: str
    sources: list[Source]

data = {"text": "24 days", "sources": [{"document": "hr.pdf", "page": 3}]}
answer = Answer.model_validate(data)
print(answer.sources[0].page)    # 3
```

## D6. Structured output from a model

This is the reason why every AI Engineer knows Pydantic. It can create a **description** of your class that a language model understands:

```python
schema = Review.model_json_schema()
print(schema["properties"]["score"])
# {'description': '1 is terrible, 5 is excellent', 'maximum': 5, 'minimum': 1, 'title': 'Score', 'type': 'integer'}
print(schema["required"])   # ['sentiment', 'score', 'summary']
```

You send this schema along with your question. The model answers with JSON that matches it, and you check the answer with the same class. If it still doesn't fit, you send the error message back and let it try again:

```python
def extract_review(text, model, attempts=3):
    prompt = f"Extract a review as JSON with this schema: {Review.model_json_schema()}\n\n{text}"
    for _ in range(attempts):
        reply = model(prompt)
        try:
            return Review.model_validate_json(reply)
        except ValidationError as error:
            prompt += f"\n\nYour last answer was invalid: {error}\nPlease correct it."
    raise ValueError("no valid answer from the model")

replies = iter([
    '{"sentiment": "bad", "score": 9, "summary": "late"}',        # wrong twice
    '{"sentiment": "negative", "score": 2, "summary": "late"}',   # right
])
print(extract_review("It came late.", model=lambda prompt: next(replies)))
# sentiment='negative' score=2 summary='late'
```

This pattern, "describe, ask, check, let it correct", is in almost every AI application.

## D7. Settings from environment variables

For configuration, there's an additional package, `pydantic-settings` (`uv add pydantic-settings`):

```python
from pydantic import SecretStr
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    llm_api_key: SecretStr
    llm_model: str = "small"
    timeout_seconds: float = 20

settings = Settings()                 # reads LLM_API_KEY, LLM_MODEL, TIMEOUT_SECONDS
print(settings.llm_api_key)           # **********
print(settings.llm_model)             # small
```

If the key is missing, the program stops right at the start with a clear message, and not an hour later in the middle of the night. `SecretStr` prevents the key from accidentally landing in a log. You get the real value with `settings.llm_api_key.get_secret_value()`.

## D8. Dataclass or Pydantic?

| Dataclass | Pydantic |
|---|---|
| Data from your own code | Data from outside: requests, files, models |
| No checking, no additional library | Checks and converts |
| For example, an internal `Chunk` | For example, `AskRequest`, `Review`, `Settings` |

---

# Part E: HTTP with httpx

## E1. What happens during an API call

Practically every model, database and tool can be reached through HTTP. You send a **request** and get a **response**.

A request consists of:
- a **method**: `GET` (give me something) or `POST` (here's something, do something with it)
- an **address** (URL)
- **headers**: additional information, such as your key
- often a **body**: the actual data, usually as JSON

A response consists of a **status code**, headers and a body. You should know these codes:

| Code | Meaning | What you do |
|---|---|---|
| 200 | All right | Use the answer |
| 400, 422 | Your request is wrong | Fix the request. Trying again won't help |
| 401, 403 | Not logged in, or not allowed | Check the key or permissions |
| 404 | Doesn't exist | Check the address |
| 429 | Too many requests | Wait, then try again |
| 500, 503 | The server has a problem | Wait, then try again |

The distinction in the right-hand column is important: for **your** mistakes, repeating is pointless. For **temporary** problems, it makes sense.

```mermaid
sequenceDiagram
    participant C as Your code
    participant S as Model service
    C->>S: POST /v1/generate<br/>with key and JSON
    alt everything is fine
        S-->>C: 200 and the answer
    else too many requests
        S-->>C: 429, wait and try again
    else wrong key
        S-->>C: 401, don't try again
    else no answer
        Note over C: the timeout ends the waiting
    end
```

## E2. The first request

```python
import httpx

response = httpx.get("https://api.github.com/repos/python/cpython", timeout=10)
print(response.status_code)            # 200
print(response.json()["full_name"])    # python/cpython
```

`response.json()` turns the JSON body into a dict. You may also know the library `requests`. It looks almost the same. We're using `httpx`, because it can also do **async**, which you'll need in Lesson 8.

## E3. A client for several requests

```python
import json

import httpx

def fake_server(request: httpx.Request) -> httpx.Response:
    """Plays the role of an LLM service, so that we don't need the internet."""
    if request.headers.get("Authorization") != "Bearer test-key":
        return httpx.Response(401, json={"error": "invalid key"})
    question = json.loads(request.content)["prompt"]
    return httpx.Response(200, json={"text": f"answer to: {question}", "tokens": 12})

client = httpx.Client(
    base_url="https://llm.example.com",
    headers={"Authorization": "Bearer test-key"},
    timeout=httpx.Timeout(20, connect=5),
    transport=httpx.MockTransport(fake_server),     # leave this out for the real service
)

response = client.post("/v1/generate", json={"prompt": "What is RAG?"})
print(response.status_code, response.json())
# 200 {'text': 'answer to: What is RAG?', 'tokens': 12}
```

A `Client` keeps the connection open and uses it again. For many calls, that's noticeably faster. In addition, you state the address, key and timeout only once.

`MockTransport` is a great tool for tests: instead of really sending the request, httpx calls your function. Everything else is real.

**Always set a timeout.** httpx has 5 seconds as its default, which is often too short for a model. The library `requests` has none at all. There, your program may wait forever if the server doesn't answer.

## E4. Dealing with errors

A response with status 500 isn't an exception at first. Your program would simply carry on. That's why you call `raise_for_status()`:

```python
def ask(client, prompt):
    try:
        response = client.post("/v1/generate", json={"prompt": prompt})
        response.raise_for_status()                  # raises an error for 4xx and 5xx
        return response.json()["text"]
    except httpx.TimeoutException:
        return "The model took too long."
    except httpx.HTTPStatusError as error:
        return f"The service answered with {error.response.status_code}."
    except httpx.RequestError:
        return "The service can't be reached."

bad_client = httpx.Client(
    base_url="https://llm.example.com", transport=httpx.MockTransport(fake_server)
)
print(ask(client, "hi"))         # answer to: hi
print(ask(bad_client, "hi"))     # The service answered with 401.
```

There are three different kinds of failure: too slow, an answer with an error code, and no connection at all. The order matters: `TimeoutException` is a special kind of `RequestError`, so it has to come first.

## E5. Receiving a stream

```python
def streaming_server(request):
    return httpx.Response(200, text="RAG\nlooks\nthings\nup\n")

with httpx.Client(transport=httpx.MockTransport(streaming_server)) as stream_client:
    with stream_client.stream("GET", "https://llm.example.com/stream") as response:
        for line in response.iter_lines():
            print(line, end=" ")
print()    # RAG looks things up
```

Here, everything from Lesson 6 comes together: a context manager that closes the connection, and a generator that delivers line by line.

---

# Worked example: a small LLM client, complete with tests

This is what a real, small module looks like. It uses all the parts of this lesson.

```python
# llm_client.py
import logging
import time

import httpx
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

TEMPORARY = {429, 500, 502, 503, 504}


class Completion(BaseModel):
    text: str = Field(min_length=1)
    tokens: int = Field(ge=0)


class LLMError(Exception):
    """The model couldn't deliver a usable answer."""


class LLMClient:
    def __init__(self, http: httpx.Client, attempts: int = 3, wait: float = 0.5):
        self.http = http
        self.attempts = attempts
        self.wait = wait

    def complete(self, prompt: str) -> Completion:
        for attempt in range(1, self.attempts + 1):
            start = time.perf_counter()
            try:
                response = self.http.post("/v1/generate", json={"prompt": prompt})
            except httpx.RequestError as error:
                reason = type(error).__name__
            else:
                if response.is_success:
                    completion = Completion.model_validate_json(response.content)
                    seconds = time.perf_counter() - start
                    logger.info("answer: %d tokens in %.2fs", completion.tokens, seconds)
                    return completion
                if response.status_code not in TEMPORARY:
                    raise LLMError(f"request rejected with status {response.status_code}")
                reason = f"status {response.status_code}"
            logger.warning("attempt %d of %d failed: %s", attempt, self.attempts, reason)
            if attempt < self.attempts:
                time.sleep(self.wait * 2 ** (attempt - 1))
        raise LLMError(f"no answer after {self.attempts} attempts")
```

And the tests:

```python
# test_llm_client.py
import httpx
import pytest

from llm_client import LLMClient, LLMError


def make_client(responses):
    """A client whose server gives the prepared responses one after the other."""
    remaining = iter(responses)
    http = httpx.Client(
        base_url="https://llm.example.com",
        transport=httpx.MockTransport(lambda request: next(remaining)),
    )
    return LLMClient(http, wait=0)


OK = httpx.Response(200, json={"text": "hello", "tokens": 3})


def test_normal_answer():
    assert make_client([OK]).complete("hi").text == "hello"


def test_tries_again_when_busy():
    client = make_client([httpx.Response(503), httpx.Response(429), OK])
    assert client.complete("hi").tokens == 3


def test_gives_up_after_three_attempts():
    with pytest.raises(LLMError, match="after 3 attempts"):
        make_client([httpx.Response(503)] * 3).complete("hi")


def test_a_wrong_key_is_not_repeated():
    client = make_client([httpx.Response(401)])      # a second call would fail here
    with pytest.raises(LLMError, match="401"):
        client.complete("hi")
```

```text
....                                                                     [100%]
4 passed in 0.18s
```

Take some time to read it. The key points are:

- The `httpx.Client` comes from outside. That's why the tests work without the internet and without a key.
- `wait` is a setting. With `wait=0`, the tests don't have to wait.
- Temporary errors are repeated, and your own mistakes aren't.
- The waiting time doubles: 0.5, then 1, then 2 seconds. This gives an overloaded service time to recover.
- The log contains the number of tokens and the duration, but not the question.

---

## Common beginner mistakes

- Installing libraries without an environment, so into the Python of the whole computer.
- Committing `.venv` or `.env` to Git. If a key was in there, it isn't enough to delete it. You have to make it invalid and create a new one.
- Calling `logging.basicConfig` in several files.
- Naming your own file like a library: `logging.py`, `httpx.py`, `pydantic.py`. Then `import` finds your file instead of the library.
- Tests that depend on each other or on the order.
- Real model calls in normal tests.
- Testing only the normal case.
- Forgetting `raise_for_status()` and then wondering about a strange `KeyError` in the JSON.
- Repeating after a 400 or 401.
- Using a dataclass for data from outside and assuming that the types are right.

## Interview questions with full answers

**Question 1: How do you test code that calls an LLM?**

**Answer:** I separate two things. My own logic, such as building prompts, reading answers and handling errors, is tested with pytest and a fake model that gives fixed answers. The quality of the real answers is measured separately, with a set of test questions and a score.

**Why it matters:** Tests with a real model are slow, cost money and give a different result each time. After a while, nobody trusts them any more, and nobody runs them.

**Follow-up:** What do you test with the fake model in particular?

**Answer:** The unpleasant cases: broken JSON, an empty answer, a timeout, a 429 that works the second time. With a real model, I could hardly produce these on purpose.

---

**Question 2: A model is supposed to return JSON, but sometimes it doesn't. What do you do?**

**Answer:** I define the structure as a Pydantic model and pass its schema to the API, if the service supports structured output. I check every answer with `model_validate_json`. If there's an error, I send the message back once or twice so that the model can correct itself. After that, there's a clear error or a fallback.

**Why it matters:** The answer goes into a database or triggers an action. Without a check, wrong data would spread unnoticed.

**Follow-up:** Is an answer correct if Pydantic accepts it?

**Answer:** No. The structure is right, but the content may still be invented. That needs rules of my own, such as comparing totals, and evaluations.

---

**Question 3: Which errors do you repeat when calling an API?**

**Answer:** 429, 500, 502, 503, 504 and network errors, with a waiting time that gets longer, a bit of randomness, and a maximum number of attempts. If the answer contains a `Retry-After` header, I follow it. I don't repeat 400, 401, 403 and 404.

**Why it matters:** The first group is temporary. The second one is a mistake in the request, and that doesn't go away by waiting.

**Follow-up:** Why the randomness?

**Answer:** If a thousand programs fail at the same moment and all wait for exactly two seconds, they'll all come back at the same moment. A random addition (**jitter**) spreads them out.

---

## More interview questions, short answers

1. **Why virtual environments?** So that every project has its own library versions and they don't get in each other's way.
2. **What's a lock file for?** It records the exact version of every library, including the indirect ones. So everybody, and also the server, gets the same environment.
3. **`print` or `logging`?** Logging has levels, a time and an origin, and can be configured from outside. For anything that runs on a server, use logging.
4. **What's a fixture in pytest?** Reusable preparation for tests. A test asks for it by using its name as a parameter. With `yield`, it can also tidy up.
5. **How do you test code that calls an LLM?** I pass the model in from outside and use a fake in the tests. I test my own logic with it. I measure the quality of the answers separately with an evaluation.
6. **What does Pydantic do that a dataclass doesn't?** It checks and converts the values at runtime, gives detailed errors, and can create a JSON schema.
7. **How do you get reliable JSON from a model?** Send a schema along, check the answer with Pydantic, and if there's an error, send the message back and let it correct itself, with a limited number of attempts.
8. **Which HTTP errors do you repeat?** 429, 5xx and network errors, with a growing waiting time. Not 400, 401, 403 or 404.
9. **Why always a timeout?** Otherwise, one hanging request blocks your program forever.
10. **What's dependency injection?** A function or class receives what it needs from outside, instead of creating it itself. This makes it replaceable and testable.

## Quick self-check

1. Which file do you edit, and which never: `pyproject.toml`, `uv.lock`?
2. The level is `WARNING`. Does `logger.info("...")` appear?
3. How does pytest recognise a test?
4. What does `Ticket(title="x", priority="3").priority` give in D2?
5. Which method turns JSON text from a model into a Pydantic object?
6. The service answers 429. Try again or not? And with 422?
7. Why does the test in C7 check `calls == []`?

<details>
<summary>Answers</summary>

1. You edit `pyproject.toml` (or let `uv add` do it). uv writes `uv.lock`.
2. No. `INFO` is below `WARNING`.
3. By the name: a file `test_...py` and a function `test_...`.
4. The number `3`, because Pydantic converts the text.
5. `model_validate_json`.
6. 429 yes, after a wait. 422 no, because the request itself is wrong.
7. It proves that no expensive model call happens when nothing was found.

</details>

**Previous:** [Lesson 6](../06_decorators_generators/notes.md) · **Next:** [Lesson 8](../08_async_pandas_project/notes.md)
