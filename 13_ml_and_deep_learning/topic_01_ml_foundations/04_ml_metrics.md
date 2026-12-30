# 4: Metrics and validation

**[Topic 1: Machine learning foundations](../README.md#topic-1-machine-learning-foundations)** · **Sub-topic 4 of 11** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [3: Decision trees, forests and XGBoost](03_trees_and_boosting.md) · **Next:** [5: Clustering and dimension reduction](05_unsupervised_learning.md)

---

## Overview

"The model has 95%" says nothing as long as you don't know 95% of what. In this sub-topic, you learn the numbers with which classification and forecasts are measured, which one fits which question, and how certain you can be of them. They're the same numbers with which you judge retrieval, guardrails and LLM judges.

**After this sub-topic you can**

- read a confusion matrix and calculate everything else from it
- choose between precision and recall according to the damage
- use ROC AUC and PR AUC correctly
- check whether probabilities are honest (calibration)
- estimate with cross-validation how much a value varies

**Why an AI Engineer needs it:** a guardrail that blocks 99% of attacks sounds good. If it also blocks 3% of the honest questions and only one in 1,000 questions is an attack, then 97% of all blocked people are innocent. Whoever can calculate this builds better products.

## 1. The confusion matrix

A guardrail checks 10,000 questions, 100 of them attacks:

```python
import numpy as np

TP, FN = 90, 10            # attacks: recognised, missed
FP, TN = 300, 9600         # honest ones: wrongly blocked, let through

accuracy = (TP + TN) / (TP + TN + FP + FN)
precision = TP / (TP + FP)
recall = TP / (TP + FN)
f1 = 2 * precision * recall / (precision + recall)
print(f"accuracy {accuracy:.3f}  precision {precision:.3f}  recall {recall:.3f}  F1 {f1:.3f}")
print("doing nothing has an accuracy of", (TN + FP) / 10_000)
```

```text
accuracy 0.969  precision 0.231  recall 0.900  F1 0.367
doing nothing has an accuracy of 0.99
```

| | Recognised as an attack | Let through |
|---|---|---|
| **Really an attack** | TP 90 (right) | FN 10 (missed) |
| **Honest** | FP 300 (false alarm) | TN 9,600 (right) |

- **Precision**: of those that I report, how many are right? Here only 23%.
- **Recall**: of those that exist, how many do I find? Here 90%.
- **F1**: the harmonic mean, high only if both are high.
- **Accuracy**: how many are right overall? 96.9%, and yet doing nothing would have 99%.

So the accuracy of this guardrail is **worse than none at all**. Whether it's useful nevertheless depends on what a missed attack costs.

```text
100 attacks                [ recognised 90                                   | missed 10 ]
                             recall: 90 of 100 attacks       = 0.90

390 were blocked           [ attacks 90 | honest questions 300                           ]
                             precision: 90 of 390 blocked    = 0.23
```

**How to read this diagram**

A filter is supposed to block attacks. There are 100 attacks among many honest questions. The two halves look at it from two sides.

1. **From the attacks (recall):** 90 of the 100 were recognised, and 10 got through. That's 0.90, and it sounds excellent.
2. **From the blocked ones (precision):** 390 questions were blocked. Only 90 of them were really attacks. The other 300 were honest people. That's 0.23.

So more than three quarters of those who were blocked hadn't done anything wrong. With only the first number, you'd have praised the filter.

Look at where the 90 are in both lines. They're the same 90. Only what they're divided by is different: once by all the real attacks, and once by all the alarms.

## 2. Precision or recall?

```mermaid
flowchart TD
    A["What's worse?"] -->|"missing a case"| R["Recall<br/>illness, fraud, legal deadlines"]
    A -->|"a false alarm"| P["Precision<br/>automatic blocking, deleting emails"]
    A -->|"both cost something"| C["Calculate the costs<br/>and choose the threshold"]
```

**How to read this diagram**

You can't have everything. So ask first which mistake is worse for you.

1. **Missing a case is worse:** then pay attention to the recall. With an illness, one examination too many is better than one patient overlooked.
2. **A false alarm is worse:** then pay attention to the precision. If an email is deleted automatically, it had better really be spam.
3. **Both cost something:** calculate it. If a missed fraud costs 5,000 rupees on average and a check 50, then 100 false alarms are as expensive as one missed case. From this, you get the best threshold.

It's best to have this conversation with the people who use the result, and before you train. They know what a mistake costs.

With the threshold, you exchange one for the other: stricter means fewer false alarms and more missed cases. A model has a **curve** and not one value:

```python
rng = np.random.default_rng(0)
truth = np.r_[np.ones(100), np.zeros(9900)].astype(int)
score = np.r_[rng.normal(2.6, 1, 100), rng.normal(0, 1, 9900)]

print("threshold  flagged  precision  recall")
for t in (1, 2, 3, 4):
    flagged = score >= t
    tp = (flagged & (truth == 1)).sum()
    print(f"{t:9}  {flagged.sum():7}  {tp / flagged.sum():9.2f}  {tp / 100:6.2f}")
```

```text
threshold  flagged  precision  recall
        1     1688       0.06    0.98
        2      294       0.24    0.72
        3       45       0.78    0.35
        4       11       1.00    0.11
```

In a real product, you often use **two** thresholds: above the high one, automatic, between the two, a person looks at it, below, let through.

## 3. ROC AUC and PR AUC

If you'd like to compare two models without deciding on a threshold:

- **ROC AUC**: the probability that a randomly chosen positive case gets a higher value than a random negative one.
- **PR AUC** (average precision): summarises precision over all recall values. Its value for guessing is the share of the positive cases, here 0.01.

```python
from sklearn.metrics import average_precision_score, roc_auc_score

pairs = rng.integers(0, 100, 50_000), rng.integers(100, 10_000, 50_000)
print("ROC AUC", round(roc_auc_score(truth, score), 3), "| by hand with pairs:", (score[pairs[0]] > score[pairs[1]]).mean().round(3))
print("PR AUC ", round(average_precision_score(truth, score), 3))
```

```text
ROC AUC 0.975 | by hand with pairs: 0.976
PR AUC  0.582
```

An ROC AUC of 0.975 looks brilliant, and still the PR AUC is much lower. **With rare cases, look at PR AUC**, or directly at the question that counts: "How many of the 50 that we check per day are right?" (precision at 50).

## 4. Several classes

With 9 departments, there's a 9 x 9 matrix. Its most valuable use: what's confused with what?

```python
from sklearn.metrics import classification_report, confusion_matrix

names = ["billing", "login", "feature"]
real = ["billing"] * 50 + ["login"] * 40 + ["feature"] * 10
said = ["billing"] * 47 + ["login"] * 3 + ["login"] * 38 + ["billing"] * 2 + ["billing"] * 6 + ["feature"] * 4
print(confusion_matrix(real, said, labels=names))
print(classification_report(real, said, digits=2))
```

```text
[[47  3  0]
 [ 2 38  0]
 [ 6  0  4]]
              precision    recall  f1-score   support

     billing       0.85      0.94      0.90        50
     feature       1.00      0.40      0.57        10
       login       0.93      0.95      0.94        40

    accuracy                           0.89       100
   macro avg       0.93      0.76      0.80       100
weighted avg       0.90      0.89      0.88       100
```

`feature` is only recognised in 4 of 10 cases, and usually lands in `billing`. In the accuracy of 0.89, that can't be seen.

- **macro avg**: each class counts the same. Shows weak small ones.
- **weighted avg**: each class counts by its size.

## 5. Are the probabilities right?

If the model says "80%" for 100 cases, around 80 of them should be right. Then it's **calibrated**. It matters if you base decisions or prices on the number:

```python
true_p = rng.random(20_000)
outcome = rng.random(20_000) < true_p
overconfident = np.clip(true_p + (true_p - 0.5) * 0.6, 0.01, 0.99)

for name, p in (("honest", true_p), ("overconfident", overconfident)):
    row = [f"{outcome[(p >= lo) & (p < lo + 0.2)].mean():.2f}" for lo in (0, 0.2, 0.4, 0.6, 0.8)]
    print(f"{name:14} said ~0.1 ~0.3 ~0.5 ~0.7 ~0.9, was: {' '.join(row)}")
print("AUC the same:", round(roc_auc_score(outcome, true_p), 3), round(roc_auc_score(outcome, overconfident), 3))
```

```text
honest         said ~0.1 ~0.3 ~0.5 ~0.7 ~0.9, was: 0.11 0.30 0.51 0.70 0.90
overconfident  said ~0.1 ~0.3 ~0.5 ~0.7 ~0.9, was: 0.16 0.38 0.51 0.63 0.84
AUC the same: 0.829 0.825
```

Both have practically the same AUC, because it only looks at the order. But where the second one says 0.9, it's right less often. Boosting models and neural networks are often too certain. `CalibratedClassifierCV` corrects it. **And with LLMs, "how certain are you, from 0 to 100?" isn't a calibrated probability**, as long as you haven't checked it.

## 6. Metrics for numbers

For forecasts (regression):

```python
actual = np.array([100, 120, 90, 110, 400])
forecast = np.array([110, 115, 95, 100, 200])
error = forecast - actual
print("MAE ", np.abs(error).mean(), "| RMSE", np.sqrt((error ** 2).mean()).round(1),
      "| median", np.median(np.abs(error)), "| MAPE", (np.abs(error) / actual).mean().round(3), "| bias", error.mean())
```

```text
MAE  46.0 | RMSE 89.7 | median 10.0 | MAPE 0.158 | bias -40.0
```

- **MAE**: average error, in the same unit. Easy to explain.
- **RMSE**: large errors count more. If it's much higher than the MAE, there are outliers. Here, it's the 400.
- **MAPE**: in percent. Misleading with values near 0.
- **Bias**: too high or too low on average?
- **R squared**: share of the variation that's explained. 1 is perfect, 0 is as good as always the average.

Compare with a simple forecast: "tomorrow like today", "this Monday like last Monday". Surprisingly many models lose against it.

## 7. Cross-validation

One split is one throw of the dice. With **k-fold cross-validation**, you divide the data into five parts, train five times on four of them, and test on the fifth each time:

```python
from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score

X, y = make_classification(600, 20, n_informative=5, weights=[0.8], flip_y=0.1, random_state=1)
values = cross_val_score(LogisticRegression(max_iter=1000), X, y, scoring="roc_auc", cv=StratifiedKFold(5, shuffle=True, random_state=0))
print(values.round(3), f"mean {values.mean():.3f} +- {values.std():.3f}")
```

```text
[0.797 0.774 0.804 0.795 0.745] mean 0.783 +- 0.021
```

The same model, between the worst and the best part several points of difference. If someone says "my new version is one point better", you now know what to ask.

- **Time series**: `TimeSeriesSplit`, always train on the past.
- **Groups** (several rows per customer): `GroupKFold`.
- With lots of data, one split is enough.

```text
round 1    [ TEST  ][ train ][ train ][ train ][ train ]     0.797
round 2    [ train ][ TEST  ][ train ][ train ][ train ]     0.774
round 3    [ train ][ train ][ TEST  ][ train ][ train ]     0.804
round 4    [ train ][ train ][ train ][ TEST  ][ train ]     0.795
round 5    [ train ][ train ][ train ][ train ][ TEST  ]     0.745
                                                    mean     0.783
```

**How to read this diagram**

All the data are divided into five equal parts. Then the training is repeated five times.

1. **Round 1:** the first part is for testing, and the other four are for training. Result: 0.797.
2. **Round 2:** now the second part is for testing.
3. **And so on,** until each part has been the test once.
4. **At the end,** the average is formed: 0.783.

Look at the numbers on the right: they lie between 0.745 and 0.804. If you'd only tested once, you might have got either of them by chance. Now you know both the average and how much it varies.

So if a new model has 0.79, this is no real improvement. It's worth it above all with little data. With millions of rows, one split is enough, because five trainings would be too expensive.

## 8. Imbalanced data

1% fraud, 99% ordinary. What helps, in this order:

1. The **right metric** (PR AUC, recall at a fixed precision).
2. The **threshold** according to costs ([2](02_linear_models.md#7-the-threshold)).
3. **Weights**: `class_weight="balanced"`. Changes the probabilities, so calibrate afterwards.
4. **More positive examples**, really collected.
5. Artificial ones (SMOTE): often recommended, rarely better. Only in the training part, never before the split.

**Important:** never "balance" the test data. They have to look like reality, or your precision is invented:

```python
def precision_at(share, recall=0.9, false_alarm_rate=0.03):
    return recall * share / (recall * share + false_alarm_rate * (1 - share))

for share in (0.5, 0.1, 0.01, 0.001):
    print(f"share of attacks {share:5}: precision {precision_at(share):.2f}")
```

```text
share of attacks   0.5: precision 0.97
share of attacks   0.1: precision 0.77
share of attacks  0.01: precision 0.23
share of attacks 0.001: precision 0.03
```

The same guardrail. In the balanced test: 97% precision. In reality with one in a thousand: 3%. That's the **base rate fallacy**, and it's in many advertising brochures.

## How an AI Engineer uses this

A provider offers a detector for prompt injection: "99% accuracy!" Your boss would like to buy it.

You ask for the confusion matrix. It was measured on 1,000 attacks and 1,000 honest questions: recall 99%, false alarm rate 1%. You calculate for your product: 200,000 questions a day, around 50 attacks.

- Recognised: 49 or 50 attacks. Very good.
- Wrongly blocked: 1% of 199,950 = **2,000 honest people, every day**.
- Precision: 2.4%.

Then you test with your own questions. The false alarm rate is 4%, because in your product, people often ask about "instructions" and "system".

Your suggestion: don't block, but use it as a signal. If the detector reports something, the assistant may no longer use tools that change something in this conversation ([Prompt injection and AI risks](../../10_auth_and_ai_security/topic_03_api_and_ai_security/11_prompt_injection.md)). An honest person hardly notices that. An attacker is stopped nevertheless.

## Common mistakes

- Accuracy with rare cases.
- F1 without asking whether both kinds of mistakes are equally bad.
- A balanced test dataset.
- Comparing two models by a difference that's within the variation.
- Treating scores as probabilities.
- Choosing the threshold on the test data.

## Interview questions with answers

**Question 1: Explain precision and recall with an example. Which one matters more?**

**Answer:** Precision: how many of my reports are right. Recall: how many of the real cases I find. For a search for legal deadlines in contracts, recall matters more, because an overlooked deadline is expensive and a false report only costs a look. For automatically blocking accounts, precision matters more. With the threshold, I exchange one for the other. The best way is to put a price on both mistakes and calculate the cheapest threshold.

**Why it matters:** The most frequent metric question. What counts is the reason, not the definition.

**Real example:** For the deadlines, we chose a threshold with 98% recall and 35% precision. The lawyers were happy, because they check 40 places instead of 900 pages.

**Follow-up:** Can you increase both? **Answer:** Not with the threshold, only with a better model or better data.

---

**Question 2: Your model has a ROC AUC of 0.96, and the department says it's useless. How can that be?**

**Answer:** Probably the cases are very rare. ROC AUC measures the order against all negatives and hardly notices many false alarms. If one in a thousand is positive, 95 of 100 reports can still be wrong. I'd look at the PR AUC and at precision for the number that the department can check per day. Other possibilities: the threshold is wrong, the test data were balanced, or there was leakage.

**Why it matters:** It shows whether you connect a metric with its use.

**Real example:** Of 50 reports a day, 4 were right. With an additional feature it became 19, while the ROC AUC only rose from 0.96 to 0.97.

**Follow-up:** Which metric would you agree on with the department? **Answer:** "Hits among the 50 per day", because it says exactly what they experience.

### More questions, short answers

1. **When MAE, when RMSE?** RMSE if large errors are particularly bad.
2. **What does k-fold cross-validation bring?** A more stable value and an idea of the variation.
3. **What's calibration?** 80% really means 80%.
4. **Macro or weighted average?** Macro if small classes are equally important.

## Quick revision

```text
precision = TP / (TP + FP)     of my reports, how many are right
recall    = TP / (TP + FN)     of the real ones, how many found
F1        = harmonic mean
```

- Rare cases: PR AUC, precision at k, never accuracy.
- Threshold by costs, on validation data.
- Test data like reality.
- Always look at the variation as well.

## Quick self-check

1. 8 reports, 6 of them right, 12 real cases. Precision and recall?
2. You lower the threshold. What happens to recall?
3. Why is a detector with a false alarm rate of 1% a problem with 200,000 honest questions a day?

<details>
<summary>Answers</summary>

1. 6/8 = 0.75 and 6/12 = 0.5.
2. It rises or stays the same. Precision usually falls.
3. 2,000 honest people are blocked every day.

</details>

## Resources

- [scikit-learn: model evaluation](https://scikit-learn.org/stable/modules/model_evaluation.html): all metrics with formulas
- [Google: classification metrics](https://developers.google.com/machine-learning/crash-course/classification): short and with exercises
- [StatQuest: ROC and AUC](https://www.youtube.com/watch?v=4jRBRDbJemM): explained with pictures

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Machine learning foundations.

**Previous:** [3: Decision trees, forests and XGBoost](03_trees_and_boosting.md) · **Next:** [5: Clustering and dimension reduction](05_unsupervised_learning.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2013_ml_and_deep_learning/topic_01_ml_foundations/04_ml_metrics.md)*
