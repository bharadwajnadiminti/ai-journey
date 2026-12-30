# 5: Stacks

**[Topic 2: Pointers, windows, stacks and search](../README.md#topic-2-pointers-windows-stacks-and-search)** · **Sub-topic 5 of 16** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [4: Sliding window](04_sliding_window.md) · **Next:** [6: Binary search](06_binary_search.md)

---

## Overview

A stack only knows two things: put on top, take from the top. Last in, first out. That sounds like too little to be useful, but it's exactly right whenever something has to be **finished in reverse order**: brackets, function calls, undo. And with one additional rule (monotonic stack), it solves tasks that look like O(n^2) in O(n).

**After this sub-topic you can**

- recognise when a stack fits
- check nested structures
- evaluate expressions
- find the next larger element with a monotonic stack
- build a stack that knows its minimum

**Why an AI Engineer needs it:** checking and repairing half-finished JSON during streaming, processing nested calls of tools, reading Markdown with nested sections. And every recursion is a stack ([8: Recursion](../topic_03_linked_lists_and_recursion/08_recursion.md)).

## 1. The basics

In Python, a list is a stack: `append` and `pop`, both O(1).

```python
stack = []
for page in ("start", "search", "document"): stack.append(page)
print(stack.pop(), "->", stack[-1], "| empty?", not stack)
```

```text
document -> search | empty? False
```

`stack[-1]` looks without taking. Before `pop` and `[-1]`, always ask whether something is there.

## 2. Matching brackets

*Is `{[()]}` right, and `([)]`?* Every closing bracket has to fit the **last** one that's still open. "The last one still open" is precisely the top of the stack.

```python
PAIRS = {")": "(", "]": "[", "}": "{"}

def is_valid(text):
    stack = []
    for c in text:
        if c in PAIRS.values(): stack.append(c)
        elif c in PAIRS:
            if not stack or stack.pop() != PAIRS[c]: return False
    return not stack                                          # nothing may remain open

for t in ("{[()]}", "([)]", "((", ")", "", 'f(a[0], {"k": 1})'): print(repr(t), is_valid(t))
```

```text
'{[()]}' True
'([)]' False
'((' False
')' False
'' True
'f(a[0], {"k": 1})' True
```

Three mistakes, three places in the code: wrong kind, closing without opening, and something left over. The last one is forgotten the most often.

```text
{ [ ( ) ] }                                   ( [ ) ]

read    stack                                 read    stack
 {      {                                      (      (
 [      { [                                    [      ( [
 (      { [ (                                  )      top is [, doesn't fit: wrong
 )      { [       fits (
 ]      {         fits [
 }      empty     fits {  -> right
```

**How to read this diagram**

You read the brackets one after the other. Opening ones go onto the stack, and closing ones have to fit the top one. There are two examples.

1. **On the left, `{ [ ( ) ] }`:** the three opening ones are put on the stack. Then `)` comes, and the top one is `(`. That fits, so it's taken off. `]` fits `[`, and `}` fits `{`. At the end, the stack is empty: right.
2. **On the right, `( [ ) ]`:** after `(` and `[`, a `)` comes. But the top one is `[`. It doesn't fit, so it's wrong.

Why a stack? Whatever was opened last has to be closed first. That's exactly the order in which a stack returns things.

Don't forget the third case: at the end, there's still something on the stack, for example with `( [ ]`. Then a closing one is missing. So check `return not stack` at the end.

## 3. Evaluating an expression

*`["2", "1", "+", "3", "*"]` is (2 + 1) x 3.* In this notation (reverse Polish), the operator stands behind its numbers. Numbers go on the stack, an operator takes the top two:

```python
def evaluate(tokens):
    ops = {"+": lambda a, b: a + b, "-": lambda a, b: a - b, "*": lambda a, b: a * b, "/": lambda a, b: int(a / b)}
    stack = []
    for t in tokens:
        if t in ops:
            b, a = stack.pop(), stack.pop()                   # the order counts with - and /
            stack.append(ops[t](a, b))
        else: stack.append(int(t))
    return stack[0]

print(evaluate(["2", "1", "+", "3", "*"]), evaluate(["4", "13", "5", "/", "+"]), evaluate(["7", "-2", "/"]))
```

```text
9 6 -3
```

`int(a / b)` rounds towards 0, as the task demands. `a // b` would round down: `7 // -2` is -4.

## 4. A stack that knows its minimum

*push, pop, top and getMin, all in O(1).* The minimum could disappear with `pop`, and then one would have to search. So each entry remembers what the minimum was **up to it**:

```python
class MinStack:
    def __init__(self): self._items = []                      # (value, minimum up to here)
    def push(self, x): self._items.append((x, min(x, self._items[-1][1] if self._items else x)))
    def pop(self): return self._items.pop()[0]
    def minimum(self): return self._items[-1][1]

s = MinStack()
for x in (5, 2, 7, 2): s.push(x)
print(s.minimum(), s.pop(), s.minimum(), s.pop(), s.pop(), s.minimum())
```

```text
2 2 2 7 2 5
```

A thought that helps in many tasks: **store the answer along with it, instead of looking for it later.**

```text
push 5        push 2        push 7        push 2        pop           pop

                                          2 | min 2
                            7 | min 2     7 | min 2     7 | min 2
              2 | min 2     2 | min 2     2 | min 2     2 | min 2     2 | min 2
5 | min 5     5 | min 5     5 | min 5     5 | min 5     5 | min 5     5 | min 5

The minimum is always next to the top value. Nobody has to search.
```

**How to read this diagram**

A stack should be able to say at any time what its smallest number is, without searching. Each column shows the stack after one step.

1. **push 5:** the 5 is stored together with a note: "minimum so far 5".
2. **push 2:** the note says 2.
3. **push 7:** the 7 isn't smaller, so the note still says 2.
4. **push 2:** note 2.
5. **pop, pop:** the two on top disappear, along with their notes. The top one is now the first 2 again, with its note.

The trick is that every element has its **own** note. If you only had one single variable `minimum`, you wouldn't know after taking off the 2 what the smallest one was before.

## 5. The monotonic stack

*For each day: how many days do you have to wait until it's warmer?* `[73, 74, 75, 71, 69, 72, 76, 73]`

Simple: from each day, search forwards. O(n^2).

The turn: on the stack lie the days that are **still waiting** for a warmer one. If a warmer day comes, it answers all the colder ones on top at once. What remains is falling.

```mermaid
flowchart LR
    A["New value"] --> B{"Larger than<br/>the top one?"}
    B -->|"yes"| C["Take the top one off:<br/>its answer is the new value"] --> B
    B -->|"no"| D["Put the new one on top:<br/>it's now waiting"]
```

**How to read this diagram**

For each value in a list, you want to know which is the next **larger** one. For example: after which day does it get warmer?

1. **A new value comes in.**
2. **Is it larger than the top one on the stack?** If yes, the top one has found its answer: the new value. It's taken off.
3. **The arrow goes back to the question.** Perhaps the new value is also larger than the next one below.
4. **If not,** the new one is put on top. It's now waiting for its own answer.

So the stack contains everyone who's still waiting. From the bottom to the top, they get smaller and smaller, and that's where the name "monotonic" comes from.

There's a `while` inside a `for`, but it's still O(n). Every value is put on once and taken off at most once.

```python
def days_until_warmer(temps):
    answer, waiting = [0] * len(temps), []                    # positions, temperatures falling
    for i, t in enumerate(temps):
        while waiting and temps[waiting[-1]] < t:
            j = waiting.pop(); answer[j] = i - j
        waiting.append(i)
    return answer

print(days_until_warmer([73, 74, 75, 71, 69, 72, 76, 73]))
```

```text
[1, 1, 4, 2, 1, 1, 0, 0]
```

| i | Temperature | Taken off | Stack afterwards (temperatures) |
|---|---|---|---|
| 0 | 73 | | 73 |
| 1 | 74 | 73 | 74 |
| 2 | 75 | 74 | 75 |
| 3 | 71 | | 75, 71 |
| 4 | 69 | | 75, 71, 69 |
| 5 | 72 | 69, 71 | 75, 72 |
| 6 | 76 | 72, 75 | 76 |
| 7 | 73 | | 76, 73 |

Each day is put on once and taken off at most once: O(n).

| Looking for | Stack |
|---|---|
| Next larger one | Falling, take off smaller ones |
| Next smaller one | Rising, take off larger ones |

## 6. The largest rectangle

*Bars of different heights: the largest rectangle that fits in.* A hard task that becomes manageable with the pattern. For each bar, one asks: how far can a rectangle with **its** height stretch? Up to the next smaller one on the left and right. Precisely that is what a rising stack provides:

```python
def largest_rectangle(heights):
    stack, best = [], 0                                       # (start, height), rising
    for i, h in enumerate(heights + [0]):                     # the 0 at the end clears everything
        start = i
        while stack and stack[-1][1] >= h:
            start, height = stack.pop()
            best = max(best, height * (i - start))
        stack.append((start, h))                              # may begin further to the left
    return best

print(largest_rectangle([2, 1, 5, 6, 2, 3]), largest_rectangle([2, 4]), largest_rectangle([]))
```

```text
10 4 0
```

The line with `start` is the core: if a higher bar is taken off, the lower one can also use its place.

```text
heights 2 1 5 6 2 3

          #
       [#  #]
       [#  #]                  height 5, 2 wide = 10
       [#  #]     #
 #     [#  #]  #  #
 #  #  [#  #]  #  #
 2  1   5  6   2  3
```

**How to read this diagram**

Each column of `#` is a bar with the height below it. You're looking for the largest rectangle that fits into it.

1. **The brackets** show the solution: the bars with 5 and 6 together, but only up to the height 5. So 5 high and 2 wide is 10.
2. **Why not wider?** To the left is a 1, and to the right is a 2. Both are lower than 5, and there the rectangle would end.

For each bar, the question is therefore: how far can I go to the left and to the right until something **lower** comes? That's the same question as in the monotonic stack above, only with "smaller" instead of "larger".

When the 2 comes in, the 6 and the 5 are taken off the stack, and at this moment their rectangles are calculated: 6 times 1, and 5 times 2.

## 7. Practice problems

Seven of the NeetCode 150:

| Problem | Level | Hint |
|---|---|---|
| [Valid Parentheses](https://leetcode.com/problems/valid-parentheses/) | Easy | The last open one |
| [Min Stack](https://leetcode.com/problems/min-stack/) | Medium | Store the minimum along with it |
| [Evaluate Reverse Polish Notation](https://leetcode.com/problems/evaluate-reverse-polish-notation/) | Medium | Note the order when taking off |
| [Generate Parentheses](https://leetcode.com/problems/generate-parentheses/) | Medium | Backtracking: count open and closed ones |
| [Daily Temperatures](https://leetcode.com/problems/daily-temperatures/) | Medium | Who's still waiting? |
| [Car Fleet](https://leetcode.com/problems/car-fleet/) | Medium | Sort by position, arrival times on the stack |
| [Largest Rectangle in Histogram](https://leetcode.com/problems/largest-rectangle-in-histogram/) | Hard | Next smaller one on both sides |

## How an AI Engineer uses this

The model streams structured output. After 60% of the time, you have `{"title": "Leave", "steps": [{"text": "Fill in the fo`. You'd like to show the user the title and the first step already. But that isn't valid JSON.

What's missing at the end? Everything that's still **open**, in reverse order. A stack:

```python
import json

def close_json(partial):
    stack, in_string, escaped = [], False, False
    for c in partial:
        if in_string:
            if escaped: escaped = False
            elif c == "\\": escaped = True
            elif c == '"': in_string = False
        elif c == '"': in_string = True
        elif c in "{[": stack.append("}" if c == "{" else "]")
        elif c in "}]": stack.pop()
    text = partial + ('"' if in_string else "")
    return text.rstrip().rstrip(",") + "".join(reversed(stack))

partial = '{"title": "Leave", "steps": [{"text": "Fill in the fo'
print(close_json(partial))
print(json.loads(close_json(partial))["steps"])
```

```text
{"title": "Leave", "steps": [{"text": "Fill in the fo"}]}
[{'text': 'Fill in the fo'}]
```

15 lines, and the interface fills up live. (For all the special cases, for example a key without a value, take a ready-made library such as `partial-json-parser`, or the function of the SDK. But now you know what it does.)

## Common mistakes

- `pop` or `[-1]` with an empty stack.
- Forgetting to check at the end whether something is still open.
- Swapping `a` and `b` with minus and division.
- With monotonic stacks, storing values instead of positions, and then being unable to calculate the distance.
- `<` or `<=` with equal values: think about it, and test with `[5, 5]`.
- `list.pop(0)`: that's a queue, and O(n). For that, there's `deque`.

## Interview questions with answers

**Question 1: Find the next larger element for each element of a list.**

**Answer:** Searching from each one to the right is O(n^2). Instead, I keep a stack with the elements that haven't found an answer yet. When a new value comes, it's the answer for all the smaller ones on top of the stack, and I take them off. Then I put it on. The values on the stack are always falling, that's why it's enough to look at the top. Each element goes on once and off once, so O(n) time and memory. What's left over at the end has no larger one.

**Why it matters:** Many medium and hard tasks are this one in disguise: temperatures, share prices, rectangles, rainwater.

**Real example:** "How long did it take until the latency was higher than now?" for each measuring point.

**Follow-up:** And if the list is circular? **Answer:** Go through it twice, with the position modulo n, and only put on during the first pass.

---

**Question 2: Where does a stack occur in real systems?**

**Answer:** With function calls: every call puts its local variables on the call stack, `return` takes them off. That's why endless recursion leads to a stack overflow, and the traceback is this stack, printed. When reading nested formats such as JSON, HTML or programming languages. With undo. And with depth-first search in graphs: recursive with the call stack, or with a list of one's own.

**Why it matters:** Connects the data structure with things that you see every day.

**Real example:** With streamed JSON, the stack contains exactly the brackets that are still missing.

**Follow-up:** Build a queue out of two stacks. **Answer:** One for putting in, one for taking out. If the second is empty, move everything over, which turns the order round. Amortised O(1).

### More questions, short answers

1. **Stack or queue?** Last in first out, or first in first out.
2. **What's monotonic?** The values on the stack only rise or only fall.
3. **How do you recognise a monotonic stack?** "Next larger", "next smaller", "how far can I see?"
4. **Costs of `append` and `pop`?** O(1) amortised.

## Quick revision

- The last open one first: stack.
- At the end: is it empty?
- Monotonic: a new value answers all the ones waiting on top.
- Store positions, not values.
- Each element on once and off once: O(n).

## Quick self-check

1. Which characters are missing after `{"a": [1, {"b": 2`?
2. With "next smaller element": does the stack rise or fall?
3. Why isn't the `while` in `days_until_warmer` a reason for O(n^2)?

<details>
<summary>Answers</summary>

1. `}]}`.
2. It rises. A smaller value takes off all the larger ones.
3. In total, only as many can be taken off as were put on, so n.

</details>

## Resources

- [NeetCode: stack](https://neetcode.io/roadmap): videos for the seven tasks
- [LeetCode: monotonic stack](https://leetcode.com/tag/monotonic-stack/): further practice
- [Python Tutor](https://pythontutor.com/): watch the call stack while a program is running

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Pointers, windows, stacks and search.

**Previous:** [4: Sliding window](04_sliding_window.md) · **Next:** [6: Binary search](06_binary_search.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2017_dsa/topic_02_pointers_windows_stacks/05_stacks.md)*
