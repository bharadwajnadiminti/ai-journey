# 1: The machine learning workflow

**[Topic 1: Machine learning foundations](../README.md#topic-1-machine-learning-foundations)** · **Sub-topic 1 of 11** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [Azure and Google Cloud, If You Know AWS (AWS for AI engineering)](../../12_aws/topic_09_production_architecture/43_azure_and_google_cloud.md) · **Next:** [2: Linear and logistic regression](02_linear_models.md)

---

## Overview

With ordinary programming, you write the rules. With **machine learning** (ML), you supply examples, and the program finds the rules itself. In this sub-topic, you go through the whole way once: from the question to a model whose quality you can believe. The most important part isn't the training, but the honest check.

**After this sub-topic you can**

- say when machine learning is worthwhile and when an ordinary rule is enough
- explain features, labels, and the three parts of the data
- recognise overfitting in numbers
- find and prevent data leakage
- set up a first complete model with scikit-learn

**Why an AI Engineer needs it:** a language model isn't always the best choice. "Which customer will cancel?" or "Is this request an attack?" are solved by a small model in one millisecond, at practically no cost, and often more accurately. And the ideas here (split, baseline, leakage) are the same with which you evaluate LLMs.

## 1. When which tool?

| Task | Tool |
|---|---|
| The rule is known: "over 10,000 euros, a second signature" | An `if` |
| Tables with numbers and categories: cancellation, fraud, prices, forecasts | Classical ML ([3: Decision trees, forests and XGBoost](03_trees_and_boosting.md)) |
| Text, images, speech, with few examples | LLM with a prompt |
| Text, many examples, millions of calls | Embeddings plus a small classifier, or a small customised model ([Fine-tuning, RAG or a better prompt](../../14_fine_tuning_and_llmops/topic_01_fine_tuning/01_when_to_fine_tune.md)) |

Kinds of learning:

- **Supervised**: there are examples with the right answer. Is it a category, one calls it **classification**, is it a number, **regression**.
- **Unsupervised**: only data without answers. Find groups ([5: Clustering and dimension reduction](05_unsupervised_learning.md)).
- **Reinforcement learning**: learning through reward. You'll meet it when aligning LLMs ([Preference tuning and distillation](../../14_fine_tuning_and_llmops/topic_01_fine_tuning/04_alignment_and_distillation.md)).

## 2. The way

```mermaid
flowchart LR
    Q["Question and<br/>success number"] --> D["Data"]
    D --> S["Split"]
    S --> B["Baseline"]
    B --> T["Train"]
    T --> E["Evaluate on<br/>validation data"]
    E -->|"improve"| T
    E --> F["Once: test data"]
    F --> P["Operate and watch"]
    P -->|"new data"| D
```

**How to read this diagram**

This is the way of an ML project from left to right. There are two arrows going back.

1. **The question and a success number:** what do we want to predict, and from when on is it useful?
2. **Data:** collect and clean them.
3. **Split** them into training, validation and test.
4. **Baseline:** the simplest solution. If you always answer "no" and are right 95 percent of the time, your model has to be better than that.
5. **Train and evaluate.** The first arrow back: you do this many times.
6. **The test data, exactly once.**
7. **Operate and watch.** The second arrow back: the world changes, and new data come in.

A beginner thinks of "train". In practice, most of the time goes into the question, the data, and the evaluation.

## 3. An example: which support tickets will escalate?

You have 4,000 old tickets. For each one, you know whether it was escalated to a manager later. The aim: recognise it early.

```python
import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
n = 4000
df = pd.DataFrame({
    "hours_open": rng.gamma(2, 8, n).round(1),
    "messages": rng.poisson(4, n) + 1,
    "customer_years": rng.exponential(3, n).round(1),
    "plan": rng.choice(["free", "team", "enterprise"], n, p=[0.5, 0.35, 0.15]),
    "negative_words": rng.poisson(1.2, n),
})
score = (0.05 * df.hours_open + 0.25 * df.messages + 0.7 * df.negative_words + df.plan.map({"free": 0, "team": 0.4, "enterprise": 1.2}) - 0.1 * df.customer_years - 5.0)
df["escalated"] = (rng.random(n) < 1 / (1 + np.exp(-score))).astype(int)
print(df.head(3).to_string())
print("share escalated:", df.escalated.mean().round(3))
```

```text
   hours_open  messages  customer_years  plan  negative_words  escalated
0        13.3         6             2.3  free               0          0
1        10.7         5             0.7  team               2          0
2         9.2         5             2.2  free               0          0
share escalated: 0.154
```

The terms for it:

- **Features** (X): what the model may see. Here, five columns.
- **Label** or target (y): what it's supposed to predict. Here, `escalated`.
- A **row** is an example.

## 4. Splitting: the most important step

If you test the model with the data it has learned from, you measure its memory and not its understanding. So divide **before** you do anything else:

- **Training data** (about 60 to 80%): the model learns from them.
- **Validation data** (10 to 20%): you compare versions and settings with them.
- **Test data** (10 to 20%): used **once**, right at the end.

Why three? If you try 50 versions and take the best on the validation data, a part of its lead was luck. Only untouched data show you the real value. It's the same as with prompts and evals ([Building evaluation datasets](../../08_evals_and_observability/topic_01_measuring_quality/02_eval_datasets.md)).

```python
from sklearn.model_selection import train_test_split

X, y = df.drop(columns="escalated"), df["escalated"]
X_rest, X_test, y_rest, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=0)
X_train, X_val, y_train, y_val = train_test_split(X_rest, y_rest, test_size=0.25, stratify=y_rest, random_state=0)
print(len(X_train), len(X_val), len(X_test), "|", y_train.mean().round(3), y_val.mean().round(3), y_test.mean().round(3))
```

```text
2400 800 800 | 0.154 0.154 0.154
```

`stratify` ensures that each part has the same share of escalations. `random_state` makes the split repeatable.

**When random is wrong:**

- **Time matters:** train on January to October, test on November and December. In operation, you also predict the future with the past.
- **Several rows per person:** all rows of one customer belong in the same part (`GroupShuffleSplit`). Otherwise, the model recognises the customer again instead of learning the pattern.

```text
all the data     [ training 60%                      | validation 20% | test 20%  ]
                   the model learns from these          compare 50       open it
                                                        versions         ONCE, at the end
```

**How to read this diagram**

The bar is all of your data. It's divided into three parts, and each has a different task.

1. **Training, 60 percent:** the model learns from these.
2. **Validation, 20 percent:** you use these to compare. Which settings are better? You can look at them as often as you like.
3. **Test, 20 percent:** these are opened once, at the very end.

Why aren't two parts enough? If you compare 50 versions on the validation data and take the best, some luck is involved in that. This version fits these data particularly well. So its number is a little too good. Only the test data, which nobody has used for a decision, give you an honest number.

If you go back after the test and improve something, the test data have been used up.

## 5. The baseline first

What does the simplest solution achieve? Without this number, you don't know whether your model is good:

```python
from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score, recall_score, roc_auc_score

always_no = DummyClassifier(strategy="most_frequent").fit(X_train, y_train)
rule = ((X_val.negative_words >= 3) | (X_val.messages >= 8)).astype(int)
print("always no:", round(accuracy_score(y_val, always_no.predict(X_val)), 3), "recall", recall_score(y_val, always_no.predict(X_val)))
print("rule     :", round(accuracy_score(y_val, rule), 3), "recall", round(recall_score(y_val, rule), 3))
```

```text
always no: 0.846 recall 0.0
rule     : 0.761 recall 0.374
```

"Always no" has a high accuracy, and finds **not one** escalation. That's why accuracy is a bad measure if one case is rare ([4: Metrics and validation](04_ml_metrics.md)).

## 6. Preprocessing and model as one unit

Models compute with numbers. Categories such as `plan` become columns of 0 and 1 (**one-hot encoding**), and large numbers are brought to a common scale. All this belongs in a **pipeline**, together with the model:

```python
from sklearn.compose import make_column_transformer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

numbers = ["hours_open", "messages", "customer_years", "negative_words"]
prepare = make_column_transformer((StandardScaler(), numbers), (OneHotEncoder(handle_unknown="ignore"), ["plan"]))
model = make_pipeline(prepare, LogisticRegression(max_iter=1000)).fit(X_train, y_train)

p = model.predict_proba(X_val)[:, 1]                  # probability for "escalated"
print("ROC AUC:", round(roc_auc_score(y_val, p), 3))
print("three tickets:", p[:3].round(2), "reality:", y_val.to_numpy()[:3])
```

```text
ROC AUC: 0.803
three tickets: [0.3  0.18 0.09] reality: [1 0 0]
```

ROC AUC in one sentence: the probability that the model gives an escalated ticket a higher value than one that isn't. 0.5 is a coin toss, 1.0 perfect.

Every estimator in scikit-learn has the same methods: `fit` learns, `predict` answers, `transform` changes. That's why you can exchange the model in one line.

## 7. Overfitting

A model that's too powerful learns the examples by heart, including all the coincidences. You recognise it by the gap between training and validation:

```python
from sklearn.tree import DecisionTreeClassifier

print("depth  train  validation")
for depth in (1, 3, 5, 8, 12, None):
    tree = make_pipeline(prepare, DecisionTreeClassifier(max_depth=depth, random_state=0)).fit(X_train, y_train)
    a, b = (roc_auc_score(t, tree.predict_proba(d)[:, 1]) for d, t in ((X_train, y_train), (X_val, y_val)))
    print(f"{depth!s:5}  {a:.3f}  {b:.3f}")
```

```text
depth  train  validation
1      0.656  0.644
3      0.740  0.725
5      0.795  0.721
8      0.899  0.648
12     0.977  0.604
None   1.000  0.593
```

- **Too simple** (depth 1): bad on both. That's **underfitting**.
- **Right** in the middle: the best value on the validation data.
- **Too complex** (no limit): perfect on the training data, much worse on new ones. That's **overfitting**.

Against overfitting: more data, a simpler model, regularisation ([2: Linear and logistic regression](02_linear_models.md)), fewer features, stopping earlier.

```text
quality
  |                         ________----------    training: knows everything by heart
  |               ____-----'
  |          __---'___________
  |       _--'---'            ---____             validation: new data
  |     _-'                          ---____
  |    '
  +------------------|--------------------------> power of the model (depth of the tree)
     too simple      best         too powerful
```

**How to read this diagram**

To the right, the model gets more and more powerful, and upwards it gets better. There are two curves.

1. **Training:** it keeps on rising. A powerful enough model knows all the examples by heart in the end.
2. **Validation, so new data:** it rises at first and then **falls**.
3. **On the left,** both are low. The model is too simple and hasn't even understood the training data. That's underfitting.
4. **On the right,** they're far apart. It has learned the chance details of the examples, and these don't exist in new data. That's overfitting.
5. **The best place** is where the validation curve is at its highest.

So never judge a model by its training number. The distance between the two curves tells you more than either of them alone.

## 8. Data leakage: too good to be true

**Leakage** means: the model sees something during training that it won't have in operation. The numbers are wonderful, and in reality it fails.

```python
leaky = X.assign(manager_reply_minutes=np.where(y == 1, rng.exponential(60, n), 0))       # only exists after the escalation!
a, b, c, d = train_test_split(leaky, y, test_size=0.2, stratify=y, random_state=0)
from sklearn.ensemble import HistGradientBoostingClassifier
cheat = HistGradientBoostingClassifier(random_state=0).fit(a.drop(columns="plan"), c)
print("ROC AUC with leakage:", round(roc_auc_score(d, cheat.predict_proba(b.drop(columns="plan"))[:, 1]), 3))
```

```text
ROC AUC with leakage: 1.0
```

The column `manager_reply_minutes` is only filled in **after** the escalation. The model has the answer in the question. Other typical ways:

- **Preprocessing before splitting:** mean value or vocabulary calculated from all the data. The pipeline prevents this, because it only learns from the training part.
- **Duplicates** in training and test.
- **The same person or the same document** in both.
- **The future:** "purchases in the next 30 days" as a feature.
- With LLMs: the test questions were already in the training data of the model (**contamination**).

Ask for each feature: **would I have known this value at the moment of the prediction?** And be suspicious of every surprisingly good result.

## 9. The end: once onto the test data

You've decided on the logistic regression. Now, and only now:

```python
final = make_pipeline(prepare, LogisticRegression(max_iter=1000)).fit(X_rest, y_rest)     # training + validation
print("test ROC AUC:", round(roc_auc_score(y_test, final.predict_proba(X_test)[:, 1]), 3))

import joblib
joblib.dump(final, "/tmp/escalation.joblib")          # preprocessing and model together
print(joblib.load("/tmp/escalation.joblib").predict_proba(pd.DataFrame([{"hours_open": 40, "messages": 9, "customer_years": 1, "plan": "enterprise", "negative_words": 4}]))[0, 1].round(2))
```

```text
test ROC AUC: 0.807
0.96
```

If this value is much worse than on the validation data, don't go back and adjust until it fits. Then the test data would be used up. Find out why, and get new ones.

Only load `joblib` files from yourself: like pickle, they can execute code when loading. Also save the version of scikit-learn.

In operation, the world changes: new plans, new products, other customers. So you keep measuring ([Model Monitoring and SageMaker Pipelines](../../12_aws/topic_07_sagemaker/32_sagemaker_operations.md)).

## How an AI Engineer uses this

The support team asks for "an AI that recognises angry customers". A colleague suggests sending each ticket to an LLM. 60,000 a month, a large prompt, 400 dollars, and 2 seconds each.

You ask first what they'd do with it: "Call the ones most at risk each morning. We manage 20 calls a day." So it isn't about "angry or not", but about a **ranking**.

You take three months of old tickets, build the model from this sub-topic in one afternoon, plus one feature that comes from a small LLM: a mood from 1 to 5. The result, tested on the following month: among the top 20 per day, 13 really escalate. With the previous rule, it was 6, and with the LLM alone 9.

Costs: 3 dollars a month. The LLM supplies **one feature**, and the small model decides. This combination is very often better than either of them alone.

## Common mistakes

- No baseline, and therefore no idea whether 90% is good.
- Calculating a mean value or scale on all the data before splitting.
- Splitting at random although time plays a role.
- Looking at the test data again and again.
- Believing a result that's too good.
- An LLM for a table with numbers.

## Interview questions with answers

**Question 1: What's data leakage, and how do you find it?**

**Answer:** The model gets information during training or testing that it won't have at the moment of the prediction. Examples are columns that are only filled in after the event, preprocessing with all the data, or the same customer in training and test. I find it by asking for each feature when it comes into existence, by becoming suspicious of values that are too good, and by looking at which feature dominates. To prevent it: split first, everything in a pipeline, split by time or by group.

**Why it matters:** It's the most frequent reason why models that shone in the test fail in operation.

**Real example:** An AUC of 0.99. The most important feature was the number of the queue. Escalated tickets got a new one.

**Follow-up:** What does it look like with LLMs? **Answer:** Known test questions can be contained in the training data. So I trust my own, unpublished questions more than public rankings.

---

**Question 2: Your model has 99% on the training data and 78% on the validation data. What do you do?**

**Answer:** That's overfitting. First I check that there's no leakage and that both parts come from the same distribution. Then I make the model simpler or regularise more, look at whether more data would help (with a learning curve), and remove features that only carry noise. I compare with the baseline, because perhaps 78% is already good. And I don't touch the test data while doing so.

**Why it matters:** The interviewer wants to hear an order and not only the word.

**Real example:** Limiting the depth of the trees brought the training value down to 86% and the validation value up to 83%.

**Follow-up:** And if both are bad? **Answer:** Underfitting: a more powerful model, better features. Or the answer isn't in the data at all.

### More questions, short answers

1. **Classification or regression?** Category or number.
2. **Why validation and test data?** With one you choose, with the other you check once.
3. **What does a pipeline do?** It bundles preprocessing and model, and prevents leakage.
4. **What does `stratify` do?** The same shares of the classes in all parts.

## Quick revision

- Question, data, split, baseline, train, validate, once test.
- Gap between training and validation = overfitting.
- For each feature: did I know it at that time?
- Everything in a pipeline.
- Too good to be true usually isn't.

## Quick self-check

1. You scale all the data and then split. What's the problem?
2. 3% of transactions are fraud. Your model has an accuracy of 97%. Good?
3. You predict cancellations. May the feature "number of calls to the cancellation hotline" be used?

<details>
<summary>Answers</summary>

1. The mean value contains information from the test data. Usually a small leak, but an unnecessary one.
2. That's what "always no" also achieves. You need recall and precision.
3. It depends on the moment. If they call before the prediction, yes. If the call is the cancellation itself, it's leakage.

</details>

## Resources

- [scikit-learn: user guide](https://scikit-learn.org/stable/user_guide.html): explains methods and pitfalls very well
- [Google: machine learning crash course](https://developers.google.com/machine-learning/crash-course): free, with exercises
- [scikit-learn: common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html): leakage with examples

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Machine learning foundations.

**Previous:** [Azure and Google Cloud, If You Know AWS (AWS for AI engineering)](../../12_aws/topic_09_production_architecture/43_azure_and_google_cloud.md) · **Next:** [2: Linear and logistic regression](02_linear_models.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2013_ml_and_deep_learning/topic_01_ml_foundations/01_ml_workflow.md)*
