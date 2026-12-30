# 8: Training well

**[Topic 2: Deep learning with PyTorch](../README.md#topic-2-deep-learning-with-pytorch)** · **Sub-topic 8 of 11** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [7: PyTorch and the training loop](07_pytorch_training_loop.md) · **Next:** [9: Attention and transformers](../topic_03_transformers/09_attention_and_transformers.md)

---

## Overview

The loop runs, but the result is bad. What now? Turning all the knobs at random costs days. In this sub-topic, you learn which settings really matter, how to read a learning curve, and in which order you proceed.

**After this sub-topic you can**

- find a good learning rate and let it fall
- choose the optimiser and explain what it does
- recognise from two curves what's going wrong
- use regularisation deliberately
- estimate memory and duration on a GPU

**Why an AI Engineer needs it:** if you customise a model ([LoRA and QLoRA](../../14_fine_tuning_and_llmops/topic_01_fine_tuning/03_lora_and_qlora.md)), you set exactly these values: learning rate, epochs, batch size, warmup. A bad choice costs you a night and 40 dollars of GPU time, or a model that has forgotten everything.

## 1. An experiment for trying things out

```python
import math
import torch
from torch import nn

torch.set_num_threads(2)

def data(n, seed, noise=0.8):
    g = torch.Generator().manual_seed(seed)
    X = torch.randn(n, 10, generator=g)
    y = ((X[:, 0] * X[:, 1] + X[:, 2].sin() * 1.5 + noise * torch.randn(n, generator=g)) > 0).long()
    return X, y

Xt, yt = data(1500, 1)
Xv, yv = data(3000, 2)

def run(rate=1e-3, epochs=30, width=64, batch=64, dropout=0.0, decay=0.0, optimizer="adamw", schedule=None, seed=0, n=1500):
    torch.manual_seed(seed)
    net = nn.Sequential(nn.Linear(10, width), nn.ReLU(), nn.Dropout(dropout), nn.Linear(width, width), nn.ReLU(), nn.Dropout(dropout), nn.Linear(width, 2))
    opt = (torch.optim.AdamW(net.parameters(), lr=rate, weight_decay=decay) if optimizer == "adamw"
           else torch.optim.SGD(net.parameters(), lr=rate, momentum=0.9 if optimizer == "momentum" else 0))
    steps = epochs * math.ceil(n / batch)
    plan = torch.optim.lr_scheduler.LambdaLR(opt, (lambda s: schedule(s, steps)) if schedule else (lambda s: 1.0))
    loss_fn, history = nn.CrossEntropyLoss(), []
    for _ in range(epochs):
        net.train()
        for i in torch.randperm(n).split(batch):
            loss = loss_fn(net(Xt[i]), yt[i])
            opt.zero_grad(); loss.backward(); opt.step(); plan.step()
        net.eval()
        with torch.inference_mode():
            history.append((loss_fn(net(Xt[:n]), yt[:n]).item(), loss_fn(net(Xv), yv).item(), (net(Xv).argmax(1) == yv).float().mean().item()))
    return history

show = lambda h: "train {:.3f}  val {:.3f}  right {:.3f}".format(*h[-1])
print(show(run()))
```

```text
train 0.302  val 0.421  right 0.818
```

## 2. The learning rate first

It's the most important setting. If you may only tune one thing, tune this:

```python
for rate in (1e-5, 1e-4, 1e-3, 1e-2, 1.0):
    print(f"{rate:7}  {show(run(rate, epochs=15))}")
```

```text
  1e-05  train 0.676  val 0.676  right 0.648
 0.0001  train 0.539  val 0.541  right 0.770
  0.001  train 0.346  val 0.409  right 0.822
   0.01  train 0.249  val 0.473  right 0.801
    1.0  train 0.680  val 0.834  right 0.529
```

- **Too small**: hardly learns anything in the available time.
- **Too large**: jumps around, or gets stuck at guessing (loss around 0.69 = `ln 2`).
- Try in **steps of ten**, and later more finely.

Usual starting values with AdamW: small networks `1e-3`, fine-tuning with LoRA `1e-4` to `2e-4`, fine-tuning all the weights `1e-5` to `5e-5`. With pre-trained models, they're small, so that what's been learned isn't destroyed.

## 3. Schedule: warmup and falling

At the beginning, the gradients are still wild, so you begin carefully (**warmup**). At the end, you'd like to find the exact minimum, so the steps become smaller:

```python
def warmup_cosine(step, total, warmup=0.1):
    if step < warmup * total:
        return (step + 1) / (warmup * total)
    progress = (step - warmup * total) / (total * (1 - warmup))
    return 0.5 * (1 + math.cos(math.pi * progress))

print([round(warmup_cosine(s, 100), 2) for s in (0, 5, 10, 30, 55, 80, 99)])
print("constant:", show(run(5e-3, epochs=15)))
print("schedule:", show(run(5e-3, epochs=15, schedule=warmup_cosine)))
```

```text
[0.1, 0.6, 1.0, 0.88, 0.5, 0.12, 0.0]
constant: train 0.259  val 0.434  right 0.809
schedule: train 0.305  val 0.425  right 0.819
```

Nearly every LLM is trained with warmup and a cosine or linear fall.

```text
learning rate
 1.0 |     /-----___
     |    /         --__
 0.5 |   /              --_
     |  /                  --__
 0.0 | /                       ---___
     +-----|---------------------------> step
     warmup  falling: smaller and smaller steps
     (10%)
```

**How to read this diagram**

The curve shows how large the steps are during training. To the right is the time.

1. **At the beginning, it rises (warmup):** the weights are still pure chance. Large steps would lead anywhere. So you begin carefully, for about the first 10 percent.
2. **At the top:** now it's known roughly where to go, and the largest steps are taken.
3. **After that, it falls slowly:** close to the goal, large steps would jump past it. Smaller and smaller ones find the lowest point.

It's like parking a car: set off slowly, drive normally, and then manoeuvre carefully at the end.

In practice, you don't have to calculate this yourself. The libraries offer it ready-made, for example "cosine with warmup". You only need to set the highest value and the number of steps.

## 4. Optimisers

- **SGD**: a step against the gradient. Simple.
- **Momentum**: keeps some of the previous direction, like a ball that rolls. Dampens the zigzag.
- **Adam**: in addition, its own step size for each weight, depending on how much its gradient varies.
- **AdamW**: Adam with proper weight decay. **The standard**, take it.

```python
for name, rate in (("sgd", 1e-2), ("momentum", 1e-2), ("adamw", 1e-3)):
    print(f"{name:9} {show(run(rate, epochs=10, optimizer=name))}")
```

```text
sgd       train 0.616  val 0.615  right 0.748
momentum  train 0.419  val 0.449  right 0.809
adamw     train 0.370  val 0.421  right 0.823
```

Adam remembers two additional numbers for each weight. That's why training all the weights needs so much memory:

```python
def training_memory_gb(billion_parameters, trainable_share=1.0):
    weights = billion_parameters * 2                                         # bf16
    trained = billion_parameters * trainable_share
    return weights + trained * (4 + 8)                                       # gradient in 32 bit, plus two states of Adam

print("8 billion, all weights:", training_memory_gb(8), "GB | LoRA with 0.5%:", round(training_memory_gb(8, 0.005), 1), "GB  (plus activations)")
```

```text
8 billion, all weights: 112.0 GB | LoRA with 0.5%: 16.5 GB  (plus activations)
```

## 5. Reading curves

Always draw training and validation loss together. That's the diagnosis:

```mermaid
flowchart TD
    A["Both curves"] --> B{"training loss<br/>falls?"}
    B -->|"no"| C["Rate wrong, mistake in the code,<br/>labels wrong. First: one batch by heart"]
    B -->|"yes, but remains high"| D["Underfitting: larger model,<br/>longer, better features"]
    B -->|"yes, low"| E{"validation loss?"}
    E -->|"falls as well"| F["Good. Carry on"]
    E -->|"rises again"| G["Overfitting: more data,<br/>regularise, stop earlier"]
```

**How to read this diagram**

While training, you see two curves: the loss on the training data and the loss on the validation data. Ask these questions from top to bottom.

1. **Does the training loss fall at all?** If not, something basic is wrong: the learning rate, the code or the labels. A quick test: let the model learn a single batch by heart. If it can't even do that, there's a mistake in the code.
2. **It falls but remains high:** underfitting. The model is too small, or it hasn't trained for long enough.
3. **It's low. What does the validation loss do?**
4. **It falls as well:** everything is fine. Carry on.
5. **It rises again:** overfitting. Get more data, regularise, or stop earlier.

Always go in this order. Many people try out remedies against overfitting, although their model hasn't learned anything yet.

```python
small, big = run(width=2, epochs=60), run(width=256, epochs=60)
for name, h in (("width 2", small), ("width 256", big)):
    best = min(range(60), key=lambda e: h[e][1])
    print(f"{name:9}", " | ".join(f"{e + 1}: {h[e][0]:.2f}/{h[e][1]:.2f}" for e in (0, 5, 20, 59)), f"| best epoch {best + 1}")
```

```text
width 2   1: 0.70/0.70 | 6: 0.69/0.69 | 21: 0.66/0.66 | 60: 0.50/0.50 | best epoch 60
width 256 1: 0.50/0.52 | 6: 0.34/0.41 | 21: 0.20/0.48 | 60: 0.02/0.84 | best epoch 4
```

(Training loss / validation loss.) The small one stays high on both: underfitting. The large one learns the training data by heart, and its validation loss rises to twice its best value.

Other patterns:

- **`nan`**: rate too large, a division by 0, or too small a number format. Clip gradients, use bf16 instead of fp16.
- **Sudden jumps**: a broken batch. Look at the examples in it.
- **Validation better than training**: usually dropout (only active in training). Or leakage.
- **Loss falls, but the task doesn't get better**: the loss isn't your goal. Also measure the real metric.

```text
underfitting               good                       overfitting

|\__________ val           |\                         |\      ___/ val
| \_________ train         | \__                      | \____/
|                          |  \ \______ val          |  \__
|                          |   \________ train        |     \______ train
+-------------             +-------------             +-------------
both remain high           both fall, close together  val rises again: stop at its lowest point
```

**How to read this diagram**

These are the three typical pictures, next to each other. Upwards is the loss, so lower is better.

1. **On the left, underfitting:** both curves soon stay level, high up. More training doesn't help here. The model needs more possibilities or better data.
2. **In the middle, good:** both fall, and the validation curve stays just above the training curve. A small distance is normal.
3. **On the right, overfitting:** the training curve goes on falling, but the validation curve turns round and rises. From there on, the model learns by heart.

With the third one, you don't have to throw everything away. Take the state at the lowest point of the validation curve. This is called early stopping, and for that you have to save the state regularly during training.

## 6. Regularisation

In the order in which you should try it:

1. **More data.** Nothing works better.
2. **Stop earlier** (early stopping). Free.
3. **Weight decay.** 0.01 to 0.1.
4. **Dropout.** Randomly switches off neurons during training, so that the network doesn't rely on individual ones. 0.1 to 0.3.
5. **A smaller model**, or fewer trainable weights (LoRA).

```python
best = lambda h: "best val {:.3f} | last val {:.3f}".format(min(v for _, v, _ in h), h[-1][1])
print("300 examples :", best(run(width=256, epochs=60, n=300)))
print("1500 examples:", best(run(width=256, epochs=60)))
print("+ dropout 0.4:", best(run(width=256, epochs=60, dropout=0.4)))
print("+ decay 1.0  :", best(run(width=256, epochs=60, dropout=0.4, decay=1.0)))
```

```text
300 examples : best val 0.477 | last val 0.948
1500 examples: best val 0.405 | last val 0.842
+ dropout 0.4: best val 0.406 | last val 0.458
+ decay 1.0  : best val 0.403 | last val 0.414
```

The data have by far the greatest effect. Dropout and weight decay above all prevent it from getting worse later.

## 7. Batch size

- **Small** (8 to 32): noisier, little memory, often good results.
- **Large** (256 and more): uses the GPU better, needs a higher learning rate.
- Rule of thumb: if you double the batch, you may raise the rate, by a factor of 1.4 (root) with Adam.

If the wished-for size doesn't fit into the memory, use **gradient accumulation**. In the calculation, it's the same, it only takes longer.

## 8. GPUs in practice

What decides is first of all the **memory**, then the speed.

| Task | GPU memory, roughly |
|---|---|
| Small classifier | None, the CPU is enough |
| LoRA for a model with 4 to 8 billion | 16 to 24 GB |
| QLoRA for 27 to 32 billion | 24 to 48 GB |
| Training all the weights of an 8B model | Over 100 GB, so several cards |

Calculate before you start:

```python
def cost(examples, tokens_each, epochs, tokens_per_second, dollars_per_hour):
    hours = examples * tokens_each * epochs / tokens_per_second / 3600
    return f"{hours:.1f} hours, {hours * dollars_per_hour:.2f} dollars"

print(cost(5_000, 800, 3, 2_500, 1.50))        # 1.3 hours, 2.00 dollars
```

`tokens_per_second` you measure beforehand with 50 steps. The most expensive mistake is a machine that keeps running after the training. So: a time limit, and an alarm.

Save a checkpoint every so often. Spot machines are up to 70% cheaper and can be taken away at any time. With a checkpoint, that isn't a problem.

## 9. A plan instead of turning knobs

1. **One batch by heart** ([7](07_pytorch_training_loop.md#8-finding-mistakes)).
2. A **small run** with 10% of the data, end to end, including evaluation.
3. The **learning rate** in steps of ten.
4. **Longer and larger** until it overfits. This way, you know it has enough capacity.
5. **Regularise.**
6. **Compare with several seeds.**

```python
values = [run(epochs=15, seed=s)[-1][2] for s in range(5)]
print([round(v, 3) for v in values], "spread", round(max(values) - min(values), 3))
```

```text
[0.822, 0.825, 0.82, 0.822, 0.825] spread 0.004
```

Only the starting value was different. If your improvement is smaller than this spread, it isn't one.

**Change one thing at a time**, and write down each run: settings, version of data and code, both losses, metric. Tools such as MLflow or Weights & Biases do it automatically. In two weeks, you no longer know what `run_final_2b` was.

## How an AI Engineer uses this

You customise an open model with 4 billion parameters for support answers: 3,000 examples, LoRA. First attempt, standard values: the loss falls from 1.9 to 0.4, wonderful. The answers: always the same three phrases.

You look at the validation loss, which you hadn't logged at first: lowest value after 0.8 epochs (1.12), after that, it rises to 1.9. The model has learned the 3,000 answers by heart.

- Fewer epochs: 1 instead of 5.
- Rate from `5e-4` to `1e-4`, with 5% warmup.
- LoRA dropout 0.05.
- And above all: you notice that 600 of the examples are nearly identical. Removed.

Second run: validation loss 1.04, and in the blind test, people prefer the new answers in 61 of 100 cases. The first run was four times as expensive and worse.

## Common mistakes

- Only watching the training loss.
- Changing five settings at the same time.
- Too many epochs in fine-tuning.
- Confusing random differences with progress.
- Buying a larger GPU instead of reducing the batch.
- Leaving the machine running.

## Interview questions with answers

**Question 1: Your training doesn't work. How do you proceed?**

**Answer:** First, I look at the data: ten examples exactly as the model sees them, including the labels. Then I check whether the loss at the start matches the expected value, and whether the model can learn one batch by heart. If not, there's a mistake in the code. If it can, I vary the learning rate in steps of ten. After that, the two curves tell me whether it's underfitting or overfitting. I change one thing at a time and log everything.

**Why it matters:** The systematic approach is worth more than any single trick.

**Real example:** In a fine-tuning, the end-of-text token was missing from the training examples. The loss was fine, but the model never stopped. A look at a single example would have shown it.

**Follow-up:** What if the loss is `nan`? **Answer:** Find the step at which it begins, look at that batch, reduce the rate, clip gradients, and check the number format.

---

**Question 2: Why AdamW and not simple SGD?**

**Answer:** Adam adjusts the step size for each weight, so it learns quickly without much tuning, also when gradients differ greatly in size, as with embeddings and attention. The W stands for weight decay that's applied directly to the weights and not mixed with the gradient. The disadvantage is the memory: two additional values per weight. With SGD and momentum, one can achieve just as good results in image models, but needs more care.

**Why it matters:** It connects a setting with its costs.

**Real example:** With an 8B model, the state of Adam alone needs 64 GB. That was the reason for LoRA.

**Follow-up:** What does warmup do? **Answer:** It begins with small steps, because at the start, the estimates in Adam are still uncertain and large steps can permanently damage the model.

### More questions, short answers

1. **What does dropout do during inference?** Nothing, it's switched off.
2. **What's gradient clipping?** Limits the total size of the gradient, against explosions.
3. **What's early stopping?** Stop when the validation loss no longer falls, and take the best state.
4. **Double the batch size: what about the rate?** It may go up, with Adam by about 1.4.

## Quick revision

- Learning rate first, in steps of ten.
- AdamW, warmup, falling.
- Always both curves. Gap = overfitting.
- Data > early stopping > weight decay > dropout.
- One change per run, several seeds, everything logged.

## Quick self-check

1. Training loss 0.1, validation loss 1.4 and rising. What is it, and what's the first thing you do?
2. Both stay at 0.69 with two classes. What does the model do?
3. The new version is 0.4 points better, the spread over seeds is 1.2. Better?

<details>
<summary>Answers</summary>

1. Overfitting. Take an earlier state, then more or cleaner data.
2. It guesses. Check the learning rate, the labels and the code.
3. That can't be said. More seeds or more test data.

</details>

## Resources

- [Deep learning tuning playbook](https://github.com/google-research/tuning_playbook): systematic tuning, from Google researchers
- [Karpathy: a recipe for training neural networks](https://karpathy.github.io/2019/04/25/recipe/): the classic
- [Why momentum really works](https://distill.pub/2017/momentum/): to play with in the browser

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Deep learning with PyTorch.

**Previous:** [7: PyTorch and the training loop](07_pytorch_training_loop.md) · **Next:** [9: Attention and transformers](../topic_03_transformers/09_attention_and_transformers.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2013_ml_and_deep_learning/topic_02_deep_learning/08_training_well.md)*
