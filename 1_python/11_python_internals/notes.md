# Lesson 11: How Python works inside: threads, processes, the GIL, memory and speed

**Exercises:** at the end of this page.

**How to study this one:** three sittings.
- Sitting 1: Part A (threads, processes, GIL), then exercises 1 and 2.
- Sitting 2: Part B (memory), then exercise 3.
- Sitting 3: Part C (speed), then exercises 4 and 5.

---

## Quiz on earlier lessons (answer before reading on)

1. What kind of work does async help with?
2. `a = [1]; b = a`. How many lists exist?
3. Why is `x in some_set` faster than `x in some_list`?

<details>
<summary>Answers</summary>

1. Work that consists mainly of waiting, such as network requests.
2. One, with two names.
3. The set goes straight to the right place with the hash. The list is searched element by element.

</details>

---

## The big picture

You can write good programs for a long time without knowing what's in this lesson. But at some point, one of these three things happens: your program is too slow, your server runs out of memory, or an interviewer asks "What's the GIL?". Then you need to know what goes on inside.

```mermaid
flowchart TD
    P{"What's the problem?"} -->|"it's slow"| M["Measure first<br/>(Part C)"]
    P -->|"it uses more and<br/>more memory"| B["Who is still holding on<br/>to the objects? (Part B)"]
    M --> W{"What does it spend<br/>its time on?"}
    W -->|"waiting"| A["async or threads<br/>(Part A)"]
    W -->|"calculating"| C["better algorithm, NumPy,<br/>or processes (Parts A and C)"]
```

---

# Part A: Threads, processes and the GIL

## A1. Two words first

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

And a **processor core** is the part of the computer that calculates. With 8 cores, 8 things can really happen at the same moment.

## A2. What's the GIL?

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

The picture also shows why threads are useful in spite of this: **while a thread is waiting, it gives the lock back.** With network requests, files and databases, many threads can wait at the same time.

Why does the lock exist? Python counts for each object how many names refer to it (Part B). If two threads changed this counter at exactly the same time, it could become wrong. A single lock for everything was the simplest solution, and it keeps normal programs with one thread fast.

## A3. Seeing it for yourself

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

## A4. Processes: really at the same time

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

## A5. The decision

| | async | Threads | Processes |
|---|---|---|---|
| Good for | Very many requests at the same time | Waiting with libraries that block (boto3) | Heavy calculation in Python |
| Calculates on several cores | No | No (because of the GIL) | Yes |
| How many make sense | Thousands | Dozens to a few hundred | About as many as there are cores |
| Shared memory | Yes | Yes, needs care | No |

Two things to add:

- **NumPy and PyTorch** release the GIL during large calculations and use several cores by themselves. So you usually don't need processes with them.
- **There's a Python without the GIL.** Since version 3.13, there has been an extra variant ("free-threaded"), and since 3.14, it's been officially supported. But it's a separate installation, not the normal one, and not all libraries work with it yet. It's good to mention this in an interview.

## A6. The danger with threads: race conditions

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

---

# Part B: Memory

## B1. Who tidies up?

You create objects all the time and never delete them. So who frees the memory? Python counts for every object **how many references to it there are**. If the number falls to zero, nobody can reach it any more, and it's removed immediately. This is called **reference counting**.

```python
import weakref

class Document:
    pass

doc = Document()                  # 1 reference
also = doc                        # 2 references
watcher = weakref.ref(doc)        # only watches, doesn't count

del doc
print(watcher() is None)          # False   "also" is still there
del also
print(watcher() is None)          # True    now it's gone
```

`del` doesn't delete the object. It only removes the **name**. The object disappears when the last name is gone.

## B2. When counting isn't enough

```python
import gc

class Node:
    def __init__(self):
        self.partner = None

a, b = Node(), Node()
a.partner = b
b.partner = a                     # they refer to each other
watcher = weakref.ref(a)

del a, b
print(watcher() is None)          # False   the counter never reaches 0
gc.collect()
print(watcher() is None)          # True    the garbage collector has found them
```

