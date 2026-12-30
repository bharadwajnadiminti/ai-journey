# 6: Reliability

**[Topic 1: Building blocks](../README.md#topic-1-building-blocks)** · **Sub-topic 6 of 11** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [5: Queues and events](05_queues_and_events.md) · **Next:** [7: Design: a support chatbot](../topic_02_ai_system_design/07_design_chatbot.md)

---

## Overview

Everything fails at some point: servers, networks, databases, model providers. A reliable system isn't one in which nothing breaks, but one in which the user hardly notices. In this sub-topic, you learn to measure reliability and the patterns that turn a failure into a small limitation.

**After this sub-topic you can**

- set an SLO and work with an error budget
- choose timeouts, retries and circuit breakers correctly
- calculate how retries can bring down a system
- plan graceful degradation for an AI product
- write a sober report after an incident

**Why an AI Engineer needs it:** your most important dependency is a model provider that has disruptions several times a month. The technical basics for calls are in [Reliability and errors](../../06_llm_engineering/topic_03_llm_applications/08_reliability_and_errors.md). Here, it's about the whole system.

## 1. How reliable should it be?

100% is the wrong goal: unaffordable, and nobody notices the difference, because their own Wi-Fi fails more often. So you set a number:

- **SLI** (indicator): what you measure. "Share of questions that receive a useful answer within 10 seconds."
- **SLO** (objective): the target. "99.5% over 30 days."
- **SLA** (agreement): the contract with the customer, with money back. Always weaker than the SLO.

```python
def allowed(slo, requests_per_month):
    minutes = (1 - slo) * 30 * 24 * 60
    return f"{slo:.2%}: {minutes:6.1f} minutes of complete failure or {(1 - slo) * requests_per_month:6,.0f} failed requests"

for slo in (0.99, 0.995, 0.999, 0.9999):
    print(allowed(slo, 500_000))
```

```text
99.00%:  432.0 minutes of complete failure or  5,000 failed requests
99.50%:  216.0 minutes of complete failure or  2,500 failed requests
99.90%:   43.2 minutes of complete failure or    500 failed requests
99.99%:    4.3 minutes of complete failure or     50 failed requests
```

What's allowed is the **error budget**. It answers an old dispute: may we release something new? If there's plenty of budget left, yes, with courage. If it's used up, first repair. That's a rule and not an opinion.

Measure **from the user's point of view**. "Server is running" says nothing if the answers are empty. For AI, "useful" belongs to it: no refusal by mistake, no broken format, not cut off.

## 2. Timeouts

Without a timeout, one hanging request holds a connection forever. After 100 of them, everything stands still, although only one dependency is slow.

- **Every** external call has a timeout. Also the database.
- Separate for connecting (2 to 5 seconds) and for reading.
- With streaming: a limit for the time to the first token and for the pause between two pieces, and not only for the whole.
- The inner ones shorter than the outer ones. If the browser gives up after 30 seconds, the server needn't calculate for 60.

It's best to pass on the **remaining time**: "you've got 12 seconds left", and each part looks at whether it's still worthwhile.

## 3. Retries, and how they do damage

Repeating helps with short disruptions. With overload, it's fuel on the fire. And it multiplies: three layers with three attempts each make 27 calls out of one.

```python
import random

def storm(retries, capacity=100, arrivals=90, outage=range(10, 15), steps=60, budget=None):
    waiting, failed, load = {}, 0, []
    for t in range(steps):
        due = waiting.pop(t, [])
        jobs = [0] * arrivals + due
        load.append(len(jobs))
        can = 0 if t in outage else (capacity if len(jobs) <= capacity * 1.3 else int(capacity * 0.4))     # overloaded: manages less
        allowed = len(jobs) if budget is None else int(budget * arrivals)
        for attempt in jobs[can:]:
            if attempt < retries and len(waiting.get(t + 1, [])) < allowed:
                waiting.setdefault(t + 1, []).append(attempt + 1)
            else:
                failed += 1
    return max(load), load[-1], failed

for name, kw in (("no retries", dict(retries=0)), ("3 retries at once", dict(retries=3)), ("3 retries, at most 10% extra load", dict(retries=3, budget=0.1))):
    peak, end, failed = storm(**kw)
    print(f"{name:34} peak {peak:4} per second, 45 s after the outage still {end:4}, {failed:5} failed")
```

```text
no retries                         peak   90 per second, 45 s after the outage still   90,   450 failed
3 retries at once                  peak  360 per second, 45 s after the outage still  240,  2550 failed
3 retries, at most 10% extra load  peak   99 per second, 45 s after the outage still   90,   441 failed
```

Look at the second row. The disruption lasted 5 seconds, but the system **doesn't recover by itself**, because the repetitions keep it overloaded. That's called a **metastable failure**. Large outages in the news often look like this.

The rules:

- Only repeat what's temporary (429, 503, timeouts), and only what's idempotent.
- Growing waiting times with randomness (**exponential backoff with jitter**). Respect `Retry-After`.
- **Only one layer** repeats.
- A **budget**: at most 10% of the calls may be repetitions.

```mermaid
flowchart LR
    B["1 click"] --> A["app<br/>3 attempts"] --> S["service<br/>3 attempts each: 9"] --> M["model<br/>3 attempts each: 27 calls"]
```

**How to read this diagram**

A repetition is meant to help. Here you see how it multiplies when every layer does it. Read it from left to right.

1. **One click** by a user.
2. **The app** tries it up to 3 times.
3. **The service** also tries each of these 3 times, so 9.
4. **The model** is called up to 3 times for each of these, so 27.

One click becomes 27 calls. And this happens at exactly the moment when the model is overloaded anyway. With 1,000 users, that's 27,000 calls. So it can't recover.

**The solution:** only repeat in **one** layer, usually the one closest to the problem. All the others pass the error on. In addition, a limit helps: at most 10 percent of all calls may be repetitions.

## 4. Circuit breaker

If a dependency keeps failing, you stop asking for a while. This spares the dependency and saves your users the timeout.

```mermaid
stateDiagram-v2
    [*] --> Closed
    Closed --> Open: too many errors
    Open --> HalfOpen: after 30 seconds
    HalfOpen --> Closed: trial request succeeds
    HalfOpen --> Open: trial request fails
```

**How to read this diagram**

There are three states, and the text on the arrows says when it changes.

1. **Closed:** normal operation, and everything goes through.
2. **Too many errors:** it changes to **Open**. For 30 seconds, no request is sent at all. Your code immediately takes plan B.
3. **After 30 seconds: HalfOpen.** One single trial request may go through.
4. **It succeeds:** back to normal operation.
5. **It fails:** another 30 seconds.

This helps both sides. Your users don't wait for something that isn't working anyway, and the service that's down gets time to recover.

Use a separate breaker for each provider and each model. If there were only one for everything, a problem with the embedding model would also switch off the chat.

```python
class Breaker:
    def __init__(self, limit=5, pause=30): self.limit, self.pause, self.errors, self.open_since = limit, pause, 0, None

    def call(self, now, work, fallback):
        if self.open_since is not None and now - self.open_since < self.pause:
            return fallback(), 0.0                                        # don't ask at all
        try:
            result = work(now)
            self.errors, self.open_since = 0, None
            return result, 1.0
        except TimeoutError:
            self.errors += 1
            if self.errors >= self.limit: self.open_since = now
            return fallback(), 10.0                                       # waited for 10 seconds

def provider(now):
    if 60 <= now < 300: raise TimeoutError
    return "large model"

breaker, waited, answers = Breaker(), 0.0, []
for now in range(0, 420, 2):
    answer, seconds = breaker.call(now, provider, lambda: "second provider"); waited += seconds; answers.append(answer)
print(sorted((a, answers.count(a)) for a in set(answers)))
print(f"waited {waited:.0f} s in total. Without the breaker: {sum(10 if 60 <= t < 300 else 1 for t in range(0, 420, 2))} s")
```

```text
[('large model', 86), ('second provider', 124)]
waited 206 s in total. Without the breaker: 1290 s
```

## 5. Bulkheads

A ship has separate chambers, so that one leak doesn't sink it. In software: separate resources, so that one part can't use up everything.

- Own connection pools for chat and for nightly jobs.
- At most N simultaneous calls per dependency (semaphore).
- Separate limits with the provider for production, tests and evals. A test run that uses up the token limit is a very common reason for an outage.
- At the largest scale: groups of customers on separate copies of the system (**cells**).

```text
one pool for everything          [ job job job job job job job job job job ]    chat gets nothing

separate pools         chat      [ chat chat .    .    .    ]                   goes on working
                       jobs      [ job  job  job  job  job  ]  full, jobs wait
```

**How to read this diagram**

A ship has separate chambers, so that a leak doesn't sink the whole ship. That's where the name bulkhead comes from. The brackets are places for work.

1. **One pool for everything:** ten jobs have taken up all the places. The chat gets nothing, although a chat message would be finished in a second.
2. **Separate pools:** the chat has five places, and the jobs have five. The jobs are full and wait. The chat still has three free and works normally.

You give something up for this: when there are no chats, their places stay empty although jobs are waiting. That's the price for the chat always having room.

Separate what's urgent from what can wait, and the healthy from the unreliable: a slow provider mustn't take away the connections to all the others.

## 6. Graceful degradation

What does the product do when a part is missing? Decide it beforehand, as a table:

| Failure | Instead |
|---|---|
| Large model | Second provider or smaller model, with a hint |
| All models | Search results without an answer: "Here are the most suitable documents" |
| Reranker | Order from the search |
| Vector database | Keyword search in PostgreSQL |
| Redis | Without a cache, limits stricter |
| Tool of an agent | Say so honestly, don't invent anything |
| Database | Read-only operation from the replica |

```python
def answer(question, parts):
    notes = []
    try: hits = parts["vector"](question)
    except ConnectionError: hits = parts["keyword"](question); notes.append("simple search")
    for name in ("large", "second"):
        try:
            text = parts[name](question, hits)
            return text, notes
        except ConnectionError: notes.append(f"{name} not available")
    return "I can't formulate an answer at the moment. These documents fit: " + ", ".join(hits), notes

def broken(*_): raise ConnectionError
ok = {"vector": lambda q: ["leave.md"], "keyword": lambda q: ["leave.md", "travel.md"], "large": lambda q, h: f"30 days [{h[0]}]", "second": lambda q, h: f"30 days, according to {h[0]}"}
for failed in ([], ["large"], ["vector", "large"], ["large", "second"]):
    print(f"{str(failed):22}", answer("leave?", {k: broken if k in failed else v for k, v in ok.items()}))
```

```text
[]                     ('30 days [leave.md]', [])
['large']              ('30 days, according to leave.md', ['large not available'])
['vector', 'large']    ('30 days, according to leave.md', ['simple search', 'large not available'])
['large', 'second']    ("I can't formulate an answer at the moment. These documents fit: leave.md", ['large not available', 'second not available'])
```

A fallback that has never been used doesn't work when you need it. So send 1% of the ordinary traffic through it permanently, and run the evals for it too: the prompt for the second provider has to be tested just like the first.

**The most dangerous case with AI** isn't failure but a wrong answer without an error message. No circuit breaker helps against that. Only checks (sources, format, limits), monitoring of quality, and people at the important points.

## 7. No single point of failure

Look for each box of which there's only one. Two copies in separate **availability zones** are the normal case for important services. Two regions only if one hour of failure is really expensive: it doubles the costs and creates new problems with the data ([Infrastructure as Code, High Availability and Disaster Recovery](../../12_aws/topic_09_production_architecture/41_iac_ha_dr.md)).

For data, two numbers count: **RPO** (how much data may be lost?) and **RTO** (how long may recovery take?). A backup that has never been restored is a hope and not a backup.

## 8. Practising and learning

- **Game day**: switch something off on purpose, during working hours, with everybody present. First in the test environment.
- **Runbook**: for each alarm, a short page: what does it mean, what do I do first, how do I go back?
- **Post-mortem**: after an incident. Course, effect, causes, what helped, what we change. **Without blame**: "Asha deleted the index" is no cause. "A single command could delete the index without a question" is one.

In an incident, first **stop the damage** (go back), and then look for the cause.

## How an AI Engineer uses this

Tuesday, 14:10. The model provider reports "increased error rates". 30% of the calls fail, the rest take 25 seconds.

- **14:10** The breaker for the large model opens after 5 errors in 20 seconds. New questions go to the second provider. Users see a small hint: "Limited operation".
- **14:12** Alarm to you: error budget is being used up at 12 times the ordinary speed. You open the runbook and don't have to decide anything.
- **14:15** The nightly evals, which a colleague has just started by hand, compete with the users for the limit of the second provider. They have their own, smaller limit (bulkhead) and are the first to stop.
- **15:40** The provider is healthy again. The breaker sends trial requests, closes, and everything returns by itself.

Balance: 1.2% of the questions failed instead of 30%. In the post-mortem, one improvement: the answers of the second provider had no page numbers in 8% of cases, because its prompt was two versions old. Since then, both prompts are in the same eval run.

Nobody had to be a hero. That's the sign of a good system.

## Common mistakes

- Aiming for 100%, or having no goal at all.
- Calls without a timeout.
- Retries in every layer.
- A fallback that has never been tried out.
- Measuring only whether the server responds and not whether the answer is useful.
- Tests and production share one limit.
- Looking for a guilty person.

## Interview questions with answers

**Question 1: The LLM provider fails. What does your system do?**

**Answer:** Several stages. Short timeouts and one or two repetitions with random waiting times for small disruptions. If the errors pile up, a circuit breaker opens, and requests go to a second provider or a smaller model, with a prompt that's tested regularly. If that's missing too, the user gets the search results without a formulated answer, or a stored answer for frequent questions. Jobs that aren't urgent remain in the queue. The user is told honestly about the limitation. And the fallback permanently receives a small share of the traffic, so that I know that it works.

**Why it matters:** The standard question for reliability with AI. The tested fallback is the detail that distinguishes experience.

**Real example:** In a disruption of 90 minutes, 1.2% of the questions failed instead of 30%.

**Follow-up:** What's difficult about a second provider? **Answer:** Prompts, tool formats and structured output differ, and the data protection has to be clarified there as well.

---

**Question 2: What's an error budget, and what's it good for?**

**Answer:** If the target is 99.5%, 0.5% may fail. This is the budget: around 3.6 hours a month. As long as there's some left, the team releases new things. If it's used up, stability comes first. This makes reliability a quantity that one can plan with, instead of a matter of taste. The alarm is also based on it: if the budget is being used up much more quickly than planned, somebody is woken. If it's only a little quicker, a ticket is enough.

**Why it matters:** Shows that you see reliability as a trade-off.

**Real example:** After we had used up the budget on the 12th of the month, we moved a release and repaired the timeouts first.

**Follow-up:** What would be a good SLI for a RAG assistant? **Answer:** The share of questions with a complete answer with a valid source within 10 seconds, plus a sample of quality by a judge.

### More questions, short answers

1. **What does jitter do?** Spreads repetitions randomly, so that not everyone comes at the same time.
2. **RPO and RTO?** Permitted loss of data and permitted time until recovery.
3. **What's a bulkhead?** Separate resources, so that one part doesn't use up everything.
4. **What do you do first in an incident?** Limit the damage, usually by going back.

## Quick revision

- SLI, SLO, error budget, from the user's point of view.
- Timeout everywhere, inside shorter than outside.
- Retries: only one layer, with jitter and a budget.
- Circuit breaker, bulkheads, graceful degradation as a table.
- Test the fallback permanently.
- Post-mortem without blame.

## Quick self-check

1. SLO 99.9% with 2 million requests a month: how many may fail?
2. Browser, API and worker each repeat up to 3 times (4 attempts). How many calls at most?
3. Your fallback was last tested in March. What's it worth?

<details>
<summary>Answers</summary>

1. 2,000.
2. 4 x 4 x 4 = 64.
3. Unknown, and presumably little: prompts, models and keys have changed since.

</details>

## Resources

- [Google SRE book](https://sre.google/sre-book/table-of-contents/): free, chapters on SLOs and overload
- [AWS Builders' Library: timeouts, retries and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/): the best text about it
- [Metastable failures in the wild](https://www.usenix.org/conference/osdi22/presentation/huang-lexiang): why systems don't recover by themselves

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Building blocks.

**Previous:** [5: Queues and events](05_queues_and_events.md) · **Next:** [7: Design: a support chatbot](../topic_02_ai_system_design/07_design_chatbot.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2015_system_design/topic_01_building_blocks/06_reliability.md)*
