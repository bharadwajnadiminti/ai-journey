# 36: Cost Optimisation, Fault Tolerance and Resilience

**[Topic 8: Monitoring, security and cost](../README.md#topic-8-monitoring-security-and-cost)** · **Sub-topic 36 of 43** · [All topics](../README.md) · [Exercises for Topic 8](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [35: LLM Observability, Logging and Monitoring](35_llm_observability_aws.md) · **Next:** [37: Enterprise RAG Architecture](../topic_09_production_architecture/37_enterprise_rag_architecture.md)

---

## PART A: Topic Overview

### Two questions every manager asks

Your assistant works, it's secured, and you can see what it's doing. Now two questions come up that decide whether the project survives:

**"Why is it so expensive?"** During the test with 20 people, the assistant cost 15 dollars a month. Now 5,000 people use it, and the bill is 9,000 dollars. Somebody in finance has noticed.

**"Why was it down yesterday?"** The model was overloaded for eight minutes. Your application waited, more and more requests piled up, and in the end, nothing worked any more, not even the pages that don't need a model at all.

### Why both belong together

At first glance, saving money and staying reliable are two different things. In practice, they constantly pull against each other.

More safety usually costs money: a second database, containers that wait for a failure, retries that cost tokens. Saving money usually costs safety: fewer containers, a single availability zone, a cheaper model.

So the right question is never "How do I make it as cheap as possible?" or "How do I make it as reliable as possible?" It's: **"How much is it worth to us if this part works?"** A chat for customers in the middle of a purchase deserves more than a nightly report that can just as well finish two hours later. If you treat everything the same, you either pay too much or risk too much.

### Three words that are often mixed up

**Cost optimisation** means getting the same benefit for less money. It doesn't mean using the cheapest thing. An answer that costs half as much but is wrong is expensive.

**Fault tolerance** means that something breaks and the user doesn't notice. One of three containers crashes, and the other two carry on.

**Resilience** is broader. It means that a system copes with problems of all kinds: it continues to work with reduced functions, doesn't pull other systems down with it, and recovers on its own. The user perhaps notices something ("Suggestions are currently not available"), but can continue working.

---

## PART B: Important Concepts, Explained One at a Time

### 1. Where does the money go?

Before you save, you have to know what for. Many people guess wrongly. With an AI application, there are typically four blocks:

- **Tokens.** Every question costs input and output. Grows with use.
- **Things that always run.** The vector database, the load balancer, NAT gateways, SageMaker endpoints, containers. They cost the same at three in the morning as at noon.
- **Data.** Storage, backups, and especially logs.
- **Data transfer.** Traffic to the internet and between availability zones.

With small projects, the second block is almost always the largest. A test project with ten questions a day costs hardly anything for tokens, but the vector database and the NAT gateway run around the clock. With large projects, it turns around, and tokens dominate.

That's why the first step is always the same: look at **Cost Explorer**, group by service, and begin with the largest block. Saving 50 percent of something that makes up 3 percent of the bill isn't worth your time.

### 2. Tokens: input is the hidden half

An output token costs several times as much as an input token, often five times. So people think the answers are the expensive part. But look at a typical RAG request:

```text
Input:   system prompt 600 + tool descriptions 900 + passages 3,500 + history 2,000 = 7,000 tokens
Output:  250 tokens
```

Even if output is five times as expensive, the input here costs more than five times as much as the output. So with RAG and agents, the savings are mostly in the input. Three questions help:

- Do you really need ten passages? With good reranking, four are often enough, and the answers sometimes even become better.
- Does the whole history have to be sent along? Often a summary of the older messages plus the last few in full is enough.
- Does every request need all 15 tool descriptions?

### 3. Prompt caching: the easiest saving

Many requests begin with the same text: the system prompt, the rules, the tool descriptions. With **prompt caching**, the model remembers this beginning. The next time, it reads it from the cache, and you pay about 90 percent less for this part. It's quicker as well.

Three rules decide whether it works:

**Everything fixed goes to the front, everything variable to the back.** The cache only works as long as the beginning is identical, character by character. One changed character, and everything after it has to be calculated again. So never write the date or the name of the user at the beginning.

**It must be long enough.** Each model has a minimum length, usually from about 1,000 tokens. Shorter beginnings aren't stored, without an error message.

**It must be used often enough.** Normally, the cache lasts 5 minutes and starts again with each use. Writing costs about 25 percent more than normal input with many models. If you ask the same thing only once an hour, you pay more and save nothing. Some models offer a duration of one hour, and writing is then more expensive.

You can see whether it works in the field `cacheReadInputTokens` of each answer. If it's always 0, something at the beginning is changing.

### 4. The right model for each task

Not every task needs the most capable model. An application often consists of several steps, and they differ greatly in difficulty:

| Step | Difficulty | Sensible choice |
|---|---|---|
| "Is this a question about leave, salary or IT?" | Low | Smallest model |
| Rewrite a question for the search | Low | Small model |
| Answer from three clear passages | Medium | Medium model |
| Compare contracts and explain contradictions | High | Large model |

The price difference between the smallest and the largest model is often a factor of ten to twenty. If 70 percent of your questions are simple and go to a small model, the bill falls considerably.

For models of the same family, Bedrock has **Intelligent Prompt Routing**. It estimates for each question which of two models is sufficient. AWS speaks of savings of up to 30 percent. You can also do it yourself with a small classification step and then have full control.

What matters is how you decide: measure it with your test set from [21: Model evaluation](../topic_04_bedrock/21_model_evaluation_finetuning.md). Without measuring, you don't know whether you've saved money or quality.

### 5. Not everything has to be immediate

Bedrock offers the same model at different prices, depending on how urgent it is:

**Standard** is the normal case.

**Priority** costs more, and your requests go first. This is for customers who are waiting.

**Flex** is cheaper, but can take longer. This suits evaluations, summaries in the background, and agents that nobody is watching.

**Reserved** is capacity that you book for one or three months. This only pays off for large, steady amounts, from 100,000 input tokens per minute.

**Batch** is for large amounts without any hurry. You put a file with thousands of prompts into S3 and collect the results later. For many models, this costs about half.

Not every model supports every level. This is stated on the model's page in the documentation. But ask yourself about every function: is anybody waiting for this? Creating summaries of 50,000 old support cases overnight as a batch instead of in real time halves the bill, and nobody notices a difference.

### 6. The things that always run

For the block "always running", there are four levers.

**Switch off what nobody uses.** Test environments don't need to run at night and at weekends. A week has 168 hours. If you only use an environment on 50 of them, you save 70 percent.

**Use serverless where the load is uneven.** Lambda and DynamoDB on demand cost almost nothing when nobody comes.

**Use Spot for work that can be interrupted.** Fargate Spot and EC2 Spot are up to 70 or 90 percent cheaper. In return, AWS can take the capacity away with two minutes' notice. For workers that read from a queue, that's fine, because the message simply comes back.

**Commit yourself to what you surely need.** With a Savings Plan, you promise to use a certain amount per hour for one or three years, and you get a considerable discount. But only do this after a few months, when you know your basic load. A commitment to something you no longer need isn't a saving.

### 7. Limits and brakes: so that a mistake doesn't become a catastrophe

A normal programming mistake costs time. A programming mistake with an LLM costs money. A loop that keeps calling the model can burn thousands of dollars in one night.

That's why you need brakes on several levels:

**For each call:** always set `maxTokens`. **For each request:** a limit on the steps of an agent. **For each user:** a daily limit, so that one person can't use up everything. **For the whole account:** a budget.

About budgets, there's an important change. The classic AWS Budgets is only updated a few times a day. So if something goes wrong at night, the email comes in the morning. For Bedrock, there's now the **AI cost budget**. It shows the spending within minutes, and it can also **block** new requests to Bedrock when the limit is reached.

The blocking has conditions: you have to use AWS Organizations, set up the budget in the management account, and it always applies to a whole account. And think about what it means: at the limit, **your application stops for all users**. For development accounts, that's perfect. In production, you usually prefer an early alarm and an emergency plan.

### 8. Everything fails at some point

Now to the second half. The most important change in thinking is this: a failure isn't an exception but a normal event that you plan for.

A container crashes. A model is overloaded. A network connection is lost. With one server, that happens rarely. With hundreds of building blocks, something is always broken somewhere. So a professional doesn't ask: "How do I prevent this?" but **"What happens then?"**

For each building block in your drawing, ask three questions:

1. What does the user see if this is missing?
2. Does anything else fail because of it?
3. How does it come back, and does anybody have to do something for it?

### 9. Timeouts: the most important number that nobody sets

Imagine the model doesn't answer. No error, just nothing. How long does your program wait?

With boto3, the default is 60 seconds, and then it tries again, up to several times. So a user may wait for minutes. In the meantime, the request occupies a place in your application. With 40 places and 5 new requests per second, all of them are occupied after 8 seconds. From then on, **nobody** is served any more, even with requests that have nothing to do with the model.

This way, a slow building block brings down the whole application. A slow service is therefore more dangerous than one that fails immediately.

So set a time limit for every call to another system. For the search, for example, 2 seconds, because it normally takes 0.2. For the model, longer, because long answers need their time. And set an overall limit for the whole request, a **deadline**. When it's reached, you give up and tell the user honestly.

### 10. Retries: helpful medicine, dangerous in large amounts

Many errors are gone after a moment. So you try again. But if everybody does this at the same time, something nasty happens. The model is overloaded. 1,000 clients get an error and try again **immediately**. Now it receives the normal load plus 1,000 repeats. It remains overloaded, everybody tries again, and it never gets out of this. This is called a **retry storm**.

Four rules prevent it:

1. **Wait longer each time:** 1 second, 2, 4, 8. This is called exponential backoff.
2. **Add chance:** not exactly 2 seconds, but somewhere between 0 and 2. This way, not everybody comes at the same moment. This is called **jitter**.
3. **Limit it.** After a few attempts, that's enough.
4. **Only repeat what can get better.** An overload passes. An invalid request remains invalid even the tenth time.

With Bedrock, you see the difference from the error code. **429** usually means that **you** have exceeded your quota. Slow down or request a higher one. **503** means that the service has too little capacity right now. A higher quota doesn't help here. A quota isn't a reservation.

```text
1,000 clients get an error at second 0

all at once       ||||||||||                    ||||||||||                     overloaded again each time
                  second 0                      second 1

with jitter       |||||||||| | |  || |  | | |   | |  |  ||  |   |  | |   |     the service can work them off
                  second 0
```

**How to read this diagram**

Each vertical line `|` is a client that tries again after an error at second 0.

1. **All at once:** all 1,000 clients wait exactly one second and try again at the same moment. The service receives 1,000 requests in one instant, is overloaded again, and everybody gets an error again. This repeats itself.
2. **With jitter:** each client waits a **random** time. So the same 1,000 attempts are spread out. The service can work them off one after the other.

It's the same number of requests in both cases. Only the distribution decides whether the service recovers.

In code, it's one single word: instead of `sleep(2)`, you write `sleep(random.uniform(0, 2))`. Together with growing pauses (1, 2, 4, 8 seconds) and a maximum number of attempts, this is the right way to repeat.

### 11. Repeating without doing it twice

There's a trap with repeating. The agent submits a leave request. The HR system enters it, but the answer gets lost on the way. Your program thinks that it failed and tries again. Now there are two requests.

The solution is called **idempotency**: a repeated action has the same effect as a single one. You give each action a unique ID. The receiving system remembers it. If the same ID arrives again, it does nothing and returns the earlier result.

For pure reading, you don't need this. For everything that changes something, you do: payments, bookings, emails, orders.

### 12. The circuit breaker

If a model has failed five times in a row, it will most likely fail the sixth time too. Nevertheless, each new user waits 20 seconds for the timeout first.

A **circuit breaker** remembers this. After several failures in a row, it "opens" and doesn't let any requests through to this model for 30 seconds. Your application immediately goes to plan B. After the pause, it tries again. If that works, everything returns to normal.

This has two advantages: your users don't wait in vain, and the overloaded service gets time to recover.

```mermaid
stateDiagram-v2
    Closed: Closed, requests go through
    Open: Open, straight to plan B
    Half: Half open, one attempt
    Closed --> Open: several failures in a row
    Open --> Half: after 30 seconds
    Half --> Closed: it works again
    Half --> Open: still broken
```

**How to read this diagram**

Imagine a fuse in the electricity box. The three boxes are its states.

1. **Closed:** normal operation. Every request goes through to the model.
2. **Open:** the model has failed several times in a row. For 30 seconds, nothing is sent to it any more. Your application goes to plan B immediately, for example to a second model.
3. **Half open:** the 30 seconds are over. **One** request may try it.
4. If it works, everything goes back to normal. If not, it's open for another 30 seconds.

The names confuse everybody at first. **Closed** is good here: the circuit is closed, and the current flows.

**What's the use of it?** Without the breaker, each user waits 20 seconds for a timeout before plan B begins. With it, only the first few have to. And the overloaded service gets time to recover.

### 13. Plan B: what do you offer when the model is missing?

The most valuable thing you can do for the resilience of an AI application isn't technical. Sit down with the business side and ask: "What should happen if the model doesn't answer for ten minutes?" There's almost always something better than an error message.

A typical ladder from good to makeshift:

1. The same model through an **inference profile** that spreads requests over several regions. Bedrock does this by itself.
2. A **different model** that you've tested with your prompts beforehand.
3. An answer from the **cache**, if somebody has asked the same thing before.
4. **Only the search results:** "I can't write an answer right now, but these three documents fit your question."
5. An **honest message** and a way to a person, or the promise of an answer by email.

Level 4 is particularly good with RAG and costs you ten lines of code. This principle is called **graceful degradation**: the system doesn't fall over but takes a step back.

For users in India, there's something practical about level 1: for some models, there's an **India inference profile** that only distributes requests between Mumbai and Hyderabad. The data stays in the country, and you still aren't dependent on one region. A **global** profile has access to even more capacity, but the processing can then take place in other countries. So clarify first whether that's allowed.

### 14. Separate, so that not everything sinks at once

Large ships are divided into chambers. If water gets into one, the ship doesn't sink. In software, you do the same.

If creating reports and the chat share the same application, a large report can paralyse the chat. So give them separate containers. If all functions use the same model quota, a nightly batch job can block the customers. So move it to batch processing, which has its own quota. If you serve many customers, one of them mustn't be able to use up everything. That's what [39: Multi-tenancy and async work](../topic_09_production_architecture/39_multitenancy_async.md) is about.

This applies to accounts too. The Bedrock quota applies per account and region. If tests and production run in the same account, a load test can bring down production.

### 15. Practise failing

You only know that a plan B works once you've seen it. Many teams discover during a real incident that their backup model expects a different prompt format or that they have no permission for it.

So break something on purpose, first in the test environment. Stop a container. Take away the model's permission. Slow down the database. AWS has a service for this, **AWS Fault Injection Service**, which triggers such failures in a controlled way and stops automatically as soon as an alarm goes off. For the beginning, though, a simple test in Python that lets the model "fail" is enough.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: What happens when the model doesn't answer

```mermaid
flowchart TD
    Q[Question] --> B{Circuit breaker<br/>is the model available?}
    B -- yes --> M1[Main model]
    M1 -- "answer" --> OK[Answer to the user]
    M1 -- "429 or 503" --> R{Attempts and<br/>time left?}
    R -- "yes, wait a little" --> M1
    R -- no --> M2
    B -- "no, paused" --> M2[Second model]
    M2 -- "answer" --> OK
    M2 -- "error" --> D[Show only the<br/>documents found]
    D --> H[Honest message:<br/>the assistant is currently limited]
```

**How to read this diagram**

Follow the question from the top.

1. **Circuit breaker:** is the model available? If it's already known that it isn't answering, the way leads directly to the second model. Nobody waits in vain.
2. **Main model:** normally, it answers, and you're finished.
3. **429 or 503:** are there still attempts **and** time left? Then wait a little and try again. That's the arrow that leads back.
4. **No:** on to the second model.
5. If that fails too, show the **documents that were found**. The user can read them themselves.
6. And an **honest message** that the assistant is limited at the moment.

There are several ways, but each ends with something useful for the user. No arrow ends at an empty error page.

The retry is limited in two ways. Three attempts sound harmless, but if each takes 20 seconds, the user is long gone.

Official reference: [Capacity best practices for Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/scaling-throughput-best-practices.html)

### Diagram 2: Brakes for costs on four levels

```mermaid
flowchart LR
    C["One call<br/>maxTokens"] --> R["One request<br/>max. 8 agent steps"]
    R --> U["One user<br/>daily limit in DynamoDB"]
    U --> A["Whole account<br/>AI cost budget"]
    A --> AL["80 percent: alarm<br/>100 percent: block or decide"]
```

**How to read this diagram**

The four boxes are four brakes, from the smallest to the largest.

1. **One call:** `maxTokens` limits the length of an answer. It works immediately.
2. **One request:** an agent may do at most 8 steps. Otherwise, a confused agent would go round and round.
3. **One user:** a daily limit in DynamoDB. A single person, or a script in their name, can't use up everything.
4. **The whole account:** a budget for all the AI costs. At 80 percent, there's an alarm, and at 100 percent, it's blocked, or somebody decides.

The brakes become slower and rougher from left to right. The first one affects only one answer and nobody notices it. The last one takes effect only after hours, because AWS reports costs with a delay, and it affects everybody.

If the brakes on the left work well, you'll never need the one on the right. But it should be there.

Official reference: [Blocking Amazon Bedrock usage with an AI cost budget](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-action-block-bedrock.html)

---

## PART D: AI Engineering Use Case

### The business problem

A publishing house runs a research assistant. 5,000 employees ask 120,000 questions a month. In addition, 200,000 articles are summarised every month. The bill has grown to 9,000 dollars. And three weeks ago, there was an outage of 40 minutes, although Bedrock itself had only had problems for 8.

### The design

```mermaid
flowchart TD
    U[Employees] --> API[Chat API]
    API --> CL{Simple question?<br/>small model decides}
    CL -- "yes, 65 percent" --> S[Small model]
    CL -- "no" --> L[Large model<br/>with prompt caching]
    L -. "not available" .-> S
    S -. "not available" .-> DOC[Only show documents]
    ART[New articles] --> BATCH[Batch job at night]
    BATCH --> S3[(Results in S3)]
```

**How to read this diagram**

Follow the solid arrows first. That's the normal day.

1. A small model decides: is this a simple question?
2. **Yes, 65 percent:** the small model answers. That's cheap.
3. **No:** the large model answers. Because its instructions are always the same, prompt caching saves a part of the costs.

Now the **dotted** arrows. They're for the bad day:

4. The large model isn't available: the small one takes over. The answers are perhaps a little worse.
5. The small one isn't available either: only the documents that were found are shown.

**At the bottom:** new articles are processed at night as a batch job, because nobody is waiting for them. That costs about half.

So one drawing contains both topics: the solid arrows save money, and the dotted ones keep the system running.

### Building it, decision by decision

**Decision 1: Look first, then save.** The team spent one day only on measuring. The result surprised them: the summaries cost more than the chat. Nobody had suspected that, because nobody saw them.

**Decision 2: The summaries become a batch job.** Nobody waits for them. The model stayed the same, and so did the quality. The cost of this part was halved. Effort: two days.

**Decision 3: Prompt caching for the chat.** The system prompt and tool descriptions had 3,200 tokens and were the same every time. But at first, the cache didn't work. The cause was a line at the very beginning: "Today is 14 November 2026, 10:42." The team moved it to the end of the prompt, into the user's message. After that, the cache took effect.

**Decision 4: Fewer passages.** The test set showed that with 5 passages instead of 12, the quality remained the same, as long as a reranker was used.

**Decision 5: Simple questions go to the small model.** This was introduced last, because it's the only change that can affect the quality. The test set showed: no measurable difference for 65 percent of the questions.

In the end, the bill was about 3,300 dollars instead of 9,000. Notice the order: first what doesn't touch the quality (batch, caching), and only at the end what might affect it (a different model).

### The 40-minute outage

Why did 8 minutes of Bedrock problems turn into 40 minutes of downtime? The analysis showed a chain:

1. The model answered slowly. The application had no time limit of its own and waited up to 60 seconds.
2. boto3 repeated the call several times on its own. LangChain repeated it too. One question became up to 15 calls.
3. All places in the containers were occupied by waiting requests. The health check no longer received an answer either.
4. The load balancer considered the containers to be broken. ECS stopped them and started new ones.
5. Users kept reloading the page. The new containers were immediately overrun and also considered broken.

So the application had brought itself down, long after Bedrock was working again. The fixes were small: a time limit of 45 seconds for the whole request, retries in only **one** place, a second model, and a health check that doesn't depend on the model.

### What can go wrong

- **Retries on several levels.** boto3 tries 3 times, LangChain 3 times, the queue 3 times. This makes 27 calls. Decide on one level, and switch it off on the others.
- **The health check asks the model.** Then a problem at Bedrock takes all your containers out of service. The health check should only say whether **this container** is all right.
- **The second model was never tested.** It needs a slightly different prompt and returns unusable JSON.
- **Saving in the wrong place.** Two engineers work for a week to save 40 dollars a month.

---

## PART E: Integration with AI Engineering Technologies

### A robust call to the model

This file brings together time limits, retries with jitter, the circuit breaker and the second model. Libraries can do this too, but if you've built it once yourself, you understand what they do.

```python
# resilient.py
import logging
import random
import time

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError, ConnectTimeoutError, EndpointConnectionError, ReadTimeoutError

log = logging.getLogger("resilient")

# We do the retries ourselves, so boto3 makes only one attempt.
bedrock = boto3.client(
    "bedrock-runtime",
    config=Config(connect_timeout=3, read_timeout=20, retries={"total_max_attempts": 1}),
)

RETRY_CODES = {
    "ThrottlingException",
    "ServiceUnavailableException",
    "ModelNotReadyException",
    "InternalServerException",
}


class AllModelsFailed(Exception):
    pass


class CircuitBreaker:
    """Stops asking a model for a while after several failures in a row."""

    def __init__(self, max_failures=5, pause_seconds=30):
        self.max_failures = max_failures
        self.pause_seconds = pause_seconds
        self.failures = 0
        self.closed_until = 0.0

    def allows(self) -> bool:
        return time.monotonic() >= self.closed_until

    def success(self):
        self.failures = 0

    def failure(self):
        self.failures += 1
        if self.failures >= self.max_failures:
            self.closed_until = time.monotonic() + self.pause_seconds
            self.failures = 0


breakers: dict[str, CircuitBreaker] = {}


def can_be_retried(error: Exception) -> bool:
    if isinstance(error, ClientError):
        return error.response["Error"]["Code"] in RETRY_CODES
    return isinstance(error, (ConnectTimeoutError, ReadTimeoutError, EndpointConnectionError))


def ask(messages, models: list[str], deadline_seconds=45, attempts_per_model=2, max_tokens=800):
    """Tries the models in order until one answers or the time is up."""
    deadline = time.monotonic() + deadline_seconds
    for model in models:
        breaker = breakers.setdefault(model, CircuitBreaker())
        for attempt in range(attempts_per_model):
            if not breaker.allows() or time.monotonic() >= deadline:
                break
            try:
                response = bedrock.converse(
                    modelId=model,
                    messages=messages,
                    inferenceConfig={"maxTokens": max_tokens},
                )
                breaker.success()
                blocks = response["output"]["message"]["content"]
                return "".join(b["text"] for b in blocks if "text" in b), model
            except Exception as error:
                if not can_be_retried(error):
                    raise
                breaker.failure()
                log.warning("model %s failed: %s", model, type(error).__name__)
                pause = random.uniform(0, min(8, 0.5 * 2 ** attempt))
                if time.monotonic() + pause >= deadline:
                    break
                time.sleep(pause)
    raise AllModelsFailed()
```

Go through the important places:

**`total_max_attempts: 1`** switches off the retries of boto3. We do them ourselves, so that they don't multiply.

**`can_be_retried`** decides whether another attempt makes sense. A `ValidationException` isn't in the list. If your request is wrong, it's passed on immediately, so that you notice your mistake and don't pay for useless attempts.

**`deadline`** is the time limit for everything together. Before each pause, the code checks whether there's still enough time. It doesn't make sense to wait 4 seconds if the user has given up after 2.

**`random.uniform(0, ...)`** is the jitter. The pause is random between zero and the upper limit, and the limit doubles each time.

**The answer contains the name of the model.** Write it into your record from [35: LLM observability](35_llm_observability_aws.md). If the second model is suddenly answering 30 percent of the questions, you should know about it.

For a simple application without a second model, one line is enough, and boto3 does the rest:

```python
Config(connect_timeout=3, read_timeout=30, retries={"total_max_attempts": 4, "mode": "standard"})
```

### With streaming, it's trickier

If you send the answer piece by piece and the model fails in the middle, you can't simply start again with another model. The user has already read half a sentence. The usual solution: switch only as long as **nothing** has been sent yet. After that, end the answer with a note such as "The connection was interrupted" and a button for trying again.

### Prompt caching in code

```python
response = bedrock.converse(
    modelId=MODEL_ID,
    system=[
        {"text": LONG_FIXED_INSTRUCTIONS},
        {"cachePoint": {"type": "default"}},
    ],
    messages=[
        {"role": "user", "content": [
            {"text": f"Date: {today}\n\n{passages}\n\nQuestion: {question}"},
        ]},
    ],
    inferenceConfig={"maxTokens": 800},
)
usage = response["usage"]
print("read from cache:", usage.get("cacheReadInputTokens", 0))
print("written to cache:", usage.get("cacheWriteInputTokens", 0))
```

`LONG_FIXED_INSTRUCTIONS` is your system prompt, the text that's the same in every request. `today`, `passages` and `question` are the values that change each time.

Everything before the `cachePoint` is remembered. The date is now at the bottom, where it does no harm. Run this twice in a row. The first time, "written" should be above 0, and the second time, "read". If both remain 0, the text is too short, or the model doesn't support caching.

### Cheaper for background work

```python
response = bedrock.converse(
    modelId=MODEL_ID,
    messages=messages,
    inferenceConfig={"maxTokens": 500},
    serviceTier={"type": "flex"},
)
```

One line, a lower price, and longer waiting times. Check on the model's page whether it supports `flex` and with which API.

### A daily limit for each user

```python
# limits.py
import time

import boto3
from botocore.exceptions import ClientError

table = boto3.resource("dynamodb").Table("llm-usage")


class LimitReached(Exception):
    pass


def reserve(user_id: str, tokens: int, daily_limit: int) -> str:
    """Reserves tokens before the call. Raises an error if the limit is reached."""
    if tokens > daily_limit:
        raise LimitReached(user_id)
    day = time.strftime("%Y-%m-%d", time.gmtime())
    try:
        table.update_item(
            Key={"pk": f"USER#{user_id}", "sk": f"DAY#{day}"},
            UpdateExpression="ADD tokens :new SET expires_at = :expires",
            ConditionExpression="attribute_not_exists(tokens) OR tokens <= :room",
            ExpressionAttributeValues={
                ":new": tokens,
                ":room": daily_limit - tokens,
                ":expires": int(time.time()) + 7 * 86400,
            },
        )
    except ClientError as error:
        if error.response["Error"]["Code"] == "ConditionalCheckFailedException":
            raise LimitReached(user_id) from error
        raise
    return day


def correct(user_id: str, day: str, reserved: int, used: int) -> None:
    """After the call, replaces the estimate with the real number."""
    table.update_item(
        Key={"pk": f"USER#{user_id}", "sk": f"DAY#{day}"},
        UpdateExpression="ADD tokens :difference",
        ExpressionAttributeValues={":difference": used - reserved},
    )
```

Why the detour of first **reserving** and then **correcting**? Before the call, you don't know how long the answer will be. If you only counted afterwards, a user could start 100 requests at the same time, and all of them would be let through, because nothing has been counted yet. So you first reserve the most it could cost, and give back the rest afterwards.

`ConditionExpression` makes sure that DynamoDB checks and adds in **one** step. So two simultaneous requests can't both take the last remaining amount. The check at the top is needed because the condition always lets the first entry of a day through, no matter how large it is.

This is how you use it:

```python
day = reserve(user_id, estimated_input + 800, daily_limit=200_000)
try:
    answer, used = call_model(...)
except Exception:
    correct(user_id, day, estimated_input + 800, 0)
    raise
correct(user_id, day, estimated_input + 800, used)
```

`estimated_input` is a rough estimate of the tokens in your prompt. The number of characters divided by four is good enough for English. The 800 is the `maxTokens` of the answer. `call_model` stands for your own model call, which returns the answer and the number of tokens that were really used.

### FastAPI: health check and plan B

```python
@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask")
def ask_question(question: Question):
    passages = search(question.text)
    try:
        answer, model = ask(build_messages(question.text, passages), models=[MAIN, SECOND])
        return {"answer": answer, "sources": [p.title for p in passages]}
    except AllModelsFailed:
        return {
            "answer": None,
            "notice": "I can't write an answer at the moment, but these documents fit your question.",
            "sources": [p.title for p in passages],
        }
```

The function `ask` and the error `AllModelsFailed` come from the file `resilient.py` further above. `search` and `build_messages` are your own functions for finding the passages and for building the message. `MAIN` and `SECOND` are the IDs of the two models.

The health check deliberately says nothing about Bedrock. And in an emergency, the user still gets the most valuable part: the right documents.

### LangChain and LangGraph

LangChain has the second model built in:

```python
from langchain_aws import ChatBedrockConverse

main = ChatBedrockConverse(model=MAIN, max_tokens=800, config=boto_config)
second = ChatBedrockConverse(model=SECOND, max_tokens=800, config=boto_config)
llm = main.with_fallbacks([second])
```

`boto_config` is the same `Config` object with the timeouts and the limited number of attempts that you saw above.

In LangGraph, you can define a `RetryPolicy` for each node and limit the steps with `recursion_limit`. With a **checkpointer**, such as one that uses DynamoDB, the graph remembers its state after each step. If the container crashes in step 6 of 8, it continues from there. This saves time and also money, because the first five steps aren't paid for twice.

---

## PART F: Practical Implementation

> **Cost warning:** Creating budgets costs nothing or very little. Tests with deliberate failures cause real calls. AWS Fault Injection Service is billed per minute of each action. Try everything in a test account first.

### Step 1: Find out what the money is spent on

```shell
aws ce get-cost-and-usage --time-period "Start=2026-11-01,End=2026-12-01" --granularity MONTHLY --metrics UnblendedCost --group-by "Type=DIMENSION,Key=SERVICE" --query "reverse(sort_by(ResultsByTime[0].Groups, &to_number(Metrics.UnblendedCost.Amount)))[:10].[Keys[0],Metrics.UnblendedCost.Amount]" --output table --profile learn
```

The text after `--query` looks complicated, but it only says: sort the services by their costs, turn the order around, and show the ten most expensive ones.

Each call of this API costs one cent. In the console, it's free, and for the beginning, it's clearer: **Billing and Cost Management > Cost Explorer**.

Models from other providers on Bedrock may appear as separate entries, because they're billed through the AWS Marketplace. So don't only look for "Bedrock".

### Step 2: Assign costs to a project

An **application inference profile** is a label for a model. You call the profile instead of the model, and the costs are assigned to its tags.

```shell
aws bedrock create-inference-profile --inference-profile-name research-chat --model-source copyFrom=arn:aws:bedrock:ap-south-1:YOUR_ACCOUNT_ID:inference-profile/in.anthropic.claude-haiku-5-5 --tags "key=project,value=research" "key=feature,value=chat" --profile learn
```

The answer contains an ARN that you use as `modelId`. Then activate the tags under **Billing > Cost allocation tags**. They appear in Cost Explorer after about a day and only for new costs. So do this at the beginning.

As a simpler alternative, Bedrock can now assign costs to the **IAM role** that made the call. If each application has its own role, as [34: Security hardening and WAF](34_security_hardening.md) recommends, you get this almost for free. For this, you tag the role and activate the tag for billing.

### Step 3: Set budgets

A normal budget for the whole account:

First the limit, in a file called `budget.json`:

```json
{
  "BudgetName": "whole-account",
  "BudgetLimit": {"Amount": "50", "Unit": "USD"},
  "TimeUnit": "MONTHLY",
  "BudgetType": "COST"
}
```

Then who gets a message and when, in `notifications.json`:

```json
[{
  "Notification": {
    "NotificationType": "FORECASTED",
    "ComparisonOperator": "GREATER_THAN",
    "Threshold": 80,
    "ThresholdType": "PERCENTAGE"
  },
  "Subscribers": [{"SubscriptionType": "EMAIL", "Address": "you@example.com"}]
}]
```

```shell
aws budgets create-budget --account-id YOUR_ACCOUNT_ID --budget file://budget.json --notifications-with-subscribers file://notifications.json --profile learn
```

`FORECASTED` is the useful part. You get the message when AWS **expects** that you'll exceed 80 percent, and not only when it has happened.

In addition, set up an **AI cost budget** in the console under **Budgets** for Bedrock. It reacts within minutes. Also switch on **Cost Anomaly Detection**, which is free. It learns what's normal for you and reports unusual jumps.

### Step 4: Process large amounts as a batch

The input file has one request per line:

```json
{"recordId": "article-001", "modelInput": {"messages": [{"role": "user", "content": [{"text": "Summarise in three sentences: ..."}]}], "inferenceConfig": {"maxTokens": 200}}}
```

```shell
aws bedrock create-model-invocation-job --job-name articles-2026-12 --role-arn YOUR_BATCH_ROLE_ARN --model-id global.amazon.nova-2-lite-v1:0 --model-invocation-type Converse --input-data-config "s3InputDataConfig={s3Uri=s3://YOUR_BUCKET/input/articles.jsonl}" --output-data-config "s3OutputDataConfig={s3Uri=s3://YOUR_BUCKET/output/}" --profile learn
```

This example uses Amazon Nova 2 Lite, because not every model can work in batches. Claude Haiku 5.5, for example, can't. The page of each model in the Bedrock documentation has a section about this. The prefix `global.` means that the job may be processed in any Region. If that isn't allowed for your data, look for a model that your own Region offers for batches.

A job needs a minimum number of records, which depends on the model and is listed in Service Quotas. The order in the output can be different, so assign the results using the `recordId`. Individual lines can fail even if the job as a whole is successful.

### Step 5: Check your quotas before the launch

```shell
aws service-quotas list-service-quotas --service-code bedrock --query "Quotas[?contains(QuotaName, 'tokens per minute')].{Name:QuotaName,Value:Value,Adjustable:Adjustable}" --output table --profile learn
```

Now calculate: 200 questions per minute at 7,000 input tokens and 800 `maxTokens` make about 1.6 million tokens per minute. With some models, output tokens count several times. And the reservation is based on `maxTokens`, not on the actual length. So an unnecessarily high `maxTokens` eats up your quota.

The quotas for direct calls to a model often can't be raised, but those for inference profiles usually can. Submit the request weeks before the launch.

### Step 6: Test the failure without AWS

This test runs on your laptop in less than a second:

```python
from botocore.exceptions import ClientError

import resilient


def test_second_model_takes_over(monkeypatch):
    calls = []

    def fake_converse(modelId, **kwargs):
        calls.append(modelId)
        if modelId == "main":
            raise ClientError({"Error": {"Code": "ThrottlingException", "Message": ""}}, "Converse")
        return {"output": {"message": {"content": [{"text": "ok"}]}}}

    monkeypatch.setattr(resilient.bedrock, "converse", fake_converse)
    monkeypatch.setattr(resilient.time, "sleep", lambda seconds: None)
    resilient.breakers.clear()

    answer, model = resilient.ask([], models=["main", "second"])

    assert (answer, model) == ("ok", "second")
    assert calls == ["main", "main", "second"]
```

Write such a test for each plan B. It then runs with every change, and nobody can break the emergency exit without noticing.

### Step 7: Test the failure on AWS

Start simply, in the test environment. Stop one container and watch what happens. The first command shows you the ARN of a running task, and the second one stops it:

```shell
aws ecs list-tasks --cluster test --service-name chat-api --query "taskArns[0]" --output text --profile learn
aws ecs stop-task --cluster test --task YOUR_TASK_ARN --reason "Resilience test" --profile learn
```

While it's running, send a request every second and count the errors. With two or more containers and a correct shutdown ([29: Load balancing and scaling](../topic_06_containers_on_aws/29_load_balancing_scaling.md)), the number should be 0. Then try the second thing: remove the permission for the main model from the test role. Does the second model take over? Does an alarm go off?

### Step 8: Save on test environments

```shell
aws application-autoscaling put-scheduled-action --service-namespace ecs --scalable-dimension ecs:service:DesiredCount --resource-id service/test/chat-api --scheduled-action-name evening-off --schedule "cron(0 20 ? * MON-FRI *)" --timezone "Asia/Kolkata" --scalable-target-action "MinCapacity=0,MaxCapacity=0" --profile learn
```

Create a second rule for the morning. For this, the service must already be registered as a scalable target ([29: Load balancing and scaling](../topic_06_containers_on_aws/29_load_balancing_scaling.md)).

### Step 9: IAM and network

- For cost queries, a role needs `ce:GetCostAndUsage`. Not everybody needs to see the costs of the whole company.
- The batch role needs reading and writing rights only for its folders in S3.
- The limits table needs `dynamodb:UpdateItem` and nothing else.
- A **gateway endpoint** for S3 and DynamoDB is free and saves the fees for the NAT gateway. This is one of the easiest savings there is.

### Step 10: Errors you will see and what they mean

| Error | What it means | What to do |
|---|---|---|
| `ThrottlingException` (429) | Usually your own quota | Compare tokens per minute with the quota, lower `maxTokens`, raise the quota |
| `ServiceUnavailableException` (503) | The service has too little capacity | Backoff with jitter, inference profile, second model. A higher quota doesn't help |
| `ReadTimeoutError` | The answer takes longer than your limit | Streaming, shorter answers, or a longer limit |
| `cacheReadInputTokens` is always 0 | The beginning changes, is too short, or the requests are too far apart | Compare two prompts character by character |
| `AccessDeniedException` with a mention of a service control policy | Possibly, the AI cost budget has blocked | Check the budget and decide whether to raise it |
| Batch job `PartiallyCompleted` | Some records failed | Read the errors per `recordId` and repeat only these |

### Step 11: Cleanup

```shell
aws application-autoscaling delete-scheduled-action --service-namespace ecs --scalable-dimension ecs:service:DesiredCount --resource-id service/test/chat-api --scheduled-action-name evening-off --profile learn
aws bedrock delete-inference-profile --inference-profile-identifier research-chat --profile learn
```

Leave the budgets in place. They don't cost you anything and protect you.

After each exercise, check for the typical forgotten things: NAT gateways, load balancers, OpenSearch, SageMaker endpoints, unused IP addresses and old snapshots. They cost money even if nobody uses them.

### Development versus production

| | Development | Production |
|---|---|---|
| Containers | One, off at night | At least two in two zones |
| Model | Small, for quick tests | As shown by the test set |
| Second model | Tested in code | Active, with an alarm when it's used |
| Budget | Hard block is sensible | Early alarm, block only as a last resort |
| Limits per user | Very low | According to normal use, times three |
| Failure tests | With every change | Planned, a few times a year |

---

## PART G: Interview Preparation

**Question 1: The costs of an LLM application are too high. How do you proceed?**

**Answer:**
I measure first: which service, which feature, input or output? Then I go from "doesn't affect quality" to "might affect quality". First, I look for waste, such as loops, unused resources and forgotten test environments. Then prompt caching, with everything fixed at the beginning. Then I move everything nobody is waiting for to batch or flex. Then I shorten the input: fewer passages, summarised history. Only at the end do I test smaller models for simple questions, and I use the test set to check that the quality stays the same. After each step, I measure the cost per answer.

**Why:**
"Take a cheaper model" is the weakest answer. The interviewer wants to see an order and the check of the quality.

**Real-world example:**
A publishing house reduced its bill by more than half. The largest part came from moving summaries to batch processing, which no user noticed.

**Possible follow-up question:**
When does prompt caching not pay off?

**Follow-up answer:**
If the same beginning is rarely repeated, because writing costs more than normal input. With 25 percent extra for writing and 90 percent less for reading, it already pays off from the second use within the time window. If each request is different or an hour apart, you only pay more.

---

**Question 2: Bedrock returns ThrottlingException. What do you do?**

**Answer:**
First I check whether it's really my quota: tokens per minute and requests per minute against the limits for exactly this model and profile. In the short term, retries with exponential backoff and jitter help, limited in number and time. If I'm regularly close to the limit, I reduce `maxTokens`, because the reservation is based on it, use caching, move background work to batch, and smooth out peaks with a queue. Then I request a higher quota or use an inference profile across several regions. With a 503, on the other hand, it's a lack of capacity at the service. A higher quota doesn't help there, but a second model does.

**Why:**
The distinction between 429 and 503 separates people who have experienced it from those who have read about it.

**Real-world example:**
A team had `maxTokens` at 8,000, although answers were 300 tokens long. After reducing it to 800, the errors disappeared without a higher quota.

**Possible follow-up question:**
Why the jitter?

**Follow-up answer:**
Without it, all clients that failed at the same moment also come back at the same moment. They create a new peak each time. Randomness spreads them out.

---

**Question 3: What's a circuit breaker, and when do you use it?**

**Answer:**
It observes calls to another service. After several failures in a row, it stops sending requests for a while and immediately returns an error or goes to plan B. After a pause, it lets some through again as a test. I use it when a failing service would otherwise block my application, so for models, external APIs and databases. It protects my users from waiting and the service from additional load.

**Why:**
It's a standard term in system design. A good answer mentions both sides who benefit.

**Real-world example:**
Without a circuit breaker, a model failure of 8 minutes led to an outage of 40, because all places were occupied by waiting requests.

**Possible follow-up question:**
You have ten containers. Does each one have its own circuit breaker?

**Follow-up answer:**
In the simplest case, yes. Each one learns for itself, which takes a few failed attempts longer but needs no shared state. You could share it through Redis, but then you have a new dependency that can fail as well. For most applications, I'd leave it local.

---

**Question 4: How do you design an LLM application so that it continues to work when the model fails?**

**Answer:**
I plan in steps. First, an inference profile that spreads across regions, taking into account where data may be processed. Then a second model that I've tested with my test set and my prompts. If that fails too, a cached answer or only the search results. At the end, an honest message with a way to a person. In addition, a time limit for the whole request, and a health check that doesn't depend on the model. I test each step automatically by simulating failures.

**Why:**
The interviewer is looking for the word "tested" and for a sensible reduced mode, not only for "multi-region".

**Real-world example:**
During a disruption, a legal assistant only showed the documents found. Most users didn't complain, because they had what they needed.

**Possible follow-up question:**
What's difficult about switching models during streaming?

**Follow-up answer:**
As soon as part of the answer has been sent, the other model can't simply continue. So I only switch before the first piece. After that, I end the answer cleanly and offer a repeat.

---

**Question 5: How do you prevent a single user or a bug from causing huge costs?**

**Answer:**
With brakes on several levels. `maxTokens` for each call, a limit on steps for each agent run, a daily limit per user that I check **before** the call, and an AI cost budget for the account that reports within minutes. When counting, I reserve the maximum possible consumption first and correct it afterwards, in a single conditional update, so that parallel requests can't get around it. In development accounts, I'd have the budget block hard. In production, I'd rather have an early alarm, because a block affects all users.

**Why:**
The detail with parallel requests shows that you've thought it through.

**Real-world example:**
An agent called a faulty tool in an endless loop over a weekend. A limit of 8 steps would have turned a four-figure sum into a few cents.

**Possible follow-up question:**
Why isn't the normal AWS budget enough?

**Follow-up answer:**
It's only updated a few times a day. Until the message arrives, a loop can run for hours. That's why I need limits in the application itself and also an alarm on the token metric in CloudWatch.

---

## PART H: Production Notes and Troubleshooting

### What to do in real projects

- Set time limits for **every** call to another system. Search your code for calls without one.
- Do retries in exactly one place.
- Set `maxTokens` realistically, about 1.5 times the highest `outputTokens` of your normal answers. If the model thinks first, the thinking is already included in this number.
- Write down which plan B applies to each building block, and test it.
- Discuss costs once a month, with the number "cost per answer" and not only the total.
- Tag all resources with project and environment from the first day.
- Plan for peaks. Think about Monday morning at nine, not about the average.

### When saving isn't worth it

Your working time costs money too. If a saving brings 30 dollars a month and takes three days of work, it pays off after years, if ever. A useful rule: do the simple, large things immediately (batch, caching, switching off), and leave the small ones. And never save on backups, monitoring or security. You only notice their value on the day you need them.

### After an incident

Write down what happened, without looking for a guilty person. Four questions are enough: What did the users notice? When did we notice it, and how? Why did it happen? What do we change so that it doesn't happen again, or so that it's less bad? The third question deserves patience. "The model was slow" is only the beginning. "We had no time limit" is the cause that you can change.

### When something doesn't work

| What you notice | What to check |
|---|---|
| Bill is rising, use is the same | Cost per answer, steps per agent, proportion of cache reads |
| All requests are slow, although only the model is affected | Time limits missing, all places occupied |
| Containers restart during a model failure | The health check depends on the model |
| Many more calls than questions | Retries on several levels |
| The second model answers, but badly | Never tested with your prompts |
| Costs in Cost Explorer without a project | Tags not activated, or resources without tags |
| Errors at nine every morning | Peak load. Scale up earlier, spread out requests, check the quota |

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. Measure first, then save. Begin with the largest block and with what doesn't affect the quality.
2. With RAG and agents, the input is usually the expensive part. Caching, fewer passages and a shorter history help.
3. For caching, everything fixed belongs at the beginning. One changed character destroys it.
4. If nobody is waiting, use batch or flex.
5. Every call needs a time limit. A slow service is more dangerous than a dead one.
6. Retry with increasing pauses, randomness and a limit, in only one place. 429 is usually your quota, 503 is a lack of capacity.
7. Plan several steps for the failure of the model, down to "only show the documents". And test them.
8. Set brakes for each call, request, user and account.

**What a real AI Engineer takes away:** the model will fail one day, and somebody will build a loop one day. Whether that becomes a side note or a disaster is decided beforehand, by a few lines of code and a plan that you've tried out.

---

### References

- [Capacity best practices for Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/scaling-throughput-best-practices.html)
- [Service tiers](https://docs.aws.amazon.com/bedrock/latest/userguide/service-tiers-inference.html)
- [Batch inference](https://docs.aws.amazon.com/bedrock/latest/userguide/batch-inference.html)
- [Prompt caching: cost and latency](https://aws.amazon.com/blogs/machine-learning/optimizing-cost-and-latency-with-amazon-bedrock-prompt-caching/)
- [Amazon Bedrock cost optimization](https://aws.amazon.com/bedrock/cost-optimization/)
- [Creating an AI cost budget](https://docs.aws.amazon.com/cost-management/latest/userguide/create-ai-cost-budget.html)
- [Blocking Amazon Bedrock usage with an AI cost budget](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-action-block-bedrock.html)
- [Understanding Bedrock costs in the Cost and Usage Report](https://docs.aws.amazon.com/bedrock/latest/userguide/cost-mgmt-understanding-cur-data.html)
- [India cross-Region inference for Claude models](https://aws.amazon.com/blogs/machine-learning/amazon-bedrock-expands-claude-model-availability-to-india-cross-region-inference/)
- [Troubleshooting ThrottlingException](https://repost.aws/knowledge-center/bedrock-throttling-error)

---

**Practise:** [the exercises for Topic 8](exercises/tasks.md) cover all the sub-topics of Monitoring, security and cost.

**Previous:** [35: LLM Observability, Logging and Monitoring](35_llm_observability_aws.md) · **Next:** [37: Enterprise RAG Architecture](../topic_09_production_architecture/37_enterprise_rag_architecture.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_08_monitoring_and_security/36_cost_resilience.md)*
