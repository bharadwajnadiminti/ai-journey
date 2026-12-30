# 15: Greedy and intervals

**[Topic 6: Dynamic programming and greedy](../README.md#topic-6-dynamic-programming-and-greedy)** · **Sub-topic 15 of 16** · [All topics](../README.md) · [Exercises for Topic 6](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [14: Dynamic programming](14_dynamic_programming.md) · **Next:** [16: Math and bit manipulation](16_math_and_bits.md)

---

## Overview

Greedy means: at each step, take what looks best at the moment, and never look back. This makes the shortest and quickest solutions of all, **if** it's right. If not, it's wrong without any error message. In this sub-topic, you learn how to check that, and the group of tasks in which greedy practically always leads to the goal: intervals.

**After this sub-topic you can**

- recognise when a local choice is safe, and give a reason for it
- find a counterexample when it isn't
- merge, insert and schedule intervals
- determine how many things happen at the same time

**Why an AI Engineer needs it:** joining neighbouring passages, planning GPU jobs, finding overlapping appointments with an agent, summarising outages from logs. Intervals are everywhere where time or text positions occur.

## 1. When is greedy permitted?

Ask yourself: **"Can today's best choice ever stand in my way later?"**

- Change with 1, 2, 5, 10: no. Greedy works.
- Change with 1, 3, 4: yes (6 = 3 + 3, not 4 + 1 + 1). So DP ([14: Dynamic programming](14_dynamic_programming.md)).

How to give a reason: the **exchange argument**. "Assume there's a better solution that chooses differently at the first step. Then I can exchange its first step for mine, without it getting worse. So mine is just as good."

In practice: look for a counterexample for two minutes. If you don't find one, say your reason aloud. If you do find one, DP.

## 2. The largest sum of a continuous part

*`[-2, 1, -3, 4, -1, 2, 1, -5, 4]`*: the best part is `4, -1, 2, 1` with 6.

**The choice** at each number: carry on with what's there so far, or begin anew? If the sum so far is negative, it only does harm. So away with it. (Kadane's algorithm.)

```python
def largest_sum(nums):
    best = current = nums[0]
    for x in nums[1:]:
        current = max(x, current + x)                      # begin anew or carry on
        best = max(best, current)
    return best

print(largest_sum([-2, 1, -3, 4, -1, 2, 1, -5, 4]), largest_sum([-3, -1, -2]))
```

```text
6 -1
```

The second example is the edge case at which many versions fail: only negative numbers. The answer is -1 and not 0.

```text
number         -2    1   -3    4   -1    2    1   -5    4
current sum    -2    1   -2    4    3    5    6    1    5
                     ^         ^
                     begin anew, because what was there before is negative
best           -2    1    1    4    4    5    6    6    6
```

**How to read this diagram**

You're looking for the part of the list with the largest sum. The numbers must be next to each other. Read it column by column, from left to right.

1. **At each number, there's a question:** should I go on with the sum so far, or begin anew here?
2. **At the first `^`:** the sum so far is -2. This would only make the 1 smaller. So begin anew with 1.
3. **At the second `^`:** it's -2 again. Begin anew with 4.
4. **After that, it goes on:** 3, 5, 6, and then 1 and 5. It's never negative, so it's never worth beginning anew.
5. **The last line** remembers the best value ever reached: 6.

The rule is very short: if the past is negative, throw it away. One single pass is enough, so O(n). This is known as Kadane's algorithm.

## 3. Jumping

*Each number says how far you may jump at most. Do you reach the end? And with how few jumps?*

You don't have to try out ways. One number is enough: **how far do I get at most so far?**

