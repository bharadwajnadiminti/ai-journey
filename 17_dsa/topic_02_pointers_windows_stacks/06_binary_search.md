# 6: Binary search

**[Topic 2: Pointers, windows, stacks and search](../README.md#topic-2-pointers-windows-stacks-and-search)** · **Sub-topic 6 of 16** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [5: Stacks](05_stacks.md) · **Next:** [7: Linked lists](../topic_03_linked_lists_and_recursion/07_linked_lists.md)

---

## Overview

Look in the middle, throw away half, repeat. With a billion entries, 30 steps are enough. Everybody knows the idea. Writing it without mistakes is more difficult, and recognising it where there's **no sorted list** at all is what counts in interviews: "what's the smallest value that's enough?"

**After this sub-topic you can**

- write one version that always works
- find the first and last matching place
- search in rotated data
- search for an answer instead of a position
- use `bisect` at work

**Why an AI Engineer needs it:** finding the threshold at which 95% precision is reached. The largest batch that still fits into the GPU. The commit that has made the evals worse (`git bisect`). All binary search.

## 1. The version that you should be able to do in your sleep

Not "find x", but: **find the first place where a condition becomes true.** The condition has to be `False` at first and from some place on always `True`:

```text
position     0      1      2      3      4      5
condition    False  False  False  True   True   True
                                  ^ this one
```

**How to read this diagram**

Every binary search can be drawn like this: a row of places, and one question that's answered with no at first and with yes from some point on.

1. **Positions 0 to 2:** the condition is false.
2. **From position 3 on:** it's true, and it stays true until the end.
3. **You're looking for the first True.**

The trick: look in the middle. If it's False there, the first True must be to the right of it, and the whole left half is out. If it's True, it's here or further to the left, and the right half is out.

This only works because there's exactly **one** change. If True and False were mixed, one look in the middle wouldn't tell you anything about the rest.

So with every task ask: what's my condition, and does it change only once?

```python
def first_true(low, high, ok):
    """Smallest x in [low, high) with ok(x). If there's none: high."""
    while low < high:
        mid = (low + high) // 2
        if ok(mid): high = mid                    # mid could be it, everything to the right is out
        else: low = mid + 1                       # mid isn't it, everything to the left is out
    return low

nums = [1, 3, 3, 5, 8, 13]
first = first_true(0, len(nums), lambda i: nums[i] >= 3)
after = first_true(0, len(nums), lambda i: nums[i] > 3)
print("first 3 at", first, "| behind the last 3:", after, "| how many:", after - first)
print("100 would be inserted at", first_true(0, len(nums), lambda i: nums[i] >= 100))
```

```text
first 3 at 1 | behind the last 3: 3 | how many: 2
100 would be inserted at 6
```

Why there are no off-by-one errors here:

- `high` is **outside** (as with `range`), so an empty list and "not found" are no special cases.
- `low < high`, and each branch makes the range smaller: no endless loop.
- At the end, `low == high`: the answer.

Nearly every binary search can be formulated in this way. Only the condition changes.

The classical search:

```python
def search(nums, target):
    i = first_true(0, len(nums), lambda i: nums[i] >= target)
    return i if i < len(nums) and nums[i] == target else -1

print([search([1, 3, 5, 8], t) for t in (5, 1, 8, 4, 99)], search([], 1))

import bisect
print(bisect.bisect_left(nums, 3), bisect.bisect_right(nums, 3))          # ready-made: the same as first and after
```

```text
[2, 0, 3, -1, -1] -1
1 3
```

## 2. Step by step

`nums = [1, 3, 5, 8, 13, 21]`, searched is 13, so "first place with a value >= 13":

| low | high | mid | nums[mid] | >= 13? | Then |
|---|---|---|---|---|---|
| 0 | 6 | 3 | 8 | no | low = 4 |
| 4 | 6 | 5 | 21 | yes | high = 5 |
| 4 | 5 | 4 | 13 | yes | high = 4 |
| 4 | 4 | | | | finished: 4 |

```mermaid
flowchart LR
    A["1,000,000,000"] --> B["500,000,000"] --> C["250,000,000"] --> D["..."] --> E["1 after 30 steps"]
```

**How to read this diagram**

Each box shows how many elements are still possible. With every step, half of them disappear.

1. **A billion** at the beginning.
2. **After one look,** 500 million.
3. **After the second,** 250 million.
4. **After 30 steps,** a single one is left.

Compare this with a normal loop: it would need up to a billion steps. And if you have twice as many elements, so two billion, you only need **one** more step here.

That's what O(log n) means: how often can you halve it until 1 is left? For 1,000, that's about 10 times, for a million about 20 times, and for a billion about 30 times. It's worth remembering these three numbers for interviews.

## 3. A matrix, sorted by row

*Each row is sorted, and each one begins with more than the previous one ends.* That's **one** long sorted list, only written differently. From the position, you calculate the row and column:

```python
def search_matrix(m, target):
    rows, cols = len(m), len(m[0])
    i = first_true(0, rows * cols, lambda i: m[i // cols][i % cols] >= target)
    return i < rows * cols and m[i // cols][i % cols] == target

m = [[1, 3, 5], [7, 10, 11], [16, 20, 30]]
print(search_matrix(m, 11), search_matrix(m, 12))
```

```text
True False
```

## 4. Rotated

*A sorted list was turned: `[4, 5, 6, 7, 0, 1, 2]`. Find the minimum.* Which condition is first false and then always true? "Is it at most as large as the last element?" For 4, 5, 6, 7 no, for 0, 1, 2 yes.

```python
def rotation(nums): return first_true(0, len(nums), lambda i: nums[i] <= nums[-1])

def search_rotated(nums, target):
    if not nums: return -1
    r, n = rotation(nums), len(nums)
    i = first_true(0, n, lambda i: nums[(i + r) % n] >= target)          # as if it weren't rotated
    return (i + r) % n if i < n and nums[(i + r) % n] == target else -1

print(rotation([4, 5, 6, 7, 0, 1, 2]), rotation([1, 2, 3]), search_rotated([4, 5, 6, 7, 0, 1, 2], 0), search_rotated([4, 5, 6, 7, 0, 1, 2], 3))
```

```text
4 0 4 -1
```

Two simple searches instead of one with six case distinctions. Both are O(log n).

```text
position      0   1   2   3   4   5   6
value         4   5   6   7   0   1   2
<= 2 ?        no  no  no  no  yes yes yes
                              ^
                              first yes = the minimum, at position 4
```

**How to read this diagram**

A sorted list was cut somewhere, and the two parts were swapped. You're looking for the smallest number.

1. **The second line** shows the values: 4, 5, 6, 7 and then 0, 1, 2.
2. **The third line** asks a question about each one: is it less than or equal to the **last** number, so the 2?
3. **At the front:** 4, 5, 6 and 7 are larger. No.
4. **At the back:** 0, 1 and 2 aren't. Yes.

So you have no, no, no, no, yes, yes, yes again, with exactly one change. The first yes is the minimum. You can use the same binary search as before, only with a different question.

This is the real art in these tasks. You don't invent a new search. You look for the question that turns the list into no and yes.

## 5. Searching for an answer

*Koko eats bananas. Piles of `[3, 6, 7, 11]`, 8 hours of time. Per hour, she eats at most k from one pile. What's the smallest k with which she manages it?*

There's no sorted list here. But the **possible answers** 1, 2, 3, ... are sorted, and: if k is enough, every larger one is enough too. False, False, True, True. So:

```python
from math import ceil

def slowest_speed(piles, hours):
    return first_true(1, max(piles), lambda k: sum(ceil(p / k) for p in piles) <= hours)

print(slowest_speed([3, 6, 7, 11], 8), slowest_speed([30, 11, 23, 4, 20], 5))
```

```text
4 30
```

The recipe for this kind:

1. What's the **answer**? A number between a smallest and a largest one.
2. Can I **check** for a given number whether it's enough? Usually easy, O(n).
3. Does it stay enough when I go further in one direction?

Then: O(n log(range)). You'll recognise the signal: **"the smallest ... with which ...", "the largest ... so that still ..."**.

```text
speed k          1    2    3    4    5    6  ...
hours needed    27   15   10    8    8    6
at most 8?      no   no   no   yes  yes  yes
                               ^
                               first yes = the answer
```

**How to read this diagram**

Here you aren't searching in a list, but among the possible **answers**. The task: how fast must you work in order to be finished within 8 hours?

1. **The first line** contains the possible speeds.
2. **The second line** says how long it takes with each of them. The faster, the shorter.
3. **The third line** asks: is that at most 8 hours? With 1, 2 and 3: no. From 4 on: yes.

You're looking for the first yes, so 4. That's the slowest speed that's still enough.

You don't calculate the whole second line. You only try the speeds that the binary search looks at. With a million possible speeds, that's about 20.

You recognise tasks like this by words such as "the smallest value with which it's still possible" or "the largest one that still fits".

## 6. The median of two sorted lists

The most famous hard task. Divide both lists so that on the left there are, in total, half of all the elements, and everything on the left is at most as large as everything on the right. You only search for the cut in the shorter list, the other one follows from it:

```python
def median_of_two(a, b):
    if len(a) > len(b): a, b = b, a
    half, inf = (len(a) + len(b) + 1) // 2, float("inf")
    at = lambda x, i: -inf if i < 0 else inf if i >= len(x) else x[i]
    i = first_true(0, len(a), lambda i: at(b, half - i - 1) <= at(a, i))  # enough taken from a?
    j = half - i
    left = max(at(a, i - 1), at(b, j - 1))
    if (len(a) + len(b)) % 2: return left
    return (left + min(at(a, i), at(b, j))) / 2

print(median_of_two([1, 3], [2]), median_of_two([1, 2], [3, 4]), median_of_two([], [5, 7]))
```

```text
2 2.5 6.0
```

O(log(min(n, m))). You don't need to be able to do this immediately. Come back when the others are easy for you.

## 7. Practice problems

Seven of the NeetCode 150:

| Problem | Level | Hint |
|---|---|---|
| [Binary Search](https://leetcode.com/problems/binary-search/) | Easy | First place with >= |
| [Search a 2D Matrix](https://leetcode.com/problems/search-a-2d-matrix/) | Medium | One long list |
| [Koko Eating Bananas](https://leetcode.com/problems/koko-eating-bananas/) | Medium | Search for the answer |
| [Find Minimum in Rotated Sorted Array](https://leetcode.com/problems/find-minimum-in-rotated-sorted-array/) | Medium | Compare with the last one |
| [Search in Rotated Sorted Array](https://leetcode.com/problems/search-in-rotated-sorted-array/) | Medium | First find the rotation |
| [Time Based Key-Value Store](https://leetcode.com/problems/time-based-key-value-store/) | Medium | Last entry with time <= t |
| [Median of Two Sorted Arrays](https://leetcode.com/problems/median-of-two-sorted-arrays/) | Hard | Search for the cut in the shorter one |

## How an AI Engineer uses this

**The threshold.** Your classifier should only answer automatically if it's sure. Wanted: the lowest threshold with a precision of at least 95%. You sort by score, and look for the place. But careful: precision doesn't rise evenly! It can fall briefly and rise again. So binary search isn't permitted here, you go through all of them once. **Always check whether the condition really only changes once.**

**The longest prefix that fits.** You have sections in the order of relevance, and a budget of 6,000 tokens. The sum only rises, so the condition holds:

```python
from itertools import accumulate

tokens = [900, 1200, 700, 1500, 800, 1100, 600]
sums = list(accumulate(tokens))
print("sections that fit:", bisect.bisect_right(sums, 6_000), "of", len(tokens), "| tokens:", sums[bisect.bisect_right(sums, 6_000) - 1])
```

```text
sections that fit: 5 of 7 | tokens: 5100
```

**The guilty commit.** Evals were at 91% on 1 December, today at 84%. In between lie 130 commits, and each run costs 4 dollars and 6 minutes. `git bisect run ./eval.sh` needs 8 runs instead of 130. That's the same search, with commits instead of numbers. (Because evals fluctuate, choose a limit in the middle, 87%, and enough cases.)

## Common mistakes

- `while low <= high` together with `high = mid`: endless loop.
- `low = mid` instead of `mid + 1`: endless loop with two elements.
- Not sorted, or the condition changes several times.
- Forgetting to check at the end whether the found place exists and matches.
- With rotated lists, six cases by heart instead of two simple searches.
- `(low + high) // 2` is fine in Python. In other languages, the sum can overflow.

## Interview questions with answers

**Question 1: Write a binary search and explain why it's right.**

**Answer:** I search for the first place with a value of at least the target. `low` is 0, `high` is the length, and I hold on to this statement: everything to the left of `low` is too small, everything from `high` on is large enough. In each step, I look at the middle. If it's large enough, `high = mid`, otherwise `low = mid + 1`. Both preserve the statement and make the range smaller, so it ends. Then `low` is the first suitable place, and I check whether the target is really there. O(log n) time, O(1) memory.

**Why it matters:** They're listening for the statement that always holds (the **invariant**). It's the proof, and at the same time the way not to make any mistakes.

**Real example:** Python's `bisect_left` works in exactly this way.

**Follow-up:** How do you find the last occurrence? **Answer:** The first place with a value **greater** than the target, minus one.

---

**Question 2: How do you recognise that a task without a sorted list needs binary search?**

**Answer:** By the wording "smallest value that's enough" or "largest value that still works", and by a large range of values. Then I ask: can I check quickly for a fixed value whether it's enough? And does it stay so in one direction? If both are true, I search over the answers. Examples: minimum speed, minimum capacity of a ship, division into k parts with the smallest largest sum.

**Why it matters:** This transfer distinguishes good candidates in medium tasks.

**Real example:** The largest batch size that fits into the GPU: try 64, 32, 48, 56. Five attempts instead of sixty.

**Follow-up:** How many steps with answers up to 10^9? **Answer:** 30.

### More questions, short answers

1. **How many steps for a million entries?** 20.
2. **`bisect_left` or `bisect_right`?** Left: before equal ones, right: behind equal ones.
3. **Is it worth sorting first in order to search once?** No, O(n) for simply looking is less than O(n log n). With many searches, yes.
4. **What's an invariant?** A statement that's true before and after each step.

## Quick revision

```text
while low < high:
    mid = (low + high) // 2
    if ok(mid): high = mid
    else: low = mid + 1
```

- False, False, True, True: find the first True.
- `high` is outside.
- Search for answers as well: "the smallest ... that's enough".
- Check whether the condition changes only once.

## Quick self-check

1. How many times do you have to halve 1,000 elements?
2. Which condition finds the first bad version of 100?
3. Why isn't binary search permitted for precision by threshold?

<details>
<summary>Answers</summary>

1. 10.
2. `is_bad(version)`: at first false, from the fault on always true.
3. Precision doesn't rise steadily with the threshold. The condition can change several times.

</details>

## Resources

- [NeetCode: binary search](https://neetcode.io/roadmap): videos for the seven tasks
- [Python: bisect](https://docs.python.org/3/library/bisect.html): ready-made, including `key`
- [Git: bisect](https://git-scm.com/docs/git-bisect): binary search over commits

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Pointers, windows, stacks and search.

**Previous:** [5: Stacks](05_stacks.md) · **Next:** [7: Linked lists](../topic_03_linked_lists_and_recursion/07_linked_lists.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2017_dsa/topic_02_pointers_windows_stacks/06_binary_search.md)*
