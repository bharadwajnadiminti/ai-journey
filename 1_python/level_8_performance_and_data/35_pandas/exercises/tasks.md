# Exercises for Topic 35: Pandas

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Which model is worth it? | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | Clean without cheating | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | What did it cost? | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | What got worse? | [`ex4.py`](ex4.py) | to do |
| Bonus | A report for the team | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: Which model is worth it?

**File:** [`ex1.py`](ex1.py)

Read the log of an assistant, clean it, compare two models, and write a recommendation. The data is in data/requests.csv.

The full task, with all the details and the starting data, is in the file.

---

## Exercise 2: Clean without cheating

**File:** [`ex2.py`](ex2.py)

1. Count the missing values per column, and look at the rows. Why are they missing?
2. Clean up model and topic (upper and lower case, spaces), and remove duplicate ids.
3. Calculate the accuracy per model twice: once without the rows in which seconds is missing, and once with them, counted as wrong.
4. Write in a comment which number is the honest one, and why.

**Hints**

- .str.strip().str.lower()
- correct can be empty as well. fillna(False), but only if you can give a reason.

**You're done when**

- For small, the two numbers are 1.0 and 0.5.

---

## Exercise 3: What did it cost?

**File:** [`ex3.py`](ex3.py)

1. Calculate the cost of each request from tokens and prices. Input and output have different prices, per million tokens.
2. Print the cost per user and month, and the total.
3. There's a model in the log that isn't in the price list. Don't let it disappear silently: report it.
4. Show what happens if a model appears twice in the price list, and how validate= protects you.

**Hints**

- After a left merge, the price is empty for unknown models.
- pd.to_datetime(...).dt.strftime("%Y-%m")

**You're done when**

- The model "beta" is reported, and the known costs add up to 0.027.

---

## Exercise 4: What got worse?

**File:** [`ex4.py`](ex4.py)

1. Both runs contain the same questions. Put them side by side with a merge.
2. Print the accuracy of both runs.
3. Print the questions that were right before and are wrong now, and the other way round.
4. Which topic has lost the most? Print it with the number of questions.
5. Save the ones that got worse as JSONL.

**Hints**

- merge(..., on="question", suffixes=("_old", "_new"))
- Four cases: right and right, right and wrong, wrong and right, wrong and wrong. pd.crosstab shows them.

**You're done when**

- Both runs have the same accuracy, and 2 questions still got worse. Write in a comment what you learn from this.

---

## Bonus: A report for the team

**File:** [`bonus.py`](bonus.py)

1. Use data/requests.csv. Write a program that creates a report as Markdown: report.md.
2. It contains: the number of requests and the period, a table per model (accuracy, p50, p95, cost), the three weakest combinations of topic and model, and the development per week.
3. For every accuracy, state the number of cases, and mark groups with fewer than 20 cases.
4. Calculate a bootstrap range for the difference between the two models.
5. End with a recommendation of three sentences that somebody without technical knowledge understands.

**Hints**

- Write a small function that turns a DataFrame into a Markdown table. Then you don't need another library.
- dt.to_period("W") groups by week.

**You're done when**

- Somebody else can make a decision after reading the report, without asking you.