```python
def can_reach_end(jumps):
    reach = 0
    for i, j in enumerate(jumps):
        if i > reach: return False                         # there's a gap here
        reach = max(reach, i + j)
    return True

def fewest_jumps(jumps):
    count = end = farthest = 0
    for i in range(len(jumps) - 1):
        farthest = max(farthest, i + jumps[i])
        if i == end: count += 1; end = farthest            # the area of this jump is over: next jump
    return count

def start_station(fuel, cost):
    """Circular route: from which station can one go all the way round?"""
    if sum(fuel) < sum(cost): return -1
    tank = start = 0
    for i, (f, c) in enumerate(zip(fuel, cost)):
        tank += f - c
        if tank < 0: tank, start = 0, i + 1                # no station up to here works
    return start

print(can_reach_end([2, 3, 1, 1, 4]), can_reach_end([3, 2, 1, 0, 4]), fewest_jumps([2, 3, 1, 1, 4]), start_station([1, 2, 3, 4, 5], [3, 4, 5, 1, 2]))
```

```text
True False 2 3
```

`fewest_jumps` is BFS in disguise: all the places that can be reached with one jump are a level.

With `start_station`: if you run dry between A and B, then you also run dry from every station in between, because you arrived there with at least 0. So all of them are ruled out at once. That's the kind of reason they want to hear.

```text
[2, 3, 1, 1, 4]                              [3, 2, 1, 0, 4]

position 0: get as far as 2                  position 0: get as far as 3
position 1: get as far as 4 = the end        position 1: 3    position 2: 3    position 3: 3
                                             position 4: 4 > 3, a gap: not reachable
```

**How to read this diagram**

Each number says how far you may jump at most from this place. Can you get to the end? You only remember one thing: how far you can get so far.

1. **On the left:** from position 0, you get as far as 2. At position 1, there's a 3, so you get as far as 4. That's the end. Yes.
2. **On the right:** from position 0, you get as far as 3. Positions 1, 2 and 3 don't get you any further. Position 4 can't be reached. No.

You don't try out any jumps. You don't need to know **which** way you take, only how far you can get.

Look at the right one again: there's a 0 at position 3, and every way ends there. That's the gap.

## 4. Dividing up

*Divide a string into as many parts as possible, so that each letter only occurs in one part.* First remember where each letter occurs for the last time. Then: the part has to go at least that far.

```python
def label_parts(s):
    last = {c: i for i, c in enumerate(s)}
    parts, start, end = [], 0, 0
    for i, c in enumerate(s):
        end = max(end, last[c])
        if i == end: parts.append(i - start + 1); start = i + 1
    return parts

from collections import Counter
def groups_of(cards, size):
    """Can the cards be divided into consecutive groups of this size?"""
    count = Counter(cards)
    for c in sorted(count):
        n = count[c]                                       # the smallest has to begin a group
        for x in range(c, c + size):
            if count[x] < n: return False
            count[x] -= n
    return True

print(label_parts("ababcbacadefegdehijhklij"), groups_of([1, 2, 3, 6, 2, 3, 4, 7, 8], 3), groups_of([1, 2, 3, 4, 5], 4))
```

```text
[9, 7, 8] True False
```

"The smallest one has no choice" is a good beginning for greedy: where there's only one possibility, one can't choose wrongly.

## 5. Intervals: sort first

Nearly all interval tasks begin with **sorting**. After that, you only have to compare each one with the previous one.

```text
a:  |------|
b:      |-----|        overlap: b.start <= a.end
c:               |--|  no overlap
```

**How to read this diagram**

Each line is a period of time, for example a meeting. They're sorted by their start.

1. **`a` and `b` overlap:** `b` begins before `a` has ended.
2. **`c` doesn't overlap with `b`:** it only begins after `b` has ended.

Because they're sorted, you only have to compare each one with the one **before** it. Without sorting, you'd have to compare each with every other one.

**Merging**: by start. If the next one begins before the end, extend.

```python
def merge(intervals):
    result = []
    for start, end in sorted(intervals):
        if result and start <= result[-1][1]: result[-1][1] = max(result[-1][1], end)
        else: result.append([start, end])
    return result

def insert(intervals, new):                                # already sorted: O(n) without sorting
    before = [i for i in intervals if i[1] < new[0]]
    after = [i for i in intervals if i[0] > new[1]]
    touched = intervals[len(before):len(intervals) - len(after)]
    if touched: new = [min(new[0], touched[0][0]), max(new[1], touched[-1][1])]
    return before + [new] + after

print(merge([[1, 3], [8, 10], [2, 6], [15, 18], [3, 4]]), insert([[1, 3], [6, 9]], [2, 5]), insert([], [5, 7]))
```

