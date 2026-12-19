# Lesson 2: Conditionals, loops, dicts, tuples, sets

**Exercises:** `ex1.py` to `ex4.py`, `bonus.py` in this folder.

---

## 1. if / elif / else

Like a security guard going down a list of rules from the top: the **first** rule that matches decides, and the rest are skipped.

```python
if tokens > 8000:
    model = "large-context-model"
elif tokens > 2000:
    model = "standard-model"
else:
    model = "cheap-model"
```

- Indentation (4 spaces) is part of the syntax.
- Comparisons: `==  !=  <  <=  >  >=`. Combine with `and`, `or`, `not`.
- `=` assigns, `==` compares. Mixing them up is a classic bug.
- **Order matters.** Put the most specific / highest check first. If `tokens > 2000` comes before `tokens > 8000`, the 8000 branch can never run.
- Test booleans directly: `if is_urgent:` not `if is_urgent is True:` or `== True`.

**Truthiness**: these all count as False in an `if`:
```python
"", 0, 0.0, [], {}, set(), None
```
So `if not question:` catches an empty string.

**One-line conditional**
```python
accuracy = correct / total if total > 0 else 0.0
```

**Where it shows up:** model routing, guardrails (`if "ignore previous instructions" in text.lower()`), retries (`if status_code == 429`).

---

## 2. for loops

A conveyor belt: each item comes past and you do the same job on it.

```python
for chunk in chunks:
    print(chunk)

for i, chunk in enumerate(chunks, start=1):   # position + value
    print(f"{i}. {chunk}")

for n in range(3):        # 0, 1, 2
    ...
for n in range(1, 6):     # 1 to 5
    ...

for key, value in config.items():   # loop a dict
    ...
```

**Accumulator pattern** (used everywhere):
```python
total = 0
for tokens in token_counts:
    total += tokens
```

**Counting pattern**
```python
heavy = 0
for t in token_counts:
    if t > 3000:
        heavy += 1
```

**Best-so-far pattern**
```python
best_word, best_count = "", 0
for word, count in counts.items():
    if count > best_count:
        best_word, best_count = word, count
```

---

## 3. while loops, break, continue

Keep going until a condition says stop.

```python
attempts = 0
while attempts < 3:
    attempts += 1
    print(f"Calling API, attempt {attempts}")
```

```python
while True:
    msg = input("You: ").strip()
    if msg.lower() == "exit":
        break          # leave the loop now
    if msg == "":
        continue       # skip to the next round
    messages.append({"role": "user", "content": msg})
```

- A `while` whose condition never turns False runs forever. Ctrl+C stops it.
- Don't add/remove items from a list while looping over it. Build a new list instead.

**Where it shows up:** retry loops, chat loops, and the agent loop: `while not done: think → call tool → observe`.

---

## 4. Dicts

A contacts list: look things up by name (key), not by position. Lookups stay fast no matter how big it gets.

```python
config = {"model": "gpt-4o-mini", "temperature": 0.2}

config["model"]              # "gpt-4o-mini"
config["top_p"]              # KeyError, the key doesn't exist
config.get("top_p")          # None, no error
config.get("top_p", 1.0)     # 1.0, the default. Does NOT add the key
config["temperature"] = 0.7  # update
config["stream"] = True      # add
del config["stream"]         # remove
"model" in config            # True, checks keys
len(config)

config.keys(), config.values(), config.items()
```

**Counting with a dict** (very common in interviews):
```python
counts = {}
for word in words:
    counts[word] = counts.get(word, 0) + 1
```

- Keys must be immutable: str, int, tuple. Values can be anything.
- A list of dicts is how most real data arrives (JSON from APIs):
```python
messages = [
    {"role": "system", "content": "You are helpful."},
    {"role": "user", "content": "What is RAG?"},
]
for m in messages:
    print(m["role"], m["content"])
```

**Where it shows up:** request bodies, JSON responses, chat messages, tool definitions for agents, chunk metadata like `{"source": "hr_policy.pdf", "page": 4}`. The most important structure in this whole roadmap.

---

## 5. Tuples

A sealed envelope: ordered, can't be changed.

```python
point = (12.97, 77.59)
lat, lon = point              # unpacking
def min_max(xs):
    return min(xs), max(xs)   # returns a tuple
low, high = min_max([3, 1, 2])
```
Use for fixed records, returning several values, and as dict keys.

## 6. Sets

A guest list: no duplicates, no order, membership check is instant.

```python
tags = {"rag", "llm", "rag"}   # {'rag', 'llm'}
seen = set()                    # NOT {} (that's an empty dict)
seen.add("doc_1")
"doc_1" in seen                 # True
set([1, 2, 2, 3])               # {1, 2, 3}  dedupe a list
{"a", "b"} & {"b", "c"}         # {'b'}         intersection
{"a", "b"} | {"b", "c"}         # {'a','b','c'} union
{"a", "b"} - {"b"}              # {'a'}         difference
```
**Where it shows up:** removing duplicate chunks, tracking processed document IDs. DSA: Contains Duplicate is a set problem.

---

## Choosing a structure

| Need | Use |
|---|---|
| Ordered items you'll change | list |
| Fixed group of values | tuple |
| Look up by name/key | dict |
| Unique items, fast "is it in there?" | set |

---

## Mistakes I made (from code review)

- Calculated totals but never printed them. Re-read the question against the output before saying done.
- Wrote `elif is_urgent is True:`. Just `elif is_urgent:`.
- Forgot the "why" comment the exercise asked for.
- Counted correct answers by starting at the total and subtracting. Works, but counting up from 0 is easier to read.
- No guard against an empty list: `x / len(items)` crashes when the list is empty.
- Checked `.lower() == "exit"` without `.strip()` first, so `" exit "` didn't stop the loop. Saved the raw input instead of the cleaned one.
- Small style things: `counter , value` (space before comma), `if x > 3000 :` (space before colon), magic numbers instead of named constants.

## Quick self-check

1. What does `for i, x in enumerate(["rag", "llm"], start=1): print(i, x)` print?
2. `config = {"model": "gpt-4o-mini"}`. What do `config["top_p"]` and `config.get("top_p", 1.0)` do?
3. With `tokens = 9500`, what's wrong with checking `> 2000` before `> 8000`?
4. How do you make an empty set?
5. What's the difference between `break` and `continue`?

<details>
<summary>Answers</summary>

1. `1 rag` then `2 llm`.
2. The first raises `KeyError`. The second returns `1.0` and leaves the dict unchanged.
3. 9500 matches `> 2000` first, so it picks the standard model. The `> 8000` branch can never run. Most specific check goes first.
4. `set()`. `{}` is an empty dict.
5. `break` exits the loop completely; `continue` skips the rest of this round and moves to the next item.

</details>
