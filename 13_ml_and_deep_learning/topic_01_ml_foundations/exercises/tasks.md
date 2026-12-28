# Exercises for Topic 1: Machine learning foundations

[All topics](../../README.md)

**Sub-topics:** [1: The machine learning workflow](../01_ml_workflow.md) · [2: Linear and logistic regression](../02_linear_models.md) · [3: Decision trees, forests and XGBoost](../03_trees_and_boosting.md) · [4: Metrics and validation](../04_ml_metrics.md) · [5: Clustering and dimension reduction](../05_unsupervised_learning.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | The complete way | [1](../01_ml_workflow.md), [2](../02_linear_models.md) | [`ex1.py`](ex1.py), [`ex1.md`](ex1.md) | to do |
| Exercise 2 | Trees against lines | [3](../03_trees_and_boosting.md), [4](../04_ml_metrics.md) | [`ex2.py`](ex2.py), [`ex2.md`](ex2.md) | to do |
| Exercise 3 | The guardrail that blocks too much | [4](../04_ml_metrics.md) | [`ex3.py`](ex3.py), [`ex3.md`](ex3.md) | to do |
| Exercise 4 | What are people asking? | [5](../05_unsupervised_learning.md) | [`ex4.py`](ex4.py), [`ex4.md`](ex4.md) | to do |
| Bonus | The model that got worse overnight | [1](../01_ml_workflow.md), [4](../04_ml_metrics.md), [3](../03_trees_and_boosting.md) | [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: The complete way

**File:** [`ex1.py`](ex1.py), [`ex1.md`](ex1.md) · **Sub-topics:** [1](../01_ml_workflow.md), [2](../02_linear_models.md)

Predict something from real data, and be honest about the result.

**The full task**

```text
1. Choose an open dataset with at least 5,000 rows and a yes/no question (for example bank marketing from UCI).
2. In ex1.md, before you train: who would use the prediction, for what, and what does each mistake cost?
3. Go through every column: would I have known this value at the moment of the prediction?
4. Split into three parts, by time if there's a date. Baseline "always no" and one simple rule.
5. A pipeline with logistic regression. Compare with the baseline on the validation data.
6. Choose the threshold by costs. Only then the test data, once.
```

**Hints**

- In the bank dataset, there's a column that you only know after the call. Find it.
- Write down the test result even if you don't like it.

**Expected result**

- A page that says in euros what the model brings compared with the rule.

---

## Exercise 2: Trees against lines

**File:** [`ex2.py`](ex2.py), [`ex2.md`](ex2.md) · **Sub-topics:** [3](../03_trees_and_boosting.md), [4](../04_ml_metrics.md)

Compare four models fairly on the same data.

**The full task**

```text
1. The data from exercise 1. Logistic regression, one tree, random forest, XGBoost with early stopping.
2. The same folds for all, 5-fold. Mean value and spread of ROC AUC and PR AUC.
3. Three new features of your own. Which one helps which model?
4. 30 attempts with Optuna for XGBoost. How much does the tuning bring compared with the new features?
5. Permutation importance and, for 3 single cases, SHAP values. Explain one of them to a customer in two sentences.
6. In ex2.md: which model do you take into operation, if training and explaining also cost something?
```

**Hints**

- Save the folds, so that every model really sees the same thing.

**Expected result**

- A table with the spread, and a decision that doesn't only look at the highest number.

---

## Exercise 3: The guardrail that blocks too much

**File:** [`ex3.py`](ex3.py), [`ex3.md`](ex3.md) · **Sub-topics:** [4](../04_ml_metrics.md)

Evaluate a detector for a product in which attacks are rare.

**The full task**

```text
1. Write a simple detector for prompt attacks (words, length, or embeddings with logistic regression).
2. 200 attacks and 2,000 honest questions, 100 of which sound suspicious ("ignore the previous email").
3. Confusion matrix, precision, recall, PR AUC. Then calculate what's to be expected with 1 attack per 2,000 questions.
4. Two thresholds: block, ask for confirmation, let through. How many people are affected per day with 100,000 questions?
5. Check the calibration, and repair it.
6. In ex3.md: your recommendation, and the sentence with which you'd reply to "99% accuracy".
```

**Hints**

- The suspicious but honest questions are the most important part of the dataset.

**Expected result**

- Three numbers per threshold that a product manager understands without knowing the word "precision".

---

## Exercise 4: What are people asking?

**File:** [`ex4.py`](ex4.py), [`ex4.md`](ex4.md) · **Sub-topics:** [5](../05_unsupervised_learning.md)

Find the topics in a pile of texts, and check whether they mean something.

**The full task**

```text
1. 2,000 or more short texts: public support tweets, questions from a forum, or your own notes.
2. Embeddings, reduce, HDBSCAN. Compare with k-means.
3. An LLM names the groups from 10 examples, with the option "mixed".
4. Read 20 examples per group for the 8 largest. How many fit?
5. Repeat with 80% of the data. Which groups remain?
6. Turn the 6 most stable ones into fixed categories, and train a classifier. How good is it on 200 texts labelled by hand?
```

**Hints**

- Check first whether the groups only show the language or the length.

**Expected result**

- Six categories with a description and examples, and one surprise that you didn't know before.

---

## Bonus: The model that got worse overnight

**File:** [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) · **Sub-topics:** [1](../01_ml_workflow.md), [4](../04_ml_metrics.md), [3](../03_trees_and_boosting.md)

Look for the cause of five invented failures.

**The full task**

```text
1. Take your best model. Build in five disturbances, each in its own copy of the data:
   a column in cents instead of euros, one category renamed, 30% missing values in the best feature,
   a new customer group, and the relationship itself turned around.
2. For each: how much does the ROC AUC fall? Would you notice it without the labels?
3. Write checks that sound the alarm before the predictions are used. At most 20 lines.
4. Test the checks with 20 undisturbed weeks: how many false alarms?
```

**Hints**

- Four of the five can be seen in the inputs. Which one can't?

**Expected result**

- An alarm for four of five, and an explanation of why the fifth one needs labels.
