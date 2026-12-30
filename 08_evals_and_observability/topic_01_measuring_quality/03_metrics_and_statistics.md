# 3: Metrics and the statistics you need

**[Topic 1: Measuring quality](../README.md#topic-1-measuring-quality)** · **Sub-topic 3 of 9** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [2: Building evaluation datasets](02_eval_datasets.md) · **Next:** [4: LLM as a judge](04_llm_as_judge.md)

---

## Overview

A result such as "82 percent" is only the beginning. 82 percent of what? How certain is this with 50 cases? And is 85 percent really better, or only luck? This sub-topic brings the few measures and the little statistics that you need every week for this. If you've worked with data before, you know some of it already. New is how it's applied to AI features.

**After this sub-topic you can**

- choose the right measure for a task: accuracy, precision, recall, F1
- report waiting times with percentiles
- calculate a confidence interval and explain it to somebody without statistics
- decide whether version B is really better
- estimate how many cases you need

**Why an AI Engineer needs it:** the most expensive mistake is to spend a week on an improvement that never was one. And in interviews, precision and recall are asked nearly every time.

## 1. Four numbers behind everything

Example: a model decides whether an email is a complaint. There are four possibilities:

| | Really a complaint | Really not a complaint |
|---|---|---|
| **Model says complaint** | True positive (TP) | False positive (FP): false alarm |
| **Model says no** | False negative (FN): overlooked | True negative (TN) |

```python
def counts(truth: list[bool], predicted: list[bool]) -> dict[str, int]:
    pairs = list(zip(truth, predicted))
    return {"tp": sum(t and p for t, p in pairs), "fp": sum(not t and p for t, p in pairs),
            "fn": sum(t and not p for t, p in pairs), "tn": sum(not t and not p for t, p in pairs)}

def scores(c: dict[str, int]) -> dict[str, float]:
    precision = c["tp"] / (c["tp"] + c["fp"]) if c["tp"] + c["fp"] else 0.0
    recall = c["tp"] / (c["tp"] + c["fn"]) if c["tp"] + c["fn"] else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"accuracy": (c["tp"] + c["tn"]) / sum(c.values()), "precision": precision, "recall": recall, "f1": f1}

truth = [True] * 10 + [False] * 190
careful = [True] * 6 + [False] * 4 + [False] * 190
generous = [True] * 9 + [False] * 1 + [True] * 21 + [False] * 169
never = [False] * 200
for name, predicted in (("careful", careful), ("generous", generous), ("never", never)):
    print(f"{name:9}", {k: round(v, 2) for k, v in scores(counts(truth, predicted)).items()})
```

```text
careful   {'accuracy': 0.98, 'precision': 1.0, 'recall': 0.6, 'f1': 0.75}
generous  {'accuracy': 0.89, 'precision': 0.3, 'recall': 0.9, 'f1': 0.45}
never     {'accuracy': 0.95, 'precision': 0.0, 'recall': 0.0, 'f1': 0.0}
```

Look at the last row. A program that **always** says "no" has an accuracy of 95 percent, because only 5 percent are complaints. So accuracy is worthless when one group is much more frequent.

- **Precision:** of those reported, how many are right? "Can I trust an alarm?"
- **Recall:** of the real ones, how many were found? "How much do I overlook?"
- **F1:** one number for both. It's only high if both are high.

Which one matters depends on the consequences:

| Task | More important | Why |
|---|---|---|
| Finding complaints that a person then reads | Recall | One email read too many costs 10 seconds |
| Automatically deleting spam | Precision | An important email that was deleted is worse than spam |
| Finding attacks on a chatbot | Both, with a balance | Too strict annoys users, too loose is dangerous |
| Searching for passages before the reranker | Recall | The reranker sorts out what doesn't fit |

If you raise one, the other usually falls. By moving the limit, you choose the point:

```python
model_scores = [0.95, 0.91, 0.85, 0.80, 0.72, 0.66, 0.58, 0.41, 0.30, 0.12]
is_complaint = [True, True, False, True, True, False, True, False, False, False]
for limit in (0.9, 0.7, 0.5):
    s = scores(counts(is_complaint, [x >= limit for x in model_scores]))
    print(limit, f"precision {s['precision']:.2f}, recall {s['recall']:.2f}")
# 0.9 precision 1.00, recall 0.40
# 0.7 precision 0.80, recall 0.80
# 0.5 precision 0.71, recall 1.00
```

```text
                        really a complaint       really not one

model says "yes"        hit (TP)                 false alarm (FP)      --> precision: how many of the
                                                                           alarms are right? TP / (TP + FP)
model says "no"         missed (FN)              right, quiet (TN)

                          |
                          v
        recall: how many of the real ones were found? TP / (TP + FN)
```

**How to read this diagram**

Imagine a model that recognises complaints. The columns show what's **really** the case, and the rows what the **model says**.

1. **Hit (TP):** a real complaint, and it was recognised.
2. **False alarm (FP):** not a complaint, but the model says yes.
3. **Missed (FN):** a real complaint that nobody noticed.
4. **Right, quiet (TN):** not a complaint, and the model stays quiet.

Now the two numbers. **Precision** looks along the upper row: of all the alarms, how many are right? **Recall** looks down the left column: of all the real complaints, how many were found?

Which one is more important depends on which mistake is worse. If a missed complaint costs a customer, take care of the recall and accept a few false alarms.

## 2. More than two classes

When sorting into 12 departments, you calculate precision and recall for each one. Then there are two ways of taking an average. **Macro** gives each class the same weight, so small classes count fully. **Micro** counts each case the same, so large classes dominate. Report macro if small classes are important, and always look at the table of confusions:

```python
from collections import Counter

real = ["billing"] * 6 + ["login"] * 4 + ["refund"] * 3
guess = ["billing"] * 5 + ["refund"] + ["login"] * 4 + ["billing"] * 2 + ["refund"]
confusion = Counter(zip(real, guess))
for (r, g), n in sorted(confusion.items()):
    if r != g:
        print(f"{n}x really {r}, recognised as {g}")
# 1x really billing, recognised as refund
# 2x really refund, recognised as billing
```

"Refund and billing are confused" is a sentence you can work with. "Macro F1 is 0.78" isn't.

## 3. Average, median and percentiles

Waiting times and costs have a few very high values. The average then describes nobody:

```python
import math

seconds = [1.1, 1.2, 1.2, 1.3, 1.3, 1.4, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0, 2.1, 2.3, 2.6, 3.0, 4.2, 9.5, 31.0]

def percentile(values: list[float], p: float) -> float:
    ordered = sorted(values)
    return ordered[max(0, math.ceil(p / 100 * len(ordered)) - 1)]

print(f"average {sum(seconds) / len(seconds):.1f}, p50 {percentile(seconds, 50)}, p90 {percentile(seconds, 90)}, p95 {percentile(seconds, 95)}")
# average 3.7, p50 1.7, p90 4.2, p95 9.5
```

**p50** (the median): half are faster. **p95**: 95 percent are faster, and 1 in 20 waits longer. Somebody who sends 20 messages a day therefore experiences the p95 every day. That's why goals are written like this: "p95 below 4 seconds".

Percentiles must not be averaged. The p95 of the whole day isn't the average of 24 hourly p95 values. Calculate it from the raw data.

## 4. How certain is my number?

41 of 50 cases are right, so 82 percent. With another 50 cases, it could be 76 or 88. A **confidence interval** says how large this uncertainty is. For shares, the Wilson interval is a good choice:

```python
def wilson(right: int, n: int, z: float = 1.96) -> tuple[float, float]:
    p = right / n
    middle = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return round(middle - half, 3), round(middle + half, 3)

for n in (20, 50, 200, 1000):
    print(n, wilson(round(0.82 * n), n))
```

```text
20 (0.584, 0.919)
50 (0.692, 0.902)
200 (0.761, 0.867)
1000 (0.795, 0.843)
```

With 50 cases, "82 percent" honestly means "somewhere between 69 and 90". For four times as many cases, the interval only becomes half as wide.

How to explain it to your manager: "In the test, it was 82 percent. The true value is probably between 69 and 90. If we want to know it more exactly, we need 200 cases."

And if there were 0 mistakes in 100 cases? Then the rate isn't 0. As a rule of thumb, the upper limit is 3 divided by the number, here 3 percent (**rule of three**). For "it never reveals another customer's data", 100 successful tests are therefore not enough. You need a barrier in the code.

```text
82 percent right, but how certain is that?

  50 cases     |----------------[ 82 ]---------------|
 200 cases             |--------[ 82 ]-------|
1000 cases                  |---[ 82 ]--|

Four times as many cases make the range half as wide.
```

**How to read this diagram**

You've measured 82 percent. The line shows in which range the true value probably lies, depending on how many cases you've tested.

1. **50 cases:** the range is very wide, about from 70 to 90 percent.
2. **200 cases:** about half as wide.
3. **1,000 cases:** narrow, only two or three points to each side.

So 82 percent from 50 cases doesn't mean much. If version B has 86 percent with the same 50 cases, the two ranges overlap nearly completely, and you can't say that B is better.

Four times as many cases make the range half as wide. That's why the first 200 cases bring a lot, and the step from 1,000 to 4,000 is hardly worth it. Always give the number of cases together with a percentage.

## 5. How many cases do you need?

It depends on how small the difference is that you want to recognise:

```python
def cases_needed(old: float, new: float) -> int:
    """Per version, for 80 percent chance of finding the difference, at 5 percent false alarms."""
    average = (old + new) / 2
    top = 1.96 * math.sqrt(2 * average * (1 - average)) + 0.84 * math.sqrt(old * (1 - old) + new * (1 - new))
    return math.ceil((top / (new - old)) ** 2)

for old, new in ((0.70, 0.90), (0.80, 0.90), (0.80, 0.85), (0.80, 0.82)):
    print(f"{old:.0%} -> {new:.0%}: {cases_needed(old, new)}")
```

```text
70% -> 90%: 62
80% -> 90%: 199
80% -> 85%: 905
80% -> 82%: 6032
```

This is calculated for two **different** groups of cases, as in an A/B test ([9: A/B tests and user feedback](../topic_03_evals_in_production/09_ab_tests_and_feedback.md)). In evals, you have an advantage: both versions answer the **same** cases. Then you need far fewer.

## 6. Is B really better than A?

Because both versions answer the same cases, only those count in which they **differ**. Example with 100 cases: 70 are right in both, 15 wrong in both. In 11, only B is right, and in 4, only A.

A: 74 percent. B: 81 percent. Is it luck? If both were equally good, the 15 differing cases would be divided like a coin toss. How often does a coin show 11 or more times the same side in 15 tosses?

```python
def sign_test(only_a: int, only_b: int) -> float:
    n, more = only_a + only_b, max(only_a, only_b)
    one_side = sum(math.comb(n, k) for k in range(more, n + 1)) / 2 ** n
    return round(min(1.0, 2 * one_side), 3)

print(sign_test(4, 11), sign_test(2, 13), sign_test(8, 22))      # 0.118 0.007 0.016
```

The result is the **p-value**: the probability of seeing such a difference, or a larger one, if there's really none. 0.118 means: this happens by chance in about 1 of 8 comparisons. That's not enough. Usually, one demands less than 0.05. This is the exact form of the **McNemar test**.

The bootstrap is an alternative that works with every measure, also with points from a judge or with costs. You draw cases with replacement again and again, and look at how much the difference varies:

```python
import random

a = [1] * 70 + [0] * 15 + [0] * 11 + [1] * 4
b = [1] * 70 + [0] * 15 + [1] * 11 + [0] * 4

def bootstrap(a: list[float], b: list[float], rounds: int = 5000, seed: int = 0) -> tuple[float, float]:
    rng, n = random.Random(seed), len(a)
    difference = [y - x for x, y in zip(a, b)]
    means = sorted(sum(rng.choices(difference, k=n)) / n for _ in range(rounds))
    return round(means[int(0.025 * rounds)], 3), round(means[int(0.975 * rounds)], 3)

print(round(sum(b) / 100 - sum(a) / 100, 2), bootstrap(a, b))        # 0.07 (0.0, 0.15)
```

The result is a range for the difference: from 0 to 15 points. If it contains 0, "no difference" is still possible.

```mermaid
flowchart TD
    A["B is better than A by some points"] --> B{"Interval of the<br/>difference contains 0?"}
    B -->|"no"| C["Improvement.<br/>Read the broken cases, then take over"]
    B -->|"yes"| D{"Cheaper, faster<br/>or simpler?"}
    D -->|"yes"| E["Take over if nothing<br/>important is broken"]
    D -->|"no"| F["More cases, or drop it"]
```

**How to read this diagram**

B is better than A by some points. Before you're pleased, answer the questions from top to bottom.

1. **Does the interval of the difference contain 0?** An interval from -1 to +7 points means that B could also be worse. From +2 to +8, it's practically certain that it's better.
2. **It doesn't contain 0:** a real improvement. Still read the cases that are broken now, and then take it over.
3. **It contains 0:** you can't tell. Then ask whether B is cheaper, faster or simpler.
4. **Yes:** take it over if nothing important is broken. Equally good for half the price is a gain.
5. **No:** either test more cases or let it go.

The second question is often forgotten. Many good decisions are made because something is equally good but simpler.

## 7. The model isn't always the same

The same input can bring a different result the second time. If you run each case only once, part of the difference between A and B is simply this fluctuation. Let the case run several times:

```python
rng = random.Random(3)
true_rate = {"easy": 0.99, "medium": 0.80, "hard": 0.35}

def run_case(kind: str) -> bool:
    return rng.random() < true_rate[kind]

for kind in true_rate:
    print(kind, [sum(run_case(kind) for _ in range(5)) for _ in range(4)], "right of 5, four attempts")
```

```text
easy [5, 5, 4, 5] right of 5, four attempts
medium [5, 3, 3, 3] right of 5, four attempts
hard [1, 0, 0, 1] right of 5, four attempts
```

Look at the row "medium". Each attempt shows a different number, although nothing has changed. For important decisions, 3 to 5 runs per case are usual. Two different measures are possible then:

- **On average right:** "how often does it work?"
- **Right every time:** "can you rely on it?" With 80 percent per run, 5 times in a row only works in 33 percent of the cases (`0.8 ** 5`).

For an assistant that does something, the second number is the honest one ([6: Evaluating agents](../topic_02_evaluating_systems/06_agent_evaluation.md)).

## 8. Many comparisons, one lucky winner

You test 20 versions of a prompt with the same 50 cases and take the best. Even if all are equally good, one is ahead by chance:

```python
rng = random.Random(1)
results = [sum(rng.random() < 0.8 for _ in range(50)) / 50 for _ in range(20)]
print(f"true value of all: 0.80, best: {max(results):.2f}, worst: {min(results):.2f}")
# true value of all: 0.80, best: 0.88, worst: 0.70
```

The best one looks 8 points better than it is.

So check the winner once again with the test part, which you haven't used for choosing ([2](02_eval_datasets.md#5-dont-fool-yourself-separate-parts)). Its result there is the honest one, and nearly always lower.

## How an AI Engineer uses this

The question in the meeting: "The small model costs a twentieth. Is it good enough?" You have 300 cases, and both models answered all of them.

| | Large | Small |
|---|---|---|
| Right | 91.0 % | 88.3 % |
| Only this one right | 19 | 11 |
| p95 | 3.8 s | 1.1 s |
| Costs per 1,000 | 6.10 $ | 0.31 $ |

The difference is 2.7 points, and the test gives a p-value of about 0.2. So you can't prove that the small one is worse. You also can't claim that it's equally good. So you look at the groups: nearly all of the 19 cases are contracts with several conditions. Your suggestion: the small model for everything except contracts. The meeting takes ten minutes.

## Common mistakes

- Accuracy with unequal classes.
- Reporting averages of waiting times.
- Celebrating 2 points with 50 cases.
- Trying out until p falls below 0.05.
- "Not significant" understood as "equal".
- Forgetting how large the difference is. With 50,000 cases, 0.2 points are also significant, and don't matter to anybody.

## Interview questions with answers

**Question 1: Explain precision and recall with an example from an AI application.**

**Answer:** A filter for attacks on our chatbot. Precision: of the messages blocked, how many were really attacks? If it's low, we block honest customers. Recall: of the real attacks, how many did we catch? If it's low, attacks get through. With the limit, I move between the two. Because the filter isn't our only protection, we chose a point with high precision, and additionally limited what the tools are allowed to do. Accuracy would be useless: with 1 percent attacks, a filter that never blocks anything has 99 percent.

**Why it matters:** The definition alone is in every book. The interviewer wants to hear which one you'd choose and why.

**Real example:** Before the change of the limit, 40 honest customers were blocked every day. Afterwards 3, and one attack more per week came to the second barrier.

**Follow-up:** When is F1 the wrong measure? **Answer:** When the two kinds of mistakes have very different costs. Then I set a minimum for one and optimise the other.

---

**Question 2: Your new prompt has 84 percent instead of 80 on 100 cases. Do you take it?**

**Answer:** Not because of this number alone. Both ran on the same cases, so I look at those in which they differ. If the new one repaired 6 and broke 2, that can easily be chance, with a p-value of about 0.3. I read the broken ones, run each case several times, or add cases in the group I wanted to improve. If it's not more expensive and doesn't break anything important, I might take it anyway, but I don't sell it as an improvement of 4 points.

**Why it matters:** It shows care with numbers without paralysing the work.

**Real example:** After three "improvements" of 2 to 3 points each, a repeated measurement showed that we were exactly where we'd begun.

**Follow-up:** How many cases would you need? **Answer:** For 4 points at 80 percent, more than 1,000 per version with separate groups. With the same cases for both and few differences, a few hundred are often enough.

### More questions, short answers

1. **What's p95?** The value below which 95 percent of the measurements lie.
2. **What does a confidence interval say?** The range in which the true value probably lies.
3. **0 mistakes in 60 tests: what's the upper limit?** About 5 percent, by the rule of three.
4. **Macro or micro?** Macro if small classes are just as important.

## Quick revision

```text
precision = TP / (TP + FP)      trust in an alarm
recall    = TP / (TP + FN)      what was overlooked
F1        = both together
```

- p50 and p95 instead of the average.
- An interval with every rate.
- Same cases for A and B, count the differing ones.
- Several runs per case.
- Check the winner on the test part.

## Quick self-check

1. A model finds 45 of 50 fraud cases and additionally reports 155 honest ones. Precision and recall?
2. Why does 82 percent with 20 cases say almost nothing?
3. Two versions differ in 6 of 200 cases, 3 to 3. What do you conclude?

<details>
<summary>Answers</summary>

1. Precision 45 / 200 = 22.5 percent, recall 45 / 50 = 90 percent.
2. The interval reaches from about 58 to 92 percent.
3. No recognisable difference. Choose the cheaper or simpler one.

</details>

## Resources

- [scikit-learn: metrics](https://scikit-learn.org/stable/modules/model_evaluation.html): all measures with examples
- [Google: classification](https://developers.google.com/machine-learning/crash-course/classification): precision, recall and limits, interactive
- [Anthropic: a statistical approach to model evaluations](https://www.anthropic.com/research/statistical-approach-to-model-evals): statistics for evals

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Measuring quality.

**Previous:** [2: Building evaluation datasets](02_eval_datasets.md) · **Next:** [4: LLM as a judge](04_llm_as_judge.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2008_evals_and_observability/topic_01_measuring_quality/03_metrics_and_statistics.md)*