```text
[[1, 6], [8, 10], [15, 18]] [[1, 5], [6, 9]] [[5, 7]]
```

`max` when merging is important: `[1, 10]` and `[2, 3]` become `[1, 10]`, not `[1, 3]`.

```text
merge([[1, 3], [8, 10], [2, 6], [15, 18], [3, 4]]), sorted by start

      1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16 17 18
      |-----|
         |-----------|
            |--|
                           |-----|
                                                |--------|
result
      |--------------|     |-----|              |--------|
      [1, 6]               [8, 10]              [15, 18]
```

**How to read this diagram**

At the top are the numbers from 1 to 18. Below them are five intervals, sorted by their start, and under "result" is what becomes of them.

1. **[1, 3]** is the first.
2. **[2, 6]** begins at 2, so before 3. Both overlap, and together they become [1, 6].
3. **[3, 4]** begins before 6, but it also ends before it. It lies completely inside. It stays at [1, 6].
4. **[8, 10]** begins after 6. So something new begins here.
5. **[15, 18]** is on its own as well.

The third one is the trap. If you simply took the end of the new interval, [1, 6] would become [1, 4]. So always take the larger one: `max(old end, new end)`.

## 6. Fitting in as many as possible: sort by the end

*As many meetings as possible in one room.* Which one first? The earliest beginning? No: it could last all day. The shortest? No: it could lie across two others. **The one that ends first**, because it leaves the most time.

```python
def most_meetings(meetings):
    count, free_from = 0, float("-inf")
    for start, end in sorted(meetings, key=lambda m: m[1]):
        if start >= free_from: count += 1; free_from = end
    return count

meetings = [(9, 12), (9, 10), (10, 11), (11, 14), (13, 14)]
print(most_meetings(meetings), "fit, so", len(meetings) - most_meetings(meetings), "have to go")
```

```text
3 fit, so 2 have to go
```

**The exchange argument:** if a better plan began with another meeting, I could replace that by the one ending earlier. It would still fit with all the following ones. So the plan doesn't get worse.

```text
       9    10    11    12    13    14
       |----|                                taken, ends first
            |-----|                          taken
       |----------------|                    begins at 9, but the room is taken until 11: no
                  |-----------------|        taken
                              |-----|        no
```

**How to read this diagram**

There's one room and several meetings. As many as possible should take place. They're sorted by their **end**.

1. **The first one** ends the earliest, so it's taken.
2. **The second** begins when the first has ended. Taken.
3. **The third, long one** already begins at 9. The room is taken until 11. No.
4. **The fourth** begins after 11. Taken.
5. **The fifth** begins while the fourth is still running. No.

So three take place.

Why by the end? Whoever finishes first leaves the most time for the others. If you sorted by the start, a meeting that lasts all day could come first and block everything. If you sorted by length, a short one could lie exactly between two others and prevent both.

## 7. How many at the same time?

*How many rooms do you need?* Look at the starts and ends as events on a time line: +1 when one begins, -1 when one ends. The highest level is the answer.

```mermaid
flowchart LR
    A["9: +1, +1"] --> B["10: -1, +1"] --> C["11: -1, +1"] --> D["12: -1"] --> E["13: +1"] --> F["14: -1, -1"]
```

**How to read this diagram**

How many rooms do you need at the same time? Each box is a point in time. +1 means that a meeting begins, and -1 means that one ends. Count along from left to right.

1. **At 9:** two begin. Two are running.
2. **At 10:** one ends, one begins. Still two.
3. **At 11:** the same again. Two.
4. **At 12:** one ends. One is running.
5. **At 13:** one begins. Two.
6. **At 14:** both end. Zero.

The highest number on the way is the answer: 2 rooms.

Pay attention to the order at the same time: first the -1, then the +1. If one ends at 10 and another begins at 10, they can use the same room.

