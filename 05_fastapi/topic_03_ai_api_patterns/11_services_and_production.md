# 11: Services and production

**[Topic 3: Patterns for AI APIs](../README.md#topic-3-patterns-for-ai-apis)** · **Sub-topic 11 of 11** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [10: Caching with Redis](10_redis_caching.md) · **Next:** [How LLMs work (LLM engineering)](../../06_llm_engineering/topic_01_llm_foundations/01_how_llms_work.md)

---

## Overview

Your API runs on your laptop. What's missing before other people can rely on it? This sub-topic is about starting it properly, checking its health, setting time limits, and about the question of whether one application is enough or whether you should divide it into several services.

**After this sub-topic you can**

- choose the number of processes
- build health checks that help and don't do harm
- set time limits that fit together
- stop a server without breaking off requests
- weigh up a monolith against microservices

**Why an AI Engineer needs it:** AI services have special features. Requests take a long time, start-up can take a minute if a model is loaded, and the service depends on a provider that fails from time to time. The usual settings are made for fast websites and don't fit.

## 1. Starting in production

```shell
uv run fastapi run src/assistant/main.py --workers 2 --port 8000
```

Or directly with uvicorn, the program that does the work behind it:

```shell
uv run uvicorn assistant.main:app --host 0.0.0.0 --port 8000 --workers 2
```

- `--host 0.0.0.0` means "accept connections from outside". With the default `127.0.0.1`, only programs on the same computer can connect. Inside a container, this is the most frequent reason for "it's running, but I can't reach it".
- No `--reload`.
- `--workers 2` starts two processes.

**How many workers?** Each process has its own event loop and its own memory. If your service mostly waits for a model, one process can handle hundreds of requests. More are useful if it calculates a lot, and to use several processor cores. A good start is one per core.

If the service runs in containers, one process per container is usually best, and you start more containers. Then the platform can see and restart each one individually. And pay attention to memory: if every process loads an embedding model of 2 GB, four workers need 8 GB.

## 2. Health checks

A platform such as Kubernetes or a load balancer regularly asks: "are you still there?" There are two different questions:

| Question | Endpoint | If the answer is no |
|---|---|---|
| Is the process alive? (**liveness**) | `/health/live` | The container is restarted |
| Can it take requests right now? (**readiness**) | `/health/ready` | It gets no requests for a while |

```python
from fastapi import FastAPI, Response
from fastapi.testclient import TestClient

app = FastAPI()
state = {"model_loaded": False, "database_ok": True}

@app.get("/health/live")
def live():
    return {"status": "ok"}                     # checks nothing else, on purpose

@app.get("/health/ready")
def ready(response: Response):
    checks = {"model_loaded": state["model_loaded"], "database": state["database_ok"]}
    if not all(checks.values()):
        response.status_code = 503
    return checks

client = TestClient(app)
print(client.get("/health/live").status_code, client.get("/health/ready").status_code)   # 200 503
state["model_loaded"] = True
print(client.get("/health/ready").status_code)                                           # 200
```

**What doesn't belong in there:** the provider of the model. If it's down and your check reports "not ready", all of your servers are taken out of operation at once. Then users don't even get a friendly message any more, and the cached answers don't work either. If it's in the liveness check, the platform even restarts everything in a loop, although a restart solves nothing.

The rule: the check only looks at things that a restart, or another copy, would improve. You watch dependencies with monitoring.

## 3. Time limits that fit together

A request passes through several stations, and each one has its own time limit:

```mermaid
flowchart LR
    B["Browser<br/>90 s"] --> L["Load balancer<br/>75 s"] --> A["Your API<br/>60 s in total"] --> M["Model<br/>25 s per attempt"]
```

**How to read this diagram**

A request goes from left to right through four stations. Under each is how long this station waits before it gives up.

1. **The browser** waits the longest, 90 seconds.
2. **The load balancer** waits 75 seconds.
3. **Your API** allows itself 60 seconds in total.
4. **The model** gets 25 seconds per attempt. So two attempts fit into the 60 seconds, with time left for a pause and the search.

**The limits have to get shorter towards the inside.** If the load balancer gives up after 30 seconds, but your API waits 60 seconds for the model, the user sees an error while the model keeps writing and you pay for it.

If the innermost one gives up first, your API still has time to react, for example with a second attempt or an honest message.

Also count the repetitions. Three attempts of 25 seconds each plus pauses are more than 75 seconds. So it's best to give the whole request a budget of time, and before each attempt, you check how much is left:

```python
import asyncio
import time

class ModelTimeout(Exception):
    pass

async def call_with_budget(call, total: float, per_attempt: float, attempts: int = 3):
    deadline = time.monotonic() + total
    for number in range(1, attempts + 1):
        left = deadline - time.monotonic()
        if left <= 0:
            break
        try:
            async with asyncio.timeout(min(per_attempt, left)):
                return await call(number)
        except TimeoutError:
            print(f"attempt {number} took too long")
    raise ModelTimeout("no answer within the time budget")

async def slow_then_fast(number: int) -> str:
    await asyncio.sleep(0.3 if number == 1 else 0.01)
    return "24 days"

print(asyncio.run(call_with_budget(slow_then_fast, total=1.0, per_attempt=0.1)))
# attempt 1 took too long
# 24 days
```

The default of many clients is astonishing: the libraries of some model providers wait up to 10 minutes, and `requests` waits for ever. So always set it yourself.

## 4. Stopping cleanly

With every new version, old servers are stopped. The platform first sends the signal `SIGTERM`, waits (30 seconds with Kubernetes by default), and then ends the process by force. Uvicorn reacts correctly: it accepts nothing new, finishes running requests, and then runs the end of your `lifespan`.

If your answers stream for up to 60 seconds, 30 seconds aren't enough. Then raise both values: `--timeout-graceful-shutdown 90` for Uvicorn, and the waiting time of the platform to a bit more.

```mermaid
sequenceDiagram
    participant P as platform
    participant S as old server
    participant U as users
    P->>S: SIGTERM, please stop
    S->>S: accepts no new requests
    S-->>U: finishes the running answers
    S->>P: closed, before the 30 seconds are over
    Note over P,S: Anything still running after that is cut off by force
```

**How to read this diagram**

You're bringing out a new version, and the old server has to go. Time runs from top to bottom.

1. **The platform sends `SIGTERM`.** That's a polite request to stop.
2. **The old server accepts nothing new.** New requests go to the new version.
3. **It finishes the answers that have already begun.** A user whose answer is being streamed doesn't notice anything.
4. **It closes its connections and ends itself.**

The note at the bottom sets the limit: after a certain time, often 30 seconds, the platform cuts everything off by force. If your answers take up to 60 seconds, some would be broken off with every update. So set this time a little higher than your longest answer.

## 5. Protection against overload

What happens if 5,000 requests arrive at the same time? Without a limit, the server accepts all of them, the memory fills up, and it crashes. Then nobody gets an answer. It's better to refuse some at once:

```python
from contextlib import asynccontextmanager
from fastapi import HTTPException

class Gate:
    """At most `size` at the same time. Whoever comes too late is refused immediately."""
    def __init__(self, size: int):
        self.size, self.active = size, 0

    @asynccontextmanager
    async def enter(self):
        if self.active >= self.size:
            raise HTTPException(503, "Too busy", headers={"Retry-After": "5"})
        self.active += 1
        try:
            yield
        finally:
            self.active -= 1

gate = Gate(size=2)

async def handle(n: int) -> str:
    try:
        async with gate.enter():
            await asyncio.sleep(0.05)
            return f"{n}: answered"
    except HTTPException as error:
        return f"{n}: {error.status_code}"

async def rush():
    return await asyncio.gather(*(handle(n) for n in range(4)))

print(asyncio.run(rush()))        # ['0: answered', '1: answered', '2: 503', '3: 503']
```

This is called **load shedding**. A quick, honest "please in 5 seconds" is better than 60 seconds of waiting with an error at the end.

```mermaid
flowchart LR
    R["5,000 requests"] --> G{"free place?<br/>at most 100"}
    G -->|"yes"| W["is answered"]
    G -->|"no"| X["503 at once,<br/>with Retry-After"]
```

**How to read this diagram**

Suddenly, 5,000 requests arrive, but your server can only handle 100 at the same time.

1. **The diamond asks: is there a free place?**
2. **Yes:** the request is dealt with normally.
3. **No:** it gets a 503 at once. The header `Retry-After` says when it's worth trying again.

Turning somebody away sounds unfriendly. But think about the alternative: if you accepted all 5,000, they'd share the memory and the connections. All of them would get slower and slower, and in the end **nobody** would get an answer, because the server crashes.

This way, 100 people get a good answer, and the others know immediately where they stand. The other one is called an overload that spreads, and it's the way in which whole systems go down.

## 6. Monolith or microservices?

A **monolith** is one application that contains everything. With **microservices**, there are several small ones that talk to each other over the network.

| | Monolith | Microservices |
|---|---|---|
| A function call | Nanoseconds, never fails | Milliseconds, can fail |
| Release | Everything together | Each on its own |
| Transactions | Simple | Difficult, spread over several systems |
| Searching for errors | One log | Traces over many services |
| Suitable for | One team, a new product | Many teams, very different requirements |

Begin with a well-organised monolith. Separate modules inside one application bring most of the benefits without the network in between. Separate something only if there's a concrete reason:

- **Different hardware.** The embedding model needs a GPU, and the API doesn't.
- **Different load.** Processing documents needs 20 machines at night and none during the day.
- **Different teams** that get in each other's way when releasing.

In many AI products, a division into two or three has proved itself: the **API** that waits, the **workers** that process documents ([9: Background jobs and queues](09_background_jobs_and_queues.md)), and possibly a **model server** with a GPU ([Serving models with vLLM](../../14_fine_tuning_and_llmops/topic_02_llmops/06_serving_with_vllm.md)). API and workers use the same code and are only started differently.

## 7. WebSockets

If both sides should be able to send at any time, a normal request isn't enough. A **WebSocket** stays open:

```python
from fastapi import WebSocket, WebSocketDisconnect

@app.websocket("/ws")
async def chat(socket: WebSocket):
    await socket.accept()
    try:
        while True:
            message = await socket.receive_json()
            if message["type"] == "stop":
                await socket.send_json({"type": "stopped"})
            else:
                await socket.send_json({"type": "token", "text": f"You said {message['text']}"})
    except WebSocketDisconnect:
        pass

with client.websocket_connect("/ws") as ws:
    ws.send_json({"type": "question", "text": "hello"})
    print(ws.receive_json())            # {'type': 'token', 'text': 'You said hello'}
    ws.send_json({"type": "stop"})
    print(ws.receive_json())            # {'type': 'stopped'}
```

The typical use is a voice assistant, which has to be able to be interrupted. The price: the connection sticks to one server. When it's restarted, all of its connections break, and the client has to connect again. For a text chat, server-sent events are simpler ([8: async endpoints and streaming](08_async_and_streaming.md)).

## 8. Before the first real user

- [ ] All settings come from the environment, and the start fails if one is missing.
- [ ] Time limits for every call to the outside.
- [ ] Limits per user, and a maximum length for inputs.
- [ ] Errors have one format, and no internal texts go out.
- [ ] Every request has an ID that's in all logs.
- [ ] `/health/live` and `/health/ready` exist.
- [ ] Stopping doesn't break off running answers.
- [ ] Logs contain neither keys nor private content.
- [ ] There's a number for errors, duration and cost per hour that somebody looks at ([Tracing and monitoring](../../08_evals_and_observability/topic_03_evals_in_production/08_tracing_and_monitoring.md)).
- [ ] You've tried out what happens when the provider is down.

The last point costs ten minutes. Set a wrong address for the model, and look at what the user sees.

## How an AI Engineer uses this

The first load test with 100 users at the same time. The answers take 40 seconds instead of 6, and some fail with 504. The search for the cause goes like this:

1. **Is the processor busy?** No, 10 percent. So the server is waiting for something.
2. **For the model?** The trace shows that the model answers in 5 seconds as always.
3. **What happens before that?** Each request waits 30 seconds until the search begins. The connection pool has 5 connections, and each one is held during the whole answer.
4. **The correction:** borrow a connection only for the search. The duration falls to 6 seconds.
5. **The 504s?** The load balancer had a limit of 30 seconds, and the API had 60. Now they fit together.

None of the steps had anything to do with AI. That's typical: when an AI application is slow, it's surprisingly often not the model.

## Common mistakes

- `127.0.0.1` in a container.
- The provider of the model in the liveness check.
- No time limits, or limits that grow towards the inside.
- Ten microservices for a team of three.
- A load test only with `/health`. Test the real way, with a fake model that waits for 5 seconds.
- No plan for the failure of the provider.

## Interview questions with answers

**Question 1: What's the difference between liveness and readiness?**

**Answer:** Liveness asks whether the process still works. If not, it's restarted. Readiness asks whether it can take requests at the moment. If not, it only gets no traffic for a while. When a model is being loaded at the start, the process is alive but not ready. I don't include outside services such as the model provider, because a restart doesn't repair them.

**Why it matters:** A wrong health check turns a small disturbance into a complete outage.

**Real example:** A database was slow for 20 seconds. The liveness check included it, so all containers were restarted at the same time. After that, all of them connected at once, and the database really broke down.

**Follow-up:** How long do you wait at the start? **Answer:** For slow starts, there's a startup check of its own in Kubernetes. It gives the container several minutes, without making the liveness check slower.

---

**Question 2: Would you build an AI product as microservices?**

**Answer:** Not at the beginning. I start with one application with clear modules, and run the processing of documents as separate workers from the same code. A model of my own on a GPU is a service of its own, because it needs different hardware and starts slowly. I separate more only when teams or the load demand it.

**Why it matters:** The question checks whether you know the price: network, spread-out errors, several releases that have to fit together.

**Real example:** A start-up had 12 services with 4 developers. For a new field in the answer, five of them had to be changed in the right order. After merging them into three, the same change took an afternoon.

**Follow-up:** How do you prepare a later division? **Answer:** With modules that only talk to each other through a narrow interface, and that don't access each other's tables. Then a module can later become a service.

### More questions, short answers

1. **Why `0.0.0.0`?** So that the server accepts connections from outside.
2. **How should time limits be arranged?** Shorter towards the inside.
3. **What's load shedding?** Refusing some requests early so that the others are still answered.
4. **What does `SIGTERM` mean?** Please stop: accept nothing new, and finish what's running.

## Quick revision

- One process per core or per container, and never `--reload` in production.
- Liveness: is it alive? Readiness: can it work? Without outside services.
- Time budget for the whole request, limits shorter towards the inside.
- Refuse early instead of collapsing.
- Well-organised monolith first, plus workers. Divide only for a reason.
- Try out what happens when the provider is gone.

## Quick self-check

1. The container is running, but isn't reachable from outside. What do you check first?
2. Load balancer 30 s, API 60 s, model 50 s. What's wrong?
3. When does it make sense to run the embedding model as a service of its own?

<details>
<summary>Answers</summary>

1. Whether the server listens on `0.0.0.0` and not on `127.0.0.1`, and then the port.
2. The load balancer gives up first. The user sees an error, while the API and the model keep working and causing costs. The limits have to become shorter towards the inside.
3. If it needs a GPU or a lot of memory, if it's used by several applications, or if it has to be scaled differently from the API.

</details>

## Resources

- [FastAPI: deployment](https://fastapi.tiangolo.com/deployment/): from the concepts to the container
- [Uvicorn: settings](https://www.uvicorn.org/settings/): workers and time limits
- [Martin Fowler: MonolithFirst](https://martinfowler.com/bliki/MonolithFirst.html): why to begin with one application

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Patterns for AI APIs.

**Previous:** [10: Caching with Redis](10_redis_caching.md) · **Next:** [How LLMs work (LLM engineering)](../../06_llm_engineering/topic_01_llm_foundations/01_how_llms_work.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2005_fastapi/topic_03_ai_api_patterns/11_services_and_production.md)*
