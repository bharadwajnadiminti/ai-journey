# 11: Heaps

**[Topic 4: Trees, tries and heaps](../README.md#topic-4-trees-tries-and-heaps)** · **Sub-topic 11 of 16** · [All topics](../README.md) · [Exercises for Topic 4](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [10: Tries](10_tries.md) · **Next:** [12: Backtracking](../topic_05_backtracking_and_graphs/12_backtracking.md)

---

## Overview

A heap always knows its smallest element, and can do **only** that. It isn't completely sorted, and therefore quicker than sorting. In this sub-topic, you use it for everything that's called "the best k", "the next one, please" and "merge", plus the elegant trick with two heaps for the median.

**After this sub-topic you can**

- explain how a heap works and what it costs
- find the k largest without sorting everything
- merge sorted streams
- plan tasks by priority
- keep the median of a stream up to date

**Why an AI Engineer needs it:** top k in the search, beam search, planning requests on a GPU, merging results from several shards, HNSW in vector databases: in all of them, there's a heap inside.

## 1. How it works

A tree in which every parent is **at most as large** as its children. So the smallest is at the top. There's no rule for siblings.

```mermaid
flowchart TD
    A((1)) --> B((3))
    A --> C((2))
    B --> D((7))
    B --> E((4))
    C --> F((9))
```

**How to read this diagram**

This is a min-heap. The smallest number is always at the very top, here the 1.

1. **The rule:** every parent is smaller than its children. 1 is smaller than 3 and 2. 3 is smaller than 7 and 4.
2. **There's no rule for neighbours.** The 3 is to the left of the 2, although it's larger. So a heap **isn't** completely sorted.

This little bit of order is enough to have the smallest one immediately. When you take it away, the heap repairs itself in a few steps, O(log n), because only one way from the top to the bottom is affected.

It lies in an ordinary list: `[1, 3, 2, 7, 4, 9]`, row by row. The children of position `i` are at `2i + 1` and `2i + 2`. No pointers. For position 1 (the 3), these are the positions 3 and 4, so 7 and 4.

- **Add**: at the end, and let it rise as long as it's smaller than its parent. O(log n).
- **Take the smallest**: put the last one at the top, and let it sink. O(log n).
- **Look at the smallest**: O(1).
- **Turn a list into a heap**: O(n), not O(n log n).

```python
import heapq

h = [7, 3, 9, 1, 4, 2]
heapq.heapify(h)
print("smallest:", h[0]); heapq.heappush(h, 0)
print([heapq.heappop(h) for _ in range(3)], "| largest three:", heapq.nlargest(3, [7, 3, 9, 1, 4, 2]))

tasks = [(2, "report"), (1, "alarm"), (2, "backup")]            # tuples: first the priority
heapq.heapify(tasks); print([heapq.heappop(tasks)[1] for _ in range(3)])
```

```text
smallest: 1
[0, 1, 2] | largest three: [9, 7, 4]
['alarm', 'backup', 'report']
```

`heapq` is always a **min heap**. For the largest first, store negative values: `heappush(h, -x)`. (From Python 3.14 on, there are also `heappush_max` and others.)

If two tuples have the same priority, Python compares the second element. If that can't be compared (a dictionary), there's an error. So put a running number in between: `(priority, number, item)`.

## 2. The k largest

*The 10 best of 10 million.* Sorting: O(n log n), and all in memory. With a heap: only keep the best k seen so far.

**The trick that sounds the wrong way round:** for the k **largest**, take a **min** heap. At its top is the weakest of the best, and that's the one to be thrown out.

```python
def k_largest(values, k):
    h = []
    for v in values:
        if len(h) < k: heapq.heappush(h, v)
        elif v > h[0]: heapq.heapreplace(h, v)                  # throws out the weakest
    return sorted(h, reverse=True)

import random
rng = random.Random(0)
values = [rng.randrange(1_000_000) for _ in range(200_000)]
print(k_largest(values, 3) == sorted(values, reverse=True)[:3], k_largest([5, 1], 3))

def closest(points, k): return heapq.nsmallest(k, points, key=lambda p: p[0] ** 2 + p[1] ** 2)
print(closest([(3, 3), (5, -1), (-2, 4)], 2))
```

```text
True [5, 1]
[(3, 3), (-2, 4)]
```

O(n log k) time and O(k) memory. It works with a stream that never ends.

There's something even quicker if everything is in memory: **quickselect**. Choose an element, divide into larger and smaller, and only carry on in the right part. On average O(n):

```python
def kth_largest(nums, k):
    pivot = rng.choice(nums)
    larger, equal = [x for x in nums if x > pivot], sum(x == pivot for x in nums)
    if k <= len(larger): return kth_largest(larger, k)
    if k <= len(larger) + equal: return pivot
    return kth_largest([x for x in nums if x < pivot], k - len(larger) - equal)

print(kth_largest([3, 2, 1, 5, 6, 4], 2), kth_largest([3, 2, 3, 1, 2, 4, 5, 5, 6], 4))
```

```text
5 4
```

NumPy's `argpartition` is exactly that, and it's the right tool for the top k among a million similarity values.

```text
the 3 largest of 5, 1, 9, 7, 3, 8        the weakest of the best is in front

5, 1, 9      [1, 5, 9]
7            [5, 7, 9]      7 > 1: 1 has to go
3            [5, 7, 9]      3 < 5: not even looked at any further
8            [7, 8, 9]      8 > 5: 5 has to go
```

**How to read this diagram**

You want the 3 largest numbers of a long list, and you only keep 3 of them in memory. In front is always the **smallest** of the three.

1. **5, 1, 9:** the first three simply go in. The 1 is in front.
2. **7 comes:** it's larger than the 1. The 1 leaves, and the 7 goes in.
3. **3 comes:** it's smaller than the 5 in front. So it can't be among the best three. Next.
4. **8 comes:** larger than the 5. The 5 leaves.
5. **The result:** 7, 8 and 9.

It sounds the wrong way round that you use a **min**-heap for the largest ones. But the one in front is the weakest among the best, and only this one is ever replaced.

A search that wants the 5 best hits out of a million works exactly like this. You don't need to sort all of them.

## 3. Merging sorted streams

*Three shards each deliver their hits, sorted. The best five overall?* The next best one is always at the front of one of the lists. So a heap with only the front ones:

```python
def merge(lists):
    h = [(lst[0], i, 0) for i, lst in enumerate(lists) if lst]
    heapq.heapify(h)
    while h:
        value, i, j = heapq.heappop(h)
        yield value
        if j + 1 < len(lists[i]): heapq.heappush(h, (lists[i][j + 1], i, j + 1))

print(list(merge([[1, 4, 7], [2, 5], [], [3, 6, 8]])))
from itertools import islice
shards = [[(0.91, "d1"), (0.80, "d4")], [(0.95, "d7"), (0.60, "d2")], [(0.88, "d9")]]
print([d for _, d in islice(heapq.merge(*shards, reverse=True), 3)])
```

```text
[1, 2, 3, 4, 5, 6, 7, 8]
['d7', 'd1', 'd9']
```

O(n log k) with k lists, and because of `yield`, only as much is calculated as somebody asks for. `heapq.merge` is ready-made.

## 4. Planning

*Tasks with a cooling-off period: the same kind only again after n steps. How many steps are necessary?* Always take the most frequent kind that's allowed: a heap for those that are ready, a queue for those that are cooling off.

```python
from collections import Counter, deque

def least_steps(tasks, pause):
    ready = [-c for c in Counter(tasks).values()]; heapq.heapify(ready)
    cooling, t = deque(), 0
    while ready or cooling:
        t += 1
        if ready:
            left = heapq.heappop(ready) + 1                      # negative: + 1 means one fewer
            if left: cooling.append((left, t + pause))
        if cooling and cooling[0][1] == t: heapq.heappush(ready, cooling.popleft()[0])
    return t

print(least_steps("AAABBB", 2), least_steps("AAABBB", 0))
```

```text
8 6
```

`A B _ A B _ A B`: 8 steps, with two gaps.

## 5. The median of a stream

*Numbers arrive one after the other. What's the median at any time?* Keeping everything sorted: O(n) per number. With **two heaps**, O(log n):

- `low`: the smaller half, largest at the top.
- `high`: the larger half, smallest at the top.

The median is always at the tops.

```python
class Median:
    def __init__(self): self.low, self.high = [], []             # low: negative values
    def add(self, x):
        heapq.heappush(self.low, -x)
        heapq.heappush(self.high, -heapq.heappop(self.low))      # the largest of the small ones goes over
        if len(self.high) > len(self.low): heapq.heappush(self.low, -heapq.heappop(self.high))
    def value(self):
        return -self.low[0] if len(self.low) > len(self.high) else (-self.low[0] + self.high[0]) / 2

m, seen = Median(), []
for x in (5, 2, 8, 1, 9): m.add(x); seen.append(m.value())
print(seen)
```

```text
[5, 3.5, 5, 3.5, 5]
```

First over there and back again: this way, you don't have to distinguish cases, and nevertheless everything in `low` is at most as large as everything in `high`.

```text
after 5, 2, 8, 1, 9

   low (smaller half)          high (larger half)
      1   2   [5]                 [8]   9
               ^                   ^
               largest on top      smallest on top

median = 5, because low has one more. With equal sizes: the average of the two tops.
```

**How to read this diagram**

Numbers come in one after the other, and at any time you want to know the one in the middle. For this, they're divided into two halves.

1. **`low`, the smaller half:** 1, 2, 5. The **largest** of them, the 5, is on top.
2. **`high`, the larger half:** 8, 9. The **smallest** of them, the 8, is on top.

So the two numbers around the middle are always on top, and you can read them off immediately. Here, `low` has one more, so the median is 5. If both have the same size, it's the average of the two tops.

When a new number comes in, it goes into the half where it belongs. If one becomes too large, it gives its top number to the other. This way, they never differ by more than one.

Python only has min-heaps. For `low`, you store the numbers with a minus sign.

## 6. Heap, sorting or something else?

| Task | Tool |
|---|---|
| Everything sorted, once | `sorted` |
| The k best of many, or of a stream | Heap of size k |
| The k best, all in memory | `argpartition`, quickselect |
| Always the next smallest, while new ones are added | Heap |
| Smallest **and** delete any | Heap with "marked as deleted", or `SortedList` |
| Smallest number of steps in a graph with weights | Heap (Dijkstra, [13: Graphs](../topic_05_backtracking_and_graphs/13_graphs.md)) |

## 7. Practice problems

Seven of the NeetCode 150:

| Problem | Level | Hint |
|---|---|---|
| [Kth Largest Element in a Stream](https://leetcode.com/problems/kth-largest-element-in-a-stream/) | Easy | Min heap of size k |
| [Last Stone Weight](https://leetcode.com/problems/last-stone-weight/) | Easy | Negative values |
| [K Closest Points to Origin](https://leetcode.com/problems/k-closest-points-to-origin/) | Medium | No square root needed |
| [Kth Largest Element in an Array](https://leetcode.com/problems/kth-largest-element-in-an-array/) | Medium | Heap, then quickselect |
| [Task Scheduler](https://leetcode.com/problems/task-scheduler/) | Medium | Heap plus queue |
| [Design Twitter](https://leetcode.com/problems/design-twitter/) | Medium | Merge the newest of each one |
| [Find Median from Data Stream](https://leetcode.com/problems/find-median-from-data-stream/) | Hard | Two heaps |

## How an AI Engineer uses this

**Beam search.** When writing, a model can keep the k best beginnings instead of only the best next token. In each step, all of them are extended, and only the best k remain. Top k, again and again:

```python
from math import log

NEXT = {"": {"the": 0.6, "a": 0.4}, "the": {"cat": 0.4, "dog": 0.35, "end": 0.25}, "a": {"cat": 0.9, "end": 0.1}}
def beam(width, steps=2):
    beams = [(0.0, [])]
    for _ in range(steps):
        options = [(score + log(p), words + [w]) for score, words in beams for w, p in NEXT[words[-1] if words else ""].items()]
        beams = heapq.nlargest(width, options)
    return [(" ".join(words), round(2.718281828 ** score, 2)) for score, words in beams]

print("greedy:", beam(1)); print("beam 2:", beam(2))
```

```text
greedy: [('the cat', 0.24)]
beam 2: [('a cat', 0.36), ('the cat', 0.24)]
```

Greedy takes "the" (0.6) and ends at 0.24. With width 2, "a cat" survives and wins with 0.36.

**Priorities at the gateway.** Chat requests before batch jobs, and among equals, in order of arrival: `heappush(queue, (priority, next(counter), request))`. Without the counter, the server crashed as soon as two requests had the same priority, because Python wanted to compare two request objects. That occurs under load only, so on a Friday evening. Now you know the reason beforehand.

## Common mistakes

- Taking the heap for a sorted list: only `h[0]` is certain.
- A max heap for the k largest, with all n in memory.
- Forgetting the sign when taking out negative values.
- Comparing objects that can't be compared, with the same priority.
- `heappush` and then `heappop` instead of `heappushpop` or `heapreplace`.
- Changing an element in the heap directly, which destroys the order.

## Interview questions with answers

**Question 1: Find the k largest elements of a very large stream.**

**Answer:** I keep a min heap of size k. For each new value, I compare it with the smallest in the heap. If it's larger, it replaces it. At the end, the heap contains the k largest. O(n log k) time, O(k) memory, and the stream needn't fit into memory. If everything is in memory and I only need it once, quickselect is on average O(n). If k is close to n, simply sorting is just as good.

**Why it matters:** Top k is everywhere. The min heap for the largest is the point at which one recognises understanding.

**Real example:** Every shard of a vector database does this with its hits, and the coordinator merges the k lists of the shards.

**Follow-up:** Distributed across 100 machines? **Answer:** Each one determines its own top k, and then one merges 100 times k values. More aren't needed, because an element of the total top k is also in the top k of its machine.

---

**Question 2: Why's building a heap from a list O(n) and not O(n log n)?**

**Answer:** One begins at the bottom and lets nodes sink. Half of all the nodes are leaves and don't have to do anything. A quarter sinks at most one level, an eighth two levels. The sum of n/4 x 1 + n/8 x 2 + n/16 x 3 and so on remains under n. With pushing one after the other, on the other hand, most of the elements are at the bottom and may rise far, so O(n log n).

**Why it matters:** A favourite question for going deeper. The picture with the leaves is enough.

**Real example:** `heapify` on the existing list instead of n times `heappush`.

**Follow-up:** Then why's heap sort O(n log n)? **Answer:** Because of taking out n times, at log n each.

### More questions, short answers

1. **What does `h[0]` cost?** O(1).
2. **How do you make a max heap?** Negative values, or the `_max` functions from Python 3.14 on.
3. **How does the median with two heaps work?** Smaller half and larger half, the median is at the tops.
4. **Is a heap sorted?** No, only parent before child.

## Quick revision

- Only the smallest is certain.
- k largest: **min** heap of size k.
- Merge: a heap with the front ones.
- Median: two heaps.
- Equal priorities: a counter in between.

## Quick self-check

1. You need the 5 **slowest** requests of the day from a stream. Which heap?
2. Why's `sorted(values)[-10:]` a bad idea with 100 million values?
3. Heap `[1, 3, 2]`: is that sorted? Is it a valid heap?

<details>
<summary>Answers</summary>

1. A min heap of size 5: slowest = largest duration, and the smallest of the five is thrown out.
2. It sorts everything and holds all of it in memory twice, although only 10 are needed.
3. Not sorted, but a valid heap: 1 is at most as large as 3 and 2.

</details>

## Resources

- [NeetCode: heap / priority queue](https://neetcode.io/roadmap): videos for the seven tasks
- [Python: heapq](https://docs.python.org/3/library/heapq.html): with recipes for priority queues
- [VisuAlgo: heap](https://visualgo.net/en/heap): rising and sinking, animated

---

**Practise:** [the exercises for Topic 4](exercises/tasks.md) cover all the sub-topics of Trees, tries and heaps.

**Previous:** [10: Tries](10_tries.md) · **Next:** [12: Backtracking](../topic_05_backtracking_and_graphs/12_backtracking.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2017_dsa/topic_04_trees_and_heaps/11_heaps.md)*
