# Lesson 8: async, NumPy, Pandas and a mini project

**Exercises:** `ex1.py` to `ex4.py`, then the [mini project](mini_project.md). The data for the Pandas exercise is in `data/requests.csv`.

**How to study this one:** three sittings for the lesson, then a weekend for the project.
- Sitting 1: quiz, Part A (async), then `ex1.py` and `ex2.py`.
- Sitting 2: Part B (NumPy), then `ex3.py`.
- Sitting 3: Part C (Pandas), then `ex4.py`.
- After that: the mini project. It uses everything from Lessons 1–8.

Install what you need once into the environment of this repo (with `.venv` switched on):

```powershell
pip install numpy pandas httpx pydantic pytest
```

Async is the part that takes the most getting used to. Pandas is the part that you already know from your work with data. So take your time with the first and move quickly through the third.

---

## Quiz on Lessons 1–7 (answer before reading on)

1. When does the code after `yield` run in a function with `@contextmanager`?
2. Which Pydantic method turns JSON text into an object, and what does it raise if the data is wrong?
3. An API answers with 429, another one with 401. Which one do you try again?

<details>
<summary>Answers</summary>

1. When the `with` block is finished. With `try` / `finally` around it, also if there was an error.
2. `model_validate_json`. It raises a `ValidationError`.
3. The 429 (too many requests), after a short wait. A 401 means the key is wrong, so trying again won't help.

</details>

---

## The big picture

This lesson is about the two jobs in which Python spends its time in AI work: **waiting** for models, and **calculating** with a lot of numbers. There's a different tool for each.

```mermaid
flowchart TD
    Q{"What is your<br/>program doing?"} -->|"waiting for answers<br/>from the network"| A["async<br/>many requests at the same time"]
    Q -->|"calculating with vectors"| N["NumPy<br/>whole arrays at once"]
    Q -->|"analysing tables<br/>and results"| P["Pandas<br/>group, filter, combine"]
    A --> E["An evaluation of 1,000 questions<br/>in minutes, not hours"]
    N --> E
    P --> E
```

In the mini project at the end, all three work together.

---

# Part A: async and await

## A1. The problem: waiting costs time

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

## A2. The same thing with async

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

**`async def`** creates a function that can be **paused**. You know this principle from generators in Lesson 6. It's called a **coroutine**.

**`await`** marks the place where it may be paused: "I have to wait for something here. In the meantime, somebody else can go on."

**`asyncio.gather(...)`** starts several coroutines at the same time and waits until all of them are finished. The results come back in the **same order** as the questions, even if the last one was ready first.

**`asyncio.run(main())`** starts the whole thing. It appears exactly once in a program, at the very bottom.

## A3. What's going on behind the scenes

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

## A4. The three mistakes that everybody makes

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

## A5. Real requests with httpx

This is where it pays off that we used `httpx` in Lesson 7. The async version looks almost the same:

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

## A6. Not too many at once: Semaphore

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

## A7. When one of them fails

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

## A8. Time limits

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

## A9. Async generators: receiving a stream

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

## A10. When do you use async, and when not?

| Situation | What fits |
|---|---|
| Many API calls, databases, a web server | async |
| A script that asks one question | Normal code. Async only makes it more complicated |
| Heavy calculation (images, training) | Several processes, or a library such as NumPy or PyTorch |

The question is always: is my program **waiting** or **calculating**? Async only helps with waiting.

---

# Part B: NumPy

## B1. Why not just lists?

You know NumPy from Pandas, which is built on it. For AI, it's important for one reason: **embeddings are lists of numbers**, and you have to calculate with thousands of them at the same time.

```python
import numpy as np

prices = np.array([10.0, 20.0, 30.0])
print(prices * 2)              # [20. 40. 60.]
print(prices + 1)              # [11. 21. 31.]
print(prices[prices > 15])     # [20. 30.]
```

With a list, `[10, 20, 30] * 2` would have given `[10, 20, 30, 10, 20, 30]`. NumPy calculates with **every element**, without a loop. This is called **vectorised**. It's not only shorter but also often 50 times faster, because the loop runs in optimised C code.

## B2. Shape: the word you'll see most often

```python
matrix = np.array([
    [1.0, 2.0, 3.0],
    [4.0, 5.0, 6.0],
])
print(matrix.shape)          # (2, 3)   2 rows, 3 columns
print(matrix.sum())          # 21.0     everything
print(matrix.sum(axis=0))    # [5. 7. 9.]   down each column
print(matrix.sum(axis=1))    # [ 6. 15.]    along each row
```

`axis` confuses everybody. This helps: the axis that you name **disappears**. From `(2, 3)`, `axis=0` leaves `(3,)`, and `axis=1` leaves `(2,)`.

With embeddings, a table of `(1000, 1024)` means: 1,000 texts, and 1,024 numbers for each. When something doesn't work with vectors, always print the `shape` first. It's almost always the cause.

