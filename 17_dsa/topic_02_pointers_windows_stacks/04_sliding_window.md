# 4: Sliding window

**[Topic 2: Pointers, windows, stacks and search](../README.md#topic-2-pointers-windows-stacks-and-search)** · **Sub-topic 4 of 16** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [3: Two pointers](03_two_pointers.md) · **Next:** [5: Stacks](05_stacks.md)

---

## Overview

*"The longest part in which ...", "the shortest section with ...", "the best 7 days in a row".* Whenever it's about a **continuous** part, one doesn't have to check all the parts. One moves a window over the data, puts in on the right, takes out on the left, and always keeps the state up to date.

**After this sub-topic you can**

- distinguish a fixed from a flexible window
- use a template for the longest and one for the shortest part
- keep the state of the window in O(1)
- know when a window doesn't work
- find the maximum of each window with a deque

**Why an AI Engineer needs it:** rate limits, moving averages of latency, dividing text into chunks with overlap, finding the best section in a document: these are all windows.

## 1. Fixed window

*The highest number of tokens in 3 consecutive minutes.* Don't add up anew each time: one comes in, one goes out.

```python
def best_window(values, k):
    if len(values) < k: return 0
    total = best = sum(values[:k])
    for i in range(k, len(values)):
        total += values[i] - values[i - k]                    # new one in, oldest one out
        best = max(best, total)
    return best

print(best_window([5, 1, 9, 7, 2, 8, 3], 3), best_window([1], 3))
```

```text
18 0
```

O(n) instead of O(n x k).

```text
[5  1  9] 7  2  8  3       5 + 1 + 9        = 15
 5 [1  9  7] 2  8  3       15 - 5 + 7       = 17
 5  1 [9  7  2] 8  3       17 - 1 + 2       = 18   the best
 5  1  9 [7  2  8] 3       18 - 9 + 8       = 17
 5  1  9  7 [2  8  3]      17 - 7 + 3       = 13
```

**How to read this diagram**

You're looking for the largest sum of 3 neighbouring numbers. The brackets show the window, and it moves one place to the right with each line.

1. **Line 1:** add up 5, 1 and 9 once. 15.
2. **Line 2:** the 5 leaves on the left, and the 7 comes in on the right. 15 - 5 + 7 is 17. You don't add up everything again.
3. **Line 3:** 17 - 1 + 2 is 18, the best one so far.
4. **And so on** until the end.

With a window of 3, this hardly matters. With a window of 1,000, it does: instead of 1,000 additions per step, there are only ever two calculations.

You can use this in the same way for "the average response time of the last 100 requests". What leaves is subtracted, and what's new is added.

## 2. Flexible window: the longest

*The longest part of a text without a repeated character.*

```text
a b c a b c b b
[a b c]          length 3
[a b c a]        a twice -> take out on the left until it's right again
  [b c a]        length 3
```

**How to read this diagram**

You're looking for the longest part without a letter that appears twice. The brackets are the window.

1. **`[a b c]`:** all different, length 3.
2. **`[a b c a]`:** the second `a` comes in on the right. Now the window is invalid.
3. **`[b c a]`:** the old `a` is taken out on the left. It's valid again.

So the right end always moves forward by one. The left end only follows when something is wrong.

The template for **longest** parts:

```text
for right in ...:
    take in the new element
    while the window is invalid:
        take out on the left
    now the window is valid: is it the longest?
```

```python
from collections import Counter

def longest_without_repeat(text):
    seen, left, best = set(), 0, 0
    for right, c in enumerate(text):
        while c in seen:
            seen.remove(text[left]); left += 1
        seen.add(c)
        best = max(best, right - left + 1)
    return best

def longest_with_k_kinds(items, k):
    """Longest part with at most k different values."""
    count, left, best = Counter(), 0, 0
    for right, x in enumerate(items):
        count[x] += 1
        while len(count) > k:
            count[items[left]] -= 1
            if not count[items[left]]: del count[items[left]]
            left += 1
        best = max(best, right - left + 1)
    return best

print([longest_without_repeat(t) for t in ("abcabcbb", "bbbb", "pwwkew", "")], longest_with_k_kinds("eceba", 2))
```

```text
[3, 1, 3, 0] 3
```

**Why O(n), although there's a loop in a loop?** `left` only moves forward, in total at most n steps. Both pointers together: 2n.

```text
"pwwkew", step by step

[p] w  w  k  e  w      1
[p  w] w  k  e  w      2
 p  w [w] k  e  w      w is there twice: take out p and w on the left
 p  w [w  k] e  w      2
 p  w [w  k  e] w      3   the longest
 p  w  w [k  e  w]     w twice again: take out one w, 3
```

**How to read this diagram**

The same idea with a trickier word. The number on the right is the length of the window.

1. **`[p]` and `[p w]`:** it grows. 2.
2. **The second `w` comes in.** Now `w` is there twice. Take out on the left until it's right again: the `p` goes first, but that isn't enough. Then the first `w` goes too. Only the new `w` is left.
3. **`[w k]` and `[w k e]`:** it grows again. 3, the best one.
4. **The last `w` comes in,** again twice. The old one is taken out on the left, and `[k e w]` is left. 3 as well.

Step 2 is what this example is good for: sometimes, **several** have to go on the left. So there must be a `while` in the code and not an `if`.

It's still only O(n), because each letter goes in once and out at most once.

## 3. Flexible window: the shortest

*The shortest part that contains all the wanted words.* Here, the other way round: as long as the window is **valid**, make it smaller.

```text
for right in ...:
    take in the new element
    while the window is valid:
        is it the shortest?
        take out on the left
```

```python
def shortest_section(words, wanted):
    need, missing = Counter(wanted), len(wanted)
    left, best = 0, None
    for right, w in enumerate(words):
        missing -= need[w] > 0                                 # was this one still needed?
        need[w] -= 1
        while missing == 0:                                    # everything is there: smaller?
            if best is None or right - left < best[1] - best[0]: best = (left, right)
            need[words[left]] += 1
            missing += need[words[left]] > 0                   # now one is missing again
            left += 1
    return " ".join(words[best[0]:best[1] + 1]) if best else ""

text = "our leave policy grants thirty days of leave and extra days for parents".split()
print(shortest_section(text, ["days", "leave"]), "|", shortest_section(text, ["parents", "leave"]), "|", repr(shortest_section(text, ["salary"])))
```

```text
days of leave | leave and extra days for parents | ''
```

`need` counts what's still missing. Negative values mean: more than enough. And `missing` saves checking all the counters each time. This task ("Minimum Window Substring") is considered hard, and it's the best practice for the pattern. Search engines find the excerpt that they show under a result in this way.

```text
wanted: days, leave

our leave policy grants thirty days of leave and ...
[our leave policy grants thirty days]                       everything there: make it smaller
    [leave policy grants thirty days]                       still everything there: 5 words
          [policy grants thirty days] of leave              leave is missing: let it grow again
          [policy grants thirty days of leave]              everything there again: make it smaller
                               [days of leave]              3 words, the shortest
```

**How to read this diagram**

You're looking for the shortest part of a text that contains both "days" and "leave". This is what a search does when it shows a short excerpt.

1. **The window grows** until both words are in it: "our leave policy grants thirty days".
2. **Now it's made smaller on the left,** as long as both stay in it. "our" can go. That's 5 words.
3. **If "leave" went, it would no longer be complete.** So note the 5, and let it grow again on the right.
4. **The next "leave" comes in.** Complete again, so make it smaller on the left: "policy", "grants" and "thirty" can go.
5. **"days of leave"** is left, 3 words, the shortest.

Compare this with the longest window: there, you shorten while it's **invalid**. Here, you shorten while it's **valid**, and you note the length before each shortening.

## 4. Replacing with a budget

*A string of capital letters. You may change k characters. How long can a part of only equal letters become?*

Valid is: length minus the most frequent letter is at most k.

```python
def longest_after_replacing(s, k):
    count, left, most, best = Counter(), 0, 0, 0
    for right, c in enumerate(s):
        count[c] += 1; most = max(most, count[c])
        if right - left + 1 - most > k:                        # one step is enough
            count[s[left]] -= 1; left += 1
        best = max(best, right - left + 1)
    return best

print(longest_after_replacing("AABABBA", 1), longest_after_replacing("ABAB", 2))
```

```text
4 4
```

`most` isn't reduced when something goes out. That's right nevertheless: only a **higher** frequency can bring a longer part, so an outdated value does no harm. An example of a detail that you should be able to explain.

## 5. The maximum of each window

*For each group of k values, the largest.* Finding the maximum anew each time is O(n x k). A heap makes it O(n log n). With a **deque**, O(n):

The idea: a value that's smaller **and** older than another one can never become the maximum any more. So out with it. What remains is falling from left to right, and the maximum is at the front.

```python
from collections import deque

def window_max(values, k):
    q, result = deque(), []                                    # positions, values falling
    for i, v in enumerate(values):
        while q and values[q[-1]] <= v: q.pop()                # smaller and older: useless
        q.append(i)
        if q[0] <= i - k: q.popleft()                          # fallen out of the window
        if i >= k - 1: result.append(values[q[0]])
    return result

print(window_max([1, 3, -1, -3, 5, 3, 6, 7], 3))
```

```text
[3, 3, 5, 5, 6, 7]
```

| i | Value | Deque (values) | Maximum |
|---|---|---|---|
| 0 | 1 | 1 | |
| 1 | 3 | 3 | |
| 2 | -1 | 3, -1 | 3 |
| 3 | -3 | 3, -1, -3 | 3 |
| 4 | 5 | 5 | 5 |

## 6. When does a window not work?

A flexible window needs a direction: **making it larger only makes it "worse" in one direction**. With positive numbers, the sum only rises when adding. With **negative** numbers, that no longer applies: the window doesn't know whether it should get larger or smaller. Then prefix sums with hashing ([2](../topic_01_arrays_and_hashing/02_arrays_and_hashing.md#6-prefix-sums)).

And if it isn't about a continuous part, but about any selection, it's dynamic programming or a heap.

```mermaid
flowchart LR
    A["right end takes in<br/>one element"] --> B{"looking for the<br/>longest or the shortest?"}
    B -->|"longest"| C["while INVALID:<br/>take out on the left"] --> D["now valid:<br/>note the length"]
    B -->|"shortest"| E["while VALID:<br/>note the length,<br/>then take out on the left"]
    D --> A
    E --> A
```

**How to read this diagram**

This picture helps you to choose the right template. The first box is always the same: the right end takes in one element.

1. **Looking for the longest (upper way):** as long as the window is **invalid**, take out on the left. After that, it's valid, and you note the length.
2. **Looking for the shortest (lower way):** as long as it's **valid**, note the length and then take out on the left.
3. **Both ways lead back to the beginning,** to the next element.

The order is what gets mixed up most often. With the longest, you note it **after** the loop. With the shortest, **inside** it.

And the heading asks when it doesn't work: when taking something in can both help and harm. With negative numbers, the sum can get smaller when the window grows. Then you no longer know whether to shorten it.

## 7. Practice problems

Six of the NeetCode 150:

| Problem | Level | Hint |
|---|---|---|
| [Best Time to Buy and Sell Stock](https://leetcode.com/problems/best-time-to-buy-and-sell-stock/) | Easy | Remember the lowest price so far |
| [Longest Substring Without Repeating Characters](https://leetcode.com/problems/longest-substring-without-repeating-characters/) | Medium | Set, template "longest" |
| [Longest Repeating Character Replacement](https://leetcode.com/problems/longest-repeating-character-replacement/) | Medium | Length minus the most frequent |
| [Permutation in String](https://leetcode.com/problems/permutation-in-string/) | Medium | Fixed window, compare counters |
| [Minimum Window Substring](https://leetcode.com/problems/minimum-window-substring/) | Hard | Template "shortest" |
| [Sliding Window Maximum](https://leetcode.com/problems/sliding-window-maximum/) | Hard | Falling deque |

## How an AI Engineer uses this

Two windows from everyday work. First, a **rate limiter**: at most 3 requests in 60 seconds.

```python
class RateLimiter:
    def __init__(self, limit, seconds): self.limit, self.seconds, self.times = limit, seconds, deque()
    def allow(self, now):
        while self.times and self.times[0] <= now - self.seconds: self.times.popleft()      # fallen out of the window
        if len(self.times) >= self.limit: return False
        self.times.append(now); return True

r = RateLimiter(3, 60)
print([(t, r.allow(t)) for t in (0, 10, 20, 30, 61, 65, 71)])
```

```text
[(0, True), (10, True), (20, True), (30, False), (61, True), (65, False), (71, True)]
```

Second, **chunking with overlap**: a fixed window over the tokens that doesn't move by one, but by `size - overlap`:

```python
def chunks(tokens, size, overlap):
    step = size - overlap
    return [tokens[i:i + size] for i in range(0, max(len(tokens) - overlap, 1), step)]

print(chunks(list("abcdefghij"), 4, 1))
```

```text
[['a', 'b', 'c', 'd'], ['d', 'e', 'f', 'g'], ['g', 'h', 'i', 'j']]
```

Without `max(len - overlap, 1)`, a small remainder would arise at the end that's already completely contained in the previous chunk. In a real index with 40,000 documents, that was 38,000 useless embeddings. A small off-by-one error, and visible on the bill.

## Common mistakes

- Calculating the sum or the counter anew in each step.
- `if` instead of `while` when making it smaller (except where one step is provably enough).
- Length `right - left` instead of `right - left + 1`.
- Mixing up the two templates: longest updates **after** shrinking, shortest **while** shrinking.
- Leaving counters at 0 in the dictionary and then using `len(count)`.
- A window with negative numbers.

## Interview questions with answers

**Question 1: Find the longest part of a string without a repeated character.**

**Answer:** Checking all the parts would be O(n^2) or worse. If a part contains a repetition, all the longer ones around it do too, so a window is enough. I move the right edge, and keep the characters in a set. If the new one is already in there, I take out on the left until it's gone. After each step, the window is valid, and I compare its length with the best one. Each character comes in once and goes out once, so O(n) time and O(size of the alphabet) memory. Edge cases: empty string, all the same.

**Why it matters:** One of the most frequently asked medium tasks. The explanation of why the inner loop doesn't make it O(n^2) counts.

**Real example:** The same structure is in a rate limiter: in on the right, out on the left as long as it's too much.

**Follow-up:** Can `left` jump instead of creeping? **Answer:** Yes, with a dictionary from character to last position: `left = max(left, last[c] + 1)`. The `max` prevents it from jumping backwards.

---

**Question 2: How do you recognise whether a flexible window is possible?**

**Answer:** Three signs: a continuous part is wanted, it's about the longest, shortest or number, and validity changes in only one direction. So: if a window is invalid, then it stays so when made larger. With the sum of positive numbers, the number of different characters or the number of replacements, that's the case. With negative numbers it isn't, then I take prefix sums.

**Why it matters:** The condition distinguishes understanding from a template learned by heart.

**Real example:** "Number of parts with sum k" looks like a window, but with negative numbers it's hashing.

**Follow-up:** How do you count **all** the valid parts? **Answer:** For each right edge, all the starts from `left` on are valid, so add `right - left + 1`. "Exactly k" is "at most k" minus "at most k - 1".

### More questions, short answers

1. **Fixed or flexible: "best 7 days in a row"?** Fixed.
2. **Why is it O(n)?** Both edges only move forward.
3. **What's a monotonic deque good for?** The maximum or minimum of each window in O(n).
4. **What's the memory?** The size of the state, often O(number of different values).

## Quick revision

```text
longest:  in, while invalid: out, then compare
shortest: in, while valid: compare, out
```

- Only for continuous parts.
- Validity has to change in one direction.
- Keep the state up to date in O(1).
- Length = right - left + 1.

## Quick self-check

1. "Shortest part with a sum of at least 100, only positive numbers." Which template?
2. The same with negative numbers?
3. What's the average of the last 5 minutes for a stream of values: which data structure?

<details>
<summary>Answers</summary>

1. The shortest: as long as the sum is enough, compare and make it smaller.
2. A window doesn't work. Prefix sums with a monotonic deque.
3. A deque with (time, value) and a running sum.

</details>

## Resources

- [NeetCode: sliding window](https://neetcode.io/roadmap): videos for the six tasks
- [LeetCode: sliding window](https://leetcode.com/tag/sliding-window/): further practice
- [Python: deque](https://docs.python.org/3/library/collections.html#collections.deque): both ends in O(1)

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Pointers, windows, stacks and search.

**Previous:** [3: Two pointers](03_two_pointers.md) · **Next:** [5: Stacks](05_stacks.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2017_dsa/topic_02_pointers_windows_stacks/04_sliding_window.md)*
