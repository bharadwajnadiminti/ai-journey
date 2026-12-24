# Lesson 2: Conditions, loops, dicts, tuples, sets

**Exercises:** `ex1.py` to `ex4.py`, `bonus.py` in this folder.

**How to study this one:** two sittings.
- Sitting 1: Part A (conditions) and Part B (loops), then `ex1.py` and `ex2.py`.
- Sitting 2: Part C (dicts), Part D (tuples and sets), the worked example, then the other exercises.

---

## The big picture

In Lesson 1, your programs ran from top to bottom, every line exactly once. Real programs have to **decide** ("is this question too long for the small model?") and **repeat** ("do this for all 500 documents"). And they need a way to keep related information together. That's what this lesson is about.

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

The diamonds are `if`, the arrow going back is a loop, and the messages are a list of dicts. By the end of this lesson, you'll know all the parts.

---

# Part A: Conditions

## A1. if, elif, else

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

## A2. Comparing and combining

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

## A3. What counts as "no"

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

## A4. Python stops as soon as it knows the answer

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

## A5. Two short forms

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

---

# Part B: Loops

## B1. for: do the same with every element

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

## B2. range: loops with numbers

```python
print(list(range(5)))          # [0, 1, 2, 3, 4]
print(list(range(2, 5)))       # [2, 3, 4]
print(list(range(0, 10, 3)))   # [0, 3, 6, 9]
```

The end is never included, just as with slices. The third number is the step size, and with it you can form **batches**. An embedding API may accept only 10 texts at a time, and you have 23:

```python
texts = [f"text {n}" for n in range(23)]    # this short form is in Lesson 4
for start in range(0, len(texts), 10):
    batch = texts[start:start + 10]
    print(f"sending {len(batch)} texts")
# sending 10 texts
# sending 10 texts
# sending 3 texts
```

`start` takes the values 0, 10 and 20. The last slice goes beyond the end, and as you know from Lesson 1, a slice doesn't mind that.

## B3. Three patterns that you'll write again and again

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

## B4. while: as long as a condition is true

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

## B5. break, continue and else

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

## B6. Don't change a list while you're looping over it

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

## B7. Loops inside loops

```python
for model in ["small", "large"]:
    for temperature in [0.0, 0.7]:
        print(model, temperature)     # 4 lines
```

The inner loop runs completely for every round of the outer one. So the numbers are **multiplied**: 2 × 2 is harmless, but comparing 10,000 texts with 10,000 others makes 100 million steps. If a program suddenly becomes slow with more data, look for nested loops first.

---

# Part C: Dicts

## C1. Finding things by name

In a list, you find things by their position. But who remembers that the temperature is at position 3? In a **dict** (dictionary), each value has a name, the **key**:

```python
config = {"model": "small", "temperature": 0.2}

print(config["model"])          # small
config["temperature"] = 0.7     # change
config["stream"] = True         # add
del config["stream"]            # remove
print(config)                   # {'model': 'small', 'temperature': 0.7}
```

If you ask for a key that doesn't exist, the program stops with a `KeyError`. If you expect that it might be missing, use `get`:

```python
print(config.get("top_p"))          # None
print(config.get("top_p", 1.0))     # 1.0
print("top_p" in config)            # False   get doesn't add anything
```

When do you use which? With square brackets if the key **has to** be there. An error is then a good thing, because it shows you that something is wrong. With `get` if it's **optional**.

```python
for key, value in config.items():
    print(key, "=", value)
```

## C2. Why dicts are so fast

In a list with a million entries, Python has to look at them one by one until it finds the right one. In a dict, it calculates the storage location from the key and goes straight there.

```mermaid
flowchart LR
    K["key: 'temperature'"] --> H["hash function<br/>turns the key into a number"]
    H --> S["storage place 5"]
    S --> V["value: 0.7"]
```

The function that turns the key into a number is called a **hash function**. This is why a search takes about the same time with 10 entries as with 10 million.

It also explains a rule: keys have to be **immutable**, so text, numbers or tuples. If a key could change, the calculation would give a different place, and Python would no longer find the value.

## C3. Dicts within dicts: the answer of a model

The answer of nearly every AI service looks something like this:

```python
response = {
    "model": "small",
    "usage": {"input_tokens": 120, "output_tokens": 45},
    "choices": [
        {"message": {"role": "assistant", "content": "RAG looks things up first."}}
    ],
}

print(response["usage"]["input_tokens"])                  # 120
print(response["choices"][0]["message"]["content"])       # RAG looks things up first.
print(response.get("usage", {}).get("cached_tokens", 0))  # 0
```

Read a long access from left to right, one step at a time: `choices` is a list, `[0]` is its first element, that's a dict, its `message` is another dict, and `content` is the text.

The last line is the careful version. If `usage` is missing, `get` returns an empty dict, and the second `get` still works.

If you're lost in a large answer, print it nicely: `import json; print(json.dumps(response, indent=2))`.

