# 9: Comprehensions

**[Topic 3: Data and errors](../README.md#topic-3-data-and-errors)** · **Sub-topic 9 of 19** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [8: Modules and packages](../topic_02_functions_and_modules/08_modules_and_packages.md) · **Next:** [10: Exceptions](10_exceptions.md)

---

## Overview

A comprehension builds a new list, dict or set from existing data in one readable line. It's the most common piece of "typical Python", and you'll find it in every AI project.

**After this sub-topic you can**

- turn a loop with `append` into a comprehension, and the other way round
- filter, and choose between two values, without mixing up the positions
- build dicts and sets
- say when a normal loop is the better choice

**Why an AI Engineer needs it:** between two steps of an AI application, there's almost always a small transformation. Take the text out of every search result. Remove the empty passages. Build one message per question. Each of these is one comprehension.

## Warm-up quiz (answer before reading on)

1. What does a function return if it has no `return` statement?
2. `config = {"model": "gpt-4o-mini"}`. What happens with `config["top_p"]`? And with `config.get("top_p", 1.0)`? Does either one change the dict?
3. Why is `def add(item, items=[])` a bug, and how do you fix it?

<details>
<summary>Answers</summary>

1. `None`.
2. `config["top_p"]` raises a `KeyError`. `config.get("top_p", 1.0)` returns `1.0`. Neither of them changes the dict.
3. The list is created only once, so all calls share it. Use `items=None` and create the list inside the function.

</details>

## The big picture

So far, your data was written directly in the program, and everything went well. In reality, data comes from files and services, and things go wrong all the time: a file is missing, a line is broken, a model answers with half a JSON object. This topic makes your programs ready for that.

```mermaid
flowchart LR
    F["questions.jsonl<br/>(sub-topics 11 and 12)"] --> R["read line by line"]
    R --> T{"Is the line<br/>valid? (sub-topic 10)"}
    T -->|"no"| L["note the error,<br/>go on with the next"]
    T -->|"yes"| C["clean and filter<br/>(sub-topic 09)"]
    C --> S["report.json<br/>(sub-topic 12)"]
    L --> S
```

**How to read this diagram**

This is a small program that reads test questions from a file and writes a report. Go through it from left to right.

1. **`questions.jsonl`** contains one question per line. How to read such a file is in [11: Files and paths](11_files_and_paths.md) and [12: JSON and JSONL](12_json_and_jsonl.md).
2. **The program reads line by line**, so even a very large file fits in memory.
3. **The diamond asks whether the line is valid.** One broken line shouldn't stop the whole program. That's a task for `try` and `except`, see [10: Exceptions](10_exceptions.md).
4. **If not (upper way),** it notes the error and goes on with the next line.
5. **If yes (lower way),** the data is cleaned and filtered. This is where comprehensions come in, the subject of this sub-topic.
6. **Both ways end in `report.json`:** the good results and also the errors.

You'll build exactly this pipeline in the worked example of [12: JSON and JSONL](12_json_and_jsonl.md). Most programs for preparing data for a RAG system or for an evaluation have the same shape.

## 1. The problem comprehensions solve

You've already written this pattern many times: start with an empty list, loop, add things to it.

```python
scores = [0.72, 0.88, 0.65, 0.91]

percentages = []                 # 1. empty list
for s in scores:                 # 2. loop
    percentages.append(s * 100)  # 3. add the transformed item

print(percentages)   # [72.0, 88.0, 65.0, 91.0]
```

That's 3 lines to say one simple thing: "give me every score times 100".
A **list comprehension** says it in one line:

```python
percentages = [s * 100 for s in scores]
```

Same result. Nothing new is happening underneath; it's just a shorter way to write that exact loop.

## 2. How to read one

Read it left to right as a sentence:

```python
[s * 100   for s in scores]
#  ↑            ↑
#  what to     where the items
#  put in the  come from
#  new list
```

"Make a list of `s * 100`, for each `s` in `scores`."

A trick for writing one: write the normal loop first, then move the `append(...)` part to the front.

```python
for s in scores:
    result.append(s * 100)
#                 ^^^^^^^  this moves to the front

[s * 100 for s in scores]
```

**The three parts of a comprehension: what comes out, the loop, and the filter:**

```text
[  hit["text"]      for hit in hits      if hit["score"] > 0.7  ]
   -----------      ---------------      ---------------------
        |                  |                       |
  what comes out       the loop           the filter (optional)

Read it as: for each hit in hits, if the score is above 0.7, take its text.
```

**How to read this diagram**

The upper line is the code. Under each part is a line that says what this part does.

Your eyes start on the left, but it's easier to begin in the middle:

1. **The loop, `for hit in hits`:** go through all the search results, one after the other. Each one is called `hit` for a moment.
2. **The filter, `if hit["score"] > 0.7`:** keep only the ones with a score above 0.7. This part can be left out.
3. **What comes out, `hit["text"]`:** take only the text from each remaining result. These texts form the new list.

With three hits that have the scores 0.9, 0.5 and 0.8, you get a list with two texts. The one with 0.5 is gone.

## 3. Filtering: keep only some items

Add `if condition` at the end to keep only items where the condition is True.

```python
scores = [0.72, 0.88, 0.65, 0.91]

high = [s for s in scores if s > 0.75]
print(high)   # [0.88, 0.91]
```

The loop version, so you can see they're the same:

```python
high = []
for s in scores:
    if s > 0.75:
        high.append(s)
```

**Counting with a comprehension** (this is what part 4 of [exercise 4 in Topic 1](../topic_01_fundamentals/exercises/tasks.md) needed):
```python
count = len([s for s in scores if s > 0.75])   # 2
```

## 4. Transform and filter together

```python
words = ["RAG", "  agents ", "", "LLM", "   "]

clean = [w.strip().lower() for w in words if w.strip()]
print(clean)   # ['rag', 'agents', 'llm']
```
Read it: "for each `w` in `words`, **if** `w.strip()` is not empty, put `w.strip().lower()` in the list."
Remember, an empty string is falsy, so `if w.strip()` drops blanks.

## 5. if/else inside a comprehension (different position!)

This catches everyone at first. There are two different "ifs":

| You want to... | Where the `if` goes | Example |
|---|---|---|
| **drop** some items | at the **end** | `[x for x in nums if x > 0]` |
| **change** items, keeping all of them | at the **front**, with `else` | `[x if x > 0 else 0 for x in nums]` |

```python
nums = [5, -2, 8, -1]

[x for x in nums if x > 0]          # [5, 8]          2 items dropped
[x if x > 0 else 0 for x in nums]   # [5, 0, 8, 0]    all 4 kept, some changed

labels = ["pass" if s >= 0.75 else "fail" for s in [0.9, 0.6, 0.8]]
# ['pass', 'fail', 'pass']
```

```text
Filter: the if stands at the END, elements can disappear
[ x            for x in nums   if x > 0 ]
  what goes in      from where     only these

Choose: if/else stands at the BEGINNING, the number of elements stays the same
[ x if x > 0 else 0   for x in nums ]
  one of the two        from where
```

**How to read this diagram**

There are two examples here that look nearly the same. What matters is **where** the `if` stands.

1. **Filter, `if` at the end:** `[x for x in nums if x > 0]`. Each number is tested. If the answer is no, it's left out completely. From `[3, -1, 5]` you get `[3, 5]`, so the list gets shorter.
2. **Choose, `if` and `else` at the beginning:** `[x if x > 0 else 0 for x in nums]`. No number is left out. For each one, Python only decides which value goes in. From `[3, -1, 5]` you get `[3, 0, 5]`, so the list stays the same length.

**A way to remember it:** an `else` always needs a value for the other case, so it belongs at the front, where the values are. An `if` alone is a doorkeeper and stands at the end.

## 6. Dict comprehensions

Same idea, but with curly braces and `key: value`.

```python
words = ["rag", "embedding", "llm"]

lengths = {w: len(w) for w in words}
print(lengths)   # {'rag': 3, 'embedding': 9, 'llm': 3}
```

Very common: transform or filter an existing dict with `.items()`.

```python
prices = {"gpt-4o-mini": 0.15, "big-model": 5.00, "small-model": 0.10}

cheap = {name: p for name, p in prices.items() if p < 1}
# {'gpt-4o-mini': 0.15, 'small-model': 0.1}

in_rupees = {name: round(p * 85, 2) for name, p in prices.items()}
# {'gpt-4o-mini': 12.75, 'big-model': 425.0, 'small-model': 8.5}
```

## 7. Set comprehensions

Curly braces with just a value (no colon) give a set, so duplicates disappear.

```python
chunks = [
    {"source": "hr.pdf", "text": "..."},
    {"source": "it.pdf", "text": "..."},
    {"source": "hr.pdf", "text": "..."},
]
sources = {c["source"] for c in chunks}
print(sources)   # {'hr.pdf', 'it.pdf'}  (order may differ, sets have no order)
```

## 8. Generator expressions (just recognise them for now)

Round brackets instead of square ones give a **generator**: it produces items one at a time instead of building the whole list in memory.

```python
total = sum(len(w) for w in words)   # no [] needed inside a function call
```
For a few items it makes no difference. For millions of rows it saves a lot of memory. Generators are covered properly in [Iterators and generators](../../03_professional_python/topic_01_advanced_python/01_iterators_and_generators.md).

```mermaid
flowchart LR
    subgraph L["[...] list"]
        A["calculate all 1,000,000"] --> B["keep all of them in memory"] --> C["then use them"]
    end
    subgraph G["(...) generator"]
        D["calculate one"] --> E["use it, forget it"] --> D
    end
```

**How to read this diagram**

The upper box is a normal list, and the lower one is a generator. Both do the same calculation for a million elements.

1. **The list, with square brackets:** first, all 1,000,000 results are calculated. Then all of them are kept in memory at the same time. Only after that can you use the first one.
2. **The generator, with round brackets:** it calculates one result, you use it, and it's forgotten. Then comes the next one. That's the loop with the two arrows. There's never more than one in memory.

If you only need the sum of all token counts, the generator is enough: `sum(count_tokens(t) for t in texts)`. If you want to go through the results twice or need `results[5]`, take the list. A generator can be used only once.

## 9. Nested loops in a comprehension

```python
models = ["small", "large"]
temps = [0.0, 0.7]

runs = [(m, t) for m in models for t in temps]
# [('small', 0.0), ('small', 0.7), ('large', 0.0), ('large', 0.7)]
```
The `for`s are in the same order as normal nested loops (outer first).

Flattening a list of lists:
```python
batches = [["c1", "c2"], ["c3"], ["c4", "c5"]]
all_chunks = [c for batch in batches for c in batch]
# ['c1', 'c2', 'c3', 'c4', 'c5']
```

**Read the `for`s from left to right, exactly like normal loops from top to bottom:**

```text
[ c   for batch in batches   for c in batch ]
  3            1                    2

for batch in batches:              1   outer loop
    for c in batch:                2   inner loop
        all_chunks.append(c)       3   what goes into the list
```

**How to read this diagram**

The upper part is the short form, and the lower part is the same thing as normal loops. The numbers 1, 2 and 3 connect the parts that belong together.

1. **Number 1, `for batch in batches`:** the outer loop. It takes one packet after the other.
2. **Number 2, `for c in batch`:** the inner loop. It goes through the texts in this packet.
3. **Number 3, `c`:** what goes into the new list. In the short form, it's right at the front. In the long form, it's at the very end, in `append(c)`.

So the two loops are in the **same order** in both forms, first the outer one and then the inner one. Only the result moves to the front. If you're unsure, write the long form first and then copy the two `for` lines in the same order.

## 10. When NOT to use a comprehension

- If it no longer fits on one readable line, use a normal loop.
- If you need `print`, multiple steps, or `try/except` per item, use a normal loop.
- Never use a comprehension just for side effects: `[print(x) for x in items]` builds a useless list of `None`s. Write a `for` loop.

**Rule of thumb:** comprehensions are for **building a new collection** from an existing one. That's it.

## 11. Where this shows up in AI work

```python
# Strip and drop empty chunks before embedding
clean_chunks = [c.strip() for c in raw_chunks if c.strip()]

# Pull the text out of retrieved results
texts = [hit["text"] for hit in search_results]

# Keep only confident results
good = [hit for hit in search_results if hit["score"] >= 0.8]

# Build chat messages from a list of questions
messages = [{"role": "user", "content": q} for q in questions]

# Map document id -> metadata for quick lookup
by_id = {doc["id"]: doc for doc in documents}
```

## How an AI Engineer uses this

Here's the complete way from the raw search results to the context of a prompt. Every step is one line, and each has a name that says what it contains.

```python
search_results = [
    {"source": "hr.pdf", "text": "  Employees get 24 days of leave. ", "score": 0.91},
    {"source": "it.pdf", "text": "   ", "score": 0.85},
    {"source": "old.pdf", "text": "Leave was 20 days in 2019.", "score": 0.42},
]

good = [hit for hit in search_results if hit["score"] >= 0.7 and hit["text"].strip()]
context = "\n".join(f"[{n}] {hit['text'].strip()}" for n, hit in enumerate(good, start=1))
sources = sorted({hit["source"] for hit in good})

print(context)      # [1] Employees get 24 days of leave.
print(sources)      # ['hr.pdf']
```

The numbers in square brackets allow the model to name its source in the answer, such as "24 days [1]". Your program can then show the right document as a link.

## Common mistakes

- Putting the `if` in the wrong place in a comprehension. A filter goes at the end, a choice with `else` goes at the front.
- Writing a comprehension so long nobody can read it. Use a loop.
- Using a comprehension only to call something, such as `[save(x) for x in items]`. That's a `for` loop.
- Wondering about an empty result when the filter removes everything. Check for the empty list before you go on.

## Interview questions with answers

**Question 1: When do you use a comprehension, and when a loop?**

**Answer:** A comprehension when I build a new collection from an existing one and it fits on one readable line. A loop when there are several steps, error handling, or something else happens, such as saving or printing.

**Why it matters:** The question tests whether you value readability. Pressing everything into one line isn't a sign of experience.

**Real example:** `[hit["text"] for hit in hits]` is clearer than three lines with `append`. But calling an API for every element needs `try/except` and logging, so that's a loop.

**Follow-up:** Is a comprehension faster? **Answer:** A little, because `append` doesn't have to be looked up in each round. It's rarely the reason to choose it.

---

**Question 2: What's the difference between `[x for x in items if x > 0]` and `[x if x > 0 else 0 for x in items]`?**

**Answer:** The first one filters, so the result can be shorter. The second one replaces values, so the result has the same length.

**Why it matters:** Mixing them up shifts positions. If two lists are supposed to belong together, the pairs are then wrong.

**Real example:** Predictions and expected answers are compared with `zip`. If empty predictions are filtered out of one list only, every pair after that is wrong, and the accuracy is meaningless.

**Follow-up:** Can you use both together? **Answer:** Yes: `[x if x < 100 else 100 for x in items if x > 0]`. The filter runs first.

### More questions, short answers

1. **List comprehension vs a for loop?** Same result; a comprehension is a shorter way to build a new list. Use a loop when the logic is complex or has side effects.
2. **List comprehension vs generator expression?** `[]` builds the whole list in memory; `()` produces items one at a time, using little memory.

## Quick revision

| Code | Result |
|---|---|
| `[f(x) for x in xs]` | A list with every element transformed |
| `[x for x in xs if ok(x)]` | Only some elements |
| `[a if ok(x) else b for x in xs]` | Every element, with one of two values |
| `{k: v for k, v in pairs}` | A dict |
| `{x for x in xs}` | A set, without duplicates |
| `sum(x for x in xs)` | One value at a time, without building a list |

## Quick self-check

1. Rewrite as a comprehension: `out = []` / `for w in words:` / `if len(w) > 3:` / `out.append(w.upper())`
2. What's the output of `[x if x % 2 == 0 else -x for x in [1, 2, 3]]`?
3. What does `{c["source"] for c in chunks}` produce, a list, dict or set?

<details>
<summary>Answers</summary>

1. `out = [w.upper() for w in words if len(w) > 3]`
2. `[-1, 2, -3]`
3. A set (curly braces, no colon).

</details>

## Resources

- [List comprehensions](https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions): the official tutorial, with nested ones
- [Dictionaries: dict comprehensions](https://docs.python.org/3/tutorial/datastructures.html#dictionaries): at the end of the section
- [Functional programming HOWTO](https://docs.python.org/3/howto/functional.html#generator-expressions-and-list-comprehensions): how lists and generators differ

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Data and errors.

**Previous:** [8: Modules and packages](../topic_02_functions_and_modules/08_modules_and_packages.md) · **Next:** [10: Exceptions](10_exceptions.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2001_python_basics/topic_03_data_and_errors/09_comprehensions.md)*
