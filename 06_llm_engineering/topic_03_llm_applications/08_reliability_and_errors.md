# 8: Reliability and errors

**[Topic 3: Building LLM applications](../README.md#topic-3-building-llm-applications)** · **Sub-topic 8 of 13** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [7: Tool calling](../topic_02_prompts_and_context/07_tool_calling.md) · **Next:** [9: Caching and model routing](09_caching_and_model_routing.md)

---

## Overview

A model provider is a service on the internet, and it fails: sometimes for a second, sometimes for an hour. It's sometimes overloaded, sometimes slow, and sometimes it answers with something you can't use. A reliable application expects this and has an answer for each case.

**After this sub-topic you can**

- divide errors into those worth repeating and those that aren't
- set timeouts and repetitions so that they don't make things worse
- build a fallback to a second model
- protect your application with a circuit breaker
- respect the limits of the provider when you make many calls

**Why an AI Engineer needs it:** with 100,000 calls a month and an error rate of 0.5 percent, 500 users see an error, unless you've planned for it. It's these cases that decide whether people trust a product.

## 1. What can go wrong

| Case | How you see it | Repeat? |
|---|---|---|
| Too many requests | 429, often with `Retry-After` | Yes, after waiting |
| Overloaded or internal error | 500, 502, 503, 529 | Yes, after waiting |
| Timeout, connection lost | Exception | Yes, but the call may have been charged |
| Wrong request | 400, 422 | No, it'll be wrong again |
| Wrong key, no permission | 401, 403 | No, raise an alarm |
| Prompt too long | 400 | No, shorten it |
| Answer cut off | 200, end reason `max_tokens` | With a higher limit |
| Refused | 200, end reason `refusal` | No, or another model |
| Unusable content | 200, but the check fails | Once, with a hint |

The last three are typical for LLMs: **the status is 200, and it still failed.** Whoever only looks at the HTTP code misses them.

## 2. Timeouts and repetitions

The official libraries repeat by themselves, usually twice with growing pauses. Set both values on purpose:

```python
import anthropic

client = anthropic.Anthropic(timeout=30.0, max_retries=2)
print(client.timeout, client.max_retries)        # 30.0 2
```

Careful: timeouts are repeated too. 30 seconds with 2 repetitions can become 90 seconds. For a chat, that's too long. For a nightly job, it doesn't matter.

What does a good repetition look like, if you write it yourself?

```python
import random
import time

class Temporary(Exception):
    def __init__(self, message: str, retry_after: float | None = None):
        super().__init__(message)
        self.retry_after = retry_after

def with_retries(call, attempts: int = 3, base: float = 0.5, budget: float = 20.0, sleep=time.sleep, clock=time.monotonic):
    start = clock()
    for attempt in range(attempts):
        try:
            return call()
        except Temporary as error:
            pause = error.retry_after or random.uniform(0, base * 2 ** attempt)
            last_one = attempt == attempts - 1
            if last_one or clock() - start + pause > budget:
                raise
            sleep(pause)

tries = iter([Temporary("busy", retry_after=2), Temporary("busy"), None])
def flaky():
    problem = next(tries)
    if problem:
        raise problem
    return "24 days"

pauses = []
print(with_retries(flaky, sleep=pauses.append), "after", len(pauses), "pauses, first:", pauses[0])
# 24 days after 2 pauses, first: 2
```

Five properties make it good: only temporary errors, a maximum number, growing pauses with chance, respect for `Retry-After`, and a **budget for the total time**.

**Only one layer should repeat.** If the library repeats three times, your function three times and the queue three times, one call becomes 27. During an outage, this multiplies the load exactly when the provider needs it least. This is called a **retry storm**.

## 3. Fallback: plan B

If the first model doesn't answer even after repeating, a second one takes over:

```python
from dataclasses import dataclass

@dataclass
class Result:
    text: str
    model: str
    degraded: bool = False

class Unavailable(Exception):
    pass

def answer_with_fallback(prompt: str, models: list) -> Result:
    problems = []
    for position, (name, call) in enumerate(models):
        try:
            return Result(call(prompt), name, degraded=position > 0)
        except Temporary as error:
            problems.append(f"{name}: {error}")
    raise Unavailable("; ".join(problems))

def main_model(prompt):
    raise Temporary("overloaded")

print(answer_with_fallback("Leave?", [("main", main_model), ("backup", lambda p: "24 days")]))
# Result(text='24 days', model='backup', degraded=True)
```

```mermaid
flowchart TD
    A["Question"] --> B["Main model"]
    B -->|"ok"| Z["Answer"]
    B -->|"fails"| C["Same model through another way<br/>(other region, cloud)"]
    C -->|"ok"| Z
    C -->|"fails"| D["Other model"]
    D -->|"ok"| Z
    D -->|"fails"| E["Honest message,<br/>search results without an answer"]
```

**How to read this diagram**

Your main model doesn't answer. Read from top to bottom how the application still gets to an answer.

1. **The main model** is tried first. In 99 of 100 cases, that's all.
2. **The same model through another way,** for example in another region. The quality stays the same, and your prompt fits.
3. **A different model.** Now the quality can change, and your prompt may work less well.
4. **An honest message.** The search still works, so you can at least show the documents that were found.

The order goes from "nobody notices" to "clearly worse, but still useful". An error page isn't in the picture on purpose.

Don't forget the total time: if every step waits for 25 seconds, the user would only see the message after more than a minute.

What's often forgotten:

- **The backup needs its own test.** Prompts behave differently with another model. Run your evaluation with it **before** you need it.
- **Watch how often it's used.** If 40 percent quietly run through the backup, you want to know.
- **The last level is without a model.** "I can't formulate an answer at the moment. These three documents fit your question." This is much better than "Something went wrong".
- A fallback isn't meant for a wrong request. If the prompt is too long, it's too long for the second model too.

## 4. Circuit breaker

If the provider has been down for ten minutes, it makes no sense for each user to wait 30 seconds first. A **circuit breaker** remembers the failures and stops trying for a while:

```python
class CircuitBreaker:
    def __init__(self, limit: int = 5, pause: float = 30, clock=time.monotonic):
        self.limit, self.pause, self.clock = limit, pause, clock
        self.failures, self.opened_at = 0, None

    def call(self, function):
        if self.opened_at is not None:
            if self.clock() - self.opened_at < self.pause:
                raise Unavailable("breaker is open, not even trying")
        try:
            result = function()
        except Temporary:
            self.failures += 1
            if self.failures >= self.limit:
                self.opened_at = self.clock()
            raise
        self.failures, self.opened_at = 0, None
        return result

now = [0.0]
breaker = CircuitBreaker(limit=3, pause=30, clock=lambda: now[0])
def failing():
    raise Temporary("down")

seen = []
for _ in range(5):
    try:
        breaker.call(failing)
    except (Temporary, Unavailable) as error:
        seen.append(type(error).__name__)
print(seen)                                   # ['Temporary', 'Temporary', 'Temporary', 'Unavailable', 'Unavailable']
now[0] = 31
print(breaker.call(lambda: "back again"))     # back again
```

After three failures in a row, it's open: calls fail at once, and the fallback takes over without waiting. After 30 seconds, one attempt is let through. If it works, everything's normal again.

```mermaid
stateDiagram-v2
    Closed: Closed, calls go through
    Open: Open, refuse at once
    Half: Half open, let one call try
    Closed --> Open: too many failures in a row
    Open --> Half: after a waiting time
    Half --> Closed: it worked
    Half --> Open: it failed again
```

**How to read this diagram**

A circuit breaker works like the fuse box at home. There are three states, and the arrows show when it changes.

1. **Closed:** the normal state. The current flows, that is, all calls go through.
2. **Too many failures in a row:** it changes to **Open**. Now calls are refused immediately, without even asking the provider.
3. **After a waiting time,** for example 30 seconds: **Half open**. One single call may try.
4. **It worked:** back to Closed.
5. **It failed again:** back to Open, and the waiting starts again.

The names are confusing: "open" sounds like "come in", but means the opposite, because an open circuit doesn't conduct.

What's the use? Without it, every user would wait 25 seconds for a provider that has been down for ten minutes. With it, plan B is used immediately.

## 5. Limits of the provider

Providers limit requests per minute (RPM) and tokens per minute (TPM), separately for input and output. With many calls, you don't want to run into the limit and then repeat, but stay below it from the start:

```python
import asyncio

async def process_all(items, call, at_once: int = 5):
    gate = asyncio.Semaphore(at_once)
    async def one(item):
        async with gate:
            try:
                return item, await call(item), None
            except Exception as error:
                return item, None, str(error)
    return await asyncio.gather(*(one(i) for i in items))

running, highest = 0, 0
async def fake_call(n):
    global running, highest
    running += 1
    highest = max(highest, running)
    await asyncio.sleep(0.01)
    running -= 1
    if n == 7:
        raise ValueError("bad document")
    return n * 2

results = asyncio.run(process_all(range(20), fake_call))
print("at most", highest, "at once,", sum(e is not None for _, _, e in results), "failed")      # at most 5 at once, 1 failed
```

Two things are important here: the semaphore limits how many run at once, and a single error doesn't end the whole run. You get a list of what failed, and can repeat exactly this part.

For large amounts without any hurry, use the batch interface. It has its own, much higher limits.

## 6. When the stream breaks off

With streaming, the first half may already be on the screen when the connection breaks. Options:

- **Mark it and offer to try again.** Simple and honest. This is what most applications do.
- **Start over silently.** Only before the first visible text. Otherwise, the text jumps.
- Never silently leave half an answer as if it were complete.

Also set a limit for the pause **between** two pieces, not only for the whole time. A connection from which nothing's come for 30 seconds is dead ([async endpoints and streaming](../../05_fastapi/topic_03_ai_api_patterns/08_async_and_streaming.md)).

## 7. Repeating without damage

A timeout doesn't mean that nothing happened. The model may have finished its answer, and only the way back was broken. For a pure answer, you then pay twice, and that's all. It's different as soon as something is triggered:

- The user's request carries an **idempotency key**. If it comes again, you return the stored answer ([HTTP methods and status codes](../../05_fastapi/topic_01_http_and_rest/01_http_methods_and_status_codes.md)).
- Tools that write get a key as well, for example `conversation_id + call_id`.

## 8. The things you log

For each call: purpose, model, prompt version, duration, tokens, end reason, number of attempts, fallback yes or no, request ID of the provider. You need the last one when you ask the support of the provider.

And three alarms: error rate over 2 percent in 5 minutes, p95 of the duration twice as high as usual, share of fallback over 5 percent.

## How an AI Engineer uses this

Monday, 10:14. The provider has a partial outage. What do your users notice?

**Without preparation:** each request waits for 10 minutes (the default of the library), all connections are occupied, and the whole website stands still, including the parts without AI.

**With preparation:**

1. 10:14:00: The first calls get 529. The library repeats twice, within 3 seconds.
2. 10:14:05: The breaker opens after five failures. From now on, everything goes to the backup immediately.
3. 10:14:30: The alarm "share of fallback over 5 percent" reaches you.
4. Users see answers, slightly slower, with the note "simplified mode".
5. 10:41: An attempt of the breaker works. Everything goes back by itself.

You can try this out. Set an environment variable that lets the main model fail artificially, and watch your application for five minutes. Teams that do this once in a while don't sweat on such a Monday.

## Common mistakes

- `except Exception: retry`. This also repeats wrong requests and bugs.
- Pauses without chance. All clients come back in the same second.
- Several layers that repeat.
- A backup that's never been tested.
- Only checking the status code, and not the end reason.
- One failed document ends a run over 10,000.
- Showing the user "Error 529".

## Interview questions with answers

**Question 1: The LLM provider is down. What does your application do?**

**Answer:** Short timeouts and at most two repetitions with random pauses. If it continues to fail, a circuit breaker opens, so that we don't wait with every request. Then a second model takes over, with which I've run my evaluation beforehand. If that fails too, the user gets the search results and an honest message. An alarm informs us, and afterwards the system returns to the main model by itself.

**Why it matters:** The interviewer wants to see several levels and not only "retry".

**Real example:** During an outage of four hours, a company lost no conversation, because the same model could also be reached through a cloud provider.

**Follow-up:** What's the disadvantage of a second provider? **Answer:** Prompts, formats and tools have to be maintained and tested for two. For many applications, the same model through a second way is enough.

---

**Question 2: What's a retry storm, and how do you prevent it?**

**Answer:** Many clients repeat failed calls at the same time and increase the load on a service that's already overloaded. It gets worse when several layers repeat. I repeat only in one layer, with growing and random pauses, with a maximum and a time budget, and stop completely with a circuit breaker.

**Why it matters:** Repetitions are meant to help, and can turn a short disturbance into a long outage.

**Real example:** A service with three layers of three repetitions each created 27 times the load during a small disturbance.

**Follow-up:** Why the random part? **Answer:** Without it, all clients that failed at the same moment come back at the same moment.

### More questions, short answers

1. **Which errors do you not repeat?** 400, 401, 403, 422, so everything that will be wrong again.
2. **What does `Retry-After` say?** How many seconds you should wait.
3. **What's degraded operation?** The application works with fewer functions instead of not at all.
4. **How do you process 10,000 documents without hitting limits?** A limit for simultaneous calls, collecting the errors, or the batch interface.

## Quick revision

- Status 200 doesn't mean success. Check the end reason and the content.
- Repeat: only temporary errors, few times, random and growing pauses, time budget, one layer.
- Fallback: tested, counted, last level without a model.
- Circuit breaker: after N failures, don't try for a while.
- Many calls: limit how many run at once, one error doesn't end everything.

```mermaid
flowchart LR
    A["call with<br/>a timeout"] -->|"fails"| B["repeat with<br/>growing pauses"] -->|"still fails"| C["second model"] -->|"fails too"| D["honest message<br/>to the user"]
```

**How to read this diagram**

These are the four lines of defence, from left to right. Each one only comes into play when the previous one wasn't enough.

1. **A timeout:** you never wait for ever.
2. **Repeat with growing pauses:** short disturbances are gone after a few seconds. Most problems end here.
3. **A second model:** for longer failures.
4. **An honest message:** the user learns that it's not working at the moment, and what they can do instead.

If you're only able to build one thing today, take the first one. Without a timeout, none of the others is ever reached, because your program is still waiting.

## Quick self-check

1. Timeout 60 s, 3 repetitions. How long does a user wait in the worst case?
2. An answer has the end reason `max_tokens`. Is repeating with the same settings a good idea?
3. The breaker is open. What happens with a new request?

<details>
<summary>Answers</summary>

1. 4 times 60 seconds plus the pauses, so more than four minutes.
2. No, it would be cut off again. Raise the limit or ask for a shorter answer.
3. It fails at once, without a call, and the fallback takes over.

</details>

## Resources

- [Claude: errors](https://platform.claude.com/docs/en/api/errors): all codes and what they mean
- [Tenacity](https://tenacity.readthedocs.io/): a library for repetitions in Python
- [Martin Fowler: CircuitBreaker](https://martinfowler.com/bliki/CircuitBreaker.html): the pattern explained

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Building LLM applications.

**Previous:** [7: Tool calling](../topic_02_prompts_and_context/07_tool_calling.md) · **Next:** [9: Caching and model routing](09_caching_and_model_routing.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2006_llm_engineering/topic_03_llm_applications/08_reliability_and_errors.md)*
