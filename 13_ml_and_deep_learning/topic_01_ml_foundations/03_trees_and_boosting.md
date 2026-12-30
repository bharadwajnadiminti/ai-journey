# 3: Decision trees, forests and XGBoost

**[Topic 1: Machine learning foundations](../README.md#topic-1-machine-learning-foundations)** · **Sub-topic 3 of 11** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [2: Linear and logistic regression](02_linear_models.md) · **Next:** [4: Metrics and validation](04_ml_metrics.md)

---

## Overview

A decision tree asks one question after the other: "More than 5 messages? Yes. Enterprise customer? No." Hundreds of such trees together make up the strongest models for tables. If data consist of columns such as age, amount and category, **boosting** nearly always beats neural networks, and it trains in seconds.

**After this sub-topic you can**

- explain how a tree finds its questions
- distinguish bagging (random forest) and boosting
- train XGBoost with early stopping
- set the few settings that matter
- interpret feature importance with care

**Why an AI Engineer needs it:** much of the data in companies is in tables. For fraud, cancellation, forecasts and ranking, XGBoost or LightGBM are the standard. With reranking too, such models often combine the signals of vector search, keywords and freshness into one order.

## 1. How a tree learns

A tree looks for the question that separates the classes best. It tries all columns and all limits. "Best" means: afterwards, the groups are as pure as possible. One measure of it is **Gini impurity**: 0 if all are the same, 0.5 for half and half.

```python
import numpy as np
import pandas as pd

messages = np.array([1, 2, 2, 3, 4, 6, 7, 8, 9, 5])
escalated = np.array([0, 0, 0, 0, 0, 1, 1, 1, 0, 1])

def gini(y):
    p = y.mean() if len(y) else 0
    return 2 * p * (1 - p)

def split_quality(limit):
    left, right = escalated[messages <= limit], escalated[messages > limit]
    return (len(left) * gini(left) + len(right) * gini(right)) / len(escalated)

print("before:", gini(escalated).round(3))
for limit in (2, 4, 6, 8):
    print(f"messages <= {limit}: {split_quality(limit):.3f}")
```

```text
before: 0.48
messages <= 2: 0.343
messages <= 4: 0.160
messages <= 6: 0.419
messages <= 8: 0.444
```

The question "at most 4 messages?" makes the groups purest. On each side, the search begins again, until a limit is reached.

```python
from sklearn.tree import DecisionTreeClassifier, export_text

rng = np.random.default_rng(7)
n = 6000
df = pd.DataFrame({"hours_open": rng.gamma(2, 8, n), "messages": rng.poisson(4, n) + 1, "customer_years": rng.exponential(3, n),
                   "enterprise": (rng.random(n) < 0.3).astype(int), "negative_words": rng.poisson(1.2, n)})
risk = ((df.messages > 5) * (1.5 + 2 * (df.enterprise == 0)) + (df.negative_words >= 2) * (0.5 + 3 * df.enterprise)
        + (df.hours_open > 30) * 1.5 - 3.2)
y = (rng.random(n) < 1 / (1 + np.exp(-risk))).astype(int)
tree = DecisionTreeClassifier(max_depth=2).fit(df, y)
print(export_text(tree, feature_names=list(df.columns), show_weights=True))
```

```text
|--- messages <= 5.50
|   |--- negative_words <= 1.50
|   |   |--- weights: [2337.00, 124.00] class: 0
|   |--- negative_words >  1.50
|   |   |--- weights: [946.00, 309.00] class: 0
|--- messages >  5.50
|   |--- negative_words <= 1.50
|   |   |--- weights: [805.00, 736.00] class: 0
|   |--- negative_words >  1.50
|   |   |--- weights: [194.00, 549.00] class: 1
```

`weights` are the numbers of tickets without and with an escalation in this group. At the top left, 124 of 2,461 escalate, at the bottom right 549 of 743.

**Good about trees:** you can read them. They don't need scaling, they manage with categories and jumps, and they find **combinations**: "negative words are bad, but especially with enterprise customers." A linear model doesn't see that by itself.

**Bad:** a single tree is unstable. A few other rows, and it looks completely different. And without a limit, it learns everything by heart ([1](01_ml_workflow.md#7-overfitting)).

## 2. Many trees: two ideas

```mermaid
flowchart TD
    subgraph RF["Random forest (bagging)"]
        D1["random rows and columns"] --> T1["tree 1"]
        D1 --> T2["tree 2"]
        D1 --> T3["tree 3"]
        T1 --> V["average"]
        T2 --> V
        T3 --> V
    end
    subgraph GB["Boosting"]
        B1["tree 1"] -->|"what's still wrong?"| B2["tree 2 corrects"]
        B2 -->|"what's still wrong?"| B3["tree 3 corrects"]
        B3 --> S["sum"]
    end
```

**How to read this diagram**

Both methods use many trees, but they work together in different ways.

1. **Random forest, upper box:** all the trees are built at the same time and independently of each other. Each one sees different rows and columns. At the end, the average is formed. It's like asking many people independently.
2. **Boosting, lower box:** the trees are built one after the other. Tree 2 only looks at what tree 1 got wrong. Tree 3 corrects what's left. At the end, everything is added up.

**Random forest:** many deep trees, each on random rows and with random columns. Each one makes different mistakes, and on average, they cancel each other out. Hardly any settings, hard to do wrong.

**Boosting:** small trees one after the other. Each learns the **remaining error** of the previous ones. Usually more accurate, but it can overfit if you add too many.

The idea of boosting in a few lines:

```python
from sklearn.tree import DecisionTreeRegressor

x = np.linspace(0, 10, 200).reshape(-1, 1)
target = np.sin(x).ravel() + 0.3 * x.ravel()
prediction, rate = np.zeros(200), 0.3
for i in range(1, 51):
    remaining = target - prediction                                     # what's still wrong?
    prediction += rate * DecisionTreeRegressor(max_depth=2).fit(x, remaining).predict(x)
    if i in (1, 5, 20, 50):
        print(f"{i:2} trees: mean error {np.abs(target - prediction).mean():.3f}")
```

```text
 1 trees: mean error 1.178
 5 trees: mean error 0.352
20 trees: mean error 0.053
50 trees: mean error 0.022
```

## 3. Comparing

```python
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier

X_train, X_test, y_train, y_test = train_test_split(df, y, test_size=0.25, stratify=y, random_state=0)
X_fit, X_val, y_fit, y_val = train_test_split(X_train, y_train, test_size=0.25, stratify=y_train, random_state=0)

models = {
    "logistic regression": LogisticRegression(max_iter=2000),
    "one tree, no limit": DecisionTreeClassifier(random_state=0),
    "random forest": RandomForestClassifier(300, min_samples_leaf=10, random_state=0, n_jobs=2),
    "XGBoost": XGBClassifier(n_estimators=2000, learning_rate=0.05, max_depth=3, subsample=0.8, colsample_bytree=0.8,
                             early_stopping_rounds=50, eval_metric="logloss", random_state=0, n_jobs=2),
}
for name, m in models.items():
    if name == "XGBoost":
        m.fit(X_fit, y_fit, eval_set=[(X_val, y_val)], verbose=False)
    else:
        m.fit(X_fit, y_fit)
    print(f"{name:20} {roc_auc_score(y_test, m.predict_proba(X_test)[:, 1]):.3f}", f"({m.best_iteration + 1} trees)" if name == "XGBoost" else "")
```

```text
logistic regression  0.794
one tree, no limit   0.724
random forest        0.884
XGBoost              0.893 (97 trees)
```

The single tree without a limit is the worst. The combinations are clearly in front here, because the features work together: many messages are a warning sign above all with smaller customers, negative words above all with enterprise customers. With other data, logistic regression is nearly as good. That's why you always try it as well.

**Early stopping:** instead of guessing the number of trees, you let it add more until the validation value hasn't improved for 50 rounds. For this, the validation data may not be the test data.

## 4. The settings that matter

| Setting | Meaning | Beginning |
|---|---|---|
| `learning_rate` | How much each tree counts | 0.05. Smaller = more trees needed, often better |
| `n_estimators` | Number of trees | High, plus early stopping |
| `max_depth` | How many questions in a row | 3 to 6 |
| `min_child_weight` | Smallest group | 1 to 10, larger with noise |
| `subsample`, `colsample_bytree` | Share of rows and columns per tree | 0.8 |
| `scale_pos_weight` | Weight for the rare class | Often better: adjust the threshold |

Don't tune by hand, but let it search, for example with **Optuna**. With only five to ten minutes of searching, you'll have most of the gain. Better features nearly always bring more than better settings.

**XGBoost, LightGBM, CatBoost** are three implementations of the same idea. LightGBM is particularly quick with large amounts, CatBoost good with many categories. In scikit-learn, `HistGradientBoostingClassifier` is built in and often just as good.

## 5. Features make the difference

A model only sees what's in the columns. Good ideas:

- **Relations** instead of raw values: amount divided by the customer's usual amount.
- **Time:** hour, weekday, days since the last login.
- **Counts over a period:** failed logins in the last hour. Watch out for leakage: only the past ([CTEs and window functions](../../04_sql_and_data/topic_01_sql_queries/02_ctes_and_window_functions.md)).
- **Text:** a mood or category from an LLM, or the similarity of two embeddings as a column.

Missing values are no problem for XGBoost: it learns which way they should go.

Trees **can't extrapolate**. If the highest price in the training was 500, the model never predicts more than that, not even for a palace. For values that keep growing, predict the change instead of the value.

## 6. What does the model pay attention to?

```python
from sklearn.inspection import permutation_importance

xgb = models["XGBoost"]
built_in = dict(zip(df.columns, xgb.feature_importances_.astype(float).round(2).tolist()))
result = permutation_importance(xgb, X_test, y_test, scoring="roc_auc", n_repeats=5, random_state=0)
print("built in   :", built_in)
print("permutation:", dict(zip(df.columns, result.importances_mean.round(3).tolist())))
```

```text
built in   : {'hours_open': 0.05, 'messages': 0.49, 'customer_years': 0.03, 'enterprise': 0.2, 'negative_words': 0.23}
permutation: {'hours_open': 0.026, 'messages': 0.266, 'customer_years': 0.001, 'enterprise': 0.071, 'negative_words': 0.103}
```

**Permutation importance** shuffles one column and measures how much worse the model gets. It's more honest than the built-in values, because it's measured on new data. Even so: features that say the same thing share the importance, and important doesn't mean "cause".

For a single prediction ("why was **this** customer rated as risky?"), there are **SHAP values**: they distribute the difference from the average across the features. If you have to give people reasons, for example with a loan, that's often required.

## 7. Trees or neural network?

| Data | First choice |
|---|---|
| Table, up to millions of rows | Boosting |
| Table, a few hundred rows | Logistic regression, or a foundation model for tables such as TabPFN |
| Text, image, sound | Neural networks, usually pre-trained |
| Table plus text | Text to embeddings or LLM features, then boosting |

## How an AI Engineer uses this

In your search, there's an order from the hybrid search. You have more signals than are used: BM25 value, vector similarity, age of the document, how often it's been clicked on, whether the title matches, whether it's from the same department.

At present, the weights have been set by hand: `0.6 * vector + 0.3 * bm25 + 0.1 * freshness`. Somebody guessed that once.

You take 5,000 past searches with clicks and train a ranking model with XGBoost (`XGBRanker`, objective `rank:ndcg`), grouped by search. On the following two weeks: NDCG@5 rises from 0.61 to 0.72. The model needs 2 milliseconds for 50 candidates.

You look at the importance: freshness matters much more for "news" than for "policies", which the fixed weights couldn't express. And with SHAP, you can explain to the documentation team why their page is only in fourth place.

One caution: people click more often on what's at the top. This **position bias** has to be corrected, or the model only learns the old order.

## Common mistakes

- Boosting without early stopping, or with the test data for it.
- Hours of tuning, and no thought about features.
- Reading importance as a cause.
- Trees for values outside the range of the training.
- A random split with data over time.
- Not trying a simple model first.

## Interview questions with answers

**Question 1: What's the difference between a random forest and gradient boosting?**

**Answer:** Both combine many trees. A random forest trains deep trees independently of each other on random parts and averages them. That reduces the variance. Boosting trains small trees one after the other, each on the remaining error of the previous ones. That reduces the bias. Boosting is usually more accurate, but needs care: learning rate, early stopping, a limit on the depth. The forest can hardly be done wrong and is easy to compute in parallel.

**Why it matters:** One of the most frequent ML questions of all.

**Real example:** The forest delivered 0.84 in ten minutes of work. Boosting with an afternoon of tuning brought 0.86. For the first version, the forest was right.

**Follow-up:** Can a random forest overfit through more trees? **Answer:** Practically not, the average only becomes more stable. With boosting, it can.

---

**Question 2: When do you take XGBoost and when a neural network or an LLM?**

**Answer:** For tables with numbers and categories, XGBoost: more accurate, trained in seconds, explainable, no GPU. For text, images and sound, pre-trained neural networks, because the features have to be learned there. If a table contains text, I combine it: embeddings or features from an LLM become columns for XGBoost. An LLM directly on a table row is more expensive, slower and usually worse.

**Why it matters:** The interviewer checks whether you choose the tool by the data and not by fashion.

**Real example:** For cancellations, XGBoost with 30 columns beat an LLM that got the same customer as text: AUC 0.83 against 0.71, at a thousandth of the costs.

**Follow-up:** How do you explain a single decision? **Answer:** With SHAP values, translated into words, and checked with experts to see whether they make sense.

### More questions, short answers

1. **Do trees need scaling?** No, only the order counts.
2. **What does the learning rate do in boosting?** It makes each tree count less, so the model learns more carefully.
3. **Bagging or boosting: which can be computed in parallel?** Bagging.
4. **What's a leaf?** An end of the tree with the prediction.

## Quick revision

- Tree: the question that makes the groups purest.
- Forest: independent, average. Boosting: one after the other, corrects.
- XGBoost: rate 0.05, depth 3 to 6, early stopping.
- Features before tuning.
- Permutation or SHAP, and never a cause.

## Quick self-check

1. Your XGBoost model reaches its best value at 180 trees, and you've set 2000. What happens with early stopping?
2. Prices rise every year. Why does a tree predict too little?
3. Two columns contain nearly the same thing. What do you see in the importance?

<details>
<summary>Answers</summary>

1. It stops 50 rounds after the best one and uses the 180.
2. It can only give out values that occurred in the training.
3. Both seem less important than the information really is.

</details>

## Resources

- [XGBoost documentation](https://xgboost.readthedocs.io/en/stable/): with a good introduction to boosting
- [StatQuest: gradient boosting](https://www.youtube.com/watch?v=3CC4N4z3GJc): step by step
- [Interpretable Machine Learning](https://christophm.github.io/interpretable-ml-book/): free book on importance and SHAP

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Machine learning foundations.

**Previous:** [2: Linear and logistic regression](02_linear_models.md) · **Next:** [4: Metrics and validation](04_ml_metrics.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2013_ml_and_deep_learning/topic_01_ml_foundations/03_trees_and_boosting.md)*
