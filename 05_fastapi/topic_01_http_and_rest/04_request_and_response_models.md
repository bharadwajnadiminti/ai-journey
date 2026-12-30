# 4: Request and response models

**[Topic 1: HTTP and FastAPI basics](../README.md#topic-1-http-and-fastapi-basics)** · **Sub-topic 4 of 11** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [3: First FastAPI application](03_fastapi_first_app.md) · **Next:** [5: Dependencies and project structure](../topic_02_structure_and_data/05_dependencies_and_structure.md)

---

## Overview

A Pydantic model at the entrance of your API makes sure that only valid data comes in. A model at the exit makes sure that only what should be seen goes out. The second is forgotten more often, and it's the more dangerous one.

**After this sub-topic you can**

- describe requests with models, including your own rules
- use different models for input, output and the database
- prevent internal fields from leaving the API
- change the format of validation errors
- accept uploaded files and check them

**Why an AI Engineer needs it:** the length of a question decides what it costs. A question of 200,000 characters without a check is an expensive request. And the answer of your system contains things that aren't meant for the user: the prompt, scores, internal notes, passages from other documents.

## 1. Rules at the entrance

```python
from typing import Literal
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, ConfigDict, Field, field_validator

app = FastAPI()

class AskRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question: str = Field(min_length=3, max_length=2000)
    model: Literal["small", "large"] = "small"
    top_k: int = Field(default=5, ge=1, le=20)

    @field_validator("question")
    @classmethod
    def not_only_spaces(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 3:
            raise ValueError("please ask a complete question")
        return value

@app.post("/ask")
def ask(request: AskRequest):
    return {"question": request.question, "model": request.model, "top_k": request.top_k}

client = TestClient(app)
print(client.post("/ask", json={"question": "  How many days?  "}).json())
# {'question': 'How many days?', 'model': 'small', 'top_k': 5}
```

Go through the decisions:

- `max_length=2000` limits the cost and the time per request.
- `Literal` allows only certain values. If users could send any name of a model, somebody would choose the most expensive one.
- `top_k` has an upper limit for the same reason.
- `extra="forbid"` refuses unknown fields. Otherwise, a typing mistake such as `topk` would be ignored silently, and the client would wonder why the setting has no effect.
- The validator removes spaces and checks again afterwards.

```mermaid
flowchart LR
    R["request"] --> V{"does the input model<br/>accept it?"}
    V -->|"no"| E["422<br/>your function never runs,<br/>the model isn't called"]
    V -->|"yes"| F["your function"] --> O["output model<br/>lets only the listed<br/>fields through"] --> A["answer"]
```

**How to read this diagram**

A request goes through two gates, one at the entrance and one at the exit. Read it from left to right.

1. **The input model** checks whether all the fields are there and whether the values are in the allowed range.
2. **No:** the client gets a 422, and your function doesn't even start. A question with 200,000 characters is refused before it can cost anything.
3. **Yes:** your function runs with clean data.
4. **The output model** only lets the fields through that are listed in it. Perhaps your function returns a user object from the database, with the hash of the password in it. If this field isn't in the output model, it doesn't get out.

The first gate protects you from the outside world, and the second protects you from your own mistakes.

## 2. What the error looks like

```python
response = client.post("/ask", json={"question": "Hi", "top_k": "many", "topk": 3})
print(response.status_code)
for problem in response.json()["detail"]:
    print(problem["loc"], problem["msg"])
```

```text
422
['body', 'question'] String should have at least 3 characters
['body', 'top_k'] Input should be a valid integer, unable to parse string as an integer
['body', 'topk'] Extra inputs are not permitted
```

FastAPI reports **all** problems at once, with the exact place. That's friendly, because nobody has to correct and send five times.

If your API uses a uniform format for errors ([errors in one format](02_rest_design.md#4-errors-in-one-format)), you can translate these messages in one place:

```python
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, error: RequestValidationError):
    fields = {".".join(str(part) for part in p["loc"][1:]): p["msg"] for p in error.errors()}
    return JSONResponse(status_code=422, content={"error": {"code": "invalid_input", "fields": fields}})

print(client.post("/ask", json={"question": "Hi"}).json())
# {'error': {'code': 'invalid_input', 'fields': {'question': 'String should have at least 3 characters'}}}
```

Register such handlers at the top of the file, before the first request. FastAPI puts its chain together when the first request arrives, and a handler that's added later has no effect.

By default, the messages contain the original input. With passwords or personal data, that's another reason for your own format, because such answers often end up in logs.

## 3. The exit: what may be seen outside?

Suppose your function returns what's stored internally:

```python
STORED = {
    "id": "msg_1",
    "content": "Employees get 24 days.",
    "sources": [{"title": "HR policy", "path": "s3://internal-bucket/hr/policy.pdf", "score": 0.91}],
    "system_prompt": "You are ... Never mention the planned layoffs.",
    "cost_usd": 0.0031,
}

@app.get("/leaky/messages/1")
def leaky():
    return STORED

print("system_prompt" in client.get("/leaky/messages/1").json())      # True
```

Everything goes out: the prompt, the internal path, the cost. The website doesn't show it, but anybody can read it in the tab **Network** of the browser. With a model for the response, that can't happen:

```python
class Source(BaseModel):
    title: str

class MessageOut(BaseModel):
    id: str
    content: str
    sources: list[Source]

@app.get("/messages/1")
def safe() -> MessageOut:
    return STORED

print(client.get("/messages/1").json())
# {'id': 'msg_1', 'content': 'Employees get 24 days.', 'sources': [{'title': 'HR policy'}]}
```

FastAPI reads the return type and passes on only the fields that are in it, also inside the lists. If somebody adds a new field to the database next month, it stays inside until you allow it.

If the function returns something else than what the type says and your editor complains, use `@app.get("/messages/1", response_model=MessageOut)` instead of the return type. It has the same effect.

If a **required** field is missing in the response, FastAPI answers with 500. That's right. The client was promised something that isn't there, so it's your bug.

## 4. One model per direction

It's tempting to use a single class for everything. But input, output and storage have different fields:

```mermaid
flowchart LR
    A["DocumentCreate<br/>title, text"] --> B["Document in the database<br/>id, title, text, owner_id,<br/>status, content_hash, created_at"]
    B --> C["DocumentOut<br/>id, title, status, created_at"]
    D["DocumentUpdate<br/>title optional"] --> B
```

**How to read this diagram**

In the middle is the document as it's stored in the database, with all its fields. Around it are three smaller models.

1. **`DocumentCreate`:** the user may only send the title and the text. They can't choose an `owner_id`. Your code sets this from the login.
2. **`DocumentUpdate`:** only the title may be changed later, and it's optional.
3. **`DocumentOut`:** what's returned. The full text and the owner are missing here on purpose.

If you used one single model for everything, a user could send `owner_id: 7` while creating a document, and it would belong to somebody else. This mistake has a name of its own, **mass assignment**.

Three small classes look like duplicated work. But each of them answers a different question: what may come in, what may be changed, and what may go out?

```python
from datetime import datetime

class DocumentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    text: str = Field(min_length=20)

class DocumentUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)

class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)     # can also read objects, for example from SQLAlchemy
    id: int
    title: str
    status: Literal["waiting", "indexed", "failed"]
    created_at: datetime
```

If the input contained the field `owner_id`, a user could create a document in somebody else's name. This kind of mistake is called **mass assignment**, and it's in the OWASP list of the most important API risks. The owner always comes from the login and never from the body.

For changes with `PATCH`, one detail matters. Was `title` not sent, or was it sent as `null`?

```python
change = DocumentUpdate.model_validate({})
print(change.model_dump())                       # {'title': None}
print(change.model_dump(exclude_unset=True))     # {}
```

`exclude_unset=True` returns only what the client really sent. Without it, every `PATCH` would overwrite all missing fields with `None`.

## 5. Uploading files

```python
from fastapi import HTTPException, UploadFile

MAX_BYTES = 5 * 1024 * 1024

@app.post("/documents", status_code=202)
async def upload(file: UploadFile):
    if file.content_type != "application/pdf":
        raise HTTPException(415, "Only PDF files are supported.")
    content = await file.read(MAX_BYTES + 1)
    if len(content) > MAX_BYTES:
        raise HTTPException(413, "The file is larger than 5 MB.")
    if not content.startswith(b"%PDF-"):
        raise HTTPException(415, "This isn't a valid PDF file.")
    return {"name": file.filename, "bytes": len(content), "status": "waiting"}

good = {"file": ("policy.pdf", b"%PDF-1.7 ...", "application/pdf")}
fake = {"file": ("virus.pdf", b"MZ\x90\x00", "application/pdf")}
print(client.post("/documents", files=good).json())
# {'name': 'policy.pdf', 'bytes': 12, 'status': 'waiting'}
print(client.post("/documents", files=fake).status_code)      # 415
```

- The content type comes from the client, and anybody can write anything there. So also check the first bytes.
- `read(MAX_BYTES + 1)` reads at most one byte more than allowed. This is enough to recognise a file that's too big, without loading 2 GB into memory.
- Never use `file.filename` as the path for storing. It could be `../../etc/passwd`. Create a name of your own and store the original one only as text.

Large files shouldn't go through your API at all. Let the client upload them directly to S3, with a pre-signed address ([Amazon S3](../../12_aws/topic_02_storage_compute_network/04_amazon_s3.md)).

## 6. Rules that need more than the data

Pydantic checks what can be recognised from the data itself. "Does this document exist?" and "may this user see it?" are questions for the database. They belong in the endpoint or in a dependency ([5: Dependencies and project structure](../topic_02_structure_and_data/05_dependencies_and_structure.md)), with 404 or 403 as the answer, and not in a validator.

For rules between several fields, there's the `model_validator`:

```python
from pydantic import model_validator

class Period(BaseModel):
    start: datetime
    end: datetime

    @model_validator(mode="after")
    def end_after_start(self):
        if self.end <= self.start:
            raise ValueError("end must be after start")
        return self
```

## How an AI Engineer uses this

A request to a RAG system runs through several models, and each one has its own task:

```python
class Passage(BaseModel):                 # internal: from the search
    chunk_id: int
    title: str
    text: str
    score: float

class ModelReply(BaseModel):              # what we demand from the LLM (structured output)
    answer: str
    used_passages: list[int]

class AnswerOut(BaseModel):               # what the client gets
    answer: str
    sources: list[Source]

def to_response(reply: ModelReply, passages: list[Passage]) -> AnswerOut:
    used = [passages[i - 1] for i in reply.used_passages if 1 <= i <= len(passages)]
    titles = dict.fromkeys(p.title for p in used)        # without duplicates, order stays
    return AnswerOut(answer=reply.answer, sources=[Source(title=t) for t in titles])

found = [Passage(chunk_id=7, title="HR policy", text="24 days ...", score=0.91),
         Passage(chunk_id=9, title="HR policy", text="Sick leave ...", score=0.62),
         Passage(chunk_id=3, title="Travel", text="Receipts ...", score=0.31)]
reply = ModelReply(answer="24 days.", used_passages=[1, 2, 8])
print(to_response(reply, found))
# answer='24 days.' sources=[Source(title='HR policy')]
```

The model claims to have used passage 8, which doesn't exist. The conversion filters it out. Without this check, there'd be an `IndexError` and a 500 for the user. So treat the answer of a model like input from outside.

## Common mistakes

- No maximum length for texts.
- Returning database objects directly.
- A single model for input and output.
- Trusting `owner_id`, `role` or `is_admin` from the body.
- `PATCH` without `exclude_unset=True`.
- Checking a file only by its ending or its content type.

## Interview questions with answers

**Question 1: Why do you need a response model? You could simply return a dict.**

**Answer:** It works like a filter: only the fields I've allowed go out. Without it, every new field in the database is automatically public. It also documents the API, and tells me with an error if a promised field is missing.

**Why it matters:** Unintentionally exposed data is one of the most frequent security problems in APIs, and it isn't visible in the interface.

**Real example:** The user list of an application contained the password hashes for months. The website never showed them, but they were in every response.

**Follow-up:** Does this protect against every kind of leak? **Answer:** No. The text of the answer itself can also contain something confidential, for example a passage from a document that the user may not see. The permissions have to be checked before the search ([Permissions, updates and deletion](../../07_rag/topic_03_production_rag/10_permission_aware_rag.md)).

---

**Question 2: What do you check for an endpoint that passes a question on to an LLM?**

**Answer:** The length, because it determines cost and time. The model and its settings only from a fixed list. Unknown fields are refused. The user comes from the login, and their limit is checked before the call. The answer of the model is checked too, before I pass it on: is it valid, are the sources real?

**Why it matters:** Every request costs money. Missing checks at the entrance lead directly to a bill.

**Real example:** A public demo had no limit on the length. Somebody used it to have whole books translated.

**Follow-up:** Is a limit on characters enough? **Answer:** As a first protection, yes, because it's fast. For exact budgets, I count tokens and set the maximum number of output tokens as well.

### More questions, short answers

1. **What does `extra="forbid"` do?** It refuses unknown fields and thereby finds typing mistakes.
2. **What's mass assignment?** A client sets fields that it shouldn't be able to set, because the input is stored without a filter.
3. **What does `from_attributes=True` do?** The model can also be filled from objects and not only from dicts.
4. **Which status for a file that's too large?** 413.

## Quick revision

- Entrance: lengths, limits, `Literal`, `extra="forbid"`.
- Exit: always a response model.
- Separate classes for creating, changing and returning.
- The owner and the role come from the login.
- `PATCH`: `model_dump(exclude_unset=True)`.
- Files: size, first bytes, own name.
- Also check what a model answers.

## Quick self-check

1. A client sends `"Top_K": 3` and wonders why nothing changes. What would have helped?
2. Where do you check whether a document belongs to the user?
3. What happens if a required field of the response model is missing?

<details>
<summary>Answers</summary>

1. `extra="forbid"`. It would have reported the unknown field.
2. In the endpoint or in a dependency, with the database. Pydantic only knows the data of the request.
3. FastAPI answers with 500, because the server hasn't kept its own promise.

</details>

## Resources

- [FastAPI: request body](https://fastapi.tiangolo.com/tutorial/body/): from simple to nested models
- [FastAPI: response model](https://fastapi.tiangolo.com/tutorial/response-model/): filtering the output
- [FastAPI: request files](https://fastapi.tiangolo.com/tutorial/request-files/): uploads

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of HTTP and FastAPI basics.

**Previous:** [3: First FastAPI application](03_fastapi_first_app.md) · **Next:** [5: Dependencies and project structure](../topic_02_structure_and_data/05_dependencies_and_structure.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2005_fastapi/topic_01_http_and_rest/04_request_and_response_models.md)*
