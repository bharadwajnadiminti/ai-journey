# 4: Conditions and loops

**[Topic 1: Fundamentals](../README.md#topic-1-fundamentals)** · **Sub-topic 4 of 19** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [3: Lists and copies](03_lists_and_copies.md) · **Next:** [5: Dicts, tuples and sets](05_dicts_tuples_sets.md)

---

## Overview

Until now, your programs ran from top to bottom, every line once. Now they learn to **decide** (`if`) and to **repeat** (`for` and `while`).

**After this sub-topic you can**

- write conditions in the right order and combine them
- say what Python treats as "no", and why `0` and `""` are a trap
- loop over lists, count, collect and filter
- write a loop that's guaranteed to end

**Why an AI Engineer needs it:** model routing is an `if`. Processing 500 documents is a `for`. An agent is a `while` loop: ask the model, run a tool, ask again, until the task is finished or the limit is reached.

## The big picture

So far, your programs ran from top to bottom, every line exactly once. Real programs have to **decide** ("is this question too long for the small model?") and **repeat** ("do this for all 500 documents"). And they need a way to keep related information together. That's what this lesson is about.

An AI agent, for example, is at its core nothing more than a loop with a few conditions:

```mermaid
flowchart TD
    S["Question arrives"] --> M["Ask the model"]
    M --> D{"Does the model<br/>want to use a tool?"}
    D -->|"yes"| T["Run the tool, add<br/>the result to the messages"]
    T --> L{"Too many rounds?"}
    L -->|"no"| M
    L -->|"yes"| X["Stop with an error message"]
    D -->|"no"| E["Show the answer"]
```

**How to read this diagram**

This is how a simple AI agent works. Start at the top.

1. **A question arrives**, and the program sends it to the model.
2. **First diamond:** does the model want to use a tool, for example a search? This is an `if`.
3. **If yes:** the program runs the tool and adds the result to the list of messages.
4. **Second diamond:** have there been too many rounds already? If not, the arrow leads **back** to the model. That's a loop. The model now sees the search result and decides again.
5. **If there were too many rounds:** the program stops with an error message. Without this limit, an agent could go round in circles for ever, and each round costs money.
6. **If the model doesn't need a tool:** the answer is finished.

The diamonds are `if`, the arrow going back is a loop, and the messages are a list of dicts. You'll know all the parts after this sub-topic and the next one.

## 1. if, elif, else

A company uses three models. Short questions should go to the cheap one, and long ones to a model that can handle a lot of text:

```python
tokens = 9500

if tokens > 8000:
    model = "large-context"
elif tokens > 2000:
    model = "standard"
else:
    model = "cheap"

print(model)    # large-context
```

Python checks the conditions from top to bottom. As soon as one is true, it runs that block and **skips all the rest**. `elif` is short for "else if". `else` catches everything that's left.

The lines that belong to a condition are indented by 4 spaces. This isn't decoration. In Python, the indentation tells the computer which lines belong together.

**The order is important.** If you checked `tokens > 2000` first, then 9500 would already match there, and the program would pick "standard". The branch for 8000 could never be reached. So the strictest condition comes first.

```mermaid
flowchart LR
    S["tokens = 9500"] --> A{"more than 8000?"}
    A -->|"yes"| A1["large-context"] --> E["continue below"]
    A -->|"no"| B{"more than 2000?"}
    B -->|"yes"| B1["standard"] --> E
    B -->|"no"| C1["cheap"] --> E
```

**How to read this diagram**

The example has 9,500 tokens. Follow the value from left to right.

1. **First diamond, more than 8,000?** Yes, 9,500 is more. The program takes `large-context`.
2. After that, it jumps straight to "continue below". The other two questions aren't asked any more, although 9,500 is also more than 2,000.

With 5,000 tokens, it would be different: the first answer is no, the second is yes, so you get `standard`. With 500, both answers are no, and the `else` part gives you `cheap`.

**Why the order matters:** Python takes the first condition that's true. If you asked "more than 2,000?" first, a text with 9,500 tokens would end up at `standard`, and it wouldn't fit in the model. So start with the strictest condition.

## 2. Comparing and combining

| Sign | Meaning |
|---|---|
| `==` | equal (a single `=` gives a name to a value!) |
| `!=` | not equal |
| `<`, `<=`, `>`, `>=` | smaller, smaller or equal, larger, larger or equal |
| `and` | both must be true |
| `or` | at least one must be true |
| `not` | turns it around |

```python
temperature = 0.7
print(0 <= temperature <= 2)                 # True   works as in maths
print("rag" in "what is rag?")               # True   part of a text
print("model" in {"model": "small"})         # True   key of a dict
```

## 3. What counts as "no"

You can use any value as a condition, not only `True` and `False`. These count as false: `None`, `0`, `0.0`, empty text `""`, and an empty list, dict or set. Everything else counts as true.

```python
question = ""
if not question:
    print("Please enter a question.")    # Please enter a question.

results = []
if not results:
    print("No documents found.")         # No documents found.
```

This is short and is used everywhere. But there's a trap, and it has caused many real bugs:

```python
score = 0.0
if not score:
    print("no score available")          # wrong! there is one, it's 0.0
if score is None:
    print("no score available")          # right: this isn't printed
```

If 0 is a valid value, don't ask "is it false?" but "is it None?".

For yes/no values, write simply `if is_urgent:`. The forms `if is_urgent == True` and `if is_urgent is True` say the same thing with more words, and reviewers will point it out.

## 4. Python stops as soon as it knows the answer

```python
docs = []
if docs and docs[0] == "intro":
    print("found")
print("no error")      # no error
```

With `and`, the first part is already false because the list is empty. The result can't become true any more, so Python doesn't look at the second part. That's lucky, because `docs[0]` would be an error. This is called **short-circuiting**, and you can use it on purpose: first check whether something exists, then use it.

`or` works in a similar way and returns the first value that counts as true. This gives you a default value:

```python
user_choice = ""
model = user_choice or "small"
print(model)     # small
```

## 5. Two short forms

```python
correct, total = 0, 0
accuracy = correct / total if total > 0 else 0.0
print(accuracy)     # 0.0
```

Read it aloud: "correct divided by total, if total is greater than 0, otherwise 0.0". It fits when you choose between two values. For more complicated things, use a normal `if`.

When you compare one value with many fixed options, `match` is easy to read:

```python
status = 429
match status:
    case 200:
        message = "ok"
    case 401 | 403:
        message = "no access"
    case 429:
        message = "too many requests, try again later"
    case _:
        message = "something else"
print(message)      # too many requests, try again later
```

`_` means "everything else". You'll meet these numbers again: they're the answers that every web API gives.

## 6. match: many fixed cases

If you compare one value with many fixed possibilities, `match` is easier to read than a long chain of `elif`:

```python
def explain(status):
    match status:
        case 200:
            return "ok"
        case 401 | 403:
            return "check the API key"
        case 429:
            return "too many requests, wait and try again"
        case _:
            return "unknown"

print(explain(403))     # check the API key
print(explain(429))     # too many requests, wait and try again
print(explain(999))     # unknown
```

`|` means "or", and `case _` catches everything else, like `else`. For ranges such as `tokens > 2000`, stay with `if`.

## 7. for: do the same with every element

```python
chunks = ["Leave policy", "VPN setup", "Travel costs"]

for chunk in chunks:
    print(chunk.upper())
```

Python takes one element after the other out of the list, gives it the name `chunk`, and runs the indented lines. With three elements, that's three times. With 50,000 elements, the code stays the same.

Often, you need the position as well. `enumerate` counts for you:

```python
for number, chunk in enumerate(chunks, start=1):
    print(f"{number}. {chunk}")
# 1. Leave policy
# 2. VPN setup
# 3. Travel costs
```

And `zip` goes through two lists at the same time:

```python
expected = ["Paris", "4"]
answers = ["Paris", "5"]
for right, given in zip(expected, answers):
    print(right, given, right == given)
# Paris Paris True
# 4 5 False
```

Careful: if one list is shorter, `zip` simply stops there and says nothing. If the lists must have the same length, write `zip(a, b, strict=True)`. Then you get an error instead of a wrong evaluation.

## 8. range: loops with numbers

```python
print(list(range(5)))          # [0, 1, 2, 3, 4]
print(list(range(2, 5)))       # [2, 3, 4]
print(list(range(0, 10, 3)))   # [0, 3, 6, 9]
```

The end is never included, just as with slices. The third number is the step size, and with it you can form **batches**. An embedding API may accept only 10 texts at a time, and you have 23:

```python
texts = [f"text {n}" for n in range(23)]    # this short form is explained in sub-topic 09
for start in range(0, len(texts), 10):
    batch = texts[start:start + 10]
    print(f"sending {len(batch)} texts")
# sending 10 texts
# sending 10 texts
# sending 3 texts
```

**Read more:** [09: Comprehensions](../topic_03_data_and_errors/09_comprehensions.md)

`start` takes the values 0, 10 and 20. The last slice goes beyond the end, and as you know from sub-topic [02: Numbers and strings](02_numbers_and_strings.md), a slice doesn't mind that.

## 9. Three patterns that you'll write again and again

**Adding up:** start at 0 and add something in each round.
```python
total = 0
for tokens in [120, 3400, 80]:
    total += tokens          # short for total = total + tokens
print(total)                 # 3600
```

**Counting what matches:**
```python
long_ones = 0
for tokens in [120, 3400, 80]:
    if tokens > 100:
        long_ones += 1
print(long_ones)             # 2
```

**Remembering the best so far:**
```python
best_name, best_score = None, -1
for name, score in [("a", 0.7), ("b", 0.9), ("c", 0.8)]:
    if score > best_score:
        best_name, best_score = name, score
print(best_name)             # b
```

For all three there are short forms such as `sum` and `max`. But you have to know the patterns, because in interviews and with more complicated conditions you'll need them by hand.

## 10. while: as long as a condition is true

You use `for` when you have a collection of things. You use `while` when you don't know beforehand how often you'll have to repeat something. A typical example is calling an API that's overloaded:

```python
import time

attempt = 0
success = False
while attempt < 4 and not success:
    attempt += 1
    success = attempt == 3                # pretend that the third call works
    if not success:
        wait = 0.01 * 2 ** attempt        # each time twice as long
        time.sleep(wait)
print(f"worked on attempt {attempt}")     # worked on attempt 3
```

Doubling the waiting time is called **exponential backoff**. An overloaded service gets time to recover, instead of being hit harder and harder.

Always think about how a `while` loop **ends**. If the condition never becomes false, the program runs forever. In the terminal, you stop it with Ctrl+C. For an AI agent, a missing limit is expensive, because every round costs money. That's why there's a maximum number of rounds in the diagram at the top.

## 11. break, continue and else

```python
lines = ["hello", "", "what is rag", "exit", "never read"]
messages = []
for line in lines:
    if line == "exit":
        break            # leave the loop completely
    if not line:
        continue         # skip this one, go on with the next
    messages.append(line)
print(messages)          # ['hello', 'what is rag']
```

There's also an `else` for loops. It runs only if the loop **wasn't** stopped with `break`. It's rare in everyday code but popular in interviews:

```python
for doc in ["leave policy", "vpn guide"]:
    if "refund" in doc:
        print("found")
        break
else:
    print("nothing about refunds")     # nothing about refunds
```

```mermaid
flowchart TB
    A{"Is there a next element?"} -->|"yes"| B["run the loop body"]
    B -->|"reached the end"| A
    B -->|"continue: skip the rest,<br/>next element please"| A
    B -->|"break: stop completely"| D["code after the loop"]
    A -->|"no, all done"| C["else block, if there is one"]
    C --> D
```

**How to read this diagram**

Start at the upper diamond. The loop asks there before each round whether there's another element.

1. **There is one:** the loop body runs. If it reaches the end normally, it goes back to the diamond.
2. **`continue`:** the rest of the body is skipped, and it goes straight back to the diamond. The loop goes on with the next element. Example: an empty line in a file, which you don't want to process.
3. **`break`:** the loop ends completely, even if there are elements left. Example: you've found the document that you were looking for.
4. **No more elements:** the `else` block runs, if there is one, and then the code after the loop.

Follow the `break` arrow again: it goes past the `else` block. So `else` only runs if nobody called `break`. That makes it useful for "searched everything and found nothing".

## 12. Don't change a list while you're looping over it

```python
numbers = [1, 2, 2, 3]
for n in numbers:
    if n == 2:
        numbers.remove(n)
print(numbers)      # [1, 2, 3]    one 2 is still there!
```

When you remove an element, all the ones after it move up by one place. The loop goes on to the next position and skips one. Build a **new** list instead:

```python
numbers = [1, 2, 2, 3]
kept = []
for n in numbers:
    if n != 2:
        kept.append(n)
print(kept)         # [1, 3]
```

```text
numbers = [1, 2, 2, 3], remove every 2 while looping

position 0     [1, 2, 2, 3]      1 stays
                ^
position 1     [1, 2, 2, 3]      2 is removed, everything behind it moves to the left
                   ^
               [1, 2, 3]
position 2     [1, 2, 3]         the second 2 is now at position 1 and was never looked at
                      ^
```

**How to read this diagram**

Each block is one round of the loop. The `^` shows which position the loop is looking at.

1. **Position 0:** there's a 1. It stays.
2. **Position 1:** there's a 2, and it's removed. Now everything behind it moves one place to the left. The second 2 was at position 2, and now it's at position 1.
3. **Position 2:** the loop has moved on. At position 2, there's the 3. The second 2 is **behind** the loop now, and nobody ever looked at it.

The result is `[1, 2, 3]` instead of `[1, 3]`. There's no error message, and that makes this mistake so unpleasant.

**The solution:** build a new list and leave the old one alone, for example `[n for n in numbers if n != 2]`.

## 13. Loops inside loops

```python
for model in ["small", "large"]:
    for temperature in [0.0, 0.7]:
        print(model, temperature)     # 4 lines
```

The inner loop runs completely for every round of the outer one. So the numbers are **multiplied**: 2 × 2 is harmless, but comparing 10,000 texts with 10,000 others makes 100 million steps. If a program suddenly becomes slow with more data, look for nested loops first.

## How an AI Engineer uses this

This is the skeleton of an agent. It isn't connected to a real model, but the loop is the same as in a real one:

```python
planned_answers = ["use_tool: search", "use_tool: search", "final: 24 days"]
MAX_STEPS = 5

step = 0
result = None
while step < MAX_STEPS:
    reply = planned_answers[step]          # here, a real agent would call the model
    step += 1
    if reply.startswith("final:"):
        result = reply.removeprefix("final:").strip()
        break
    print(f"step {step}: running {reply}")
else:
    result = "I couldn't finish this in time."

print(result)
# step 1: running use_tool: search
# step 2: running use_tool: search
# 24 days
```

Look at `MAX_STEPS`. Without it, a confused model could ask for the same tool forever, and every round costs money. Every agent framework has a setting like this, and now you know why. The `else` belongs to the `while` and runs only if the loop ended **without** `break`.

## Common mistakes

- `if x = 5:` instead of `if x == 5:`.
- `if model == "small" or "medium":` is always true, because `"medium"` on its own counts as true. Write `if model in ("small", "medium"):`.
- Conditions in the wrong order, so that one of them can never be reached.
- `if not score:` although 0 is a valid score.
- A `while` loop that never ends.
- Changing a list while going through it.
- Calculating a total and never printing it. Read the task again before you say that you're done.
- Writing `elif is_urgent is True:`. `elif is_urgent:` is enough.
- Checking `text.lower() == "exit"` without `strip()`. Then `" exit "` doesn't stop the loop. And after cleaning the input, going on with the uncleaned one.
- Numbers in the middle of the code, such as `if length > 3000:`. Give them a name: `MAX_LENGTH = 3000`.

## Interview questions with answers

**Question 1: How would you prevent an AI agent from running forever?**

**Answer:** With a fixed maximum number of rounds, plus a limit on time and on tokens. When a limit is reached, the loop ends with a clear message, and I log it.

**Why it matters:** the model decides whether another round is needed, and it can go round in circles, for example by calling the same failing tool again and again. Each round costs money.

**Follow-up:** `for` or `while`? **Answer:** `for step in range(max_steps)` is the safer choice, because it can't run forever. With `break` when the answer is ready, and `else` for the case that the limit was reached.

---

**Short ones**

| Question | Answer |
|---|---|
| What does `for ... else` do? | The `else` runs if the loop ended without `break` |
| `break` or `continue`? | Leave the loop, or skip to the next round |
| How do you merge two dicts? | `a \| b`, the right one wins |
| Remove duplicates, keep the order? | `list(dict.fromkeys(items))` |
| What does `zip` do with lists of different lengths? | Stops at the shorter one. `strict=True` makes it an error |

---

**Question 2: What's truthiness, and where does it cause bugs?**

**Answer:** In a condition, Python treats `0`, `0.0`, `""`, `[]`, `{}` and `None` as "no" and everything else as "yes". `if not items` is a good way to check for an empty list. But `if not score` treats a valid score of 0 like a missing one.

**Why it matters:** "Missing" and "zero" are two different things. In an evaluation, mixing them up makes the average too good, because the zeros disappear.

**Real example:** `if user_limit:` was meant to check whether a limit was set. A blocked user had the limit 0, so the check was skipped and they could use as much as they liked. `if user_limit is not None:` is right.

**Follow-up:** Why `is None` and not `== None`? **Answer:** There's exactly one `None`, so you ask whether it's this object. A class can also change what `==` means, but never what `is` means.

---

**Question 3: What does short-circuit evaluation mean?**

**Answer:** With `and`, Python stops at the first "no", and with `or` at the first "yes". The rest isn't calculated at all.

**Why it matters:** You can put a check in front that protects the second part, and you can put the cheap check before the expensive one.

**Real example:** `if documents and documents[0]["score"] > 0.8` never crashes for an empty list, because the second part isn't reached.

**Follow-up:** What does `name or "guest"` return? **Answer:** `name` if it isn't empty, otherwise `"guest"`. `or` returns one of the two values, not necessarily `True` or `False`.

## Quick revision

| Task | Tool |
|---|---|
| First match wins | `if` / `elif` / `else`, the strictest condition first |
| In a range | `0 <= score <= 1` |
| One of several | `if role in ("admin", "editor")` |
| Number and element | `for i, x in enumerate(items, start=1)` |
| Two lists together | `for a, b in zip(xs, ys)` |
| Blocks of 10 | `for start in range(0, len(items), 10)` |
| Until something happens | `while`, always with a maximum |

## Quick self-check

1. What does `for i, x in enumerate(["rag", "llm"], start=1): print(i, x)` print?
2. With `tokens = 9500`, what's wrong with checking `> 2000` before `> 8000`?
3. What's the difference between `break` and `continue`?
4. Why is `if role == "admin" or "editor":` a security problem?

<details>
<summary>Answers</summary>

1. `1 rag` and then `2 llm`.
2. 9500 already matches `> 2000`, so the branch for `> 8000` can never run.
3. `break` leaves the loop, `continue` skips the rest of this round.
4. `"editor"` on its own counts as true, so the condition is true for everybody. Write `if role in ("admin", "editor"):`.

</details>

## Resources

- [More control flow tools](https://docs.python.org/3/tutorial/controlflow.html): `if`, `for`, `range`, `break`, `else` and `match` in the official tutorial
- [Truth value testing](https://docs.python.org/3/builtins/stdtypes.html#truth-value-testing): the complete list of what counts as "no"
- [Built-in functions](https://docs.python.org/3/builtins/functions.html): `enumerate`, `zip`, `range`, `sum`, `any` and `all`

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Fundamentals.

**Previous:** [3: Lists and copies](03_lists_and_copies.md) · **Next:** [5: Dicts, tuples and sets](05_dicts_tuples_sets.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2001_python_basics/topic_01_fundamentals/04_conditions_and_loops.md)*
