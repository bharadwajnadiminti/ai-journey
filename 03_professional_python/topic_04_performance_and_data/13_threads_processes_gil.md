# 13: Threads, processes and the GIL

**[Topic 4: Performance and data](../README.md#topic-4-performance-and-data)** · **Sub-topic 13 of 18** · [All topics](../README.md) · [Exercises for Topic 4](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [12: async and await](12_async.md) · **Next:** [14: Memory and speed](14_memory_and_speed.md)

---

## Overview

Async is one way of doing several things at once. The other two are **threads** and **processes**. This sub-topic explains the difference, and the **GIL**, which is probably the most popular Python question in interviews.

**After this sub-topic you can**

- explain the difference between a thread and a process
- explain what the GIL is, and when it matters
- choose between async, threads and processes, and give a reason
- recognise a race condition and prevent it

**Why an AI Engineer needs it:** preparing 100,000 PDF files is calculation and needs processes. Calling a library that knows no async, such as `boto3`, needs threads. If you choose the wrong tool, the program doesn't get faster, or it even gets slower.

## Warm-up quiz (answer before reading on)

1. What kind of work does async help with?
2. `a = [1]; b = a`. How many lists exist?
3. Why is `x in some_set` faster than `x in some_list`?

<details>
<summary>Answers</summary>

1. Work that consists mainly of waiting, such as network requests.
2. One, with two names.
3. The set goes straight to the right place with the hash. The list is searched element by element.

</details>

## The big picture

You can write good programs for a long time without knowing what's in this sub-topic and the next one. But at some point, one of these three things happens: your program is too slow, your server runs out of memory, or an interviewer asks "What's the GIL?". Then you need to know what goes on inside.

```mermaid
flowchart TD
    P{"What's the problem?"} -->|"it's slow"| M["Measure first<br/>(sub-topic 14)"]
    P -->|"it uses more and<br/>more memory"| B["Who is still holding on<br/>to the objects? (sub-topic 14)"]
    M --> W{"What does it spend<br/>its time on?"}
    W -->|"waiting"| A["async or threads"]
    W -->|"calculating"| C["better algorithm, NumPy,<br/>or processes  (see NumPy)"]
```

**How to read this diagram**

Start at the diamond. This sub-topic belongs to a larger question: my program has a problem, what do I do?

1. **It uses more and more memory (right way):** then find out who's still holding on to old objects.
2. **It's slow (left way):** measure first.
3. **The second diamond:** what does it spend its time on?
4. **Waiting,** for example for a model or a database: async or threads. Many can wait at the same time.
5. **Calculating:** first a better algorithm or NumPy. If that isn't enough, several processes.

The difference between waiting and calculating is the core of this whole sub-topic. If you use threads for a calculation, the program doesn't get faster. Why that is comes in the next sections.

**Read more:** [14: Memory and speed](14_memory_and_speed.md) · [12: async and await](12_async.md) · [15: NumPy](15_numpy.md)

## 1. Two words first

A **process** is a running program. It has its own memory. If you open two terminals and start Python in each, you have two processes. Neither can see the other's variables.

A **thread** is a line of work **within** a process. One process can have several threads, and they all use the same memory.

```mermaid
flowchart TB
    subgraph P1["Process 1: own memory"]
        T1["Thread 1"]
        T2["Thread 2"]
        D1["shared variables"]
        T1 --- D1
        T2 --- D1
    end
    subgraph P2["Process 2: own memory"]
        T3["Thread 1"]
        D2["its own variables"]
        T3 --- D2
    end
```

**How to read this diagram**

The two large boxes are processes, and the small ones inside them are threads.

1. **Process 1** has two threads. Both have a line to the same variables. So they can share data easily, but they can also get in each other's way.
2. **Process 2** has its own memory. It can't see the variables of process 1. If the two want to exchange something, it has to be packed, sent and unpacked again.

That gives you the main difference: threads share everything, and processes share nothing.

Starting a thread is cheap, and starting a process takes longer and needs more memory, because each one brings its own Python with it. If you've ever opened the task manager, you've seen processes. The threads are hidden inside them.

And a **processor core** is the part of the computer that calculates. With 8 cores, 8 things can really happen at the same moment.

## 2. What's the GIL?

Suppose you have 8 cores and start 8 threads that calculate something. You'd expect it to be 8 times as fast. In normal Python, it's **not faster at all**.

The reason is the **Global Interpreter Lock**, or **GIL**. It's a lock, and there's exactly one of it per process. A thread may only run Python code while it holds this lock. So only one thread at a time is ever working, and the others wait for their turn.

```mermaid
sequenceDiagram
    participant A as Thread A
    participant G as GIL
    participant B as Thread B
    A->>G: takes the lock
    Note over A: runs Python code
    A->>G: sends a request to the network,<br/>gives the lock back
    B->>G: takes the lock
    Note over B: runs Python code
    Note over A: is waiting for the answer,<br/>needs no lock
    B->>G: gives it back
    A->>G: the answer is here, takes it again
```

**How to read this diagram**

In the middle is the GIL. Think of it as a lock with only one key. Only the thread that has the key may run Python code.

1. **Thread A takes the lock** and runs.
2. **Thread A sends a request to the network.** Now it would only wait, so it gives the lock back.
3. **Thread B takes the lock** and runs. In the meantime, A is waiting for its answer, and it doesn't need the lock for that.
4. **Thread B gives it back.**
5. **The answer for A is here.** A takes the lock again and goes on.

If both wanted to calculate, there'd be no waiting time in which the other could work. They'd only take turns, and it would take just as long as before.

The picture also shows why threads are useful in spite of this: **while a thread is waiting, it gives the lock back.** With network requests, files and databases, many threads can wait at the same time.

Why does the lock exist? Python counts for each object how many names refer to it ([14: Memory and speed](14_memory_and_speed.md)). If two threads changed this counter at exactly the same time, it could become wrong. A single lock for everything was the simplest solution, and it keeps normal programs with one thread fast.

**With calculation, only one thread at a time makes progress. Processes really run side by side:**

```text
two threads, calculating: they take turns (GIL)

thread 1     ####    ####    ####    ####
thread 2         ####    ####    ####    ####
             ------------------------------->  time


two processes, calculating: really at the same time

process 1    ################
process 2    ################
             ------------------------------->  time
                             ^
                             finished in half the time
```

**How to read this diagram**

Time runs from left to right, and `####` means "is calculating".

1. **Upper part, two threads:** in total, the same work is done, but because of the GIL, only one can run at any moment. The other one has a gap. At the end, you haven't gained any time. It's even a little slower, because changing over also costs something.
2. **Lower part, two processes:** each has its own Python and its own GIL. They really run at the same time on two cores, and everything is finished in half the time.

You'll meet this when cutting up and cleaning a lot of documents: that's calculating, so processes. Sending the finished passages to the embedding model is waiting, so threads or async.

## 3. Seeing it for yourself

```python
import time
from concurrent.futures import ThreadPoolExecutor

def wait(_):
    time.sleep(0.2)             # like waiting for an API

start = time.perf_counter()
with ThreadPoolExecutor(max_workers=5) as pool:
    list(pool.map(wait, range(5)))
print(round(time.perf_counter() - start, 1), "seconds")    # 0.2 seconds
```

Five times 0.2 seconds of waiting, and all of it takes 0.2 seconds. Threads help here.

Now the same with calculating:

```python
def calculate(_):
    total = 0
    for number in range(1_000_000):
        total += number
    return total

start = time.perf_counter()
for n in range(4):
    calculate(n)
in_order = time.perf_counter() - start

start = time.perf_counter()
with ThreadPoolExecutor(max_workers=4) as pool:
    list(pool.map(calculate, range(4)))
with_threads = time.perf_counter() - start

print("threads bring almost nothing:", with_threads > in_order * 0.6)    # True
```

`ThreadPoolExecutor` manages the threads for you: you say how many there should be, and it distributes the work. `pool.map` returns the results in the original order.

## 4. Processes: really at the same time

Each process has its own Python with its own GIL. So several processes can calculate at the same time, each on its own core. Save this as a file and start it:

```python
import time
from concurrent.futures import ProcessPoolExecutor

def calculate(n):
    total = 0
    for number in range(20_000_000):
        total += number
    return total

if __name__ == "__main__":
    start = time.perf_counter()
    for n in range(4):
        calculate(n)
    print(f"in order:  {time.perf_counter() - start:.1f} s")

    start = time.perf_counter()
    with ProcessPoolExecutor(max_workers=4) as pool:
        list(pool.map(calculate, range(4)))
    print(f"processes: {time.perf_counter() - start:.1f} s")
```

With four free cores, the second line should be a good deal smaller than the first.

Processes have their price:

- Starting one takes time, and each one needs its own memory. If every process loads a model with 2 GB, four of them need 8 GB.
- They don't share any variables. Everything you pass in and get back is packed up, copied and unpacked (this is called **pickling**). For small tasks, this takes longer than the calculation itself.
- The line `if __name__ == "__main__"` is **required** on Windows. Each new process imports your file. Without the line, each one would start new processes itself.

## 5. The decision

| | async | Threads | Processes |
|---|---|---|---|
| Good for | Very many requests at the same time | Waiting with libraries that block (boto3) | Heavy calculation in Python |
| Calculates on several cores | No | No (because of the GIL) | Yes |
| How many make sense | Thousands | Dozens to a few hundred | About as many as there are cores |
| Shared memory | Yes | Yes, needs care | No |

Two things to add:

- **NumPy and PyTorch** release the GIL during large calculations and use several cores by themselves. So you usually don't need processes with them.
- **There's a Python without the GIL.** Since version 3.13, there has been an extra variant ("free-threaded"), and since 3.14, it's been officially supported. But it's a separate installation, not the normal one, and not all libraries work with it yet. It's good to mention this in an interview.

```mermaid
flowchart TD
    Q{"What does the program<br/>spend its time on?"} -->|"waiting for<br/>network or disk"| W{"Is there an<br/>async library?"}
    W -->|"yes"| A["async"]
    W -->|"no"| T["threads"]
    Q -->|"calculating"| C{"Is it done by NumPy<br/>or PyTorch?"}
    C -->|"yes"| N["leave it to the library"]
    C -->|"no, by Python"| P["processes"]
```

**How to read this diagram**

Begin at the top and answer the questions until you reach a box without an arrow leading on.

1. **Waiting for the network or a disk?** Then ask whether there's an async library. For model providers there nearly always is, so async.
2. **If there isn't one,** for example with an older database library, take threads. They work with any normal function.
3. **Calculating?** Then ask who does it. NumPy and PyTorch calculate in their own code outside of Python and already use several cores. Leave it to them.
4. **If it's your own Python code,** take processes.

A quick check if you aren't sure: look at the processor while the program is running. If it's at 3 percent, the program is waiting. If one core is at 100 percent, it's calculating.

## 6. The danger with threads: race conditions

```python
import threading

class Budget:
    def __init__(self, tokens):
        self.tokens = tokens

    def spend(self, amount):
        if self.tokens >= amount:        # 1. check
            time.sleep(0.001)            #    another thread gets its turn here
            self.tokens -= amount        # 2. subtract
            return True
        return False

budget = Budget(100)
with ThreadPoolExecutor(max_workers=10) as pool:
    results = list(pool.map(lambda _: budget.spend(100), range(10)))
print(sum(results) > 1, budget.tokens < 0)     # True True
```

There was enough for **one** request, but several were allowed, and the budget is negative. All the threads checked before the first one had subtracted. This is called a **race condition**. It's nasty because it often doesn't appear in a test, only under load.

The solution is a lock around the part that belongs together:

```python
class SafeBudget(Budget):
    def __init__(self, tokens):
        super().__init__(tokens)
        self.lock = threading.Lock()

    def spend(self, amount):
        with self.lock:                  # only one thread at a time
            return super().spend(amount)

budget = SafeBudget(100)
with ThreadPoolExecutor(max_workers=10) as pool:
    results = list(pool.map(lambda _: budget.spend(100), range(10)))
print(sum(results), budget.tokens)       # 1 0
```

Doesn't the GIL protect you from this? No. It only makes sure that Python's own internals stay correct. Between two of your lines, another thread can always get its turn.

If two threads each hold a lock and wait for the other's, neither goes on. That's a **deadlock**. You avoid it by always taking several locks in the same order. It's even better to share as little as possible.

```mermaid
sequenceDiagram
    participant A as thread A
    participant B as budget (100)
    participant C as thread B
    A->>B: is 80 still possible? yes
    C->>B: is 80 still possible? yes
    A->>B: subtract 80, now 20
    C->>B: subtract 80, now -60
    Note over A,C: With a lock, check and subtract belong together, and thread B has to wait
```

**How to read this diagram**

Two threads want to spend something from the same budget. It contains 100, and each of them wants 80. Time runs from top to bottom.

1. **Thread A checks:** 80 of 100, that's possible.
2. **Thread B checks** before A has subtracted anything. It also sees 100, so also possible.
3. **A subtracts 80.** 20 are left.
4. **B subtracts 80** without checking again. Now it's at minus 60.

Each thread has worked correctly on its own. The mistake lies between checking and subtracting, because somebody else can get in there.

A **lock** closes this gap: check and subtract belong together, and B has to wait until A is completely finished. Then B sees the 20 and refuses.

This kind of mistake doesn't show up in a test with one user. It happens rarely, at busy times, and can hardly be repeated.

## 7. A queue instead of a lock

The safest way is not to share anything in the first place. Each thread does its work and gives the result back, and only one place puts the results together:

```python
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed

def count_words(text):
    return Counter(text.lower().split())            # its own Counter, nothing shared

texts = ["RAG adds documents", "RAG needs search", "search finds documents"]
total = Counter()
with ThreadPoolExecutor(max_workers=3) as pool:
    jobs = {pool.submit(count_words, text): text for text in texts}
    for job in as_completed(jobs):
        total += job.result()                         # only here, in the main thread

print(total["rag"], total["search"], total["adds"])   # 2 2 1
```

`as_completed` delivers the results as soon as they're finished. `job.result()` raises the error if there was one in the thread. If you never call `result()`, the error disappears without a trace, which is a popular source of confusion.

## How an AI Engineer uses this

`boto3`, the library for AWS, has no async version. If you want to load 200 files from S3, you use threads:

```python
import time
from concurrent.futures import ThreadPoolExecutor

def download(name):
    time.sleep(0.02)                    # here, boto3 would wait for S3
    if name == "doc7":
        raise ConnectionError("not reachable")
    return f"content of {name}"

def safe_download(name):
    try:
        return name, download(name), None
    except ConnectionError as error:
        return name, None, str(error)

names = [f"doc{n}" for n in range(20)]
start = time.perf_counter()
with ThreadPoolExecutor(max_workers=10) as pool:
    results = list(pool.map(safe_download, names))
seconds = time.perf_counter() - start

print(len(results), [name for name, _, error in results if error])     # 20 ['doc7']
print(seconds < 0.3)                                                   # True
```

Instead of 0.4 seconds one after the other, it takes about 0.04. The error is caught **inside** the thread, so that one bad file doesn't stop the other 19.

## Common mistakes

- Using threads to speed up calculations.
- `ProcessPoolExecutor` without `if __name__ == "__main__"`.
- Changing shared data from several threads without a lock.
- Starting 1,000 threads. Each one needs memory, and from a certain number on, it doesn't get any faster. 10 to 50 are usually enough.
- Never calling `result()`, and not noticing the errors.

## Interview questions with answers

**Question 1: What's the GIL, and what does it mean for your work?**

**Answer:** The Global Interpreter Lock makes sure that only one thread per process runs Python code at a time. So threads don't speed up calculations. They do help with waiting, because the lock is released during that time. For calculations, I use NumPy or several processes.

**Real example:** an API that calls a model spends most of its time waiting. The GIL is hardly a problem there, so async or threads are enough. Extracting text from thousands of PDFs is calculation, and for that I use processes.

**Follow-up:** Will the GIL disappear?

**Answer:** There's a variant without it, which has been officially supported since Python 3.14. It isn't the default, and libraries have to be adapted. Code that shares data between threads then needs its locks even more.

---

**Question 2: What's a race condition? Give an example.**

**Answer:** The result depends on which thread happens to be faster. For example, two requests check the remaining budget at the same time, both see that there's enough, and both subtract. A lock around checking and subtracting prevents this.

**Follow-up:** Your API runs on three servers. Does the lock help?

**Answer:** No. It only works within one process. Then the check has to happen in a shared place, for example with an atomic operation in Redis or a condition in the database.

---

**Question 3: async, threads or processes: how do you decide?**

**Answer:** I ask whether the program waits or calculates. For waiting, I use async if the library supports it, and otherwise threads. For heavy calculation in pure Python, I use processes.

**Why it matters:** Threads don't speed up calculations because of the GIL, and processes are too heavy for 1,000 network calls.

**Real example:** A pipeline reads PDF files (processes, because it's calculation), creates embeddings through an API (async, because it's waiting), and writes to S3 with boto3 (threads, because there's no async).

**Follow-up:** How can you combine them? **Answer:** `asyncio.to_thread` starts a thread from async code, and `loop.run_in_executor` also works with a `ProcessPoolExecutor`.

---

**Question 4: Does the GIL protect you from race conditions?**

**Answer:** No. It only makes sure that Python itself doesn't break. Between reading a value and writing it back, another thread can have its turn.

**Why it matters:** This is a common misunderstanding, and the bugs that come from it appear rarely and only under load.

**Real example:** Two threads read the used budget of 90, both add 5, and both write 95. In reality, 100 was used.

**Follow-up:** How do you prevent it? **Answer:** With a `Lock` around reading and writing, or by sharing nothing and putting the results together in one place.

## Quick revision

| | Thread | Process |
|---|---|---|
| Memory | Shared | Its own |
| Start | Fast | Slow |
| Good for | Waiting | Calculating |
| Danger | Race conditions | Copying large data |
| Tool | `ThreadPoolExecutor` | `ProcessPoolExecutor` |

The GIL: only one thread at a time runs Python code. While waiting, and in NumPy, it's released.

## Quick self-check

1. Do threads help with 100 requests to an API?
2. Do threads help with 100 large calculations in pure Python?
3. Why does `counter += 1` need a lock with several threads?
4. Where do you see an error that happened in a thread of a pool?

<details>
<summary>Answers</summary>

1. Yes, because they mostly wait, and the GIL is released during that time.
2. No. Use processes or NumPy.
3. It's three steps: read, add, write. Another thread can get in between.
4. When you call `result()`, or go through the results of `map`.

</details>

## Resources

- [concurrent.futures](https://docs.python.org/3/library/concurrent.futures.html): pools for threads and processes
- [threading](https://docs.python.org/3/library/threading.html): threads, locks and an introduction to the GIL
- [Python support for free threading](https://docs.python.org/3/howto/free-threading-python.html): Python without the GIL

---

**Practise:** [the exercises for Topic 4](exercises/tasks.md) cover all the sub-topics of Performance and data.

**Previous:** [12: async and await](12_async.md) · **Next:** [14: Memory and speed](14_memory_and_speed.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2003_professional_python/topic_04_performance_and_data/13_threads_processes_gil.md)*
