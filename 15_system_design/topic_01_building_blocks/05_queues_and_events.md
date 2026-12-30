# 5: Queues and events

**[Topic 1: Building blocks](../README.md#topic-1-building-blocks)** · **Sub-topic 5 of 11** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [4: Caching strategies](04_caching_strategies.md) · **Next:** [6: Reliability](06_reliability.md)

---

## Overview

If a service calls another one directly, it waits for it, and falls over with it. A **queue** in between decouples the two: one puts in, the other takes out when it has time. In this sub-topic, you learn queues, streams and events, why messages sometimes arrive twice, and what happens if more comes in than goes out.

**After this sub-topic you can**

- decide when something goes through a queue
- distinguish queue, publish/subscribe and stream
- explain delivery guarantees and write idempotent recipients
- handle back pressure and failed messages
- divide a longer process into steps that can be repeated

**Why an AI Engineer needs it:** reading documents in, creating embeddings, evaluating nightly, agents that run for minutes: practically everything outside the chat window runs through queues.

## 1. Direct or through a queue?

```mermaid
flowchart LR
    subgraph Direct
        A1["API"] -->|"waits 40 s"| B1["Processing"]
    end
    subgraph Queue
        A2["API"] -->|"5 ms"| Q["Queue"] --> B2["Worker 1"]
        Q --> C2["Worker 2"]
    end
```

**How to read this diagram**

The upper box is a direct call, and the lower one goes through a queue.

1. **Direct:** the API calls the processing and waits 40 seconds. The user waits too. If the processing fails, everything is lost.
2. **Queue:** the API only puts the work down, and that takes 5 milliseconds. The user gets an answer immediately: "we're working on it".
3. **The workers** take the work when they have time.

**Advantages:** the API answers immediately. Peaks are smoothed out. If the worker fails, the work remains. More workers = more throughput.

**Price:** the result comes later, so the user needs a status. Mistakes are harder to find. One more system. Messages can arrive twice or in a different order.

**Rule:** does the user need the result to carry on? Directly. Otherwise, queue. How to implement it with Python is in [Background jobs and queues](../../05_fastapi/topic_03_ai_api_patterns/09_background_jobs_and_queues.md).

## 2. Three kinds

| | Queue | Publish/subscribe | Stream |
|---|---|---|---|
| Idea | To-do list | Newsletter | Diary |
| Who gets a message? | One of the workers | All subscribers | Everybody who reads, at their own pace |
| After processing | Deleted | Gone | Stays for days |
| Read again | No | No | Yes |
| Examples | SQS, RabbitMQ | SNS, EventBridge, Redis Pub/Sub | Kafka, Kinesis, Redis Streams |
| For | "Do this" | "This has happened" | Much data, several evaluations, replaying |

A **command** ("process document 42") has one addressee. An **event** ("document 42 has been uploaded") has none: the sender doesn't know who's interested. With events, a new part of the system can be connected without changing the old one: today the index, tomorrow the statistics, the day after an agent. The AWS building blocks are in [Amazon SQS, SNS and EventBridge](../../12_aws/topic_03_serverless_applications/13_messaging_events.md).

Begin with a queue. PostgreSQL with `FOR UPDATE SKIP LOCKED` is also one, and is enough for thousands of jobs a minute.

```mermaid
flowchart LR
    subgraph Q["queue"]
        M1["message"] --> W1["one of the<br/>workers"]
    end
    subgraph P["publish/subscribe"]
        M2["message"] --> A2["billing"]
        M2 --> B2["search index"]
    end
    subgraph S["stream"]
        L["1 2 3 4 5 6 7"] -->|"has got to 7"| A3["reader A"]
        L -->|"still at 3"| B3["reader B"]
    end
```

**How to read this diagram**

All three transport messages. The difference is who gets a message and what happens to it afterwards.

1. **Queue:** exactly **one** of the workers gets the message, and then it's gone. For work that has to be done once, such as "read in document 17".
2. **Publish/subscribe:** **everyone** who's interested gets a copy. For news, such as "an order was placed". Billing and the search index both need it, and the sender doesn't know either of them.
3. **Stream:** the messages stay there in order. Each reader has a place of its own and can also start again from the beginning. For data that you might want to evaluate again later.

A simple question for deciding: is it a **task**, a **piece of news** or a **record**?

## 3. Once, at least once, at most once

A worker takes a message, does the work, and crashes **before** confirming it. The queue doesn't know whether the work was done. Two possibilities:

- **At most once**: don't repeat. Something may be lost.
- **At least once**: repeat. Something may happen twice. **This is the normal case.**

"Exactly once" across system boundaries doesn't exist. What you build is: at least once, **plus** a recipient for whom repeating doesn't matter (**idempotent**).

```python
import random

def run(idempotent, n=1000, crash=0.1, seed=0):
    rng, queue, billed, done = random.Random(seed), list(range(n)), 0, set()
    while queue:
        job = queue.pop(0)
        if idempotent and job in done: continue                     # already done, just confirm
        billed += 1; done.add(job)                                  # both in one database transaction
        if rng.random() < crash: queue.append(job)                  # crashed before confirming: it comes again
    return len(done), billed

print("without a check:", run(False), "(jobs, carried out)")
print("idempotent     :", run(True))
```

```text
without a check: (1000, 1128) (jobs, carried out)
idempotent     : (1000, 1000)
```

How to become idempotent:

- **Set instead of add**: `status = 'done'` can be repeated any number of times, `count + 1` can't.
- **Natural key**: the file's hash is the ID, so inserting a second time does nothing (`ON CONFLICT DO NOTHING`).
- **Remember**: a table with processed message IDs, in the same transaction as the work.
- **Outwards**: give a payment provider or e-mail service the same idempotency key.

A model call is a special case: repeating does no damage, but costs money, and the answer is different. So first check whether the result is already there.

## 4. Visibility, retries, and a place for hopeless cases

While a worker processes a message, it's **invisible** to others, for example for 60 seconds. If no confirmation comes, it appears again. If the work takes longer than this time, a second worker begins the same thing! So choose the time generously, or extend it while working.

Some messages will never succeed: a damaged PDF crashes the worker every time. After 3 to 5 attempts, such a message goes into the **dead letter queue** (DLQ). There, somebody looks at it, repairs the mistake, and sends it back in.

```python
from collections import deque

def process(message):
    if message == "damaged.pdf": raise ValueError("no text")
    if message == "rate-limited.pdf" and attempts[message] < 3: raise TimeoutError("429")
    return "ok"

queue, dead, attempts, log = deque(["a.pdf", "damaged.pdf", "rate-limited.pdf", "b.pdf"]), [], {}, []
while queue:
    m = queue.popleft(); attempts[m] = attempts.get(m, 0) + 1
    try:
        process(m); log.append(f"{m} done at attempt {attempts[m]}")
    except TimeoutError:
        queue.append(m)                                             # temporary: later, with growing waiting time
    except ValueError as error:
        dead.append((m, str(error))) if attempts[m] >= 2 else queue.append(m)
print(*log, sep="\n"); print("dead letter queue:", dead)
```

```text
a.pdf done at attempt 1
b.pdf done at attempt 1
rate-limited.pdf done at attempt 3
dead letter queue: [('damaged.pdf', 'no text')]
```

An alarm on "DLQ isn't empty" is one of the most useful of all. Without one, documents disappear quietly.

```mermaid
flowchart LR
    Q["queue"] --> W["worker: message<br/>is invisible"]
    W -->|"confirmed"| D["deleted"]
    W -->|"no confirmation"| N{"attempts?"}
    N -->|"fewer than 5"| Q
    N -->|"5"| X["dead letter queue:<br/>a person looks at it"]
```

**How to read this diagram**

Follow a message that causes problems.

1. **A worker takes it.** It isn't deleted yet, only invisible to the others.
2. **It confirms:** done, and the message is deleted.
3. **No confirmation comes,** because the worker has crashed. After some time, the message becomes visible again, and the attempts are counted.
4. **Fewer than 5:** back into the queue. Another worker tries it.
5. **5 attempts:** into the dead letter queue. A person has to look at it.

So no work gets lost, even if a worker crashes at the worst moment. The price is that a message can be processed twice, for example if the worker crashes **after** the work but **before** the confirmation. So it must do no harm to do it twice.

Set an alarm for the last box. A dead letter queue that nobody looks at is only a slow way of throwing things away.

## 5. Back pressure

If 100 come in per second and 80 go out, the queue grows by 72,000 an hour. A queue solves **peaks**, not a lasting shortage.

```python
def simulate(arrivals, workers, per_worker, limit=None):
    waiting, refused, oldest = 0, 0, []
    for a in arrivals:
        accepted = a if limit is None else max(0, min(a, limit - waiting))
        refused += a - accepted
        waiting = max(0, waiting + accepted - workers * per_worker)
        oldest.append(waiting / (workers * per_worker))
    return waiting, refused, round(max(oldest), 1)

peak = [40] * 10 + [200] * 10 + [40] * 60                              # messages per minute
steady = [120] * 80
for name, load in (("one peak", peak), ("permanently too much", steady)):
    for limit in (None, 500):
        waiting, refused, worst = simulate(load, workers=5, per_worker=20, limit=limit)
        print(f"{name:21} limit {str(limit):5}: {waiting:5} left over, {refused:5} refused, up to {worst:4} min of waiting")
```

```text
one peak              limit None :     0 left over,     0 refused, up to 10.0 min of waiting
one peak              limit 500  :     0 left over,   600 refused, up to  4.0 min of waiting
permanently too much  limit None :  1600 left over,     0 refused, up to 16.0 min of waiting
permanently too much  limit 500  :   400 left over,  1200 refused, up to  4.0 min of waiting
```

The most important measurement isn't the length, but the **age of the oldest message**. "We're 14 minutes behind" is understandable for everybody.

If it stays too much: more workers (as long as the target copes: with AI, the provider's limit), work more efficiently (batches), leave out what's unimportant, or **refuse**. A limited queue that honestly says "come back later" is better than one that has everybody waiting for hours.

**Priorities**: separate queues for urgent and unimportant. A customer who reads in 50,000 documents mustn't block the one document of another. So divide fairly per customer, for example at most 5 at the same time each ([Multi-Tenant AI Applications and Asynchronous Processing](../../12_aws/topic_09_production_architecture/39_multitenancy_async.md)).

## 6. Order

With several workers, order isn't guaranteed: "change" can overtake "create". Possibilities:

- **Don't need it**: each message contains the complete new state plus a version number. Older ones are ignored. The best way.
- **Order per key**: SQS FIFO with a message group or Kafka with a partition key. In order within a document, parallel between documents.

## 7. Processes with several steps

Reading in a document: load, extract the text, divide, embed, save, inform. If step 4 fails, 1 to 3 shouldn't start again, because OCR of 300 pages cost 2 dollars.

So: each step saves its result and triggers the next one. Repeating begins where it stopped.

```mermaid
flowchart LR
    A["uploaded"] --> B["text extracted"] --> C["divided"] --> D["embedded"] --> E["searchable"]
    B -.->|"3 failed attempts"| F["failed,<br/>with a reason"]
    D -.-> F
```

**How to read this diagram**

A document goes through five states, from left to right. Between each two of them, there's a job of its own.

1. **If "embedded" fails,** only this step is repeated. The text has already been extracted and divided, and doesn't have to be done again.
2. **The dotted arrows:** after 3 failed attempts, the document goes into the state "failed", with a reason. Then the user reads "The file is protected with a password" and not only "Error".

Because the state is in the database, you can also answer questions such as: how many are stuck at the moment, and at which step? If 200 documents are waiting in front of "embedded", you know where a worker is missing.

For this, there are two ways:

- **Choreography**: each step reacts to the event of the previous one. Loose, but nobody has an overview.
- **Orchestration**: one place knows the process. Clearer for longer ones. Tools: Step Functions ([AWS Step Functions and AWS AppConfig](../../12_aws/topic_03_serverless_applications/14_step_functions_appconfig.md)), Temporal, or a status column and a small loop.

If a step affects the outside world and a later one fails, there's no rollback. One needs a **compensation**: cancel the booking, send a correction. This pattern is called a **saga**. For agents that do several things one after the other, it's exactly the same question.

## 8. Tell the user

`202 Accepted` with an ID, and then:

- **Polling**: the browser asks every 2 seconds. Simple and enough for most.
- **Server-sent events**: the server reports progress ([async endpoints and streaming](../../05_fastapi/topic_03_ai_api_patterns/08_async_and_streaming.md)).
- **Webhook**: for other systems. Signed, repeated on failure, and idempotent on the other side.
- **E-mail**, if it takes more than a few minutes.

"Page 41 of 200" makes the same waiting time feel half as long.

## How an AI Engineer uses this

A new customer brings 80,000 documents. The reading in has worked fine so far, with 50 a day.

- **First evening:** started at 6 p.m. At 9, all the other customers complain: their new documents aren't found. The queue has 79,000 messages, and theirs are at the end.
- **Same evening:** a second queue for bulk imports, with at most 4 workers. The others continue immediately.
- **Night:** the embedding service answers with 429. The workers repeat immediately, and make it worse. Now with growing waiting times and a common limit in Redis.
- **Morning:** 61,000 done, 340 in the DLQ. Of these, 290 are scans without text, 38 are password-protected, 12 are damaged. The customer gets a list with reasons.
- **Bill:** 1,900 documents had been embedded twice, because the processing took longer than the visibility time of 60 seconds. Harmless, thanks to the ID made from a hash, but 6 dollars for nothing. Now 10 minutes.

Four lessons from one night: separate queues, growing waiting times, DLQ with reasons, a generous visibility time. All four are now in the template for new workers.

## Common mistakes

- Expecting that a message arrives exactly once.
- Visibility time shorter than the work.
- No DLQ, or one that nobody looks at.
- Repeating at once and without a limit.
- One queue for everything and everybody.
- Large contents in the message instead of an address: SQS has a limit of 1 MB, and copies become outdated.
- A queue where the user is waiting for the answer anyway.

## Interview questions with answers

**Question 1: What does "exactly once" mean, and can it be reached?**

**Answer:** The wish is that each message has its effect exactly one time. Across a network, it can't be guaranteed: if the confirmation is missing, the sender doesn't know whether the work has been done. So one takes "at least once" and makes the recipient idempotent: a fixed ID for each job, a check and the effect in the same transaction, set instead of add. Then the **effect** is exactly once, although the message arrives several times. Within one system, such as Kafka with transactions, it's possible, but as soon as an e-mail or a payment is involved, one needs an idempotency key there.

**Why it matters:** A favourite trap. Whoever says "yes, with FIFO" hasn't understood the problem.

**Real example:** In our import, the ID is the hash of the file. 1,900 double deliveries, no duplicate in the index.

**Follow-up:** How long do you remember processed IDs? **Answer:** At least as long as a message can come again, so the retention time of the queue, typically 14 days.

---

**Question 2: Queue or stream: when do you use which?**

**Answer:** A queue if there are tasks that somebody has to do once, with individual confirmation, retries and a DLQ. A stream such as Kafka if events are interesting for several recipients, if order per key is important, if one wants to read them again later, or if it's hundreds of thousands per second. A stream costs more operation. For most AI applications, a queue is enough, together with an event service for distribution. If I need to replay, I often have the raw data in S3 anyway.

**Why it matters:** Many name Kafka out of reflex. The reasons for the simpler solution show experience.

**Real example:** 80,000 documents: SQS. The stream of all traces for three different evaluations: Kinesis.

**Follow-up:** What happens in Kafka when a message can't be processed? **Answer:** It blocks its partition. One writes it into its own topic for errors and carries on.

### More questions, short answers

1. **What's idempotent?** Carrying out several times has the same effect as once.
2. **What's a dead letter queue?** A place for messages that failed several times.
3. **What do you monitor?** Age of the oldest message, DLQ, error rate, throughput.
4. **What's a saga?** A process with several steps, each with a compensation for undoing.

## Quick revision

- User needs it immediately: directly. Otherwise a queue.
- At least once + idempotent = effect exactly once.
- Visibility longer than the work, DLQ with an alarm.
- A queue smooths peaks, not a lasting shortage.
- Separate by urgency and customer.
- Save each step, repeat from there.

## Quick self-check

1. A worker needs 90 seconds, the visibility is 60. What happens?
2. "Increase the counter by 1" is processed twice. How do you make it idempotent?
3. The queue has 10,000 messages. Is that bad?

<details>
<summary>Answers</summary>

1. After 60 seconds, a second worker begins the same message. The work is done twice.
2. Store the message ID in the same transaction, and only add if it's new. Or calculate the count from the individual entries.
3. It depends on the throughput. With 5,000 a minute, it's 2 minutes. That's why the age is the better number.

</details>

## Resources

- [Amazon SQS: best practices](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-best-practices.html): visibility, DLQ, batches
- [Microservices.io: saga](https://microservices.io/patterns/data/saga.html): choreography and orchestration
- [Temporal: documentation](https://docs.temporal.io/): long processes that survive a crash

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Building blocks.

**Previous:** [4: Caching strategies](04_caching_strategies.md) · **Next:** [6: Reliability](06_reliability.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2015_system_design/topic_01_building_blocks/05_queues_and_events.md)*