```mermaid
flowchart LR
    N["your program"] -.->|"no name any more"| A["Node a"]
    A -->|"partner"| B["Node b"]
    B -->|"partner"| A
```

The two objects keep each other alive, although nobody can reach them from outside. This is called a **reference cycle**. For such cases, there's also the **garbage collector**. It runs by itself from time to time and looks for groups like this. You practically never have to call `gc.collect()` yourself.

## B3. Why does my server need more and more memory?

This is the practical side, and a good question for an interview. In Python, a **memory leak** nearly always means: you're still holding on to something somewhere. The usual suspects:

- **A global list or dict that only grows.** For example, `history[user_id].append(...)` for all users, forever. Solution: a limit, an expiry time, or a database.
- **A cache without a limit:** `@lru_cache(maxsize=None)` or a dict of your own. Solution: set `maxsize`.
- **`@lru_cache` on a method.** The cache holds on to `self`, so the object is never removed.
- **Large files read all at once.** Solution: line by line, generators.

You find the place with `tracemalloc`. It remembers where memory was requested:

```python
import tracemalloc

tracemalloc.start()
before = tracemalloc.take_snapshot()
collected = ["text " * 100 + str(n) for n in range(2_000)]
after = tracemalloc.take_snapshot()

largest = after.compare_to(before, "lineno")[0]
print(largest.size_diff > 500_000)     # True    about 1 MB, with the line of code
tracemalloc.stop()
```

In a real program, print the first 5 entries of `compare_to`. Each one names the file and the line.

## B4. How large is an object?

```python
import sys
import numpy as np

numbers = [float(n) for n in range(1000)]
array = np.arange(1000, dtype=np.float32)

list_size = sys.getsizeof(numbers) + sum(sys.getsizeof(n) for n in numbers)
print(list_size > 30_000, array.nbytes)     # True 4000
```

A list of 1,000 decimal numbers takes more than 30 KB, and a NumPy array with `float32` takes 4 KB. In a list, every number is a complete Python object. In an array, the plain values are stored side by side.

With embeddings, this makes an enormous difference. One million vectors with 1,024 numbers each: about 4 GB as `float32`, and more than 30 GB as Python lists.

By the way, `sys.getsizeof(list)` only counts the list itself and not what's in it. That's why the elements are added here.

---

# Part C: Speed

## C1. Big-O: how does the time grow?

The question isn't "how many seconds?" but "what happens if there's ten times as much data?". **Big-O** describes this growth:

| Notation | Meaning | 10 times the data | Example |
|---|---|---|---|
| O(1) | Always the same | same time | Dict lookup |
| O(log n) | Halves the rest each time | a little longer | Binary search |
| O(n) | Looks at everything once | 10 times | Searching a list |
| O(n log n) | Sorting | a bit more than 10 times | `sorted` |
| O(n²) | Everything with everything | **100 times** | Two nested loops |

For Python's own types, you should know this by heart:

| Operation | list | dict / set | deque |
|---|---|---|---|
| `x in ...` | O(n) | O(1) | O(n) |
| Add at the end | O(1) | O(1) | O(1) |
| Remove at the front | O(n) | | O(1) |
| Access by position | O(1) | | O(n) in the middle |
| Access by key | | O(1) | |

## C2. The most common mistake in practice

```python
import time

known = [f"doc{n}" for n in range(5_000)]
new = [f"doc{n}" for n in range(2_500, 7_500)]

start = time.perf_counter()
missing_slow = [d for d in new if d not in known]          # list: O(n) each time
slow = time.perf_counter() - start

start = time.perf_counter()
known_set = set(known)
missing_fast = [d for d in new if d not in known_set]      # set: O(1) each time
fast = time.perf_counter() - start

print(missing_slow == missing_fast, slow > fast * 20)      # True True
```

It looks like one loop, but `not in known` hides a second one. One extra line, and the program is many times faster. With 200,000 documents, it's the difference between hours and a second.

A second classic is gluing texts together in a loop with `+=`. Collect the parts in a list instead, and use `"".join(parts)`.

## C3. Measure, don't guess

