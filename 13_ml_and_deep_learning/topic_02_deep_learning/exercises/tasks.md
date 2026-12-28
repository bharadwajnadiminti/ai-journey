# Exercises for Topic 2: Deep learning with PyTorch

[All topics](../../README.md)

**Sub-topics:** [6: Neural networks](../06_neural_networks.md) · [7: PyTorch and the training loop](../07_pytorch_training_loop.md) · [8: Training well](../08_training_well.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | A network without a library | [6](../06_neural_networks.md) | [`ex1.py`](ex1.py), [`test_ex1.py`](test_ex1.py) | to do |
| Exercise 2 | Your own training loop | [7](../07_pytorch_training_loop.md) | [`train.py`](train.py), [`model.py`](model.py), [`test_ex2.py`](test_ex2.py) | to do |
| Exercise 3 | Find the mistakes | [7](../07_pytorch_training_loop.md), [8](../08_training_well.md) | [`broken.py`](broken.py), [`fixed.py`](fixed.py), [`ex3.md`](ex3.md) | to do |
| Exercise 4 | Tuning with a budget | [8](../08_training_well.md) | [`ex4.py`](ex4.py), [`ex4.md`](ex4.md) | to do |
| Bonus | Out of memory | [8](../08_training_well.md), [7](../07_pytorch_training_loop.md) | [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: A network without a library

**File:** [`ex1.py`](ex1.py), [`test_ex1.py`](test_ex1.py) · **Sub-topics:** [6](../06_neural_networks.md)

Write a network with NumPy that recognises handwritten digits.

**The full task**

```text
1. Data: load_digits from scikit-learn (1,797 images with 8 x 8 points).
2. Any number of layers: Network([64, 32, 10]). ReLU inside, softmax and cross-entropy at the end.
3. forward, backward, step. Check all gradients against tiny changes, as a test.
4. Training with mini-batches. At least 95% on the test data.
5. Try out: all weights at 0, a learning rate of 5, without ReLU. What happens, and why?
6. Which digits are confused with each other? Look at 5 mistakes.
```

**Hints**

- Write the shape as a comment behind every line.
- Test the gradient with float64, or the comparison will be inaccurate.

**Expected result**

- Over 95%, and gradient tests with a deviation under 1e-6.

---

## Exercise 2: Your own training loop

**File:** [`train.py`](train.py), [`model.py`](model.py), [`test_ex2.py`](test_ex2.py) · **Sub-topics:** [7](../07_pytorch_training_loop.md)

Write a training script that you'd use again in the next project.

**The full task**

```text
1. Task: assign tickets or news to 5 or more categories, with ready-made embeddings as the input.
2. Script with arguments: rate, epochs, batch, width, seed. Everything is logged as JSONL.
3. Validation after each epoch, best state is kept, stops when there's no improvement for 5 epochs.
4. Save and carry on: a run with an interruption gives the same result as one without.
5. Before each training, automatically: loss at the start plausible? Can one batch be learned by heart?
6. Compare with logistic regression, with 5 seeds.
```

**Hints**

- For point 4, the state of the optimiser and of the random numbers has to be saved as well.

**Expected result**

- The interrupted run ends with exactly the same loss as the continuous one.

---

## Exercise 3: Find the mistakes

**File:** [`broken.py`](broken.py), [`fixed.py`](fixed.py), [`ex3.md`](ex3.md) · **Sub-topics:** [7](../07_pytorch_training_loop.md), [8](../08_training_well.md)

Build ten classic mistakes into a training, and learn to recognise them by their symptoms.

**The full task**

```text
1. Mistakes: zero_grad missing, softmax before the cross-entropy, eval() missing, labels shifted by 1, rate 100 times too
   large, rate 1,000 times too small, data not shuffled (sorted by class), validation data in the training,
   features not scaled, loss kept instead of loss.item().
2. For each: the curve, the numbers, the message (if there is one). A photo or the numbers in ex3.md.
3. For which ones is there no message? Which check would find them?
4. Swap with somebody else, or wait a week and mix the files. Find the mistake only from the curves.
```

**Hints**

- For the memory mistake, watch the memory over 1,000 steps.

**Expected result**

- A table: symptom, probable cause, check. You'll use it again when fine-tuning.

---

## Exercise 4: Tuning with a budget

**File:** [`ex4.py`](ex4.py), [`ex4.md`](ex4.md) · **Sub-topics:** [8](../08_training_well.md)

You've got exactly 30 runs. Get the best out of them.

**The full task**

```text
1. The task from exercise 2, with only 1,000 training examples, so that overfitting becomes a topic.
2. A plan before the first run: what do you try in which order, and why?
3. Learning rate, schedule, width, dropout, weight decay, batch size. One change at a time.
4. The last 5 runs are for the winner with 5 seeds.
5. In comparison: 30 random attempts. Which one wins?
6. Then double the training data instead of tuning. What brings more?
```

**Hints**

- Log everything, including the bad runs. They're part of the result.

**Expected result**

- A diagram of all the runs, and a sentence about what you'd do differently next time.

---

## Bonus: Out of memory

**File:** [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) · **Sub-topics:** [8](../08_training_well.md), [7](../07_pytorch_training_loop.md)

Get a training to run that doesn't fit into the memory.

**The full task**

```text
1. A free GPU, for example in Colab or Kaggle. A model that needs a little more memory than there is.
2. Measure the memory: only the model, after forward, after backward, after the first step. What takes up how much?
3. Five measures one at a time: smaller batch, accumulation, bf16 or fp16, gradient checkpointing, freezing layers.
   Memory and seconds per step each time.
4. Prove with a test that accumulation gives the same gradients as the large batch.
5. In bonus.md: a formula with which you can estimate the need for a model with 8 billion parameters.
```

**Hints**

- `torch.cuda.max_memory_allocated()` and `reset_peak_memory_stats()`.

**Expected result**

- The same training with less than half of the memory, and a table of what each measure costs in time.
