# 4: Preference tuning and distillation

**[Topic 1: Fine-tuning](../README.md#topic-1-fine-tuning)** · **Sub-topic 4 of 7** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [3: LoRA and QLoRA](03_lora_and_qlora.md) · **Next:** [5: Quantization](../topic_02_llmops/05_quantization.md)

---

## Overview

With SFT, you show the model ideal answers. But sometimes, it's easier to say **which of two answers is better** than to write the perfect one. And sometimes, a program can check whether the answer is right. From this, preference tuning (DPO) and reinforcement learning (GRPO) came into being. In addition, you learn **distillation**: a small model learns from a large one.

**After this sub-topic you can**

- explain the way from the raw model to the assistant
- distinguish RLHF, DPO and GRPO
- calculate the DPO loss, and build pairs for it
- write reward functions that can't be cheated
- distil a small model from a large one

**Why an AI Engineer needs it:** in interviews, "how did ChatGPT come from GPT?" is a classic. In practice, distillation is the way in which many companies reduce their costs by 90%.

## 1. The way to the assistant

```mermaid
flowchart LR
    A["Pre-training<br/>predict the next token"] --> B["SFT<br/>imitate ideal answers"]
    B --> C["Preferences<br/>RLHF or DPO"]
    C --> D["Reinforcement with<br/>checkable tasks"]
    D --> E["Assistant"]
```

**How to read this diagram**

Read from left to right how a model that can only continue texts becomes an assistant.

1. **Pre-training:** it predicts the next token, over billions of pages. Then it knows a lot, but it isn't helpful.
2. **SFT:** it imitates ideal answers written by people. It learns the form: a question is followed by an answer.
3. **Preferences:** it's shown two answers to the same question, and one of them was preferred. So it learns what people like, for example a polite tone, which you can hardly describe in rules.
4. **Reinforcement with checkable tasks:** it solves mathematical and programming tasks, and a program checks whether the result is right. That's how it learns to think for longer.
5. **The assistant.**

Each step builds on the previous one and needs much less data. For your own project, you'll at most repeat steps 2 and 3, and never the first one.

- After **pre-training**, the model can continue any text. To a question, it might answer with three more questions, because that's what forums look like.
- After **SFT**, it answers.
- After the **preferences**, it answers in the way people like: helpful, honest, harmless.
- **Reinforcement** with tasks that a program can check (mathematics, code) created the models that think before they answer.

## 2. RLHF

**Reinforcement learning from human feedback**, the original way:

1. People compare pairs of answers.
2. A **reward model** learns from it to give each answer a number.
3. The model is trained to generate answers with a high reward, without moving too far from the original one.

This works, but is laborious: three models at the same time, and unstable. And **reward hacking** occurs: the model finds answers that please the reward model, but not people. For example longer and longer, politer and politer, with more and more lists.

```mermaid
flowchart LR
    P["people compare<br/>pairs of answers"] --> R["reward model learns<br/>to give a number"]
    M["your model"] -->|"answers"| R
    R -->|"reward"| M
```

**How to read this diagram**

There are two models here: your own at the bottom, and a second one that gives marks.

1. **People compare pairs of answers** and say which one is better. That's easier than giving a mark from 1 to 10.
2. **The reward model learns from it** to give a number for any answer. It takes the place of the people, because nobody can judge millions of answers.
3. **Your model writes answers,** and the reward model rates them.
4. **The reward flows back,** and your model does more of what got a high number.

The lower two arrows form a circle that runs very often.

There's a danger in this: your model learns to please the **reward model** and not the people. If this one likes long answers, they get longer and longer without getting better. This is called reward hacking.

## 3. DPO: the same aim, simpler

**Direct preference optimization** does without the reward model. You have triples of `prompt`, `chosen` (better) and `rejected` (worse). The training makes the better one more probable and the worse one less probable, **in comparison with the original model**:

```python
import numpy as np

def dpo_loss(new_chosen, new_rejected, old_chosen, old_rejected, beta=0.1):
    """All values: log probability of the whole answer."""
    advantage = (new_chosen - old_chosen) - (new_rejected - old_rejected)
    return float(np.log1p(np.exp(-beta * advantage)))

print("at the start           ", round(dpo_loss(-40, -38, -40, -38), 3))
print("better one more likely ", round(dpo_loss(-30, -45, -40, -38), 3))
print("the wrong way round    ", round(dpo_loss(-50, -30, -40, -38), 3))
```

```text
at the start            0.693
better one more likely  0.168
the wrong way round     1.953
```

`beta` controls how closely the model stays to the original one.

A miniature that really learns: a "model" with five possible answers, and people prefer the short, exact ones:

```python
import torch

answers = ["30 days.", "30 days, section 4.", "Great question! ...", "I don't know.", "As an AI, I ..."]
old = torch.log_softmax(torch.tensor([1.0, 0.5, 2.0, 0.2, 1.5]), 0)           # the original model likes empty phrases
logits = old.clone().requires_grad_()
pairs = [(1, 2), (1, 4), (0, 2), (1, 0), (0, 4)]                               # (better, worse)
opt = torch.optim.Adam([logits], lr=0.05)
for _ in range(200):
    new = torch.log_softmax(logits, 0)
    loss = sum(-torch.nn.functional.logsigmoid(1.0 * ((new[a] - old[a]) - (new[b] - old[b]))) for a, b in pairs) / len(pairs)
    opt.zero_grad(); loss.backward(); opt.step()
for text, a, b in zip(answers, old.exp(), torch.softmax(logits, 0)):
    print(f"{text:22} before {a.item():.2f}  after {b.item():.2f}")
```

```text
30 days.               before 0.16  after 0.07
30 days, section 4.    before 0.09  after 0.90
Great question! ...    before 0.42  after 0.00
I don't know.          before 0.07  after 0.02
As an AI, I ...        before 0.26  after 0.00
```

The empty phrases are gone, as wished. But notice two side effects. `I don't know.` was in none of the pairs, and nevertheless fell from 7 to 2%: the model has become less willing to admit that it doesn't know something, although nobody wanted that. And the variety is gone: nearly every answer is now the same. That's why, after preference tuning, everything is checked, not only the wished-for change.

With TRL, it looks nearly the same as SFT:

```python
from trl import DPOConfig, DPOTrainer

trainer = DPOTrainer(model="./tickets-sft-v2", train_dataset=pairs,         # columns prompt, chosen, rejected
                     args=DPOConfig(output_dir="out", beta=0.1, learning_rate=5e-6), peft_config=lora)
trainer.train()
```

**Where do pairs come from?** From people who choose between two answers. From corrections: the suggestion of the assistant is `rejected`, the version that the employee sent is `chosen`. That's a treasure that many products already have without knowing it. Or from a judge ([LLM as a judge](../../08_evals_and_observability/topic_01_measuring_quality/04_llm_as_judge.md)).

**When?** First SFT, then DPO, if tone, length or caution aren't right yet. A few hundred to a few thousand pairs are enough.

```mermaid
flowchart LR
    T["prompt"] --> C["chosen: the better answer"] -->|"make it more probable"| M["your model"]
    T --> J["rejected: the worse one"] -->|"make it less probable"| M
```

**How to read this diagram**

DPO reaches the same goal without a second model. For each prompt, there are two answers.

1. **`chosen`:** the better one. Your model is changed so that it would write it with a higher probability.
2. **`rejected`:** the worse one. It becomes less probable.

Both happen in the same step. What counts is the distance between the two.

So a normal training loop with a file of three columns is enough: prompt, chosen and rejected. No reward model, no circle, far fewer things that can go wrong.

You often have such pairs already without knowing it: if a support employee has corrected the suggestion of the model, then the corrected version is `chosen` and the original is `rejected`.

## 4. GRPO: learning from checking

If a program can recognise whether an answer is right, you don't need people. **GRPO** (Group Relative Policy Optimization) generates several answers per task, evaluates each one, and makes those above the average of the group more probable:

```python
def advantages(rewards):
    r = np.array(rewards, float)
    return ((r - r.mean()) / (r.std() + 1e-6)).round(2)

print(advantages([1, 0, 0, 1, 0, 0, 0, 0]))          # two of eight were right
print(advantages([1, 1, 1, 1]))                      # all right: nothing to learn
```

```text
[ 1.73 -0.58 -0.58  1.73 -0.58 -0.58 -0.58 -0.58]
[0. 0. 0. 0.]
```

The heart of it is the **reward function**. Here, for an SQL assistant:

```python
import re
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("CREATE TABLE orders(id, country, amount); INSERT INTO orders VALUES (1,'IN',100),(2,'DE',250),(3,'IN',50);")

def reward(answer: str, expected: list) -> float:
    m = re.search(r"```sql\n(.*?)```", answer, re.S)
    if not m: return 0.0                                           # wrong form
    sql = m.group(1)
    if not re.match(r"\s*select", sql, re.I): return 0.0
    try:
        rows = db.execute(sql).fetchall()
    except sqlite3.Error:
        return 0.1                                                 # right form, but an error
    return 1.0 if rows == expected else 0.2

expected = [(150,)]
for answer in ("```sql\nSELECT sum(amount) FROM orders WHERE country = 'IN'\n```", "```sql\nSELECT sum(amount) FROM orders\n```",
               "```sql\nSELECT summ(amount) FROM orders\n```", "The sum is 150.", "```sql\nSELECT 150\n```"):
    print(reward(answer, expected), answer.replace("\n", " "))
```

```text
1.0 ```sql SELECT sum(amount) FROM orders WHERE country = 'IN' ```
0.2 ```sql SELECT sum(amount) FROM orders ```
0.1 ```sql SELECT summ(amount) FROM orders ```
0.0 The sum is 150.
1.0 ```sql SELECT 150 ```
```

Look at the last line. `SELECT 150` gets the full reward. The model would find that out! **Whatever the reward doesn't check, the model will exploit.** So: several databases with different contents per task, and watch what the best-rewarded answers look like.

GRPO fits everything that can be checked: SQL, code with tests, formats, mathematics, tool calls. It needs a lot of computing time, because generating is part of the training. For tasks of taste ("friendly"), DPO is better.

## 5. Distillation: small learns from large

The practically most important part. The large model (**teacher**) is good and expensive. The small one (**student**) learns from its answers for **one** task.

The simple way (responses as training data):

1. Collect real inputs from operation.
2. The teacher answers, with a careful prompt, perhaps three times with a majority decision.
3. Filter: format right? Checks passed? Do the three agree?
4. SFT of the student with it, but with a **short prompt**.
5. Compare the student with the teacher on test data labelled by hand.

Where one has access to the probabilities, one can also teach with those (**soft labels**). They contain more: "it's a dog, but it looks a bit like a wolf".

```python
import warnings

from sklearn.neural_network import MLPClassifier

warnings.filterwarnings("ignore")                 # it says that it could train longer

rng = np.random.default_rng(0)
def world(n):
    X = rng.normal(size=(n, 12))
    return X, (X[:, 0] + X[:, 1] * X[:, 2] + 0.5 * X[:, 3] + rng.normal(0, 0.3, n) > 0).astype(int)

X_few, y_few = world(150)                         # expensive, labelled by hand
X_teacher, y_teacher = world(20_000)
X_free, _ = world(10_000)                         # from operation, without labels
X_test, y_test = world(5_000)
teacher = MLPClassifier((128, 128), max_iter=30, random_state=0).fit(X_teacher, y_teacher)
small = lambda: MLPClassifier((24,), max_iter=300, random_state=0)
alone = small().fit(X_few, y_few)
student = small().fit(X_free, teacher.predict(X_free))
size = lambda m: sum(w.size for w in m.coefs_)
print(f"teacher       {teacher.score(X_test, y_test):.3f}  ({size(teacher):,} weights)")
print(f"small, alone  {alone.score(X_test, y_test):.3f}  ({size(alone):,} weights)")
print(f"small, taught {student.score(X_test, y_test):.3f}")
```

```text
teacher       0.932  (18,048 weights)
small, alone  0.812  (312 weights)
small, taught 0.932
```

The same small model, the same size. Thanks to the teacher, it reaches the large one, because it saw 10,000 examples instead of 150. With real tasks, a small gap usually remains.

**Legal matters:** many providers forbid using their answers for training competing models. Some offer distillation themselves within their platform, for example Bedrock. With open models with a free licence, it's allowed. Read the terms and write down what you checked.

```mermaid
flowchart LR
    I["real inputs"] --> T["teacher<br/>large, expensive,<br/>long prompt"] --> F{"checks passed?<br/>do three agree?"}
    F -->|"yes"| D["training data"] --> S["student<br/>small, cheap,<br/>short prompt"]
    F -->|"no"| X["leave it out"]
    S --> E["compare with the teacher<br/>on data labelled by hand"]
```

**How to read this diagram**

A large model teaches a small one. Read it from left to right.

1. **Real inputs** from your application, without the answers.
2. **The teacher** answers them. It's large and expensive, but it only has to do this once.
3. **The diamond checks:** does the answer pass your rules? Do three attempts give the same result? If not, it's left out. A mistake of the teacher would otherwise be learned by the student.
4. **The training data** consist of what's left.
5. **The student** learns from it. It's small, cheap, and needs only a short prompt, because the behaviour is now inside it.
6. **Compare it with the teacher,** on data that people have labelled, and not on the teacher's own answers.

This is worth it with a narrow task and many calls, for example sorting 100,000 tickets a day. Look at the licence first: some providers don't allow you to train other models with their answers.

## 6. Overview

| Method | Data | For |
|---|---|---|
| SFT | Input, ideal answer | Format, task, style |
| DPO | Better and worse answer | Tone, length, caution |
| GRPO | Task and checking program | SQL, code, tools, reasoning |
| Distillation | Inputs, teacher | Costs and speed |

Often one after the other: distil (SFT), then DPO with real corrections.

## How an AI Engineer uses this

Your assistant drafts answers for support employees. They change the draft in 58% of cases before sending. In the database: 22,000 pairs of "draft" and "sent".

You realise: that's a preference dataset.

1. **Look at 200 pairs.** What gets changed? Mostly the opening phrase is deleted, the answer is shortened, and a link is added.
2. **First the prompt.** "No opening phrase, at most 4 sentences, one link." Changes fall to 41%. Free, on the same afternoon.
3. **SFT** of a small model with 6,000 sent answers: 33%, and only a tenth of the costs.
4. **DPO** with 3,000 pairs: 27%. The rest are mostly missing facts, so a matter for the search.

You check for side effects: after DPO, the answers have become **so** short that a warning is missing in 3% of cases. You add 150 pairs in which the version with the warning is better.

The employees write the training data every day, without having to do anything extra for it.

## Common mistakes

- DPO before SFT.
- Pairs in which the better answer is always the longer one: then the model learns length.
- A reward that can be cheated, and not looking at the outputs.
- Distilling without filtering: mistakes of the teacher are learned as well.
- Ignoring the terms of the provider.
- Not checking what has changed besides.

## Interview questions with answers

**Question 1: Explain RLHF and DPO.**

**Answer:** Both teach the model what people prefer. With RLHF, a reward model is trained from comparisons, and then the language model with reinforcement learning, so that it reaches high rewards without moving too far from the original. DPO takes the same pairs of better and worse answers and optimises directly: raise the probability of the better one, lower that of the worse one, relative to the reference model. DPO is simpler, more stable and needs less memory. RLHF or GRPO are stronger if the model is to discover new solutions, and not only choose between given ones.

**Why it matters:** The interviewer wants to hear the idea and the trade-off, not the formula.

**Real example:** From the corrections of our employees, we made 3,000 DPO pairs. The share of changed drafts fell from 33 to 27%.

**Follow-up:** What's reward hacking? **Answer:** The model finds a way to a high reward that isn't what was meant, for example `SELECT 150` instead of a real query. Against it: check more strictly, and read the outputs with the best reward.

---

**Question 2: How would you reduce the costs of an LLM function by 90%?**

**Answer:** First measure what a cheaper model achieves with a good prompt. If it isn't enough, I distil: collect real inputs, have the large model answer carefully, filter, and train a small model with it. I compare both on data labelled by hand, not on the teacher's answers. In operation, a router sends uncertain cases to the large one. In addition, the short prompt saves input tokens. I check the terms of the provider before.

**Why it matters:** A frequent, very practical question. The hand-labelled test is the detail that matters.

**Real example:** 9,000 filtered examples, one evening of training. 93 instead of 94%, at 8% of the costs.

**Follow-up:** Why not test against the teacher? **Answer:** Then I'd only measure how well its mistakes are copied. The student can also be better than the teacher if it has been filtered well.

### More questions, short answers

1. **What data does DPO need?** Prompt, better answer, worse answer.
2. **When GRPO?** If a program can check the answer.
3. **What's a teacher?** The large model whose answers the small one learns from.
4. **What does `beta` do in DPO?** It determines how closely the model stays to the reference.

## Quick revision

- Pre-training, SFT, preferences, reinforcement.
- DPO: pairs, relative to the old model.
- GRPO: several attempts, reward by a program, better than the group average.
- What the reward doesn't check gets exploited.
- Distillation: real inputs, teacher, filter, small model, hand-labelled test.

## Quick self-check

1. Your employees choose between two drafts. Which method suits that?
2. After DPO, all the answers are twice as long. What was in the data?
3. For SQL generation, you have a test database. SFT, DPO or GRPO?

<details>
<summary>Answers</summary>

1. DPO.
2. The better answers were usually the longer ones.
3. First SFT with good examples. Then GRPO is worth considering, because the database can check the result.

</details>

## Resources

- [Hugging Face: illustrating RLHF](https://huggingface.co/blog/rlhf): the whole way with pictures
- [DPO: the paper](https://arxiv.org/abs/2305.18290): direct preference optimization
- [RLHF book](https://rlhfbook.com/): free, very complete

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Fine-tuning.

**Previous:** [3: LoRA and QLoRA](03_lora_and_qlora.md) · **Next:** [5: Quantization](../topic_02_llmops/05_quantization.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2014_fine_tuning_and_llmops/topic_01_fine_tuning/04_alignment_and_distillation.md)*
