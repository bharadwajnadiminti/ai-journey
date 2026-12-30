# 7: Testing APIs

**[Topic 2: Structure, data and tests](../README.md#topic-2-structure-data-and-tests)** · **Sub-topic 7 of 11** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [6: Database and pagination](06_database_and_pagination.md) · **Next:** [8: async endpoints and streaming](../topic_03_ai_api_patterns/08_async_and_streaming.md)

---

## Overview

You can test an API without starting a server and without calling a real model. FastAPI has a **TestClient** for this, and with `dependency_overrides` you exchange the expensive parts for fakes.

**After this sub-topic you can**

- test endpoints with the `TestClient`
- replace the model, the login and the database in tests
- test errors and limits, not only the good case
- test streamed answers
- say what these tests can't tell you

**Why an AI Engineer needs it:** a test that calls a real model costs money, takes seconds and gives a different answer every time. So the code around the model is tested with a fake, quickly and exactly. Whether the answers are **good** is measured separately, with evaluations ([Why evals, and error analysis](../../08_evals_and_observability/topic_01_measuring_quality/01_why_evals.md)).

## 1. The application under test

```python
from typing import Annotated
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from pydantic import BaseModel, Field

class ModelUnavailable(Exception):
    pass

class Ask(BaseModel):
    question: str = Field(min_length=3, max_length=500)

app = FastAPI()

def get_llm():
    raise RuntimeError("the real client is created here")       # costs money, needs a key

def current_user(authorization: Annotated[str | None, Header()] = None) -> str:
    if authorization != "Bearer secret":
        raise HTTPException(401, "Please log in")
    return "asha"

@app.post("/ask")
def ask(data: Ask, user: Annotated[str, Depends(current_user)], llm=Depends(get_llm)):
    try:
        answer = llm.generate(f"Answer briefly.\n\nQuestion: {data.question}")
    except ModelUnavailable:
        raise HTTPException(503, "The model isn't available at the moment", headers={"Retry-After": "10"})
    if not answer.strip():
        raise HTTPException(502, "The model gave an empty answer")
    return {"answer": answer.strip(), "user": user}
```

## 2. The first test

```python
from fastapi.testclient import TestClient

client = TestClient(app)

def test_needs_a_login():
    response = client.post("/ask", json={"question": "How many days?"})
    assert response.status_code == 401
```

`TestClient` behaves like `httpx`: `client.get`, `client.post`, `response.json()`. But it calls the application directly in the same process. There's no port and no network, so a test takes a few milliseconds.

## 3. A fake for the model

```python
class FakeLLM:
    """Remembers the prompts and returns what it's told to."""
    def __init__(self, answer="24 days.", error=None):
        self.answer, self.error, self.prompts = answer, error, []

    def generate(self, prompt: str) -> str:
        self.prompts.append(prompt)
        if self.error:
            raise self.error
        return self.answer
```

Compared with a finished mock object, it has an advantage: everybody can read what it does. And because it remembers the prompts, you can check what would have been sent to the model.

You put it in place of the real one with `dependency_overrides`. The key is the original function, and the value is a function that delivers the replacement:

```python
import pytest

@pytest.fixture
def llm():
    fake = FakeLLM()
    app.dependency_overrides[get_llm] = lambda: fake
    app.dependency_overrides[current_user] = lambda: "asha"
    yield fake
    app.dependency_overrides.clear()          # or the next test will be surprised

def test_returns_the_answer(llm):
    response = client.post("/ask", json={"question": "How many days?"})
    assert response.status_code == 200
    assert response.json() == {"answer": "24 days.", "user": "asha"}

def test_the_question_is_in_the_prompt(llm):
    client.post("/ask", json={"question": "How many days?"})
    assert "Question: How many days?" in llm.prompts[0]
```

```mermaid
flowchart LR
    T["Test"] --> C["TestClient"] --> A["Your real application:<br/>routes, checks, logic"]
    A --> L["FakeLLM"]
    A -.->|"replaced"| R["real model"]
```

**How to read this diagram**

Your test sends a request from left to right through the whole application.

1. **`TestClient`** behaves like a browser, but it doesn't need a network.
2. **Your real application** runs: routes, checks of the data, rights and logic. Nothing of this is replaced.
3. **Only at the very end,** where the model would be called, is there a `FakeLLM`. The dotted line shows what it stands in for.

Only the outermost edge is replaced. That's a good rule for all tests: the more you replace, the less you test. If you also replaced your own service, the test would only prove that your fake works.

In FastAPI, you do the exchange with `app.dependency_overrides`. You don't have to change anything in the application.

Only the outermost edge is replaced. Everything of yours runs for real.

## 4. Testing what goes wrong

The good case usually works. The mistakes are in the other branches:

```python
@pytest.mark.parametrize("body", [
    {},                                   # nothing
    {"question": "Hi"},                   # too short
    {"question": "x" * 501},              # too long
    {"question": None},
    {"question": ["a", "list"]},
])
def test_bad_input_never_reaches_the_model(llm, body):
    response = client.post("/ask", json=body)
    assert response.status_code == 422
    assert llm.prompts == []              # and it cost nothing

def test_model_down_gives_503_with_a_hint(llm):
    llm.error = ModelUnavailable()
    response = client.post("/ask", json={"question": "How many days?"})
    assert response.status_code == 503
    assert response.headers["Retry-After"] == "10"

def test_empty_answer_is_an_error(llm):
    llm.answer = "   "
    assert client.post("/ask", json={"question": "How many days?"}).status_code == 502
```

The line `assert llm.prompts == []` is worth gold. It proves that invalid requests cause no costs.

By default, the `TestClient` passes on unexpected exceptions, so that you see the traceback in the test. If you want to check what the client would really get, use `TestClient(app, raise_server_exceptions=False)`. Then you see the 500.

## 5. Permissions: every endpoint, every role

Make a table out of who may do what. It becomes one test with many cases:

```python
@pytest.mark.parametrize(("role", "method", "path", "expected"), [
    (None,    "GET",    "/documents/1", 401),
    ("user",  "GET",    "/documents/1", 200),
    ("other", "GET",    "/documents/1", 404),     # belongs to somebody else
    ("user",  "DELETE", "/documents/1", 403),
    ("admin", "DELETE", "/documents/1", 204),
])
def test_permissions(role, method, path, expected):
    ...
```

The table can be read by people who don't program, such as the person responsible for data protection. And if you add an endpoint, you see at once which rows are missing.

## 6. With a real database

For queries, a fake isn't enough. An in-memory dict can't tell you that a join is wrong or that a constraint is missing. So test the SQL against a real PostgreSQL, the same version as in production:

- Start one in a container, either with Docker Compose or from the tests with the library **testcontainers**.
- Run the migrations, so that these are tested too.
- Run each test in a transaction that's taken back at the end. Then the tests don't influence each other.

SQLite as a replacement seems convenient, but it behaves differently: other types, no `jsonb`, no vectors, other locks. It's good for examples, but not as proof that your queries are right.

Many fast tests with fakes, and a few dozen with a real database: this mixture has proved itself.

## 7. Testing streams

```python
from fastapi.responses import StreamingResponse

@app.get("/stream")
def stream():
    def parts():
        for word in ["24 ", "days", "."]:
            yield f"data: {word}\n\n"
        yield "data: [DONE]\n\n"
    return StreamingResponse(parts(), media_type="text/event-stream")

def test_stream_ends_with_done():
    with client.stream("GET", "/stream") as response:
        assert response.headers["content-type"].startswith("text/event-stream")
        lines = [line for line in response.iter_lines() if line]
    assert lines[-1] == "data: [DONE]"
    assert "".join(line.removeprefix("data: ") for line in lines[:-1]) == "24 days."
```

Also test what happens when the model breaks off in the middle. Then the status 200 has long since been sent, and the error has to be reported inside the stream ([8: async endpoints and streaming](../topic_03_ai_api_patterns/08_async_and_streaming.md)).

## 8. Asynchronous tests

The `TestClient` can also call `async` endpoints. You need an asynchronous test only if the test itself has to `await` something, for example to send ten requests at the same time:

```python
import asyncio
import httpx
import pytest

@pytest.mark.anyio
async def test_ten_at_once():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        answers = await asyncio.gather(*(client.get("/health") for _ in range(10)))
    assert all(a.status_code == 200 for a in answers)
```

## How an AI Engineer uses this

A colleague shortens the system prompt and by mistake deletes the line with the passages. All tests are green, and the assistant now answers from its general knowledge instead of from the documents. Which test would have noticed?

```python
def build_prompt(question: str, passages: list[str]) -> str:
    context = "\n".join(f"[{n}] {p}" for n, p in enumerate(passages, start=1))
    return f"Answer only from the passages.\n\n{context}\n\nQuestion: {question}"

def test_prompt_contains_rules_passages_and_question():
    prompt = build_prompt("How many days?", ["24 days of leave.", "Closed on Sunday."])
    assert "only from the passages" in prompt
    assert "[1] 24 days of leave." in prompt and "[2] Closed on Sunday." in prompt
    assert prompt.rstrip().endswith("Question: How many days?")

test_prompt_contains_rules_passages_and_question()
```

This test checks the **structure** of the prompt: is everything in it that has to be? It doesn't check whether the wording is good. Don't compare the whole text either, or every changed comma will turn the test red, and people will get used to adapting tests without thinking.

So there are three levels, and each answers its own question:

| Level | Question | How often |
|---|---|---|
| Tests with a fake model | Does my code do the right thing? | With every change, seconds |
| A few calls to the real model | Is the connection still working, is the format right? | Daily or before a release |
| Evaluation | Are the answers good? | With every change to a prompt, model or search |

## Common mistakes

- Tests that call the real model. They're slow, cost money and fail at random.
- Not clearing `dependency_overrides`. Then the result depends on the order of the tests.
- Testing only the good case.
- Replacing so much that in the end only the fake is tested.
- Checking the exact text of an answer from a real model.

## Interview questions with answers

**Question 1: How do you test an API that calls an LLM?**

**Answer:** I replace the client of the model through the dependency, with a fake that remembers the prompts and returns fixed answers or errors. With this, I test the checks of the input, the login, the structure of the prompt, the processing of the answer and all errors: timeout, limit, empty or invalid answer. In addition, there are a few tests with the real model that check the connection. The quality of the answers is measured by a separate evaluation.

**Why it matters:** Many people mix up two questions: "does the code work?" and "is the answer good?". They need different tools.

**Real example:** Because the errors were tested with a fake, a team noticed before the release that a refused answer of the model caused a 500.

**Follow-up:** How do you notice when the provider changes its format? **Answer:** With a daily test against the real API and with monitoring in production. The fake can't show this, because it only knows what I've taught it.

---

**Question 2: What do you replace in a test, and what not?**

**Answer:** I replace what's outside my control: the model, payment services, the time, chance. I don't replace my own code, because that's what I want to test. The database I replace only in tests of the logic. For queries, I use a real one in a container.

**Why it matters:** Tests with too many replacements are green even when nothing works. Tests with too few are slow and unreliable.

**Real example:** A test replaced the function for the search, the prompt and the model. It then only checked that three fakes were called in the right order.

**Follow-up:** How do you recognise a useless test? **Answer:** I build in a mistake on purpose. If the test stays green, it isn't testing what it claims to.

### More questions, short answers

1. **What does `dependency_overrides` do?** It replaces a dependency with another function, without changing the application.
2. **Why a fake instead of a mock?** It's readable, remembers what happened, and behaves like the real thing.
3. **How do you test the 500?** `TestClient(app, raise_server_exceptions=False)`.
4. **Why isn't SQLite enough as a replacement for PostgreSQL?** Types, locks, JSON and vectors behave differently.

## Quick revision

- `TestClient(app)`: no server, no network.
- Replace: `app.dependency_overrides[get_llm] = lambda: fake`, and clear it afterwards.
- For every endpoint: good case, bad input, no login, wrong user, model failed.
- Check that invalid requests don't reach the model.
- Check the structure of the prompt, not the exact wording.
- Real database for SQL, evaluation for quality.

## Quick self-check

1. Why does the fixture end with `dependency_overrides.clear()`?
2. A test checks `assert response.json()["answer"] == "Employees get 24 days."` with the real model. What do you think of it?
3. Which test proves that a question that's too long costs nothing?

<details>
<summary>Answers</summary>

1. The replacement would otherwise also apply in the following tests.
2. It will fail at random, because the model words things differently each time. Check facts ("24" is in it) and do it in the evaluation.
3. One that sends it, expects 422, and checks that the fake has received no prompt.

</details>

## Resources

- [FastAPI: testing](https://fastapi.tiangolo.com/tutorial/testing/): the TestClient
- [FastAPI: testing dependencies with overrides](https://fastapi.tiangolo.com/advanced/testing-dependencies/): replacing
- [testcontainers for Python](https://testcontainers-python.readthedocs.io/): a real database for tests

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Structure, data and tests.

**Previous:** [6: Database and pagination](06_database_and_pagination.md) · **Next:** [8: async endpoints and streaming](../topic_03_ai_api_patterns/08_async_and_streaming.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2005_fastapi/topic_02_structure_and_data/07_testing_apis.md)*