A chat, by the way, is a **list of dicts**. Each message has a role and a text:

```python
messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "What is RAG?"},
]
messages.append({"role": "assistant", "content": "It looks things up first."})
print(len(messages), messages[-1]["role"])     # 3 assistant
```

## C4. Counting and grouping

Two patterns that appear in nearly every coding interview. **Counting:**

```python
counts = {}
for word in "the model reads the text".split():
    counts[word] = counts.get(word, 0) + 1
print(counts)     # {'the': 2, 'model': 1, 'reads': 1, 'text': 1}
```

If the word isn't there yet, `get` returns 0, and 1 is added. If it's there already, the count goes up by one.

**Grouping:**

```python
chunks = [
    {"source": "hr.pdf", "text": "leave policy"},
    {"source": "it.pdf", "text": "vpn setup"},
    {"source": "hr.pdf", "text": "notice period"},
]
by_source = {}
for chunk in chunks:
    by_source.setdefault(chunk["source"], []).append(chunk["text"])
print(by_source)
# {'hr.pdf': ['leave policy', 'notice period'], 'it.pdf': ['vpn setup']}
```

`setdefault(key, [])` means: "Give me the list for this key. If there isn't one yet, create an empty one first." This way, a RAG system collects all the text passages that come from the same file.

## C5. Merging

```python
defaults = {"model": "small", "temperature": 0.2}
chosen = {"temperature": 0.9}
print(defaults | chosen)     # {'model': 'small', 'temperature': 0.9}
```

If a key appears in both, the **right** one wins. So the defaults are on the left, and what the user chose is on the right.

And one more fact: dicts keep the order in which you added the keys.

---

# Part D: Tuples and sets

## D1. Tuples: values that belong together and don't change

```python
result = ("hr.pdf", 0.91)
name, score = result           # unpacking: two names at once
print(name, score)             # hr.pdf 0.91

a, b = 1, 2
a, b = b, a                    # swapping
print(a, b)                    # 2 1

first, *rest = [1, 2, 3, 4]
print(first, rest)             # 1 [2, 3, 4]
```

A tuple is like a list that nobody can change any more. You use it for small, fixed groups. And because it's immutable, it can be a key in a dict, for example `prices[("small", "input")]`.

A trap: a tuple with one element needs a comma. `(5,)` is a tuple, `(5)` is just the number 5.

## D2. Sets: every element only once

```python
seen = set()                   # an empty set. {} would be an empty dict!
for doc_id in ["d1", "d2", "d1"]:
    if doc_id in seen:
        print("already processed:", doc_id)     # already processed: d1
    seen.add(doc_id)
print(len(seen))               # 2
```

A set doesn't store any duplicates, and the question "is it in there?" is just as fast as with a dict. In return, it has no order and no positions. `seen[0]` is an error.

You can calculate with sets as well:

```python
allowed = {"admin", "editor"}
user = {"viewer", "editor"}
print(allowed & user)      # {'editor'}    in both
print(user - allowed)      # {'viewer'}    only on the left
print(len(allowed | user)) # 3             all together
```

`allowed & user` answers the question "does this user have at least one of the permitted roles?". That's how access control works in many applications.

To remove duplicates from a list **without losing the order**, use a dict:

```python
print(list(dict.fromkeys(["b", "a", "b", "c"])))    # ['b', 'a', 'c']
```

## D3. Which one do I use?

```mermaid
flowchart TD
    Q{"What do you need?"} -->|"look things up by name"| D["dict"]
    Q -->|"no duplicates, or a quick<br/>'is it in there?'"| S["set"]
    Q -->|"an order, and it changes"| L["list"]
    Q -->|"a small fixed group"| T["tuple"]
```

| | list | tuple | dict | set |
|---|---|---|---|---|
| Written as | `[1, 2]` | `(1, 2)` | `{"a": 1}` | `{1, 2}` |
| Has an order | yes | yes | yes, as added | no |
| Can be changed | yes | no | yes | yes |
| Duplicates | yes | yes | not for keys | no |
| Is `x in ...` fast? | no | no | yes (keys) | yes |

---

# Worked example: how good is the model in each topic?

You've sent test questions to a model and want to know where it's weak. Here you'll find conditions, a loop, dicts and grouping in one program:

```python
results = [
    {"topic": "math", "expected": "4", "answer": "4"},
    {"topic": "geography", "expected": "Paris", "answer": "paris "},
    {"topic": "math", "expected": "9", "answer": "8"},
    {"topic": "geography", "expected": "Tokyo", "answer": "Kyoto"},
    {"topic": "math", "expected": "10", "answer": "10"},
]

stats = {}
wrong = []
for result in results:
    topic = stats.setdefault(result["topic"], {"correct": 0, "total": 0})
    topic["total"] += 1
    if result["answer"].strip().lower() == result["expected"].strip().lower():
        topic["correct"] += 1
    else:
        wrong.append(result)

for name, numbers in stats.items():
    share = numbers["correct"] / numbers["total"]
    print(f"{name:<10} {numbers['correct']}/{numbers['total']}  {share:.0%}")

print("\nTo look at:")
for result in wrong:
    print(f"- expected {result['expected']!r}, got {result['answer']!r}")
```
```text
math       2/3  67%
geography  1/2  50%

To look at:
- expected '9', got '8'
- expected 'Tokyo', got 'Kyoto'
```

