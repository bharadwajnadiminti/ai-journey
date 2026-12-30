# 1: Solving problems and Big-O

**[Topic 1: Big-O, arrays and hashing](../README.md#topic-1-big-o-arrays-and-hashing)** · **Sub-topic 1 of 16** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Next:** [2: Arrays and hashing](02_arrays_and_hashing.md)

---

## Overview

Data structures and algorithms aren't about learning 150 solutions by heart. They're about around 15 patterns, and about recognising which one fits. Before the first pattern, you need two tools: a **method** for tasks you've never seen, and **Big-O**, to say how good a solution is before you run it.

**After this sub-topic you can**

- approach an unknown task in seven steps
- explain Big-O and read it off from code
- derive from the limits in the task which solution is quick enough
- judge memory use
- know the costs of the usual Python operations

**Why an AI Engineer needs it:** in interviews, there's nearly always at least one round with it. And at work: comparing 50,000 chunks with each other takes 10 minutes or 0.1 seconds, depending on whether you see the nested loop.

## 1. The method

```mermaid
flowchart LR
    A["Understand<br/>input, output, limits"] --> B["Example<br/>by hand"] --> C["Simple solution<br/>+ its Big-O"] --> D["What's calculated<br/>twice?"] --> E["Pattern"] --> F["Write"] --> G["Test<br/>edge cases"]
```

**How to read this diagram**

Seven steps from left to right. Notice how late "Write" comes.

1. **Understand:** what goes in, what comes out, and how large can it get?
2. **An example by hand.**
3. **The simple solution and its Big-O.** It doesn't have to be good. It has to be right.
4. **What's calculated twice?** This is the most important question. Every improvement comes from here.
5. **Pattern:** is this a dictionary, two pointers, a window?
6. **Write.**
7. **Test** with edge cases: empty, a single element, all the same.

If you skip steps 1 to 3, you often write a solution to a different task. With the seven steps, you also always have something to say in an interview, even if you don't see the best solution immediately.

Let's go through it with a real task: **"Given is a list of chunk IDs. Does any ID occur twice?"**

1. **Understand**: only yes or no? How many? Can it be empty? (Then no.)
2. **Example**: `[4, 7, 4]` gives yes, `[4, 7]` gives no.
3. **Simple solution**: compare each one with each other one.
4. **What's done twice?** For each ID, I look through all the others again. The question behind it is: "have I already seen this one?"
5. **Pattern**: "already seen?" is what a set answers immediately.
6. **Write**, 7. **Test**: empty, one element, all the same.

```python
def has_duplicate_slow(ids):
    steps = 0
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            steps += 1
            if ids[i] == ids[j]:
                return True, steps
    return False, steps

def has_duplicate(ids):
    seen, steps = set(), 0
    for x in ids:
        steps += 1
        if x in seen:
            return True, steps
        seen.add(x)
    return False, steps

print([has_duplicate(x)[0] for x in ([], [4], [4, 7], [4, 7, 4])])
for n in (500, 1_000, 2_000, 4_000):
    ids = list(range(n))                                    # worst case: no duplicate
    print(f"n = {n:5}: slow {has_duplicate_slow(ids)[1]:9,} steps, quick {has_duplicate(ids)[1]:5,} steps")
```

```text
[False, False, False, True]
n =   500: slow   124,750 steps, quick   500 steps
n =  1000: slow   499,500 steps, quick 1,000 steps
n =  2000: slow 1,999,000 steps, quick 2,000 steps
n =  4000: slow 7,998,000 steps, quick 4,000 steps
```

With twice as many IDs, the slow version needs four times as many steps, the quick one twice as many. This **growth** is what counts. How long one step takes depends on the computer.

## 2. What Big-O says

Big-O describes how the effort **grows** when the input grows. Constants and smaller parts are left out: `3n + 20` is O(n).

```python
from math import log2

print(f"{'n':>9} {'log n':>7} {'n':>12} {'n log n':>14} {'n^2':>18} {'2^n':>10}")
for n in (10, 1_000, 1_000_000):
    print(f"{n:9,} {log2(n):7.0f} {n:12,} {n * log2(n):14,.0f} {n * n:18,} {'1,024' if n == 10 else 'hopeless':>10}")
```

```text
        n   log n            n        n log n                n^2        2^n
       10       3           10             33                100      1,024
    1,000      10        1,000          9,966          1,000,000   hopeless
1,000,000      20    1,000,000     19,931,569  1,000,000,000,000   hopeless
```

| Name | Typical | Example |
|---|---|---|
| O(1) | Dictionary, access by index | `prices["a"]` |
| O(log n) | Halving again and again | Binary search |
| O(n) | One pass | Sum, maximum |
| O(n log n) | Sorting | `sorted()` |
| O(n^2) | Two nested loops | All pairs |
| O(2^n) | All subsets | Trying everything out |

```text
steps when n doubles from 1,000 to 2,000

O(1)          1          ->  1              stays the same
O(log n)      10         ->  11             one more
O(n)          1,000      ->  2,000          x 2
O(n log n)    9,966      ->  21,932         a little more than x 2
O(n^2)        1,000,000  ->  4,000,000      x 4
```

**How to read this diagram**

The table shows what happens when your data double, from 1,000 to 2,000 elements. That's the question that Big-O answers.

1. **O(1):** nothing changes. One look into a dictionary stays one look.
2. **O(log n):** one single additional step.
3. **O(n):** twice as long.
4. **O(n log n):** a little more than twice as long.
5. **O(n^2):** four times as long.

You can use this in reverse as well. Measure your program with 1,000 and with 2,000 elements. If it takes four times as long, there's a loop inside a loop somewhere, even if you can't see it. Perhaps it's hidden in an `in` on a list.

Big-O says nothing about seconds. It only says how it **grows**. That's exactly what decides whether something still works with ten times as many users.

## 3. Reading it off from code

- **One after the other**: add, the larger one wins. O(n) + O(n log n) = O(n log n).
- **Nested**: multiply.
- **Halved each time**: log n.
- **Two inputs** have two letters: O(n x m). Not simply n^2.
- **Hidden loops**: `x in list`, `list.insert(0, x)`, `list[1:]`, `sum()`, `max()` go through everything. In a loop, they turn O(n) into O(n^2).

```python
def count_steps(n):
    a = sum(1 for i in range(n) for j in range(n))                    # nested
    b = sum(1 for i in range(n) for j in range(i))                    # only the earlier ones
    c, i = 0, n
    while i > 1: i //= 2; c += 1                                      # halved
    d = sum(1 for i in range(n)) + sum(1 for i in range(n))           # one after the other
    return a, b, c, d

print("n = 1,000:", count_steps(1_000))
```

```text
n = 1,000: (1000000, 499500, 9, 2000)
```

The second one takes half as many steps as the first, and is still O(n^2): half of a square remains a square when growing.

## 4. The costs in Python

| Operation | list | dict / set | deque | heapq |
|---|---|---|---|---|
| Access by index or key | O(1) | O(1) | O(n) in the middle | smallest: O(1) |
| `x in ...` | **O(n)** | O(1) | O(n) | O(n) |
| Add at the end | O(1) | O(1) | O(1) | O(log n) |
| Remove at the end | O(1) | | O(1) | |
| Insert or remove at the beginning | **O(n)** | | O(1) | remove the smallest: O(log n) |
| Sort | O(n log n) | | | |

The two bold ones are the most frequent hidden brakes. In addition, joining strings with `+=` in a loop. It's better to collect in a list and use `"".join(...)`.

O(1) for `dict` and `set` holds **on average**. That's enough for interviews and practice.

## 5. The limits tell you the solution

Tasks nearly always give the size of the input. A rule of thumb: Python manages around 10 million simple steps per second.

| n up to | Good enough | Think of |
|---|---|---|
| 20 | O(2^n) | Try everything out, backtracking |
| 500 | O(n^3) | Three loops, DP over ranges |
| 5,000 | O(n^2) | All pairs, two-dimensional DP |
| 100,000 | O(n log n) | Sorting, heap, binary search |
| 10,000,000 | O(n) | Hashing, two pointers, one pass |
| more | O(log n) | Binary search, formula |

That's information that you may use. "n up to 100,000" practically says: no nested loops.

## 6. Memory

The same letters, for additional memory. The `set` from above needs O(n) memory, the slow solution O(1). Often, you **buy time with memory**, and that's nearly always a good deal. But say it aloud: "O(n) time, O(n) memory. Without additional memory, I could sort first: O(n log n)."

With recursion, the depth of the call stack counts too ([8: Recursion](../topic_03_linked_lists_and_recursion/08_recursion.md)).

## 7. Best, average, worst

`has_duplicate` can already be finished after two elements. Big-O usually means the **worst** case, if nobody says anything else. **Amortised** means: on average over many operations. `list.append` is occasionally expensive, when the list has to move, but over many calls O(1).

## 8. Which pattern? A first map

| Signal in the task | Pattern |
|---|---|
| "Already seen", "how often", "find the pair" | [2: Arrays and hashing](02_arrays_and_hashing.md) |
| Sorted, pairs, from both ends | [3: Two pointers](../topic_02_pointers_windows_stacks/03_two_pointers.md) |
| Longest or shortest **continuous** part | [4: Sliding window](../topic_02_pointers_windows_stacks/04_sliding_window.md) |
| Matching brackets, next larger one | [5: Stacks](../topic_02_pointers_windows_stacks/05_stacks.md) |
| Sorted, or "smallest value that's enough" | [6: Binary search](../topic_02_pointers_windows_stacks/06_binary_search.md) |
| The k largest, merging | [11: Heaps](../topic_04_trees_and_heaps/11_heaps.md) |
| All possibilities, small n | [12: Backtracking](../topic_05_backtracking_and_graphs/12_backtracking.md) |
| Dependencies, connections, shortest way | [13: Graphs](../topic_05_backtracking_and_graphs/13_graphs.md) |
| Number of ways, best value with choices | [14: Dynamic programming](../topic_06_dynamic_programming_and_greedy/14_dynamic_programming.md) |
| Appointments, ranges | [15: Greedy and intervals](../topic_06_dynamic_programming_and_greedy/15_greedy_and_intervals.md) |

```mermaid
flowchart TB
    A{"What does the task want?"} -->|"find, count, pair"| B{"sorted?"}
    B -->|"no"| B1["dictionary or set"]
    B -->|"yes"| B2["two pointers,<br/>binary search"]
    A -->|"continuous part"| C["sliding window"]
    A -->|"connections, ways"| D["graph: BFS, DFS"]
    A -->|"all possibilities"| E["backtracking"]
    A -->|"only the number or<br/>the best value"| F["dynamic programming"]
    A -->|"the k best"| G["heap"]
```

**How to read this diagram**

You're reading a new task and don't know where to begin. Look for the words that describe it best.

1. **Find, count, pair:** if the data aren't sorted, a dictionary or a set. If they are, two pointers or binary search.
2. **A continuous part,** such as "the longest section in which ...": sliding window.
3. **Connections, ways, neighbours:** a graph with BFS or DFS.
4. **All the possibilities,** such as "print all the combinations": backtracking.
5. **Only the number or the best value,** such as "how many ways are there": dynamic programming.
6. **The k best:** a heap.

Look closely at the fourth and fifth. The task sounds nearly the same. But if only the number is asked for, you don't have to create all of them, and it gets very much faster.

This map isn't a law. It's only a good first guess that you then test with an example.

## 9. How to practise

- **25 minutes on your own.** Then a hint, not the solution. Then another 15.
- If you've looked up the solution: close it, and **write it from memory**. Otherwise you've read and not practised.
- **Again** after 3 days and after 2 weeks.
- **One pattern at a time**, 5 to 10 tasks. Then mix, because in an interview, nobody tells you the pattern.
- After each task, one line: "Signal: ..., idea: ..., mistake: ...". This list is your best material for revision.

The problems at the end of each note together make up the **NeetCode 150**, a well-known selection. You don't need any others.

## How an AI Engineer uses this

You remove near duplicates from 50,000 chunks before they go into the index. First version: compare each one with each other one. 1.25 billion comparisons. After 20 minutes, you stop it.

You look with Big-O eyes: O(n^2), n = 50,000. What's being repeated? You're looking for "the same text except for capital letters and spaces". So normalise, build the hash, and look into a set. O(n), 0.2 seconds, and it finds 90% of them.

For the remaining, really similar ones, you don't compare all pairs either: the vector database gives you the 5 nearest neighbours for each chunk. n times log n instead of n times n.

Nobody asked you to "solve an algorithm task". It was a script that didn't finish.

## Common mistakes

- Starting to write without having understood the example.
- `if x in list` within a loop.
- Forgetting that slicing copies: `rest = items[1:]` is O(n).
- Only stating the time, not the memory.
- Looking up the solution after 5 minutes. Or after 2 hours.
- Solving a task once and calling it "done".

## Interview questions with answers

**Question 1: What does O(n log n) mean, and where does it come from with sorting?**

**Answer:** The effort grows slightly faster than the input: with twice as much, a little more than twice as long. With merge sort, one halves the data until only single elements remain. That's log n levels. On each level, all n elements are looked at once when merging. So n times log n. With comparisons alone, sorting can't be done faster. Python's `sorted` is of this kind, and with data that's already nearly sorted, close to O(n).

**Why it matters:** Whoever can explain where the log comes from has understood it and hasn't learned a table.

**Real example:** With a million rows, that's 20 million steps instead of a trillion with comparing all the pairs.

**Follow-up:** Is O(n) always faster than O(n log n)? **Answer:** For large n, yes. For small ones, the constant can decide: sorting in C is often quicker than a loop in Python.

---

**Question 2: Your solution is O(n^2). The interviewer asks: "Can you do it better?" What do you do?**

**Answer:** I ask what's being calculated repeatedly. If the inner loop searches, a dictionary or set can help. If order plays a role, I look at whether sorting allows two pointers or binary search. If it's about a continuous part, a window. In addition, I look for the lower limit: I have to look at each element at least once, so better than O(n) is hardly possible. And I say what the improvement costs in memory.

**Why it matters:** The question nearly always means "yes, it can be done better". They want to see how you look for it.

**Real example:** "For each number, I look for the partner" becomes "have I already seen the partner?" and thereby O(n).

**Follow-up:** And if you don't find anything? **Answer:** Write down the slow, correct solution, and explain where the time goes. Correct and slow beats quick and wrong.

### More questions, short answers

1. **What's `x in list`?** O(n). For a set O(1).
2. **What's amortised O(1)?** On average over many operations, although a single one may be expensive.
3. **What's the complexity of two loops one after the other?** O(n), not O(n^2).
4. **What does n up to 10^5 tell you?** At most O(n log n).

## Quick revision

```text
understand -> example -> simple -> what's done twice? -> pattern -> write -> test
```

- Constants out, the largest part counts.
- Nested multiplies, one after the other adds.
- Watch out for hidden loops: `in list`, `insert(0)`, slices.
- State time **and** memory.
- 25 minutes, hint, write from memory, repeat.

## Quick self-check

1. `for x in a: if x in b: ...` with two lists of length n. What's the complexity, and how do you improve it?
2. A task says n up to 20. What does that hint at?
3. `s += char` in a loop over n characters: what's the danger?

<details>
<summary>Answers</summary>

1. O(n^2). `b = set(b)` beforehand makes it O(n).
2. Trying out all possibilities is permitted.
3. Each time, the string can be copied, so O(n^2) in the worst case. Collect in a list and use `join`.

</details>

## Resources

- [NeetCode: roadmap](https://neetcode.io/roadmap): the 150 tasks in a sensible order, with videos
- [Python wiki: time complexity](https://wiki.python.org/moin/TimeComplexity): costs of all operations
- [Big-O cheat sheet](https://www.bigocheatsheet.com/): the curves at a glance

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Big-O, arrays and hashing.

**Next:** [2: Arrays and hashing](02_arrays_and_hashing.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2017_dsa/topic_01_arrays_and_hashing/01_problem_solving_and_big_o.md)*
