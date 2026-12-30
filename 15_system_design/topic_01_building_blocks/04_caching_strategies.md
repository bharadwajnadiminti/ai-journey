# 4: Caching strategies

**[Topic 1: Building blocks](../README.md#topic-1-building-blocks)** · **Sub-topic 4 of 11** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [3: Databases at scale](03_databases_at_scale.md) · **Next:** [5: Queues and events](05_queues_and_events.md)

---

## Overview

The quickest and cheapest work is work that you don't do a second time. A cache remembers results. Adding one takes ten minutes. Getting it right is one of the hardest tasks in computer science: when is a remembered value still true? In this sub-topic, you learn where to cache, how to keep it up to date, and which mistakes take down whole systems.

**After this sub-topic you can**

- name the places in a system where caching is possible
- choose between cache-aside, write-through and others
- solve invalidation with time, versions and events
- prevent a stampede
- judge what may be cached in AI systems, and what never

**Why an AI Engineer needs it:** a model call costs 5 seconds and a cent. The same answer from the cache costs 1 millisecond and nothing. No other measure has such an effect, and no other so easily shows a user somebody else's data.

## 1. Where can you cache?

```mermaid
flowchart LR
    B["Browser"] --> C["CDN"] --> G["API<br/>memory of the process"] --> R[("Redis")] --> D[("Database")]
    G --> L["LLM<br/>prompt cache at the provider"]
```

**How to read this diagram**

A request goes from left to right, and at each station the answer may already be there. The earlier it ends, the faster and cheaper it is.

1. **Browser:** the answer doesn't even leave the computer.
2. **CDN:** a server near the user, for pictures and files.
3. **Memory of the process:** in your own API. Extremely fast, but each server has its own, and it's gone after a restart.
4. **Redis:** shared by all the servers, about a millisecond.
5. **Database:** the last station. That's where the truth is.
6. **The arrow down to the LLM:** the provider also has a cache, for the beginning of your prompt.

The further to the left, the harder it is to delete something again. You can't reach into a user's browser. So only cache something there that never changes, or give it a short expiry time.

| Place | Good for | Note |
|---|---|---|
| Browser | Images, scripts, a user's own data | You can't take it back |
| CDN | Public files | Clear by address |
| Memory of the process | Settings, small tables | Different per server |
| Redis | Shared results, sessions | One more system |
| Database | Prepared evaluations (materialised views) | Refresh regularly |
| Model provider | The same beginning of the prompt | Saves up to 90% of the input costs |

How Redis is used in code is in [Caching with Redis](../../05_fastapi/topic_03_ai_api_patterns/10_redis_caching.md), and the prompt cache in [Caching and model routing](../../06_llm_engineering/topic_03_llm_applications/09_caching_and_model_routing.md). Here, it's about the design.

## 2. Is it worthwhile?

What decides is the **hit rate**. It depends on how unevenly the questions are distributed:

```python
import random
from collections import OrderedDict

class LRU:
    def __init__(self, size): self.size, self.data, self.hits, self.total = size, OrderedDict(), 0, 0
    def get(self, key, load):
        self.total += 1
        if key in self.data:
            self.hits += 1; self.data.move_to_end(key); return self.data[key]
        value = self.data[key] = load(key)
        if len(self.data) > self.size: self.data.popitem(last=False)          # the one not used for the longest time
        return value

def hit_rate(skew, size, things=100_000, requests=60_000):
    rng, cache = random.Random(0), LRU(size)
    keys = rng.choices(range(things), [1 / (i + 1) ** skew for i in range(things)], k=requests)
    for k in keys: cache.get(k, lambda k: k)
    return cache.hits / cache.total

print("cache size        " + "".join(f"{s:>9,}" for s in (100, 1_000, 10_000)))
for name, skew in (("all equally often", 0.0), ("typical (skew 1)", 1.0), ("few favourites", 1.3)):
    print(f"{name:18}" + "".join(f"{hit_rate(skew, s):9.0%}" for s in (100, 1_000, 10_000)))
```

```text
cache size              100    1,000   10,000
all equally often        0%       1%       9%
typical (skew 1)        29%      51%      70%
few favourites          74%      88%      92%
```

In real life, few things are asked for very often. 1% of the entries then answer about half the requests. If everything is asked for equally often, a cache brings nothing.

```python
def average(hit_rate, cache_ms, source_ms): return hit_rate * cache_ms + (1 - hit_rate) * (cache_ms + source_ms)

for rate in (0.0, 0.3, 0.6, 0.9):
    print(f"hit rate {rate:4.0%}: {average(rate, 1, 5000):6.0f} ms on average, {10_000 * (1 - rate) * 0.01:4.0f} dollars per 10,000 questions")
```

```text
hit rate   0%:   5001 ms on average,  100 dollars per 10,000 questions
hit rate  30%:   3501 ms on average,   70 dollars per 10,000 questions
hit rate  60%:   2001 ms on average,   40 dollars per 10,000 questions
hit rate  90%:    501 ms on average,   10 dollars per 10,000 questions
```

Note: the **p95** doesn't improve as long as the hit rate is below 95%. The slow ones remain slow.

## 3. Patterns

| Pattern | How | For |
|---|---|---|
| **Cache-aside** | Look in the cache, otherwise load and store | The normal case |
| **Write-through** | Write to the database and the cache at the same time | Read immediately after writing |
| **Write-behind** | Into the cache first, to the database later | Counters. Danger of loss |
| **Refresh-ahead** | Renew before it expires | A few very popular entries |

```mermaid
sequenceDiagram
    participant A as application
    participant C as cache
    participant D as database
    A->>C: is it there?
    C-->>A: no
    A->>D: load
    D-->>A: value
    A->>C: store it, with an expiry time
    Note over A,D: Cache-aside. The next request ends at the cache.
```

**How to read this diagram**

This is the most common pattern, cache-aside. The application talks to both of them. The cache and the database don't know each other. Time runs from top to bottom.

1. **The application asks the cache:** is it there?
2. **No.**
3. **It loads the value from the database.**
4. **It stores it in the cache,** with an expiry time.
5. **The next request** already gets a yes at step 1, and the rest is left out.

What about changes? When you change the value in the database, **delete** the entry in the cache, and don't overwrite it. The next request will load the new one by itself. If two changes overwrite the cache at the same time, the older one could win in the end.

If the cache fails, everything still works, only more slowly. But check whether your database can cope with that.

## 4. Invalidation: when is it no longer true?

Three ways, often combined:

1. **Time (TTL)**: valid for 5 minutes. Simple. The question is: does it matter if it's 5 minutes old?
2. **Delete when changing**: whoever changes the document deletes the entry. Exact, but you have to think of every place.
3. **Version in the key**: `summary:d42:v7:prompt12`. When something changes, there's a new key, and the old one is simply never asked for again. **The most reliable way.**

```python
import hashlib
import json

def key(kind, **parts):
    text = json.dumps(parts, sort_keys=True, ensure_ascii=False)
    return f"{kind}:{hashlib.sha256(text.encode()).hexdigest()[:16]}"

base = dict(question="how many days of leave?", tenant="acme", groups=["all", "hr"], index="2026-12-10", prompt="answer-v7", model="claude-sonnet-5-6")
print(key("answer", **base))
for change in ({"index": "2026-12-11"}, {"tenant": "other"}, {"groups": ["all"]}):
    print(key("answer", **{**base, **change}), "different:", list(change)[0])
```

```text
answer:79573d6e5b199ca1
answer:1db49f6bf632065e different: index
answer:d2bac438992cbbe2 different: tenant
answer:e20e0034138f90d9 different: groups
```

**Everything that influences the result belongs in the key.** If something is missing, you deliver wrong things. If the groups are missing in this example, an employee gets the HR department's answer.

A classic race: A reads the old value from the database, B changes it and deletes the cache, and A then writes the **old** value into the cache. It stays there until the TTL. So always have a TTL, even if you delete.

## 5. Eviction

When the memory is full, something has to go. **LRU**: whatever hasn't been used for the longest time. **LFU**: whatever is used most rarely, better with stable favourites. In Redis, you set `maxmemory` and `maxmemory-policy allkeys-lru`. Without this setting, Redis refuses write operations when it's full. And don't put things that mustn't be lost (queues) into the same Redis.

## 6. The stampede

A popular entry expires. In the same second, 500 requests notice this, and all 500 calculate it again. The database or the bill collapses.

```python
import asyncio
import time

calls = 0
async def expensive():
    global calls; calls += 1
    await asyncio.sleep(0.05)
    return "answer"

store, running = {}, {}
async def naive(k):
    if k in store: return store[k]
    store[k] = await expensive(); return store[k]

async def single_flight(k):
    if k in store: return store[k]
    if k not in running:                                              # the first one calculates
        running[k] = asyncio.create_task(expensive())
        running[k].add_done_callback(lambda t: (store.__setitem__(k, t.result()) if not t.exception() else None, running.pop(k)))
    return await asyncio.shield(running[k])                           # all the others wait for the same task

async def main():
    global calls
    for f in (naive, single_flight):
        store.clear(); calls = 0
        await asyncio.gather(*(f("popular") for _ in range(500)))
        print(f"{f.__name__:14} 500 requests, {calls} calculations")
asyncio.run(main())
```

```text
naive          500 requests, 500 calculations
single_flight  500 requests, 1 calculations
```

Three remedies:

- **Single flight**: only one calculates, the others wait. Across several servers, with a lock in Redis.
- **Stale while revalidate**: deliver the old value and renew in the background. The user never waits.
- **Spread the times**: not exactly 3,600 seconds, but 3,300 to 3,900. Otherwise everything that was filled together expires together.

The same happens when the cache is empty after a **restart**: suddenly, everything hits the database. Can your system survive that? Test it. If not, warm it up beforehand and limit the load.

```text
the entry expires, 500 requests arrive

naive            500 requests  ->  500 calculations  ->  the database collapses
one works        500 requests  ->    1 calculation   ->  the other 499 wait for its result
```

**How to read this diagram**

A popular entry has just expired, and 500 requests want it at the same moment.

1. **Naive:** each of the 500 finds nothing and starts the calculation. The database, which normally gets one of them now and then, suddenly gets 500 at once.
2. **One works:** the first request gets a lock and calculates. The other 499 wait briefly and take its result.

Something else that helps: add a bit of chance to the expiry time, for example between 55 and 65 minutes. If you've filled 10,000 entries at the same time and they all have exactly 60 minutes, they'll also all expire at the same second.

## 7. What fails with caches?

- **Penetration**: somebody keeps asking for things that don't exist. The cache never holds them, and every request goes to the database. Also remember "doesn't exist", briefly.
- **Failure of Redis**: the application should become slower, not fall over. Short timeout, then directly to the source, with a limit.
- **Remembering errors**: an error message stored for an hour turns a small disruption into an hour of failure. Only store successes.
- **Large values**: 5 MB per entry block Redis. Put them into S3 and the address into the cache.

## 8. Caching in AI systems

| What | Good? | Key |
|---|---|---|
| Embedding of a text | Always | Text, model, dimensions |
| Prompt beginning at the provider | Always | Automatic or with a marker |
| Extracted text of a file | Always | Hash of the file, version of the parser |
| Search results | Mostly | Question, filter, rights, index |
| Finished answer, same question | With public knowledge | All of the above, plus prompt and model |
| Answer to a **similar** question | Careful | See below |
| Answers with personal data | Only per user | User ID in the key |

**Semantic caching** answers a question with the stored answer to a similar one. Tempting and dangerous: "Can I carry over leave to next year?" and "Can I **not** carry over leave to next year?" are very similar. Measure how often it's wrong, use a high threshold, only for harmless topics, and never for numbers, names, rights or personal matters.

For chats, it hardly brings anything anyway, because from the second message on, everything depends on the history. For **first questions** from a list of suggestions, on the other hand, 20 to 40% hits are realistic.

## How an AI Engineer uses this

Your assistant's page "My team's open topics" takes 9 seconds: 12 queries and a model call for the summary. It's opened by everybody every morning at 9.

Three layers:

1. **Embedding and text extraction** by hash: already there, saves 1.5 seconds.
2. **Summary** in Redis, key: team, version of the data (highest `updated_at` of the topics), prompt, model. If nothing has changed, it's right. If something has, it's a new key. No thinking about deletion.
3. **At 8:30**, a job calculates it for all teams with changes, through the batch interface at half the price.

First attempt: at 9:00, there were nevertheless 40 model calls per second. The key contained the current time in the prompt ("It's 09:00:13 ..."). Every second a new key, hit rate 0%.

After "It's Monday, 28 December": hit rate 91%, 0.2 seconds, and costs fell from 38 to 4 dollars a day. The hit rate is now on the dashboard, with an alarm under 70%. A cache that no longer hits looks completely healthy otherwise. It's just expensive.

## Common mistakes

- A user, rights or tenant is missing in the key.
- Time or random values in the key.
- No TTL, because "we delete it when it changes".
- Caching error messages.
- Not measuring the hit rate.
- A cache as a plaster over a missing index.
- A system that can't survive an empty cache.

## Interview questions with answers

**Question 1: How do you keep a cache and the database consistent?**

**Answer:** Completely consistent only with great effort, so I first ask how old a value may be. If a few minutes don't matter, a TTL is enough. If it has to be more exact, I delete the entry after the change in the database, and still set a TTL, because of races. My favourite is the version in the key: when the data change, the key changes too, and an old value can no longer be found. For values where a wrong one does damage, such as rights or balances, I don't cache, or only for seconds.

**Why it matters:** "There are only two hard things in computer science: cache invalidation and naming things." The question about how old it may be is the mature beginning.

**Real example:** Answers of our assistant contain the version of the document index in the key. When documents are read in again, everything is automatically new.

**Follow-up:** Delete or update the entry after writing? **Answer:** Delete. With two simultaneous changes, updating can leave the older one in the cache.

---

**Question 2: What's a cache stampede, and how do you prevent it?**

**Answer:** A popular entry expires, and many requests calculate it at the same time, which overloads the source. Three things against it: only one request calculates and the others wait for its result. Or the old value is delivered further, while it's renewed in the background. And expiry times are spread, so that not everything expires together. For very important entries, I renew them before they expire. With LLM calls it's also a question of money, because each unnecessary calculation costs.

**Why it matters:** Whoever has seen it in operation answers at once.

**Real example:** 500 simultaneous requests after an expiry became 1 instead of 500 calls through single flight.

**Follow-up:** How do you do it across several servers? **Answer:** With a lock in Redis that has a short expiry time. Whoever doesn't get it waits briefly and looks into the cache again, or takes the old value.

### More questions, short answers

1. **What's cache-aside?** Look in the cache, load if missing, and store it.
2. **LRU or LFU?** LRU throws out what hasn't been used for longest, LFU what's used most rarely.
3. **Why should "not found" be cached?** So that repeated questions about something missing don't always hit the database.
4. **What does semantic caching risk?** Answering a similar question that means something else.

## Quick revision

- Measure the hit rate, otherwise you don't know anything.
- The key contains everything that influences the result, rights above all.
- Version in the key, TTL always.
- Single flight, stale while revalidate, spread times.
- An empty or missing cache must only make it slower.

## Quick self-check

1. Your hit rate is 70%, but the p95 is as bad as before. Why?
2. An answer depends on the user's department. What does the key need?
3. Redis fails. What should happen?

<details>
<summary>Answers</summary>

1. 30% still go to the slow source, and the p95 lies among them.
2. The department or the list of rights.
3. The application goes to the source, slower and limited, without an error for the user.

</details>

## Resources

- [AWS: caching best practices](https://aws.amazon.com/caching/best-practices/): patterns and their disadvantages
- [Redis: key eviction](https://redis.io/docs/latest/develop/reference/eviction/): all the methods
- [web.dev: stale-while-revalidate](https://web.dev/articles/stale-while-revalidate): the idea in the browser

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Building blocks.

**Previous:** [3: Databases at scale](03_databases_at_scale.md) · **Next:** [5: Queues and events](05_queues_and_events.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2015_system_design/topic_01_building_blocks/04_caching_strategies.md)*
