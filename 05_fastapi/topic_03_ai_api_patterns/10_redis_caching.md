# 10: Caching with Redis

**[Topic 3: Patterns for AI APIs](../README.md#topic-3-patterns-for-ai-apis)** · **Sub-topic 10 of 11** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [9: Background jobs and queues](09_background_jobs_and_queues.md) · **Next:** [11: Services and production](11_services_and_production.md)

---

## Overview

A cache stores a result so that it doesn't have to be calculated again. **Redis** is a database in memory that's ideal for this: it answers in less than a millisecond, and every entry can have an expiry date. In AI applications, a cache saves not only time but also money.

**After this sub-topic you can**

- describe and use the pattern "cache-aside"
- build good keys, and choose sensible lifetimes
- say what must never be shared in a cache
- limit requests per user
- explain what happens when Redis fails

**Why an AI Engineer needs it:** an embedding for the same text is always the same. A question such as "What are your opening hours?" is asked 300 times a day. Every hit in the cache is a call that you don't pay for and don't have to wait for.

## 1. The basic pattern

```mermaid
flowchart TD
    A["Question"] --> B{"In the cache?"}
    B -->|"yes"| C["Return it<br/>0.5 ms"]
    B -->|"no"| D["Calculate it<br/>2,000 ms, costs money"]
    D --> E["Store it with an expiry"]
    E --> F["Return it"]
```

**How to read this diagram**

A question comes in at the top. The diamond decides whether it's cheap or expensive.

1. **It's in the cache:** the answer is there in half a millisecond, and it costs nothing.
2. **It isn't:** then it has to be calculated. That takes 2 seconds and costs money.
3. **The result is stored,** together with an expiry time, for example one hour.
4. **Only then is it returned.** The next person with the same question goes along the left way.

The expiry in step 3 is important. Without it, somebody would still get the old answer about leave in two years, although the policy has changed long ago.

**Be careful with what belongs to the key:** if the answer depends on the user's rights, then these rights must be part of the key. Otherwise, somebody gets an answer that was meant for the boss.

This is called **cache-aside**, because the application itself looks after the cache next to the real source. The examples use `fakeredis`, so that they run without a server. With a real Redis, only the first line is different.

```python
import hashlib
import json
import fakeredis

redis = fakeredis.FakeRedis(decode_responses=True)      # real: redis.Redis.from_url("redis://localhost:6379")

calls = 0

def embed_with_model(text: str) -> list[float]:
    global calls
    calls += 1                                          # here you'd pay
    return [round(len(text) / 100, 2), 0.5]

def embed(text: str, model: str = "embed-v3") -> list[float]:
    digest = hashlib.sha256(text.encode()).hexdigest()
    key = f"emb:{model}:{digest}"
    stored = redis.get(key)
    if stored is not None:
        return json.loads(stored)
    vector = embed_with_model(text)
    redis.set(key, json.dumps(vector), ex=30 * 24 * 3600)       # 30 days
    return vector

embed("How many days of leave?")
embed("How many days of leave?")
print("calls to the model:", calls)                     # calls to the model: 1
```

## 2. Good keys

The key decides whether you get the right thing. The rule: **everything that influences the result belongs in the key.**

For an embedding, that's the text and the model. If you forget the model and later change to a new one, the cache delivers vectors that don't fit with the others. The search gets worse, and nobody finds an error.

For a complete answer, it's a lot more:

```python
def answer_key(question: str, *, tenant: str, permissions: list[str], model: str,
               prompt_version: str, index_version: str, language: str) -> str:
    normal = " ".join(question.lower().split()).rstrip("?!. ")
    parts = [tenant, ",".join(sorted(permissions)), model, prompt_version, index_version, language, normal]
    return "answer:" + hashlib.sha256("|".join(parts).encode()).hexdigest()[:32]

same = dict(tenant="t1", permissions=["hr"], model="small", prompt_version="12",
            index_version="2026-05-04", language="en")
print(answer_key("How many days?", **same) == answer_key("  how many DAYS", **same))              # True
print(answer_key("How many days?", **same) == answer_key("How many days?", **{**same, "permissions": ["it"]}))  # False
```

- `tenant` and `permissions` are a question of security. Without them, Ben gets the answer that was created for Asha from documents that Ben may not see. **Data leaks through a cache are among the worst mistakes, because every single part of the system works correctly.**
- `prompt_version` and `index_version` make sure that a new prompt or new documents don't lead to old answers. If one of them changes, the old entries simply aren't found any more, and they expire by themselves.
- Normalising the question raises the number of hits.

## 3. How long?

The lifetime is called **TTL** (time to live). The question is: how old may the answer be without causing harm?

| Content | TTL |
|---|---|
| Embedding of a text | Weeks; it never changes as long as the model is the same |
| Answer to a general question | Hours to a day |
| List of documents of a user | Seconds to minutes |
| Status of a job, account balance | Not at all |

If you **have to** be up to date, delete the entry when the data changes: `redis.delete(key)`. This sounds simple, but one place is easily forgotten. A TTL is the safety net for it. An old joke says that there are two hard problems in computer science: invalidating caches and naming things.

Limit the memory as well. With `maxmemory` and the rule `allkeys-lru`, Redis throws out what hasn't been used for the longest time when it's full. Without this rule, it refuses to store anything new.

## 4. Caching answers of a model: pay attention

**Exactly the same questions** are rarer than you'd think. Look into your logs before you build a cache. If only 3 percent of the questions repeat, it's not worth it. With a chat, the history is different anyway from the second question on.

A **semantic cache** also recognises similar questions, with embeddings: "How much leave do I get?" and "How many days of leave do I have?" This raises the number of hits, but it's risky. "May I take leave during the probation period?" and "May I **not** take leave during the probation period?" are very similar for an embedding. Use it only with a strict limit, for harmless content, and with measurements ([Caching and model routing](../../06_llm_engineering/topic_03_llm_applications/09_caching_and_model_routing.md)).

There's a third kind that you don't build yourself: **prompt caching** at the provider. There, the beginning of a long prompt is stored so that it doesn't have to be processed again. The answer is still created anew each time. This is nearly always worthwhile and has no risk of wrong answers.

## 5. When everybody comes at once

An entry expires that 200 requests per second need. In this moment, all of them find nothing, and all 200 ask the model at the same time. This is called a **cache stampede**. A lock helps: only the first one calculates, and the others wait for a moment.

```python
import time

def get_or_compute(key: str, compute, ttl: int, wait: float = 0.05, max_wait: float = 10):
    deadline = time.monotonic() + max_wait
    while True:
        stored = redis.get(key)
        if stored is not None:
            return json.loads(stored)
        if redis.set(f"lock:{key}", "1", nx=True, ex=int(max_wait)):      # only one gets it
            try:
                value = compute()
                redis.set(key, json.dumps(value), ex=ttl)
                return value
            finally:
                redis.delete(f"lock:{key}")
        if time.monotonic() > deadline:
            return compute()                                              # better twice than never
        time.sleep(wait)

print(get_or_compute("faq:hours", lambda: "Mon to Fri, 9 to 17", ttl=3600))   # Mon to Fri, 9 to 17
```

`nx=True` means "only if it doesn't exist yet". Redis guarantees that exactly one gets it. `ex` makes sure that the lock disappears if its owner crashes.

A simpler measure is often enough: give the TTL a random part, so that not all entries expire at the same moment.

```text
without a lock                         with a lock

entry expires                          entry expires
200 requests -> 200 calls              request 1        -> takes the lock, 1 call
                to the model           requests 2 - 200 -> wait a moment, read the new entry
```

**How to read this diagram**

A popular answer in the cache expires, and at that very moment 200 people ask the same question.

1. **On the left, without a lock:** none of the 200 finds anything in the cache. So all of them call the model. You pay 200 times for the same answer, and you probably run into the provider's limit too.
2. **On the right, with a lock:** the first one takes the lock and makes the one call. The other 199 see that somebody is already working on it. They wait for a moment and then read the finished entry.

This is called a **cache stampede**. It only happens when there's a lot going on, so exactly at the worst time.

Give the lock an expiry time as well. If the first one crashes, the others would otherwise wait for ever.

## 6. Limits per user

Redis counts very quickly, and all of your servers see the same number. This makes it ideal for limits:

```python
def allow(user: str, limit: int = 5, window: int = 60, now: float | None = None) -> bool:
    """At most `limit` requests per user in each window of `window` seconds."""
    slot = int((now if now is not None else time.time()) // window)
    key = f"rate:{user}:{slot}"
    count = redis.incr(key)
    if count == 1:
        redis.expire(key, window * 2)
    return count <= limit

print([allow("asha", now=1000.0) for _ in range(7)])
# [True, True, True, True, True, False, False]
print(allow("asha", now=1060.0))        # True   a new minute has begun
```

This is a **fixed window**. It has a small weakness: somebody can send 5 requests in the last second of a minute and 5 more in the first second of the next one. If that matters, use a **sliding window** or a **token bucket**. A bucket holds, for example, 10 tokens and gets one new token every 6 seconds. Each request takes one. Short peaks are allowed, and on average, the limit holds.

For AI applications, count not only requests but also tokens. One question with 100,000 tokens costs as much as 200 normal ones.

```text
limit: 5 per minute, fixed window

            minute 1                      minute 2
|.........................xxxxx|xxxxx.........................|
                          5 allowed
                                5 allowed          = 10 requests within a few seconds
```

**How to read this diagram**

Each x is a request. A user may make 5 requests per minute, and the counter starts at zero with every new minute. That's the line in the middle.

1. **At the end of minute 1,** the user makes 5 requests. That's allowed.
2. **At the start of minute 2,** the counter is at zero again, and they make another 5. That's allowed too.
3. **Taken together,** that's 10 requests within a few seconds, so twice as many as you wanted.

So a fixed window has a weak point at its edge. A **sliding window** solves this: it doesn't ask "how many in this minute?", but "how many in the last 60 seconds?".

For many internal applications, the fixed one is good enough, because it only needs one counter. Take the sliding one if your provider reacts strictly.

## 7. What else Redis can do

| Structure | Use |
|---|---|
| Text with TTL | Cache, sessions, one-time codes |
| Counter | Limits, statistics |
| List, stream | Queue ([9: Background jobs and queues](09_background_jobs_and_queues.md)) |
| Hash | Status of a job |
| Sorted set | Rankings, sliding window |
| Pub/sub | Sending a message to all servers |
| Vectors | Similarity search, for example for a semantic cache |

Redis keeps its data in memory. Depending on the settings, some of it is lost in a crash. So the truth belongs in PostgreSQL, and Redis holds only what can be created again. **Valkey** is a free offshoot of Redis that works in the same way. Some cloud providers use it as the default.

## 8. When Redis fails

A cache is supposed to help and not to be a new weak point. If Redis doesn't answer, your application should continue, only more slowly:

```python
import logging
from redis.exceptions import RedisError

def cached_get(key: str) -> str | None:
    try:
        return redis.get(key)
    except RedisError:
        logging.warning("cache not available")
        return None                      # as if it weren't in the cache
```

Set a short time limit when connecting (`socket_timeout=0.2`), or every request will wait for seconds for the dead cache.

With limits, it's a decision: if Redis fails, do you let everybody through, or nobody? For a chat, letting them through is usually better. For expensive or dangerous actions, refusing is better.

And check whether your system would survive the load without the cache. If the database only holds out because 95 percent of the requests never get there, a restart of Redis is an outage.

## How an AI Engineer uses this

An assistant for a bank gets 40,000 questions a day. You look at the logs for a week and find that 22 percent of the first questions are nearly identical general questions. The plan:

1. Embeddings of questions are cached for 30 days. No risk, and it saves 50 milliseconds per hit.
2. Answers to **general** questions are cached for 6 hours. The key contains the language and the versions of the prompt and the index.
3. Questions about a customer's own account are never cached. The step before that, which recognises the kind of question, decides.
4. Every cached answer gets a mark in the log. This makes it possible to measure the share of hits and check whether users rate these answers worse.

The result: 18 percent fewer calls to the model, and for these questions, the answer appears at once. The most important decision was number 3.

## Common mistakes

- Something that influences the answer is missing in the key, above all the permissions or the tenant.
- No TTL. The memory fills up, and old data lives for ever.
- Caching errors. If the model fails once, everybody gets the error message for an hour.
- Building a cache without having measured whether questions repeat.
- An application that stops when the cache is gone.
- Personal data in the cache without an expiry date.

## Interview questions with answers

**Question 1: How do you cache the answers of an LLM application?**

**Answer:** First I measure how often questions repeat. Then I decide what may be shared: general answers yes, personal ones no. The key contains everything that influences the answer: normalised question, tenant, permissions, model, version of the prompt and of the index, and language. The TTL depends on how quickly the content becomes outdated. I use the prompt caching of the provider in any case, because it has no such risk. I treat a semantic cache with caution and only introduce it with an evaluation.

**Why it matters:** The interviewer is waiting for you to mention permissions and outdated answers, and not only "Redis".

**Real example:** A cache without a department in the key gave an employee an answer from the salary guidelines of the management.

**Follow-up:** How do you notice that the cache delivers bad answers? **Answer:** I mark hits in the log and compare the ratings with answers that were created anew. In addition, I regularly take a sample of hits, let the model answer them again and compare.

---

**Question 2: What's a cache stampede, and how do you prevent it?**

**Answer:** A popular entry expires, and many requests want to calculate it again at the same moment. The load falls on the system behind it all at once. I prevent it with a lock that lets only one calculate, with random differences in the TTL, or by renewing popular entries shortly before they expire.

**Why it matters:** It's a typical failure that only happens under load and is hard to recreate.

**Real example:** Every day at midnight, a service went down. All entries had been created with a TTL "until midnight".

**Follow-up:** What do the waiting requests do if the one with the lock crashes? **Answer:** The lock has an expiry time of its own, and those waiting have a maximum. After that, they calculate themselves.

### More questions, short answers

1. **What's TTL?** The time after which an entry disappears by itself.
2. **What does `SET key value NX EX 10` do?** It stores the value only if the key doesn't exist, for 10 seconds. That's a simple lock.
3. **What does LRU mean?** When the memory is full, what hasn't been used for the longest time is thrown out.
4. **Why not only Redis as a database?** The data is in memory, and in a crash, a part can be lost.

## Quick revision

- Cache-aside: look, calculate, store with a TTL.
- Everything that influences the result goes in the key.
- Never share personal answers.
- Use versions in the key instead of deleting.
- Limits: counter per user and time window, also for tokens.
- Without Redis, it must continue, only more slowly.

## Quick self-check

1. You change the system prompt, and users still get old answers. What's missing?
2. Why do embeddings suit a cache better than answers?
3. Redis is down. What should your API do?

<details>
<summary>Answers</summary>

1. The version of the prompt in the key.
2. The same text with the same model always gives the same vector. They don't become outdated and depend on no user.
3. Continue without the cache, write a warning, and use a short time limit when connecting.

</details>

## Resources

- [Redis documentation](https://redis.io/docs/latest/): all structures and commands
- [redis-py](https://redis.readthedocs.io/): the client for Python, also with `asyncio`
- [Stripe: scaling your API with rate limiters](https://stripe.com/blog/rate-limiters): limits in practice

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Patterns for AI APIs.

**Previous:** [9: Background jobs and queues](09_background_jobs_and_queues.md) · **Next:** [11: Services and production](11_services_and_production.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2005_fastapi/topic_03_ai_api_patterns/10_redis_caching.md)*