People are surprisingly bad at guessing which part of a program is slow. So measure first. For small pieces of code, there's `timeit`:

```powershell
python -m timeit -s "d = list(range(1000))" "999 in d"
python -m timeit -s "d = set(range(1000))" "999 in d"
```

For a whole program, you use a **profiler**. It writes down how often each function was called and how long it took:

```python
import cProfile
import io
import pstats

def load():
    time.sleep(0.02)

def score():
    time.sleep(0.10)

def pipeline():
    load()
    score()

profiler = cProfile.Profile()
profiler.runcall(pipeline)

output = io.StringIO()
pstats.Stats(profiler, stream=output).sort_stats("cumulative").print_stats(5)
report = output.getvalue()
print("score" in report, "load" in report)     # True True
```

From the terminal, it's easier: `python -m cProfile -s cumulative my_program.py`. Two columns are important. `tottime` is the time in the function itself, and `cumtime` includes everything that it called.

For a program that's already running on a server, there's `py-spy`. It looks at the program from outside without stopping it.

## C4. In which order do you improve?

```mermaid
flowchart TD
    M["Step 1: Measure: where does the time go?"] --> W{"Is it waiting for<br/>a model or database?"}
    W -->|"yes"| P["Step 2: Fewer calls, cache, batches,<br/>several at the same time"]
    W -->|"no"| A["Step 2: Better data structure or algorithm<br/>(set instead of list, no nested loop)"]
    A --> N["Step 3: NumPy or Pandas instead of loops"]
    N --> C["Step 4: Several processes"]
    P --> R["Measure again"]
    C --> R
```

In AI applications, by far the most time is nearly always spent waiting for the model. If the answer takes 3 seconds, it's not worth making a function faster that takes 2 milliseconds. Then other things help: a shorter answer, a smaller model, caching, and streaming, so that the first words appear at once.

---

# Worked example: making a slow job fast

A job finds near-identical questions, so that they don't have to be answered twice. The first version compares every one with every other:

```python
import random
import time

random.seed(1)
WORDS = ["leave", "vpn", "travel", "payslip", "laptop", "training", "holiday", "password"]
questions = [f"{random.choice(WORDS)}  {random.choice(WORDS).upper()} {n % 300}" for n in range(2_000)]


def normalise(text):
    return " ".join(text.lower().split())


def duplicates_slow(texts):
    found = 0
    for i in range(len(texts)):
        for j in range(i):
            if normalise(texts[i]) == normalise(texts[j]):
                found += 1
                break
    return found


def duplicates_fast(texts):
    seen = set()
    found = 0
    for text in texts:
        key = normalise(text)
        if key in seen:
            found += 1
        seen.add(key)
    return found


start = time.perf_counter()
slow_result = duplicates_slow(questions[:600])
slow = time.perf_counter() - start

start = time.perf_counter()
fast_result = duplicates_fast(questions[:600])
fast = time.perf_counter() - start

print(slow_result == fast_result)      # True   same result
print(slow > fast * 50)                # True   at least 50 times as fast
```

What to take from it:

- The first version is O(n²), the second O(n). The more data there is, the larger the difference.
- `normalise` was called again and again for the same text. The second version does it once per text.
- **The results were compared.** A faster program that calculates something else isn't an improvement.
- No threads, no processes. The better data structure was enough. That's how it usually is.

---

## Common beginner mistakes

- Using threads to speed up calculations.
- `ProcessPoolExecutor` without `if __name__ == "__main__"`.
- Changing shared data from several threads without a lock.
- Believing that `del` frees memory immediately.
- A cache without a limit in a program that runs for weeks.
- `x in some_list` inside a loop.
- Optimising before measuring.

---

## Interview questions with full answers

**Question 1: What's the GIL, and what does it mean for your work?**

**Answer:** The Global Interpreter Lock makes sure that only one thread per process runs Python code at a time. So threads don't speed up calculations. They do help with waiting, because the lock is released during that time. For calculations, I use NumPy or several processes.

