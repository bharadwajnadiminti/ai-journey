# 5: collections, itertools and functools

**[Topic 2: Standard library](../README.md#topic-2-standard-library)** · **Sub-topic 5 of 18** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [4: Type hints](../topic_01_advanced_python/04_type_hints.md) · **Next:** [6: Regular expressions](06_regular_expressions.md)

---

## Overview

Python comes with finished tools for counting, grouping, queues and combinations. They're faster than your own versions, they've been tested for decades, and everybody who reads your code knows them.

**After this sub-topic you can**

- count with `Counter` and group with `defaultdict`
- use a `deque` for the last n elements
- build batches, combinations and chains with `itertools`
- set arguments in advance with `partial`

**Why an AI Engineer needs it:** counting categories, grouping results by topic, keeping the last ten messages, trying out all the combinations of model and temperature: each of these is one line with the right tool. In a coding interview, `Counter` or `deque` saves you ten lines.

## Warm-up quiz (answer before reading on)

1. How do you count words with a normal dict?
2. What does `enumerate` do?
3. What's the difference between an iterable and an iterator?

<details>
<summary>Answers</summary>

1. `counts[word] = counts.get(word, 0) + 1`
2. It delivers the position as well as the element.
3. An iterable can hand out an iterator. The iterator remembers the position and is used up after one round.

</details>

## The big picture

Python comes with a large set of finished tools, the **standard library**. You don't have to install anything. Three areas are needed in nearly every AI project:

```mermaid
flowchart LR
    R["Raw text from<br/>PDFs and logs"] -->|"regular expressions<br/>find and clean"| C["Clean text"]
    C -->|"collections, itertools<br/>count, group, batch"| S["Structured data"]
    D["Timestamps from<br/>different countries"] -->|"datetime, zoneinfo"| S
    S --> A["Search index, report,<br/>evaluation"]
```

**How to read this diagram**

On the left, unordered raw material comes in, and on the right something usable comes out. Each arrow is labelled with the tool that does the work.

1. **Raw text from PDFs and logs** often contains double spaces, page numbers and broken lines. Regular expressions find and clean these.
2. **The clean text** is then counted, grouped and divided into packets, with `collections` and `itertools`.
3. **Timestamps from different countries** are brought to one common time with `datetime` and `zoneinfo`.
4. **The structured data** is the basis for a search index, a report or an evaluation.

All of these tools come with Python. You don't have to install anything.

It's worth knowing these tools for a second reason: in a coding interview, `Counter` or `deque` saves you ten lines and shows that you know the language.

## 1. Counter: counting things

```python
from collections import Counter

topics = ["billing", "login", "billing", "delivery", "billing", "login"]
counts = Counter(topics)

print(counts)                    # Counter({'billing': 3, 'login': 2, 'delivery': 1})
print(counts.most_common(2))     # [('billing', 3), ('login', 2)]
print(counts["refund"])          # 0      no KeyError!
print(counts.total())            # 6
```

A `Counter` is a dict that's specialised in counting. You can also add new values with `counts.update(more_topics)`, and calculate with counters:

```python
yesterday = Counter(billing=3, login=2)
today = Counter(billing=5, login=1)
print(today - yesterday)         # Counter({'billing': 2})   only what has increased
```

An AI Engineer uses this to see what users ask about most, which errors appear most often, or which words two texts have in common.

## 2. defaultdict: a dict that creates missing values

In [Dicts, tuples and sets](../../01_python_basics/topic_01_fundamentals/05_dicts_tuples_sets.md), you grouped with `setdefault`. This is clearer:

```python
from collections import defaultdict

chunks = [("hr.pdf", "leave"), ("it.pdf", "vpn"), ("hr.pdf", "notice period")]
by_file = defaultdict(list)
for file, text in chunks:
    by_file[file].append(text)

print(dict(by_file))     # {'hr.pdf': ['leave', 'notice period'], 'it.pdf': ['vpn']}
```

If you access a key that doesn't exist, `defaultdict` calls the function you gave it (here `list`) and stores the result. With `int`, you get 0, which is good for counting.

The catch: merely **looking** creates the key.

```python
if by_file["unknown.pdf"]:
    pass
print(len(by_file))      # 3     there's an extra entry now
```

So use `if "unknown.pdf" in by_file` for checking.

## 3. deque: adding and removing at both ends

A chatbot should only remember the last few messages:

```python
from collections import deque

history = deque(maxlen=3)
for text in ["one", "two", "three", "four"]:
    history.append(text)
print(list(history))     # ['two', 'three', 'four']
```

With `maxlen`, the oldest entry drops out by itself.

A `deque` (pronounced "deck") is also the right choice for a queue:

```python
queue = deque(["job1", "job2"])
queue.append("job3")
print(queue.popleft())   # job1
```

Why not a list? With `list.pop(0)`, all the other elements have to move up by one place. With 100,000 elements, that's 100,000 steps. `popleft` always needs just one. In coding interviews, you need this for breadth-first search (BFS).

**Taking the first element from a list moves all the others, a deque simply takes it:**

```text
list.pop(0)          all the others have to move: O(n)

          [m1] [m2] [m3] [m4] [m5] [m6]
           |
           v
          out  <--  <--  <--  <--  <--       five moves
          [m2] [m3] [m4] [m5] [m6]


deque.popleft()      only the first one is taken: O(1)

          [m1] [m2] [m3] [m4] [m5] [m6]
           |
           v
          out                                no moves
               [m2] [m3] [m4] [m5] [m6]
```

**How to read this diagram**

You have six messages and want to remove the oldest one, m1. The upper half shows a list, and the lower half a deque.

1. **List, `pop(0)`:** m1 is taken out, and there's a gap at the front. In a list, there mustn't be any gaps, so all the others move one place to the left. That's five moves here. With a million elements, it would be nearly a million, for every single removal.
2. **Deque, `popleft()`:** m1 is taken out, and that's it. A deque is built in such a way that both ends can be reached directly.

That's what O(n) and O(1) mean: in the first case, the work grows with the number of elements, and in the second it always stays the same.

At the end of a list, `append` and `pop()` are also fast. Only the front is slow.

```text
deque(maxlen=3)

add m1      [ m1 ]
add m2      [ m1, m2 ]
add m3      [ m1, m2, m3 ]
add m4      [ m2, m3, m4 ]        m1 falls out on the left by itself
```

**How to read this diagram**

A deque with `maxlen=3` has room for three elements. Each line shows its content after another message has been added.

1. **m1, m2 and m3** go in one after the other. Now it's full.
2. **m4 comes in on the right,** and at the same moment m1 falls out on the left. You don't have to write a line of code for this, and there's no error message.

This is exactly what you need for a chat with a limited memory: the model should only see the last few messages, so that the prompt doesn't get longer and more expensive with every question.

**Be careful in one case:** if the system message is the first one in the deque, it also falls out at some point. So keep it separately and put it at the front when you build the prompt.

## 4. namedtuple and dataclass

```python
from collections import namedtuple

Hit = namedtuple("Hit", ["document", "score"])
hit = Hit("hr.pdf", 0.9)
print(hit.document, hit[1])     # hr.pdf 0.9
```

It's a tuple whose fields have names. You'll meet it in older code. For new code, a dataclass is usually better, because it has type hints and methods ([Dataclasses](../../01_python_basics/topic_04_oop/14_dataclasses.md)).

## 5. itertools: tools for loops

```python
from itertools import batched, chain, combinations, groupby, islice, product

print(list(batched(["a", "b", "c", "d", "e"], 2)))    # [('a', 'b'), ('c', 'd'), ('e',)]
print(list(chain(["a"], ["b", "c"])))                 # ['a', 'b', 'c']
print(list(islice(range(1_000_000), 3)))              # [0, 1, 2]
print(list(product(["small", "large"], [0.0, 0.7])))
# [('small', 0.0), ('small', 0.7), ('large', 0.0), ('large', 0.7)]
print(list(combinations(["A", "B", "C"], 2)))         # [('A', 'B'), ('A', 'C'), ('B', 'C')]
```

What an AI Engineer uses them for:

| Tool | What it does | Use |
|---|---|---|
| `batched` | Groups of n (Python 3.12 and newer) | Send texts to an embedding API |
| `chain` | One after the other | Go through several files as if they were one |
| `islice` | Only the first n | Test a huge file with 100 lines |
| `product` | Every combination | Try all models with all temperatures |
| `combinations` | All pairs | Compare every model with every other one |
| `groupby` | Groups neighbours | See the trap below |

All of them deliver their elements one at a time, like a generator. So they work with data that wouldn't fit into memory.

**The trap with `groupby`:** it only groups elements that are **next to each other**. So you have to sort by the same key first:

```python
rows = [("hr", 1), ("it", 2), ("hr", 3)]
print([key for key, _ in groupby(rows, key=lambda r: r[0])])             # ['hr', 'it', 'hr']
print([key for key, _ in groupby(sorted(rows), key=lambda r: r[0])])     # ['hr', 'it']
```

In most cases, `defaultdict(list)` is simpler.

## 6. functools: tools for functions

`lru_cache` and `wraps` are in [02: Decorators](../topic_01_advanced_python/02_decorators.md). Two more are worth knowing.

`partial` creates a new function in which some arguments are already filled in:

```python
from functools import partial, reduce

def ask(prompt, model, temperature):
    return f"{model}/{temperature}: {prompt}"

ask_strict = partial(ask, model="large", temperature=0.0)
print(ask_strict("What is RAG?"))     # large/0.0: What is RAG?
```

It's practical when a library expects a function with one argument, and yours has three.

`reduce` combines all elements step by step into one value:

```python
print(reduce(lambda a, b: a | b, [{"a": 1}, {"b": 2}, {"c": 3}]))    # {'a': 1, 'b': 2, 'c': 3}
```

For adding up, use `sum`. `reduce` quickly gets hard to read, so a normal loop is often the better choice.

## 7. Which tool for which problem?

```mermaid
flowchart TD
    Q["What do you need?"] --> C["how often does<br/>each one occur?"] --> C1["Counter"]
    Q --> G["collect several values<br/>for each key"] --> G1["defaultdict(list)"]
    Q --> D["only the last n,<br/>or a queue"] --> D1["deque(maxlen=n)"]
    Q --> P["all combinations"] --> P1["itertools.product"]
    Q --> B["packets of n"] --> B1["itertools.batched"]
    Q --> H["go through several lists<br/>one after the other"] --> H1["itertools.chain"]
```

**How to read this diagram**

Start on the left and look for the sentence that describes your problem. To the right of it is the tool.

1. **How often does each one occur?** `Counter`. Example: which error message is the most common in the log?
2. **Collect several values for each key:** `defaultdict(list)`. Example: all passages of each document.
3. **Only the last n, or a queue:** `deque(maxlen=n)`. Example: the last ten messages.
4. **All combinations:** `itertools.product`. Example: 3 models times 4 prompts is 12 test runs.
5. **Packets of n:** `itertools.batched`. Example: always send 100 texts at a time to the embedding model.
6. **Go through several lists one after the other:** `itertools.chain`, without joining them in memory.

You could build each of these with a loop. But the ready-made ones are shorter, tested, and every colleague knows them.

## 8. Counters can calculate

You can add and subtract counters. That's useful when you compare two runs:

```python
from collections import Counter

last_week = Counter({"wrong source": 12, "too long": 5, "refused": 1})
this_week = Counter({"wrong source": 4, "too long": 9})

print(last_week + this_week)
# Counter({'wrong source': 16, 'too long': 14, 'refused': 1})

print(this_week - last_week)        # Counter({'too long': 4})

change = {k: this_week[k] - last_week[k] for k in last_week | this_week}
print(change)                       # {'wrong source': -8, 'too long': 4, 'refused': -1}
```

Be careful with `-`: only the positive results are kept. So the second result shows only what got **worse**. If you want all the changes, calculate them yourself as in the last step.

The method `.total()` gives you the sum of all counts, and with it you get shares:

```python
for reason, count in this_week.most_common():
    print(f"{reason}: {count / this_week.total():.0%}")
# too long: 69%
# wrong source: 31%
```

## How an AI Engineer uses this

You have the results of an evaluation and want to know where the application is weak. Three tools from this sub-topic, and the report is finished:

```python
from collections import Counter, defaultdict
from itertools import product

results = [
    {"topic": "leave", "model": "small", "ok": True},
    {"topic": "leave", "model": "small", "ok": False},
    {"topic": "vpn", "model": "small", "ok": False},
    {"topic": "leave", "model": "large", "ok": True},
    {"topic": "vpn", "model": "large", "ok": True},
]

by_group = defaultdict(list)
for r in results:
    by_group[r["model"], r["topic"]].append(r["ok"])

for model, topic in product(["small", "large"], ["leave", "vpn"]):
    values = by_group[model, topic]
    print(f"{model:<6} {topic:<6} {sum(values)}/{len(values)}")
# small  leave  1/2
# small  vpn    0/1
# large  leave  1/1
# large  vpn    1/1

print(Counter(r["topic"] for r in results if not r["ok"]).most_common(1))
# [('leave', 1)]
```

The key of the `defaultdict` is a tuple of model and topic. This way, you group by two things at once without needing nested dicts.

## Common mistakes

- `groupby` without sorting first.
- Checking a key in a `defaultdict` with square brackets, and creating it by doing so.
- `list.pop(0)` in a long loop.
- Converting a huge `product` into a list. 10 models × 10 prompts × 1,000 questions are 100,000 calls. Check the number before you start, because each of them costs money.

## Interview questions with answers

**Question 1: Which data structure do you use for the last n messages of a chat?**

**Answer:** `collections.deque(maxlen=n)`. When a new message comes in, the oldest drops out by itself. Adding and removing at both ends takes constant time.

**Follow-up:** Is the number of messages a good limit for a chatbot?

**Answer:** Only as a first version. The model has a limit on tokens, not on messages. It's better to remove the oldest messages until the tokens fit, and to always keep the system message.

---

**Question 2: What's the difference between a dict, a defaultdict and a Counter?**

**Answer:** With a dict, a missing key raises a `KeyError`. A `defaultdict` creates a default value and stores it. A `Counter` returns 0 for missing keys without storing them, and offers `most_common`.

**Follow-up:** How would you find the k most frequent words in a text?

**Answer:** `Counter(words).most_common(k)`. Counting is O(n). For a small k, `most_common` uses a heap internally, so it doesn't have to sort everything.

---

**Question 3: What's `functools.partial`, and when do you use it?**

**Answer:** It creates a new function in which some arguments are already set. `partial(ask, model="small")` can then be called with only the question.

**Why it matters:** Many functions, such as `map` or `run_in_executor`, expect a function with one argument, while yours has three.

**Real example:** `score_answer(answer, expected, tolerance)` is to be applied to a whole list with the same tolerance. `partial(score_answer, tolerance=0.01)` makes a suitable function out of it.

**Follow-up:** Why not a lambda? **Answer:** It also works. `partial` can be passed to other processes, a lambda can't, and it has no trap with late binding in loops.

---

**Question 4: How do you find the most frequent words in a very large file?**

**Answer:** I go through the file line by line and update a `Counter` with the words of each line. In the end, `most_common(10)`.

**Why it matters:** Only the different words are in memory and never the whole file.

**Real example:** That's how you find the terms that appear most often in support messages, in order to create a glossary for the assistant.

**Follow-up:** What's the time complexity? **Answer:** Counting is O(n) for n words. `most_common(k)` uses a heap and doesn't have to sort everything.

## Quick revision

| Tool | Example |
|---|---|
| `Counter(items).most_common(3)` | The three most frequent |
| `defaultdict(list)` | `groups[key].append(value)` without checking |
| `deque(maxlen=10)` | Keeps the last 10 automatically |
| `chain(a, b)` | One after the other |
| `product(a, b)` | Every combination |
| `batched(items, 100)` | Packets of 100 |
| `partial(f, x=1)` | `f` with an argument already set |

## Quick self-check

1. What does `Counter("banana")["x"]` return?
2. Why is `deque.popleft()` better than `list.pop(0)`?
3. Which condition does `groupby` need?
4. What does `Counter(a=1) - Counter(a=3)` give?

<details>
<summary>Answers</summary>

1. `0`.
2. It takes the same time regardless of the length. With the list, all the elements have to move up.
3. The data has to be sorted by the same key.
4. An empty Counter. Only positive counts are kept.

</details>

## Resources

- [collections](https://docs.python.org/3/library/collections.html): `Counter`, `defaultdict`, `deque`, `namedtuple`
- [itertools](https://docs.python.org/3/library/itertools.html): all the tools, with recipes at the end of the page
- [functools](https://docs.python.org/3/library/functools.html): `partial`, `reduce`, `lru_cache`

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Standard library.

**Previous:** [4: Type hints](../topic_01_advanced_python/04_type_hints.md) · **Next:** [6: Regular expressions](06_regular_expressions.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2003_professional_python/topic_02_standard_library/05_collections_itertools_functools.md)*
