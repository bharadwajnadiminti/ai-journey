# 16: Pandas

**[Topic 4: Performance and data](../README.md#topic-4-performance-and-data)** · **Sub-topic 16 of 18** · [All topics](../README.md) · [Exercises for Topic 4](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [15: NumPy](15_numpy.md) · **Next:** [17: Mini project: an evaluation tool](../topic_05_python_project_and_interviews/17_mini_project.md)

---

## Overview

**Pandas** is Python's library for tables. You load data from a file, a database or a log, and then you clean, filter, group and summarise it with a few lines instead of long loops. An AI Engineer needs it again and again: for evaluating models, reading logs, and calculating costs.

You don't need to know anything about it beforehand. The first section begins with a table of four rows. If you've already worked with Pandas, skip it and go on with [1](#1-loading-and-looking).

**After this sub-topic you can**

- create a table, and take out exactly the rows and columns that you need
- clean a log and judge missing values correctly
- compare models by topic, with accuracy, time and cost
- state p50 and p95 and explain why the average misleads
- export the result for others

**Why an AI Engineer needs it:** "Which model should we take?" isn't answered with a feeling but with a table. Whoever can build this table, and knows its weaknesses, makes the decisions in the team.

## From zero: your first table

**What Pandas is for.** Imagine that you've sent four questions to two models, and for each one you've noted the model, the time and the number of tokens. In plain Python, that would be a list of dicts. For the average time of one model, you'd write a loop with a sum, a counter and an `if`. For the next question, you'd write another loop. Pandas gives you a **table** instead, and for each of these questions there's one short expression.

**Installing it.** Pandas doesn't come with Python. Install it once in your virtual environment:

```shell
python -m pip install pandas
```

At the top of a file, it's always imported under the short name `pd`. It's only an agreement, but you'll see it everywhere:

```python
import pandas as pd

calls = pd.DataFrame({
    "model": ["small", "large", "small", "large"],
    "seconds": [1.2, 3.4, 0.9, 2.8],
    "tokens": [420, 910, 380, 760],
})
print(calls)
```
```text
   model  seconds  tokens
0  small      1.2     420
1  large      3.4     910
2  small      0.9     380
3  large      2.8     760
```

You gave Pandas a dict. Each key has become the name of a column, and each list has become the values in it. All lists must have the same length, because otherwise there'd be holes in the table.

The table is called a **DataFrame**. These are its parts:

```text
                columns
                   |
        +----------+----------+
        v          v          v
      model     seconds     tokens
 0    small       1.2         420
 1    large       3.4         910     <- a row: everything about one request
 2    small       0.9         380
 3    large       2.8         760
 ^                 ^
 |                 a column (a "Series"): the same thing for all requests
 the index: the label of each row
```

**How to read this diagram**

It's the table from above, with names for its parts. You'll need these names to understand every manual and every error message.

1. **Each row** is one request to a model. Row 1 says: the large model needed 3.4 seconds and 910 tokens.
2. **Each column** contains the same kind of value for all requests. If you take out a single column, it's called a **Series**.
3. **The index** on the far left isn't a column. It's the label of the row. If you don't say anything, Pandas counts from 0, as with a list.

The usual mistake is to think that the index is the row number. At the beginning, it is. But when you filter the table, the rows keep their labels, and afterwards you may have only the rows 1 and 3.

**Taking out a column.** Write its name in square brackets, as with a dict:

```python
print(calls["seconds"].max())       # 3.4
print(calls["seconds"].mean())      # 2.075
print(calls["tokens"].sum())        # 2470
```

A column knows how to calculate with itself. You don't need a loop for the largest value, the average or the sum.

For several columns, write a list with their names. That's why there are two pairs of brackets. The outer one means "take out", and the inner one is the list:

```python
print(calls[["model", "tokens"]].head(2))
```
```text
   model  tokens
0  small     420
1  large     910
```

`head(2)` shows only the first two rows. Without a number, it shows five. With a table of 100,000 rows, that's the normal way to have a look.

**Calculating a new column.** You write the calculation once, and Pandas does it for every row:

```python
calls["tokens_per_second"] = (calls["tokens"] / calls["seconds"]).round(1)
print(calls)
```
```text
   model  seconds  tokens  tokens_per_second
0  small      1.2     420              350.0
1  large      3.4     910              267.6
2  small      0.9     380              422.2
3  large      2.8     760              271.4
```

**Only certain rows.** This looks strange at first, so do it in two steps. A comparison with a column doesn't give one answer but one for each row:

```python
is_slow = calls["seconds"] > 2
print(is_slow.tolist())             # [False, True, False, True]
print(calls[is_slow])
```
```text
   model  seconds  tokens  tokens_per_second
1  large      3.4     910              267.6
3  large      2.8     760              271.4
```

If you put this list of `True` and `False` into the square brackets, Pandas keeps the rows with `True`. Most people write it in one line: `calls[calls["seconds"] > 2]`. Look at the index on the left: the rows are still called 1 and 3.

**One value per group.** What's the average time for each model? `groupby` makes one group for each model, and the rest of the line says what's calculated in it:

```python
print(calls.groupby("model")["seconds"].mean())
```
```text
model
large    3.10
small    1.05
Name: seconds, dtype: float64
```

Read it from left to right: take `calls`, make groups by `model`, take the column `seconds`, and calculate the average. This one line replaces the loop from the beginning. [Section 4](#4-grouping-the-most-important-tool-for-evaluations) shows it in detail.

**Saving and loading.** In real work, you rarely type in a table. It comes from a file:

```python
calls.to_csv("calls.csv", index=False)
loaded = pd.read_csv("calls.csv")
print(loaded.shape)                 # (4, 4)
```

`shape` gives the number of rows and then the number of columns. `index=False` leaves out the labels of the rows. If you forget it, you get an additional column called `Unnamed: 0` when you load the file.

If you've used a spreadsheet before, this comparison helps you to find your way:

| In a spreadsheet | In Pandas |
|---|---|
| Look at the first rows | `calls.head()` |
| Sum of a column | `calls["tokens"].sum()` |
| A new column with a formula | `calls["cost"] = calls["tokens"] * 0.001` |
| Filter | `calls[calls["model"] == "small"]` |
| Sort | `calls.sort_values("seconds")` |
| Pivot table | `calls.groupby("model")["seconds"].mean()` |

Three things go wrong for almost everybody in the first week:

- **`KeyError: 'Seconds'`** means that there's no column with this name. Capital letters count, and so does a space at the end. `print(calls.columns)` shows the exact names.
- **The table doesn't seem to change.** `calls.sort_values("seconds")` gives you a **new** sorted table, and `calls` stays as it is. If you want to keep the result, store it: `calls = calls.sort_values("seconds")`.
- **`ValueError: The truth value of a Series is ambiguous`** appears when you connect two conditions with `and`. For columns, you write `&`, with brackets around each condition. There's an example in [section 3](#3-selecting-and-changing).

## 1. Loading and looking

Now a table that looks like real data. It's a small log with one row per request to a model, and it has typical problems: a missing time, different spellings of a topic, and a row that appears twice. `io.StringIO` makes a text behave like a file, so that you can run the example without creating one.

```python
import io
import pandas as pd

csv = io.StringIO("""request_id,topic,model,seconds,correct
r1,billing,small,1.2,True
r2,login,large,3.4,True
r3,BILLING,small,,False
r4, login,small,0.9,True
r4, login,small,0.9,True
""")
df = pd.read_csv(csv)
print(df.shape)              # (5, 5)
print(df.isna().sum().sum()) # 1    one missing value
print(df["topic"].dtype)     # str
```

`df.isna()` marks every empty cell, and the two `.sum()` count them, first per column and then in total.

In a new dataset, always look at these first:

- `df.head()` shows the first five rows.
- `df.info()` lists the columns with their types, and how many values each one has.
- `df.describe()` calculates the minimum, the maximum, the average and more for the columns with numbers.
- `df.isna().sum()` counts the missing values per column.
- `df["column"].value_counts()` shows how often each value appears. This is how you find different spellings.

Most wrong evaluations come from dirty data and not from wrong formulas.

**New since Pandas 3:** columns with text have the type `str`. Before, it was `object`. In older instructions, you'll still see `object`.

## 2. Cleaning

```python
clean = (
    df.drop_duplicates(subset="request_id")
    .assign(topic=lambda d: d["topic"].str.strip().str.lower())
    .dropna(subset=["seconds"])
)
print(clean)
```
```text
  request_id    topic  model  seconds  correct
0         r1  billing  small      1.2     True
1         r2    login  large      3.4     True
3         r4    login  small      0.9     True
```

This style, with each step on its own line, is called **method chaining**. You read it from top to bottom, and the original `df` remains unchanged.

Before you drop rows with missing values, always ask **why** they're missing. If `seconds` is empty because the model gave no answer, you've just deleted all the failures from your statistics, and the result looks better than it is.

## 3. Selecting and changing

```python
slow = df[df["seconds"] > 1]                                # rows with a condition
small_ok = df[(df["model"] == "small") & df["correct"]]     # both conditions, note the brackets
print(len(slow), len(small_ok))                             # 2 3

df.loc[df["model"] == "large", "seconds"] = 3.0             # change certain cells
print(df.loc[1, "seconds"])                                 # 3.0
```

Always change values with **one** `.loc[rows, column]`. The form `df[df["model"] == "large"]["seconds"] = 3.0` changes nothing. The first part creates a copy, and you're only changing this copy. In older versions, that sometimes worked and sometimes didn't. Since Pandas 3, it's clear: it never does.

**groupby splits the table into groups, calculates one value for each, and puts the results together:**

```mermaid
flowchart LR
    subgraph A["all rows"]
        R["small: no<br/>large: yes<br/>small: yes<br/>large: yes<br/>small: yes"]
    end
    subgraph B["split"]
        S["small: no<br/>small: yes<br/>small: yes"]
        L["large: yes<br/>large: yes"]
    end
    subgraph C["calculate and combine"]
        X["small 0.67<br/>large 1.00"]
    end
    R --> S --> X
    R --> L --> X
```

**How to read this diagram**

Read it from left to right. It shows what `df.groupby("model")["correct"].mean()` does.

1. **All rows:** five answers, three of the small model and two of the large one, mixed together.
2. **Split:** Pandas makes one group for each model. "small" gets no, yes, yes. "large" gets yes, yes.
3. **Calculate:** the average is formed in each group. Yes counts as 1 and no as 0. For "small", that's 2 divided by 3, so 0.67. For "large", it's 2 divided by 2, so 1.00.
4. **Combine:** the results come together in a new, small table.

The average of yes and no is the share of right answers. That's a trick you'll use again and again.

Look at the group sizes as well. 1.00 from only two answers doesn't say much. So always print the number of rows too.

## 4. Grouping: the most important tool for evaluations

```python
results = pd.DataFrame({
    "model": ["small", "small", "small", "large", "large", "large"],
    "topic": ["billing", "billing", "login", "billing", "login", "login"],
    "correct": [False, True, True, True, True, True],
    "seconds": [1.0, 1.4, 1.2, 3.0, 3.4, 2.6],
})

summary = results.groupby("model").agg(
    questions=("correct", "size"),
    accuracy=("correct", "mean"),
    typical_seconds=("seconds", "median"),
)
print(summary.round(2))
```
```text
       questions  accuracy  typical_seconds
model
large          3      1.00              3.0
small          3      0.67              1.2
```

The mean of a column with `True` and `False` is the **share of True**, so the accuracy. It's a small trick that you'll use all the time.

But don't stop at the total. Look at it by topic:

```python
by_topic = results.pivot_table(index="topic", columns="model", values="correct", aggfunc="mean")
print(by_topic)
```
```text
model    large  small
topic
billing    1.0    0.5
login      1.0    1.0
```

Now you see the actual insight: the small model is only bad at **billing**. For login questions, it's just as good, three times faster and cheaper. So you'd send billing questions to the large model and all others to the small one. This is **model routing**, and it's a decision that you can prove with a table.

One more warning: with 3 questions per group, this proves nothing at all. Always print the **number** next to the rate.

**Split, calculate, put together:**

```mermaid
flowchart LR
    T["all rows"] -->|"split by model"| A["rows of small"]
    T --> B["rows of large"]
    A -->|"mean"| A1["small: one number"]
    B -->|"mean"| B1["large: one number"]
    A1 --> R["new table,<br/>one row per model"]
    B1 --> R
```

**How to read this diagram**

This picture shows the same process without numbers, so that you can use it for any question.

1. **All rows** come in on the left.
2. **"split by model"** divides them. The rows themselves aren't changed.
3. **Each group is calculated separately** and becomes one single number.
4. **The new table** has exactly one row per model. The single rows are no longer in it.

You can exchange each part. Instead of "model", you could take "department" or "prompt version". Instead of "mean", you could take the sum of the costs, the number of rows or the 95th percentile.

If you know SQL: this is `SELECT model, avg(correct) FROM results GROUP BY model`. The idea is exactly the same, and only the spelling is different.

## 5. Combining tables

```python
prices = pd.DataFrame({"model": ["small", "large"], "price_per_million": [0.5, 5.0]})
usage = pd.DataFrame({"model": ["small", "large", "small"], "tokens": [2000, 1500, 4000]})

costs = usage.merge(prices, on="model", how="left", validate="many_to_one")
costs["cost"] = costs["tokens"] * costs["price_per_million"] / 1_000_000
print(costs.groupby("model")["cost"].sum())
```
```text
model
large    0.0075
small    0.0030
Name: cost, dtype: float64
```

`merge` puts two tables together through a common column. For each row in `usage`, it looks for the row with the same `model` in `prices` and adds the price. `how="left"` keeps every row of the left table, even if there's no price for it. In SQL, it's called a `LEFT JOIN` ([Joins, grouping and subqueries](../../04_sql_and_data/topic_01_sql_queries/01_joins_and_grouping.md)). `validate="many_to_one"` checks that each model appears only once in the price list. Without it, a duplicate price would silently double your rows, and your costs along with them.

## 6. Percentiles: why the average lies

```python
seconds = pd.Series([1.0] * 90 + [12.0] * 10)
print(seconds.mean())            # 2.1
print(seconds.quantile(0.50))    # 1.0
print(seconds.quantile(0.95))    # 12.0
```

An average of 2.1 seconds sounds good. But nobody ever waited 2.1 seconds. Most waited 1 second, and one in ten waited 12. That's why you always state the **median (p50)** and **p95** for response times. "p95 is 12 seconds" means: 5 percent of the requests take at least that long.

**The average lies where hardly anybody is. The median and p95 describe what users really experience:**

```text
response time     requests

      1 s         ##############################  90     <-- median (p50): 1 s
      2 s                                          0     <-- average: 2.1 s, nobody waited this long
      3 s                                          0
     ...
     12 s         ###                             10     <-- p95: 12 s
```

**How to read this diagram**

The bars show how 100 requests are spread. 90 of them took 1 second, and 10 took 12 seconds.

1. **The average is 2.1 seconds.** But look at the line for 2 seconds: there isn't a single request there. Nobody has ever waited this long.
2. **The median (p50) is 1 second.** Half of the requests were at least this fast. That's the normal user.
3. **p95 is 12 seconds.** 5 percent of the requests take this long or longer. These are the users who complain.

The average mixes both groups into a number that describes neither of them. So always give two numbers for response times: p50 for the normal case, and p95 for the bad one.

If you have a target such as "answers in under 5 seconds", write "p95 under 5 seconds". Otherwise, every tenth user could wait 12 seconds, and your report would still look good.

```text
10 answers, sorted by time:

1 s  1 s  1 s  1 s  1 s  1 s  1 s  1 s  1 s  12 s
                    ^                    ^    ^
                    p50 = 1 s                 the one that complains

average: 2.1 s, a time that nobody ever saw
```

**How to read this diagram**

Here you see what a percentile is. Ten response times are sorted from fast to slow.

1. **Sort first.** Without sorting, a percentile makes no sense.
2. **p50 is the value in the middle.** Half are to the left of it and half to the right. Here, it's 1 second.
3. **On the far right is the 12.** This is the one that complains.
4. **The average** adds everything up, 9 times 1 plus 12 is 21, and divides it by 10. That's 2.1 seconds.

A single slow request more than doubles the average, but the median doesn't move. That doesn't mean that the median is better. It hides the slow request completely. Only both together, the middle and the upper end, tell you what's really going on.

## 7. From Pandas to JSON and JSONL

```python
print(results.head(2).to_json(orient="records", lines=True))
# {"model":"small","topic":"billing","correct":false,"seconds":1.0}
# {"model":"small","topic":"billing","correct":true,"seconds":1.4}
```

`lines=True` creates **JSONL**, one JSON object per line. That's the usual format for test sets, for training data and for batch jobs at practically all providers. You read it back in with `pd.read_json(path, lines=True)`.

## 8. Working with time

Logs always have a time. With a real date column, you group by day or hour in one line:

```python
import pandas as pd

log = pd.DataFrame({
    "at": ["2026-03-01T18:00:00Z", "2026-03-01T19:00:00Z", "2026-03-02T10:00:00Z"],
    "tokens": [100, 250, 400],
})
log["at"] = pd.to_datetime(log["at"], utc=True)
log["day"] = log["at"].dt.tz_convert("Asia/Kolkata").dt.date

print(log.groupby("day")["tokens"].agg(["size", "sum"]))
```
```text
            size  sum
day
2026-03-01     1  100
2026-03-02     2  650
```

The second request was still on 1 March in UTC, but in India it was already past midnight. You know the rule from [07: Dates and time zones](../topic_02_standard_library/07_dates_and_time_zones.md): calculate in UTC, and convert for the display.

## 9. Is the difference real?

Model A has 82 percent, model B has 86. Is B better, or was it luck? With few questions, both are possible. A simple check: draw new samples from your own results many times, and look at how much the difference varies. This is called the **bootstrap**.

```python
import numpy as np

rng = np.random.default_rng(0)
a = np.array([1] * 41 + [0] * 9)          # 41 of 50 right: 82 %
b = np.array([1] * 43 + [0] * 7)          # 43 of 50 right: 86 %

rows = rng.integers(0, 50, size=(10_000, 50))
rows_b = rng.integers(0, 50, size=(10_000, 50))
differences = b[rows_b].mean(axis=1) - a[rows].mean(axis=1)
low, high = np.quantile(differences, [0.025, 0.975])

print(f"difference: {b.mean() - a.mean():+.0%}")      # difference: +4%
print(low < 0 < high)                                  # True
```

The range in which the true difference probably lies includes zero, so 50 questions don't prove anything here. Say so openly: "B looks slightly better, but we need more questions." In this example, that's the most valuable sentence in the whole report.

(If both models answered the **same** questions, draw the same rows for both. The result is then more precise.)

## Worked example: comparing two models

Here, async and Pandas work together. This is what a small evaluation looks like in practice.

```python
import asyncio
import random
import time

import pandas as pd

CASES = [
    {"question": "Capital of France?", "expected": "Paris", "topic": "geography"},
    {"question": "Capital of Japan?", "expected": "Tokyo", "topic": "geography"},
    {"question": "2 + 2?", "expected": "4", "topic": "maths"},
    {"question": "3 * 7?", "expected": "21", "topic": "maths"},
]

KNOWLEDGE = {
    "small": {"Capital of France?": "It's Paris.", "2 + 2?": "4", "3 * 7?": "24"},
    "large": {c["question"]: f"The answer is {c['expected']}." for c in CASES},
}

async def fake_model(model, question):
    await asyncio.sleep(random.uniform(0.01, 0.03) * (3 if model == "large" else 1))
    if question not in KNOWLEDGE[model]:
        raise ConnectionError("no answer")
    return KNOWLEDGE[model][question]

async def run_case(limit, model, case):
    async with limit:
        start = time.perf_counter()
        try:
            async with asyncio.timeout(1):
                answer, error = await fake_model(model, case["question"]), None
        except (ConnectionError, TimeoutError) as problem:
            answer, error = "", type(problem).__name__
    return {
        "model": model,
        "topic": case["topic"],
        "question": case["question"],
        "correct": case["expected"].lower() in answer.lower(),
        "error": error,
        "seconds": time.perf_counter() - start,
    }

async def evaluate(models, cases, at_once=4):
    limit = asyncio.Semaphore(at_once)
    rows = await asyncio.gather(*(run_case(limit, m, c) for m in models for c in cases))
    return pd.DataFrame(rows)

table = asyncio.run(evaluate(["small", "large"], CASES))
print(table.groupby("model").agg(
    questions=("correct", "size"), accuracy=("correct", "mean"), errors=("error", "count")
))
print(table.loc[~table["correct"], ["model", "question", "error"]].to_string(index=False))
```
Output:
```text
       questions  accuracy  errors
model
large          4       1.0       0
small          4       0.5       1
model          question           error
small Capital of Japan? ConnectionError
small            3 * 7?             NaN
```

What you should take from it:

- An error becomes a **row in the table** and doesn't stop the evaluation. It counts as wrong.
- The last table is the most valuable one. A rate tells you **that** something is wrong, and the list of failures tells you **what**. One is a technical error, the other is a wrong calculation. Those are two completely different problems.
- The time measurement only begins once there's a free place. Otherwise, you'd be measuring your own queue and not the model.
- `count` only counts values that aren't empty. That's why it gives the number of errors here.

Replace `fake_model` with a real one, and you have a tool that teams really use.

## How an AI Engineer uses this

A report on an evaluation answers four questions. In this order, everybody understands it:

| Question | Column |
|---|---|
| How many cases are there? | `questions` |
| How good are the answers? | `accuracy`, also by topic |
| How long do people wait? | `p50` and `p95` in seconds |
| What does it cost? | cost per 1,000 requests |

Failures belong in the table as wrong answers. If a model doesn't answer 5 percent of the questions, and you leave these out, it looks better than it is. This is one of the most common mistakes in comparisons.

After that, read twenty wrong answers yourself. The table says **where** it's bad. Only reading shows **why**: the document was missing, the question was unclear, or the expected answer was wrong.

## Common mistakes

- `df[...][...] = value` instead of `df.loc[..., ...] = value`.
- Combining conditions with `and` instead of `&`, or forgetting the brackets.
- Throwing out failed requests and then being happy about the good result.
- Stating a rate without the number of cases.
- Joining two tables without checking for duplicates. The rows multiply, and the costs with them. Use `validate=`.
- Going through a table row by row with `iterrows`. Calculate with whole columns.

## Interview questions with answers

**Question 1: The new model has 91 percent accuracy, the old one 89. Do you switch?**

**Answer:** Not on the basis of this number alone. I'd ask how many questions there were. With 100 questions, a difference of 2 may be pure chance. Then I look at the results by topic, the questions that got **worse**, the response time and the cost.

**Why it matters:** An average hides a lot. The new model may be better in general and worse in precisely the topic that matters most to the customers.

**Follow-up:** How do you check whether it was chance?

**Answer:** Both models answer the same questions, so I compare them question by question: how often is only the new one right, and how often only the old one? With bootstrapping, I calculate a range for the difference. If it includes 0, I need more questions.

---

**Question 2: How do you deal with missing values in an evaluation?**

**Answer:** First, I find out why they're missing. If there's no time because the model gave no answer, that's a failure and has to be counted. Only values that are missing for reasons unrelated to the result may be left out.

**Why it matters:** `dropna()` in the wrong place makes the result better than it is.

**Real example:** 11 of 240 requests had no response time. All of them were timeouts. Without them, p95 was 4 seconds, and in reality, 5 percent of the users were waiting for the time limit.

**Follow-up:** How do you show it in the report? **Answer:** As a separate column with the number of failures, next to the accuracy.

---

**Question 3: What's the difference between `merge` and `concat`?**

**Answer:** `merge` connects two tables through a common column, like a JOIN in SQL. `concat` puts tables with the same columns below each other.

**Why it matters:** After a `merge`, always check the number of rows. If it has grown, there were duplicates in the key.

**Real example:** Prices per model are added with `merge`. The logs of twelve months are put together with `concat`.

**Follow-up:** What does `how="left"` do? **Answer:** All the rows of the left table stay, even if there's no match. The missing values are then empty.

### More questions, short answers

1. **How do you evaluate two models fairly?** The same questions, enough of them, results by topic and not only in total, along with response time (p50, p95), costs and error rate. And then read the individual failures.
2. **Why p95 and not the average?** A few very slow requests disappear in the average, but the users notice them.

## Quick revision

| Task | Code |
|---|---|
| First look | `df.head()`, `df.info()`, `df.isna().sum()` |
| Select rows | `df[(df["model"] == "small") & (df["seconds"] > 2)]` |
| Change values | `df.loc[condition, "column"] = value` |
| Evaluate groups | `df.groupby("model").agg(accuracy=("correct", "mean"))` |
| As a grid | `df.pivot_table(index=..., columns=..., values=..., aggfunc="mean")` |
| Join | `df.merge(prices, on="model", how="left", validate="many_to_one")` |
| p95 | `df["seconds"].quantile(0.95)` |

## Quick self-check

1. What's the mean of a column with 3 times `True` and once `False`?
2. Why does `df[df["a"] > 1]["b"] = 0` do nothing?
3. An evaluation shows 95 percent. What do you ask first?

<details>
<summary>Answers</summary>

1. 0.75.
2. The first part creates a copy, and only this copy is changed. The right way is `df.loc[df["a"] > 1, "b"] = 0`.
3. Out of how many cases? And were the failed requests counted?

</details>

## Resources

- [10 minutes to pandas](https://pandas.pydata.org/docs/user_guide/10min.html): the official overview
- [Group by: split-apply-combine](https://pandas.pydata.org/docs/user_guide/groupby.html): everything about `groupby`
- [Merge, join and concatenate](https://pandas.pydata.org/docs/user_guide/merging.html): connecting tables, with pictures
- [Comparison with SQL](https://pandas.pydata.org/docs/getting_started/comparison/comparison_with_sql.html): the same query in both languages

---

**Practise:** [the exercises for Topic 4](exercises/tasks.md) cover all the sub-topics of Performance and data.

**Previous:** [15: NumPy](15_numpy.md) · **Next:** [17: Mini project: an evaluation tool](../topic_05_python_project_and_interviews/17_mini_project.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2003_professional_python/topic_04_performance_and_data/16_pandas.md)*