## B3. Similarity: the heart of every vector search

```mermaid
flowchart LR
    Q["Question"] --> E["Embedding<br/>a list of numbers"]
    E --> C["Compare with the<br/>vectors of all documents"]
    D["Documents, already stored<br/>as a table of vectors"] --> C
    C --> K["Take the k<br/>most similar ones"]
```


How similar are two texts? You turn both into embeddings and measure the angle between them. That's the **cosine similarity**. 1 means the same direction, 0 means they have nothing to do with each other.

```python
def cosine(a, b):
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))

leave = np.array([0.9, 0.1, 0.0])       # "How much leave do I get?"
holiday = np.array([0.8, 0.2, 0.1])     # "Number of holidays per year"
vpn = np.array([0.0, 0.1, 0.9])         # "Set up the VPN"

print(round(cosine(leave, holiday), 2))    # 0.98
print(round(cosine(leave, vpn), 2))        # 0.01
```

- `a @ b` is the **dot product**: multiply the pairs of numbers and add everything up. It's large if both have large values in the same places.
- `np.linalg.norm(a)` is the length of the vector. Dividing by it makes sure that only the direction counts.

Now for all documents at once, without a loop:

```python
documents = ["Number of holidays per year", "Set up the VPN", "Submit a leave request"]
vectors = np.array([[0.8, 0.2, 0.1], [0.0, 0.1, 0.9], [0.9, 0.3, 0.1]])

def normalise(matrix):
    return matrix / np.linalg.norm(matrix, axis=-1, keepdims=True)

def search(query, vectors, k=2):
    scores = normalise(vectors) @ normalise(query)     # one score for each document
    best = np.argsort(scores)[::-1][:k]                # the k largest, best first
    return [(documents[i], round(float(scores[i]), 2)) for i in best]

print(search(leave, vectors))
# [('Number of holidays per year', 0.98), ('Submit a leave request', 0.97)]
```

- `argsort` gives the **positions** in ascending order and not the values. `[::-1]` turns it around.
- `keepdims=True` keeps the shape as `(3, 1)`, so that every row is divided by its own length.

Six lines, and you've built a **vector database**, only a very small one. OpenSearch and pgvector do the same thing, but with a clever index, so that they don't have to compare with every single document.

---

# Part C: Pandas, seen through the eyes of an AI Engineer

You already know Pandas from data analysis. So here's only a refresher, and always with the question: what do you need it for in AI work? The answer is mostly **evaluations and logs**: which questions fail? Which model is better? What does it cost?

## C1. Loading and looking

```python
import io
import pandas as pd

csv = io.StringIO("""request_id,topic,model,seconds,correct
r1,billing,small,1.2,True
r2,login,large,3.4,True
r3,BILLING,small,,False
r4, login,small,0.9,True
r4, login,small,0.9,True
""")
df = pd.read_csv(csv)
print(df.shape)              # (5, 5)
print(df.isna().sum().sum()) # 1    one missing value
print(df["topic"].dtype)     # str
```

In a new dataset, always look at these first: `df.head()`, `df.info()`, `df.describe()`, `df.isna().sum()` and `df["column"].value_counts()`. Most wrong evaluations come from dirty data and not from wrong formulas.

**New since Pandas 3:** columns with text have the type `str`. Before, it was `object`. In older instructions, you'll still see `object`.

## C2. Cleaning

```python
clean = (
    df.drop_duplicates(subset="request_id")
    .assign(topic=lambda d: d["topic"].str.strip().str.lower())
    .dropna(subset=["seconds"])
)
print(clean)
```
```text
  request_id    topic  model  seconds  correct
0         r1  billing  small      1.2     True
1         r2    login  large      3.4     True
3         r4    login  small      0.9     True
```

This style, with each step on its own line, is called **method chaining**. You read it from top to bottom, and the original `df` remains unchanged.

Before you drop rows with missing values, always ask **why** they're missing. If `seconds` is empty because the model gave no answer, you've just deleted all the failures from your statistics, and the result looks better than it is.

## C3. Selecting and changing

```python
slow = df[df["seconds"] > 1]                                # rows with a condition
small_ok = df[(df["model"] == "small") & df["correct"]]     # both conditions, note the brackets
print(len(slow), len(small_ok))                             # 2 3

df.loc[df["model"] == "large", "seconds"] = 3.0             # change certain cells
print(df.loc[1, "seconds"])                                 # 3.0
```

Always change values with **one** `.loc[rows, column]`. The form `df[df["model"] == "large"]["seconds"] = 3.0` changes nothing. The first part creates a copy, and you're only changing this copy. In older versions, that sometimes worked and sometimes didn't. Since Pandas 3, it's clear: it never does.

## C4. Grouping: the most important tool for evaluations

