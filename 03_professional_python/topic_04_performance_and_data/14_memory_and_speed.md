# 14: Memory and speed

**[Topic 4: Performance and data](../README.md#topic-4-performance-and-data)** · **Sub-topic 14 of 18** · [All topics](../README.md) · [Exercises for Topic 4](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [13: Threads, processes and the GIL](13_threads_processes_gil.md) · **Next:** [15: NumPy](15_numpy.md)

---

## Overview

Two complaints arrive sooner or later in every project: "It's too slow" and "The server has run out of memory". This sub-topic shows what's behind them, how to measure, and which change brings the most.

**After this sub-topic you can**

- explain how Python frees memory
- find the reason why a service needs more and more memory
- estimate with Big-O how a program grows with the data
- find the slow place with a profiler instead of guessing

**Why an AI Engineer needs it:** a cache without a limit fills up the memory of a server in a few days. A search through a list inside a loop makes a job with 200,000 documents run for hours. And in every coding interview, you're asked: "What's the complexity of your solution?"

```mermaid
flowchart LR
    P["Problem"] --> S["too slow"] --> M["measure<br/>with a profiler"]
    M --> A["better algorithm<br/>or data structure"]
    P --> R["too much memory"] --> T["measure<br/>with tracemalloc"]
    T --> H["who is still holding on<br/>to the objects?"]
```

**How to read this diagram**

There are two different problems, and each has its own way. Start on the left.

1. **It's too slow (upper way):** measure first with a profiler. It shows in which function the time is spent. Only then do you choose a better algorithm or a better data structure.
2. **It needs too much memory (lower way):** measure with `tracemalloc`. It shows in which line the memory was requested. Then ask who's still holding on to these objects.

In both ways, "measure" comes before "change". Most people guess, and they're usually wrong. They spend an afternoon making a loop faster that's responsible for 2 percent of the time, while a single database query takes 90 percent.

## 1. Who tidies up?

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

```text
a = [1, 2]        a ---> [1, 2]                    1 reference
b = a             a ---> [1, 2] <--- b             2 references
del a                    [1, 2] <--- b             1 reference: still needed
b = None                 [1, 2]                    0 references: Python frees the memory
```

**How to read this diagram**

Each line is one line of code. On the right is how many names point to the list `[1, 2]`. Python keeps count of this.

1. **`a = [1, 2]`:** one name points to it. The counter is at 1.
2. **`b = a`:** no copy, only a second name. The counter is at 2.
3. **`del a`:** this deletes the **name**, not the list. `b` still points to it, so the counter is at 1.
4. **`b = None`:** now nobody points to it any more. The counter is at 0, and Python frees the memory immediately.

If your program uses more and more memory, then somewhere there's a name that's still pointing to old data. A typical one is a dict used as a cache at the top level of a file, to which something is only ever added.

## 2. When counting isn't enough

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

**How to read this diagram**

Look at the arrows between the two nodes. `Node a` has `Node b` as its partner, and the other way round.

1. **Your program had a name for `Node a`.** The dotted arrow shows that this name is gone.
2. **But `Node b` still points to `Node a`,** and `Node a` still points to `Node b`. So the counter is at 1 for both and never reaches 0.

The two objects keep each other alive, although nobody can reach them from outside. This is called a **reference cycle**. For such cases, there's also the **garbage collector**. It runs by itself from time to time and looks for groups like this. You practically never have to call it yourself. But now you know why memory is sometimes freed a little later than you'd expect.

## 3. Why does my server need more and more memory?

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

## 4. How large is an object?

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

## 5. Big-O: how does the time grow?

The question isn't "how many seconds?" but "what happens if there's ten times as much data?". **Big-O** describes this growth:

| Notation | Meaning | 10 times the data | Example |
|---|---|---|---|
| O(1) | Always the same | same time | Dict lookup |
| O(log n) | Halves the rest each time | a little longer | Binary search |
| O(n) | Looks at everything once | 10 times | Searching a list |
| O(n log n) | Sorting | a bit more than 10 times | `sorted` |
| O(n^2) | Everything with everything | **100 times** | Two nested loops |

For Python's own types, you should know this by heart:

| Operation | list | dict / set | deque |
|---|---|---|---|
| `x in ...` | O(n) | O(1) | O(n) |
| Add at the end | O(1) | O(1) | O(1) |
| Remove at the front | O(n) | | O(1) |
| Access by position | O(1) | | O(n) in the middle |
| Access by key | | O(1) | |

**How the number of steps grows with the amount of data. The quadratic curve leaves all the others behind:**

```text
              n = 10     n = 100     n = 1,000     n = 1,000,000

O(1)               1           1             1                 1
O(log n)           3           7            10                20
O(n)              10         100         1,000         1,000,000
O(n log n)        33         664         9,966        19,931,569
O(n^2)           100      10,000     1,000,000     1,000,000,000,000


steps for n = 20

O(1)         #
O(log n)     ####
O(n)         ####################
O(n log n)   ######################################################################################
O(n^2)       400 steps, more than four times as long as the line above
```

**How to read this diagram**

The upper table shows how many steps are needed when there's more and more data. Read a line from left to right.

1. **O(1):** always one step, for example a look-up in a dict.
2. **O(log n):** with a million elements, only 20 steps. That's binary search.
3. **O(n):** ten times as much data, ten times as many steps. That's a simple loop.
4. **O(n log n):** a little more than that. That's sorting.
5. **O(n^2):** ten times as much data, a **hundred** times as many steps. That's a loop inside a loop.

The bars below show the same thing for n = 20. Even with this small number, O(n^2) no longer fits on the page.

Look at the last column: from 10 to a million elements, O(log n) grows from 3 to 20, and O(n^2) grows to a trillion. With test data, both seem equally fast.

The table shows why the notation matters more than the speed of your computer. With a million entries, a computer that's ten times faster hardly helps against O(n^2).

## 6. The most common mistake in practice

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

```text
known is a list                         known is a set

document 1:  0 comparisons              document 1:  1 look-up
document 2:  1                          document 2:  1
document 3:  2                          document 3:  1
...                                     ...
document n:  n - 1                      document n:  1
total: about n * n / 2                  total: n
```

**How to read this diagram**

You want to find out for every new document whether you've seen it before. On the left, `known` is a list, and on the right a set.

1. **Document 1:** both are quick, because there's nothing in it yet.
2. **Document 3, list:** `if doc in known` compares it with document 1 and with document 2.
3. **Document n, list:** up to n - 1 comparisons. If you add them all up, you get about n times n divided by 2.
4. **With the set,** it's always one look-up, no matter how many are in it. In total, that's n.

With 100,000 documents, that's about 5 billion comparisons against 100,000 look-ups, so perhaps minutes instead of a fraction of a second. And the only difference in the code is `known = set()` instead of `known = []`.

## 7. Measure, don't guess

People are surprisingly bad at guessing which part of a program is slow. So measure first. For small pieces of code, there's `timeit`:

```shell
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

## 8. In which order do you improve?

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

**How to read this diagram**

Read it from top to bottom. The numbers show the order in which it's worth trying something.

1. **Measure.** Where does the time go?
2. **The diamond:** is your program waiting for a model or a database? If yes, take the right way: fewer calls, a cache, packets, or several requests at once. A faster loop won't help you here.
3. **If it's calculating,** first look for a better data structure or a better algorithm. That often makes it a hundred times faster, and it costs nothing.
4. **Then NumPy or Pandas** instead of your own loops.
5. **Only at the end several processes.** With 8 cores, it becomes at most 8 times faster, and the code gets noticeably more complicated.
6. **Measure again.** Without the comparison, you don't know whether it helped.

In AI applications, by far the most time is nearly always spent waiting for the model. If the answer takes 3 seconds, it's not worth making a function faster that takes 2 milliseconds. Then other things help: a shorter answer, a smaller model, caching, and streaming, so that the first words appear at once.

## Worked example: making a slow job fast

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

- The first version is O(n^2), the second O(n). The more data there is, the larger the difference.
- `normalise` was called again and again for the same text. The second version does it once per text.
- **The results were compared.** A faster program that calculates something else isn't an improvement.
- No threads, no processes. The better data structure was enough. That's how it usually is.

## 9. Reading the complexity from the code

With these four patterns, you can determine the complexity of almost any code in an interview:

```python
def last(items):                  # O(1): the same work, whatever the size
    return items[-1]

def total(items):                 # O(n): one loop
    result = 0
    for item in items:
        result += item
    return result

def pairs(items):                 # O(n^2): a loop inside a loop
    return [(a, b) for a in items for b in items]

def steps_to_one(n):              # O(log n): the rest is halved each time
    steps = 0
    while n > 1:
        n //= 2
        steps += 1
    return steps

print(len(pairs(range(100))))     # 10000
print(steps_to_one(1_000_000))    # 19
```

- Loops one **after** the other are added up: O(n) + O(n) stays O(n), because constant factors don't count.
- Loops **inside** each other are multiplied.
- Look out for hidden loops: `x in my_list`, `my_list.index(x)`, `my_list.pop(0)` and `sum(...)` are all loops.
- Don't forget the memory. A set that remembers everything it has seen makes the program faster and needs O(n) memory for it. Mention this trade in an interview.

## How an AI Engineer uses this

In an application with a language model, the time is almost never lost in Python. A typical request looks like this:

| Step | Time | Worth optimising? |
|---|---|---|
| Check the input | 1 ms | No |
| Embedding of the question | 80 ms | With a cache for repeated questions |
| Search | 40 ms | Rarely |
| Model | 2,400 ms | **Yes:** a smaller model, a shorter prompt, streaming |
| Build the answer | 2 ms | No |

If you made your Python code twice as fast here, nobody would notice. With a prompt that's half as long, or with streaming, everybody does. So also measure **the whole thing** first, and only then look at the slowest part.

It's different with jobs that process large amounts of data, without a model call for each step. There, the choice between a list and a set can decide between hours and seconds.

## Common mistakes

- Believing that `del` frees memory immediately.
- A cache without a limit in a program that runs for weeks.
- `x in some_list` inside a loop.
- Optimising before measuring.

## Interview questions with answers

**Question 1: How does Python manage memory?**

**Answer:** Mainly through reference counting: each object knows how many references there are to it, and it's removed at zero. For cycles, in which objects refer to each other, there's also the garbage collector.

**Follow-up:** Can there be memory leaks in Python?

**Answer:** Yes, if references are kept without being needed, for example in a global dict or a cache without a limit. I'd look for them by comparing two snapshots with `tracemalloc`.

---

**Question 2: An endpoint takes 8 seconds. How do you proceed?**

**Answer:** First I measure where the time goes: embedding, search, model, own code. Usually it's the model. Then I check whether calls can run at the same time, whether something can be cached, and whether the answer or the prompt can be shorter. I use streaming so that the user sees something sooner. After each change, I measure again.

**Why it matters:** without measuring, people often improve the wrong part.

**Follow-up:** What do you measure for the users?

**Answer:** Not only the average, but also p95, and for streaming the time until the first word.

---

**Question 3: What's the complexity of `in` for a list, a set and a dict?**

**Answer:** O(n) for a list, and O(1) on average for a set and a dict, because of the hash table.

**Follow-up:** Is a set always faster?

**Answer:** For a single search, building the set costs O(n) as well, so nothing is gained. It pays off when I search several times. It also needs more memory, and the elements must be hashable.

---

**Question 4: Your service needs more memory every day. How do you find the cause?**

**Answer:** I first check whether something grows without a limit: a cache, a list of sessions, a history. Then I compare two snapshots with `tracemalloc` and see which line creates the additional objects.

**Why it matters:** Python frees memory automatically, but only for objects that nobody refers to any more. A global dict holds on to everything that's in it.

**Real example:** `@lru_cache(maxsize=None)` was on a function that received the whole question. Each new question stayed in memory forever. With `maxsize=10_000`, the problem was gone.

**Follow-up:** Why doesn't restarting every night count as a solution? **Answer:** It hides the symptom. With more users, the memory is full by noon.

## Quick revision

| Notation | 1,000 elements | 1,000,000 elements |
|---|---|---|
| O(1) | 1 step | 1 step |
| O(log n) | 10 | 20 |
| O(n) | 1,000 | 1,000,000 |
| O(n log n) | 10,000 | 20,000,000 |
| O(n^2) | 1,000,000 | 1,000,000,000,000 |

The order when improving: measure, better algorithm, better data structure, cache, finished libraries, and only then more computers.

## Quick self-check

1. What does `del x` do?
2. When is the garbage collector needed, although there's reference counting?
3. Your loop over 1,000 elements takes 1 second and is O(n^2). How long do 10,000 take?
4. What's the first step when a program is slow?

<details>
<summary>Answers</summary>

1. It removes the name. The object disappears when there are no more references.
2. When objects refer to each other in a circle.
3. About 100 seconds.
4. Measuring where the time goes.

</details>

## Resources

- [timeit](https://docs.python.org/3/library/timeit.html): measuring small pieces of code
- [The Python profilers](https://docs.python.org/3/library/profile.html): `cProfile` and `pstats`
- [tracemalloc](https://docs.python.org/3/library/tracemalloc.html): who needs the memory?
- [Time complexity of Python's types](https://docs.python.org/3/builtins/time-complexity.html): the table for list, dict and set

---

**Practise:** [the exercises for Topic 4](exercises/tasks.md) cover all the sub-topics of Performance and data.

**Previous:** [13: Threads, processes and the GIL](13_threads_processes_gil.md) · **Next:** [15: NumPy](15_numpy.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2003_professional_python/topic_04_performance_and_data/14_memory_and_speed.md)*
