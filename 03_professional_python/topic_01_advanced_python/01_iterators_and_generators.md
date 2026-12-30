# 1: Iterators and generators

**[Topic 1: Advanced Python](../README.md#topic-1-advanced-python)** · **Sub-topic 1 of 18** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [Working with coding agents (Git and the command line)](../../02_git_and_command_line/topic_03_working_like_a_team/08_coding_agents.md) · **Next:** [2: Decorators](02_decorators.md)

---

## Overview

What does `for` really do? And how can a program process a million documents without having them all in memory? The answer to both is the **iterator**, and **generators** are the easiest way to write one.

**After this sub-topic you can**

- explain what happens in a `for` loop, step by step
- write a generator with `yield`
- connect generators to a pipeline that processes any amount of data
- show an answer word by word, as chat applications do

**Why an AI Engineer needs it:** the streamed answer of a model is an iterator. Large datasets are read as one. And the embedding API that accepts 100 texts per call needs a generator that delivers batches.

## The big picture

You've written `for` hundreds of times. Now you'll look behind it, and you'll see why the same loop works for a list, a file, a dict and the streamed answer of a model.

```mermaid
flowchart LR
    F["for item in something"] --> L["list"]
    F --> D["dict"]
    F --> T["file"]
    F --> S["streamed answer"]
    F --> O["your own class"]
    L & D & T & S & O --> P["all follow the same<br/>small set of rules:<br/>the iterator protocol"]
```

**How to read this diagram**

On the left is a `for` loop, and in the middle are five completely different things that you can use it with.

1. **A list and a dict** are in memory.
2. **A file** is on the disk and is read line by line.
3. **A streamed answer** arrives over the network, word by word.
4. **Your own class** can do whatever you want.

Why can the same `for` deal with all of them? Because of the box on the right: all of them follow the same small set of rules, the iterator protocol. `for` doesn't ask "are you a list?". It only asks "can you give me the next element?".

This is why you can write a function that processes documents, and it works with a list in the test and with a huge file in operation.

## 1. What `for` really does

```python
chunks = ["Leave policy", "VPN setup"]

for chunk in chunks:
    print(chunk)
```

Python turns this into something like the following. You can write it yourself:

```python
walker = iter(chunks)              # 1. ask the list for an iterator
while True:
    try:
        chunk = next(walker)       # 2. ask for the next element
    except StopIteration:          # 3. there are none left
        break
    print(chunk)
```

```mermaid
sequenceDiagram
    participant F as for loop
    participant L as list
    participant I as iterator
    F->>L: iter(chunks)
    L-->>F: here's an iterator
    F->>I: next()
    I-->>F: "Leave policy"
    F->>I: next()
    I-->>F: "VPN setup"
    F->>I: next()
    I-->>F: StopIteration
    Note over F: the loop ends
```

**How to read this diagram**

Time runs from top to bottom. On the left is the `for` loop, in the middle the list `chunks`, and on the right a third participant that you usually don't see: the iterator.

1. **The loop asks the list for an iterator** with `iter(chunks)`. An iterator is like a bookmark that remembers how far you've read.
2. **The loop calls `next()`** and gets "Leave policy". That's the first round.
3. **It calls `next()` again** and gets "VPN setup". That's the second round.
4. **It calls `next()` a third time.** There's nothing left, so the iterator raises `StopIteration`.
5. **The loop catches this and ends.** You never see the error.

So `for` isn't magic. It's a repeated `next()` until `StopIteration` comes.

There are two different roles here, and interviewers like to ask about the difference:

- An **iterable** is something you can go through, such as a list. It can hand out an iterator. For this, it has the method `__iter__`.
- An **iterator** is the thing that remembers **where you are**. It has `__next__`, which gives the next element or raises `StopIteration` at the end.

Think of a video on a server. The video is the iterable. Each viewer has a player with their own position. That's the iterator. Many people can watch the same video at different places.

```python
first = iter(chunks)
second = iter(chunks)
print(next(first))      # Leave policy
print(next(first))      # VPN setup
print(next(second))     # Leave policy    has its own position
```

```mermaid
sequenceDiagram
    participant F as for loop
    participant L as list
    participant I as iterator
    F->>L: iter(list)
    L-->>F: here's an iterator
    F->>I: next()
    I-->>F: first element
    F->>I: next()
    I-->>F: second element
    F->>I: next()
    I-->>F: StopIteration
    Note over F: the loop ends
```

**How to read this diagram**

This is the same process in its general form. Use it to check yourself: cover the right half and say what comes next.

1. **Once at the beginning:** `iter(list)` returns an iterator.
2. **Then again and again:** `next()` returns one element.
3. **At the end:** `next()` raises `StopIteration`, and the loop ends.

From this follow the two roles that are asked about in interviews. The **list** is the iterable: it can hand out a new iterator at any time, so you can go through it as often as you like. The **iterator** is the one with the position. It only knows forwards, and when it's at the end, it stays there.

If you write your own class, these are the methods `__iter__` and `__next__`.

## 2. Why an iterator is empty after one round

```python
numbers = iter([1, 2, 3])
print(list(numbers))     # [1, 2, 3]
print(list(numbers))     # []
```

The iterator has arrived at the end and stays there. It can't go back. A list, on the other hand, creates a new iterator each time, so you can go through it as often as you like.

This causes a well-known bug. `map`, `filter`, `zip`, `enumerate`, open files and generators are all **iterators**:

```python
scores = map(float, ["0.8", "0.9"])
print(max(scores))              # 0.9
print(list(scores))             # []     already used up by max
```

If you need the values more than once, turn them into a list first: `scores = list(map(...))`.

```text
list [a, b, c]     every "for" gets a new pointer          ^ a  b  c      starts at the front again

iterator           there's only one pointer
                   first loop:    a  b  c ^                it's at the end now
                   second loop:            ^               nothing left
```

**How to read this diagram**

The `^` shows the position. Compare what happens when you start a second loop.

1. **With a list:** every `for` asks for a new iterator, and this one starts at the front again. You can go through the list a hundred times.
2. **With an iterator:** there's only one position. After the first loop, it's behind the last element. The second loop starts exactly there, finds nothing, and is finished at once.

The unpleasant thing is that there's no error message. The second loop simply does nothing.

A typical case: you count the documents of a generator with `len(list(docs))`, and after that you want to process them. The processing runs zero times, because the counting has already used everything up. If you need the data twice, store it in a list first.

## 3. Writing your own iterator

Suppose an API returns documents page by page. You want to write `for document in ...` without thinking about pages:

```python
FAKE_API = {1: ["d1", "d2"], 2: ["d3", "d4"], 3: ["d5"], 4: []}

class DocumentPages:
    def __init__(self):
        self.page = 0
        self.waiting = []

    def __iter__(self):
        return self

    def __next__(self):
        if not self.waiting:                       # nothing left from the last page
            self.page += 1
            self.waiting = list(FAKE_API[self.page])
            if not self.waiting:                   # an empty page means the end
                raise StopIteration
        return self.waiting.pop(0)

print(list(DocumentPages()))     # ['d1', 'd2', 'd3', 'd4', 'd5']
```

An iterator returns **itself** from `__iter__`. That's why you can use it directly in a `for` loop.

Now look at the same thing as a generator:

```python
def document_pages():
    page = 1
    while FAKE_API[page]:
        yield from FAKE_API[page]
        page += 1

print(list(document_pages()))    # ['d1', 'd2', 'd3', 'd4', 'd5']
```

Five lines instead of fifteen. A generator **is** an iterator. Python writes `__iter__`, `__next__` and `StopIteration` for you. So in practice you nearly always take the generator. You need the class if the object has to offer more, such as methods for pausing or for asking about the progress.

## 4. A class that can be gone through several times

If you want your own class to behave like a list, don't return `self`. Create a **new** iterator each time. The simplest way is `yield` directly in `__iter__`:

```python
class Conversation:
    def __init__(self, texts):
        self.texts = texts

    def __iter__(self):
        for number, text in enumerate(self.texts, start=1):
            yield f"{number}: {text}"

talk = Conversation(["Hi", "What is RAG?"])
print(list(talk))     # ['1: Hi', '2: What is RAG?']
print(list(talk))     # ['1: Hi', '2: What is RAG?']    works again
```

## 5. Useful details

```python
walker = iter(["only one"])
print(next(walker, "nothing"))     # only one
print(next(walker, "nothing"))     # nothing       a default instead of an error

# the first hit that matches, or None
hits = [("a", 0.4), ("b", 0.8), ("c", 0.9)]
print(next((name for name, score in hits if score > 0.7), None))    # b
```

The last form is very practical. It stops at the first hit instead of checking all of them.

## 6. The problem: everything at once

You want to process a file with 2 million documents. This is how you've done it so far:

```python
def load_all(count):
    documents = []
    for number in range(count):
        documents.append(f"document {number}")
    return documents
```

This function creates **all** the documents, puts them in a list, and only then gives you the list. With 2 million long texts, your memory is full before you've processed the first one. And if you only wanted to look at the first five, you've waited for nothing.

**A list needs memory for all its elements, a generator only for one at a time:**

```text
elements       list      generator

    1,000      9 KB      200 bytes    |
   10,000     85 KB      200 bytes    |
  100,000    801 KB      200 bytes    #####
1,000,000    8.4 MB      200 bytes    ##################################################

The bars show the list. The generator stays at 200 bytes, so its bar would be invisible.
Memory of the list object alone, without its elements, measured with sys.getsizeof.
```

**How to read this diagram**

The table compares how much memory a list and a generator need, for four sizes. The bars on the right are the list.

1. **1,000 elements:** the list needs 9 KB. Nobody notices that.
2. **100,000 elements:** 801 KB.
3. **1,000,000 elements:** 8.4 MB, and that's only the list itself, without the texts in it.
4. **The generator:** 200 bytes in every line. It doesn't store the elements. It only knows how to calculate the next one.

Real documents are much bigger than numbers. A million passages with 2 KB each are about 2 GB. A small server would be terminated because of this, and with a generator it doesn't matter how many there are.

## 7. `yield`: one at a time

```python
def load_one_by_one(count):
    for number in range(count):
        print(f"  (loading {number})")
        yield f"document {number}"

for document in load_one_by_one(3):
    print("processing", document)
```
Output:
```
  (loading 0)
processing document 0
  (loading 1)
processing document 1
  (loading 2)
processing document 2
```

Look at the order. Loading and processing **alternate**. At no time is there more than one document in memory.

The word that does this is `yield`. Compare it with `return`:

- `return` gives back a value, and the function is **finished**. All its variables are gone.
- `yield` gives back a value, and the function is **paused**. It remembers where it was. The next time a value is needed, it continues from there.

A function with `yield` in it is called a **generator function**. When you call it, it doesn't run at all at first. You get a **generator**, an object that delivers values when asked:

```python
documents = load_one_by_one(3)
print(type(documents))      # <class 'generator'>
print(next(documents))      # "(loading 0)" is printed first, then: document 0
print(next(documents))      # continues: document 1
```

`next(...)` asks for the next value. A `for` loop does nothing else: it keeps calling `next` until there are no more.

```mermaid
sequenceDiagram
    participant L as for loop
    participant G as generator
    L->>G: next value, please
    Note over G: runs until yield
    G-->>L: first value, then pauses
    L->>G: next value, please
    Note over G: goes on after the yield
    G-->>L: second value, then pauses
    L->>G: next value, please
    G-->>L: finished (StopIteration)
```

**How to read this diagram**

On the left is the loop, and on the right the generator. Watch who's working and who's waiting.

1. **The loop asks for the next value.** The generator runs until it reaches `yield`.
2. **It returns the first value and pauses.** Its variables are kept, and the position in the code too.
3. **The loop works with the value.** During this time, the generator stands still.
4. **The loop asks again.** The generator goes on right **after** the `yield`, not from the beginning.
5. **At some point, the function is at its end.** Then `StopIteration` comes, and the loop ends.

This is the difference from `return`: `return` ends the function, and all its variables are gone. `yield` only makes a pause.

## 8. A generator can only be used once

This is the trap that everybody falls into:

```python
def numbers():
    yield 1
    yield 2
    yield 3

values = numbers()
print(sum(values))    # 6
print(sum(values))    # 0   it's empty now!
```

After the first pass, the generator is used up. There's no error, just nothing more. If you need the values several times, either call the function again (`numbers()`) or turn it into a list once with `list(numbers())`.

## 9. Generator expressions

You know list comprehensions from [Comprehensions](../../01_python_basics/topic_03_data_and_errors/09_comprehensions.md). With round brackets instead of square ones, you get a generator:

```python
import sys

as_list = [n * n for n in range(100_000)]
as_generator = (n * n for n in range(100_000))

print(sys.getsizeof(as_list) > 500_000)        # True, more than half a megabyte
print(sys.getsizeof(as_generator) < 500)       # True, a few hundred bytes at most

print(sum(n * n for n in range(100_000)))      # no extra brackets needed inside sum()
```

The list contains all 100,000 results. The generator only contains the instructions for calculating them. For `sum`, `max`, `any` and `all`, a generator is usually the better choice, because they only need one value at a time anyway.

## 10. Pipelines: connecting generators

This is where it gets really useful for AI work. Every step takes documents from the previous one and passes them on:

```python
def read_lines(lines):
    for line in lines:
        yield line.strip()

def skip_empty(lines):
    for line in lines:
        if line:
            yield line

def add_length(lines):
    for line in lines:
        yield {"text": line, "chars": len(line)}

raw = ["  Leave policy  ", "", "VPN guide", "   "]
pipeline = add_length(skip_empty(read_lines(raw)))

for item in pipeline:
    print(item)
# {'text': 'Leave policy', 'chars': 12}
# {'text': 'VPN guide', 'chars': 9}
```

Each document travels through all the steps before the next one is even read. You can put 50 GB through this with almost no memory. And every step is a small function that you can test on its own.

A file opened with `open(...)` already works like this. `for line in file:` reads one line at a time.

```mermaid
flowchart LR
    F["file"] -->|"one line"| A["read"] -->|"one document"| B["clean"] -->|"one document"| C["filter"] -->|"one document"| D["store"]
    D -.->|"next one, please"| C
    C -.-> B
    B -.-> A
```

**How to read this diagram**

The arrows with a line show the way of the data: from the file through "read", "clean" and "filter" to "store". The dotted arrows go backwards, and that's where it really starts.

1. **"store" asks for the next document.**
2. **"filter" doesn't have one, so it asks "clean",** and that asks "read".
3. **"read" reads a line from the file** and hands it over.
4. **The document moves to the right** through all the steps. If the filter throws it away, it asks for another one immediately.

The last step pulls. Only when it asks for the next document do the others start working. So there's never more than one document on the way, even if the file contains ten million.

You can also stop early: if you only want the first 100 documents, the rest of the file is never read.

## 11. Batches

Many embedding services accept, for example, 96 texts in one call. That's much faster than 96 separate calls. So you need a function that cuts a stream into groups:

```python
def batched(items, size):
    batch = []
    for item in items:
        batch.append(item)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:                 # don't forget the leftover!
        yield batch

for batch in batched(["a", "b", "c", "d", "e"], size=2):
    print(batch)
# ['a', 'b']
# ['c', 'd']
# ['e']
```

The last two lines get forgotten very often. Then the last few documents are missing from the index, and nobody notices, because there's no error message. If you ever write a batch function, always test it with a number that **doesn't** divide evenly.

Python has had this built in since version 3.12: `itertools.batched(items, 2)`. It returns tuples instead of lists. Still, write it yourself once. It's a popular interview question.

```text
stream:    d1  d2  d3  d4  d5  d6  d7        batch size 3

           [d1 d2 d3]   [d4 d5 d6]   [d7]
            1 call       1 call       1 call, the rest must not be forgotten
```

**How to read this diagram**

The upper line is a stream of seven documents. Below it, they're divided into packets of three.

1. **The first packet:** d1, d2 and d3. As soon as it's full, it's sent off in one call.
2. **The second packet:** d4, d5 and d6.
3. **The third packet:** only d7. It never gets full, because nothing else comes.

So three calls are made instead of seven. With embeddings, this makes a large difference, because the way over the network is often longer than the calculation itself.

**The usual mistake** is in the last line. If your code only sends a packet when it's full, d7 is never sent. So after the loop, you need an `if batch: yield batch`. And test it with a number that doesn't divide evenly, such as 7 and not 6.

## 12. Streaming: why an answer appears word by word

When a chatbot types its answer in front of your eyes, there's a generator behind it. The model produces one piece after the other, and every piece is passed on immediately:

```python
import time

def fake_stream(answer):
    for word in answer.split():
        time.sleep(0.01)          # the model is "thinking"
        yield word + " "

full_text = ""
for piece in fake_stream("RAG looks things up first"):
    print(piece, end="", flush=True)
    full_text += piece
print()
print(len(full_text.split()), "words")   # 5 words
```

- `end=""` prevents a new line after every piece.
- `flush=True` makes it appear immediately instead of being collected first.
- `full_text` collects the pieces, because you'll need the complete answer afterwards for the conversation history.

The real libraries work in the same way: `for chunk in client.stream(...)`. When you use them, you'll recognise the pattern.

## 13. `yield from`

If a generator wants to pass on everything from another one, there's a short form:

```python
def all_documents(sources):
    for source in sources:
        yield from source         # same as: for item in source: yield item

print(list(all_documents([["d1", "d2"], ["d3"]])))   # ['d1', 'd2', 'd3']
```

## 14. When a generator isn't the right choice

| You need to | Take |
|---|---|
| go through the data once | a generator |
| go through it several times | a list |
| know the length, or take element 17 | a list |
| sort | a list, because sorting needs all the elements |
| process more than fits into memory | a generator |

A generator also delays errors. This surprises many people:

```python
def read_numbers(texts):
    for text in texts:
        yield int(text)

numbers = read_numbers(["1", "two", "3"])      # no error here
print(next(numbers))                             # 1
try:
    next(numbers)
except ValueError as error:
    print("now:", error)      # now: invalid literal for int() with base 10: 'two'
```

The error appears where the element is **used**, and not where the generator was created. If a traceback points to a harmless `for` loop, look into the generator behind it.

## How an AI Engineer uses this

Here's a pipeline that prepares documents for a vector database. No step waits for the one before it to finish, so the memory needed stays the same for 10 documents or 10 million.

```python
from collections.abc import Iterable, Iterator

def clean(texts: Iterable[str]) -> Iterator[str]:
    for text in texts:
        text = " ".join(text.split())
        if text:
            yield text

def chunk_by_words(texts: Iterable[str], size: int) -> Iterator[str]:
    for text in texts:
        words = text.split()
        for start in range(0, len(words), size):
            yield " ".join(words[start:start + size])

def in_batches(items: Iterable[str], size: int) -> Iterator[list[str]]:
    batch = []
    for item in items:
        batch.append(item)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:
        yield batch

raw = ["  Employees get 24 days   of leave. ", "", "Use the VPN when working remotely."]
for batch in in_batches(chunk_by_words(clean(raw), size=4), size=2):
    print(batch)
# ['Employees get 24 days', 'of leave.']
# ['Use the VPN when', 'working remotely.']
```

Instead of printing, you'd send each batch to the embedding API here. In a real project, `raw` would be a generator too, one that reads the files one by one.

## Common mistakes

- Using a generator twice and wondering why it's empty the second time.
- Forgetting the leftover in a batch function.
- Calling a generator function and expecting something to happen. Nothing runs until somebody asks for a value.
- Using the result of `map` or `zip` twice.
- Returning `self` from `__iter__` in a class that should be usable several times.
- Forgetting `StopIteration`, so that the loop never ends.
- Asking for `len(generator)`. It doesn't have a length, because nobody knows how many elements will come.

## Interview questions with answers

**Question 1: When do you use a generator instead of a list?**

**Answer:** When there's a lot of data and I only go through it once, or when the values arrive over time, such as the answer of a model. A generator holds only one value in memory.

**Why it matters:** For 5 million text passages, a list needs many gigabytes. A generator processes them one at a time, or in batches.

**Follow-up:** What are the disadvantages?

**Answer:** It can only be used once, it has no `len`, and you can't jump to a position. Errors also appear later, only when the value is requested.

---

**Question 2: What's the difference between an iterable and an iterator?**

**Answer:** An iterable can hand out an iterator and has `__iter__`. An iterator remembers the position and has `__next__` as well as `__iter__`, which returns itself. A list is an iterable, `iter(list)` is an iterator.

**Why it matters:** an iterable such as a list can be gone through many times, an iterator only once. This explains why the second loop over a generator is empty.

**Follow-up:** Is a generator an iterable or an iterator?

**Answer:** Both. Every iterator is also an iterable.

---

**Question 3: How would you make a paginated API usable with a `for` loop?**

**Answer:** With a generator that loads a page, returns its elements with `yield from`, and continues until there's no next page. The caller doesn't see the pages.

**Why it matters:** the next page is only loaded when it's needed. If the caller stops after 10 elements, the other pages are never requested.

**Follow-up:** What do you have to watch out for?

**Answer:** A limit on the number of pages, a retry for each page, and that the end is recognised reliably. Otherwise, the loop runs forever.

---

**Question 4: What's the difference between `yield` and `return`?**

**Answer:** `return` ends the function and gives one value back. `yield` gives a value back and pauses the function. With the next `next()`, it continues at exactly this point, with all its variables.

**Why it matters:** This pausing is what makes streaming and processing large amounts of data possible.

**Real example:** A chat window shows the answer word by word. Behind it, there's a generator that passes on every piece as soon as it arrives from the model.

**Follow-up:** What happens with a `return` inside a generator? **Answer:** The generator ends, and the `for` loop stops.

### More questions, short answers

1. **`yield` vs `return`?** `return` ends the function. `yield` pauses it and continues at the same place when the next value is requested.
2. **List vs generator: when do you use which?** A generator for large or endless data and when you go through it once. A list when you need it several times, need its length or need access by position.
3. **What happens if you loop over a generator twice?** The second time, nothing comes out. It's used up.

## Quick revision

| Word | Meaning |
|---|---|
| Iterable | You can loop over it: list, dict, file, generator |
| Iterator | Delivers the next element with `next()` and remembers where it is |
| Generator | A function with `yield`. It creates an iterator |
| `StopIteration` | The signal that there's nothing more |
| `(x for x in xs)` | A generator expression |
| `yield from xs` | Pass on all the elements of `xs` |
| Used up | An iterator can be gone through only once |

## Quick self-check

1. `gen = (x for x in [1, 2])`. What does `list(gen)` give the first time, and what the second time?
2. How many batches does `batched(range(7), 3)` produce, and how long is the last one?
3. Which two methods does an iterator have?
4. Why does `list(zip(a, b))` give a result, and a second `list(...)` on the same `zip` object an empty list?
5. What does `next(iterator, None)` do at the end?

<details>
<summary>Answers</summary>

1. `[1, 2]` first, then `[]`, because the generator is used up.
2. Three batches. The last one has length 1.
3. `__iter__` and `__next__`.
4. `zip` returns an iterator, and it's used up after the first time.
5. It returns `None` instead of raising `StopIteration`.

</details>

## Resources

- [Iterators and generators](https://docs.python.org/3/tutorial/classes.html#iterators): the official tutorial, both on the same page
- [Functional programming HOWTO](https://docs.python.org/3/howto/functional.html#generators): generators explained in detail
- [itertools](https://docs.python.org/3/library/itertools.html): finished tools for iterators, see [05: collections, itertools and functools](../topic_02_standard_library/05_collections_itertools_functools.md)

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Advanced Python.

**Previous:** [Working with coding agents (Git and the command line)](../../02_git_and_command_line/topic_03_working_like_a_team/08_coding_agents.md) · **Next:** [2: Decorators](02_decorators.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2003_professional_python/topic_01_advanced_python/01_iterators_and_generators.md)*