What to take from it:

- `"paris "` counts as right, because both sides are cleaned up before the comparison. Without this, you'd be measuring typing details and not the knowledge of the model.
- `topic` is the same dict that's stored in `stats`, not a copy. That's why `topic["total"] += 1` changes the number in `stats`. This is F1 from Lesson 1, this time as an advantage.
- The numbers tell you **that** something is wrong. Only the list of wrong answers shows you **what**.
- `!r` in an f-string shows the text with quotes. This makes spaces visible.

---

## Common beginner mistakes

- `if x = 5:` instead of `if x == 5:`.
- `if model == "small" or "medium":` is always true, because `"medium"` on its own counts as true. Write `if model in ("small", "medium"):`.
- Conditions in the wrong order, so that one of them can never be reached.
- `if not score:` although 0 is a valid score.
- A `while` loop that never ends.
- Changing a list while going through it.
- `{}` for an empty set.
- Dividing by the length of a list that might be empty.

## Mistakes I made (from code review)

- Calculated totals but never printed them. Re-read the task against the output before saying done.
- Wrote `elif is_urgent is True:`. Just `elif is_urgent:`.
- Forgot the "why" comment that the exercise asked for.
- Counted correct answers by starting at the total and subtracting. It works, but counting up from 0 is easier to read.
- No guard against an empty list: `x / len(items)` crashes.
- Checked `.lower() == "exit"` without `.strip()`, so `" exit "` didn't stop the loop. Saved the raw input instead of the cleaned one.
- Small style things: `counter , value` (space before the comma), `if x > 3000 :` (space before the colon), numbers in the code instead of named constants.

---

## Interview questions with full answers

**Question 1: List, tuple, set, dict: when do you use which?**

**Answer:** A list for an ordered collection that changes, such as chat messages. A tuple for a small fixed group, such as a document name with its score. A dict for access by name, such as settings or JSON. A set for unique elements and quick checks, such as the IDs of documents already processed.

**Why it matters:** the choice decides how fast the program is. `x in some_list` looks at every element, `x in some_set` goes straight to the right place.

**Real example:** a job checks for each of 200,000 documents whether it has already been processed. With a list, this took hours, because every check went through the whole list. After changing it to a set, it was done in seconds.

**Follow-up:** Why can't a list be a dict key? **Answer:** Keys need a hash value that never changes. A list can change, so it has none.

---

**Question 2: How does a dict work inside?**

**Answer:** It's a hash table. Python calculates a hash from the key and uses it to find the storage place. If two keys end up at the same place (a **collision**), Python also compares the keys and tries the next place. On average, access takes constant time, written as O(1).

**Follow-up:** And in the worst case? **Answer:** O(n), if very many keys collide. In practice, this hardly ever happens.

---

**Question 3: How do you find the most frequent element in a list?**

**Answer:** I count with a dict and remember the best one, or I use `collections.Counter`:

```python
from collections import Counter
words = ["rag", "agent", "rag", "eval"]
print(Counter(words).most_common(1))    # [('rag', 2)]
```

**Why:** each element is looked at once, so O(n). Calling `list.count()` for every element would be O(n²).

**Follow-up:** And if there's a tie? **Answer:** `most_common` keeps the order in which they first appeared. If all of them are wanted, I take the highest number and collect all the elements that have it.

---

**Question 4: How would you prevent an AI agent from running forever?**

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

## Quick self-check

1. What does `for i, x in enumerate(["rag", "llm"], start=1): print(i, x)` print?
2. `config = {"model": "small"}`. What do `config["top_p"]` and `config.get("top_p", 1.0)` do?
3. With `tokens = 9500`, what's wrong with checking `> 2000` before `> 8000`?
4. How do you make an empty set?
5. What's the difference between `break` and `continue`?
6. Why is `if role == "admin" or "editor":` a security problem?

<details>
<summary>Answers</summary>

1. `1 rag` and then `2 llm`.
2. The first raises a `KeyError`. The second returns `1.0` and leaves the dict as it is.
3. 9500 already matches `> 2000`, so the branch for `> 8000` can never run.
4. `set()`. `{}` is an empty dict.
5. `break` leaves the loop, `continue` skips the rest of this round.
6. `"editor"` on its own counts as true, so the condition is true for everybody. Write `if role in ("admin", "editor"):`.

</details>

**Previous:** [Lesson 1](../01_basics/notes.md) · **Next:** [Lesson 3: functions and modules](../03_functions/notes.md)