You can calculate in the same way how many model calls are running at once, from a log with start and end times.

```python
def rooms(meetings):
    events = sorted([(s, 1) for s, _ in meetings] + [(e, -1) for _, e in meetings])     # at the same time: -1 comes before +1
    now = most = 0
    for _, change in events: now += change; most = max(most, now)
    return most

import heapq
def smallest_interval(intervals, queries):
    """For each point: length of the shortest interval that contains it."""
    intervals, answer, heap, i = sorted(intervals), {}, [], 0
    for q in sorted(set(queries)):
        while i < len(intervals) and intervals[i][0] <= q:
            s, e = intervals[i]; heapq.heappush(heap, (e - s + 1, e)); i += 1
        while heap and heap[0][1] < q: heapq.heappop(heap)                              # already over
        answer[q] = heap[0][0] if heap else -1
    return [answer[q] for q in queries]

print(rooms(meetings), rooms([(1, 5), (5, 8)]), smallest_interval([(1, 4), (2, 4), (3, 6), (4, 4)], [2, 3, 4, 5, 9]))
```

```text
2 1 [3, 3, 1, 4, -1]
```

Clarify: does a meeting that ends at 10 collide with one that begins at 10? Here not. It's one of the first questions you should ask.

| Task | Sort by |
|---|---|
| Merge, insert | Start |
| Fit in as many as possible | End |
| How many at the same time? | All events together |

## 8. Practice problems

Eight greedy and six interval tasks of the NeetCode 150:

| Problem | Level | Hint |
|---|---|---|
| [Maximum Subarray](https://leetcode.com/problems/maximum-subarray/) | Medium | Throw away a negative sum |
| [Jump Game](https://leetcode.com/problems/jump-game/) | Medium | How far at most? |
| [Jump Game II](https://leetcode.com/problems/jump-game-ii/) | Medium | Levels as in BFS |
| [Gas Station](https://leetcode.com/problems/gas-station/) | Medium | Run dry: begin behind it |
| [Hand of Straights](https://leetcode.com/problems/hand-of-straights/) | Medium | The smallest has to begin |
| [Merge Triplets to Form Target](https://leetcode.com/problems/merge-triplets-to-form-target-triplet/) | Medium | Leave out what's too large |
| [Partition Labels](https://leetcode.com/problems/partition-labels/) | Medium | Last place of each letter |
| [Valid Parenthesis String](https://leetcode.com/problems/valid-parenthesis-string/) | Medium | Lowest and highest number of open ones |
| [Insert Interval](https://leetcode.com/problems/insert-interval/) | Medium | Before, touched, after |
| [Merge Intervals](https://leetcode.com/problems/merge-intervals/) | Medium | Sort by start |
| [Non-overlapping Intervals](https://leetcode.com/problems/non-overlapping-intervals/) | Medium | Sort by end |
| [Meeting Rooms](https://leetcode.com/problems/meeting-rooms/) | Easy | Compare neighbours |
| [Meeting Rooms II](https://leetcode.com/problems/meeting-rooms-ii/) | Medium | +1 and -1 |
| [Minimum Interval to Include Each Query](https://leetcode.com/problems/minimum-interval-to-include-each-query/) | Hard | Sort the questions, heap |

## How an AI Engineer uses this

**How many GPUs do you need?** From the traces, you know the start and end of each request. `rooms(...)` over one day tells you how many ran at the same time at most, and with one line more, for how long:

```python
import random

rng = random.Random(0)
requests = []
for _ in range(4_000):
    start = rng.gauss(11, 2) * 3600; requests.append((start, start + rng.lognormvariate(1.8, 0.6)))
events = sorted([(s, 1) for s, _ in requests] + [(e, -1) for _, e in requests])
time_at, now, before = Counter(), 0, events[0][0]
for t, change in events: time_at[now] += t - before; now, before = now + change, t
total, covered = sum(time_at.values()), 0
print("at most at the same time:", rooms(requests))
for level in sorted(time_at):
    covered += time_at[level]
    if covered / total >= 0.99: print("99% of the time, no more than", level); break
```

```text
at most at the same time: 7
99% of the time, no more than 4
```

The difference between the maximum and the 99% value is the money for hardware that's needed for a few seconds a day. A short queue instead of further machines.

**An agent for appointments** needs exactly these functions as tools: `merge` for "when is Asha busy?", then the gaps for "when are all free?". The model should decide what's wanted. Calculating with intervals is done by 5 tested lines of Python, and not by the model.

## Common mistakes

- Assuming greedy without looking for a counterexample.
- Merging without `max` for the end.
- Sorting by start when it's about fitting in as many as possible.
- `<` or `<=` when touching, without having asked.
- Forgetting only-negative numbers with the maximum sum.
- Comparing each interval with each other one: O(n^2).

## Interview questions with answers

**Question 1: How do you prove that a greedy solution is right?**

**Answer:** Mostly with the exchange argument. I take any optimal solution and show that its first choice can be exchanged for mine without making it worse. Then the same applies to the rest. For meetings: the one that ends first leaves at least as much time as any other first one. The second kind of proof is an invariant: "after each step, I've gone at least as far as every other strategy", for example when jumping. If I can't give a reason, I look for a small counterexample, and if there's one, I use DP.

**Why it matters:** The code for greedy is short. The points are given for the reason.

**Real example:** Coins 1, 3, 4 with amount 6 is the counterexample that I always have ready.

**Follow-up:** Greedy or DP for "maximum subarray"? **Answer:** Both views fit. As DP: best sum that ends at i. As greedy: a negative beginning is thrown away. The code is the same.

---

**Question 2: Given are appointments with start and end. How many rooms are necessary?**

**Answer:** I need the largest number at the same time. I turn each appointment into two events, +1 at the start and -1 at the end, sort them by time, and add them up. The highest intermediate level is the answer. At the same time, the end comes before the start, if back-to-back is allowed. O(n log n). Alternative with a heap of end times: for each appointment by start, look at whether a room is already free.

**Why it matters:** The time line with +1 and -1 solves many tasks: visitors, connections, GPU use.

**Real example:** From 4,000 requests, the number of necessary places, and at what times they're really needed.

**Follow-up:** Also which room for whom? **Answer:** Then the heap: end time together with the room number, and free rooms in a second one.

### More questions, short answers

1. **When do two intervals overlap?** If each one begins before the other ends: `a.start < b.end and b.start < a.end`.
2. **What's Kadane?** Largest sum of a continuous part in O(n).
3. **What does sorting by the end bring?** The most appointments in one room.
4. **Name a case in which greedy is wrong.** Coins 1, 3, 4 for 6.

## Quick revision

- Greedy only with a reason or after looking for a counterexample.
- Negative beginning: away with it.
- Intervals: merge by start, fit in by end, at the same time with +1 and -1.
- `max` for the end when merging.
- Ask: does touching count?

## Quick self-check

1. `merge([[1, 10], [2, 3]])`: what comes out?
2. Why not sort by length when fitting in meetings?
3. How do you find the free gaps of several people?

<details>
<summary>Answers</summary>

1. `[[1, 10]]`.
2. A short one can lie across the boundary of two long ones and prevent both.
3. Merge all the busy times, and then take the spaces in between.

</details>

## Resources

- [NeetCode: greedy and intervals](https://neetcode.io/roadmap): videos for the fourteen tasks
- [LeetCode: intervals](https://leetcode.com/tag/line-sweep/): further practice with the time line
- [Stanford: greedy algorithms](https://web.stanford.edu/class/cs161/): lecture notes with proofs

---

**Practise:** [the exercises for Topic 6](exercises/tasks.md) cover all the sub-topics of Dynamic programming and greedy.

**Previous:** [14: Dynamic programming](14_dynamic_programming.md) · **Next:** [16: Math and bit manipulation](16_math_and_bits.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2017_dsa/topic_06_dynamic_programming_and_greedy/15_greedy_and_intervals.md)*
