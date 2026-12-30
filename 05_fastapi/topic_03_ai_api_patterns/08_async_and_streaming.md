# 8: async endpoints and streaming

**[Topic 3: Patterns for AI APIs](../README.md#topic-3-patterns-for-ai-apis)** · **Sub-topic 8 of 11** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [7: Testing APIs](../topic_02_structure_and_data/07_testing_apis.md) · **Next:** [9: Background jobs and queues](09_background_jobs_and_queues.md)

---

## Overview

An answer from a language model often takes 5 to 30 seconds. Two questions follow from this. How does a server serve many users while it's waiting? And how does a user see something before everything is finished? The first is solved by `async`, and the second by **streaming**.

**After this sub-topic you can**

- decide between `def` and `async def`
- recognise code that blocks the whole server
- stream an answer with server-sent events
- report errors in the middle of a stream
- stop the call to the model when the user leaves

**Why an AI Engineer needs it:** the same application can serve 5 users or 500, depending on whether one word is in the right place. And with streaming, the first word appears after half a second instead of the whole answer after twelve. Users experience this as a completely different product.

The basics of `async` are in [async and await](../../03_professional_python/topic_04_performance_and_data/12_async.md).

## 1. def or async def?

FastAPI accepts both, but it runs them differently:

```mermaid
flowchart TD
    R["Request"] --> Q{"How is the<br/>endpoint written?"}
    Q -->|"async def"| L["runs directly in the event loop<br/>there's only ONE per process"]
    Q -->|"def"| T["runs in a thread<br/>from a pool, about 40 threads"]
```

**How to read this diagram**

A request comes in at the top. How your function is written decides which way it takes.

1. **`async def`, left way:** the function runs directly in the event loop. There's only one of these per process, and all users share it. As long as you wait with `await`, others get their turn.
2. **`def`, right way:** FastAPI runs the function in a thread from a pool with about 40 places. If it blocks, only this one thread stands still. The 41st request has to wait.

The dangerous mixture is `async def` with a slow call that has no `await`, for example `requests.get(...)` or `time.sleep(5)`. Then the only event loop stands still, and for 5 seconds, nobody gets an answer, not even for the simple health check.

**Remember:** `async def` only if everything slow in it is called with `await`. If you aren't sure, take `def`.

- With `async def`, everything runs in a single event loop. While a function waits with `await`, others continue. But if a function blocks **without** `await`, everybody stands still.
- With `def`, FastAPI puts the function into a thread. It may block without harming the others. But there are only about 40 threads.

Let's measure it. Three endpoints each wait 0.2 seconds, and each gets 10 requests at the same time:

```python
import asyncio
import time
import httpx
from fastapi import FastAPI

app = FastAPI()

@app.get("/bad")
async def bad():
    time.sleep(0.2)               # blocks the event loop
    return "done"

@app.get("/good")
async def good():
    await asyncio.sleep(0.2)      # waits and lets others work
    return "done"

@app.get("/thread")
def thread():
    time.sleep(0.2)               # blocks only its own thread
    return "done"

async def measure():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        for path in ("/bad", "/good", "/thread"):
            start = time.perf_counter()
            await asyncio.gather(*(client.get(path) for _ in range(10)))
            print(path, round(time.perf_counter() - start, 1))

asyncio.run(measure())
# /bad 2.0
# /good 0.2
# /thread 0.2
```

`/bad` needs ten times as long, because the requests are served one after the other. With a model call of 10 seconds, the tenth user would wait 100 seconds. And `/health` wouldn't answer either, so that the load balancer would think the server is dead.

The rule:

| Your code uses | Write |
|---|---|
| Libraries with `await` (`httpx.AsyncClient`, `AsyncOpenAI`, `AsyncAnthropic`, `asyncpg`) | `async def` |
| Libraries without `await` (`requests`, `psycopg` normally, `boto3`) | `def` |
| Both mixed | `async def`, and `await run_in_threadpool(function, ...)` for the blocking part |
| Heavy calculation (local embedding model, large PDF) | Neither of them helps: a process of its own or a job ([9: Background jobs and queues](09_background_jobs_and_queues.md)) |

The most dangerous combination is `async def` with a blocking library. It works perfectly in the test with one user.

## 2. Why streaming?

A model creates its answer piece by piece. Without streaming, you collect everything and send it at the end:

```text
without:   [ 12 seconds of nothing ............................ ] the whole answer
with:      [ 0.6 s ] The | notice | period | is | 60 | days | ...
```

**How to read this diagram**

Both lines take the same time, 12 seconds. Compare what the user sees during this time.

1. **Without streaming:** 12 seconds of nothing, and then the whole answer at once. Many people think after 5 seconds that something is broken, and press the button again. Then you pay twice.
2. **With streaming:** after 0.6 seconds, the first word is there, and the others follow one by one.

The whole duration is the same. But the user starts reading after 0.6 seconds, and the model writes faster than most people read. So they hardly notice the waiting.

That's why **time to first token** is an important number for chat applications ([Tokens, cost and latency](../../06_llm_engineering/topic_01_llm_foundations/03_tokens_cost_latency.md)). It's the 0.6 in this picture.

Streaming isn't always right. If a program processes the answer, or if you have to check it completely before it's shown, wait for the whole answer.

## 3. Server-sent events

**Server-sent events** (SSE) are a simple format for this. The connection stays open, and the server sends one block of text after the other:

```text
event: token
data: {"text": "The notice"}

event: token
data: {"text": " period is 60 days."}

event: done
data: {"output_tokens": 9}

```

Each event has a type and data, and ends with an empty line. The browser understands this without additional libraries. The providers of models use the same format.

FastAPI has built-in support for it. You write a generator that delivers events:

```python
from collections.abc import AsyncIterator
from fastapi.sse import EventSourceResponse, ServerSentEvent
from fastapi.testclient import TestClient
from pydantic import BaseModel

class Ask(BaseModel):
    question: str

async def fake_model(question: str) -> AsyncIterator[str]:
    for piece in ["The notice", " period", " is 60 days."]:
        await asyncio.sleep(0.01)
        yield piece

@app.post("/ask/stream", response_class=EventSourceResponse)
async def ask_stream(data: Ask) -> AsyncIterator[ServerSentEvent]:
    async for piece in fake_model(data.question):
        yield ServerSentEvent(event="token", data={"text": piece})
    yield ServerSentEvent(event="done", data={"output_tokens": 9})

client = TestClient(app)
print(client.post("/ask/stream", json={"question": "Notice period?"}).text)
```

```text
event: token
data: {"text": "The notice"}

event: token
data: {"text": " period"}

event: token
data: {"text": " is 60 days."}

event: done
data: {"output_tokens": 9}
```

This class is still fairly new. In older projects, you'll see `StreamingResponse(generator(), media_type="text/event-stream")` with hand-written `data: ...\n\n`, or the package `sse-starlette`. The format on the wire is the same.

Why JSON in `data` and not simply the text? Because a piece can contain a line break. It would destroy the format. As JSON, it becomes `\n`.

## 4. Errors in the middle

At the beginning of the stream, the status 200 is sent. If the model breaks off after three sentences, you can no longer turn it into a 503. So the error has to be an event of its own:

```python
class ModelError(Exception):
    pass

async def unreliable_model(question: str) -> AsyncIterator[str]:
    yield "The notice period"
    raise ModelError("connection lost")

async def events(source: AsyncIterator[str]) -> AsyncIterator[ServerSentEvent]:
    text = ""
    try:
        async for piece in source:
            text += piece
            yield ServerSentEvent(event="token", data={"text": piece})
        yield ServerSentEvent(event="done", data={"characters": len(text)})
    except ModelError:
        yield ServerSentEvent(event="error", data={"code": "model_error", "message": "Please try again."})
    finally:
        print("saved:", repr(text))              # store what there is, also after an error

@app.post("/ask/unreliable", response_class=EventSourceResponse)
async def ask_unreliable(data: Ask) -> AsyncIterator[ServerSentEvent]:
    async for event in events(unreliable_model(data.question)):
        yield event

print(client.post("/ask/unreliable", json={"question": "x"}).text.strip().splitlines()[-2:])
# saved: 'The notice period'
# ['event: error', 'data: {"code": "model_error", "message": "Please try again."}']
```

The client must be able to tell three endings apart: `done` (complete), `error` (reported), and a connection that simply ends (something in between broke). Without a `done` event, half an answer looks like a whole one.

Everything that can be checked **before** the first piece should be checked before it: login, budget, length, search. There, normal status codes still work.

## 5. When the user leaves

Somebody closes the window after two sentences. The model keeps writing, and you pay for 800 tokens that nobody reads. If the connection breaks, the generator is cancelled, and `finally` runs. It's important that the call to the model is closed as well. With the clients of the providers, `async with` does this:

```python
async def stream_answer(messages):
    async with llm.messages.stream(model="...", max_tokens=500, messages=messages) as stream:
        async for text in stream.text_stream:
            yield text
    # leaving the block also closes the connection to the provider
```

Still store in `finally` what was written up to then, with the status `cancelled`. The tokens were charged after all ([the status in the table of calls](../../04_sql_and_data/topic_02_postgres_for_applications/03_tables_keys_constraints.md#7-the-tables-for-a-chat-application)).

```mermaid
sequenceDiagram
    participant B as browser
    participant S as your server
    participant M as model
    B->>S: question
    S->>M: start the stream
    M-->>S: text
    S-->>B: text
    B--xS: window closed
    S->>S: generator is cancelled, finally runs
    S--xM: close the connection, no more tokens are paid for
```

**How to read this diagram**

On the left is the browser, in the middle your server, and on the right the model. Time runs from top to bottom.

1. **The question goes through your server to the model,** and the answer flows back, piece by piece.
2. **The user closes the window.** That's the first arrow with a cross. The connection to the browser is gone.
3. **Your generator is cancelled.** Its `finally` block still runs, and that's where you tidy up.
4. **Your server closes the connection to the model.** That's the second cross. The model stops writing.

If you forget step 4, the model writes to the end for nobody, and you pay for every token of it. In the `finally` block, you should also store how far the answer had come, so that the cost of cancelled answers appears in your numbers.

## 6. What can hold up a stream

It works on your laptop, and in production everything arrives at once at the end. In between, there's something that collects:

| Culprit | Solution |
|---|---|
| nginx collects answers | Header `X-Accel-Buffering: no` (FastAPI's class sets it), or `proxy_buffering off` |
| Compression waits for enough data | Don't compress streams |
| Load balancer closes quiet connections after 60 s | Raise the time limit, or send a comment line `: ping` every 15 s |
| API gateway or Lambda | Check whether streaming is supported at all ([Amazon API Gateway](../../12_aws/topic_03_serverless_applications/11_api_gateway.md)) |

You can test it with `curl -N`. The `-N` switches off collecting in `curl` itself. If the pieces arrive one after the other there, the server is right.

## 7. SSE, WebSocket or asking again and again?

| | SSE | WebSocket | Asking repeatedly (polling) |
|---|---|---|---|
| Direction | Server to client | Both | Client asks |
| Effort | Low, normal HTTP | Higher: own protocol, own login | Very low |
| Typical use | Answer of a chat | Voice, working together live | Status of a long job |

For a chat, SSE is nearly always enough. The question is a normal `POST`, and only the answer flows. You need WebSockets when both sides want to send at any time, for example in a voice assistant that can be interrupted.

## How an AI Engineer uses this

This is the usual sequence for an answer with RAG. Notice where the database is used:

```mermaid
sequenceDiagram
    participant U as User
    participant A as API
    participant D as Database
    participant M as Model
    U->>A: POST /ask/stream
    A->>D: login, budget, search (short)
    A-->>U: 200, event "sources"
    A->>M: call with streaming
    loop every piece
        M-->>A: text
        A-->>U: event "token"
    end
    A->>D: store answer, tokens, status (short)
    A-->>U: event "done" with usage
```

**How to read this diagram**

This is the full course of a streamed answer. Time runs from top to bottom.

1. **The question arrives,** and the API does everything short first: check the login, check the budget, search the documents.
2. **The event "sources"** goes to the user immediately. They see which documents the answer will be based on.
3. **Only now does the call to the model start.**
4. **The box "every piece"** is a loop: a bit of text comes from the model and is passed on as the event "token".
5. **At the end,** the answer, the tokens and the status are stored.
6. **The event "done"** tells the browser that nothing else is coming.

Notice the word "short" next to the database. Before and after the model call, a connection is only needed for a moment. While the model is writing, none is held.

Sending the sources first is a nice trick. The user sees after half a second what the answer will be based on. The waiting feels shorter, and trust is higher.

## Common mistakes

- `async def` with `requests`, `time.sleep` or another blocking library.
- Keeping a database connection during the whole stream.
- No event for the end, and none for an error.
- Text with line breaks directly in `data:`.
- Measuring the duration in a middleware. It only sees the beginning of the stream.
- Showing model output as HTML without cleaning it, while it's still flowing. A half-finished tag, or a script from a document, can do damage there.

## Interview questions with answers

**Question 1: When do you use `async def`, and when `def`?**

**Answer:** `async def` if everything that waits is called with `await`. Then one process can wait for hundreds of model calls at the same time. `def` if I use a blocking library, because FastAPI then puts the function into a thread. The worst case is blocking code inside `async def`. It stops the event loop, and with it all other requests of this process.

**Why it matters:** The mistake appears only under load, and then looks like "the server is too small".

**Real example:** A service with `async def` and `requests` managed 6 requests per minute. After changing to `httpx.AsyncClient`, it managed several hundred on the same machine.

**Follow-up:** How do you find such places? **Answer:** With asyncio's debug mode (`PYTHONASYNCIODEBUG=1`), which reports slow steps, with a load test of 50 requests at the same time, and by watching whether `/health` becomes slow under load.

---

**Question 2: How do you stream the answer of a model to the browser? What can go wrong?**

**Answer:** With server-sent events. I check the login, limits and search first, so that errors still get a proper status. Then I pass on every piece as an event, and end with an event for "done". If the model breaks off, I send an error event, because the status has already been sent. If the user leaves, I stop the call to the model. In all cases, I store what was created and what it cost. In production, I check that no proxy collects the answer.

**Why it matters:** The good case is quickly built. The question is aimed at breaks, costs and infrastructure.

**Real example:** In a chat, the answers sometimes ended in the middle of a sentence. The load balancer closed connections after 30 seconds without data, while the model was still thinking. A ping every 15 seconds solved it.

**Follow-up:** How do you check content that's already being shown? **Answer:** I check the input beforehand and the output in sections, for example sentence by sentence, with a small delay. If the risk is high, I don't stream, and check the complete answer first.

### More questions, short answers

1. **What happens to a normal `def` endpoint?** It runs in a thread from a pool.
2. **What's time to first token?** The time until the first visible piece of the answer.
3. **Why an own event for the end?** Otherwise, a broken connection looks like a finished answer.
4. **When WebSockets?** When both sides want to send at any time, for example with voice.

## Quick revision

- `await` available: `async def`. Blocking library: `def`. Never mix them without `run_in_threadpool`.
- SSE: `event`, `data` as JSON, empty line.
- Check everything first, then begin the stream.
- Three endings: `done`, `error`, connection lost.
- `finally`: store the text, tokens and status.
- Look at proxies, compression and time limits in production.

## Quick self-check

1. An endpoint `async def` uses `boto3`. What's the problem, and what are two solutions?
2. Why can't you answer with 503 when the model fails in the middle of a stream?
3. The user closes the window. What should your server do?

<details>
<summary>Answers</summary>

1. `boto3` blocks the event loop. Write `def`, or call it with `run_in_threadpool` (or use an asynchronous library such as `aioboto3`).
2. The status was already sent with the first piece. An event of the type `error` has to report it.
3. Stop the call to the model, and store what was written so far, with the cost and the status `cancelled`.

</details>

## Resources

- [FastAPI: concurrency and async](https://fastapi.tiangolo.com/async/): explained in detail
- [FastAPI: custom responses](https://fastapi.tiangolo.com/advanced/custom-response/): streaming and others
- [MDN: server-sent events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events): the format and the browser side

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Patterns for AI APIs.

**Previous:** [7: Testing APIs](../topic_02_structure_and_data/07_testing_apis.md) · **Next:** [9: Background jobs and queues](09_background_jobs_and_queues.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2005_fastapi/topic_03_ai_api_patterns/08_async_and_streaming.md)*
