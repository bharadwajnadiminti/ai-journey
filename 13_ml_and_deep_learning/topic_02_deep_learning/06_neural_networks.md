# 6: Neural networks

**[Topic 2: Deep learning with PyTorch](../README.md#topic-2-deep-learning-with-pytorch)** · **Sub-topic 6 of 11** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [5: Clustering and dimension reduction](../topic_01_ml_foundations/05_unsupervised_learning.md) · **Next:** [7: PyTorch and the training loop](07_pytorch_training_loop.md)

---

## Overview

A neural network is made of many small calculations of the kind you already know: weights times inputs, plus bias. In between comes a bend. The great thing about it: enough of them, one behind the other, can learn nearly any relationship. In this sub-topic, you build a network with NumPy only, including **backpropagation**. After that, PyTorch is no longer magic.

**After this sub-topic you can**

- explain what a neuron, a layer and an activation function do
- follow the forward pass with shapes
- derive backpropagation for a small network and check it
- say why depth helps and what makes training unstable
- count the parameters of a network

**Why an AI Engineer needs it:** every LLM is a very large neural network. Terms such as weights, layers, activations, gradients or "7 billion parameters" come from here. Whoever has built it once in small understands fine-tuning, quantization and error messages about shapes.

## 1. One neuron

A neuron multiplies its inputs by weights, adds them up, and sends the result through an **activation function**:

```python
import numpy as np

relu = lambda z: np.maximum(0, z)
inputs = np.array([2.0, -1.0, 0.5])
weights = np.array([0.4, 0.3, -0.8])
z = inputs @ weights + 0.1
print(z.round(2), relu(z).round(2))                  # 0.2 0.2
```

Without the activation function, it would be [2: Linear and logistic regression](../topic_01_ml_foundations/02_linear_models.md). The usual ones:

| Function | What it does | Where |
|---|---|---|
| **ReLU** | Negative becomes 0 | The standard in simple networks |
| **GELU, SiLU** | Like ReLU, but with a soft bend | Transformers |
| **Sigmoid** | Between 0 and 1 | Output for yes or no |
| **Softmax** | Probabilities with the sum 1 | Output for classes, attention |

**Why is the bend necessary?** Several linear layers one after the other are together only one linear layer again: `(x @ A) @ B` is the same as `x @ (A @ B)`. Only the bend makes depth useful.

```python
rng = np.random.default_rng(0)
x, A, B = rng.normal(size=(4, 3)), rng.normal(size=(3, 5)), rng.normal(size=(5, 2))
print(np.allclose((x @ A) @ B, x @ (A @ B)), np.allclose(relu(x @ A) @ B, relu(x @ (A @ B))))      # True False
```

```mermaid
flowchart LR
    A["2.0"] -->|"x 0.4"| S["sum + 0.1<br/>= 0.2"]
    B["-1.0"] -->|"x 0.3"| S
    C["0.5"] -->|"x -0.8"| S
    S --> R["ReLU: negative<br/>becomes 0"] --> O["0.2"]
```

**How to read this diagram**

This is a single neuron with real numbers. On the left are three inputs.

1. **Each input is multiplied by its weight:** 2.0 times 0.4 is 0.8. -1.0 times 0.3 is -0.3. 0.5 times -0.8 is -0.4.
2. **Everything is added up,** along with a fixed value, the bias: 0.8 - 0.3 - 0.4 + 0.1 is 0.2.
3. **ReLU:** if the result were negative, it would become 0. 0.2 is positive, so it stays.
4. **The output is 0.2.**

That's all. A neuron is a sum with a small bend at the end. The weights say how important each input is, and a negative weight means "speaks against it".

What a network can do doesn't come from a single neuron, but from millions of them that pass their results on to each other.

## 2. A layer is a matrix

Many neurons side by side form a **layer**. All the weights together are a matrix, and the whole layer is one multiplication:

```mermaid
flowchart LR
    I["Input<br/>(64, 2)"] --> L1["Layer 1<br/>W1: (2, 16)"]
    L1 --> R["ReLU"]
    R --> L2["Layer 2<br/>W2: (16, 1)"]
    L2 --> S["Sigmoid"]
    S --> P["Probability<br/>(64, 1)"]
```

**How to read this diagram**

The numbers in brackets are the shapes. Follow them from left to right.

1. **Input (64, 2):** 64 examples at the same time (a **batch**), with 2 features each.
2. **Layer 1 with (2, 16):** each example now becomes 16 numbers, because this layer has 16 neurons. `(64, 2) @ (2, 16)` gives `(64, 16)`.
3. **ReLU** changes nothing about the shape.
4. **Layer 2 with (16, 1):** 16 numbers become one.
5. **Sigmoid** makes a probability out of it. In the end, there are 64 of them, one per example.

**The rule for the shapes:** the inner numbers have to be the same and disappear. Nine out of ten errors in deep learning are wrong shapes ([NumPy](../../03_professional_python/topic_04_performance_and_data/15_numpy.md)). When you get such an error, write the shapes next to each other as in this picture, and you'll see the place immediately.

## 3. A task that no straight line can solve

Two rings: inside one class, outside the other. A linear model can't separate them, whatever it does:

```python
def rings(n, rng):
    y = rng.integers(0, 2, n)
    angle, radius = rng.uniform(0, 2 * np.pi, n), np.where(y == 1, 1.0, 2.2) + rng.normal(0, 0.2, n)
    return np.c_[radius * np.cos(angle), radius * np.sin(angle)], y.reshape(-1, 1).astype(float)

X, y = rings(400, np.random.default_rng(1))
from sklearn.linear_model import LogisticRegression
print("linear:", LogisticRegression().fit(X, y.ravel()).score(X, y.ravel()))
```

```text
linear: 0.5875
```

Hardly better than a coin toss.

## 4. Forward, loss, backward

**Forward:** calculate the prediction. **Backward:** calculate for each weight how it has contributed to the error. **Backpropagation** is only the chain rule from school, applied from the back to the front: "The error depends on p, p on z2, z2 on W2."

```python
sigmoid = lambda z: 1 / (1 + np.exp(-z))

def init(sizes, rng):
    return [(rng.normal(0, np.sqrt(2 / a), (a, b)), np.zeros(b)) for a, b in zip(sizes, sizes[1:])]

def forward(params, X):
    (W1, b1), (W2, b2) = params
    z1 = X @ W1 + b1
    a1 = relu(z1)
    p = sigmoid(a1 @ W2 + b2)
    return z1, a1, p

def loss(params, X, y):
    p = np.clip(forward(params, X)[2], 1e-9, 1 - 1e-9)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))

def backward(params, X, y):
    (W1, b1), (W2, b2) = params
    z1, a1, p = forward(params, X)
    n = len(X)
    d2 = (p - y) / n                          # error at the output
    gW2, gb2 = a1.T @ d2, d2.sum(0)
    d1 = (d2 @ W2.T) * (z1 > 0)               # pass it back through W2, and only where ReLU was open
    gW1, gb1 = X.T @ d1, d1.sum(0)
    return [(gW1, gb1), (gW2, gb2)]

params = init([2, 16, 1], np.random.default_rng(0))
print("shapes:", [a.shape for a in forward(params, X)], "loss at the start:", round(loss(params, X, y), 3))
```

```text
shapes: [(400, 16), (400, 16), (400, 1)] loss at the start: 1.44
```

Look at the line `d1`: the error is sent back through the **same** weights through which the signal came. That's why it's called backpropagation. And that the derivative of log loss and sigmoid together is simply `p - y` is no coincidence: that's why one combines them.

```mermaid
flowchart LR
    X["input"] --> L1["layer 1"] --> L2["layer 2"] --> P["prediction"] --> E["loss"]
    E -.->|"whose fault?"| L2
    L2 -.->|"and before that?"| L1
    L1 -.-> U["change all the<br/>weights a little"]
```

**How to read this diagram**

The solid arrows go forwards, and the dotted ones go back.

1. **Forwards:** the input goes through layer 1 and layer 2 to a prediction. The loss says how wrong it is.
2. **Backwards, first question to layer 2:** how much are you to blame for this mistake?
3. **Then to layer 1:** and how much are you, since you supplied layer 2 with its values?
4. **At the end,** all the weights are changed a little, each one according to its share.

The way back is called **backpropagation**. The trick is the order: from the back to the front, each layer can use the result of the one behind it. So one single pass is enough for all the weights, instead of trying out each one individually. With a billion weights, nothing else would be possible.

## 5. Check whether it's right

Whenever you calculate gradients yourself: compare them with a tiny change (as in [2](../topic_01_ml_foundations/02_linear_models.md#3-the-gradient-which-way-is-down)):

```python
g = backward(params, X, y)
W1 = params[0][0]
h = 1e-6
W1[0, 3] += h; up = loss(params, X, y)
W1[0, 3] -= 2 * h; down = loss(params, X, y)
W1[0, 3] += h
print("backprop", round(float(g[0][0][0, 3]), 7), "| tried", round((up - down) / (2 * h), 7))
```

```text
backprop 0.0030372 | tried 0.0030372
```

Trying would need two calculations **per weight**. With 7 billion weights: impossible. Backpropagation delivers all of them with roughly twice the effort of one forward pass. This is the discovery that everything is built on.

## 6. Training

```python
rng = np.random.default_rng(0)
rate = 0.5
for epoch in range(201):
    order = rng.permutation(len(X))
    for start in range(0, len(X), 64):                            # small groups: mini-batches
        i = order[start:start + 64]
        params = [(W - rate * gW, b - rate * gb) for (W, b), (gW, gb) in zip(params, backward(params, X[i], y[i]))]
    if epoch in (0, 5, 20, 50, 200):
        right = ((forward(params, X)[2] > 0.5) == y).mean()
        print(f"epoch {epoch:3}  loss {loss(params, X, y):.3f}  right {right:.3f}")

X_new, y_new = rings(1000, np.random.default_rng(99))
print("new data:", ((forward(params, X_new)[2] > 0.5) == y_new).mean())
```

```text
epoch   0  loss 0.616  right 0.630
epoch   5  loss 0.257  right 0.995
epoch  20  loss 0.054  right 0.998
epoch  50  loss 0.021  right 0.998
epoch 200  loss 0.006  right 1.000
new data: 0.998
```

From coin toss to nearly perfect, with 65 numbers and 40 lines of code. The terms:

- **Batch**: how many examples per step. **Step**: one change of the weights. **Epoch**: once through all the data.
- Small batches are quicker, and their noise even helps against getting stuck.

## 7. What have the layers learned?

The first layer turns 2 numbers into 16 new ones, in which the task has become simple enough for a straight line:

```python
_, hidden, _ = forward(params, X)
print("linear on the raw data:", LogisticRegression().fit(X, y.ravel()).score(X, y.ravel()),
      "| linear on the hidden layer:", LogisticRegression().fit(hidden, y.ravel()).score(hidden, y.ravel()))
```

```text
linear on the raw data: 0.5875 | linear on the hidden layer: 0.9975
```

That's the heart of **deep learning**: networks learn useful **representations** by themselves. Nobody had to say "calculate the distance from the centre". In a language model, the layers learn in the same way, from letters and words to meaning. And embeddings are nothing other than such a hidden layer ([Embeddings](../../07_rag/topic_01_retrieval_basics/02_embeddings.md)).

## 8. Counting parameters

```python
def count(sizes):
    return sum(a * b + b for a, b in zip(sizes, sizes[1:]))

print(count([2, 16, 1]), f"{count([784, 512, 256, 10]):,}")               # 65 535,818
for name, billion in (("small", 4), ("medium", 30), ("large", 120)):
    print(f"{name:7} {billion:4} billion: {billion * 2:4} GB in 16 bit, {billion / 2:5} GB in 4 bit")
```

```text
65 535,818
small      4 billion:    8 GB in 16 bit,   2.0 GB in 4 bit
medium    30 billion:   60 GB in 16 bit,  15.0 GB in 4 bit
large    120 billion:  240 GB in 16 bit,  60.0 GB in 4 bit
```

The memory for an open model follows directly from the number of its parameters. With 2 bytes per weight, a model with 30 billion needs 60 GB just to be loaded ([Quantization](../../14_fine_tuning_and_llmops/topic_02_llmops/05_quantization.md)).

## 9. Why deep networks were difficult

When the signal passes through 50 layers, it's multiplied 50 times. If that's a little less than 1 each time, nothing is left of it (**vanishing gradients**), if it's a little more, it explodes:

```python
def size_after(layers, scale, rng=np.random.default_rng(0)):
    a = rng.normal(size=(64, 256))
    for _ in range(layers):
        a = relu(a @ rng.normal(0, scale / np.sqrt(256), (256, 256)))
    return a.std()

print("50 layers, scale 1.0 / sqrt 2 / 2.0:", [f"{size_after(50, s):.1e}" for s in (1.0, np.sqrt(2), 2.0)])
```

```text
50 layers, scale 1.0 / sqrt 2 / 2.0: ['9.9e-09', '1.3e+00', '1.6e+07']
```

Three inventions solved it, and all three are in every transformer:

- **Proper initial values**: the middle case, called He initialisation. That's the `np.sqrt(2 / a)` in `init`.
- **Normalisation** (LayerNorm, RMSNorm): brings the values back to a sensible size after each layer.
- **Residual connections**: `output = x + layer(x)`. The signal has a direct way past the layer, and each layer only has to learn a small correction.

## How an AI Engineer uses this

You'll rarely write a network by hand. But you'll constantly make decisions that depend on it:

- *"Out of memory" during fine-tuning.* You know that backpropagation has to keep all the intermediate results of the forward pass. So you halve the batch size, and not the model.
- *The loss is `nan` after 100 steps.* You know: exploded. Learning rate down, gradient clipping on ([8: Training well](08_training_well.md)).
- *A colleague wants to put three linear layers behind the embedding without anything in between.* You know that it's the same as one.
- *"Does the 32B model fit on our card with 24 GB?"* You calculate in your head: 64 GB in 16 bit, 16 GB in 4 bit, plus room for the cache. Only quantized, and just barely.

And in the interview, you can draw backpropagation on the board with two layers. This isn't asked everywhere, but if it is, most fail at it.

## Common mistakes

- No activation between linear layers.
- All initial weights at 0: then all neurons of a layer learn the same thing.
- Reading "backpropagation" as "learning". It only calculates the gradients. The optimiser changes the weights.
- A neural network for 500 rows of a table.
- Not writing down the shapes.

## Interview questions with answers

**Question 1: Explain backpropagation.**

**Answer:** In the forward pass, the network calculates layer by layer up to the loss, and remembers the intermediate results. Backpropagation then goes from the back to the front and uses the chain rule to calculate, for each weight, how the loss changes if the weight changes. Each layer receives the gradient at its output and calculates two things from it: the gradients of its own weights, and the gradient at its input, which it passes on. The effort is around two to three times one forward pass, regardless of how many weights there are. The optimiser then does the step.

**Why it matters:** The basic question for everything that's called deep learning.

**Real example:** Because the intermediate results have to be kept, training needs several times the memory of using the model. Gradient checkpointing exchanges this for computing time.

**Follow-up:** Why do you need less memory for inference? **Answer:** No gradients, no intermediate results for the way back, and no state of the optimiser.

---

**Question 2: Why do neural networks need activation functions?**

**Answer:** Because several linear layers together are only a linear function again. The bend in between makes it possible to put curves and combinations together. ReLU is simple and keeps the gradient for positive values at 1, so it doesn't vanish so quickly. In transformers, one mostly uses softer versions such as GELU or SwiGLU.

**Why it matters:** Short question, but whoever only knows "for non-linearity" can't explain what that means.

**Real example:** For two rings, a linear model gets under 60%, and with 16 ReLU neurons in between, over 99%.

**Follow-up:** What's a dead ReLU? **Answer:** A neuron that only gets negative values. Its output and its gradient are 0, so it never learns again. Often caused by a learning rate that's too large.

### More questions, short answers

1. **Epoch, batch, step?** Once through all the data, a group of examples, one change of the weights.
2. **What do residual connections bring?** A direct way for signal and gradient past each layer.
3. **What's a hidden layer?** One between input and output. It contains a learned representation.
4. **How many parameters does a layer from 100 to 50 have?** 5,050, with bias.

## Quick revision

```text
layer:    a = relu(X @ W + b)
forward:  up to the loss, remember the intermediate results
backward: chain rule from the back to the front, all gradients in one go
step:     W = W - rate * gradient
```

- Without a bend, no depth.
- Networks learn representations.
- Initial values, normalisation, residuals make depth possible.

## Quick self-check

1. `(32, 128) @ (128, 10)`: which shape comes out?
2. Why does training need much more memory than inference?
3. All weights start with 0. What happens?

<details>
<summary>Answers</summary>

1. `(32, 10)`.
2. The intermediate results for the way back, the gradients, and the state of the optimiser come on top.
3. All neurons of a layer get the same gradient and stay the same. With ReLU, nothing at all is learned.

</details>

## Resources

- [3Blue1Brown: neural networks](https://www.3blue1brown.com/topics/neural-networks): the best explanation in pictures
- [Andrej Karpathy: Neural Networks: Zero to Hero](https://karpathy.ai/zero-to-hero.html): building everything from scratch, up to GPT
- [TensorFlow Playground](https://playground.tensorflow.org/): try out layers and neurons in the browser

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Deep learning with PyTorch.

**Previous:** [5: Clustering and dimension reduction](../topic_01_ml_foundations/05_unsupervised_learning.md) · **Next:** [7: PyTorch and the training loop](07_pytorch_training_loop.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2013_ml_and_deep_learning/topic_02_deep_learning/06_neural_networks.md)*