```python
results = pd.DataFrame({
    "model": ["small", "small", "small", "large", "large", "large"],
    "topic": ["billing", "billing", "login", "billing", "login", "login"],
    "correct": [False, True, True, True, True, True],
    "seconds": [1.0, 1.4, 1.2, 3.0, 3.4, 2.6],
})

summary = results.groupby("model").agg(
    questions=("correct", "size"),
    accuracy=("correct", "mean"),
    typical_seconds=("seconds", "median"),
)
print(summary.round(2))
```
```text
       questions  accuracy  typical_seconds
model                                      
large          3      1.00              3.0
small          3      0.67              1.2
```

The mean of a column with `True` and `False` is the **share of True**, so the accuracy. It's a small trick that you'll use all the time.

But don't stop at the total. Look at it by topic:

```python
by_topic = results.pivot_table(index="topic", columns="model", values="correct", aggfunc="mean")
print(by_topic)
```
```text
model    large  small
topic                
billing    1.0    0.5
login      1.0    1.0
```

Now you see the actual insight: the small model is only bad at **billing**. For login questions, it's just as good, three times faster and cheaper. So you'd send billing questions to the large model and all others to the small one. This is **model routing**, and it's a decision that you can prove with a table.

One more warning: with 3 questions per group, this proves nothing at all. Always print the **number** next to the rate.

## C5. Combining tables

```python
prices = pd.DataFrame({"model": ["small", "large"], "price_per_million": [0.5, 5.0]})
usage = pd.DataFrame({"model": ["small", "large", "small"], "tokens": [2000, 1500, 4000]})

costs = usage.merge(prices, on="model", how="left", validate="many_to_one")
costs["cost"] = costs["tokens"] * costs["price_per_million"] / 1_000_000
print(costs.groupby("model")["cost"].sum())
```
```text
model
large    0.0075
small    0.0030
Name: cost, dtype: float64
```

That's a `LEFT JOIN`, as you know it from SQL. `validate="many_to_one"` checks that each model appears only once in the price list. Without it, a duplicate price would silently double your rows, and your costs along with them.

## C6. Percentiles: why the average lies

```python
seconds = pd.Series([1.0] * 90 + [12.0] * 10)
print(seconds.mean())            # 2.1
print(seconds.quantile(0.50))    # 1.0
print(seconds.quantile(0.95))    # 12.0
```

An average of 2.1 seconds sounds good. But nobody ever waited 2.1 seconds. Most waited 1 second, and one in ten waited 12. That's why you always state the **median (p50)** and **p95** for response times. "p95 is 12 seconds" means: 5 percent of the requests take at least that long.

## C7. From Pandas to JSON and JSONL

```python
print(results.head(2).to_json(orient="records", lines=True))
# {"model":"small","topic":"billing","correct":false,"seconds":1.0}
# {"model":"small","topic":"billing","correct":true,"seconds":1.4}
```

`lines=True` creates **JSONL**, one JSON object per line. That's the usual format for test sets, for training data and for batch jobs at practically all providers. You read it back in with `pd.read_json(path, lines=True)`.

---

# Worked example: comparing two models

Here, async and Pandas work together. This is what a small evaluation looks like in practice.

```python
import asyncio
import random
import time

import pandas as pd

CASES = [
    {"question": "Capital of France?", "expected": "Paris", "topic": "geography"},
    {"question": "Capital of Japan?", "expected": "Tokyo", "topic": "geography"},
    {"question": "2 + 2?", "expected": "4", "topic": "maths"},
    {"question": "3 * 7?", "expected": "21", "topic": "maths"},
]

KNOWLEDGE = {
    "small": {"Capital of France?": "It's Paris.", "2 + 2?": "4", "3 * 7?": "24"},
    "large": {c["question"]: f"The answer is {c['expected']}." for c in CASES},
}


async def fake_model(model, question):
    await asyncio.sleep(random.uniform(0.01, 0.03) * (3 if model == "large" else 1))
    if question not in KNOWLEDGE[model]:
        raise ConnectionError("no answer")
    return KNOWLEDGE[model][question]


async def run_case(limit, model, case):
    async with limit:
        start = time.perf_counter()
        try:
            async with asyncio.timeout(1):
                answer, error = await fake_model(model, case["question"]), None
        except (ConnectionError, TimeoutError) as problem:
            answer, error = "", type(problem).__name__
    return {
        "model": model,
        "topic": case["topic"],
        "question": case["question"],
        "correct": case["expected"].lower() in answer.lower(),
        "error": error,
        "seconds": time.perf_counter() - start,
    }


async def evaluate(models, cases, at_once=4):
    limit = asyncio.Semaphore(at_once)
    rows = await asyncio.gather(*(run_case(limit, m, c) for m in models for c in cases))
    return pd.DataFrame(rows)


table = asyncio.run(evaluate(["small", "large"], CASES))
print(table.groupby("model").agg(
    questions=("correct", "size"), accuracy=("correct", "mean"), errors=("error", "count")
))
print(table.loc[~table["correct"], ["model", "question", "error"]].to_string(index=False))
```
Output:
```text
       questions  accuracy  errors
model                             
large          4       1.0       0
small          4       0.5       1
model          question           error
small Capital of Japan? ConnectionError
small            3 * 7?             NaN
```

