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

## 7. Deep dive: conditions

### Chained comparisons
```python
temperature = 0.7
0 <= temperature <= 2      # True, reads like maths
```

### `and` / `or` short-circuit
Python stops as soon as it knows the answer.
```python
docs = []
if docs and docs[0] == "intro":   # docs is empty → stops at `docs`, no IndexError
    ...
```
`or` returns the first truthy value, which gives you a quick default:
```python
user_model = ""
model = user_model or "gpt-4o-mini"   # "gpt-4o-mini"
```

### `in` works everywhere
```python
"rag" in "what is rag?"          # substring in a string
"rag" in ["rag", "llm"]          # item in a list
"model" in {"model": "x"}        # key in a dict
"rag" in {"rag", "llm"}          # item in a set (fastest)
```

### Nested conditions vs flat ones
```python
# Hard to read
if user:
    if user["active"]:
        if user["tier"] == "premium":
            allow = True

# Easier
allow = bool(user) and user["active"] and user["tier"] == "premium"
```

### `match` (Python 3.10+)
Good when you're comparing one value against many fixed options:
```python
match status_code:
    case 200:
        result = "ok"
    case 401 | 403:
        result = "auth problem"
    case 429:
        result = "rate limited, retry later"
    case _:
        result = "something else"
```

---

## 8. Deep dive: loops

### Loop with an index only when you need it
```python
for name in names:                      # usually all you need
for i, name in enumerate(names):        # when position matters
for i in range(len(names)):             # avoid, enumerate is cleaner
```

### Looping over two lists together: `zip`
```python
questions = ["Capital of France?", "2 + 2?"]
answers = ["Paris", "4"]
for q, a in zip(questions, answers):
    print(f"{q} -> {a}")
```
`zip` stops at the shorter list.

### Nested loops
```python
models = ["small", "large"]
temperatures = [0.0, 0.7]
for m in models:
    for t in temperatures:
        print(f"run eval: model={m}, temperature={t}")   # 4 runs
```
Inner loop runs fully for every outer item. 1000 × 1000 = a million steps, so watch nested loops on big data (this is what Big-O is about in DSA).

### `range` details
```python
range(5)          # 0 1 2 3 4
range(2, 5)       # 2 3 4
range(0, 10, 2)   # 0 2 4 6 8
range(5, 0, -1)   # 5 4 3 2 1
```

### `for ... else` (rare but asked in interviews)
The `else` runs only if the loop **didn't** `break`.
```python
for doc in docs:
    if "refund" in doc:
        print("found it")
        break
else:
    print("no refund policy found")
```

### Batching, a pattern you'll use for embeddings
APIs often limit how many items you can send at once.
```python
texts = [f"chunk {i}" for i in range(23)]   # list comprehension, Lesson 4
batch_size = 10
for start in range(0, len(texts), batch_size):
    batch = texts[start:start + batch_size]
    print(f"sending {len(batch)} texts")    # 10, 10, 3
```

### Retry with backoff, a real `while` loop
```python
import time

attempt = 0
max_attempts = 3
success = False
while attempt < max_attempts and not success:
    attempt += 1
    print(f"attempt {attempt}")
    success = attempt == 3          # pretend the 3rd call works
    if not success:
        time.sleep(2 ** attempt)    # wait 2s, 4s, ... (exponential backoff)
```

---

## 9. Deep dive: dicts

### Nested dicts (this is what JSON looks like)
```python
response = {
    "id": "msg_123",
    "model": "gpt-4o-mini",
    "usage": {"input_tokens": 120, "output_tokens": 45},
    "choices": [{"message": {"role": "assistant", "content": "RAG is..."}}],
}
response["usage"]["input_tokens"]                 # 120
response["choices"][0]["message"]["content"]      # 'RAG is...'
response.get("usage", {}).get("cache_tokens", 0)  # 0, safe when keys might be missing
```

