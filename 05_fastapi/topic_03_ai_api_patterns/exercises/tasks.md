# Exercises for Topic 3: Patterns for AI APIs

[All topics](../../README.md)

**Sub-topics:** [8: async endpoints and streaming](../08_async_and_streaming.md) · [9: Background jobs and queues](../09_background_jobs_and_queues.md) · [10: Caching with Redis](../10_redis_caching.md) · [11: Services and production](../11_services_and_production.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | Measure what blocks | [8](../08_async_and_streaming.md) | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | Stream an answer | [8](../08_async_and_streaming.md), [7](../../topic_02_structure_and_data/07_testing_apis.md) | [`ex2.py`](ex2.py), [`test_ex2.py`](test_ex2.py) | to do |
| Exercise 3 | Jobs that survive | [9](../09_background_jobs_and_queues.md) | [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py) | to do |
| Exercise 4 | A cache that doesn't leak | [10](../10_redis_caching.md) | [`ex4.py`](ex4.py), [`test_ex4.py`](test_ex4.py) | to do |
| Bonus | The service under load | [11](../11_services_and_production.md), [8](../08_async_and_streaming.md) | [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: Measure what blocks

**File:** [`ex1.py`](ex1.py) · **Sub-topics:** [8](../08_async_and_streaming.md)

See with your own numbers what a wrong word does to a server.

**The full task**

```text
1. Five endpoints that each "ask a model" for 0.3 seconds:
     a) async def with time.sleep       b) async def with asyncio.sleep
     c) def with time.sleep             d) async def with run_in_threadpool(time.sleep, 0.3)
     e) async def with a calculation in pure Python that takes about 0.3 seconds
2. Send 1, 10, 50 and 100 requests at the same time, and measure the total time.
3. While 50 requests run on each of them, measure how long GET /health takes.
4. Print both as a table, and explain every number in a comment.
```

**Hints**

- `httpx.ASGITransport(app=app)` works without a server.
- With 100 requests, (c) is slower than (b). How many threads are there?

**Expected result**

- (a) and (e) grow with the number of requests, and `/health` stands still. (b) stays at about 0.3 seconds.

---

## Exercise 2: Stream an answer

**File:** [`ex2.py`](ex2.py), [`test_ex2.py`](test_ex2.py) · **Sub-topics:** [8](../08_async_and_streaming.md), [7](../../topic_02_structure_and_data/07_testing_apis.md)

Build the streaming endpoint of a chat, including everything that can go wrong.

**The full task**

```text
POST /ask/stream with the events: sources, token, done, error

1. Input and budget are checked BEFORE the stream begins (422 and 429 as normal status codes).
2. First sources, then the tokens, at the end done with the number of characters and the duration.
3. If the model breaks off: error with a code. No done afterwards.
4. In every case, what was written so far is stored, with the status completed, failed or cancelled.
5. A client parse_sse(lines) turns the lines back into (event, data) pairs.
Tests: complete answer, breaking off in the middle, text with line breaks, budget used up,
client leaves after the second piece (call the generator directly and close it with aclose()).
```

**Hints**

- `finally` also runs with `aclose()`.
- An answer is only complete if `done` has arrived. The client should check this.

**Expected result**

- All five tests are green. In the last one, the stored status is `cancelled`.

---

## Exercise 3: Jobs that survive

**File:** [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py) · **Sub-topics:** [9](../09_background_jobs_and_queues.md)

Process documents in the background, with repetitions and a place for the hopeless cases.

**The full task**

```text
1. POST /documents -> 202 with a job_id; GET /jobs/{id} -> status, step, progress, attempts, error
2. A worker with a queue in Redis (fakeredis): read, cut, embed (all of them fakes).
3. TemporaryError: again, with a growing, random pause, at most 4 attempts.
   PermanentError: failed at once, with a reason that a user understands.
4. Jobs that are lying in "processing" for longer than their time limit go back into the queue.
5. Processing is idempotent: running the same job twice leaves the same number of chunks.
Tests: success, success at the third attempt, damaged file, a worker that dies in the middle, a job that
runs twice. Pass the time in as a function, so that nobody has to wait.
```

**Hints**

- For repetitions with a pause: a sorted set with the time as the score.
- Point 5: delete the old chunks of the document, then insert the new ones.

**Expected result**

- After the death of the worker, the job isn't lost and finishes at the second attempt.

---

## Exercise 4: A cache that doesn't leak

**File:** [`ex4.py`](ex4.py), [`test_ex4.py`](test_ex4.py) · **Sub-topics:** [10](../10_redis_caching.md)

Cache answers without mixing up users, versions or errors.

**The full task**

```text
1. A function cached_answer(question, user, llm) with a sensible key.
2. Tests, each with a counter for the calls to the model:
     - the same question twice: 1 call
     - different upper and lower case, spaces and question mark: 1 call
     - another department: 2 calls, and Ben never sees Asha's answer
     - new version of the prompt: 2 calls
     - the model fails: the error isn't cached
     - 20 requests at the same time for the same new question: 1 call
     - Redis is gone: the answer arrives anyway
3. A limit per user: 10 requests AND 20,000 tokens per minute.
4. Print the share of hits for a list of 200 questions in which some appear often.
```

**Hints**

- For "Redis is gone": a small class whose methods raise `redis.exceptions.ConnectionError`.
- For the 20 at the same time: a lock with `nx=True`.

**Expected result**

- All tests are green. The most important one is the third.

---

## Bonus: The service under load

**File:** [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) · **Sub-topics:** [11](../11_services_and_production.md), [8](../08_async_and_streaming.md)

Put everything together and find the point at which your service breaks.

**The full task**

```text
1. A service with /ask (fake model: 1 to 3 seconds), /health/live, /health/ready, a time budget,
   a limit for requests at the same time, and a clean stop.
2. A load test with asyncio and httpx: 10, 50, 200 and 500 users at the same time. For each step:
   requests per second, p50, p95, share of errors by status code.
3. Break it on purpose, and measure again each time:
     - a connection pool with 5 places that's held during the whole answer
     - no limit for requests at the same time
     - the model needs 30 seconds instead of 2
4. In bonus.md: a table with all results, the bottleneck in each case, and your three settings for
   production, each with a reason.
```

**Hints**

- Simulate the pool with `asyncio.Semaphore(5)`.
- Test through a real server (`uvicorn`) here, because you also want to see the stopping.

**Expected result**

- You can say for each case **what** the requests are waiting for. With the limit, the p95 of the accepted requests stays nearly constant, and the rest get a quick 503.
