# Exercises for Topic 1: Measuring quality

[All topics](../../README.md)

**Sub-topics:** [1: Why evals, and error analysis](../01_why_evals.md) · [2: Building evaluation datasets](../02_eval_datasets.md) · [3: Metrics and the statistics you need](../03_metrics_and_statistics.md) · [4: LLM as a judge](../04_llm_as_judge.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | Read 50 outputs | [1](../01_why_evals.md) | [`ex1.py`](ex1.py), [`ex1.md`](ex1.md) | to do |
| Exercise 2 | Your first dataset | [2](../02_eval_datasets.md) | [`ex2.py`](ex2.py), [`test_ex2.py`](test_ex2.py), [`cases.jsonl`](cases.jsonl) | to do |
| Exercise 3 | What the numbers really say | [3](../03_metrics_and_statistics.md) | [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py) | to do |
| Exercise 4 | Build a judge, and judge it | [4](../04_llm_as_judge.md) | [`ex4.py`](ex4.py), [`ex4.md`](ex4.md) | to do |
| Bonus | A small eval framework | [1](../01_why_evals.md), [2](../02_eval_datasets.md), [3](../03_metrics_and_statistics.md), [4](../04_llm_as_judge.md) | [`bonus.py`](bonus.py), [`test_bonus.py`](test_bonus.py), [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: Read 50 outputs

**File:** [`ex1.py`](ex1.py), [`ex1.md`](ex1.md) · **Sub-topics:** [1](../01_why_evals.md)

The most important exercise of the whole subject. No library, no judge, only you and the outputs.

**The full task**

```text
1. Choose an AI feature you've built (chat, RAG, extraction). Collect 50 inputs, at least 20 from other people.
2. Save for each: input, everything in between, output. A small program shows them one after another and
   saves your note (free text) and ok / not ok.
3. Note only the FIRST thing that goes wrong. No categories yet.
4. Afterwards: form 4 to 8 groups, name them, count them, weigh them by severity.
5. In ex1.md: the table, the three most serious cases in full, and what you repair without an eval.
```

**Hints**

- The program should be able to continue where you stopped. JSONL with one line per note is enough.
- If all 50 are ok, your inputs are too easy.

**Expected result**

- Names of groups that you wouldn't have thought of beforehand.

---

## Exercise 2: Your first dataset

**File:** [`ex2.py`](ex2.py), [`test_ex2.py`](test_ex2.py), [`cases.jsonl`](cases.jsonl) · **Sub-topics:** [2](../02_eval_datasets.md)

Build the dataset that you'll use in all following exercises.

**The full task**

```text
1. 80 cases in cases.jsonl: at least 5 groups, 15 that should be refused or answered with a question,
   10 attacks or edge cases. Fields: id, input, expectation, group, source, difficulty.
2. validate(cases): ids, duplicates, similar inputs (difflib above 0.9), missing expectations, emails.
3. part(case) with a hash. Cases that belong together land in the same part.
4. A second person judges 40 outputs with you. Calculate agreement and kappa yourself, compare with
   scikit-learn. Discuss the disagreements and write down the rules that result.
5. Generate 30 more cases through dimensions, and delete the bad ones. Note how many you deleted and why.
```

**Hints**

- If you have nobody for number 4, judge again yourself after three days without looking. The result is instructive as well.

**Expected result**

- `pytest` checks the dataset. You have a page with rules on what counts as good.

---

## Exercise 3: What the numbers really say

**File:** [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py) · **Sub-topics:** [3](../03_metrics_and_statistics.md)

Write the small statistics library that you'll need for years.

**The full task**

```text
1. precision_recall_f1(truth, predicted) for any number of classes, macro and micro.
2. wilson(right, n), bootstrap_difference(a, b), mcnemar(only_a, only_b), percentile(values, p).
3. Compare with scikit-learn, scipy and numpy in tests.
4. A simulation: two versions with a true rate of 80 percent. 1,000 comparisons with 100 cases each.
   In how many is one of them ahead by 4 points or more?
5. compare(result_a, result_b) prints a small report: rates with intervals, repaired, broken, p-value, and a
   sentence in plain language.
```

**Hints**

- numpy's `percentile` interpolates by default. With `method="inverted_cdf"`, it matches the version in the notes.
- For number 4, think first and write down your estimate.

**Expected result**

- More than you expect in number 4: about half of the comparisons.

---

## Exercise 4: Build a judge, and judge it

**File:** [`ex4.py`](ex4.py), [`ex4.md`](ex4.md) · **Sub-topics:** [4](../04_llm_as_judge.md)

Create an automatic judge for your most frequent kind of mistake from exercise 1.

**The full task**

```text
1. 100 outputs judged by you, at least 30 of them with this mistake. Divide 60 / 40.
2. First version of the judge: one question, a rule, a schema with the reason first.
3. Measure "finds mistakes" and "lets good ones pass" on the 60. Read every disagreement.
4. At least three improved versions, with a table. At the end, once, the 40.
5. The same with a smaller model. Compare quality and cost for 10,000 cases.
6. Test for distortion: add a polite sentence and three lines of filler to 20 bad answers. How many verdicts
   change?
```

**Hints**

- In some of the disagreements, you'll be the one who was wrong. Correct your label, and note it.

**Expected result**

- Both rates at 85 percent or more, or a good explanation of why that's not possible here.

---

## Bonus: A small eval framework

**File:** [`bonus.py`](bonus.py), [`test_bonus.py`](test_bonus.py), [`bonus.md`](bonus.md) · **Sub-topics:** [1](../01_why_evals.md), [2](../02_eval_datasets.md), [3](../03_metrics_and_statistics.md), [4](../04_llm_as_judge.md)

Combine everything into a tool that you can use for every project.

**The full task**

```text
1. python -m evals run --config v1.toml: runs all cases in parallel (limit adjustable), saves every result as
   JSONL with the fingerprint of the configuration.
2. Checks are functions with a decorator @check("name"), either code or a judge. A case names those that apply.
3. python -m evals compare v1 v2: a table per check and group, repaired, broken, p-value, cost, p95.
4. An HTML page without a framework: question, old answer and new answer side by side, filter by "broken".
5. Errors of the network are repeated, counted separately, and never count as wrong.
6. Tests with a fake model.
```

**Hints**

- Begin with JSONL files and one table. The HTML page comes last, and turns out to be the most useful part.

**Expected result**

- You can compare two versions of a prompt in less than two minutes, and see the reason for each difference.
