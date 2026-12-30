# 8: Recursion

**[Topic 3: Linked lists and recursion](../README.md#topic-3-linked-lists-and-recursion)** · **Sub-topic 8 of 16** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [7: Linked lists](07_linked_lists.md) · **Next:** [9: Trees, BFS and DFS](../topic_04_trees_and_heaps/09_trees.md)

---

## Overview

A function that calls itself with a smaller task. For many people, that feels like magic at first. It isn't: each call is an ordinary function call that waits until the next one has finished. In this sub-topic, you learn to **trust** recursion, instead of following it in your head. Trees, backtracking, graphs and dynamic programming depend on it.

**After this sub-topic you can**

- write base case and recursive step
- follow the call stack, and calculate its depth
- recognise when the same thing is being calculated several times
- turn recursion into a loop
- take apart nested data

**Why an AI Engineer needs it:** nested JSON, folders within folders, sections with subsections, agents that start further agents: all recursive structures. And text splitters are called "recursive" for a reason.

## 1. Two parts

```python
def total(numbers):
    if not numbers: return 0                        # base case: so small that the answer is clear
    return numbers[0] + total(numbers[1:])          # step: a little myself, the rest by the same function

print(total([4, 7, 2]))
```

```text
13
```

```mermaid
flowchart TD
    A["total([4, 7, 2])<br/>= 4 + ?"] --> B["total([7, 2])<br/>= 7 + ?"] --> C["total([2])<br/>= 2 + ?"] --> D["total([])<br/>= 0"]
    D -.->|"0"| C
    C -.->|"2"| B
    B -.->|"9"| A
```

**How to read this diagram**

`total` should add up a list. Each call only does a tiny part and asks the next one for the rest. First follow the solid arrows downwards.

1. **`total([4, 7, 2])`** says: 4 plus the total of the rest. I don't know that yet, so I ask.
2. **`total([7, 2])`** says: 7 plus the rest.
3. **`total([2])`** says: 2 plus the rest.
4. **`total([])`** knows the answer without asking: 0. That's the end, the **base case**.

Now follow the dotted arrows back up: 0, then 2, then 9, and at the top 4 + 9 = 13.

Downwards, everyone is waiting. Upwards, the answers come back.

If the base case were missing, it would go on downwards for ever, until Python stops with a `RecursionError`. So write the base case first.

**The leap of faith:** when writing, don't follow the calls down to the end. Assume that `total(numbers[1:])` already delivers the right thing, and only ask: "What do I make of it?" If the base case is right and each step gets smaller, everything is right. It's exactly like mathematical induction.

The three questions for each recursive function:

1. What does it return, **in one sentence**?
2. For which input is the answer immediately clear?
3. How do I get from the answer for the smaller one to my answer?

## 2. The call stack

Each call puts its variables on the stack. The depth costs memory, and Python stops at around 1,000:

```python
import sys

def depth(n): return 0 if n == 0 else 1 + depth(n - 1)

print("limit:", sys.getrecursionlimit(), "| 500 deep works:", depth(500))
try: depth(100_000)
except RecursionError as error: print("RecursionError:", str(error)[:32])
```

```text
limit: 1000 | 500 deep works: 500
RecursionError: maximum recursion depth exceeded
```

So `total` is a nice exercise but a bad function: with 10,000 numbers, it crashes. A loop doesn't. In addition, `numbers[1:]` copies each time, so O(n^2) in total.

**When recursion?** If the data themselves are nested (trees, folders, JSON) or if one branches (backtracking). There, the depth is small. **When a loop?** For everything that simply runs along.

```text
depth(3)

calling                                              returning
depth(3)   depth(3)   depth(3)   depth(3)            depth(3)   depth(3)   depth(3)   3
           depth(2)   depth(2)   depth(2)            depth(2)   depth(2)
                      depth(1)   depth(1)            depth(1)
                                 depth(0) = 0
                                 ^ here, 4 calls are open at the same time
```

**How to read this diagram**

Each column is a moment in time, and the calls that are open are stacked on top of each other. Read it from left to right.

1. **On the left, calling:** `depth(3)` calls `depth(2)`, and this one calls `depth(1)`. With every call, the stack grows by one.
2. **At the `^`:** `depth(0)` is reached. Now 4 calls are open at the same time, and each one remembers its own variables.
3. **On the right, returning:** one after the other is finished and disappears from the stack.
4. **At the end,** 3 is left as the result.

So recursion needs memory, even if you don't create a list. Python allows about 1,000 open calls. With a linked list with 10,000 nodes, a recursive solution therefore crashes, and a loop doesn't.

In an interview, say it like this: "O(n) memory because of the call stack." This is often forgotten.

## 3. Nested data

*Find all the texts in any JSON.* How deep it is, nobody knows beforehand. For recursion, no problem:

```python
def texts(data):
    if isinstance(data, str): return [data]
    if isinstance(data, dict): return [t for v in data.values() for t in texts(v)]
    if isinstance(data, list): return [t for v in data for t in texts(v)]
    return []                                        # numbers, None, True

answer = {"title": "Leave", "sections": [{"text": "30 days", "notes": ["from 2026", {"by": "HR"}]}, {"text": "Transfer", "page": 4}]}
print(texts(answer))

def deepest(data):
    if isinstance(data, dict): data = list(data.values())
    return 1 + max((deepest(x) for x in data), default=0) if isinstance(data, list) else 0

print("depth:", deepest(answer))
```

```text
['Leave', '30 days', 'from 2026', 'HR', 'Transfer']
depth: 5
```

Every kind of data gets its line. The lines with `dict` and `list` trust that `texts` does it right for the parts.

## 4. When the same thing is calculated twice

```python
from functools import cache

calls = 0
def fib(n):
    global calls; calls += 1
    return n if n < 2 else fib(n - 1) + fib(n - 2)

for n in (10, 20, 25):
    calls = 0; value = fib(n); print(f"fib({n}) = {value:6}, {calls:7,} calls")

@cache
def quick(n): return n if n < 2 else quick(n - 1) + quick(n - 2)
print("fib(90) with memory:", quick(90), "|", quick.cache_info().misses, "calculations")
```

```text
fib(10) =     55,     177 calls
fib(20) =   6765,  21,891 calls
fib(25) =  75025, 242,785 calls
fib(90) with memory: 2880067194370816120 | 91 calculations
```

`fib(3)` is calculated thousands of times. One line of `@cache` remembers the results, and O(2^n) becomes O(n). That's already **dynamic programming** ([14: Dynamic programming](../topic_06_dynamic_programming_and_greedy/14_dynamic_programming.md)). The condition: the function depends only on its arguments and changes nothing outside.

```mermaid
flowchart TD
    A["fib(5)"] --> B["fib(4)"]
    A --> C["fib(3)<br/>AGAIN"]
    B --> D["fib(3)"]
    B --> E["fib(2)<br/>AGAIN"]
    D --> F["fib(2)"]
    D --> G["fib(1)"]
    C --> H["fib(2)<br/>AGAIN"]
    C --> I["fib(1)"]
```

**How to read this diagram**

`fib(5)` needs `fib(4)` and `fib(3)`. Each box is a call, and the arrows show what it needs.

1. **On the left,** `fib(4)` calculates its way down through `fib(3)` and `fib(2)`.
2. **On the right,** `fib(3)` is calculated again from the beginning, although the left side has already done this.
3. **`fib(2)`** even appears three times.

With 5, that doesn't matter. But with each further step, the tree gets more than one and a half times as large. `fib(40)` already needs hundreds of millions of calls, and the actual results are only 40 different numbers.

With a memory, everything marked AGAIN is only looked up. Each number is calculated once. In Python, that's one line: `@cache` above the function.

This picture is the beginning of dynamic programming. When you see the same call twice in your drawing, you know that a memory is worth it.

## 5. Divide and conquer

*Power: x to the power of n.* Instead of multiplying n times: halve.

```python
def power(x, n):
    if n < 0: return 1 / power(x, -n)
    if n == 0: return 1
    half = power(x, n // 2)                          # calculate only once!
    return half * half * (x if n % 2 else 1)

def merge_sort(a):
    if len(a) < 2: return a
    mid = len(a) // 2
    left, right = merge_sort(a[:mid]), merge_sort(a[mid:])
    result, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]: result.append(left[i]); i += 1
        else: result.append(right[j]); j += 1
    return result + left[i:] + right[j:]

print(power(2, 10), power(2, -2), power(3, 5), merge_sort([5, 2, 9, 1, 5, 6]))
```

```text
1024 0.25 243 [1, 2, 5, 5, 6, 9]
```

`power(2, 1_000_000)` needs 20 calls instead of a million. Whoever writes `power(x, n // 2) * power(x, n // 2)` has lost everything: two calls, each halved, so O(n) again.

**Calculating the effort:** draw the tree of calls. Levels times work per level. Merge sort: log n levels, each with n: O(n log n). Fibonacci: two branches per call, n levels: O(2^n).

```text
merge_sort([5, 2, 9, 1])

            [5 2 9 1]
           /         \
       [5 2]         [9 1]          divide
       /   \         /   \
     [5]   [2]     [9]   [1]        one element: already sorted
       \   /         \   /
       [2 5]         [1 9]          put together: always take the smaller front one
           \         /
            [1 2 5 9]
```

**How to read this diagram**

First go down along the upper half, and then along the lower half.

1. **Divide:** the list is cut in the middle, again and again, until each part has only one element. One single element is always sorted.
2. **Put together:** two sorted parts become one. You only have to compare the two front ones and take the smaller one. From [2 5] and [1 9]: first the 1, then the 2, the 5, and the 9.

How long does it take? In each row, every element is touched once, so n steps. And there are as many rows as you can halve the list, so log n. Together, that's O(n log n).

The clever part is the putting together. Sorting a whole list is hard. Joining two sorted ones is easy. So the hard task is broken down until only easy ones are left.

## 6. Recursion into a loop

Every recursion can be written with a stack of one's own. That's necessary with great depth:

```python
def texts_loop(data):
    stack, result = [data], []
    while stack:
        x = stack.pop()
        if isinstance(x, str): result.append(x)
        elif isinstance(x, dict): stack.extend(reversed(list(x.values())))        # reversed, so that the first one is on top
        elif isinstance(x, list): stack.extend(reversed(x))
    return result

print(texts_loop(answer) == texts(answer))
nested = "bottom"
for _ in range(50_000): nested = [nested]
print(texts_loop(nested))                                                         # recursion would crash here
```

```text
True
['bottom']
```

A security aspect as well: whoever sends JSON nested 100,000 times to your service can bring down a recursive program. So limit the depth of foreign data.

## 7. Practice problems

Recursion doesn't have its own group in the NeetCode 150, because it's in all the following ones. Practise it with these before you go on to trees:

| Problem | Level | Hint |
|---|---|---|
| [Fibonacci Number](https://leetcode.com/problems/fibonacci-number/) | Easy | First plain, then with `cache`, then as a loop |
| [Reverse Linked List](https://leetcode.com/problems/reverse-linked-list/), recursively | Easy | Trust that the rest is already reversed |
| [Swap Nodes in Pairs](https://leetcode.com/problems/swap-nodes-in-pairs/) | Medium | Swap two, the rest does itself |
| [Decode String](https://leetcode.com/problems/decode-string/) | Medium | `3[a2[c]]`: brackets within brackets |
| [Sort an Array](https://leetcode.com/problems/sort-an-array/) | Medium | Merge sort |

## How an AI Engineer uses this

The most widely used text splitter is called **recursive character splitter**, and now you can build it: divide at the largest boundary (paragraph). If a piece is still too long, divide **it** at the next smaller one (line, sentence, word).

```python
def split(text, limit, separators=("\n\n", "\n", ". ", " ")):
    if len(text) <= limit: return [text] if text.strip() else []        # base case: it fits
    if not separators: return [text[i:i + limit] for i in range(0, len(text), limit)]
    first, *rest = separators
    pieces, current = [], ""
    for part in text.split(first):
        if current and len(current) + len(first) + len(part) > limit:
            pieces.append(current); current = part                      # full: begin a new one
        else: current = current + first + part if current else part
    pieces.append(current)
    return [q for p in pieces for q in split(p, limit, rest)]           # those still too long: with finer boundaries

text = "Leave policy\n\nEverybody has 30 days. Parents get 5 more days. The application goes to HR.\n\nTravel costs are paid monthly."
for piece in split(text, 60): print(len(piece), repr(piece))
```

```text
12 'Leave policy'
46 'Everybody has 30 days. Parents get 5 more days'
27 'The application goes to HR.'
30 'Travel costs are paid monthly.'
```

The first section fits, the second is divided at the sentences, and the third fits again. (The full stop at the cut gets lost in this short version. The library has a setting for keeping it.) A library with 300 lines at its core does exactly this. With tables, you now know where to change it: one more separator, further at the front.

## Common mistakes

- No base case, or one that's never reached.
- The step doesn't make the task smaller.
- Forgetting `return` in front of the recursive call: then `None` comes back.
- The same calculation twice (`power`).
- A changeable list as a default argument, that all the calls share.
- Following every call in your head, instead of trusting.

## Interview questions with answers

**Question 1: What are the advantages and disadvantages of recursion compared with a loop?**

**Answer:** Recursion fits nested and branching structures: the code looks like the definition of the data, and is shorter and easier to check. The disadvantages: every call costs memory on the stack and a little time, and Python stops at around 1,000 levels, because it doesn't optimise tail calls. For simple running along, I take a loop, for trees and backtracking recursion, because the depth is small there. If the depth can be large or foreign data come in, I write it with a stack of my own.

**Why it matters:** The interviewer wants a decision with reasons.

**Real example:** A folder tree: recursion, depth under 20. A linked list with 100,000 nodes: loop.

**Follow-up:** How much memory does a recursive function need? **Answer:** O(maximum depth), plus what each level creates itself.

---

**Question 2: How do you determine the running time of a recursive function?**

**Answer:** I draw the call tree: how many branches per call, how many levels, how much work per call? Merge sort: two branches, each half as large, log n levels, n work per level, so O(n log n). Naive Fibonacci: two branches, only one smaller, n levels, so O(2^n). Binary search: one branch, halved, O(log n). With memoisation, I count the number of different arguments times the work per call.

**Why it matters:** For trees and DP, precisely this is asked every time.

**Real example:** With `@cache`, 90 different calls remained for `fib(90)` instead of billions of billions.

**Follow-up:** What's the complexity of `total` with slices? **Answer:** O(n^2), because each level copies the rest. With an index as an argument O(n).

### More questions, short answers

1. **What's the base case?** The input whose answer is immediately clear.
2. **What does `@cache` do?** It remembers results by argument.
3. **Python's recursion limit?** 1,000 by default.
4. **What's tail recursion?** The recursive call is the last action. Python doesn't optimise it.

## Quick revision

- What does it return, when's it clear, how do I get from small to large?
- Trust the smaller call.
- Depth = memory. Running along = loop.
- The same thing twice: `@cache`.
- Effort = levels x work per level.

## Quick self-check

1. Write a function that counts how many files are in a folder with subfolders. What's the base case?
2. What's missing in `def f(n): if n == 0: return 1; n * f(n - 1)`?
3. How deep does `merge_sort` go with 1,000,000 elements?

<details>
<summary>Answers</summary>

1. A file counts as 1. A folder is the sum of its contents, an empty one 0.
2. The `return` in front of `n * f(n - 1)`.
3. Around 20 levels.

</details>

## Resources

- [Python Tutor](https://pythontutor.com/): watch the call stack live, the best help with recursion
- [Real Python: recursion](https://realpython.com/python-recursion/): with many examples
- [LangChain: recursive text splitter](https://docs.langchain.com/oss/python/integrations/splitters/recursive_text_splitter): the known version of the splitter

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Linked lists and recursion.

**Previous:** [7: Linked lists](07_linked_lists.md) · **Next:** [9: Trees, BFS and DFS](../topic_04_trees_and_heaps/09_trees.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2017_dsa/topic_03_linked_lists_and_recursion/08_recursion.md)*
