# 14: Dynamic programming

**[Topic 6: Dynamic programming and greedy](../README.md#topic-6-dynamic-programming-and-greedy)** · **Sub-topic 14 of 16** · [All topics](../README.md) · [Exercises for Topic 6](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [13: Graphs](../topic_05_backtracking_and_graphs/13_graphs.md) · **Next:** [15: Greedy and intervals](15_greedy_and_intervals.md)

---

## Overview

Dynamic programming (DP) has a bad reputation, undeservedly. It's recursion with a memory: every small task is solved once, and its result is reused. The difficult part isn't the code, but one sentence: **what does `f(i)` mean?** In this sub-topic, you learn a path with four steps with which you get to the solution, from climbing stairs to edit distance.

**After this sub-topic you can**

- recognise DP tasks
- formulate state, transition and beginning
- get from recursion with `@cache` to a table
- save memory
- solve the most important families: selecting, sequences, two strings, grid

**Why an AI Engineer needs it:** edit distance for comparing texts, tokenizing with the best division, alignment of speech and text, packing a context optimally. In interviews, it's the most feared group, and therefore the one in which preparation pays off most.

## 1. How to recognise it

Two signs:

1. **Number of ways, best value, or "is it possible?"** is asked for, not all the solutions.
2. You **choose** at each step, and the rest is the same task, only smaller.

If the same rests come up several times, DP is worthwhile.

## 2. The four steps

*A staircase with n steps. You take 1 or 2 at a time. How many ways are there to the top?*

**Step 1: a sentence.** `ways(i)` = number of ways to get to step i.

**Step 2: the last decision.** I came either from i - 1 or from i - 2. So `ways(i) = ways(i - 1) + ways(i - 2)`.

**Step 3: the beginning.** `ways(0) = 1` (stand still), `ways(1) = 1`.

**Step 4: write it.** First as recursion, with a memory:

```python
from functools import cache

@cache
def ways(i): return 1 if i < 2 else ways(i - 1) + ways(i - 2)

def ways_table(n):
    table = [1, 1] + [0] * (n - 1)
    for i in range(2, n + 1): table[i] = table[i - 1] + table[i - 2]
    return table[n]

def ways_small(n):
    before, now = 1, 1
    for _ in range(n - 1): before, now = now, before + now
    return now

print([ways(i) for i in range(8)], ways_table(50), ways_small(50))
```

```text
[1, 1, 2, 3, 5, 8, 13, 21] 20365011074 20365011074
```

```mermaid
flowchart LR
    A["Recursion<br/>O(2^n)"] -->|"+ @cache"| B["Top-down<br/>O(n) time, O(n) memory"] -->|"from small to large"| C["Table<br/>no recursion limit"] -->|"only the last ones"| D["O(1) memory"]
```

**How to read this diagram**

This is the way from a slow solution to a fast one. Read it from left to right. Each arrow is a small change.

1. **Recursion:** you write down the rule directly. It's right but extremely slow, because the same thing is calculated again and again.
2. **+ `@cache`:** one line above the function. Every intermediate result is remembered. O(2^n) becomes O(n).
3. **Table:** you calculate from small to large, without recursion. Then there's no problem with the recursion limit.
4. **Only the last ones:** if you only ever need the last two values, you don't have to keep the whole table.

The largest step is from the first box to the second. The others only make it a bit better.

**In an interview**, say this sequence aloud. It shows that you've understood the idea and haven't learned a finished table by heart.

**In an interview**: the recursion with `@cache` is a complete DP solution. Write it first. The table and saving memory come afterwards, if there's time or they ask.

**Effort:** number of states x work per state.

## 3. Take it or leave it

*Houses with money. Two neighbouring ones may not both be robbed. What's the most?*

`best(i)` = the most from the first i houses. The last decision: leave house i (`best(i - 1)`), or take it (`best(i - 2) + money`).

```python
def rob(houses):
    before, now = 0, 0
    for money in houses: before, now = now, max(now, before + money)
    return now

def rob_circle(houses):                                    # first and last are neighbours too
    return houses[0] if len(houses) == 1 else max(rob(houses[1:]), rob(houses[:-1]))

print(rob([2, 7, 9, 3, 1]), rob_circle([2, 3, 2]), rob([]))
```

```text
12 3 0
```

With the circle: either the first or the last isn't in. So solve it twice without a circle. **Reducing a new task to one that's been solved** is half of all the tricks.

```text
money              2     7     9     3     1

leave it           0     2     7     11    11       what the house before had
take it            2     7     11    10    12       two houses back + this money
best so far        2     7     11    11    12       the larger one
```

**How to read this diagram**

There are five houses with money in them, but you mustn't take two next to each other. The table is filled from left to right, one column per house.

1. **House 1 (2):** take it. Best: 2.
2. **House 2 (7):** take it, so 7, or leave it and stay at 2. Best: 7.
3. **House 3 (9):** take it: 9 plus the best from **two houses back** (2) is 11. Leave it: 7. Best: 11.
4. **House 4 (3):** take it: 3 + 7 is 10. Leave it: 11. Best: 11.
5. **House 5 (1):** take it: 1 + 11 is 12. Leave it: 11. Best: 12.

For each house, there are only two possibilities, and you take the better one. You don't need to know **which** houses were taken before. The best number up to there is enough. That's the core of dynamic programming.

## 4. Coins

*Fewest coins for an amount.* `need(a)` = fewest coins for a. The last coin was one of the kinds:

```python
def fewest_coins(coins, amount):
    need = [0] + [float("inf")] * amount
    for a in range(1, amount + 1):
        need[a] = min((need[a - c] + 1 for c in coins if c <= a), default=float("inf"))
    return need[amount] if need[amount] < float("inf") else -1

def number_of_ways(coins, amount):
    count = [1] + [0] * amount
    for c in coins:                                        # coins outside: 1+2 and 2+1 only count once
        for a in range(c, amount + 1): count[a] += count[a - c]
    return count[amount]

print(fewest_coins([1, 2, 5], 11), fewest_coins([1, 3, 4], 6), fewest_coins([2], 3), number_of_ways([1, 2, 5], 5))
```

```text
3 2 -1 4
```

`[1, 3, 4]` for 6: greedy takes 4 + 1 + 1 = 3 coins. The best is 3 + 3. That's why greedy isn't enough here ([15: Greedy and intervals](15_greedy_and_intervals.md)).

**The knapsack**: each thing only **once**. Then the amounts have to be gone through **backwards**, otherwise the same thing is used twice:

```python
def can_split_evenly(numbers):
    """Is there a selection with half of the total?"""
    total = sum(numbers)
    if total % 2: return False
    reachable = {0}
    for x in numbers: reachable |= {s + x for s in reachable if s + x <= total // 2}
    return total // 2 in reachable

def best_pack(items, limit):
    best = [0] * (limit + 1)
    for value, size in items:
        for free in range(limit, size - 1, -1): best[free] = max(best[free], best[free - size] + value)     # backwards!
    return best[limit]

print(can_split_evenly([1, 5, 11, 5]), can_split_evenly([1, 2, 3, 5]), best_pack([(90, 30), (60, 15), (58, 15), (55, 14), (50, 16)], 60))
```

```text
True False 223
```

That's the context packing from [12: Backtracking](../topic_05_backtracking_and_graphs/12_backtracking.md), now also quick for 1,000 sections (sizes in units of 100 tokens).

```text
coins 1, 3, 4

amount     0   1   2   3   4   5   6
need       0   1   2   1   1   2   ?
                   |   |       |
                   |   |       +--  last coin 1: need(5) + 1 = 3
                   |   +----------  last coin 3: need(3) + 1 = 2   the best
                   +--------------  last coin 4: need(2) + 1 = 3
```

**How to read this diagram**

There are coins of 1, 3 and 4. How many do you need at least for 6? The lower line is already known up to 5.

Ask yourself: which coin was the **last** one? There are only three possibilities.

1. **The last one was a 1:** then there were 5 before. need(5) is 2, plus this one is 3.
2. **It was a 3:** then there were 3 before. need(3) is 1, plus this one is 2.
3. **It was a 4:** then there were 2 before. need(2) is 2, plus this one is 3.

The smallest is 2, so 3 + 3.

If you'd always taken the largest coin first, you'd have got 4 + 1 + 1, so three coins. That's why "always take the largest" doesn't work here, and you have to compare all the possibilities.

## 5. Sequences and strings

*Longest increasing subsequence.* `length(i)` = longest one that **ends at i**. "Ends at i" is a very frequent form of the sentence.

```python
import bisect

def longest_increasing(nums):
    length = []
    for i, x in enumerate(nums): length.append(1 + max((length[j] for j in range(i) if nums[j] < x), default=0))
    return max(length, default=0)

def longest_increasing_fast(nums):
    ends = []                                              # smallest end of a sequence of length i + 1
    for x in nums:
        i = bisect.bisect_left(ends, x); ends[i:i + 1] = [x]
    return len(ends)

def can_split(text, words):
    """Can the text be put together from words?"""
    ok = [True] + [False] * len(text)
    for i in range(1, len(text) + 1): ok[i] = any(ok[i - len(w)] and text[:i].endswith(w) for w in words if len(w) <= i)
    return ok[-1]

print(longest_increasing([10, 9, 2, 5, 3, 7, 101, 18]), longest_increasing_fast([10, 9, 2, 5, 3, 7, 101, 18]), can_split("leetcode", ["leet", "code"]), can_split("catsandog", ["cats", "dog", "sand", "and", "cat"]))
```

```text
4 4 True False
```

*Palindromes in a text.* Here, extending is easier than a table: each palindrome has a middle (a character or a gap).

```python
def palindromes(s):
    count, best = 0, ""
    for middle in range(2 * len(s) - 1):
        left, right = middle // 2, (middle + 1) // 2
        while left >= 0 and right < len(s) and s[left] == s[right]:
            count += 1
            if right - left + 1 > len(best): best = s[left:right + 1]
            left -= 1; right += 1
    return count, best

print(palindromes("babad"), palindromes("aaa"))
```

```text
(7, 'bab') (6, 'aaa')
```

## 6. Two dimensions: two texts

*Edit distance: how many changes (insert, delete, replace) turn "kitten" into "sitting"?*

**Sentence:** `d(i, j)` = distance between the first i characters of a and the first j of b.
**Last decision:** last characters equal? Then `d(i-1, j-1)`. Otherwise 1 + the smallest of: replace `d(i-1, j-1)`, delete `d(i-1, j)`, insert `d(i, j-1)`.
**Beginning:** `d(i, 0) = i`, `d(0, j) = j`.

```python
def edit_distance(a, b, show=False):
    row = list(range(len(b) + 1)); rows = [row]
    for i, x in enumerate(a, 1):
        new = [i]
        for j, y in enumerate(b, 1): new.append(row[j - 1] if x == y else 1 + min(row[j - 1], row[j], new[j - 1]))
        row = new; rows.append(row)
    if show:
        print("     " + "  ".join(b))
        for c, r in zip(" " + a, rows): print(c, "".join(f"{v:3}" for v in r))
    return row[-1]

def longest_common(a, b):
    row = [0] * (len(b) + 1)
    for x in a:
        new = [0]
        for j, y in enumerate(b, 1): new.append(row[j - 1] + 1 if x == y else max(row[j], new[j - 1]))
        row = new
    return row[-1]

print(edit_distance("cat", "cart", show=True), edit_distance("kitten", "sitting"), longest_common("abcde", "ace"))
```

```text
     c  a  r  t
    0  1  2  3  4
c   1  0  1  2  3
a   2  1  0  1  2
t   3  2  1  1  1
1 3 3
```

Each cell only needs its neighbours above, to the left, and diagonally. So the previous row is enough: O(n x m) time, O(m) memory. Draw this table for two short words by hand once. After that, most two-string tasks are easy.

*Ways in a grid:* `ways(r, c) = ways(r - 1, c) + ways(r, c - 1)`. The same table.

```text
one field and its three neighbours

      d(i-1, j-1)      d(i-1, j)
           \              |
     replace, or          delete: + 1
     equal: + 0            |
             \            v
      d(i, j-1)  ---->  d(i, j)  =  the smallest of the three
            insert: + 1
```

**How to read this diagram**

You're comparing two texts and want to know how many changes turn one into the other. Each field in a table belongs to two beginnings: the first `i` letters of one text, and the first `j` of the other.

The new field at the bottom right is calculated from three neighbours that are already known:

1. **From the top left:** the last letters are replaced, plus 1. If they're the same, it costs nothing.
2. **From above:** a letter is deleted, plus 1.
3. **From the left:** a letter is inserted, plus 1.

The smallest of the three wins.

So you fill in the table row by row, and the answer is at the very bottom right. You find this picture in many tasks with two texts. Only the costs change, and the three arrows stay.

## 7. When there's more state

*Shares: buy, sell, and after selling, one day of break.* A day isn't enough as a state. It also depends on **whether I currently hold a share**. So several values per day:

```python
def best_profit(prices):
    holding, sold, free = float("-inf"), float("-inf"), 0
    for p in prices: holding, sold, free = max(holding, free - p), holding + p, max(free, sold)
    return max(sold, free)

def largest_product(nums):
    best = high = low = nums[0]
    for x in nums[1:]:
        high, low = max(x, high * x, low * x), min(x, high * x, low * x)      # a negative one turns small into large
        best = max(best, high)
    return best

print(best_profit([1, 2, 3, 0, 2]), largest_product([2, 3, -2, 4]), largest_product([-2, 3, -4]))
```

```text
3 6 24
```

If your transition doesn't work, information is usually missing in the state. Ask: "What do I need to know from the past?"

## 8. Overview of the families

| Family | Sentence | Examples |
|---|---|---|
| One step back | "best up to i" | Stairs, houses, decode |
| Ends at i | "best that ends at i" | Increasing, maximum product |
| Amount | "for amount a" | Coins, halving, target sum |
| Two texts | "first i and first j" | Edit distance, common sequence |
| Grid | "up to field (r, c)" | Ways, longest path |
| Range | "for the part from i to j" | Balloons |
| Mode | "on day i in state s" | Shares |

## 9. Practice problems

Twenty-three of the NeetCode 150. First with one dimension:

| Problem | Level | Hint |
|---|---|---|
| [Climbing Stairs](https://leetcode.com/problems/climbing-stairs/) | Easy | From where did I come? |
| [Min Cost Climbing Stairs](https://leetcode.com/problems/min-cost-climbing-stairs/) | Easy | The cheaper one of two |
| [House Robber](https://leetcode.com/problems/house-robber/) | Medium | Take or leave |
| [House Robber II](https://leetcode.com/problems/house-robber-ii/) | Medium | Twice without the circle |
| [Longest Palindromic Substring](https://leetcode.com/problems/longest-palindromic-substring/) | Medium | Extend from the middle |
| [Palindromic Substrings](https://leetcode.com/problems/palindromic-substrings/) | Medium | The same, count |
| [Decode Ways](https://leetcode.com/problems/decode-ways/) | Medium | Last one digit or two |
| [Coin Change](https://leetcode.com/problems/coin-change/) | Medium | Which was the last coin? |
| [Maximum Product Subarray](https://leetcode.com/problems/maximum-product-subarray/) | Medium | Remember the smallest too |
| [Word Break](https://leetcode.com/problems/word-break/) | Medium | Which was the last word? |
| [Longest Increasing Subsequence](https://leetcode.com/problems/longest-increasing-subsequence/) | Medium | Ends at i |
| [Partition Equal Subset Sum](https://leetcode.com/problems/partition-equal-subset-sum/) | Medium | Which sums can be reached? |

With two:

| Problem | Level | Hint |
|---|---|---|
| [Unique Paths](https://leetcode.com/problems/unique-paths/) | Medium | From above or from the left |
| [Longest Common Subsequence](https://leetcode.com/problems/longest-common-subsequence/) | Medium | Last characters equal? |
| [Best Time to Buy and Sell Stock with Cooldown](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-with-cooldown/) | Medium | Three modes |
| [Coin Change II](https://leetcode.com/problems/coin-change-ii/) | Medium | Coins outside |
| [Target Sum](https://leetcode.com/problems/target-sum/) | Medium | Dictionary: sum to number of ways |
| [Interleaving String](https://leetcode.com/problems/interleaving-string/) | Medium | i from the first, j from the second |
| [Longest Increasing Path in a Matrix](https://leetcode.com/problems/longest-increasing-path-in-a-matrix/) | Hard | DFS with `@cache` |
| [Distinct Subsequences](https://leetcode.com/problems/distinct-subsequences/) | Hard | Use the character or not |
| [Edit Distance](https://leetcode.com/problems/edit-distance/) | Medium | Three neighbours |
| [Burst Balloons](https://leetcode.com/problems/burst-balloons/) | Hard | Which one bursts **last**? |
| [Regular Expression Matching](https://leetcode.com/problems/regular-expression-matching/) | Hard | `*`: zero times or once more |

## How an AI Engineer uses this

**Word error rate.** Your speech recognition is to be evaluated. The usual metric is the edit distance over **words**, divided by the length of the right text:

```python
def word_error_rate(right, heard):
    r, h = right.lower().split(), heard.lower().split()
    return round(edit_distance(r, h) / len(r), 2)

print(word_error_rate("please open the travel policy", "please open a travel police"))
```

```text
0.4
```

The same function as above, unchanged, because lists can be compared just like strings. You also use it for: finding typing mistakes in product names, checking quotes from the model against the original ("at most 5% different"), showing differences between two prompt versions.

**The best division into tokens.** Some tokenizers (Unigram, used by SentencePiece) look for the division with the highest probability. It's `can_split`, only with "best value" instead of "is it possible?":

```python
SCORES = {"un": -3, "believ": -5, "able": -3, "unbeliev": -9, "u": -6, "n": -6, "believable": -7}
def best_tokens(text):
    best = [(0, [])] + [(float("-inf"), [])] * len(text)
    for i in range(1, len(text) + 1):
        best[i] = max((best[i - len(w)][0] + s, best[i - len(w)][1] + [w]) for w, s in SCORES.items() if text[:i].endswith(w)) if any(text[:i].endswith(w) for w in SCORES) else best[i]
    return best[-1]
print(best_tokens("unbelievable"))
```

```text
(-10, ['un', 'believable'])
```

## Common mistakes

- Starting to write before the sentence for the state is there.
- Beginning wrong: `ways(0)` is 1, not 0.
- Greedy where DP is necessary.
- With the knapsack, going forwards.
- Order of the loops with coins: combinations or orders?
- `[[0] * m] * n`: all the rows are the same list ([Lists and copies](../../01_python_basics/topic_01_fundamentals/03_lists_and_copies.md)).
- A changeable list as an argument with `@cache`.

## Interview questions with answers

**Question 1: How do you proceed with a DP task?**

**Answer:** First, I check whether a number, a best value or a yes/no is asked for, and whether decisions follow one another. Then I say in one sentence what my state means, for example "best value for the first i houses". I look at the last decision and get the transition from it. Then the smallest cases. I write it as recursion with memory, test with a small example, and name the effort: states times work per state. If desired, I turn it into a table and save memory by only keeping what the next step needs.

**Why it matters:** Whoever says this path aloud gets points, even if the code isn't quite finished.

**Real example:** With "Burst Balloons", the usual sentence doesn't help. "Which one bursts last?" makes the two sides independent. The sentence is the solution.

**Follow-up:** Top-down or bottom-up? **Answer:** Top-down is quicker to write and only calculates necessary states. Bottom-up has no recursion limit and allows saving memory.

---

**Question 2: Why isn't greedy enough for the coin problem?**

**Answer:** Because the best step now can lead to a worse rest. With coins of 1, 3 and 4 and an amount of 6, greedy takes the 4 and then needs two ones: three coins. Two threes are better. DP looks at every possible last coin and takes the best rest. With normal currencies such as 1, 2, 5, 10, greedy happens to work, because the coins are chosen in that way. For greedy, one always needs a reason why the local choice never does harm.

**Why it matters:** The example with a counterexample is exactly what they want to hear.

**Real example:** Packing a context: taking the best section first was 7% worse than the optimal selection.

**Follow-up:** What does the DP cost? **Answer:** O(amount x number of coins). It depends on the size of the number, which is called pseudo-polynomial.

### More questions, short answers

1. **What's memoisation?** Storing the results of a function by arguments.
2. **When can you save memory?** If the transition only needs a few earlier states.
3. **Subsequence or substring?** A subsequence may have gaps, a substring may not.
4. **Complexity of edit distance?** O(n x m) time, O(min(n, m)) memory.

## Quick revision

```text
sentence -> last decision -> beginning -> recursion + @cache -> table -> less memory
```

- Number, best value, possible?: think of DP.
- States x work per state.
- Transition doesn't work: something's missing in the state.
- Knapsack backwards.
- Draw the table by hand.

## Quick self-check

1. Formulate the sentence for "fewest cuts so that each part is a palindrome".
2. How many states does "interleaving string" have with lengths n and m?
3. What does `edit_distance("", "abc")` return?

<details>
<summary>Answers</summary>

1. `cuts(i)` = fewest cuts for the first i characters.
2. (n + 1) x (m + 1).
3. 3: insert three characters.

</details>

## Resources

- [NeetCode: dynamic programming](https://neetcode.io/roadmap): videos for all the tasks
- [LeetCode: DP patterns](https://leetcode.com/discuss/general-discussion/458695/dynamic-programming-patterns): families with examples
- [MIT 6.006: dynamic programming](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/): the lectures, thorough and free

---

**Practise:** [the exercises for Topic 6](exercises/tasks.md) cover all the sub-topics of Dynamic programming and greedy.

**Previous:** [13: Graphs](../topic_05_backtracking_and_graphs/13_graphs.md) · **Next:** [15: Greedy and intervals](15_greedy_and_intervals.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2017_dsa/topic_06_dynamic_programming_and_greedy/14_dynamic_programming.md)*
