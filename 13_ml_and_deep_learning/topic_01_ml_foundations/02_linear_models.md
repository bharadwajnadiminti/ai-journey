# 2: Linear and logistic regression

**[Topic 1: Machine learning foundations](../README.md#topic-1-machine-learning-foundations)** · **Sub-topic 2 of 11** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [1: The machine learning workflow](01_ml_workflow.md) · **Next:** [3: Decision trees, forests and XGBoost](03_trees_and_boosting.md)

---

## Overview

Linear models are the simplest ones that learn: multiply each feature by a weight, add it all up, finished. Why learn this when there are LLMs? Because an LLM is made of exactly these building blocks. **Loss**, **gradient** and **learning step** are the same with 3 weights and with 300 billion. Here, you can follow every number.

**After this sub-topic you can**

- explain and program linear regression with gradient descent
- turn a sum into a probability (logistic regression)
- choose a threshold according to the costs of the mistakes
- read weights without fooling yourself
- say what regularisation does

**Why an AI Engineer needs it:** logistic regression on embeddings is an excellent, very cheap classifier for texts: routing of requests, spam, topics. And it's the first thing with which you compare every expensive solution.

## 1. The idea

You'd like to predict how long a request to an LLM takes. You suspect: a fixed part, plus something for each output token.

```text
seconds = w * output_tokens + b
```

`w` (**weight**) and `b` (**bias**) are unknown. Training means: finding the values with which the predictions fit the measurements best.

```mermaid
flowchart LR
    A["Guess w and b"] --> B["Predict"]
    B --> C["Loss: how wrong?"]
    C --> D["Gradient: in which<br/>direction is it smaller?"]
    D --> E["Small step"]
    E --> B
```

**How to read this diagram**

You're looking for the best values for `w` and `b`. The first box is done once, and after that it goes round in a circle.

1. **Guess:** start with any values, for example 0.
2. **Predict:** calculate with them what would come out.
3. **Loss:** compare it with the real values. One single number says how wrong it is.
4. **Gradient:** in which direction do `w` and `b` have to be changed so that the loss gets smaller?
5. **A small step** in this direction, and back to step 2.

After a few hundred rounds, the loss hardly gets any smaller, and it's finished.

This circle is **gradient descent**. Every neural network learns in this way, also the largest language model. The only difference is that there are billions of values instead of two.

This circle is **gradient descent**. Every neural network learns in this way.

## 2. The loss

For each example, there's an error: prediction minus reality. The **mean squared error** (MSE) squares them, so that positive and negative ones don't cancel each other out and large ones count more, and takes the average.

```python
import numpy as np

rng = np.random.default_rng(0)
tokens = rng.uniform(50, 1000, 200)
seconds = 0.012 * tokens + 0.8 + rng.normal(0, 0.6, 200)           # the truth, plus noise

x = tokens / 1000                                                   # in thousands: the numbers stay small
loss = lambda w, b: np.mean((w * x + b - seconds) ** 2)
print(loss(0, 0).round(2), loss(5, 3).round(2), loss(12, 0.8).round(2))
```

```text
68.09 7.05 0.38
```

## 3. The gradient: which way is down?

Imagine that you're standing in fog on a slope and want to get to the valley. You feel with your foot in which direction it goes down, take a step, and feel again. The **gradient** is the slope for each weight: how does the loss change if I increase `w` a little?

For the MSE, there's a formula, and with a trick you can check it for each function: just try it with a tiny change:

```python
def gradient(w, b):
    error = w * x + b - seconds
    return 2 * np.mean(error * x), 2 * np.mean(error)

h = 1e-6
print("formula:", [round(float(g), 4) for g in gradient(5, 3)])
print("tried  :", [round(float(v), 4) for v in ((loss(5 + h, 3) - loss(5 - h, 3)) / (2 * h), (loss(5, 3 + h) - loss(5, 3 - h)) / (2 * h))])
```

```text
formula: [-3.0172, -3.3698]
tried  : [-3.0172, -3.3698]
```

Negative for `w`: if `w` gets larger, the loss gets smaller. So `w` has to go up. That's why you **subtract** the gradient.

```text
loss
  |  \                               /
  |   \                             /
  |    o  gradient negative        o   gradient positive
  |     \  -> make w larger       /    -> make w smaller
  |      \__                   __/
  |         \____         ____/
  |              \___o___/          gradient 0: the valley
  +-------------------------------------------> w

always the opposite direction: w = w - learning rate * gradient
```

**How to read this diagram**

To the right is the value of `w`, and upwards is how wrong the model is. You're looking for the lowest point of the valley.

1. **The left `o`:** the curve goes down to the right. The gradient is negative. So make `w` larger.
2. **The right `o`:** the curve goes up to the right. The gradient is positive. So make `w` smaller.
3. **At the bottom,** it's level. The gradient is 0, and you've arrived.

So you always go in the **opposite** direction of the gradient. That's why there's a minus in the formula.

The learning rate is the length of a step. If it's too small, it takes for ever. If it's too large, you jump across the valley to the other side, and then back again, higher up each time. If your loss suddenly becomes `nan`, that's usually the reason.

## 4. Learning

```python
w, b, learning_rate = 0.0, 0.0, 0.5
for step in range(301):
    gw, gb = gradient(w, b)
    if step in (0, 1, 5, 20, 100, 300):
        print(f"step {step:3}  loss {loss(w, b):7.3f}  w {w:6.2f}  b {b:5.2f}")
    w -= learning_rate * gw
    b -= learning_rate * gb
```

```text
step   0  loss  68.087  w   0.00  b  0.00
step   1  loss  12.525  w   5.19  b  7.50
step   5  loss   3.456  w   5.78  b  4.51
step  20  loss   0.837  w   9.49  b  2.25
step 100  loss   0.375  w  11.83  b  0.85
step 300  loss   0.375  w  11.84  b  0.84
```

The program found approximately 12 milliseconds per token and 0.8 seconds of fixed part, without you having told it.

The **learning rate** is the size of the step, and the most important setting of all:

```python
def train(rate, steps=50):
    w = b = 0.0
    for _ in range(steps):
        gw, gb = gradient(w, b)
        w, b = w - rate * gw, b - rate * gb
    return loss(w, b)

for rate in (0.001, 0.1, 0.7, 1.0):
    print(rate, f"{train(rate):.3g}")
```

```text
0.001 53.5
0.1 2.06
0.7 0.376
1.0 1.51e+24
```

Too small: it takes for ever. Too large: each step jumps over the valley, and the loss explodes. With neural networks, it's exactly the same ([8: Training well](../topic_02_deep_learning/08_training_well.md)).

For linear regression, there's also a direct solution without steps (`np.linalg.lstsq`, `LinearRegression`). With neural networks, there isn't, so you should know the steps.

## 5. From the number to the probability: logistic regression

For yes or no, a sum isn't enough: it could be -3 or 17. The **sigmoid function** squeezes every number between 0 and 1:

```python
sigmoid = lambda z: 1 / (1 + np.exp(-z))
print([(z, float(sigmoid(z).round(3))) for z in (-4, -1, 0, 1, 4)])
# [(-4, 0.018), (-1, 0.269), (0, 0.5), (1, 0.731), (4, 0.982)]
```

The sum before the sigmoid is called the **logit**. You'll meet this word again with LLMs: there, the model computes one logit per possible token.

The matching loss is the **log loss** (cross-entropy). It punishes one thing above all: being certain and wrong.

```python
log_loss = lambda truth, p: -np.log(p if truth == 1 else 1 - p)
for p in (0.99, 0.6, 0.1, 0.01):
    print(f"it was a yes, the model said {p}: loss {log_loss(1, p):.2f}")
```

```text
it was a yes, the model said 0.99: loss 0.01
it was a yes, the model said 0.6: loss 0.51
it was a yes, the model said 0.1: loss 2.30
it was a yes, the model said 0.01: loss 4.61
```

An LLM is trained with exactly this loss: "How much probability did you give to the word that really came next?" ([How LLMs work](../../06_llm_engineering/topic_01_llm_foundations/01_how_llms_work.md))

For more than two classes, **softmax** takes the place of the sigmoid: it turns a list of numbers into probabilities that add up to 1.

```python
def softmax(z):
    e = np.exp(z - np.max(z))
    return e / e.sum()

print(softmax(np.array([2.0, 1.0, -1.0])).round(3))         # [0.705 0.259 0.035]
```

```text
probability
  1.0 |                              ______-------
      |                         __---            z =  4   ->  0.98
      |                       _-                 z =  1   ->  0.73
  0.5 |                     _/                   z =  0   ->  0.5
      |                   _-                     z = -1   ->  0.27
      |            ___---                        z = -4   ->  0.02
  0.0 |  -------'
      +---------------------|----------------------> z, the sum (logit)
                            0
```

**How to read this diagram**

A model calculates a sum, and this can be any number, for example 4 or -4. But you want a probability between 0 and 1. The curve translates one into the other.

1. **In the middle:** a sum of 0 becomes 0.5. The model is undecided.
2. **To the right:** 1 becomes 0.73, and 4 becomes 0.98. The larger the sum, the closer it gets to 1, but it never quite reaches it.
3. **To the left,** it's the mirror image: -1 becomes 0.27, and -4 becomes 0.02.

The curve is steep in the middle and flat at the edges. So a bit more or less matters a lot when the model is undecided, and hardly at all when it's already sure.

This curve is called the sigmoid. The number before it is called the logit, and you'll meet this word again with language models.

## 6. A text classifier in twenty lines

Texts become numbers, and then logistic regression. Here with the simple TF-IDF, in practice with embeddings ([Embeddings](../../07_rag/topic_01_retrieval_basics/02_embeddings.md)):

```python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

texts = ["invoice wrong amount", "charged twice this month", "refund my payment please", "price on the invoice", "cannot log in", "password reset not working",
         "locked out of my account", "login page shows error", "export to csv missing", "add dark mode please", "wish for a calendar view", "feature request api"]
topics = ["billing"] * 4 + ["login"] * 4 + ["feature"] * 4
clf = make_pipeline(TfidfVectorizer(), LogisticRegression(alpha=0.1)).fit(texts, topics)
for t in ("my invoice is wrong", "the login is not working", "please add an export", "good morning"):
    p = clf.predict_proba([t])[0]
    print(f"{t:26} {clf.classes_[p.argmax()]:8} {p.max():.2f}")
```

```text
my invoice is wrong        billing  0.82
the login is not working   login    0.69
please add an export       feature  0.75
good morning               login    0.35
```

"Good morning" gets about the same probability for all three. That's useful: below 0.5, you ask back or hand it over to an LLM. This is called a **cascade**: the small model does the easy 80%, and the expensive one the rest ([Caching and model routing](../../06_llm_engineering/topic_03_llm_applications/09_caching_and_model_routing.md)).

## 7. The threshold

The model gives a probability. From when on do you act? 0.5 is only a habit. It depends on what the mistakes cost:

```python
rng = np.random.default_rng(1)
truth = rng.random(5000) < 0.1                                               # 10% are fraud
p = np.clip(sigmoid(rng.normal(np.where(truth, 0.4, -2.6), 1.2)), 0, 1)

def cost(threshold, missed=200, false_alarm=5):
    flagged = p >= threshold
    return missed * np.sum(truth & ~flagged) + false_alarm * np.sum(~truth & flagged)

thresholds = np.arange(0.02, 0.96, 0.02)
best = min(thresholds, key=cost)
print("0.5:", cost(0.5), "| best threshold:", best.round(2), cost(best))
print("if a false alarm costs 100:", min(thresholds, key=lambda t: cost(t, 200, 100)).round(2))
```

```text
0.5: 37860 | best threshold: 0.14 8390
if a false alarm costs 100: 0.36
```

A missed fraud costs 200 euros, a check 5. So it's worthwhile to check much more often. Choose the threshold on the validation data, not on the test data.

```text
probability of fraud    0.1   0.2   0.3   0.4   0.5   0.6   0.7   0.8   0.9

missing one is expensive        | act from here on: more false alarms, little is missed
false alarms are expensive                              | act from here on: few false alarms, more is missed
```

**How to read this diagram**

The model only returns a probability. From which value on you act is your decision. The two lines show two different ones.

1. **Missing one is expensive,** for example with fraud over large sums: you act from a low value on, such as 0.3. You catch nearly everything, but you also check many harmless cases.
2. **False alarms are expensive,** for example when a customer's card is blocked automatically: you only act from a high value on, such as 0.8. You hardly bother anybody, but you miss a few.

The model is the same in both cases. Only the line has been moved.

The usual 0.5 is only the default of the library and hardly ever the best value. Ask what each of the two mistakes costs, and calculate the threshold from that.

## 8. Reading weights

```python
import pandas as pd
from sklearn.preprocessing import StandardScaler

rng = np.random.default_rng(3)
d = pd.DataFrame({"hours_open": rng.gamma(2, 8, 3000), "messages": rng.poisson(5, 3000), "shoe_size": rng.normal(42, 2, 3000)})
d["minutes_open"] = d.hours_open * 60 + rng.normal(0, 30, 3000)               # nearly the same information twice
y = rng.random(3000) < sigmoid(0.08 * d.hours_open + 0.3 * d.messages - 4)
for columns in (["hours_open", "messages", "shoe_size"], ["hours_open", "minutes_open", "messages", "shoe_size"]):
    m = make_pipeline(StandardScaler(), LogisticRegression()).fit(d[columns], y)
    print(dict(zip(columns, m[-1].coef_[0].round(2).tolist())))
```

```text
{'hours_open': 0.86, 'messages': 0.58, 'shoe_size': -0.02}
{'hours_open': 0.76, 'minutes_open': 0.1, 'messages': 0.58, 'shoe_size': -0.02}
```

- After scaling, the size of the weight shows the influence. `shoe_size` is near 0. Without scaling, you couldn't compare them.
- If two features say nearly the same thing, they share the weight, and neither of them seems important. So never read a single weight without looking at related features.
- A weight shows a **connection**, not a cause.

## 9. Regularisation

Without a brake, weights can become very large in order to fit each coincidence. Regularisation adds a penalty for large weights to the loss:

- **L2 (Ridge)**: makes all of them smaller. The normal case.
- **L1 (Lasso)**: makes many exactly 0, and so selects features.

```python
from sklearn.model_selection import train_test_split

rng = np.random.default_rng(5)
X = rng.normal(size=(600, 100))                                    # 100 features, only 3 matter
y = (X[:, 0] + X[:, 1] - X[:, 2] + rng.normal(0, 1, 600)) > 0
a, b, c, e = train_test_split(X, y, test_size=0.75, random_state=0)       # only 150 examples for training
for name, options in (("nearly no brake", {"alpha": 0.001}), ("L2", {"alpha": 10}), ("L1", {"alpha": 8, "l1_ratio": 1, "solver": "newton-cd"})):
    m = LogisticRegression(max_iter=5000, **options).fit(a, c)
    print(f"{name:16} train {m.score(a, c):.2f}  new {m.score(b, e):.2f}  weights used {np.sum(np.abs(m.coef_) > 1e-6)}")
```

```text
nearly no brake  train 1.00  new 0.66  weights used 100
L2               train 0.96  new 0.69  weights used 100
L1               train 0.78  new 0.78  weights used 10
```

Without a brake, the model is perfect on the training data and weak on new ones. L1 found out that nearly all the features are useless.

`alpha` is the strength of the brake. In versions of scikit-learn before 1.10, and in most guides, it's called `C`, and it's the opposite: `C = 1 / alpha`, so a small `C` is a strong brake. In neural networks, the same thing is called **weight decay**.

## How an AI Engineer uses this

Your assistant receives 40,000 questions a day. Before each one, an LLM decides which of 9 departments it belongs to: 1.2 seconds of delay, and 90 dollars a month.

You take 3,000 questions from the log with the LLM's decision as the label, and check 300 of them by hand. You turn the questions into embeddings (which you need for the search anyway) and train a logistic regression on them. Training time: 2 seconds.

- 93% agreement with the hand-checked labels. The LLM had 94%.
- 1 millisecond instead of 1.2 seconds.
- For probabilities below 0.6, that's 11% of the questions, the LLM is still asked. Together: 95%.

The combination is better, quicker and cheaper than the LLM alone. The file is 60 KB in size.

## Common mistakes

- Forgetting to scale, and then comparing weights.
- Always using 0.5 as the threshold.
- Turning a weight into a cause.
- Learning rate too large, and wondering about `nan`.
- Going straight for a neural network without trying this one.

## Interview questions with answers

**Question 1: Explain gradient descent in simple words.**

**Answer:** There's a function that measures how wrong the model is, depending on its weights. The gradient says for each weight in which direction the error grows. You change all the weights a little in the opposite direction, and repeat this many times. The size of the step is the learning rate: too small takes for ever, too large jumps back and forth or explodes. In practice, you compute the gradient on small groups of examples, because all of them would take too long per step.

**Why it matters:** It's the basis of every model that they'll ask you about.

**Real example:** During fine-tuning, the loss jumped to `nan` after 200 steps. The learning rate was ten times too large.

**Follow-up:** Why is it enough to find a local minimum? **Answer:** For linear and logistic regression, there's only one. For large networks, experience shows that many different minima are about equally good.

---

**Question 2: Why is it called logistic "regression" if it classifies?**

**Answer:** Because it computes a number: the probability of a class, as a sigmoid of a weighted sum. Only a threshold makes a decision out of it. The threshold depends on the costs of the two kinds of mistakes and is chosen on validation data. The weights are the change of the log odds per unit of the feature, so they can be explained well.

**Why it matters:** The separation of probability and decision is important for every AI product.

**Real example:** With a threshold of 0.12 instead of 0.5, we found 40% more fraud cases, at acceptable additional work.

**Follow-up:** When does logistic regression fail? **Answer:** If the boundary isn't a straight line and features only have an effect together. Then I need suitable combinations as features, trees, or a neural network.

### More questions, short answers

1. **What's a logit?** The number before the sigmoid or softmax.
2. **What does cross-entropy punish most?** Certain, wrong answers.
3. **L1 or L2?** L1 sets weights to 0, L2 makes them small.
4. **What does softmax do?** It turns numbers into probabilities with the sum 1.

## Quick revision

```text
prediction = w1*x1 + w2*x2 + ... + b
loss -> gradient -> w = w - learning_rate * gradient
sigmoid for yes/no, softmax for several classes, cross-entropy as the loss
```

- Threshold by costs.
- Scale before you compare weights.
- Regularisation against large weights.

## Quick self-check

1. The gradient for `w` is +3. Does `w` get larger or smaller?
2. The model said 0.98 for "no fraud", and it was fraud. Large or small loss?
3. Two features are nearly the same. What happens to their weights?

<details>
<summary>Answers</summary>

1. Smaller: you go against the gradient.
2. Large, because it was certain and wrong.
3. They share the influence, and neither looks important on its own.

</details>

## Resources

- [StatQuest: logistic regression](https://www.youtube.com/watch?v=yIYKR4sgzI8): explained step by step with pictures
- [3Blue1Brown: gradient descent](https://www.3blue1brown.com/lessons/gradient-descent): seeing what happens
- [scikit-learn: linear models](https://scikit-learn.org/stable/modules/linear_model.html): all versions

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Machine learning foundations.

**Previous:** [1: The machine learning workflow](01_ml_workflow.md) · **Next:** [3: Decision trees, forests and XGBoost](03_trees_and_boosting.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2013_ml_and_deep_learning/topic_01_ml_foundations/02_linear_models.md)*
