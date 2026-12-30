# 12: Backtracking

**[Topic 5: Backtracking and graphs](../README.md#topic-5-backtracking-and-graphs)** · **Sub-topic 12 of 16** · [All topics](../README.md) · [Exercises for Topic 5](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [11: Heaps](../topic_04_trees_and_heaps/11_heaps.md) · **Next:** [13: Graphs](13_graphs.md)

---

## Overview

Trying out all the possibilities, but cleverly: choose something, carry on, **take it back**, choose the next. Backtracking sounds like brute force, and it is, except that it gives up a way as soon as it's clear that nothing will come of it. In this sub-topic, you learn a single template, with which nine of the 150 tasks can be solved.

**After this sub-topic you can**

- write the template from memory
- generate subsets, combinations and permutations
- avoid duplicates
- cut off early, and explain how much that saves
- search in a grid

**Why an AI Engineer needs it:** trying out combinations of settings, dividing a budget between tools, planning with conditions. Agents that try something, fail and take another way do the same. In interviews, backtracking is the test of whether you've understood recursion.

## 1. The template

```text
def go(state):
    if finished: save a COPY; return
    for choice in possible choices:
        if not permitted: continue        # cut off
        choose
        go(next state)
        take it back                      # restore the state
```

```mermaid
flowchart TD
    A["[ ]"] --> B["[1]"]
    A --> C["[2]"]
    A --> D["[3]"]
    B --> E["[1,2]"]
    B --> F["[1,3]"]
    C --> G["[2,3]"]
    E --> H["[1,2,3]"]
```

**How to read this diagram**

You're looking for all the subsets of [1, 2, 3]. At the top is the empty list, and each arrow takes one more number.

1. **From `[ ]`,** you can begin with 1, 2 or 3.
2. **From `[1]`,** it goes on to `[1,2]` or `[1,3]`.
3. **From `[1,2]`,** only `[1,2,3]` is left.
4. **From `[2]`,** only `[2,3]`. There's no `[2,1]`, because that would be the same as `[1,2]`. So you only ever take numbers that come later.

The program goes along the leftmost way first, right to the bottom: `[ ]`, `[1]`, `[1,2]`, `[1,2,3]`. Then it goes back one step, takes the last number away and tries the next one. This going back is what gives backtracking its name.

There are 8 boxes, and these are exactly the 8 subsets. With n numbers, there are 2^n of them.

Every task is a tree of decisions. You go through it by depth-first search. The path from the root is the current state, that's **one** list that grows and shrinks.

## 2. Subsets

```python
def subsets(items):
    result, path = [], []
    def go(start):
        result.append(path.copy())                        # every state is a solution
        for i in range(start, len(items)):
            path.append(items[i])
            go(i + 1)                                     # only later ones, otherwise [1,2] and [2,1]
            path.pop()
    go(0)
    return result

print(subsets([1, 2, 3]))
```

```text
[[], [1], [1, 2], [1, 2, 3], [1, 3], [2], [2, 3], [3]]
```

`path.copy()` is the most important detail. Without the copy, the result contains the same list eight times, and it's empty at the end.

`start` ensures that one only looks forward. This way, each combination arises only once.

## 3. Combinations with a target

*Which combinations add up to the target? Each number may be used as often as you like.*

```python
def combination_sum(numbers, target):
    numbers, result, path = sorted(numbers), [], []
    def go(start, left):
        if left == 0: result.append(path.copy()); return
        for i in range(start, len(numbers)):
            if numbers[i] > left: break                   # sorted: all the others are too large too
            path.append(numbers[i])
            go(i, left - numbers[i])                      # i, not i + 1: may be used again
            path.pop()
    go(0, target)
    return result

def combination_once(numbers, target):
    """Each number only once, and the input may contain duplicates."""
    numbers, result, path = sorted(numbers), [], []
    def go(start, left):
        if left == 0: result.append(path.copy()); return
        for i in range(start, len(numbers)):
            if numbers[i] > left: break
            if i > start and numbers[i] == numbers[i - 1]: continue     # same number at the same place: already had
            path.append(numbers[i]); go(i + 1, left - numbers[i]); path.pop()
    go(0, target)
    return result

print(combination_sum([2, 3, 6, 7], 7), combination_once([10, 1, 2, 7, 6, 1, 5], 8))
```

```text
[[2, 2, 3], [7]] [[1, 1, 6], [1, 2, 5], [1, 7], [2, 6]]
```

The line `i > start and equal to the previous one` prevents duplicates. In words: "**at this place** of the path, I've already tried out this number." `i > start` and not `i > 0`, because the same number may well come at the next place.

Three small differences decide:

| | Next start | Duplicates in the input |
|---|---|---|
| Once each | `i + 1` | |
| As often as you like | `i` | |
| No equal combinations | `i + 1` | sort and skip |
| Order counts | always 0, with "used" | |

## 4. Permutations

*All orders.* Now `[1, 2]` and `[2, 1]` are different. So look at all of them each time, and remember which have been used:

```python
def permutations(items):
    result, path, used = [], [], set()
    def go():
        if len(path) == len(items): result.append(path.copy()); return
        for x in items:
            if x in used: continue
            used.add(x); path.append(x)
            go()
            path.pop(); used.remove(x)
    go()
    return result

print(permutations([1, 2, 3]))
```

```text
[[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]]
```

**Take back everything that you changed**, in reverse order. Two changes, two times back.

At work: `itertools.permutations`, `combinations`, `product`. In an interview, by hand.

## 5. Letters and brackets

```python
KEYS = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl", "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}

def letters(digits):
    if not digits: return []
    result = [""]
    for d in digits: result = [r + c for r in result for c in KEYS[d]]
    return result

def brackets(n):
    result = []
    def go(text, opened, closed):
        if len(text) == 2 * n: result.append(text); return
        if opened < n: go(text + "(", opened + 1, closed)
        if closed < opened: go(text + ")", opened, closed + 1)             # only close what's open
    go("", 0, 0)
    return result

print(letters("23"), brackets(3))
```

```text
['ad', 'ae', 'af', 'bd', 'be', 'bf', 'cd', 'ce', 'cf'] ['((()))', '(()())', '(())()', '()(())', '()()()']
```

With `brackets`, there's no `pop`: `text + "("` creates a new string, and the old one stays unchanged. Unchangeable values take care of taking back by themselves.

The condition `closed < opened` is cutting off: only valid beginnings are pursued. Otherwise, one would have to generate all 64 strings and check them.

## 6. Cutting off early

*N queens on a board with n x n fields, none threatens another.* Without cutting off, there are 16 million ways to put one queen in each row with n = 8. With checking at each step:

```python
def queens(n):
    cols, up, down, path, found, visited = set(), set(), set(), [], [], 0
    def ok(r, c): return c not in cols and r + c not in up and r - c not in down
    def go(r):
        nonlocal visited; visited += 1
        if r == n: found.append(path.copy()); return
        for c in range(n):
            if not ok(r, c): continue                                       # cut off
            cols.add(c); up.add(r + c); down.add(r - c); path.append(c)
            go(r + 1)
            cols.remove(c); up.remove(r + c); down.remove(r - c); path.pop()
    go(0)
    return found, visited

for n in (4, 6, 8):
    found, visited = queens(n)
    print(f"n = {n}: {len(found):3} solutions, {visited:6,} states visited, without cutting off up to {sum(n ** i for i in range(n + 1)):12,}")
print(*("".join("Q" if c == q else "." for c in range(4)) for q in queens(4)[0][0]), sep="\n")
```

```text
n = 4:   2 solutions,     17 states visited, without cutting off up to          341
n = 6:   4 solutions,    153 states visited, without cutting off up to       55,987
n = 8:  92 solutions,  2,057 states visited, without cutting off up to   19,173,961
.Q..
...Q
Q...
..Q.
```

All the fields on a diagonal have the same `r + c` or `r - c`. So three sets are enough to check in O(1).

**The earlier you recognise that it doesn't work, the more is saved.** That's why one sorts, chooses the tightest place first, and calculates limits: "even if everything goes well from here, it won't be better than the best so far."

## 7. In a grid

```python
def word_exists(grid, word):
    rows, cols = len(grid), len(grid[0])
    def go(r, c, i):
        if i == len(word): return True
        if not (0 <= r < rows and 0 <= c < cols) or grid[r][c] != word[i]: return False
        grid[r][c] = "#"                                                    # used
        found = any(go(r + dr, c + dc, i + 1) for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0)))
        grid[r][c] = word[i]                                                # give back
        return found
    return any(go(r, c, 0) for r in range(rows) for c in range(cols))

grid = [list("ABCE"), list("SFCS"), list("ADEE")]
print(word_exists(grid, "ABCCED"), word_exists(grid, "SEE"), word_exists(grid, "ABCB"))

def palindrome_parts(s):
    return [[]] if not s else [[s[:i], *rest] for i in range(1, len(s) + 1) if s[:i] == s[:i][::-1] for rest in palindrome_parts(s[i:])]
print(palindrome_parts("aab"))
```

```text
True True False
[['a', 'a', 'b'], ['aa', 'b']]
```

Compared with [13: Graphs](13_graphs.md): there, "visited" stays marked, because one wants to see every field once. Here, it's given back, because another way may use the same field.

```text
looking for ABCCED

A  B  C  E          [A][B][C] E             A at (0,0), B to the right, C to the right
S  F  C  S           S  F [C] S             C below it
A  D  E  E           A [D][E] E             E below it, D to the left: found

A used field becomes "#", so that nobody goes back to it. On the way back, the letter returns.
```

**How to read this diagram**

You're looking for the word ABCCED in a grid of letters. On the left is the grid, and on the right the way that was found is in brackets.

1. **A at the top left** is the start.
2. **B and C** are to the right of it.
3. **The second C** is below the first one.
4. **E is below that,** and **D** is to the left of it. The word is complete.

At each letter, the program tries all four directions. If the next letter doesn't fit anywhere, it goes back one step and tries another direction.

The last sentence below the grid is important: a used field is marked, so that the same letter isn't used twice. On the way back, the letter **has to be** put back again. If you forget this, it's missing for all the other ways, and the program doesn't find some words, although they're there.

## 8. How expensive is it?

| | Number | For n = 20 |
|---|---|---|
| Subsets | 2^n | 1 million |
| Permutations | n! | 2.4 x 10^18: hopeless |
| Fixed length k from b choices | b^k | |

If n is small (up to 20 with subsets, up to 10 with permutations), backtracking is intended. If only the **number** or the **best value** is asked for and not all the solutions, first think of dynamic programming ([14: Dynamic programming](../topic_06_dynamic_programming_and_greedy/14_dynamic_programming.md)).

## 9. Practice problems

Nine of the NeetCode 150:

| Problem | Level | Hint |
|---|---|---|
| [Subsets](https://leetcode.com/problems/subsets/) | Medium | Every state is a solution |
| [Combination Sum](https://leetcode.com/problems/combination-sum/) | Medium | Start stays at i |
| [Combination Sum II](https://leetcode.com/problems/combination-sum-ii/) | Medium | Sort, skip equal ones |
| [Permutations](https://leetcode.com/problems/permutations/) | Medium | Remember the used ones |
| [Subsets II](https://leetcode.com/problems/subsets-ii/) | Medium | Skip as in Combination Sum II |
| [Word Search](https://leetcode.com/problems/word-search/) | Medium | Mark and give back |
| [Palindrome Partitioning](https://leetcode.com/problems/palindrome-partitioning/) | Medium | Where's the next cut? |
| [Letter Combinations of a Phone Number](https://leetcode.com/problems/letter-combinations-of-a-phone-number/) | Medium | One digit per level |
| [N-Queens](https://leetcode.com/problems/n-queens/) | Hard | Three sets for column and diagonals |

## How an AI Engineer uses this

You have 6,000 tokens of context and 14 candidate sections with a score and a length. By greedy choice (best score first), you take a long one, and three good short ones no longer fit. Which selection has the highest total score? Here with 7 of them:

```python
SECTIONS = [(90, 3000), (60, 1500), (58, 1500), (55, 1400), (50, 1600), (30, 700), (20, 900)]       # score, tokens

def greedy(limit):
    total = used = 0
    for score, size in sorted(SECTIONS, reverse=True):
        if used + size <= limit: total += score; used += size
    return total, used

def best_selection(limit):
    items, best, visited = sorted(SECTIONS, key=lambda s: -s[0] / s[1]), (0, []), 0
    def go(i, score, used, path):
        nonlocal best, visited; visited += 1
        if score > best[0]: best = (score, path)
        if i == len(items) or score + sum(s for s, _ in items[i:]) <= best[0]: return         # can't become better any more
        if used + items[i][1] <= limit: go(i + 1, score + items[i][0], used + items[i][1], [*path, items[i]])
        go(i + 1, score, used, path)
    go(0, 0, 0, [])
    return best[0], sum(t for _, t in best[1]), visited

print("greedy (score, tokens):", greedy(6_000), "| best (score, tokens, states):", best_selection(6_000), "of", 2 ** (len(SECTIONS) + 1) - 1)
```

```text
greedy (score, tokens): (208, 6000) | best (score, tokens, states): (223, 6000, 74) of 255
```

The limit "can't become better any more" cuts off most of it. For 14 sections, that's immediately done. For 1,000, one would take dynamic programming or stay with greedy, sorted by score **per token**.

And honestly: in most RAG systems, greedy is enough. It's good to know what one gives up with it, and to have measured it once.

## Common mistakes

- `result.append(path)` without a copy.
- Forgetting to take something back, or only taking back half of it.
- `i > 0` instead of `i > start` when skipping.
- `go(start + 1)` instead of `go(i + 1)`.
- Only checking at the end instead of cutting off early.
- Backtracking for tasks in which only the number is asked for.

## Interview questions with answers

**Question 1: Generate all the subsets of a list.**

**Answer:** Each element is either in or not, so there are 2^n subsets. I build a path: save the current state, then add each later element, carry on recursively, and remove it again. Because I only look at later elements, each subset arises once. When saving, I copy the path, because it changes later. O(n x 2^n) time, since every copy takes up to n. If the list contains duplicates, I sort and skip an element if it's the same as the previous one at the same level.

**Why it matters:** The basic form from which all the others follow. The copy and the start index are the points that they pay attention to.

**Real example:** Testing which combination of three out of five retrieval steps brings the best result: ten combinations, each one an eval run.

**Follow-up:** Without recursion? **Answer:** Begin with `[[]]`, and for each element, add all existing ones plus this element. Or count from 0 to 2^n - 1 and read the bits as "in or not".

---

**Question 2: What's the difference between backtracking and dynamic programming?**

**Answer:** Backtracking goes through the possibilities themselves, and is necessary if all the solutions are wanted, or if the state can't be summarised briefly. Dynamic programming uses the fact that many ways lead to the same intermediate state: it calculates each state once and remembers the result. It provides the number or the best value, not all the solutions. If I notice in backtracking that the function depends only on a few values, for example position and remaining amount, then I put `@cache` over it, and have DP.

**Why it matters:** The transition between the two is a frequent follow-up task: "And if only the number is wanted?"

**Real example:** All combinations of coins: backtracking. The number of combinations: DP.

**Follow-up:** What's branch and bound? **Answer:** Backtracking with a limit: a way is given up if even its best possible result isn't better than the best one found so far.

### More questions, short answers

1. **Why `path.copy()`?** Otherwise all results refer to the same list.
2. **How do you avoid equal combinations?** Sort, and skip equal ones at the same level.
3. **How many permutations of 10 elements?** 3.6 million.
4. **What makes backtracking quick?** Cutting off early.

## Quick revision

```text
finished? copy. for each choice: permitted? choose, go on, take back.
```

- Subsets: `i + 1`. As often as you like: `i`. Order: "used".
- Duplicates: sort, `i > start`.
- Take back everything that was changed.
- Only number or best value: think of DP.

## Quick self-check

1. What happens if you write `result.append(path)`?
2. How many subsets does a list with 10 elements have?
3. In `word_exists`: why is the field given back?

<details>
<summary>Answers</summary>

1. All the entries are the same list, and it's empty at the end.
2. 1,024, including the empty one.
3. Because another way from another starting field may need it.

</details>

## Resources

- [NeetCode: backtracking](https://neetcode.io/roadmap): videos for the nine tasks
- [LeetCode: backtracking](https://leetcode.com/tag/backtracking/): further practice
- [Python: itertools](https://docs.python.org/3/library/itertools.html): ready-made combinations and permutations

---

**Practise:** [the exercises for Topic 5](exercises/tasks.md) cover all the sub-topics of Backtracking and graphs.

**Previous:** [11: Heaps](../topic_04_trees_and_heaps/11_heaps.md) · **Next:** [13: Graphs](13_graphs.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2017_dsa/topic_05_backtracking_and_graphs/12_backtracking.md)*
