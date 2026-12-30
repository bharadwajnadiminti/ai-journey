# 5: Dependencies and project structure

**[Topic 2: Structure, data and tests](../README.md#topic-2-structure-data-and-tests)** · **Sub-topic 5 of 11** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [4: Request and response models](../topic_01_http_and_rest/04_request_and_response_models.md) · **Next:** [6: Database and pagination](06_database_and_pagination.md)

---

## Overview

Nearly every endpoint needs the same things: settings, a connection to the database, the logged-in user, a client for the model. **Dependencies** are FastAPI's way of providing them. And with a sensible structure of folders, you still find your way around with 40 endpoints.

**After this sub-topic you can**

- use `Depends` to share and exchange building blocks
- open resources at the start and close them at the end
- divide an application into routers
- use middleware for things that concern every request
- handle errors in one place

**Why an AI Engineer needs it:** the client for the model should exist once and not be created again for every request. In tests, it has to be replaced by a fake one, or every test costs money. Dependencies make both easy.

## 1. Depends

```python
from typing import Annotated
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.testclient import TestClient

app = FastAPI()
USERS = {"key-asha": {"id": 1, "name": "Asha", "role": "admin"},
         "key-ben": {"id": 2, "name": "Ben", "role": "user"}}

def current_user(x_api_key: Annotated[str | None, Header()] = None) -> dict:
    user = USERS.get(x_api_key or "")
    if user is None:
        raise HTTPException(401, "Missing or invalid API key")
    return user

CurrentUser = Annotated[dict, Depends(current_user)]

@app.get("/me")
def me(user: CurrentUser):
    return {"name": user["name"]}

client = TestClient(app)
print(client.get("/me").status_code)                                        # 401
print(client.get("/me", headers={"X-API-Key": "key-asha"}).json())          # {'name': 'Asha'}
```

`current_user` is a normal function. With `Depends(current_user)`, you say: "before you call my endpoint, run this function and give me the result". If it raises an exception, the endpoint isn't called at all.

The name for the type, `CurrentUser`, saves a lot of typing. Every endpoint that needs the user simply writes `user: CurrentUser`.

This is **dependency injection**: a function doesn't fetch what it needs. It says what it needs and gets it from outside. The benefit is that you can hand in something else in a test.

## 2. Chains of dependencies

A dependency may have dependencies itself:

```python
def admin_only(user: CurrentUser) -> dict:
    if user["role"] != "admin":
        raise HTTPException(403, "Only admins may do this")
    return user

@app.delete("/documents/{document_id}", status_code=204)
def delete_document(document_id: int, admin: Annotated[dict, Depends(admin_only)]):
    return None

print(client.delete("/documents/7", headers={"X-API-Key": "key-ben"}).status_code)     # 403
print(client.delete("/documents/7", headers={"X-API-Key": "key-asha"}).status_code)    # 204
```

```mermaid
flowchart LR
    H["Header X-API-Key"] --> U["current_user<br/>401 if unknown"]
    U --> A["admin_only<br/>403 if not an admin"]
    A --> E["delete_document"]
```

**How to read this diagram**

Somebody wants to delete a document. Before your function runs, the request goes through several checks, from left to right.

1. **The header with the API key** is read.
2. **`current_user`** looks up who this key belongs to. If it's unknown, the request ends here with 401: "I don't know who you are."
3. **`admin_only`** gets the user from the previous step and checks the role. If they aren't an admin, it ends here with 403: "I know you, but you may not do this."
4. **`delete_document`** only runs when both checks have passed.

So in your function, you don't need a single `if` for rights. It can rely on an admin being there. And you can't forget the check inside it, because it's written in the parameters.

If two dependencies need the same third one, it runs only once per request. So you can use `CurrentUser` in several places without loading the user several times.

## 3. Dependencies that clean up

With `yield` instead of `return`, a dependency works like a context manager ([Context managers](../../03_professional_python/topic_01_advanced_python/03_context_managers.md)). What comes after `yield` runs when the request is finished, even if there was an error:

```python
log = []

def get_connection():
    log.append("borrow connection")
    try:
        yield "connection"
    finally:
        log.append("give connection back")

@app.get("/count")
def count(conn: Annotated[str, Depends(get_connection)]):
    log.append("query")
    return {"count": 3}

client.get("/count")
print(log)      # ['borrow connection', 'query', 'give connection back']
```

Careful with calls to a model: the connection is lent out for the whole duration of the endpoint. If the endpoint waits 15 seconds for a model, the connection is occupied for 15 seconds. In such endpoints, hand in the **pool** and borrow a connection only for the short moments ([Transactions and locks](../../04_sql_and_data/topic_02_postgres_for_applications/05_transactions_and_locks.md)).

```mermaid
sequenceDiagram
    participant F as FastAPI
    participant D as get_session
    participant E as your endpoint
    F->>D: start, up to yield
    D-->>E: hands over the session
    E->>E: works with it
    E-->>F: result or error
    F->>D: continue after yield
    D->>D: close the session, in both cases
```

**How to read this diagram**

Time runs from top to bottom. On the left is FastAPI, in the middle your dependency `get_session`, and on the right your endpoint.

1. **FastAPI starts `get_session`,** and it runs up to `yield`. A database session is opened there.
2. **The session is handed over** to your endpoint as a parameter.
3. **Your endpoint works with it** and returns a result, or an error occurs.
4. **FastAPI continues `get_session` after `yield`,** and the session is closed.

The words "in both cases" are what matters. If you opened and closed the session in each endpoint yourself, you'd forget it at some point in one of them, or an error would jump over the closing. After a few hours, the pool is empty, and the whole API stands still.

## 4. Once for the whole application: lifespan

Some things are expensive to create and should be shared: the connection pool, the HTTP client, a loaded embedding model. They're created at the start and closed at the end:

```python
from contextlib import asynccontextmanager
from fastapi import Request

class FakeLLM:
    async def generate(self, prompt: str) -> str:
        return f"Answer to: {prompt}"
    async def close(self):
        print("client closed")

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.llm = FakeLLM()          # in real life: AsyncOpenAI(), AsyncAnthropic(), pool.open() ...
    print("ready")
    yield
    await app.state.llm.close()

service = FastAPI(lifespan=lifespan)

def get_llm(request: Request) -> FakeLLM:
    return request.app.state.llm

@service.post("/ask")
async def ask(question: str, llm: Annotated[FakeLLM, Depends(get_llm)]):
    return {"answer": await llm.generate(question)}

with TestClient(service) as web:                       # the with block runs start and end
    print(web.post("/ask?question=Leave").json())
# ready
# {'answer': 'Answer to: Leave'}
# client closed
```

Creating a new client for every request is a common mistake in AI services. Each one sets up its own connection with encryption, which costs 100 milliseconds or more. A shared client keeps connections open and uses them again.

## 5. Settings

Settings come from the environment, are checked at the start, and are read only once:

```python
import os
from functools import lru_cache
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
    llm_api_key: SecretStr
    llm_model: str = "small"
    max_question_length: int = 2000

@lru_cache
def get_settings() -> Settings:
    return Settings()

os.environ["LLM_API_KEY"] = "test-123"        # only for this example
print(get_settings())
# llm_api_key=SecretStr('**********') llm_model='small' max_question_length=2000
```

If `LLM_API_KEY` is missing, the application doesn't even start. That's what you want. A service that starts and fails with the first customer is worse.

## 6. Routers and folders

A single `main.py` becomes confusing after ten endpoints. A **router** collects endpoints that belong together:

```python
from fastapi import APIRouter

router = APIRouter(prefix="/v1/documents", tags=["documents"], dependencies=[Depends(current_user)])

@router.get("")
def list_documents():
    return {"items": []}

app.include_router(router)
print(client.get("/v1/documents").status_code)                                        # 401
print(client.get("/v1/documents", headers={"X-API-Key": "key-ben"}).json())           # {'items': []}
```

With `dependencies=[...]` on the router, all of its endpoints need a login. You can't forget it for a new one.

A structure that has proved itself for medium-sized projects:

```text
src/assistant/
  main.py              creates the app, connects routers, lifespan
  settings.py
  dependencies.py      current_user, get_llm, get_pool
  errors.py            own exceptions and their handlers
  api/
    documents.py       routes: read the request, call a service, build the answer
    conversations.py
  services/
    answering.py       the actual logic, knows nothing about HTTP
    ingestion.py
  adapters/
    llm.py             calls to the model
    search.py          vector search
    storage.py         database
tests/
```

```mermaid
flowchart LR
    A["api/<br/>HTTP in and out"] --> S["services/<br/>rules and steps"]
    S --> D["adapters/<br/>database, model, search"]
```

**How to read this diagram**

These are the three layers of the folder structure above. Read it from left to right.

1. **`api/`** speaks HTTP. It reads the request, calls a service and builds the answer. It doesn't make any decisions about the subject.
2. **`services/`** contains the rules and steps: search first, then check the budget, then ask the model.
3. **`adapters/`** talk to the outside world, that is, to the database, the model and the search.

The arrow goes in one direction only. `services/answering.py` imports nothing from FastAPI. So the same logic can also be used by a nightly job, a command line tool or an evaluation, and it can be tested without a web server. That's the greatest benefit of this structure: **your evaluation calls exactly the function that also runs in production.**

**A simple test:** if the word `HTTPException` appears in `services/`, something is in the wrong place.

## 7. Middleware

A middleware wraps every request. It's right for things that concern all endpoints: a request ID, measuring time, logging.

```python
import time
import uuid

traced = FastAPI()                  # middleware has to be added before the first request

@traced.middleware("http")
async def add_request_id(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", f"req_{uuid.uuid4().hex[:8]}")
    start = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    duration_ms = (time.perf_counter() - start) * 1000
    print(f"{request.method} {request.url.path} {response.status_code} {duration_ms:.0f}ms {request_id}")
    return response

@traced.get("/me")
def me_again():
    return {"name": "Asha"}

TestClient(traced).get("/me")
```

```text
GET /me 200 2ms req_1b7e44c0
```

For a streamed answer, this time only says how long it took until the stream **began**. If you need the whole duration, measure it inside the generator.

The order: a middleware runs around everything, and a dependency only for the endpoints that ask for it. Use a middleware for technical things, and a dependency if the endpoint needs the result or if it only concerns some endpoints.

```text
request  ->  | request ID | time | log |  ->  your endpoint
                                                   |
answer   <-  | request ID | time | log |  <--------+

Every request goes through all layers twice: once on the way in, once on the way out.
```

**How to read this diagram**

The upper line is the way in, and the lower one is the way out. The three words in the middle are three layers around your endpoint.

1. **On the way in,** the request gets an ID, the clock starts, and the log notes that something is coming.
2. **Your endpoint** does its work.
3. **On the way out,** the answer goes through the same layers in the opposite order: the log notes the status, the clock stops, and the request ID is written into the header of the answer.

It's the same idea as with a decorator, only for all the endpoints at once. You write it in one place, and it applies to 50 routes, including the ones that a colleague will add next month.

Don't put anything slow in there. Every single request has to go through it twice.

## 8. Errors in one place

The logic shouldn't know anything about HTTP. So it raises its own exceptions, and one handler translates them:

```python
from fastapi.responses import JSONResponse

class AssistantError(Exception):
    status, code = 500, "internal_error"

class BudgetExceeded(AssistantError):
    status, code = 429, "budget_exceeded"

class ModelUnavailable(AssistantError):
    status, code = 503, "model_unavailable"

errors_app = FastAPI()

@errors_app.exception_handler(AssistantError)
async def handle(request: Request, error: AssistantError):
    return JSONResponse(status_code=error.status,
                        content={"error": {"code": error.code, "message": str(error)}})

@errors_app.get("/demo")
def demo():
    raise BudgetExceeded("Your monthly budget of 100,000 tokens is used up.")

response = TestClient(errors_app).get("/demo")
print(response.status_code, response.json()["error"]["code"])     # 429 budget_exceeded
```

The endpoints stay short, without `try` and `except`, and all errors look the same.

```mermaid
flowchart LR
    A["logic raises<br/>BudgetExceeded"] --> H["one handler<br/>translates"]
    B["logic raises<br/>ModelUnavailable"] --> H
    H --> C["429 with your<br/>error format"]
    H --> D["503 with your<br/>error format"]
```

**How to read this diagram**

On the left, your logic raises errors in its own language. On the right are the answers that the client gets.

1. **`BudgetExceeded`:** the logic only says what's wrong. It doesn't know anything about status codes.
2. **The handler in the middle** translates it into a 429 with your error format.
3. **`ModelUnavailable`** becomes a 503 in the same way.

Without the handler, there'd be a `try` and `except` in every endpoint, and each one would write the error message a little differently. The people who use your API would have to deal with five different formats.

This way, there's one place. If you want to change the format or write every error into the log, you do it there and nowhere else.

## How an AI Engineer uses this

The provider of your model is down. You want to switch to a second one. With the structure above, that's a change in one place:

1. `services/answering.py` gets something with a method `generate`. Which provider is behind it doesn't matter to it.
2. In `lifespan`, a `FallbackLLM` is created that contains both clients and changes over in case of errors.
3. No endpoint and no line of the logic changes.

If you'd written `openai.chat...` directly in twelve endpoints, it would be twelve changes under time pressure.

The same place helps with tests, with a cheaper model for the test system, and with measuring: a wrapper around the client can write the tokens and the cost of every call to the log, without anybody having to remember it.

## Common mistakes

- Creating a new client or connection pool in every request.
- Calling the dependency yourself: `Depends(current_user())` with brackets. You pass the function, not its result.
- Global variables that are changed by requests. Requests run at the same time, and data of user A ends up with user B.
- SQL and prompts directly in the endpoint.
- Heavy work in a middleware. It runs for every request, including `/health`.
- Reading settings from `os.environ` in twenty places.

## Interview questions with answers

**Question 1: What's dependency injection, and what's it good for in FastAPI?**

**Answer:** A function gets what it needs from outside instead of creating it itself. In FastAPI, I declare it with `Depends`. FastAPI calls the dependency before the endpoint, passes on the result and cleans up afterwards. This way, I use login, database and model client everywhere in the same way, and in tests I replace them with `dependency_overrides`, without changing the code.

**Why it matters:** The question is about whether you can build software that can be tested and changed.

**Real example:** In the tests, a fake model replaces the real one. 200 tests run in 3 seconds and cost nothing.

**Follow-up:** How often does a dependency run? **Answer:** Once per request, even if several others use it. For something that should exist once for the whole application, I use the lifespan.

---

**Question 2: How do you structure a larger FastAPI project?**

**Answer:** In three layers. The routes only know HTTP: they read the request, call a function and build the answer. The services contain the rules and know nothing about HTTP. The adapters talk to the database, the model and the search. The imports only go inwards. Settings and shared resources are created in one place at the start.

**Why it matters:** Projects grow. If prompts, SQL and HTTP are mixed in one function, nobody dares to change it any more.

**Real example:** Because the answer logic was separate, the evaluation could call it directly with 300 questions, without a running server and with the same code as in production.

**Follow-up:** Isn't that too much for a small service? **Answer:** For five endpoints, one or two files are enough. I separate the logic from HTTP from the beginning, though, because that costs nothing. I create the folders when they're needed.

### More questions, short answers

1. **What's the lifespan for?** Creating shared resources at the start and closing them at the end.
2. **Middleware or dependency?** Middleware for technical things around all requests, dependency for what an endpoint needs.
3. **What does `yield` do in a dependency?** The part after it runs after the request, for cleaning up.
4. **How do you require a login for a whole router?** `APIRouter(dependencies=[Depends(current_user)])`.

## Quick revision

| Task | Tool |
|---|---|
| Provide something per request | `Depends(function)` |
| Provide and clean up | Dependency with `yield` |
| Once for the application | `lifespan` and `app.state` |
| Group endpoints | `APIRouter` |
| Around every request | `@app.middleware("http")` |
| Translate exceptions | `@app.exception_handler(MyError)` |
| Settings | `BaseSettings` with `lru_cache` |

## Quick self-check

1. Where do you create the HTTP client for the model provider?
2. What's wrong with `user = Depends(current_user())`?
3. Why shouldn't `services/` import anything from FastAPI?

<details>
<summary>Answers</summary>

1. In the lifespan, once. The endpoints get it through a dependency.
2. The brackets call the function immediately, when the file is loaded. It has to be `Depends(current_user)`.
3. So that the logic can also be used and tested without the web, for example in evaluations and nightly jobs.

</details>

## Resources

- [FastAPI: dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/): from simple to `yield`
- [FastAPI: bigger applications](https://fastapi.tiangolo.com/tutorial/bigger-applications/): routers and folders
- [FastAPI: lifespan events](https://fastapi.tiangolo.com/advanced/events/): start and end

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Structure, data and tests.

**Previous:** [4: Request and response models](../topic_01_http_and_rest/04_request_and_response_models.md) · **Next:** [6: Database and pagination](06_database_and_pagination.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2005_fastapi/topic_02_structure_and_data/05_dependencies_and_structure.md)*