What you should take from it:

- An error becomes a **row in the table** and doesn't stop the evaluation. It counts as wrong.
- The last table is the most valuable one. A rate tells you **that** something is wrong, and the list of failures tells you **what**. One is a technical error, the other is a wrong calculation. Those are two completely different problems.
- The time measurement only begins once there's a free place. Otherwise, you'd be measuring your own queue and not the model.
- `count` only counts values that aren't empty. That's why it gives the number of errors here.

Replace `fake_model` with a real one, and you have a tool that teams really use.

---

## Common beginner mistakes

- Forgetting `await` and then working with a coroutine object.
- Using `time.sleep`, `requests` or `boto3` directly in async code.
- `gather` with thousands of requests and no semaphore.
- `return_exceptions=True` without looking at the errors afterwards.
- Making everything async, even where nothing is waiting.
- Mixing up `axis=0` and `axis=1`. Print the `shape`.
- Comparing embeddings from two different models. The numbers don't fit together.
- `df[...][...] = value` instead of `df.loc[..., ...] = value`.
- Combining conditions with `and` instead of `&`, or forgetting the brackets.
- Throwing out failed requests and then being happy about the good result.
- Stating a rate without the number of cases.

## Interview questions with full answers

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

**Question 3: The new model has 91 percent accuracy, the old one 89. Do you switch?**

**Answer:** Not on the basis of this number alone. I'd ask how many questions there were. With 100 questions, a difference of 2 may be pure chance. Then I look at the results by topic, the questions that got **worse**, the response time and the cost.

**Why it matters:** An average hides a lot. The new model may be better in general and worse in precisely the topic that matters most to the customers.

**Follow-up:** How do you check whether it was chance?

**Answer:** Both models answer the same questions, so I compare them question by question: how often is only the new one right, and how often only the old one? With bootstrapping, I calculate a range for the difference. If it includes 0, I need more questions.

---

## More interview questions, short answers

1. **What does `await` do?** It pauses the current coroutine until the result is there, and lets the event loop take care of others in the meantime.
2. **async, threads or processes?** Async for a lot of waiting, with many simultaneous connections. Threads for libraries that block. Processes for heavy calculation.
3. **Why doesn't async speed up calculations?** There's only one thread. While it's calculating, nothing else runs.
4. **What happens if you call `time.sleep` in async code?** The whole event loop stops, for all tasks. The right way is `asyncio.sleep`, or `asyncio.to_thread` for blocking libraries.
5. **How do you limit simultaneous requests?** With an `asyncio.Semaphore`.
6. **`gather` or `TaskGroup`?** `gather` with `return_exceptions=True` if each result is useful on its own. `TaskGroup` if everything belongs together and one error should cancel the rest.
7. **What's cosine similarity?** A measure of whether two vectors point in the same direction. The dot product divided by both lengths.
8. **Why is NumPy faster than a loop?** The numbers are stored next to each other in memory, and the loop runs in compiled code.
9. **How do you evaluate two models fairly?** The same questions, enough of them, results by topic and not only in total, along with response time (p50, p95), costs and error rate. And then read the individual failures.
10. **Why p95 and not the average?** A few very slow requests disappear in the average, but the users notice them.

## Quick self-check

1. Ten calls of 1 second each, all with `gather`. How long does it take? And with `Semaphore(5)`?
2. What does `print(ask("hi"))` show if `ask` is an async function?
3. In which order does `gather` return the results?
4. A table has the shape `(500, 1024)`. What shape does `.mean(axis=0)` have?
5. What's the mean of a column with 3 times `True` and once `False`?
6. Why does `df[df["a"] > 1]["b"] = 0` do nothing?
7. An evaluation shows 95 percent. What do you ask first?

<details>
<summary>Answers</summary>

1. About 1 second. With `Semaphore(5)`, about 2 seconds, because they run in two groups.
2. A coroutine object, because `await` is missing.
3. In the order in which you passed them in, no matter which one finished first.
4. `(1024,)`. The axis that you name disappears.
5. 0.75.
6. The first part creates a copy, and only this copy is changed. The right way is `df.loc[df["a"] > 1, "b"] = 0`.
7. Out of how many cases? And were the failed requests counted?

</details>

**Previous:** [Lesson 7](../07_tooling_and_testing/notes.md) · **Next:** [the mini project](mini_project.md), then [Lesson 9](../09_iterators_class_methods/notes.md)
