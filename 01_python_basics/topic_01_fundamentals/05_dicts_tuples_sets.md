# 5: Dicts, tuples and sets

**[Topic 1: Fundamentals](../README.md#topic-1-fundamentals)** · **Sub-topic 5 of 19** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [4: Conditions and loops](04_conditions_and_loops.md) · **Next:** [6: Functions and arguments](../topic_02_functions_and_modules/06_functions_and_arguments.md)

---

## Overview

A list finds things by position. A **dict** finds them by name, a **tuple** keeps a few values together, and a **set** holds every element only once. Together with lists, these are the four containers that you'll use every day.

**After this sub-topic you can**

- read and change nested dicts, such as the answer of an API
- count and group with a dict
- avoid a `KeyError` in the right way
- choose the right container and explain your choice

**Why an AI Engineer needs it:** JSON becomes a dict in Python. Every request to a model and every answer is one. The metadata of your documents are dicts, and the set of IDs that you've already processed is what prevents a job from doing its work twice.

## 1. Finding things by name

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

## 2. Why dicts are so fast

In a list with a million entries, Python has to look at them one by one until it finds the right one. In a dict, it calculates the storage location from the key and goes straight there.

```mermaid
flowchart LR
    K["key: 'temperature'"] --> H["hash function<br/>turns the key into a number"]
    H --> S["storage place 5"]
    S --> V["value: 0.7"]
```

**How to read this diagram**

Read it from left to right. You want the value for the key `'temperature'`.

1. **The key goes into the hash function.** This is a small calculation that turns any text into a number. The same text always gives the same number.
2. **The number says where the value is stored,** in this example at place 5.
3. **Python goes straight to place 5** and takes the 0.7.

The function that turns the key into a number is called a **hash function**. In a list, Python would have to look at one element after the other. Here, it calculates the place and goes there directly.

The function that turns the key into a number is called a **hash function**. This is why a search takes about the same time with 10 entries as with 10 million.

It also explains a rule: keys have to be **immutable**, so text, numbers or tuples. If a key could change, the calculation would give a different place, and Python would no longer find the value.

**A dict calculates from the key in which slot the value is stored:**

```text
                                              slots
                                            +---+-------+
                                            | 0 |       |
   key           calculates the slot        +---+-------+
+---------+        +----------+             | 1 |  3.0  |
| "small" | -----> |  hash()  | ---+        +---+-------+
+---------+        +----------+    |        | 2 |       |
                                   |        +---+-------+
                                   +------> | 3 |  0.5  |   <-- found in one step
                                            +---+-------+
                                            | 4 |       |
                                            +---+-------+
```

**How to read this diagram**

On the left is the key, in the middle the calculation, and on the right a part of the memory with numbered places (slots).

1. You ask for `prices["small"]`.
2. `hash()` turns the text `"small"` into a number, and from that number follows slot 3.
3. Python looks in slot 3 and finds 0.5. That was one single step.

Slot 1 holds the value of another key, 3.0. Python never looked at it. The empty slots are there on purpose: they leave room, so that two keys rarely land in the same place.

The diagram shows why a dict with a million entries is as fast as one with ten. Python doesn't search. It **calculates** from the key where the value is. It's also the reason why keys must not change: a changed key would lead to a different slot, and the value could never be found again.

## 3. Dicts within dicts: the answer of a model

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

**Every pair of brackets goes one level deeper:**

```text
response["choices"][0]["message"]["content"]

response            a dict
  "choices"         a list
    [0]             its first element, a dict
      "message"     a dict
        "content"   the text of the answer
```

**How to read this diagram**

The first line is the code. Below it is the same path, one level deeper with each line. Read it from top to bottom.

1. **`response`** is a dict, the complete answer from the model provider.
2. **`["choices"]`** takes the value for this key. It's a list, because you can ask for several answers at once.
3. **`[0]`** takes the first element of this list. It's a dict again.
4. **`["message"]`** is another dict, with the role and the content.
5. **`["content"]`** is finally the text that you want to show.

**The trick for long paths:** go one step at a time, and print the type after each one, for example `print(type(response["choices"]))`. If it's a dict, continue with a name in quotes. If it's a list, continue with a number.

## 4. Counting and grouping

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

```text
Counting:                               Grouping:
"rag"   ->  {"rag": 1}                  ("hr", doc1)  ->  {"hr": [doc1]}
"evals" ->  {"rag": 1, "evals": 1}      ("it", doc2)  ->  {"hr": [doc1], "it": [doc2]}
"rag"   ->  {"rag": 2, "evals": 1}      ("hr", doc3)  ->  {"hr": [doc1, doc3], "it": [doc2]}

the value is a number that grows        the value is a list that grows
```

**How to read this diagram**

Both halves build a dict step by step. On the left of each arrow is what comes in, and on the right is the state of the dict after that.

1. **Counting:** the value is a number. "rag" comes in for the first time, so it starts at 1. "evals" also starts at 1. When "rag" comes a second time, its number goes up to 2.
2. **Grouping:** the value is a list. `doc1` belongs to "hr", so a list with `doc1` is created. `doc2` belongs to "it" and gets its own list. `doc3` belongs to "hr" again and is added to the list that's already there.

In both cases, there's one special moment: the first time a key appears, there's nothing there yet. For this, you use `counts.get(word, 0)` when counting, and `groups.setdefault(key, [])` or a `defaultdict` when grouping.

## 5. Merging

```python
defaults = {"model": "small", "temperature": 0.2}
chosen = {"temperature": 0.9}
print(defaults | chosen)     # {'model': 'small', 'temperature': 0.9}
```

If a key appears in both, the **right** one wins. So the defaults are on the left, and what the user chose is on the right.

And one more fact: dicts keep the order in which you added the keys.

## 6. Tuples: values that belong together and don't change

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

## 7. Sets: every element only once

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

```text
a = {1, 2, 3}     b = {3, 4}

          a              b
      +--------+-----+-------+
      |  1  2  |  3  |   4   |
      +--------+-----+-------+

a & b  =  {3}             in both
a | b  =  {1, 2, 3, 4}    in at least one
a - b  =  {1, 2}          only in a
a ^ b  =  {1, 2, 4}       in exactly one
```

**How to read this diagram**

The box shows two sets that overlap. `a` covers the left and the middle part, and `b` covers the middle and the right part. The 3 lies in the middle because it's in both.

1. **`a & b`** is only the middle: what both have. Here `{3}`.
2. **`a | b`** is everything together. The 3 appears only once, because a set has no duplicates.
3. **`a - b`** is the left part: what's in `a` but not in `b`. The order matters here, because `b - a` would be `{4}`.
4. **`a ^ b`** is everything except the middle: what's in exactly one of them.

You need this when testing a search. If `a` is the set of documents that should be found, and `b` the set that was found, then `a - b` shows at once which ones are missing.

## 8. Which one do I use?

```mermaid
flowchart TD
    Q{"What do you need?"} -->|"look things up by name"| D["dict"]
    Q -->|"no duplicates, or a quick<br/>'is it in there?'"| S["set"]
    Q -->|"an order, and it changes"| L["list"]
    Q -->|"a small fixed group"| T["tuple"]
```

**How to read this diagram**

Start at the diamond with the question "What do you need?" and take the arrow that describes your situation.

1. **You look something up by its name:** a dict. Example: the price for a model name.
2. **You only want to know whether something is in there, or you want no duplicates:** a set. Example: the IDs of documents that you've already processed.
3. **The order matters, and elements are added or removed:** a list. Example: the messages of a chat.
4. **A small fixed group that belongs together and doesn't change:** a tuple. Example: a document ID with its score, `("doc_12", 0.87)`.

If two of them fit, ask what you'll do with it most often. If you look things up a thousand times, a dict or a set is worth it, even if a list would also work.

| | list | tuple | dict | set |
|---|---|---|---|---|
| Written as | `[1, 2]` | `(1, 2)` | `{"a": 1}` | `{1, 2}` |
| Has an order | yes | yes | yes, as added | no |
| Can be changed | yes | no | yes | yes |
| Duplicates | yes | yes | not for keys | no |
| Is `x in ...` fast? | no | no | yes (keys) | yes |

## 9. Going through a dict

```python
prices = {"small": 0.5, "large": 3.0}

for name in prices:
    print(name)                       # small, then large

for name, price in prices.items():
    print(f"{name}: ${price}")        # small: $0.5, then large: $3.0

print(list(prices.keys()))            # ['small', 'large']
print(list(prices.values()))          # [0.5, 3.0]
print(max(prices, key=prices.get))    # large
```

A plain loop gives you the **keys**. With `.items()`, you get key and value together, and that's what you need most of the time. The last line finds the key with the largest value: `key=prices.get` tells `max` to compare by price instead of by name.

The order is the one in which you added the keys. You can rely on that.

## Worked example: how good is the model in each topic?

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
- `topic` is the same dict that's stored in `stats`, not a copy. That's why `topic["total"] += 1` changes the number in `stats`. These are two names for one object, as in [03: Lists and copies](03_lists_and_copies.md), this time as an advantage.
- The numbers tell you **that** something is wrong. Only the list of wrong answers shows you **what**.
- `!r` in an f-string shows the text with quotes. This makes spaces visible.

## How an AI Engineer uses this

One small task needs all four containers: the results of a search come from two indexes, some documents appear twice, and you want each document once, with its best score.

```python
hits = [                                    # a list of tuples: order and pairs
    ("hr.pdf", 0.81),
    ("it.pdf", 0.77),
    ("hr.pdf", 0.92),
]

best = {}                                   # a dict: find the score by name
for source, score in hits:
    if score > best.get(source, 0):
        best[source] = score

allowed = {"hr.pdf", "faq.pdf"}             # a set: fast check of permissions
visible = {source: score for source, score in best.items() if source in allowed}

print(best)       # {'hr.pdf': 0.92, 'it.pdf': 0.77}
print(visible)    # {'hr.pdf': 0.92}
```

The set in the third step is a security feature. The user only sees documents that they're allowed to read, and the check happens **before** the text goes into the prompt. What the model has never seen, it can't give away.

## Common mistakes

- `{}` for an empty set.
- Dividing by the length of a list that might be empty.
- Reading a nested value with `answer["a"]["b"]` when the outer key can be missing. Use `.get("a", {}).get("b")`.
- Changing the size of a dict while looping over it. Loop over `list(d)` instead.
- Forgetting the comma in a tuple with one element. `("a")` is just text, `("a",)` is a tuple.
- Counting the correct answers by starting with the total and subtracting. It works, but counting up from 0 is easier to read.

## Interview questions with answers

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

**Why:** each element is looked at once, so O(n). Calling `list.count()` for every element would be O(n^2).

**Follow-up:** And if there's a tie? **Answer:** `most_common` keeps the order in which they first appeared. If all of them are wanted, I take the highest number and collect all the elements that have it.

## Quick revision

| | Ordered? | Changeable? | Duplicates? | Find with |
|---|---|---|---|---|
| `list` | yes | yes | yes | position |
| `tuple` | yes | no | yes | position |
| `dict` | yes, in the order added | yes | keys only once | key |
| `set` | no | yes | no | `in` |

`d[key]` for keys that must exist, `d.get(key, default)` for keys that may be missing.

## Quick self-check

1. `config = {"model": "small"}`. What do `config["top_p"]` and `config.get("top_p", 1.0)` do?
2. How do you make an empty set?
3. How do you loop over keys and values at the same time?
4. Why is `x in my_set` faster than `x in my_list` with a million elements?

<details>
<summary>Answers</summary>

1. The first raises a `KeyError`. The second returns `1.0` and leaves the dict as it is.
2. `set()`. `{}` is an empty dict.
3. `for key, value in d.items():`
4. The set calculates the place from the hash. The list has to compare one element after the other.

</details>

## Resources

- [Dictionaries](https://docs.python.org/3/tutorial/datastructures.html#dictionaries): the official tutorial, with tuples and sets on the same page
- [Mapping types: dict](https://docs.python.org/3/builtins/stdtypes.html#typesmapping): all the methods
- [Set types](https://docs.python.org/3/builtins/stdtypes.html#set-types-set-frozenset): union, intersection and difference

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Fundamentals.

**Previous:** [4: Conditions and loops](04_conditions_and_loops.md) · **Next:** [6: Functions and arguments](../topic_02_functions_and_modules/06_functions_and_arguments.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2001_python_basics/topic_01_fundamentals/05_dicts_tuples_sets.md)*
