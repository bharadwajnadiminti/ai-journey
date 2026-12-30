# 3: First FastAPI application

**[Topic 1: HTTP and FastAPI basics](../README.md#topic-1-http-and-fastapi-basics)** · **Sub-topic 3 of 11** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [2: REST design](02_rest_design.md) · **Next:** [4: Request and response models](04_request_and_response_models.md)

---

## Overview

**FastAPI** turns normal Python functions into a web API. You write the types of the parameters, and FastAPI takes care of the rest: it reads the request, checks it, converts it, and creates a page with documentation on which everything can be tried out.

**After this sub-topic you can**

- write and start a first application
- use path parameters, query parameters and headers
- return errors with the right status
- find your way around the automatic documentation
- explain what Uvicorn and ASGI are

**Why an AI Engineer needs it:** FastAPI is the usual way to make a model or a RAG system available to others. It's built on type hints ([Type hints](../../03_professional_python/topic_01_advanced_python/04_type_hints.md)) and Pydantic ([Pydantic](../../03_professional_python/topic_03_testing_and_design/09_pydantic.md)), and it's good at waiting for many slow model calls at the same time.

## 1. The smallest application

```shell
uv init assistant-api
cd assistant-api
uv add "fastapi[standard]"
```

```python
from fastapi import FastAPI

app = FastAPI(title="Assistant API")

@app.get("/health")
def health():
    return {"status": "ok"}
```

Save it as `main.py` and start it:

```shell
uv run fastapi dev main.py
```

The API is now running at `http://127.0.0.1:8000`. Open `/health` in the browser, and you'll see the JSON. After every change to the file, the server restarts by itself. That's what `dev` is for. In production, you use `fastapi run`.

What happened:

- `app` is the application.
- `@app.get("/health")` is a decorator ([Decorators](../../03_professional_python/topic_01_advanced_python/02_decorators.md)). It registers the function: "for `GET /health`, call this".
- The returned dict becomes JSON automatically, with the status 200.

## 2. Path parameters

```python
CONVERSATIONS = {
    1: {"id": 1, "title": "Leave", "department": "hr"},
    2: {"id": 2, "title": "VPN", "department": "it"},
}

@app.get("/conversations/{conversation_id}")
def get_conversation(conversation_id: int):
    return CONVERSATIONS[conversation_id]
```

The name in curly brackets is the name of the parameter. The type `int` isn't decoration. FastAPI converts the text from the address into a number, and refuses anything that isn't one.

For trying things out in these notes, we use the `TestClient`. It calls the application directly, without a server:

```python
from fastapi.testclient import TestClient

client = TestClient(app)
print(client.get("/conversations/1").json())
# {'id': 1, 'title': 'Leave', 'department': 'hr'}

response = client.get("/conversations/abc")
print(response.status_code)            # 422
print(response.json()["detail"][0]["msg"])
# Input should be a valid integer, unable to parse string as an integer
```

You didn't write a single line for this check.

## 3. Errors with the right status

What about conversation 99? `CONVERSATIONS[99]` raises a `KeyError`, and the client gets a 500, as if the server were broken. But it was the request that asked for something that doesn't exist. So you say it explicitly:

```python
from fastapi import HTTPException

@app.get("/v2/conversations/{conversation_id}")
def get_conversation_v2(conversation_id: int):
    conversation = CONVERSATIONS.get(conversation_id)
    if conversation is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conversation

response = client.get("/v2/conversations/99")
print(response.status_code, response.json())
# 404 {'detail': 'Conversation not found'}
```

`raise`, not `return`. The exception ends the function immediately, even deep inside another function.

## 4. Query parameters

Every parameter that doesn't appear in the path is looked for in the query, so behind the `?`:

```python
from typing import Annotated
from fastapi import Query

@app.get("/conversations")
def list_conversations(
    department: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100, description="How many at most")] = 20,
):
    items = [c for c in CONVERSATIONS.values() if department in (None, c["department"])]
    return {"items": items[:limit]}

print(client.get("/conversations?department=it").json())
# {'items': [{'id': 2, 'title': 'VPN', 'department': 'it'}]}
print(client.get("/conversations?limit=5000").status_code)      # 422
```

- A default value makes the parameter optional. Without one, it's required.
- `Annotated[int, Query(ge=1, le=100)]` adds rules: at least 1, at most 100. `Annotated` attaches additional information to a type, without changing the type itself.
- `description` appears in the documentation.

The limit of 100 isn't pedantry. Without it, anybody can request a million rows.

For headers, it works the same way:

```python
from fastapi import Header

@app.get("/whoami")
def whoami(user_agent: Annotated[str | None, Header()] = None):
    return {"client": user_agent}

print(client.get("/whoami", headers={"User-Agent": "my-script"}).json())   # {'client': 'my-script'}
```

HTTP names contain hyphens, and Python names can't. FastAPI translates `user_agent` into `User-Agent`.

## 5. Sending data: the body

If a parameter is a Pydantic model, FastAPI takes it from the body:

```python
from pydantic import BaseModel, Field

class Question(BaseModel):
    text: str = Field(min_length=3, max_length=2000)
    language: str = "en"

@app.post("/questions", status_code=201)
def ask(question: Question):
    return {"answer": f"You asked: {question.text}", "language": question.language}

response = client.post("/questions", json={"text": "How many days of leave?"})
print(response.status_code, response.json())
# 201 {'answer': 'You asked: How many days of leave?', 'language': 'en'}
```

[4: Request and response models](04_request_and_response_models.md) goes into this in detail. For now, remember where the values come from:

| Declared as | Comes from |
|---|---|
| Name appears in the path | Path |
| Simple type (`int`, `str`, `bool`) | Query |
| Pydantic model | Body |
| `Header()`, `Cookie()`, `File()` | What it says |

**Where does each value come from?**

```text
POST /conversations/42/messages?stream=true          body: {"text": "Hi"}
                    |              |                        |
@app.post("/conversations/{conversation_id}/messages")      |
def add(conversation_id: int,      stream: bool = False,    message: MessageIn)
        name is in the path        not in the path: query   Pydantic model: body
```

**How to read this diagram**

The upper line is what the client sends. Below it is your function. The lines connect each value with the parameter that it ends up in.

1. **`42` stands in the path.** The path contains `{conversation_id}`, and the function has a parameter with the same name. So FastAPI takes the value from there and turns it into an int.
2. **`stream=true` stands after the question mark.** The name `stream` doesn't appear in the path, and it's a simple type. So FastAPI looks for it in the query.
3. **The body with the text** goes to `message`, because its type is a Pydantic model.

So you never say explicitly where something comes from. FastAPI works it out from the name and the type. If a value ends up as "field required" although you sent it, then compare the spelling of the names first.

## 6. The automatic documentation

Open `http://127.0.0.1:8000/docs`. FastAPI has built a page from your types. Every endpoint is listed there, with its parameters and rules, and with **Try it out**, you can send real requests.

Behind it is a file in the **OpenAPI** format, which you'll find at `/openapi.json`. Other programs can read it too: tools create client code from it, tests can be derived from it, and agents can get their tools from it.

For the page to be useful, give your functions a docstring and your fields a description:

```python
@app.get("/documents/{document_id}", tags=["documents"], summary="Get a document")
def get_document(document_id: int):
    """Returns the metadata. The content is available at /documents/{id}/content."""
    return {"id": document_id}
```

Decide whether the documentation should be public in production. With `FastAPI(docs_url=None, redoc_url=None, openapi_url=None)`, you switch it off.

## 7. What's running there?

```mermaid
flowchart LR
    C["Client"] -->|"HTTP"| U["Uvicorn<br/>the server: connections, HTTP"]
    U -->|"ASGI"| F["FastAPI<br/>routes, checks, docs"]
    F --> S["Starlette<br/>requests, responses, streaming"]
    F --> P["Pydantic<br/>checks data"]
    F --> Y["your function"]
```

**How to read this diagram**

When you start your app, several programs work together. Follow a request from left to right.

1. **The client** sends it over the network.
2. **Uvicorn** is the server. It accepts the connection and understands HTTP.
3. **FastAPI** gets the request, looks for the matching function and creates the docs.
4. **Behind it are three helpers:** Starlette does the basic work with requests and streaming, Pydantic checks the data, and at the end your function runs.

You only write the last box. But the names appear in error messages, and then it helps to know who does what. "Address already in use" comes from Uvicorn: the port is taken. A 422 comes from Pydantic: the data doesn't fit. And a 500 nearly always comes from your function.

FastAPI itself can't accept network connections. **Uvicorn** does this. The two talk to each other through an agreed interface called **ASGI**. The older interface, WSGI, handles one request per worker from start to finish. ASGI allows a single process to wait for many requests at once, and also supports streaming and WebSockets. For AI applications, that's exactly what's needed, because they spend most of their time waiting for a model ([8: async endpoints and streaming](../topic_03_ai_api_patterns/08_async_and_streaming.md)).

## How an AI Engineer uses this

You have a function `answer(question)` that already works in a notebook. A colleague wants to use it from the website. This is a sensible first version:

```python
import time
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

api = FastAPI(title="HR assistant", version="1.0.0")

KNOWLEDGE = {"leave": ("Employees get 24 days of paid leave.", "hr_policy.pdf"),
             "notice": ("The notice period is 60 days.", "contract.pdf")}

class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500, examples=["How many days of leave?"])

class AskResponse(BaseModel):
    answer: str
    source: str
    duration_ms: int

@api.get("/health")
def health():
    return {"status": "ok"}

@api.post("/v1/ask")
def ask(request: AskRequest) -> AskResponse:
    """Answers a question about HR topics and names the source."""
    start = time.perf_counter()
    for keyword, (answer, source) in KNOWLEDGE.items():
        if keyword in request.question.lower():
            duration = int((time.perf_counter() - start) * 1000)
            return AskResponse(answer=answer, source=source, duration_ms=duration)
    raise HTTPException(status_code=404, detail="I found nothing about this question.")

web = TestClient(api)
print(web.post("/v1/ask", json={"question": "How many days of leave?"}).json()["source"])  # hr_policy.pdf
print(web.post("/v1/ask", json={"question": "Hi"}).status_code)                            # 422
```

The search is a toy, but the shape is right: a check of the input, a described answer, a health endpoint, a version in the address. Later, you replace the content of `ask` without the website noticing.

Whether "nothing found" should be a 404 is debatable. Many prefer a 200 with `"answer": null` and a reason, because the request itself was all right. Decide once, and stay with it.

## Common mistakes

- `return HTTPException(...)` instead of `raise`. The client gets a 200 with strange content.
- Two routes in the wrong order: `/documents/{id}` before `/documents/latest`. Then "latest" is treated as an ID. Put the fixed address first.
- `fastapi dev` or `--reload` in production.
- Business logic directly in the endpoint. Put it into functions of its own that can be tested without the web.
- Naming your own file `fastapi.py`. Then `import fastapi` imports your file.

## Interview questions with answers

**Question 1: Why FastAPI and not Flask or Django?**

**Answer:** FastAPI checks requests with the help of type hints, creates the documentation by itself and is built for `async`, which fits calls to models. Flask is smaller and older, and you add much of this yourself. Django brings a lot along, such as an admin interface, an ORM and user accounts, and is strong for complete web applications. For an API around a model, FastAPI is my first choice.

**Why it matters:** The interviewer wants to hear reasons that have to do with the task.

**Real example:** A service with 200 users waiting at the same time for answers from a model ran on FastAPI with a single process. With a server that blocks one worker per request, it would have needed 200 workers.

**Follow-up:** Does FastAPI make the model faster? **Answer:** No. The time is spent in the model. FastAPI only makes sure that waiting costs hardly anything.

---

**Question 2: What happens between the arrival of a request and the call of your function?**

**Answer:** Uvicorn accepts the connection and reads the HTTP request. FastAPI looks for the matching route by method and path. Then it collects the parameters from the path, query, headers and body, converts them and checks them with Pydantic. If something is wrong, it answers with 422, and my function isn't called at all. Otherwise, it runs the dependencies and then my function, and turns the return value into JSON.

**Why it matters:** Whoever knows this chain knows where to look when something doesn't arrive.

**Real example:** An endpoint "didn't work", and there was nothing in the log of the function. The reason was a 422, because the client sent `max_tokens` as text with a unit.

**Follow-up:** How does FastAPI decide whether a parameter comes from the path or the query? **Answer:** If its name is in the path, from there. Simple types otherwise come from the query, and Pydantic models from the body.

### More questions, short answers

1. **What's ASGI?** The interface between a web server and an asynchronous Python application.
2. **Where do the docs come from?** From the type hints and Pydantic models, through OpenAPI.
3. **What does 422 mean in FastAPI?** The input didn't pass the check.
4. **What's Uvicorn?** The server that accepts the connections and calls the application.

## Quick revision

| Task | Code |
|---|---|
| Application | `app = FastAPI()` |
| Route | `@app.get("/path/{id}")` |
| Query with rules | `limit: Annotated[int, Query(ge=1, le=100)] = 20` |
| Body | Parameter with a Pydantic model |
| Error | `raise HTTPException(status_code=404, detail="...")` |
| Other success code | `@app.post("/x", status_code=201)` |
| Start | `uv run fastapi dev main.py` |
| Documentation | `/docs` |

## Quick self-check

1. Where does FastAPI look for `page` in `def list_items(page: int = 1)`?
2. What does the client get if your function raises a `KeyError`?
3. Why should `/documents/latest` come before `/documents/{id}`?

<details>
<summary>Answers</summary>

1. In the query: `?page=2`.
2. A 500. Raise an `HTTPException` with 404 instead if something wasn't found.
3. Routes are checked in order. Otherwise, "latest" would be taken as the ID.

</details>

## Resources

- [FastAPI: first steps](https://fastapi.tiangolo.com/tutorial/first-steps/): the official tutorial, very well written
- [Uvicorn](https://www.uvicorn.org/): the server
- [OpenAPI](https://www.openapis.org/): the format behind the documentation

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of HTTP and FastAPI basics.

**Previous:** [2: REST design](02_rest_design.md) · **Next:** [4: Request and response models](04_request_and_response_models.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2005_fastapi/topic_01_http_and_rest/03_fastapi_first_app.md)*