### Useful dict methods
| Method | What it does |
|---|---|
| `d.get(k, default)` | value or default, never errors |
| `d.keys()` / `d.values()` / `d.items()` | views for looping |
| `d.update(other)` | merge another dict in (overwrites matching keys) |
| `d.pop(k, default)` | remove a key and return its value |
| `d.setdefault(k, default)` | get the value, or insert default if missing |
| `{**a, **b}` / `a \| b` | new merged dict (right side wins) |

```python
defaults = {"model": "gpt-4o-mini", "temperature": 0.2}
overrides = {"temperature": 0.9}
config = defaults | overrides     # {'model': 'gpt-4o-mini', 'temperature': 0.9}
```

### Grouping, a very common pattern
```python
chunks = [
    {"source": "hr.pdf", "text": "leave policy"},
    {"source": "it.pdf", "text": "vpn setup"},
    {"source": "hr.pdf", "text": "notice period"},
]
by_source = {}
for c in chunks:
    by_source.setdefault(c["source"], []).append(c["text"])
# {'hr.pdf': ['leave policy', 'notice period'], 'it.pdf': ['vpn setup']}
```

### Facts worth knowing
- Since Python 3.7, dicts **keep insertion order**.
- Lookup by key is O(1) on average (hash table), list search is O(n). This is why "use a dict/set" is the answer to so many DSA problems.
- Don't add/remove keys while looping over the same dict. Loop over `list(d.keys())` if you must.

---

## 10. Deep dive: tuples and sets

### Tuple gotchas
```python
single = (5,)     # a one-item tuple needs the comma
not_tuple = (5)   # just the int 5
a, b = b, a       # swap two variables using tuple unpacking
first, *rest = [1, 2, 3, 4]   # first=1, rest=[2, 3, 4]
```

### Set uses
```python
emails = ["a@x.com", "b@x.com", "a@x.com"]
unique = set(emails)                 # removes duplicates
len(unique)                          # 2

allowed_roles = {"admin", "editor"}
user_roles = {"viewer", "editor"}
if allowed_roles & user_roles:       # any overlap?
    print("access granted")          # this is RBAC in one line
```
Sets have no order and no indexing: `my_set[0]` is an error.

---

## 11. Worked example: scoring a small eval run

```python
results = [
    {"id": 1, "category": "math", "expected": "4", "predicted": "4"},
    {"id": 2, "category": "geo", "expected": "Paris", "predicted": "paris "},
    {"id": 3, "category": "math", "expected": "9", "predicted": "8"},
    {"id": 4, "category": "geo", "expected": "Tokyo", "predicted": "Kyoto"},
    {"id": 5, "category": "math", "expected": "10", "predicted": "10"},
]

per_category = {}
for r in results:
    stats = per_category.setdefault(r["category"], {"correct": 0, "total": 0})
    stats["total"] += 1
    if r["predicted"].strip().lower() == r["expected"].strip().lower():
        stats["correct"] += 1

for category, stats in per_category.items():
    accuracy = stats["correct"] / stats["total"]
    print(f"{category:<6} {stats['correct']}/{stats['total']}  {accuracy:.0%}")
```
Output:
```
math   2/3  67%
geo    1/2  50%
```
Accuracy per category is exactly how real eval dashboards slice results.

---

## Interview questions on this lesson

1. **List vs tuple vs set vs dict, when to use each?** See the table above.
2. **Why are dict lookups fast?** Keys are hashed, so Python jumps straight to the slot instead of scanning.
3. **Why must dict keys be immutable?** The hash must never change, or the key couldn't be found again.
4. **What does `for ... else` do?** The `else` runs when the loop finished without `break`.
5. **How do you remove duplicates from a list?** `list(set(items))` (loses order) or `list(dict.fromkeys(items))` (keeps order).
6. **How do you merge two dicts?** `a | b` or `{**a, **b}`.
7. **Find the most frequent element in a list.** Count with a dict, track the best.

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
