# 12: JSON and JSONL

**[Topic 3: Data and errors](../README.md#topic-3-data-and-errors)** · **Sub-topic 12 of 19** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [11: Files and paths](11_files_and_paths.md) · **Next:** [13: Classes and objects](../topic_04_oop/13_classes_and_objects.md)

---

## Overview

**JSON** is text in a fixed form that every programming language can read. Almost every service on the internet sends and receives it. **JSONL** has one JSON object per line and is the usual format for datasets in AI.

**After this sub-topic you can**

- convert between JSON and Python objects in both directions
- explain when `load` and `dump` are used, and when `loads` and `dumps`
- deal with broken JSON from a model
- read and write datasets as JSONL

**Why an AI Engineer needs it:** the request to a model is JSON, the answer is JSON, and the arguments of a tool call are JSON. Datasets for evaluation and fine-tuning are JSONL. There's hardly a day on which you don't use this sub-topic.

```mermaid
flowchart LR
    P["Python object<br/>dict, list, str, int"] -->|"json.dumps"| S["JSON as text<br/>in memory"]
    S -->|"json.loads"| P
    P -->|"json.dump"| F["JSON file"]
    F -->|"json.load"| P
```

**How to read this diagram**

In the middle is your Python object, for example a dict. There are two ways to turn it into JSON, and each one has a way back.

1. **`json.dumps`** makes a text out of it that you have in memory. You need this for an API, for example.
2. **`json.loads`** goes the other way, from a text to a Python object.
3. **`json.dump`** writes it straight into an open file.
4. **`json.load`** reads it from an open file.

The `s` at the end stands for **string**. With `s`, you work with text in memory. Without it, with a file.

`dump` always leads away from Python, and `load` always leads back to it. With these two rules, you never have to look it up again.

## 1. What is JSON?

JSON (JavaScript Object Notation) is a **text format** for structured data. It looks almost exactly like Python dicts and lists:

```json
{
  "model": "gpt-4o-mini",
  "temperature": 0.2,
  "stream": false,
  "stop": null,
  "messages": [
    {"role": "user", "content": "What is RAG?"}
  ]
}
```
It's the language APIs speak. Every LLM API request you send and every response you get back is JSON. Config files, datasets and structured LLM outputs are JSON too.

## 2. JSON vs Python: the small differences

| JSON | Python |
|---|---|
| `{"a": 1}` object | `dict` |
| `[1, 2]` array | `list` |
| `"text"` (double quotes only!) | `str` |
| `1`, `2.5` | `int`, `float` |
| `true` / `false` | `True` / `False` |
| `null` | `None` |

Watch out:
- JSON needs **double quotes**. `{'a': 1}` is valid Python but **invalid JSON**.
- JSON has no trailing commas: `[1, 2,]` is invalid.
- JSON keys are always strings.

## 3. The four functions you need

```python
import json
```

| Function | Direction | Works with |
|---|---|---|
| `json.dumps(obj)` | Python to JSON **string** | strings ("dump **s**tring") |
| `json.loads(text)` | JSON string to Python | strings ("load **s**tring") |
| `json.dump(obj, f)` | Python to JSON **file** | open files |
| `json.load(f)` | JSON file to Python | open files |

Memory trick: the **s** stands for **string**.

```mermaid
flowchart LR
    P["Python object<br/>dict, list"] -->|"dumps"| S["text (string)<br/>for an API"]
    S -->|"loads"| P
    P -->|"dump"| F["file"]
    F -->|"load"| P
```

**How to read this diagram**

Here are the same four functions on two levels. The upper pair works with a text, and the lower pair with a file.

1. **To the right (dumps and dump):** from Python to JSON. `True` becomes `true`, and `None` becomes `null`.
2. **To the left (loads and load):** from JSON to Python. Everything is turned back.

A typical situation at work: a model returns its answer as JSON text. You have a string in memory, so you need the one with the `s`: `json.loads(answer)`. If you use `json.load(answer)` by mistake, you get the error "'str' object has no attribute 'read'". Now you know what it means: the function expected a file and got a text.

## 4. Strings: dumps and loads

```python
import json

request = {"model": "gpt-4o-mini", "temperature": 0.2, "stream": False, "stop": None}

text = json.dumps(request)
print(text)          # {"model": "gpt-4o-mini", "temperature": 0.2, "stream": false, "stop": null}
print(type(text))    # <class 'str'>   it's just text now

pretty = json.dumps(request, indent=2)   # human-readable, one key per line
print(pretty)

back = json.loads(text)
print(back["model"])   # gpt-4o-mini
print(type(back))      # <class 'dict'>
```
Notice `False` became `false` and `None` became `null`, and back again on the way in.

## 5. Files: dump and load

```python
import json

results = {"accuracy": 0.6, "correct": 3, "total": 5, "failures": ["What is 2 + 2?"]}

# Save
with open("report.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

# Load
with open("report.json", encoding="utf-8") as f:
    loaded = json.load(f)

print(loaded["accuracy"])   # 0.6
```
- `indent=2` makes the file readable.
- `ensure_ascii=False` keeps characters like ₹ or Hindi text readable in the file instead of turning them into `\u20b9`.

## 6. When JSON is broken: JSONDecodeError

LLMs are asked to "reply in JSON" all the time, and sometimes they don't: they add extra text, use single quotes, or stop halfway.

```python
import json

llm_output = "Sure! Here is the JSON: {'answer': 'Paris'}"

try:
    data = json.loads(llm_output)
except json.JSONDecodeError as e:
    print(f"Model did not return valid JSON: {e}")
    data = None
```
**Never assume model output is valid JSON.** Always parse inside `try/except`, then check the keys you need are actually there:

```python
def parse_answer(text):
    """Parse an LLM reply like {"answer": ..., "confidence": ...}. Return dict or None."""
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict) or "answer" not in data:
        return None
    return data

parse_answer('{"answer": "Paris", "confidence": 0.9}')   # {'answer': 'Paris', 'confidence': 0.9}
parse_answer("Paris")                                     # None
parse_answer('{"confidence": 0.9}')                       # None (no answer key)
```
`isinstance(data, dict)` checks the type: valid JSON could also be a list or a number.

Later, Pydantic ([Pydantic](../../03_professional_python/topic_03_testing_and_design/09_pydantic.md)) does this validation for you, and LLM APIs offer "structured output" modes. But the idea is exactly this.

## 7. JSON Lines (.jsonl): one record per line

Eval datasets and fine-tuning data usually use **JSONL**: each line is its own complete JSON object.

```
{"question": "Capital of France?", "expected": "Paris"}
{"question": "2 + 2?", "expected": "4"}
```
Why? You can read huge files line by line, and append new records without rewriting the file.

```python
import json

rows = [
    {"question": "Capital of France?", "expected": "Paris"},
    {"question": "2 + 2?", "expected": "4"},
]

# Write: one json.dumps per line
with open("eval.jsonl", "w", encoding="utf-8") as f:
    for row in rows:
        f.write(json.dumps(row) + "\n")

# Read: one json.loads per line
with open("eval.jsonl", encoding="utf-8") as f:
    loaded = [json.loads(line) for line in f if line.strip()]

print(loaded[1]["expected"])   # 4
```

```text
data.json                         data.jsonl
[                                 {"q": "leave?", "ok": true}     <- one line, one record
  {"q": "leave?", "ok": true},    {"q": "salary?", "ok": false}
  {"q": "salary?", "ok": false}   {"q": "wifi?", "ok": true}      <- just add a line at the end
]
the whole file is one object      each line can be read by itself
one mistake, and all is lost      one bad line, the others still work
```

**How to read this diagram**

On the left is a normal JSON file, and on the right the same data as JSON Lines.

1. **On the left,** the whole file is one single list. It begins with `[` and ends with `]`, and there are commas between the records. To read the first question, your program has to load the whole file.
2. **On the right,** each line is complete by itself. There are no outer brackets and no commas at the end of the line. You can read one line, process it, and then take the next one.
3. **Adding something:** on the right, you just add a line at the end. On the left, you'd have to read everything, extend the list and write it all again.
4. **A mistake in the file:** on the left, a missing comma makes everything unreadable. On the right, only one line is lost.

That's why test questions, logs and training data for models nearly always come as `.jsonl`.

## 8. What JSON can't store

JSON only knows text, numbers, true and false, null, lists and objects. Everything else has to be converted first:

```python
import json
from datetime import date

report = {"day": date(2026, 3, 1), "sources": {"hr.pdf"}}
try:
    json.dumps(report)
except TypeError as error:
    print(error)          # Object of type date is not JSON serializable
```

You can say what to do in such cases with `default`. The function is called for every value that JSON doesn't know:

```python
def convert(value):
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, set):
        return sorted(value)
    raise TypeError(f"can't convert {type(value).__name__}")

print(json.dumps(report, default=convert))     # {"day": "2026-03-01", "sources": ["hr.pdf"]}
```

Two more things change silently on the way there and back. They cause errors that are hard to find:

```python
original = {1: "one", "pair": (3, 4)}
back = json.loads(json.dumps(original))
print(back)                                    # {'1': 'one', 'pair': [3, 4]}
```

The key `1` became the text `"1"`, because keys in JSON are always text. And the tuple became a list.

For Hindi and other languages, `ensure_ascii=False` is useful. Without it, the characters are written as codes, which works but can't be read by people:

```python
print(json.dumps({"q": "नमस्ते"}, ensure_ascii=False))      # {"q": "नमस्ते"}
```

## Worked example: a mini eval pipeline using everything

Read the dataset from a file, score it with comprehensions, survive bad data, save a JSON report.

```python
import json
from pathlib import Path

DATA = Path("eval_data.jsonl")
REPORT = Path("eval_report.json")

# 1. Create a small dataset file (normally it already exists)
rows = [
    {"question": "Capital of France?", "expected": "Paris", "predicted": " paris"},
    {"question": "2 + 2?", "expected": "4", "predicted": "five"},
    {"question": "Largest planet?", "expected": "Jupiter", "predicted": "Jupiter"},
]
with open(DATA, "w", encoding="utf-8") as f:
    for row in rows:
        f.write(json.dumps(row) + "\n")
    f.write("this line is broken\n")          # a bad line, on purpose

def load_jsonl(path):
    """Load a JSONL file, skipping lines that aren't valid JSON."""
    records, bad_lines = [], 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                bad_lines += 1
    return records, bad_lines

def normalize(text):
    return text.strip().lower()

# 2. Load and score
records, bad_lines = load_jsonl(DATA)
results = [normalize(r["predicted"]) == normalize(r["expected"]) for r in records]
correct = sum(results)                          # True counts as 1, False as 0
accuracy = correct / len(records) if records else 0.0
failures = [r["question"] for r, ok in zip(records, results) if not ok]

# 3. Save the report
report = {
    "total": len(records),
    "correct": correct,
    "accuracy": round(accuracy, 4),
    "failures": failures,
    "skipped_bad_lines": bad_lines,
}
with open(REPORT, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)

print(json.dumps(report, indent=2))
```
Output:
```json
{
  "total": 3,
  "correct": 2,
  "accuracy": 0.6667,
  "failures": [
    "2 + 2?"
  ],
  "skipped_bad_lines": 1
}
```
Things to notice: `sum()` on a list of booleans counts the `True`s; `zip` pairs each record with its result; one broken line didn't crash the run; the report is saved as JSON so a dashboard (or you, next week) can read it.

## How an AI Engineer uses this

Models like to put their JSON in a code block, or write a sentence in front of it. This small function gets the object out in most cases, and says clearly when it can't:

```python
def parse_reply(text: str) -> dict | None:
    """Get the JSON object out of a model's reply. None if there isn't a valid one."""
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        return None
    try:
        return json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return None

print(parse_reply('Sure! {"topic": "leave", "days": 24} Hope that helps.'))
# {'topic': 'leave', 'days': 24}
print(parse_reply("I'm not sure."))          # None
print(parse_reply('{"topic": "leave",'))     # None
```

It's better if the text can't come out wrong in the first place. Many model providers offer **structured output**: you describe the fields, and the provider makes sure that valid JSON comes back. You'll combine this with Pydantic in [Pydantic](../../03_professional_python/topic_03_testing_and_design/09_pydantic.md). Even then, check the content, because valid JSON can still contain a wrong number.

## Common mistakes

- Mixing up `json.load` (file) and `json.loads` (string).
- Trusting LLM output to be valid JSON.
- Putting dates or sets into JSON without converting them.
- Being surprised that number keys come back as text.
- Building JSON with f-strings. A quotation mark in the text breaks it. Always use `json.dumps`.

## Interview questions with answers

**Question 1: A 20 GB JSONL file has to be processed. How do you read it?**

**Answer:** Line by line, with `for line in file`. Only one line is in memory at a time. `file.read()` or `json.load` would load everything at once.

**Why it matters:** A server often has less memory than the file needs. The program then slows down or is stopped by the operating system.

**Follow-up:** Why JSONL and not one large JSON file?

**Answer:** In JSONL, every line is complete in itself. I can read it piece by piece, append to it, and a broken line only affects itself. A normal JSON file has to be read to the end before it's valid.

---

**Question 2: What's the difference between JSON and JSONL, and when do you use which?**

**Answer:** A JSON file is one single object or one list, and it has to be read completely. JSONL has one complete object in each line, so you can read it line by line and add something at the end without rewriting the file.

**Why it matters:** With large datasets, that decides whether the job fits into memory. And one broken line in JSONL costs you one record and not the whole file.

**Real example:** Results of an evaluation are written as JSONL while the job is running. If it stops after 8,000 of 10,000 questions, the 8,000 results are saved.

**Follow-up:** What would you use for settings? **Answer:** JSON or TOML. Settings are small, and people have to be able to read them.

---

**Question 3: A model is supposed to return JSON. What can go wrong, and how do you protect yourself?**

**Answer:** There can be text around it, it can be cut off because the token limit was reached, fields can be missing, or values can have the wrong type. I use structured output if it's available, parse in a `try` block, check the fields, and repeat with the error message a limited number of times.

**Why it matters:** `json.loads` working only proves that the syntax is right. It says nothing about the content.

**Real example:** A classifier returned `{"category": "Refunds"}`, but the program only knew `"refund"`. The JSON was valid, and the ticket still ended up nowhere. A check against the list of allowed values finds this.

**Follow-up:** How do you recognise an answer that was cut off? **Answer:** The finish reason in the API's answer says that the maximum length was reached. Then repeating doesn't help, but a higher limit does.

### More questions, short answers

1. **`json.load` vs `json.loads`?** File vs string.
2. **What's JSONL and why use it?** One JSON object per line; easy to stream and append, common for datasets.
3. **How do you handle an LLM that sometimes returns invalid JSON?** Parse inside try/except, validate the keys/types, and retry or fall back if it fails.

## Quick revision

| Function | From | To |
|---|---|---|
| `json.dumps(obj)` | Python object | text |
| `json.loads(text)` | text | Python object |
| `json.dump(obj, file)` | Python object | file |
| `json.load(file)` | file | Python object |

Python's `None`, `True` and `(1, 2)` become `null`, `true` and `[1, 2]` in JSON.

## Quick self-check

1. Which function turns a Python dict into a JSON string?
2. `json.loads("{'a': 1}")`. Does this work? Why?
3. What's the type of the key after `json.loads(json.dumps({1: "a"}))`?
4. Why shouldn't you build JSON with an f-string?

<details>
<summary>Answers</summary>

1. `json.dumps`.
2. No, it raises `JSONDecodeError`. JSON requires double quotes: `'{"a": 1}'`.
3. Text. Keys in JSON are always strings.
4. A quotation mark or a line break in the text makes it invalid. `json.dumps` takes care of that.

</details>

## Resources

- [json](https://docs.python.org/3/library/json.html): the module, with a table of how types are converted
- [Saving structured data with json](https://docs.python.org/3/tutorial/inputoutput.html#saving-structured-data-with-json): a short introduction in the official tutorial
- [json.org](https://www.json.org/json-en.html): the complete format on one page
- [JSON Lines](https://jsonlines.org/): the rules for JSONL

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Data and errors.

**Previous:** [11: Files and paths](11_files_and_paths.md) · **Next:** [13: Classes and objects](../topic_04_oop/13_classes_and_objects.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2001_python_basics/topic_03_data_and_errors/12_json_and_jsonl.md)*
