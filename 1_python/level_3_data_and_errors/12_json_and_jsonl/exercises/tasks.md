# Exercises for Topic 12: JSON and JSONL

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Parsing LLM JSON replies | [`ex1.py`](ex1.py) | solved and reviewed |
| Exercise 2 | There and back | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | A dataset for fine-tuning | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Check a reply against rules | [`ex4.py`](ex4.py) | to do |
| Bonus | Eval pipeline with JSONL | [`bonus.py`](bonus.py) | solved and reviewed |

---

## Exercise 1: Parsing LLM JSON replies

**File:** [`ex1.py`](ex1.py)

Read the replies of a model, some of which are broken, and save a summary as a JSON file.

The file contains the finished solution with comments. Cover it, write your own version from memory, and then compare.

---

## Exercise 2: There and back

**File:** [`ex2.py`](ex2.py)

1. Save the experiment below as experiment.json, with an indent of 2.
2. It contains a date and a set, which JSON can't store. Convert them with a function for default=.
3. Load the file again and turn both values back into a date and a set.
4. Show with == that the result is the same as the original.

**Hints**

- date.isoformat() and date.fromisoformat(text) belong together.
- The converter raises a TypeError for everything it doesn't know.

**You're done when**

- The comparison prints True.

---

## Exercise 3: A dataset for fine-tuning

**File:** [`ex3.py`](ex3.py)

1. Turn each pair into the form {"messages": [{"role": "user", ...}, {"role": "assistant", ...}]}.
2. Write them to train.jsonl, one object per line. Hindi characters must be readable in the file.
3. Skip pairs with an empty question or answer, and count them.
4. Read the file again, check that every line has exactly two messages, and print the number of lines.

**Hints**

- json.dumps(row, ensure_ascii=False) + "\n"
- Open the file with encoding="utf-8" both times.

**You're done when**

- The file has 3 lines, and 1 pair was skipped.

---

## Exercise 4: Check a reply against rules

**File:** [`ex4.py`](ex4.py)

1. Write check(reply_text) -> list of problems. An empty list means that everything is fine.
2. Rules: valid JSON, an object, category is one of the allowed ones, confidence is a number between 0 and 1.
3. Report all the problems of a reply, not only the first one.
4. Go through the replies and print the problems for each, with its number.

**Hints**

- If the JSON is broken, nothing else can be checked. Return early.
- data.get("confidence") can be None or a text. Check the type before you compare.

**You're done when**

- Only the first reply has no problems, and nothing crashes.

---

## Bonus: Eval pipeline with JSONL

**File:** [`bonus.py`](bonus.py)

Read a dataset as JSONL, score the answers, survive broken lines, and write a report.

The file contains the finished solution with comments. Cover it, write your own version from memory, and then compare.
