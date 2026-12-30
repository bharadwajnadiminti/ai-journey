# 12: async and await

**[Topic 4: Performance and data](../README.md#topic-4-performance-and-data)** · **Sub-topic 12 of 18** · [All topics](../README.md) · [Exercises for Topic 4](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [11: Clean code and design patterns](../topic_03_testing_and_design/11_clean_code_and_design_patterns.md) · **Next:** [13: Threads, processes and the GIL](13_threads_processes_gil.md)

---

## Overview

A program that calls a model spends almost all its time waiting. With **async**, it does something else in the meantime: it sends the next request. So 50 questions take hardly longer than one.

**After this sub-topic you can**

- explain what happens at `await`
- run many calls at the same time, with a limit
- deal with errors and timeouts when several things run at once
- say when async is the wrong tool

**Why an AI Engineer needs it:** an evaluation with 1,000 questions at 2 seconds each takes 33 minutes one after the other, and less than 2 minutes with 20 at the same time. FastAPI and the libraries of all the model providers work with async.

For the exercises of this topic, install these libraries once (with `.venv` switched on):

```shell
pip install httpx numpy pandas
```

## Warm-up quiz (answer before reading on)

1. When does the code after `yield` run in a function with `@contextmanager`?
2. Which Pydantic method turns JSON text into an object, and what does it raise if the data is wrong?
3. An API answers with 429, another one with 401. Which one do you try again?

<details>
<summary>Answers</summary>

1. When the `with` block is finished. With `try` / `finally` around it, also if there was an error.
2. `model_validate_json`. It raises a `ValidationError`.
3. The 429 (too many requests), after a short wait. A 401 means the key is wrong, so trying again won't help.

</details>

## The big picture

This sub-topic is about the two jobs in which Python spends its time in AI work: **waiting** for models, and **calculating** with a lot of numbers. There's a different tool for each.

```mermaid
flowchart TD
    Q{"What is your<br/>program doing?"} -->|"waiting for answers<br/>from the network"| A["async<br/>many requests at the same time"]
    Q -->|"calculating with vectors"| N["NumPy<br/>whole arrays at once"]
    Q -->|"analysing tables<br/>and results"| P["Pandas<br/>group, filter, combine"]
    A --> E["An evaluation of 1,000 questions<br/>in minutes, not hours"]
    N --> E
    P --> E
```

**How to read this diagram**

Start at the diamond: what is your program doing during most of its time? There are three answers, and each leads to a different tool.

1. **It's waiting for answers from the network,** for example from a model: async. The program can send many requests at once instead of standing in line.
2. **It's calculating with vectors,** for example similarities: NumPy. It works on whole arrays at once instead of number by number.
3. **It's analysing tables and results:** Pandas. You group, filter and combine without writing loops.

All three lead to the same goal at the bottom: an evaluation of 1,000 questions takes minutes instead of hours. The model calls run at the same time, the similarities are calculated with NumPy, and Pandas makes the final table.

In the mini project at the end, all three work together.

In the mini project at the end, all three work together.

## 1. The problem: waiting costs time

You want to send 10 questions to a model. Each answer takes 1 second. The way you know:

```python
import time

def ask(question):
    time.sleep(0.1)          # waiting for the model (shortened to 0.1 seconds)
    return f"answer to {question}"

start = time.perf_counter()
answers = [ask(f"question {n}") for n in range(10)]
print(len(answers), "answers in", round(time.perf_counter() - start, 1), "seconds")
# 10 answers in 1.0 seconds
```

One after the other. But what does your computer do during these seconds? **Nothing.** It has sent the question and is waiting for the answer to come back over the network. The model service could easily have handled all ten at the same time.

`async` makes use of this waiting time: while one request is waiting, the program starts the next.

## 2. The same thing with async

```python
import asyncio

async def ask(question):
    await asyncio.sleep(0.1)         # waiting, but without blocking the others
    return f"answer to {question}"

async def main():
    start = time.perf_counter()
    answers = await asyncio.gather(*(ask(f"question {n}") for n in range(10)))
    print(len(answers), "answers in", round(time.perf_counter() - start, 1), "seconds")
    print(answers[0])

asyncio.run(main())
# 10 answers in 0.1 seconds
# answer to question 0
```

Ten times as fast, and the computer didn't work any harder. It only waited more cleverly.

Let's look at the new words one at a time:

**`async def`** creates a function that can be **paused**. You know this principle from generators in [01: Iterators and generators](../topic_01_advanced_python/01_iterators_and_generators.md). It's called a **coroutine**.

**`await`** marks the place where it may be paused: "I have to wait for something here. In the meantime, somebody else can go on."

**`asyncio.gather(...)`** starts several coroutines at the same time and waits until all of them are finished. The results come back in the **same order** as the questions, even if the last one was ready first.

**`asyncio.run(main())`** starts the whole thing. It appears exactly once in a program, at the very bottom.

**One after the other, the waiting times add up. With async, they lie on top of each other:**

```text
one after the other: 4 seconds

              0 s       1 s       2 s       3 s       4 s
question 1    |#########|
question 2              |#########|
question 3                        |#########|
question 4                                  |#########|


async: 1 second

              0 s       1 s
question 1    |#########|
question 2    |#########|      The waiting times lie on top of each other.
question 3    |#########|      Nobody works faster, but nobody waits in line.
question 4    |#########|
```

**How to read this diagram**

Each bar of `#` is one question to a model, and it takes one second. The time runs from left to right.

1. **Upper part, one after the other:** question 2 only begins when question 1 is finished. Four questions take 4 seconds. During this time, your computer does practically nothing. It's only waiting.
2. **Lower part, async:** all four questions are sent at the same moment. The four bars lie on top of each other, so everything is finished after 1 second.

No single answer came faster. Each one still needs its second. Only the waiting in line is gone.

That's why async helps with network requests and not with calculations. With 1,000 questions of 3 seconds each, it's the difference between 50 minutes and a few minutes. You still have to limit how many run at once, and that comes in section 6.

## 3. What's going on behind the scenes

There's **one** worker that takes care of all the tasks. It's called the **event loop**. It works through its list like this:

1. It starts question 0. This sends its request and says "I'm waiting" (`await`).
2. It doesn't wait along with it but immediately starts question 1. This one is waiting too.
3. It goes on like this until all ten are waiting.
4. The answer to question 4 arrives. The loop continues question 4 at the place where it was paused.

This also explains the most important rule: **it only works if the tasks are really waiting.** If a task has to calculate for a long time, the only worker is busy, and everybody else has to wait.

```mermaid
sequenceDiagram
    participant L as Event loop
    participant A as Question A
    participant B as Question B
    L->>A: start
    A-->>L: await, I'm waiting for the model
    L->>B: start
    B-->>L: await, I'm waiting as well
    Note over L: both are being answered<br/>at the same time
    L->>B: your answer is here, go on
    B-->>L: finished
    L->>A: your answer is here, go on
    A-->>L: finished
```

**How to read this diagram**

Time runs from top to bottom. On the left is the **event loop**. It's a kind of manager that decides whose turn it is. Next to it are two questions.

1. **The event loop starts question A.** It sends its request and comes to an `await`. That means: "I'm waiting, go ahead and do something else."
2. **The event loop starts question B.** The same thing happens there.
3. **Now both are being answered** on the server of the model provider. Your program waits for both at once.
4. **The answer to B arrives first,** so B goes on and finishes.
5. **Then the answer to A arrives,** and A finishes.

Two things are important. Only one of them runs at any moment, so there's no real parallel calculating. And the order at the end can be different from the order at the start.

## 4. The three mistakes that everybody makes

**Mistake 1: forgetting `await`.**

```python
async def forgot():
    result = ask("What is RAG?")          # await is missing!
    print(type(result))                   # <class 'coroutine'>
    print(await result)                   # answer to What is RAG?

asyncio.run(forgot())
```

Calling an async function doesn't run it. It only creates the coroutine object, just as calling a generator function only creates the generator. Python then also warns: `coroutine 'ask' was never awaited`. If you see this message, look for a missing `await`.

**Mistake 2: `await` in a normal function.**

```text
SyntaxError: 'await' outside async function
```

`await` is only allowed inside `async def`. And because of that, the function that calls it also has to be async, and so on, up to `asyncio.run`. People say that "async spreads upwards".

**Mistake 3: something that blocks.** This is the nasty one, because there's no error message:

```python
async def blocking_ask(question):
    time.sleep(0.1)                       # wrong! this stops everything
    return question

async def main():
    start = time.perf_counter()
    await asyncio.gather(*(blocking_ask(n) for n in range(10)))
    print(round(time.perf_counter() - start, 1), "seconds")

asyncio.run(main())    # 1.0 seconds, no gain at all
```

`time.sleep` doesn't give the loop a chance to do anything else. The same goes for `httpx.get`, `requests`, `boto3` and most database libraries. Inside async code, you need the async version. If there isn't one, move the call to a separate thread:

```python
async def main():
    start = time.perf_counter()
    await asyncio.gather(*(asyncio.to_thread(time.sleep, 0.1) for _ in range(5)))
    print(round(time.perf_counter() - start, 1), "seconds")

asyncio.run(main())    # 0.1 seconds
```

## 5. Real requests with httpx

This is where it pays off that we used `httpx` in [10: HTTP with httpx](../topic_03_testing_and_design/10_http_with_httpx.md). The async version looks almost the same:

```python
import json
import httpx

async def fake_model(request):
    await asyncio.sleep(0.05)
    question = json.loads(request.content)["prompt"]
    return httpx.Response(200, json={"text": f"answer to: {question}"})

async def ask(client, prompt):
    response = await client.post("/v1/generate", json={"prompt": prompt})
    response.raise_for_status()
    return response.json()["text"]

async def main():
    async with httpx.AsyncClient(
        base_url="https://llm.example.com",
        timeout=20,
        transport=httpx.MockTransport(fake_model),      # leave this out for the real service
    ) as client:
        answers = await asyncio.gather(*(ask(client, q) for q in ["RAG?", "LoRA?", "MCP?"]))
        print(answers)

asyncio.run(main())
# ['answer to: RAG?', 'answer to: LoRA?', 'answer to: MCP?']
```

There are three differences: `AsyncClient` instead of `Client`, `async with` instead of `with`, and `await` before the request.

## 6. Not too many at once: Semaphore

With 5,000 questions, `gather` would send 5,000 requests in the same moment. The service would answer with 429, and it would be right to do so. You need a limit:

```python
running = 0
most = 0

async def ask_limited(limit, number):
    global running, most
    async with limit:                     # waits here until a place is free
        running += 1
        most = max(most, running)
        await asyncio.sleep(0.01)
        running -= 1
        return number

async def main():
    limit = asyncio.Semaphore(5)
    results = await asyncio.gather(*(ask_limited(limit, n) for n in range(50)))
    print(len(results), "answers, at most", most, "at the same time")

asyncio.run(main())    # 50 answers, at most 5 at the same time
```

A **semaphore** is a counter with a fixed number of places. Whoever wants to work takes one and gives it back at the end. If none is free, they wait. `async with` takes care of both.

This is the pattern you'll need most often: **gather plus semaphore**. You use it for creating embeddings, for evaluations, and for processing documents.

**A semaphore with 3 places:**

```text
waiting outside           inside (3 places)          done
q7 q6 q5 q4       ->      [ q1 ] [ q2 ] [ q3 ]
q7 q6 q5          ->      [ q4 ] [ q2 ] [ q3 ]       q1        one comes out, the next goes in
q7 q6             ->      [ q4 ] [ q5 ] [ q3 ]       q1 q2
```

**How to read this diagram**

You have seven questions, but only three may run at the same time, because the provider limits you. Each line is a moment in time.

1. **Line 1:** q1, q2 and q3 are inside. The other four wait outside.
2. **Line 2:** q1 is finished and leaves. Its place is free, so q4 goes in immediately.
3. **Line 3:** q2 is finished, and q5 goes in.

So there are always three at work, as long as there's something left. That's better than packets of three, where a fast question would have to wait for the slowest one in its packet.

In the code, this is `async with semaphore:` around the model call. The number in `Semaphore(3)` is the number of places. If you get many errors with status 429, make it smaller.

## 7. When one of them fails

By default, a single error ends the whole `gather`, and you lose the other results. With 500 questions, that would be annoying. So you can have the errors returned instead:

```python
async def risky(number):
    await asyncio.sleep(0.01)
    if number == 2:
        raise ConnectionError("model busy")
    return f"answer {number}"

async def main():
    results = await asyncio.gather(*(risky(n) for n in range(4)), return_exceptions=True)
    good = [r for r in results if not isinstance(r, Exception)]
    bad = [r for r in results if isinstance(r, Exception)]
    print(good)    # ['answer 0', 'answer 1', 'answer 3']
    print(bad)     # [ConnectionError('model busy')]

asyncio.run(main())
```

`return_exceptions=True` puts the errors in the list as normal values. But then you're also responsible for looking at them. If you forget it, errors disappear without anybody noticing.

There's a newer alternative, `asyncio.TaskGroup`. If one task fails, it cleanly cancels all the others. It's right when the results only make sense together:

```python
async def main():
    async with asyncio.TaskGroup() as group:
        profile = group.create_task(risky(0))
        documents = group.create_task(risky(1))
    print(profile.result(), "|", documents.result())    # answer 0 | answer 1

asyncio.run(main())
```

## 8. Time limits

```python
async def slow_model():
    await asyncio.sleep(10)
    return "finally"

async def main():
    try:
        async with asyncio.timeout(0.05):
            print(await slow_model())
    except TimeoutError:
        print("The model took too long.")

asyncio.run(main())    # The model took too long.
```

Everything inside the block has to be finished within this time. Otherwise, it's cancelled.

## 9. Async generators: receiving a stream

If you combine `yield` with `async def`, you get an async generator. You go through it with `async for`:

```python
async def stream_answer(text):
    for word in text.split():
        await asyncio.sleep(0.01)
        yield word

async def main():
    async for word in stream_answer("RAG looks things up first"):
        print(word, end=" ")
    print()

asyncio.run(main())    # RAG looks things up first
```

Chat APIs work exactly like this. In FastAPI, you pass on such a generator to the browser, and the answer appears there word by word.

## 10. When do you use async, and when not?

| Situation | What fits |
|---|---|
| Many API calls, databases, a web server | async |
| A script that asks one question | Normal code. Async only makes it more complicated |
| Heavy calculation (images, training) | Several processes, or a library such as NumPy or PyTorch |

The question is always: is my program **waiting** or **calculating**? Async only helps with waiting.

## 11. TaskGroup: all or nothing

`gather` is the older and shorter way. Since Python 3.11, there's also `TaskGroup`. The difference shows when something goes wrong: as soon as one task fails, the group stops all the others and tells you about the error.

```python
import asyncio

finished = []

async def step(name, seconds, fail=False):
    await asyncio.sleep(seconds)
    if fail:
        raise ValueError(f"{name} failed")
    finished.append(name)

async def main():
    try:
        async with asyncio.TaskGroup() as group:
            group.create_task(step("search", 0.01))
            group.create_task(step("permissions", 0.02, fail=True))
            group.create_task(step("model", 5))
    except* ValueError as errors:
        print([str(e) for e in errors.exceptions])

asyncio.run(main())          # ['permissions failed']
print(finished)              # ['search']
```

The expensive call to the model was stopped after 0.02 seconds instead of running for 5 seconds for nothing. `except*` is a special form, because several tasks could fail at the same time.

| | `gather(..., return_exceptions=True)` | `TaskGroup` |
|---|---|---|
| If one fails | The others go on | The others are stopped |
| Good for | 1,000 independent questions | Steps that only make sense together |

```mermaid
flowchart TB
    subgraph G["gather with return_exceptions=True"]
        A1["task 1 ok"] --> R1["you get: result, error, result"]
        A2["task 2 fails"] --> R1
        A3["task 3 ok"] --> R1
    end
    subgraph T["TaskGroup"]
        B2["task 2 fails"] --> S["the others are cancelled"] --> R2["you get: one ExceptionGroup"]
    end
```

**How to read this diagram**

Three tasks run at the same time, and task 2 fails. The two boxes show what happens to the others.

1. **Upper box, `gather` with `return_exceptions=True`:** tasks 1 and 3 simply go on. At the end, you get a list with three entries: a result, an error and a result. You decide yourself what to do with the error.
2. **Lower box, `TaskGroup`:** as soon as task 2 fails, the others are cancelled. You get one `ExceptionGroup` and no results.

Which one is right depends on the task. In an evaluation with 1,000 questions, you want the 999 good results, so take the first one. If the tasks only make sense together, for example "load the profile" and "load the rights", then take the second. There's no point in going on with only half of them.

## How an AI Engineer uses this

This function is the core of every evaluation and every batch job. It limits the number of calls at the same time, sets a time limit, and always returns one result per question:

```python
async def fake_llm(question):
    await asyncio.sleep(0.01)
    if question == "q3":
        raise ConnectionError("overloaded")
    return f"answer to {question}"

async def run_all(questions, ask, at_once=5, seconds=10):
    limit = asyncio.Semaphore(at_once)

    async def one(question):
        async with limit:
            try:
                async with asyncio.timeout(seconds):
                    return {"question": question, "answer": await ask(question), "error": None}
            except (TimeoutError, ConnectionError) as error:
                return {"question": question, "answer": None, "error": str(error) or "timeout"}

    return await asyncio.gather(*(one(q) for q in questions))

results = asyncio.run(run_all([f"q{n}" for n in range(6)], fake_llm))
print(len(results), "results,", sum(r["error"] is not None for r in results), "failed")
# 6 results, 1 failed
print(results[3])     # {'question': 'q3', 'answer': None, 'error': 'overloaded'}
```

Note the order: first the semaphore, then the time limit. The other way round, the time that a request spends in the queue would count too, and the last ones would fail although the model is fast.

In a notebook, `asyncio.run` gives an error, because a loop is already running there. Write `results = await run_all(...)` directly instead.

## Common mistakes

- Forgetting `await` and then working with a coroutine object.
- Using `time.sleep`, `requests` or `boto3` directly in async code.
- `gather` with thousands of requests and no semaphore.
- `return_exceptions=True` without looking at the errors afterwards.
- Making everything async, even where nothing is waiting.

## Interview questions with answers

**Question 1: You have to send 10,000 questions to a model. How do you do it?**

**Answer:** With async: an `AsyncClient`, one coroutine per question, a semaphore that limits the number of simultaneous requests, a time limit, and a retry for temporary errors. I save the results as I go, so that a crash doesn't cost everything.

**Why it matters:** One after the other, with 2 seconds each, takes more than five hours. With 20 at the same time, it's about 17 minutes.

**Follow-up:** How do you choose the number of simultaneous requests?

**Answer:** By the limits of the provider, both for requests and for tokens per minute. I start low and increase it until the first 429 errors appear. If it isn't urgent, I also check whether there's a batch API, which is usually cheaper.

---

**Question 2: Async, threads or processes?**

**Answer:** Async when there's a lot of waiting and the library supports it. Threads when there's waiting but the library blocks, such as boto3. Processes for heavy calculations in pure Python.

**Why it matters:** In the standard version of Python, only one thread at a time runs Python code (the **GIL**). So threads don't speed up calculations, but they do help with waiting, because the lock is released during that time.

**Follow-up:** What happens if a FastAPI route with `async def` calls a blocking function?

**Answer:** The whole server stops for that time, for all users. Either I use an async library, or `asyncio.to_thread`, or I write the route with a normal `def`. FastAPI then runs it in a thread by itself.

---

**Question 3: What does `await` do?**

**Answer:** It pauses this function until the result is there, and gives the event loop the chance to continue other tasks in the meantime.

**Why it matters:** `await` alone doesn't make anything faster. Three `await` lines one below the other run one after the other. Only `gather` or a `TaskGroup` lets them overlap.

**Real example:** Somebody changes all the functions to async and is disappointed that the program is just as slow. The calls were still waiting for each other, in a normal `for` loop.

**Follow-up:** What happens if you forget the `await`? **Answer:** You get a coroutine object instead of the result, and a warning that it was never awaited.

### More questions, short answers

1. **What does `await` do?** It pauses the current coroutine until the result is there, and lets the event loop take care of others in the meantime.
2. **async, threads or processes?** Async for a lot of waiting, with many simultaneous connections. Threads for libraries that block. Processes for heavy calculation.
3. **Why doesn't async speed up calculations?** There's only one thread. While it's calculating, nothing else runs.
4. **What happens if you call `time.sleep` in async code?** The whole event loop stops, for all tasks. The right way is `asyncio.sleep`, or `asyncio.to_thread` for blocking libraries.
5. **How do you limit simultaneous requests?** With an `asyncio.Semaphore`.
6. **`gather` or `TaskGroup`?** `gather` with `return_exceptions=True` if each result is useful on its own. `TaskGroup` if everything belongs together and one error should cancel the rest.

## Quick revision

| Code | Meaning |
|---|---|
| `async def f():` | A function that can pause |
| `await f()` | Wait for the result, others may continue |
| `asyncio.run(main())` | Start everything, once per program |
| `await asyncio.gather(a(), b())` | At the same time, results in the order given |
| `asyncio.Semaphore(10)` | At most 10 at once |
| `asyncio.timeout(30)` | Stop after 30 seconds |
| `asyncio.to_thread(f, x)` | Run a blocking function without stopping the others |

## Quick self-check

1. Ten calls of 1 second each, all with `gather`. How long does it take? And with `Semaphore(5)`?
2. What does `print(ask("hi"))` show if `ask` is an async function?
3. In which order does `gather` return the results?
4. One of three steps fails, and the others are then pointless. `gather` or `TaskGroup`?

<details>
<summary>Answers</summary>

1. About 1 second. With `Semaphore(5)`, about 2 seconds, because they run in two groups.
2. A coroutine object, because `await` is missing.
3. In the order in which you passed them in, no matter which one finished first.
4. `TaskGroup`. It stops the others.

</details>

## Resources

- [Coroutines and tasks](https://docs.python.org/3/library/asyncio-task.html): the official reference, with `gather`, `TaskGroup` and `timeout`
- [How asyncio works](https://docs.python.org/3/howto/asyncio.html): how the event loop works
- [Developing with asyncio](https://docs.python.org/3/library/asyncio-dev.html): typical mistakes and how to find them
- [httpx: async support](https://www.python-httpx.org/async/): real requests with async

---

**Practise:** [the exercises for Topic 4](exercises/tasks.md) cover all the sub-topics of Performance and data.

**Previous:** [11: Clean code and design patterns](../topic_03_testing_and_design/11_clean_code_and_design_patterns.md) · **Next:** [13: Threads, processes and the GIL](13_threads_processes_gil.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2003_professional_python/topic_04_performance_and_data/12_async.md)*
