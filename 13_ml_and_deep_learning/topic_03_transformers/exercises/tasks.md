# Exercises for Topic 3: Transformers

[All topics](../../README.md)

**Sub-topics:** [9: Attention and transformers](../09_attention_and_transformers.md) · [10: Tokenizers and generation](../10_tokenizers_and_generation.md) · [11: Hugging Face basics](../11_hugging_face_basics.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | Attention by hand | [9](../09_attention_and_transformers.md) | [`ex1.py`](ex1.py), [`test_ex1.py`](test_ex1.py), [`ex1.md`](ex1.md) | to do |
| Exercise 2 | Your own small GPT | [9](../09_attention_and_transformers.md), [10](../10_tokenizers_and_generation.md) | [`gpt.py`](gpt.py), [`ex2.md`](ex2.md) | to do |
| Exercise 3 | What does a language cost? | [10](../10_tokenizers_and_generation.md) | [`ex3.py`](ex3.py), [`ex3.md`](ex3.md) | to do |
| Exercise 4 | From the Hub into a product | [11](../11_hugging_face_basics.md) | [`ex4.py`](ex4.py), [`serve.py`](serve.py), [`ex4.md`](ex4.md) | to do |
| Bonus | Looking inside a model | [9](../09_attention_and_transformers.md), [11](../11_hugging_face_basics.md), [10](../10_tokenizers_and_generation.md) | [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: Attention by hand

**File:** [`ex1.py`](ex1.py), [`test_ex1.py`](test_ex1.py), [`ex1.md`](ex1.md) · **Sub-topics:** [9](../09_attention_and_transformers.md)

Calculate attention yourself until you could explain it at the board.

**The full task**

```text
1. On paper: 3 tokens, 2 dimensions, invented Q, K, V. Calculate shares and result, then check with NumPy.
2. attention(q, k, v, mask) with NumPy, and test it against scaled_dot_product_attention from PyTorch.
3. Several heads, without a loop over the heads.
4. Prove with a test: with the causal mask, a change in the last token doesn't change any earlier output.
5. Show that without positions, the order doesn't matter.
6. In ex1.md: explain it in 10 sentences to somebody who can program but doesn't know ML. Then read it aloud.
```

**Hints**

- For the comparison with PyTorch, take float64.

**Expected result**

- You can explain attention in three minutes without looking at your notes. Record yourself doing it.

---

## Exercise 2: Your own small GPT

**File:** [`gpt.py`](gpt.py), [`ex2.md`](ex2.md) · **Sub-topics:** [9](../09_attention_and_transformers.md), [10](../10_tokenizers_and_generation.md)

Train a language model with your own texts.

**The full task**

```text
1. 1 to 5 MB of text without rights of others (for example old books from Project Gutenberg).
2. Your own BPE tokenizer with 2,000 entries, with the tokenizers library.
3. The model from the notes, a little larger: 4 to 6 blocks, 256 dimensions, context 128. On a free GPU, or smaller on the CPU.
4. Log training and validation loss. A sample of text every 200 steps.
5. Change one thing at a time: without residual connections, without positions, 1 head instead of 8. What does the loss say?
6. Generation with temperature, top-p and a KV cache of your own. Measure the difference in speed.
```

**Hints**

- First with letters and 2 blocks, until everything works.
- The first loss should be about ln(size of the vocabulary).

**Expected result**

- Sentences that look like the original, and a table with the three attempts.

---

## Exercise 3: What does a language cost?

**File:** [`ex3.py`](ex3.py), [`ex3.md`](ex3.md) · **Sub-topics:** [10](../10_tokenizers_and_generation.md)

Measure the tokens of your languages, and draw conclusions for a product.

**The full task**

```text
1. 30 short texts in English and in two more languages with the same content, plus code, JSON and tables of numbers.
2. Count with 3 tokenizers of open models, and with the counter of one provider.
3. Tokens per word and in relation to English. Costs per 10,000 questions.
4. The same table as JSON, Markdown, CSV: how many tokens each?
5. Write your own BPE training with the texts of your language. How far does the number fall?
6. In ex3.md: which model would you take for a product in these languages, and what has to be measured besides the tokens?
```

**Hints**

- Tokenizers can be loaded without the model. They're only a few megabytes.

**Expected result**

- One number per language and model that you can use for estimating costs.

---

## Exercise 4: From the Hub into a product

**File:** [`ex4.py`](ex4.py), [`serve.py`](serve.py), [`ex4.md`](ex4.md) · **Sub-topics:** [11](../11_hugging_face_basics.md)

Choose, check and run a small model from the Hub.

**The full task**

```text
1. Task: a classifier or an embedding model for texts in two languages. Conditions in ex4.md: licence, size, speed.
2. Preselection of 3 from the Hub, with reasons. Licence, origin, commit in a table.
3. Evaluate with 100 examples of your own. With and without the prefix from the model page.
4. Compare: LLM with a prompt, embeddings with logistic regression, the ready-made classifier.
5. An endpoint with FastAPI: load once at the start, batches, fixed commit, offline. p95 with 10 requests at the same time.
6. The model lies in your own storage. Start the container without the internet.
```

**Hints**

- Measure the speed on the machine on which it's supposed to run, not on your laptop.

**Expected result**

- A service that starts without the Hub, and a table that explains your choice.

---

## Bonus: Looking inside a model

**File:** [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) · **Sub-topics:** [9](../09_attention_and_transformers.md), [11](../11_hugging_face_basics.md), [10](../10_tokenizers_and_generation.md)

Examine a small open model as a researcher would.

**The full task**

```text
1. A model with under 1 billion parameters. Read config.json: draw the architecture, and calculate the number of
   parameters yourself. Is it right?
2. For the sentence "The capital of France is", look at the 10 most probable tokens. Then with a wrong fact in front of it.
3. Look at the attention of one layer. Which head looks at the previous word? Which one at the first?
4. Logit lens: apply the output layer after each block. From which block on is the answer right?
5. Uncertainty: compare the probability of the first token of the answer for 50 easy and 50 difficult questions.
   Can wrong answers be recognised by it?
```

**Hints**

- `output_attentions=True` and `output_hidden_states=True`. Perhaps you need `attn_implementation="eager"`.

**Expected result**

- Three observations with a picture or numbers, and one that you can't explain.
