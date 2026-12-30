# 2: Arrays and hashing

**[Topic 1: Big-O, arrays and hashing](../README.md#topic-1-big-o-arrays-and-hashing)** · **Sub-topic 2 of 16** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [1: Solving problems and Big-O](01_problem_solving_and_big_o.md) · **Next:** [3: Two pointers](../topic_02_pointers_windows_stacks/03_two_pointers.md)

---

## Overview

The most important pattern of all: **remember what you've already seen, and look it up immediately.** A dictionary or a set turns "search through everything" into "one glance". In this sub-topic, you solve typical tasks with it: finding pairs, counting, grouping and sums over ranges.

**After this sub-topic you can**

- recognise when hashing is the right approach
- find a pair in one pass
- count and group with suitable keys
- answer sums over ranges with prefix sums
- choose what's the key and what's the value

**Why an AI Engineer needs it:** joining search results with documents, removing duplicates, counting tokens, combining two rankings: all of it is hashing. And around a third of the easy and medium interview tasks need it.

## 1. How a dictionary works

From the key, a function calculates a number (the hash), and from it follows the place in the memory. So one doesn't have to search, but calculates where it lies.

```mermaid
flowchart LR
    K["key 'chunk-42'"] --> H["hash()"] --> N["number % size"] --> S["place 5: value"]
```

**How to read this diagram**

You're looking for the value of the key `'chunk-42'`. Read it from left to right.

1. **The key goes into `hash()`,** and a large number comes out.
2. **"number % size"** makes a small number out of it that fits the size of the table. With 8 places, that's a number from 0 to 7.
3. **That's the place,** here number 5, and the value is there.

Nobody searched. The place was **calculated**. That's why it takes the same time with 10 keys as with 10 million, so O(1).

In coding tasks, this is the most important trick of all. Whenever you're about to write a second loop that looks for something ("does this number exist somewhere?"), a dictionary or a set can usually replace it. O(n^2) becomes O(n).

Two keys can get the same place (**collision**). Then the next free place is used. As long as the table isn't too full, access stays O(1) on average. The dictionary grows by itself.

Because the place depends on the content, keys have to be unchangeable: strings, numbers, tuples. No lists.

## 2. Two Sum: the pattern in its purest form

*Given a list and a target. Which two positions add up to the target?*

**Simple:** all pairs, O(n^2).

**The turn:** for each number `x`, I'm looking for `target - x`. So the question is "have I already seen the partner?" That's a dictionary: number to position.

```python
def two_sum(nums, target):
    seen = {}                                       # number -> position
    for i, x in enumerate(nums):
        if target - x in seen:
            return [seen[target - x], i]
        seen[x] = i                                 # only now, otherwise x would find itself
    return []

print(two_sum([2, 7, 11, 15], 9), two_sum([3, 3], 6), two_sum([3, 2, 4], 6), two_sum([1], 2))
```

```text
[0, 1] [0, 1] [1, 2] []
```

Step by step with `[3, 2, 4]`, target 6:

| i | x | Looking for | `seen` before | Result |
|---|---|---|---|---|
| 0 | 3 | 3 | {} | remember 3 |
| 1 | 2 | 4 | {3: 0} | remember 2 |
| 2 | 4 | 2 | {3: 0, 2: 1} | found: [1, 2] |

The **order** of the two lines is the usual mistake: whoever remembers first and then looks finds 3 + 3 with a single 3.

## 3. Counting

```python
from collections import Counter

def is_anagram(a, b): return Counter(a) == Counter(b)

def top_k(items, k):
    buckets = [[] for _ in range(len(items) + 1)]               # place = how often
    for item, count in Counter(items).items():
        buckets[count].append(item)
    return [x for group in reversed(buckets) for x in group][:k]

print(is_anagram("listen", "silent"), is_anagram("rat", "car"))
print(top_k(["rag", "eval", "rag", "agent", "rag", "eval"], 2))
```

```text
True False
['rag', 'eval']
```

`top_k` works without sorting: no element can occur more often than n times, so there are only n + 1 possible places (**bucket sort**). O(n) instead of O(n log n). `Counter(items).most_common(k)` is what you'd use at work. In an interview, they want to see the idea behind it.

## 4. Grouping: what's the key?

*Group words that consist of the same letters.* The question is always: **what's the same for all the members of a group?** That becomes the key.

```python
from collections import defaultdict

def group(items, key):
    groups = defaultdict(list)
    for x in items: groups[key(x)].append(x)
    return list(groups.values())

words = ["eat", "tea", "tan", "ate", "nat", "bat"]
print(group(words, lambda w: "".join(sorted(w))))                        # sorted letters
print(group(words, lambda w: tuple(w.count(c) for c in "abent")))        # or: how often each letter
chunks = ["Leave: 30 days", "leave:  30 DAYS", "Travel costs"]
print(group(chunks, lambda c: " ".join(c.lower().split())))              # exactly how one finds duplicates
```

```text
[['eat', 'tea', 'ate'], ['tan', 'nat'], ['bat']]
[['eat', 'tea', 'ate'], ['tan', 'nat'], ['bat']]
[['Leave: 30 days', 'leave:  30 DAYS'], ['Travel costs']]
```

Other useful keys: difference to the first element, row and column and field `(r // 3, c // 3)` with Sudoku, remainder when dividing.

## 5. Longest consecutive sequence

*`[100, 4, 200, 1, 3, 2]`: the longest sequence of consecutive numbers is 1, 2, 3, 4, so 4. In O(n).*

Sorting would be O(n log n). With a set: only begin counting where a sequence **starts**, so where `x - 1` is missing.

```python
def longest_sequence(nums):
    numbers, best = set(nums), 0
    for x in numbers:
        if x - 1 not in numbers:                    # only the beginning of a sequence
            length = 1
            while x + length in numbers: length += 1
            best = max(best, length)
    return best

print(longest_sequence([100, 4, 200, 1, 3, 2]), longest_sequence([]), longest_sequence([1, 1, 2]))
```

```text
4 0 2
```

A loop within a loop, and nevertheless O(n): the inner one runs through each number only once in total, because it only begins at the start of a sequence. A good answer to the question "but isn't that n^2?".

## 6. Prefix sums

*How many tokens are in chunks 3 to 7?* If you ask often, adding up every time is wasteful. Calculate the sums from the beginning once. Then each range is a subtraction:

```python
from itertools import accumulate

tokens = [120, 80, 200, 50, 90, 160]
prefix = [0, *accumulate(tokens)]
def between(a, b): return prefix[b] - prefix[a]                          # a included, b not
print(prefix, "| chunks 1 to 3:", between(1, 4))

def count_ranges_with_sum(nums, target):
    """How many continuous parts add up to the target? Prefix sums plus hashing."""
    seen, total, found = Counter({0: 1}), 0, 0
    for x in nums:
        total += x
        found += seen[total - target]                                    # how often was there a beginning that fits?
        seen[total] += 1
    return found

print(count_ranges_with_sum([1, 1, 1], 2), count_ranges_with_sum([3, 4, 7, 2, -3, 1, 4, 2], 7))
```

```text
[0, 120, 200, 400, 450, 540, 700] | chunks 1 to 3: 330
2 4
```

The second function is Two Sum again, only with sums: "have I already seen the beginning `total - target`?"

**The product without oneself** works similarly: everything to the left times everything to the right.

```python
def product_except_self(nums):
    result, left = [], 1
    for x in nums: result.append(left); left *= x
    right = 1
    for i in range(len(nums) - 1, -1, -1):
        result[i] *= right; right *= nums[i]
    return result

print(product_except_self([1, 2, 3, 4]), product_except_self([0, 4, 5]))
```

```text
[24, 12, 8, 6] [20, 0, 0]
```

```text
chunk           0     1     2     3     4     5
tokens         120    80   200    50    90   160
prefix      0    120   200   400   450   540   700
                  |                 |
                  +--- 450 - 120 ---+    =  330 tokens in chunks 1 to 3
```

**How to read this diagram**

You have the tokens of six chunks and often want to know the sum of a part of them. The third line is calculated once beforehand.

1. **`prefix`** says how many tokens there are **before** this place. It begins with 0. After chunk 0, it's 120, after chunk 1 it's 200, and so on.
2. **You want the sum of the chunks 1 to 3,** so 80 + 200 + 50.
3. **Take the value after chunk 3,** 450, and subtract the value before chunk 1, 120. That's 330.

Why does it work? 450 contains everything from the beginning up to chunk 3. If you take away what comes before chunk 1, exactly the middle part is left.

So each question costs only one subtraction, no matter how long the part is. Pay attention to the additional 0 at the beginning. If you forget it, parts that begin at chunk 0 go wrong.

## 7. When not?

- If it's about **order** (the next larger number, everything between 5 and 9), a dictionary doesn't help. Then sorting, binary search or a heap.
- If memory is tight, sorting plus two pointers can be better.
- If the input is sorted already, two pointers manage without additional memory ([3: Two pointers](../topic_02_pointers_windows_stacks/03_two_pointers.md)).

## 8. Practice problems

Nine of the NeetCode 150. The hint only if you've been stuck for 25 minutes.

| Problem | Level | Hint |
|---|---|---|
| [Contains Duplicate](https://leetcode.com/problems/contains-duplicate/) | Easy | Already seen? |
| [Valid Anagram](https://leetcode.com/problems/valid-anagram/) | Easy | Count |
| [Two Sum](https://leetcode.com/problems/two-sum/) | Easy | What's the partner? |
| [Group Anagrams](https://leetcode.com/problems/group-anagrams/) | Medium | What's the same in a group? |
| [Top K Frequent Elements](https://leetcode.com/problems/top-k-frequent-elements/) | Medium | How often can something occur at most? |
| [Encode and Decode Strings](https://leetcode.com/problems/encode-and-decode-strings/) | Medium | Write the length in front of each word |
| [Product of Array Except Self](https://leetcode.com/problems/product-of-array-except-self/) | Medium | Left times right |
| [Valid Sudoku](https://leetcode.com/problems/valid-sudoku/) | Medium | Three sets per number: row, column, field |
| [Longest Consecutive Sequence](https://leetcode.com/problems/longest-consecutive-sequence/) | Medium | Where does a sequence begin? |

## How an AI Engineer uses this

You combine vector search and word search with reciprocal rank fusion. Two lists of document IDs, and each document gets points by its place in both:

```python
def fuse(*rankings, k=60):
    scores = defaultdict(float)
    for ranking in rankings:
        for place, doc in enumerate(ranking, 1):
            scores[doc] += 1 / (k + place)
    return sorted(scores, key=scores.get, reverse=True)

print(fuse(["d3", "d1", "d7"], ["d1", "d9", "d3"]))
```

```text
['d1', 'd3', 'd9', 'd7']
```

It's a dictionary that collects. A colleague had written `for doc in list_a: if doc in list_b: ...` with `list_b.index(doc)`. With 10 results, you don't notice it. With 1,000 results per query and 50 queries per second, it was the slowest part of the search.

You find the same pattern when joining: 20,000 search results, and the titles come from a second list. First build `{id: title}`, then look up. One line, and minutes become milliseconds.

## Common mistakes

- Remembering first and then looking (Two Sum).
- A list as a key: `TypeError: unhashable type`. Take `tuple`.
- `dict[key]` without checking whether it exists. Take `get`, `defaultdict` or `Counter`.
- Changing a dictionary while looping over it.
- Forgetting the empty beginning `{0: 1}` with prefix sums.
- Off by one with ranges: fix once whether the end is included.

## Interview questions with answers

**Question 1: Solve Two Sum, and explain the way there.**

**Answer:** The simple solution tries out all the pairs, O(n^2) time and O(1) memory. The inner loop only searches for one particular number: the target minus the current one. Searching can be taken over by a dictionary from number to position. I go through once, first look for the partner, then remember the current number. O(n) time, O(n) memory. Edge cases: two equal numbers, no solution, negative numbers: all work. If the list were sorted, I'd take two pointers and save the memory.

**Why it matters:** The most frequent opening task. What's judged is mainly the explanation and not the seven lines.

**Real example:** The same thought is behind every join: build a table of one side, look up with the other. Databases call it a hash join.

**Follow-up:** What if there are several pairs, and all are wanted? **Answer:** Collect instead of returning, and remember a list of positions for each number.

---

**Question 2: What happens with a hash table when many keys have the same hash?**

**Answer:** Then access becomes a search through all the collisions, O(n) in the worst case. Good hash functions distribute evenly, and the table grows when it's about two thirds full, so that it practically stays at O(1). In Python, the hash of strings is different in every process, among other things so that nobody can cause collisions on purpose. It follows from this: never store `hash()` or use it across processes. For that, there's `hashlib`.

**Why it matters:** Shows that you know what's behind the O(1).

**Real example:** Somebody had used `hash(text)` as a cache key in Redis. After every restart, the cache was empty.

**Follow-up:** Which types can be keys? **Answer:** All that can be hashed: unchangeable ones such as strings, numbers, tuples of these, frozen dataclasses.

### More questions, short answers

1. **Set or dictionary?** A set for "is it there?", a dictionary for "which value belongs to it?".
2. **What does `Counter` do with missing keys?** It returns 0, without an error.
3. **What are prefix sums good for?** Many questions about sums of ranges, each in O(1).
4. **Why is the longest sequence O(n)?** Each number is only counted within its own sequence.

## Quick revision

- "Already seen?", "how often?", "which belong together?" means hashing.
- Look first, then remember.
- Group: the key is what's the same.
- Prefix sums turn ranges into subtractions.
- O(n) time for O(n) memory.

## Quick self-check

1. Which key groups files with the same content?
2. Why does the dictionary in `count_ranges_with_sum` begin with `{0: 1}`?
3. You're looking for pairs with a given **difference** d. What do you look for with each x?

<details>
<summary>Answers</summary>

1. The hash of the content, for example SHA-256.
2. For parts that begin at the very start: there, the sum before it is 0.
3. `x - d` and `x + d`.

</details>

## Resources

- [NeetCode: arrays and hashing](https://neetcode.io/roadmap): videos for each of the nine tasks
- [Python: collections](https://docs.python.org/3/library/collections.html): Counter and defaultdict
- [How Python dictionaries work](https://www.youtube.com/watch?v=npw4s1QTmPg): the talk by Raymond Hettinger

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Big-O, arrays and hashing.

**Previous:** [1: Solving problems and Big-O](01_problem_solving_and_big_o.md) · **Next:** [3: Two pointers](../topic_02_pointers_windows_stacks/03_two_pointers.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2017_dsa/topic_01_arrays_and_hashing/02_arrays_and_hashing.md)*