**Real example:** an API that calls a model spends most of its time waiting. The GIL is hardly a problem there, so async or threads are enough. Extracting text from thousands of PDFs is calculation, and for that I use processes.

**Follow-up:** Will the GIL disappear?

**Answer:** There's a variant without it, which has been officially supported since Python 3.14. It isn't the default, and libraries have to be adapted. Code that shares data between threads then needs its locks even more.

---

**Question 2: How does Python manage memory?**

**Answer:** Mainly through reference counting: each object knows how many references there are to it, and it's removed at zero. For cycles, in which objects refer to each other, there's also the garbage collector.

**Follow-up:** Can there be memory leaks in Python?

**Answer:** Yes, if references are kept without being needed, for example in a global dict or a cache without a limit. I'd look for them by comparing two snapshots with `tracemalloc`.

---

**Question 3: An endpoint takes 8 seconds. How do you proceed?**

**Answer:** First I measure where the time goes: embedding, search, model, own code. Usually it's the model. Then I check whether calls can run at the same time, whether something can be cached, and whether the answer or the prompt can be shorter. I use streaming so that the user sees something sooner. After each change, I measure again.

**Why it matters:** without measuring, people often improve the wrong part.

**Follow-up:** What do you measure for the users?

**Answer:** Not only the average, but also p95, and for streaming the time until the first word.

---

**Question 4: What's a race condition? Give an example.**

**Answer:** The result depends on which thread happens to be faster. For example, two requests check the remaining budget at the same time, both see that there's enough, and both subtract. A lock around checking and subtracting prevents this.

**Follow-up:** Your API runs on three servers. Does the lock help?

**Answer:** No. It only works within one process. Then the check has to happen in a shared place, for example with an atomic operation in Redis or a condition in the database.

---

**Question 5: What's the complexity of `in` for a list, a set and a dict?**

**Answer:** O(n) for a list, and O(1) on average for a set and a dict, because of the hash table.

**Follow-up:** Is a set always faster?

**Answer:** For a single search, building the set costs O(n) as well, so nothing is gained. It pays off when I search several times. It also needs more memory, and the elements must be hashable.

---

## Exercises

Create `ex1.py` to `ex4.py` and `bonus.py` in this folder.

1. **`ex1.py`: threads.** Simulate 20 downloads of 0.1 seconds each. Measure the time with 1, 5 and 20 threads, and print a small table. Explain in a comment why it doesn't get faster beyond 20.
2. **`ex2.py`: processes.** Count the prime numbers below 200,000, once in one process and once split into 4 ranges with `ProcessPoolExecutor`. Both must give the same result (17,984). *Hint: the function must be at the top level of the file.*
3. **`ex3.py`: memory.** Write a cache class with a maximum number of entries that removes the oldest one. Show with `tracemalloc` that the memory stops growing. *Hint: dicts keep their order, `next(iter(d))` is the oldest key.*
4. **`ex4.py`: find the slow part.** Write a small program with three functions, one of which searches in a list inside a loop. Find it with `cProfile`, fix it, and write both times in a comment.
5. **`bonus.py`: safe counter.** Write a class `UsageTracker` that several threads can use at the same time: `add(model, tokens)` and `report()`. Test it with 20 threads and 1,000 calls each. The sum must be exact.

---

## Quick self-check

1. Do threads help with 100 requests to an API?
2. Do threads help with 100 large calculations in pure Python?
3. What does `del x` do?
4. When is the garbage collector needed, although there's reference counting?
5. Your loop over 1,000 elements takes 1 second and is O(n²). How long do 10,000 take?
6. What's the first step when a program is slow?

<details>
<summary>Answers</summary>

1. Yes, because they mostly wait, and the GIL is released during that time.
2. No. Use processes or NumPy.
3. It removes the name. The object disappears when there are no more references.
4. When objects refer to each other in a circle.
5. About 100 seconds.
6. Measuring where the time goes.

</details>

**Previous:** [Lesson 10](../10_builtin_tools/notes.md) · **Next:** [Lesson 12: clean code, project structure and debugging](../12_clean_code_debugging/notes.md)
