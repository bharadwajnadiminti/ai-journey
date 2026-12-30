# Exercises for Topic 3: Data and errors

[All topics](../../README.md)

**Sub-topics:** [9: Comprehensions](../09_comprehensions.md) · [10: Exceptions](../10_exceptions.md) · [11: Files and paths](../11_files_and_paths.md) · [12: JSON and JSONL](../12_json_and_jsonl.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

**Check yourself:** `python check.py 1` tests exercise 1 and tells you what's right and what isn't yet, without showing you the solution. `python check.py` tests everything that you've started. It finds your code by the names of the files and functions, so keep those.

| Exercise | Title | Sub-topics | File |
|---|---|---|---|
| Exercise 1 | Cleaning retrieved chunks | [9](../09_comprehensions.md) | [`ex1.py`](ex1.py) |
| Exercise 2 | Surviving bad data | [10](../10_exceptions.md) | [`ex2.py`](ex2.py) |
| Exercise 3 | Prompt library on disk | [11](../11_files_and_paths.md) | [`ex3.py`](ex3.py) |
| Exercise 4 | Parsing LLM JSON replies | [10](../10_exceptions.md), [12](../12_json_and_jsonl.md) | [`ex4.py`](ex4.py) |
| Bonus | Eval pipeline with JSONL | [9](../09_comprehensions.md), [10](../10_exceptions.md), [11](../11_files_and_paths.md), [12](../12_json_and_jsonl.md) | [`bonus.py`](bonus.py) |

---

## Exercise 1: Cleaning retrieved chunks

**File:** [`ex1.py`](ex1.py) · **Sub-topics:** [9](../09_comprehensions.md)

Clean, filter and label the results of a vector search, with one comprehension per task.

**The full task**

```text
Below is what a vector search might return. Use ONE comprehension per task
(no normal for loops in this exercise).

  1. texts:      a list of every chunk's text, stripped of spaces.
  2. non_empty:  the same, but drop chunks whose text is empty after stripping.
  3. confident:  the full chunk dicts whose score is >= 0.75.
  4. labels:     a list with "keep" or "drop" for EVERY chunk
                 ("keep" if score >= 0.75, else "drop").  <- if/else at the FRONT
  5. sources:    the set of unique source file names.
  6. score_by_id: a dict {id: score} for every chunk.
  7. total_chars: total number of characters across all non-empty texts
                  (hint: sum() with a generator expression).

Print each result with a label.

Hints:
  - Write the normal loop in your head first, then move the append part to the front.
  - Filtering `if` goes at the END. Choosing between two values (if/else) goes at the FRONT.
  - Sets use {value for ...}, dicts use {key: value for ...}.
```

**Expected result**

```text
texts       : ['Employees get 24 days of leave.', '', 'Notice period is 60 days.', 'Reimbursements take 7 days.', 'Use the VPN when remote.']
non_empty   : ['Employees get 24 days of leave.', 'Notice period is 60 days.', 'Reimbursements take 7 days.', 'Use the VPN when remote.']
confident   : ['c1', 'c3', 'c5']
labels      : ['keep', 'drop', 'keep', 'drop', 'keep']
sources     : {'finance.pdf', 'hr_policy.pdf', 'it_guide.pdf'}
score_by_id : {'c1': 0.91, 'c2': 0.4, 'c3': 0.78, 'c4': 0.66, 'c5': 0.83}
total_chars : 107
```

The order inside `sources` can differ, because a set has no fixed order.

**Solution:** [`ex1.py`](../solutions/ex1.py) with comments. Open it only when your own version works, or when you've been stuck for a long time.

---

## Exercise 2: Surviving bad data

**File:** [`ex2.py`](ex2.py) · **Sub-topics:** [10](../10_exceptions.md)

Convert a list of messy values, react to each kind of error in the right way, and calculate the sum of the good ones.

**The full task**

```text
Token counts arrived from a log file as strings, and some are broken.

Part A
  Write  to_int(value)  that returns int(value), or None if it can't be converted.
  Catch ONLY the exception int() raises for bad text (which one is it?).

Part B
  Loop over raw_counts. Keep the good numbers in a list called `valid`, and
  count how many were bad. Then print: valid list, bad count, total of valid.

Part C
  Write  safe_average(numbers)  that returns the average, or 0.0 for an empty
  list. Use try/except ZeroDivisionError (not an if) so you practise it.
  Test it on `valid` and on [].

Part D
  Write  check_tokens(n)  that raises ValueError("tokens must be positive")
  when n <= 0, otherwise returns n. Call it with 500 and with -3, catching the
  error for -3 and printing its message with  except ValueError as e:

Part E (assert)
  Add two asserts at the bottom that check to_int("42") == 42 and
  to_int("abc") is None. If they pass, print "all checks passed".

Hints:
  - int("abc") raises ValueError. int(None) raises TypeError (not needed here).
  - Keep the try block small: only the line that can fail.
```

**Expected result**

```text
Valid counts   : [1200, 850, 4000, 300, 2500]
Bad values     : 3
Total of valid : 8850
Average of valid : 1770.0
Average of []    : 0.0
check_tokens(500) -> 500
check_tokens(-3)  -> error: tokens must be positive
all checks passed
```

**Solution:** [`ex2.py`](../solutions/ex2.py) with comments. Open it only when your own version works, or when you've been stuck for a long time.

---

## Exercise 3: Prompt library on disk

**File:** [`ex3.py`](ex3.py) · **Sub-topics:** [11](../11_files_and_paths.md)

Save prompts to a text file, add one, load them again and print statistics.

**The full task**

```text
  1. Write the 4 prompts below to a file called "prompts.txt", one per line.
     Use  with open(..., "w", encoding="utf-8").
  2. Append one more prompt, "What is an AI agent?", using mode "a".
  3. Read the file back into a list, stripping each line and skipping blank lines.
     Print how many prompts there are and each one with its number.
  4. Print the longest prompt and its word count.
  5. Write  load_prompts(path)  that returns the list of prompts, or [] and a
     friendly message if the file doesn't exist. Test it with "missing.txt".

Bonus points: use pathlib.Path for the file paths, and build the path next to
this script with Path(__file__).parent so it works from any folder.

Hints:
  - write() doesn't add "\n" for you.
  - max(prompts, key=len) returns the longest string.
  - FileNotFoundError is the exception for a missing file.
```

**Expected result**

```text
Prompts in file: 4
1. What is RAG?
2. Explain embeddings to a data analyst
3. Why do we chunk documents before embedding them?
4. What is an AI agent?
Longest prompt : Why do we chunk documents before embedding them?
Word count     : 8
missing.txt not found, returning an empty list
Missing file   : []
```

**Solution:** [`ex3.py`](../solutions/ex3.py) with comments. Open it only when your own version works, or when you've been stuck for a long time.

---

## Exercise 4: Parsing LLM JSON replies

**File:** [`ex4.py`](ex4.py) · **Sub-topics:** [10](../10_exceptions.md), [12](../12_json_and_jsonl.md)

Read the replies of a model, some of which are broken, and save a summary as a JSON file.

**The full task**

```text
You asked a model to reply ONLY with JSON like {"answer": "...", "confidence": 0.9}.
These are the replies you got back. Some are broken.

  1. Write  parse_reply(text)  that returns a dict if:
       - the text is valid JSON, AND
       - it's a dict, AND
       - it has both "answer" and "confidence" keys.
     Otherwise return None.
  2. Loop over replies, collect the good dicts in `parsed` and count failures.
     For each failure print which reply number failed.
  3. Print the average confidence of the good replies (2 decimals).
  4. Save a summary dict to "parsed_replies.json" with indent=2:
       {"total": ..., "valid": ..., "invalid": ..., "answers": [list of answers]}
  5. Load the file back with json.load and print the "valid" count to prove it worked.

Hints:
  - json.loads(text) raises json.JSONDecodeError for invalid JSON.
  - isinstance(data, dict) checks it's a dict and not, say, a list.
  - "answer" in data checks a key exists.
```

**Expected result**

```text
Reply #2 failed: Sure! The answer is Paris.
Reply #3 failed: {'answer': 'Tokyo', 'confidence': 0.8}
Reply #5 failed: {"answer": "Jupiter"}
Reply #6 failed: ["Paris", 0.9]
Average confidence: 0.88
Valid replies read back from file: 3
```

**Solution:** [`ex4.py`](../solutions/ex4.py) with comments. Open it only when your own version works, or when you've been stuck for a long time.

---

## Bonus: Eval pipeline with JSONL

**File:** [`bonus.py`](bonus.py) · **Sub-topics:** [9](../09_comprehensions.md), [10](../10_exceptions.md), [11](../11_files_and_paths.md), [12](../12_json_and_jsonl.md)

Read a dataset as JSONL, score the answers, survive broken lines, and write a report.

**The full task**

```text
  1. Write `dataset` below to "eval_data.jsonl" (one JSON object per line).
     Then append ONE broken line, for example "not json at all".
  2. Write  load_jsonl(path)  that returns (records, bad_line_count),
     skipping blank lines and lines that aren't valid JSON.
  3. Score each record: correct if predicted matches expected ignoring case
     and spaces. Use comprehensions where they fit.
  4. Build a per-category report as a dict, for example:
       {"geo": {"correct": 1, "total": 2, "accuracy": 0.5}, "math": {...}}
  5. Save the full report to "eval_report.json":
       {"overall_accuracy": ..., "by_category": {...}, "failures": [...questions...],
        "skipped_bad_lines": ...}
  6. Print the report nicely with json.dumps(report, indent=2).

Hints:
  - The worked example at the end of 12_json_and_jsonl.md is very close to this. Try it
    without looking first, then compare.
  - dict.setdefault(key, {"correct": 0, "total": 0}) is handy for step 4.
```

**Expected result**

```text
{
  "overall_accuracy": 0.6,
  "by_category": {
    "geo": {
      "correct": 1,
      "total": 2,
      "accuracy": 0.5
    },
    "math": {
      "correct": 2,
      "total": 3,
      "accuracy": 0.6667
    }
  },
  "failures": [
    "Capital of Japan?",
    "3 * 3?"
  ],
  "skipped_bad_lines": 1
}
```

**Solution:** [`bonus.py`](../solutions/bonus.py) with comments. Open it only when your own version works, or when you've been stuck for a long time.
