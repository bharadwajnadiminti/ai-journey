# 18: Python interview preparation

**[Topic 5: Project and interviews](../README.md#topic-5-project-and-interviews)** · **Sub-topic 18 of 18** · [All topics](../README.md) · [Exercises for Topic 5](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [17: Mini project: an evaluation tool](17_mini_project.md) · **Next:** [SQL from zero (SQL and databases)](../../04_sql_and_data/topic_01_sql_queries/00_sql_from_zero.md)

---

## Overview

This page collects what's asked in Python interviews for AI Engineers. Each question has its answer directly below it.

**How to use it:**
- Cover the answer, say your own **out loud**, and only then compare. Reading along feels like knowing, but it isn't.
- Aim for 30 to 60 seconds: first the short answer, then the reason, then an example from your own work.
- For the coding problems, set a timer for 20 minutes before you open the solution.

---

## The big picture

```mermaid
flowchart LR
    A["Fundamentals<br/>'What's the difference<br/>between...?'"] --> B["Coding<br/>20 to 40 minutes,<br/>talking while you write"]
    B --> C["Practical Python<br/>async, tests, errors,<br/>structure"]
    C --> D["AI context<br/>'How would you build...?'"]
```

**How to read this diagram**

These are the four groups of questions that you can expect in a Python interview. Read them from left to right, from easy to demanding.

1. **Fundamentals:** short questions, such as "What's the difference between a list and a tuple?".
2. **Coding:** 20 to 40 minutes. You write code and talk at the same time.
3. **Practical Python:** async, tests, dealing with errors, the structure of a project.
4. **AI context:** "How would you build a search for our documents?" There's no single right answer here. They want to hear how you weigh things up.

You can prepare for the first group by learning. For the last two, you need something you've built yourself, because the follow-up questions go into detail: "What went wrong?" or "Why did you do it like this?"

The first group is about whether you know the language. The last two are about whether you've really worked with it. That's why a real example is worth more than a perfect definition.

---

## Part A: Fundamentals

**1. Is Python compiled or interpreted?**

Both. The source text is first translated into bytecode, and the interpreter then runs this. Unlike C, you don't get a program that runs directly on the processor.

**2. What does "dynamically typed" and "strongly typed" mean?**

Dynamically: the type belongs to the value, not to the name, and it's checked while the program is running. Strongly: Python doesn't mix types silently. `"5" + 1` is a `TypeError`. In JavaScript, it would be `"51"`.

**3. Which types are mutable?**

`list`, `dict`, `set` and normally objects of your own classes. Immutable are `int`, `float`, `bool`, `str`, `tuple`, `frozenset`, `bytes` and `None`.

**4. What does this print, and why?**

```python
def add(item, items=[]):
    items.append(item)
    return items

print(add(1))      # [1]
print(add(2))      # [1, 2]
```

The default list is created once, when the function is defined. All calls share it. Correct: `items=None` and create a new list inside.

**5. And this?**

```python
functions = [lambda: n for n in range(3)]
print([f() for f in functions])            # [2, 2, 2]

fixed = [lambda n=n: n for n in range(3)]
print([f() for f in fixed])                # [0, 1, 2]
```

The function doesn't remember the value of `n` but the **variable**. It's only looked up at the call, and by then it's 2. This is called **late binding**. A default value is calculated immediately, so `n=n` captures the current value.

**6. And this?**

```python
grid = [[0] * 3] * 2
grid[0][0] = 1
print(grid)        # [[1, 0, 0], [1, 0, 0]]
```

`* 2` doesn't copy the inner list. It's the same one twice. Correct: `[[0] * 3 for _ in range(2)]`.

**7. What's the difference between `is` and `==`?**

`==` compares the value, `is` the identity. Use `is` only for `None`.

**8. Shallow or deep copy?**

Shallow copies only the outer container, and the contents are shared. Deep copies everything. With a list of dicts, such as chat messages, this makes a difference.

**9. How does a dict work?**

As a hash table. The hash of the key leads to the storage place, so access is O(1) on average. Keys have to be hashable. The order in which they were added is kept.

**10. What's a generator, and when do you use it?**

A function with `yield`. It pauses after every value and holds only one in memory. I use it for large files, for paginated APIs, and for streaming answers.

**11. Explain decorators.**

A function that takes a function and returns a new one with additional behaviour. Typical uses are retry, timing, caching, and registering tools for an agent. With `functools.wraps`, the name and the docstring are kept.

**12. What does `with` do?**

It calls `__enter__` at the start and `__exit__` at the end, even if there was an error. This way, files and connections are closed safely.

**13. `*args` and `**kwargs`?**

They collect any number of positional and named arguments, as a tuple and as a dict. In a call, the stars unpack them.

**14. `@staticmethod`, `@classmethod` or a normal method?**

A normal method gets the object, a class method the class, and a static method neither. Class methods are used for alternative constructors such as `from_json`.

**15. What's the MRO?**

The order in which Python searches the classes for a method. `super()` calls the next one in this order.

**16. What's duck typing?**

Python doesn't ask "what type are you?" but "can you do that?". If an object has the method `generate`, it can be used as a model, regardless of its class. With `Protocol`, you can describe this for the type checker.

**17. What's a closure?**

An inner function that remembers variables of the outer one, even after that one has finished. Decorators are built on this.

**18. What's the difference between an exception and an error in the logic?**

An exception stops the program and shows where. An error in the logic gives a wrong result without any message. For the second kind, you need tests and evaluations.

---

## Part B: Practical Python

**19. Explain the GIL.**

Only one thread per process runs Python code at a time. Threads therefore help with waiting but not with calculating. For calculations, there are processes or NumPy. Since version 3.14, a separate variant without the GIL has been officially supported, but it isn't the default.

**20. async, threads or processes?**

Async for many simultaneous network calls, if the library supports it. Threads for libraries that block. Processes for heavy calculations.

**21. What happens if you use `time.sleep` in an async function?**

The whole event loop stops, for all users. Use `await asyncio.sleep(...)`, or for blocking libraries `await asyncio.to_thread(...)`.

**22. How do you limit the number of simultaneous calls?**

With an `asyncio.Semaphore`, together with a time limit and a retry for 429 and 5xx.

**23. Pydantic or dataclass?**

Pydantic for data from outside, because it's checked and converted at runtime. A dataclass for data within the program that I've created myself.

**24. How do you manage libraries?**

With a virtual environment for each project, `pyproject.toml` and a lock file, for example with `uv`. The lock file makes sure that the server gets the same versions as my computer.

**25. How do you test code that calls a model?**

The model is passed in from outside, and in the test I use a fake one. I test my own logic with fixed answers, including broken ones. I measure the quality of the real answers separately with an evaluation.

**26. How do you handle API keys?**

Never in the code or in Git. Locally in a `.env` file that's listed in `.gitignore`, and on the server from a service such as AWS Secrets Manager, or better still, through a role without a permanent key.

**27. A key has ended up on GitHub by mistake. What do you do?**

Revoke it **immediately** and create a new one. Deleting the commit isn't enough, because it was already public and has probably been copied. Then I check the logs for unauthorised use and set up a scan that prevents it next time.

**28. How do you find a memory leak?**

I compare two snapshots with `tracemalloc` and look at which lines are growing. The usual causes are global collections and caches without a limit.

**29. How do you find out why a program is slow?**

Measure first, with `cProfile` or, on a running server, `py-spy`. Then improve the largest item, and measure again.

**30. What do you look for in a code review?**

First, whether it's correct, including the special cases. Then tests, error handling, security (keys, user input), and readability. Formatting is done by a tool.

---

## Part C: Coding problems

### How to go about it

```mermaid
flowchart LR
    A["Step 1: Repeat the task,<br/>ask about special cases"] --> B["Step 2: Go through an<br/>example by hand"]
    B --> C["Step 3: Say the simple<br/>solution and its Big-O"]
    C --> D["Step 4: Improve it, then<br/>write the code"]
    D --> E["Step 5: Test it with the example<br/>and an empty input"]
```

**How to read this diagram**

These are the five steps for a coding task. Most people begin at step 4, and that's exactly the problem.

1. **Repeat the task in your own words** and ask about special cases: can the list be empty? Are there duplicates?
2. **Go through an example by hand.** You'll notice whether you've really understood the task.
3. **Say the simple solution and its Big-O.** For example: "Two loops, so O(n^2)." Now you have something that works.
4. **Improve it, and only then write the code.** "With a dict, I only need one loop."
5. **Test it** with your example and with an empty input, line by line, aloud.

Keep talking. The interviewer can only judge what they hear. A simple solution that works is worth more than a brilliant one that's half finished.

### Problem 1: Two numbers with a given sum

Given a list of numbers and a target. Return the positions of the two numbers that add up to it.
`[2, 7, 11, 15]` with the target 9 gives `(0, 1)`.

**Hint:** when you see 7, which number would you have had to see before?

<details>
<summary>Solution</summary>

The simple way compares every number with every other, so O(n^2). It's better to remember in a dict what you've already seen:

```python
def two_sum(numbers, target):
    seen = {}                              # number -> position
    for position, number in enumerate(numbers):
        missing = target - number
        if missing in seen:
            return seen[missing], position
        seen[number] = position
    return None

print(two_sum([2, 7, 11, 15], 9))      # (0, 1)
print(two_sum([3, 3], 6))              # (0, 1)
print(two_sum([1, 2], 10))             # None
```

O(n) time, O(n) memory. It's important to check first and store afterwards. Otherwise, a number could be combined with itself.

</details>

### Problem 2: Are the brackets correct?

`"{[()]}"` gives `True`, `"(]"` gives `False`. You need this idea to check whether the JSON of a model was cut off.

**Hint:** the bracket opened last has to be closed first. Which data structure works like that?

<details>
<summary>Solution</summary>

A stack: put things on top, and take them off from the top. In Python, that's a list with `append` and `pop`.

```python
def balanced(text):
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for char in text:
        if char in pairs.values():
            stack.append(char)
        elif char in pairs:
            if not stack or stack.pop() != pairs[char]:
                return False
    return not stack

print(balanced('{"items": [1, 2]}'))   # True
print(balanced("(]"))                  # False
print(balanced("(("))                  # False
print(balanced(""))                    # True
```

O(n). The last line, `return not stack`, is often forgotten. Without it, `"(("` would count as correct.

</details>

### Problem 3: Cut a text into overlapping chunks

`chunk("a b c d e", size=3, overlap=1)` gives `["a b c", "c d e"]`. This one is typical for AI interviews.

**Hint:** how far does the start move forward each time?

<details>
<summary>Solution</summary>

```python
def chunk(text, size, overlap=0):
    if size <= 0 or not 0 <= overlap < size:
        raise ValueError("size must be positive, and overlap smaller than size")
    words = text.split()
    chunks = []
    for start in range(0, len(words), size - overlap):
        chunks.append(" ".join(words[start:start + size]))
        if start + size >= len(words):
            break                          # the rest is already included
    return chunks

print(chunk("a b c d e", 3, 1))        # ['a b c', 'c d e']
print(chunk("a b", 5))                 # ['a b']
print(chunk("", 5))                    # []
```

Without the `break`, a last chunk could appear that's already completely contained in the one before.

**Follow-up:** Why an overlap at all? **Answer:** So that a sentence at the border doesn't lose its context. The price is more chunks, and therefore more memory and more cost.

</details>

### Problem 4: The k most similar documents

Given a question vector and many document vectors. Return the k best positions.

**Hint:** do you have to sort everything if you only want 3 out of a million?

<details>
<summary>Solution</summary>

```python
import heapq
import math

def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    lengths = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return dot / lengths if lengths else 0.0

def top_k(query, vectors, k):
    scored = ((cosine(query, vector), position) for position, vector in enumerate(vectors))
    return [position for score, position in heapq.nlargest(k, scored)]

print(top_k([1, 0], [[0, 1], [1, 0.1], [0.5, 0.5]], 2))    # [1, 2]
```

`heapq.nlargest` always keeps only the k best, so O(n log k) instead of O(n log n) for sorting. In practice, you'd use NumPy, and from about a million vectors on, a vector index.

</details>

### Problem 5: A cache that forgets the oldest

Write a class `LRUCache(capacity)` with `get(key)` and `put(key, value)`. When it's full, the entry that hasn't been used for the longest time is removed. Both must be O(1).

**Hint:** `OrderedDict` has `move_to_end` and `popitem(last=False)`.

<details>
<summary>Solution</summary>

```python
from collections import OrderedDict

class LRUCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self.data = OrderedDict()

    def get(self, key):
        if key not in self.data:
            return None
        self.data.move_to_end(key)         # just used
        return self.data[key]

    def put(self, key, value):
        self.data[key] = value
        self.data.move_to_end(key)
        if len(self.data) > self.capacity:
            self.data.popitem(last=False)  # the oldest

cache = LRUCache(2)
cache.put("a", 1)
cache.put("b", 2)
cache.get("a")
cache.put("c", 3)                          # b is removed, not a
print(cache.get("b"), cache.get("a"), cache.get("c"))    # None 1 3
```

**Follow-up:** And without `OrderedDict`? **Answer:** A dict together with a doubly linked list. The dict finds the entry, and the list knows the order.

</details>

### Problem 6: Longest stretch without a repeated character

`"abcabcbb"` gives `3` (`abc`).

**Hint:** a window with a left and a right edge. When does the left one have to move?

<details>
<summary>Solution</summary>

```python
def longest_unique(text):
    last_seen = {}
    left = 0
    best = 0
    for right, char in enumerate(text):
        if char in last_seen and last_seen[char] >= left:
            left = last_seen[char] + 1     # jump to behind the last occurrence
        last_seen[char] = right
        best = max(best, right - left + 1)
    return best

print(longest_unique("abcabcbb"))      # 3
print(longest_unique("abba"))          # 2
print(longest_unique(""))              # 0
```

O(n). This is the **sliding window** pattern. The condition `>= left` is needed for cases such as `"abba"`. Without it, the left edge would jump backwards.

</details>

### Problem 7: Retry with a growing waiting time

Write `call_with_retry(function, attempts, wait)`. Only `ConnectionError` is repeated, and the last error is passed on. This is a typical practical task.

**Hint:** how do you test it without really waiting? Pass `sleep` in as well.

<details>
<summary>Solution</summary>

```python
import time

def call_with_retry(function, attempts=3, wait=0.5, sleep=time.sleep):
    for attempt in range(1, attempts + 1):
        try:
            return function()
        except ConnectionError:
            if attempt == attempts:
                raise
            sleep(wait * 2 ** (attempt - 1))

waited = []
answers = iter([ConnectionError("busy"), ConnectionError("busy"), "ok"])

def unreliable():
    result = next(answers)
    if isinstance(result, Exception):
        raise result
    return result

print(call_with_retry(unreliable, sleep=waited.append), waited)    # ok [0.5, 1.0]
```

It's worth mentioning: a random addition (jitter), a maximum waiting time, and that actions such as payments mustn't simply be repeated.

</details>

### Problem 8: Evaluate the answers of a model

Given rows with `topic`, `expected` and `answer`. Return the accuracy for each topic, worst first. Upper and lower case and spaces shouldn't matter.

<details>
<summary>Solution</summary>

```python
from collections import defaultdict

def accuracy_by_topic(rows):
    totals = defaultdict(lambda: [0, 0])           # [correct, all]
    for row in rows:
        hit = row["answer"].strip().lower() == row["expected"].strip().lower()
        totals[row["topic"]][0] += hit
        totals[row["topic"]][1] += 1
    result = [(topic, correct / count, count) for topic, (correct, count) in totals.items()]
    return sorted(result, key=lambda entry: entry[1])

rows = [
    {"topic": "hr", "expected": "24", "answer": " 24"},
    {"topic": "it", "expected": "VPN", "answer": "proxy"},
    {"topic": "it", "expected": "Yes", "answer": "yes"},
]
print(accuracy_by_topic(rows))     # [('it', 0.5, 2), ('hr', 1.0, 1)]
```

`True` counts as 1 when adding. Return the number of rows as well. 100 percent of one question says nothing.

**Follow-up:** When isn't an exact comparison enough? **Answer:** For free text. Then you check for required facts, compare the meaning, or use a second model as a judge, and check that judge against human ratings.

</details>

### Practise these without a solution

These five are the exercises of this topic. The files with starting data and hints are in [exercises/tasks.md](exercises/tasks.md).

1. Group words that consist of the same letters: `["eat", "tea", "tan"]` becomes `[["eat", "tea"], ["tan"]]`.
2. Merge overlapping time ranges: `[[1, 3], [2, 6], [8, 10]]` becomes `[[1, 6], [8, 10]]`.
3. Trim a chat history so that it fits within a token limit. The system message always stays.
4. Flatten a nested dict: `{"a": {"b": 1}}` becomes `{"a.b": 1}`.
5. Read a JSONL file of any size and return the number of valid and broken lines, without loading it completely.

---

## Part D: Questions about AI applications

**31. Write down how you'd send 10,000 texts to an embedding API.**

First I remove duplicates and what's already in the cache. Then I form batches of the size that the provider allows. The batches run with async and a semaphore, with a time limit and a retry. I save each finished batch, so that the program can continue after a crash. At the end, I compare the number of vectors with the number of texts.

**32. How do you stream an answer to the browser?**

The library of the provider delivers the parts through an (async) generator. My function passes them on with `yield`, and FastAPI sends them as server-sent events. I have to take care of two cases: an error in the middle of the answer, and a user who closes the page. In the second case, the call to the model should be stopped too.

**33. How do you keep a chat history within the token limit?**

The system message always stays. I remove the oldest messages first, or summarise them with a small model. I keep room for the answer. A tool call and its result have to be removed together, because many APIs return an error otherwise.

**34. How do you make sure that an agent doesn't do anything dangerous?**

It only gets the tools it needs, and each of them checks its arguments and the user's permissions itself. Reading runs automatically. Deleting, paying or sending needs a person's approval. There's a limit on the number of steps and on the cost. And everything is logged. The prompt alone isn't a protection.

**35. Your application costs twice as much this month. What do you check?**

First, whether there are more requests or whether each one has become more expensive. Then the tokens per request, by function and by model: has the prompt grown, has the chat history become longer, are there more retries, has an agent run in circles? For this, the tokens of every call have to be logged from the start.

---

## Phrases that help

| Situation | What you can say |
|---|---|
| You need a moment | "Let me think about this for a moment." |
| The task is unclear | "Can the list be empty? Can there be duplicates?" |
| You start with the simple solution | "The straightforward way is O(n^2). I'll write down the better one straight away if that's all right." |
| You don't know something | "I haven't used that yet. From the name, I'd guess that... I'd look it up in the documentation." |
| You notice a mistake | "That's not right for an empty input. I'll fix it." |

Admitting that you don't know something is fine. Guessing with great confidence isn't. Experienced interviewers notice it, and after that they doubt your other answers as well.

---

## Checklist

- [ ] I can answer questions 1 to 30 out loud without looking.
- [ ] I've solved all eight problems without the solution, in under 20 minutes each.
- [ ] I can name the Big-O of each of my solutions.
- [ ] For each topic (async, tests, error handling), I have an example from my own work.
- [ ] I've done at least one practice interview with another person.

## Resources

- [NeetCode 150](https://neetcode.io/practice): coding problems sorted by pattern
- [Tech Interview Handbook](https://www.techinterviewhandbook.org/): how coding interviews work
- [Python FAQ: programming](https://docs.python.org/3/faq/programming.html): the official answers to many of the questions above

---

**Practise:** [the exercises for Topic 5](exercises/tasks.md) cover all the sub-topics of Project and interviews.

**Previous:** [17: Mini project: an evaluation tool](17_mini_project.md) · **Next:** [SQL from zero (SQL and databases)](../../04_sql_and_data/topic_01_sql_queries/00_sql_from_zero.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2003_professional_python/topic_05_python_project_and_interviews/18_interview_prep.md)*
