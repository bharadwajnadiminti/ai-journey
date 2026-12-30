# 9: Background jobs and queues

**[Topic 3: Patterns for AI APIs](../README.md#topic-3-patterns-for-ai-apis)** · **Sub-topic 9 of 11** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [8: async endpoints and streaming](08_async_and_streaming.md) · **Next:** [10: Caching with Redis](10_redis_caching.md)

---

## Overview

Reading a document with 300 pages and embedding it takes minutes. No client waits that long, and no connection holds that long. So the API accepts the job, answers immediately, and somebody else does the work. That somebody is a **worker**, and between the two there's a **queue**.

**After this sub-topic you can**

- decide what belongs in the background
- describe a job with an ID and a status
- use `BackgroundTasks`, and explain its limits
- build a simple queue with Redis
- plan repetitions, time limits and failed jobs

**Why an AI Engineer needs it:** processing documents, evaluation runs, long reports by agents, nightly summaries: a lot in AI applications takes longer than a request may. On top of that come the limits of the providers. A queue lets you work through 10,000 documents at exactly the speed that's allowed.

## 1. Accept, work, ask

```mermaid
sequenceDiagram
    participant C as Client
    participant A as API
    participant Q as Queue
    participant W as Worker
    participant D as Database
    C->>A: POST /documents
    A->>D: job 17: waiting
    A->>Q: 17
    A-->>C: 202 {"job_id": 17}
    W->>Q: next one, please
    Q-->>W: 17
    W->>D: job 17: running
    Note over W: read, cut, embed
    W->>D: job 17: finished
    C->>A: GET /jobs/17
    A-->>C: {"status": "finished"}
```

**How to read this diagram**

A user uploads a document with 300 pages. Processing it takes minutes, and nobody can wait that long for an answer. Time runs from top to bottom.

1. **The API writes job 17 into the database,** with the status "waiting", and puts the number 17 into the queue.
2. **It answers immediately with 202 Accepted** and the ID. This takes a few milliseconds. 202 means "accepted, but not finished yet".
3. **A worker,** a separate program, takes the 17 out of the queue.
4. **It changes the status to "running",** does the work and sets it to "finished".
5. **In the meantime, the client asks** with `GET /jobs/17` how far it is.

The API and the worker never talk to each other directly. They only know the queue and the database. So you can start five workers if there's a lot to do, without changing anything in the API.

A status needs at least four values: `waiting`, `running`, `finished`, `failed`. Also store when it began, how many attempts there were, and an understandable error message. "Failed" alone doesn't help anyone.

## 2. BackgroundTasks: simple, but fragile

FastAPI can run a function after the response has been sent:

```python
from fastapi import BackgroundTasks, FastAPI
from fastapi.testclient import TestClient

app = FastAPI()
events = []

def write_audit(user: str, action: str) -> None:
    events.append(f"{user}: {action}")

@app.post("/feedback", status_code=202)
def feedback(tasks: BackgroundTasks):
    tasks.add_task(write_audit, "asha", "rated an answer")
    return {"ok": True}

print(TestClient(app).post("/feedback").status_code, events)
# 202 ['asha: rated an answer']
```

This is convenient, but the task lives in the memory of the server process. If the server is restarted, for example because of a new version, the task is gone. Nobody notices. There are no repetitions and no status either.

Use it only for things whose loss does no harm: a line in a log, clearing a cache. Processing a document isn't one of them.

## 3. A queue with Redis

A real queue lives outside your server. This is the principle, in 40 lines. The example uses `fakeredis`, so that it runs without a server:

```python
import json
import time
import fakeredis

redis = fakeredis.FakeRedis(decode_responses=True)       # in real life: redis.Redis.from_url(...)

def enqueue(document_id: int) -> int:
    job_id = redis.incr("job:next_id")
    redis.hset(f"job:{job_id}", mapping={"status": "waiting", "document_id": document_id, "attempts": 0})
    redis.lpush("queue", job_id)
    return job_id

def work_once(process, max_attempts: int = 3) -> str | None:
    job_id = redis.lmove("queue", "processing", "RIGHT", "LEFT")      # take it, but remember it
    if job_id is None:
        return None
    key = f"job:{job_id}"
    attempts = redis.hincrby(key, "attempts", 1)
    redis.hset(key, "status", "running")
    try:
        process(int(redis.hget(key, "document_id")))
        redis.hset(key, "status", "finished")
    except Exception as error:
        if attempts < max_attempts:
            redis.hset(key, "status", "waiting")
            redis.lpush("queue", job_id)                              # try again later
        else:
            redis.hset(key, mapping={"status": "failed", "error": str(error)})
            redis.lpush("dead", job_id)
    redis.lrem("processing", 1, job_id)
    return job_id

def process(document_id: int) -> None:
    if document_id == 13:
        raise ValueError("the PDF is damaged")

for document in (7, 13):
    enqueue(document)
while work_once(process):
    pass
for job in (1, 2):
    print(job, redis.hgetall(f"job:{job}"))
# 1 {'status': 'finished', 'document_id': '7', 'attempts': '1'}
# 2 {'status': 'failed', 'document_id': '13', 'attempts': '3', 'error': 'the PDF is damaged'}
```

Two details are important:

- `lmove` moves the job into a second list, `processing`. If the worker crashes, the job is still there, and somebody can put it back. If it were simply removed, it would be lost.
- After three attempts, the job lands in the list `dead`, the **dead-letter queue**. A damaged PDF doesn't get better with the tenth attempt. Without this limit, it would occupy the worker for ever.

In a real project, you don't write this yourself. You use a library.

```mermaid
flowchart LR
    A["API"] -->|"enqueue"| W["waiting list"]
    W -->|"lmove"| I["processing"]
    I -->|"worked"| F["finished"]
    I -->|"failed, attempts left"| W
    I -->|"failed 3 times"| D["dead<br/>a person looks at it"]
```

**How to read this diagram**

Follow one job through the lists. Each box is a list in Redis.

1. **The API puts it into the waiting list.**
2. **A worker moves it** with `lmove` to "processing". That's one single step, so the job is always in exactly one of the two lists. If the worker crashes now, you can see that it was being worked on.
3. **It worked:** on to "finished".
4. **It failed, and there are attempts left:** back to the waiting list. Perhaps the model was only overloaded for a moment.
5. **It failed 3 times:** into the list "dead". A person looks at it.

The last list is important. Without it, a broken PDF would go round in circles for ever, block a worker again and again, and cost money each time.

## 4. Which tool?

| Tool | Character |
|---|---|
| **Celery** | The classic. Very powerful, many settings, scheduled jobs, not built for `async` |
| **RQ** | Small and simple, with Redis |
| **arq**, **Dramatiq**, **Taskiq** | Leaner alternatives, some of them with `async` |
| **PostgreSQL as a queue** | No additional system: `FOR UPDATE SKIP LOCKED` ([how it works](../../04_sql_and_data/topic_02_postgres_for_applications/05_transactions_and_locks.md#8-the-database-as-a-queue)) |
| **Amazon SQS** | Managed, with a dead-letter queue ([Amazon SQS, SNS and EventBridge](../../12_aws/topic_03_serverless_applications/13_messaging_events.md)) |
| **Temporal**, **Step Functions** | Long processes with many steps, waiting for people, exact continuation after a crash |

With Celery, it looks like this:

```python
from celery import Celery

celery = Celery("assistant", broker="redis://localhost:6379/0")

@celery.task(bind=True, max_retries=3, acks_late=True, time_limit=600, rate_limit="100/m")
def index_document(self, document_id: int) -> None:
    try:
        run_indexing(document_id)
    except RateLimitError as error:
        raise self.retry(exc=error, countdown=2 ** self.request.retries * 10)

# in the endpoint:
index_document.delay(document_id)
```

```shell
celery -A assistant.worker worker --concurrency=4
```

The API and the worker are the same project, but two separate processes. You can start more workers without touching the API.

## 5. Every job may run twice

All common queues promise "at least once", not "exactly once". If a worker finishes the work but crashes before confirming it, the job is delivered again. So it has to be **idempotent**:

- Indexing: first delete the old chunks of the document, then insert the new ones, in one transaction.
- Sending an email: note in the database with a unique key that it's been sent.
- Adding up costs: store one row per job with the job ID as the key, instead of raising a counter.

Pass only the ID in the job and not the whole document. When the worker begins, it loads the current state. The content could have changed in the meantime, and large messages burden the queue.

## 6. Repeating properly

Not every error is worth repeating:

| Error | Repeat? |
|---|---|
| Time limit exceeded, 429, 503 | Yes, with growing pauses |
| Damaged file, invalid input | No, straight to `failed` |
| A bug in your code | No, but it needs an alarm |

The pause doubles with every attempt, plus a random part. Without chance, 500 jobs that were refused at the same moment would all come back at the same moment:

```python
import random

def pause(attempt: int, base: float = 2.0, maximum: float = 300.0) -> float:
    return random.uniform(0, min(maximum, base * 2 ** attempt))

random.seed(1)
print([round(pause(n), 1) for n in range(6)])     # [0.3, 3.4, 6.1, 4.1, 15.9, 28.8]
```

Also set a **time limit** for every job. A worker that waits for ever for an answer doesn't cause an error message. It simply disappears from the team.

## 7. Showing the progress

For a job of five minutes, "running" isn't enough. Store how far it is:

```json
{"status": "running", "step": "embedding", "done": 340, "total": 1200}
```

The client asks every two seconds. That's perfectly all right. Alternatives are a stream with server-sent events ([8: async endpoints and streaming](08_async_and_streaming.md)) or, for other servers, a **webhook**: you call an address of the client when the job is finished.

## 8. What you should watch

- **Length of the queue.** If it keeps growing, there aren't enough workers.
- **Age of the oldest job.** This number tells you more. A queue with 5,000 short jobs can be fine. If the oldest one has been waiting for 40 minutes, it isn't.
- **Number in the dead-letter queue.** Every entry is a user waiting for something that will never come.

Separate what's urgent from what isn't. If somebody imports 50,000 old documents, the single document that a user uploads right now shouldn't have to wait behind them. Two queues, `interactive` and `bulk`, with their own workers, solve this.

## How an AI Engineer uses this

A customer uploads 2,000 contracts. Your provider allows 3,000 embedding requests per minute, and the chat needs a part of that. You plan:

1. The upload creates 2,000 jobs in the queue `bulk`, each with a document ID.
2. Two workers process them. A common limit in Redis makes sure that together, they use at most 2,000 requests per minute, so that 1,000 are left for the chat.
3. Every worker combines 50 chunks in one request. This needs fewer requests than one per chunk.
4. Every document has its own status. The website shows "1,412 of 2,000 finished, 3 failed" with the reason for each failure.
5. If the provider fails, the jobs wait in the queue, with growing pauses. Nothing gets lost, and nobody has to start it again.

If the documents don't have to be ready today, you use the batch service of the provider. It takes up to a day, and often costs only half ([Caching and model routing](../../06_llm_engineering/topic_03_llm_applications/09_caching_and_model_routing.md)).

## Common mistakes

- `BackgroundTasks` for important work.
- Repeating without a limit.
- Repeating without a pause. This makes an overload worse.
- The whole content in the message instead of the ID.
- No time limit.
- Putting a job into the queue before the transaction in the database is finished. The worker is faster and doesn't find the document.

## Interview questions with answers

**Question 1: Users upload large PDFs that have to be processed. How do you build it?**

**Answer:** The client uploads the file directly to object storage. The API creates an entry with the status "waiting", puts the ID into a queue and answers with 202. Workers take the jobs, process them in steps and store the progress. Errors that go away are repeated with growing pauses, and others are marked as failed at once, with a reason. The client asks for the status. The steps are idempotent, because a job can be delivered twice.

**Why it matters:** It's one of the most common design questions for AI Engineers, because almost every RAG system needs this part.

**Real example:** Before the change, large files broke off after 30 seconds. Users tried again, and the server processed the same file three times.

**Follow-up:** How do you scale the workers? **Answer:** By the age of the oldest job or the length of the queue, and not by the processor load. The workers mostly wait for the provider, so the load stays low even when the queue is long. The upper limit is the rate limit of the provider.

---

**Question 2: What does "at least once" mean, and what follows from it for your code?**

**Answer:** The queue guarantees that every message is delivered, but possibly more than once, for example if a worker crashes before confirming. So my processing has to be idempotent. I replace instead of adding, and use unique keys for actions that must happen only once.

**Why it matters:** Whoever expects "exactly once" gets duplicated chunks, emails or bookings.

**Real example:** After a restart of the workers, some passages were in the search index twice. The assistant quoted the same source two times, and there was less room for others.

**Follow-up:** Isn't there an "exactly once"? **Answer:** Some systems offer it within their own limits. As soon as an outside service is involved, it's no longer guaranteed. In practice, "at least once" together with idempotent processing has the same effect.

### More questions, short answers

1. **What's a dead-letter queue?** A place for jobs that failed after all attempts, so that somebody can look at them.
2. **Why a random part in the pause?** So that many clients don't come back at the same moment.
3. **When is `BackgroundTasks` enough?** For small things whose loss does no harm.
4. **What do you put in the message?** The ID, not the content.

## Quick revision

- Long work: 202, ID, status, queue, worker.
- Assume that every job runs twice.
- Only repeat errors that can go away, with growing, random pauses and a maximum.
- Dead-letter queue and an alarm.
- Time limit per job.
- Separate queues for urgent and for mass jobs.
- Watch the age of the oldest job.

## Quick self-check

1. The server is restarted while a `BackgroundTask` is running. What happens?
2. A PDF is damaged. How often do you repeat?
3. Why isn't the processor load a good measure for scaling workers that call a model?

<details>
<summary>Answers</summary>

1. The task is lost, without a message and without a repetition.
2. Not at all. It's marked as failed immediately, with an understandable reason.
3. They mostly wait. The load stays low, even though the queue is growing.

</details>

## Resources

- [FastAPI: background tasks](https://fastapi.tiangolo.com/tutorial/background-tasks/): with a hint about their limits
- [Celery documentation](https://docs.celeryq.dev/): first steps and best practices
- [AWS: exponential backoff and jitter](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/): why chance helps

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Patterns for AI APIs.

**Previous:** [8: async endpoints and streaming](08_async_and_streaming.md) · **Next:** [10: Caching with Redis](10_redis_caching.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2005_fastapi/topic_03_ai_api_patterns/09_background_jobs_and_queues.md)*
