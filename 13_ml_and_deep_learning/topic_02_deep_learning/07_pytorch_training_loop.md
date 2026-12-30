# 7: PyTorch and the training loop

**[Topic 2: Deep learning with PyTorch](../README.md#topic-2-deep-learning-with-pytorch)** · **Sub-topic 7 of 11** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [6: Neural networks](06_neural_networks.md) · **Next:** [8: Training well](08_training_well.md)

---

## Overview

**PyTorch** takes the hard part from the last sub-topic off your hands: it calculates all gradients automatically, and computes on the graphics card. What remains is a loop of five lines that's in every training, from the toy to the LLM. In this sub-topic, you write it properly, with data loader, evaluation and saving.

**After this sub-topic you can**

- work with tensors: shape, type, device
- explain what `backward()` does and why you need `zero_grad()`
- describe a model as an `nn.Module`
- write a complete training loop with validation
- save a model, load it, and carry on training

**Why an AI Engineer needs it:** nearly every open model is a PyTorch model. If you customise one, reduce it, or look for an error in it, you read PyTorch code. The libraries on top of it (Hugging Face, PEFT, TRL) use exactly this loop inside.

## 1. Tensors

A tensor is a NumPy array with two extra abilities: it can live on the graphics card, and it can remember how it was created.

```python
import torch

x = torch.tensor([[1.0, 2.0], [3.0, 4.0]])
print(x.shape, x.dtype, x.device)
print(x @ x.T, x.mean(dim=0), x[:, 1])
device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
x = x.to(device)
print(x.sum().item())                      # .item(): from the tensor to an ordinary Python number
```

```text
torch.Size([2, 2]) torch.float32 cpu
tensor([[ 5., 11.],
        [11., 25.]]) tensor([2., 3.]) tensor([2., 4.])
10.0
```

The three things to check with each error: **shape, dtype, device**. The usual messages:

- `mat1 and mat2 shapes cannot be multiplied (64x2 and 16x1)`: shapes.
- `Expected all tensors to be on the same device`: a tensor was forgotten on the CPU.
- `expected scalar type Float but found Double`: NumPy delivers 64 bit, PyTorch works with 32. `.float()` helps.

## 2. Autograd: gradients for free

```python
w = torch.tensor(3.0, requires_grad=True)
loss = (w * 2 - 10) ** 2                    # PyTorch records each calculation
loss.backward()                             # and goes back through it
print(loss.item(), w.grad.item())           # 16.0 -16.0

loss = (w * 2 - 10) ** 2
loss.backward()
print(w.grad.item())                        # -32.0 : added up!
```

By hand: the derivative of `(2w - 10) ** 2` is `2 * (2w - 10) * 2`, with w = 3 that's -16. Right.

The second call gives -32, because PyTorch **adds up** gradients instead of replacing them. That's why there's a `zero_grad()` in every loop. Forgetting it is one of the most frequent mistakes, and there's no message.

When you're only using the model, switch the recording off. It saves memory and time:

```python
with torch.inference_mode():
    print((w * 2).requires_grad)            # False
```

```mermaid
flowchart LR
    W["w = 3"] -->|"x 2"| A["6"] -->|"- 10"| B["-4"] -->|"squared"| L["loss = 16"]
    L -.->|"2 x -4 = -8"| B
    B -.->|"-8 x 1 = -8"| A
    A -.->|"-8 x 2 = -16"| W
```

**How to read this diagram**

The calculation is `(w * 2 - 10)` squared, with `w = 3`. Solid arrows are the calculation, and dotted ones are `backward()`.

1. **Forwards:** 3 times 2 is 6. Minus 10 is -4. Squared is 16. That's the loss.
2. **Backwards, through the square:** how does the loss change if the -4 changes a little? 2 times -4, so -8.
3. **Through the minus 10:** a fixed number changes nothing about this, so times 1. It stays at -8.
4. **Through the times 2:** -8 times 2 is -16.

The gradient of `w` is -16. It's negative, so `w` has to become larger. That's right: with `w = 5`, the loss would be 0.

From the loss back to `w`, you multiply at every step. PyTorch does exactly this by itself, also for millions of values.

## 3. The model

```python
from torch import nn

class TicketNet(nn.Module):
    def __init__(self, features: int, hidden: int = 64, classes: int = 3):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Linear(features, hidden), nn.ReLU(), nn.Dropout(0.1),
            nn.Linear(hidden, hidden), nn.ReLU(),
            nn.Linear(hidden, classes),                 # logits, no softmax
        )

    def forward(self, x):
        return self.layers(x)

torch.manual_seed(0)
model = TicketNet(20)
print(sum(p.numel() for p in model.parameters()), "parameters")
print(model(torch.randn(8, 20)).shape)
```

```text
5699 parameters
torch.Size([8, 3])
```

`nn.Linear` is `x @ W + b`. The class registers all the weights, so that `model.parameters()` finds them.

**No softmax at the end:** `nn.CrossEntropyLoss` expects the logits and does it itself, in a numerically safer way. A softmax in the model would be applied twice. It then still learns, but badly, and there's no message.

## 4. Data: Dataset and DataLoader

```python
from sklearn.datasets import make_classification
from torch.utils.data import DataLoader, TensorDataset, random_split

X, y = make_classification(3000, 20, n_informative=8, n_classes=3, class_sep=1.2, random_state=0)
X = torch.tensor(X, dtype=torch.float32)
y = torch.tensor(y, dtype=torch.long)                  # classes as whole numbers
train_set, val_set = random_split(TensorDataset(X, y), [2400, 600], generator=torch.Generator().manual_seed(0))
train_loader = DataLoader(train_set, batch_size=64, shuffle=True)
val_loader = DataLoader(val_set, batch_size=256)
xb, yb = next(iter(train_loader))
print(xb.shape, yb.shape, len(train_loader), "batches")
```

```text
torch.Size([64, 20]) torch.Size([64]) 38 batches
```

For your own data, you write a class with `__len__` and `__getitem__`. For large amounts, `num_workers` loads in parallel, and `pin_memory=True` speeds up the copying onto the graphics card. If the GPU is only 30% busy, loading is nearly always the reason.

## 5. The training loop

```mermaid
flowchart LR
    A["batch"] --> B["forward:<br/>logits"]
    B --> C["loss"]
    C --> D["zero_grad"]
    D --> E["backward:<br/>gradients"]
    E --> F["step:<br/>change weights"]
    F --> A
```

**How to read this diagram**

This circle runs once for each batch. You'll find the same boxes as lines in the code.

1. **Take a batch,** for example 64 examples.
2. **Forward:** the model calculates its predictions, the logits.
3. **Loss:** how wrong are they?
4. **`zero_grad`:** delete the gradients of the last round.
5. **`backward`:** calculate the new gradients.
6. **`step`:** change the weights a little.
7. **The next batch.**

Step 4 looks unnecessary, but it's the most common mistake. PyTorch **adds** new gradients to the old ones. If you forget it, the gradients get larger with every round, and the training runs out of control, without any error message.

When all the batches have been used once, that's one **epoch**.

```python
loss_fn = nn.CrossEntropyLoss()

def evaluate(model, loader):
    model.eval()                                       # dropout off
    total, right, n = 0.0, 0, 0
    with torch.inference_mode():
        for xb, yb in loader:
            logits = model(xb)
            total += loss_fn(logits, yb).item() * len(yb)
            right += (logits.argmax(1) == yb).sum().item()
            n += len(yb)
    return total / n, right / n

def train(model, epochs, rate=1e-3, seed=0):
    torch.manual_seed(seed)
    optimizer = torch.optim.AdamW(model.parameters(), lr=rate, weight_decay=0.01)
    best, best_state = float("inf"), None
    for epoch in range(1, epochs + 1):
        model.train()                                  # dropout on
        seen = 0.0
        for xb, yb in train_loader:
            loss = loss_fn(model(xb), yb)              # 1. forward and loss
            optimizer.zero_grad()                      # 2. forget old gradients
            loss.backward()                            # 3. new gradients
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)   # 4. limit them
            optimizer.step()                           # 5. change the weights
            seen += loss.item() * len(yb)
        val_loss, val_acc = evaluate(model, val_loader)
        if val_loss < best:
            best, best_state = val_loss, {k: v.clone() for k, v in model.state_dict().items()}
        if epoch in (1, 2, 5, 10, 20, 40):
            print(f"epoch {epoch:2}  train {seen / len(train_set):.3f}  val {val_loss:.3f}  right {val_acc:.3f}")
    model.load_state_dict(best_state)
    return model, optimizer

model, optimizer = train(TicketNet(20), 40)
print("best state:", [round(v, 3) for v in evaluate(model, val_loader)])
```

```text
epoch  1  train 0.899  val 0.686  right 0.750
epoch  2  train 0.572  val 0.457  right 0.827
epoch  5  train 0.362  val 0.319  right 0.882
epoch 10  train 0.266  val 0.251  right 0.905
epoch 20  train 0.180  val 0.199  right 0.927
epoch 40  train 0.125  val 0.183  right 0.930
best state: [0.177, 0.932]
```

Learn these five steps by heart. They're the same for GPT.

`model.train()` and `model.eval()` don't start anything. They only switch the behaviour of layers such as dropout. Whoever forgets `eval()` gets results that vary with each call.

At the end, the training loss is clearly below the validation loss: the model knows the training data better than new ones. With still more epochs, the validation loss would rise again. That's overfitting, and that's why the loop keeps the best state.

## 6. Saving and loading

```python
torch.save({"model": model.state_dict(), "optimizer": optimizer.state_dict(), "config": {"features": 20}, "epoch": 40}, "/tmp/ticket.pt")

saved = torch.load("/tmp/ticket.pt", weights_only=True)
again = TicketNet(**saved["config"])
again.load_state_dict(saved["model"])
again.eval(); model.eval()
sample = X[:5]
print(torch.equal(again(sample), model(sample)), again(sample).softmax(1)[0].detach().numpy().round(3))
```

```text
True [0. 0. 1.]
```

- Save the **weights** (`state_dict`) and not the whole object, plus the settings that you need for building the model.
- If you want to **carry on training**, also save the optimiser.
- **`weights_only=True`** (the default in newer versions): old `.pt` files can contain executable code. For exchange, the **safetensors** format is used, which can only contain numbers. Never load a `.pt` or `.bin` from strangers without this protection.

## 7. Making it quicker

```python
model = TicketNet(20).to("cuda")
model = torch.compile(model)                                      # translates the model into quicker code

for xb, yb in train_loader:
    xb, yb = xb.to("cuda", non_blocking=True), yb.to("cuda", non_blocking=True)
    with torch.autocast("cuda", dtype=torch.bfloat16):            # calculate with 16 bit
        loss = loss_fn(model(xb), yb)
    ...
```

- **bfloat16**: half the memory, often twice as quick, hardly any loss in quality.
- **`torch.compile`**: often 20 to 100% quicker, after a slow first run.
- **Gradient accumulation**: if the batch doesn't fit, call `backward()` on four small ones, and only then `step()`. The adding up from section 2 is useful here (divide the loss by 4).
- **Several GPUs**: DDP and FSDP. For most cases, Hugging Face **Accelerate** does this for you with a few lines.

## 8. Finding mistakes

Before you train for hours, **overfit one single batch**:

```python
torch.manual_seed(0)
net = TicketNet(20)
opt = torch.optim.AdamW(net.parameters(), lr=3e-3)
xb, yb = next(iter(train_loader))
print("expected at the start:", round(float(torch.log(torch.tensor(3.0))), 3))
for i in range(301):
    loss = loss_fn(net(xb), yb)
    if i in (0, 100, 300): print(i, round(loss.item(), 4))
    opt.zero_grad(); loss.backward(); opt.step()
```

```text
expected at the start: 1.099
0 1.0946
100 0.0061
300 0.0005
```

Two checks in one:

1. **The loss at the start** should be about `ln(number of classes)`: with 3 classes, 1.099. If it's much higher, something's wrong with the output or the labels.
2. **64 examples have to be learned by heart**, towards 0. If it doesn't manage that, there's a mistake in the code, and more data won't help.

These two minutes save days.

## How an AI Engineer uses this

You have 9,000 tickets with embeddings of 256 dimensions and 14 categories. Logistic regression manages 88% ([2: Linear and logistic regression](../topic_01_ml_foundations/02_linear_models.md)). You'd like to know whether a small network does better.

- Check with one batch: the loss goes to 0. The code is right.
- `TicketNet(256, hidden=256, classes=14)`: 89.5% after 12 epochs, on the CPU in 20 seconds. After that, the validation loss rises.
- The gain is 1.5 points. Within the variation? You repeat it with five different seeds: 89.1 to 89.8. The gain is real, but small.

You stay with logistic regression: one file, no PyTorch in the image (3 GB less), easy to explain. This decision **against** the network is good engineering. You only know that it's right because you tried it out in one hour.

## Common mistakes

- Forgetting `zero_grad()`.
- Softmax in the model **and** `CrossEntropyLoss`.
- Forgetting `model.eval()`, or not switching back to `train()`.
- `loss` instead of `loss.item()` in a list: keeps the entire recording in memory, until it's full.
- Labels as decimal numbers, or not beginning at 0.
- Loading a foreign `.pt` file.
- Starting for hours without the check with one batch.

## Interview questions with answers

**Question 1: Describe a training loop in PyTorch.**

**Answer:** For each epoch, I set the model to training mode and go through the batches: forward, loss, delete the old gradients, `backward()`, possibly limit the gradients, `optimizer.step()`. Then I evaluate on the validation data, in evaluation mode and without gradients, and keep the best state. I log training and validation loss together, because their gap shows overfitting. Before a long run, I check whether the model can learn a single batch by heart.

**Why it matters:** Often as a task: "write it down". The order and `zero_grad` have to be right.

**Real example:** A colleague's training was unstable for days. `zero_grad()` was missing, so the gradients grew with every step.

**Follow-up:** Why does PyTorch add up gradients at all? **Answer:** It makes gradient accumulation possible, and models in which a weight is used in several places.

---

**Question 2: The GPU is only 25% busy. What do you do?**

**Answer:** Probably the GPU is waiting for data. I measure how long loading and computing take per step. Then: more workers in the data loader, prepare data beforehand instead of during training, `pin_memory`, a faster disk. If the batch is very small, I increase it. I also look for unnecessary `.item()` or `print` in each step, because these make the CPU wait for the GPU.

**Why it matters:** GPU hours are expensive, and this mistake is extremely frequent.

**Real example:** Tokenising during training cost 70% of the time. Done once beforehand, the run took 3 instead of 9 hours.

**Follow-up:** And if the memory is full instead? **Answer:** Smaller batch with accumulation, bfloat16, gradient checkpointing, then LoRA or a smaller model.

### More questions, short answers

1. **What's a `state_dict`?** A dictionary with all weights by name.
2. **`eval()` or `inference_mode()`?** The first changes layers such as dropout, the second switches off the recording. You need both.
3. **What does `requires_grad` do?** It says whether a gradient is calculated for the tensor. For freezing layers, one sets it to `False`.
4. **Why safetensors?** It only contains numbers and no executable code.

## Quick revision

```text
model.train()
for xb, yb in loader:
    loss = loss_fn(model(xb), yb)
    optimizer.zero_grad(); loss.backward(); optimizer.step()
model.eval() + torch.inference_mode() for evaluating
```

- Shape, dtype, device.
- Logits into the cross-entropy.
- One batch by heart first.
- Save the weights, settings, optimiser.

## Quick self-check

1. Your loss at the start with 10 classes is 8.5. Suspicious?
2. What happens if you forget `zero_grad()`?
3. You collect `losses.append(loss)`, and the memory runs full. Why?

<details>
<summary>Answers</summary>

1. Yes. About 2.3 would be expected, which is `ln(10)`.
2. The gradients of all previous batches are added up, and the steps become wrong and larger.
3. Each `loss` keeps the recording of its whole calculation. `loss.item()` only keeps the number.

</details>

## Resources

- [PyTorch: learn the basics](https://docs.pytorch.org/tutorials/beginner/basics/intro.html): the official introduction
- [Andrej Karpathy: a recipe for training neural networks](https://karpathy.github.io/2019/04/25/recipe/): how to proceed systematically
- [PyTorch performance tuning guide](https://docs.pytorch.org/tutorials/recipes/recipes/tuning_guide.html): all the tricks for speed

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Deep learning with PyTorch.

**Previous:** [6: Neural networks](06_neural_networks.md) · **Next:** [8: Training well](08_training_well.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2013_ml_and_deep_learning/topic_02_deep_learning/07_pytorch_training_loop.md)*
