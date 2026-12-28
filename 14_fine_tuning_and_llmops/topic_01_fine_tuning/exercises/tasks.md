# Exercises for Topic 1: Fine-tuning

[All topics](../../README.md)

**Sub-topics:** [1: Fine-tuning, RAG or a better prompt](../01_when_to_fine_tune.md) · [2: Preparing training data](../02_training_data.md) · [3: LoRA and QLoRA](../03_lora_and_qlora.md) · [4: Preference tuning and distillation](../04_alignment_and_distillation.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | A training dataset | [2](../02_training_data.md), [1](../01_when_to_fine_tune.md) | [`build.py`](build.py), [`check.py`](check.py), [`test_ex1.py`](test_ex1.py), [`dataset_card.md`](dataset_card.md) | to do |
| Exercise 2 | LoRA, by hand and with a library | [3](../03_lora_and_qlora.md) | [`lora.py`](lora.py), [`train.py`](train.py), [`compare.py`](compare.py), [`test_ex2.py`](test_ex2.py), [`ex2.md`](ex2.md) | to do |
| Exercise 3 | Preferences | [4](../04_alignment_and_distillation.md) | [`pairs.py`](pairs.py), [`dpo.py`](dpo.py), [`ex3.md`](ex3.md) | to do |
| Exercise 4 | A reward that can't be cheated | [4](../04_alignment_and_distillation.md) | [`reward.py`](reward.py), [`test_ex4.py`](test_ex4.py), [`ex4.md`](ex4.md) | to do |
| Bonus | Distil a function of your own | [4](../04_alignment_and_distillation.md), [5](../../topic_02_llmops/05_quantization.md) | [`collect.py`](collect.py), [`filter.py`](filter.py), [`train.py`](train.py), [`report.md`](report.md) | to do |

---

## Exercise 1: A training dataset

**File:** [`build.py`](build.py), [`check.py`](check.py), [`test_ex1.py`](test_ex1.py), [`dataset_card.md`](dataset_card.md) · **Sub-topics:** [2](../02_training_data.md), [1](../01_when_to_fine_tune.md)

Build a dataset that you'd dare to train with. The task: assign short texts to 6 to 10 categories, as JSON.

**The full task**

```text
1. A guideline of one page: each category with a definition, two examples and a borderline case. One of them is "unclear".
2. At least 600 examples: 200 real or public ones, the rest synthetic. Control the variety with at least 4 properties.
3. check.py finds: wrong format, invalid values, personal data, duplicates, near duplicates, contradictions.
   For each kind of mistake, there's a test with a planted example.
4. Balance: no category over 25%, "unclear" at least 10%.
5. Split into train, val and test by origin or customer. No near duplicate between the parts.
6. Label 50 test cases a second time after a day, without looking. How often do you agree with yourself?
7. dataset_card.md: version, hash, sources, rights, known gaps.
```

**Hints**

- For near duplicates, the overlap of words is enough at the beginning. Embeddings are better.
- Your agreement with yourself is the upper limit of what a model can reach on your test.

**Expected result**

- `check.py` ends without a finding on your data, and finds all the planted mistakes.
- You've read 100 examples yourself and corrected at least a few.

---

## Exercise 2: LoRA, by hand and with a library

**File:** [`lora.py`](lora.py), [`train.py`](train.py), [`compare.py`](compare.py), [`test_ex2.py`](test_ex2.py), [`ex2.md`](ex2.md) · **Sub-topics:** [3](../03_lora_and_qlora.md)

First understand it, then use it. For exercises 2 and 3, a free GPU is useful, for example in Google Colab or Kaggle. If you have none, take a model with fewer than a billion parameters and 200 examples. That also works on a CPU.

**The full task**

```text
1. lora.py: your own LoRA layer around nn.Linear, with merge. Tests: unchanged at the start, the base receives no gradient,
   merged gives the same output as unmerged.
2. train.py: SFT with TRL and PEFT, with the data from exercise 1. All settings as arguments. Model commit fixed.
3. Before the training, print one example exactly as the model sees it, and count how many are cut off.
4. compare.py on the same test cases: small model with a prompt, small model with LoRA, one large model through the API with a prompt.
   Accuracy with uncertainty, share of valid JSON, seconds, costs per 1,000 cases.
5. Three runs with only one difference each: r = 4 or 32, only attention or all-linear, 200 or all examples.
6. 20 general questions before and after. Has something got worse?
```

**Hints**

- Stop after 50 steps first and read ten answers.
- If the result is no better than with the prompt, look at the template before you look at the settings.

**Expected result**

- A table with at least 6 rows, and a recommendation in three sentences. "Not worthwhile" is also a valid result.

---

## Exercise 3: Preferences

**File:** [`pairs.py`](pairs.py), [`dpo.py`](dpo.py), [`ex3.md`](ex3.md) · **Sub-topics:** [4](../04_alignment_and_distillation.md)

Give a small model a style, with pairs instead of ideal answers.

**The full task**

```text
1. An aim that can be measured with a program, for example: at most 3 sentences, no opening phrase, always a source in brackets.
2. 300 pairs (prompt, chosen, rejected). For 50 of them, both versions are equally long, or the model only learns length.
3. DPO with TRL on the model from exercise 2 or on a small instruct model.
4. Before and after: share that keeps to the aim, average length, share of correct answers, share of refusals.
5. Find one side effect that you didn't want. Correct it with additional pairs.
```

**Hints**

- `beta` larger means closer to the original model.

**Expected result**

- The aim rises clearly, and you can show the side effect with numbers.

---

## Exercise 4: A reward that can't be cheated

**File:** [`reward.py`](reward.py), [`test_ex4.py`](test_ex4.py), [`ex4.md`](ex4.md) · **Sub-topics:** [4](../04_alignment_and_distillation.md)

You don't need any training here. You write the checker, and then try to trick it yourself.

**The full task**

```text
1. Task for the model: a Python function from a description. reward(answer, task) gives a number from 0 to 1.
2. Points for: correct form, runs, passes visible tests, passes hidden tests. Decide on the weights and give reasons.
3. The code runs isolated: own process, time limit, no network, limited memory.
4. Now you're the model. Find at least 6 ways to a high reward without solving the task
   (returning the expected values firmly, sys.exit(0), changing the test, except: pass ...).
5. Close all six. Each one becomes a test.
6. advantages(rewards) as in the note, and try it with groups of 4, 8 and 16 answers with a 5% chance of success. What do you notice?
```

**Hints**

- For point 6: in how many groups is there no success at all? Those teach nothing.

**Expected result**

- Six attacks, six tests, all with a reward under 0.3.

---

## Bonus: Distil a function of your own

**File:** [`collect.py`](collect.py), [`filter.py`](filter.py), [`train.py`](train.py), [`report.md`](report.md) · **Sub-topics:** [4](../04_alignment_and_distillation.md), [5](../../topic_02_llmops/05_quantization.md)

Replace a large model with a small one, for one task from an earlier subject.

```text
1. Choose a function that calls a large model today, for example the ticket classification or the query rewriting.
2. Read the provider's terms: may you use its answers for this? If not, use an open model with a free licence as the teacher.
3. 2,000 inputs. The teacher answers three times each. Keep only what agrees and passes the format check.
4. Train the student with a short prompt.
5. Test on 200 cases labelled by hand: teacher, student with a prompt, student trained.
6. Break-even: from how many calls a month is it worthwhile, including your working time?
```

**Expected result**

- One page with quality, latency, costs and an honest recommendation.
