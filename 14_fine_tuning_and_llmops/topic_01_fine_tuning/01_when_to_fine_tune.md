# 1: Fine-tuning, RAG or a better prompt

**[Topic 1: Fine-tuning](../README.md#topic-1-fine-tuning)** · **Sub-topic 1 of 7** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [Hugging Face basics (Machine learning and deep learning)](../../13_ml_and_deep_learning/topic_03_transformers/11_hugging_face_basics.md) · **Next:** [2: Preparing training data](02_training_data.md)

---

## Overview

"We need our own model, trained with our data." You'll hear this sentence in nearly every company. Most of the time, it isn't true. In this sub-topic, you learn what fine-tuning really changes, how to decide between a prompt, RAG and fine-tuning, and how to calculate whether it's worthwhile.

**After this sub-topic you can**

- explain what fine-tuning can do and what it can't
- decide for a task with a clear order
- calculate the break-even point
- say what's necessary before you begin
- name the ways: provider, cloud, your own GPU

**Why an AI Engineer needs it:** the wrong decision costs months. The question "RAG or fine-tuning?" is asked in practically every AI interview, and the most frequent answer ("fine-tuning for knowledge") is wrong.

## 1. What does fine-tuning change?

A model has been trained with trillions of tokens. In **fine-tuning**, you train it a little further, with a few hundred to a hundred thousand of your own examples. Its weights shift a little.

What it learns well from that is **behaviour**:

- a fixed format or style
- a narrow task, for example assigning to 40 categories
- the tone of your brand
- the way of using certain tools
- a special language: medical reports, legal clauses, an internal query language

What it learns badly is **knowledge**: "Our leave policy grants 30 days." A single example in training hardly changes anything. The model learns to **sound** like your documents, and invents contents that fit. And when the policy changes, the old number is in the weights.

> Prompt and RAG change what the model **sees**. Fine-tuning changes how it **behaves**.

```mermaid
flowchart LR
    Q["What's wrong with the answers?"] --> A["it doesn't KNOW something"] --> R["RAG: show it the text"]
    Q --> B["it doesn't BEHAVE as it should:<br/>format, tone, narrow task"] --> P["better prompt first"] -->|"still not enough"| F["fine-tuning"]
```

**How to read this diagram**

Before you think about fine-tuning, ask what's wrong with the answers. There are two completely different cases.

1. **Upper way, it doesn't KNOW something:** for example your price list. Then show it the text, so RAG. Fine-tuning is a bad way of teaching facts. It would mix them up, and with every new price you'd have to train again.
2. **Lower way, it doesn't BEHAVE as it should:** the format isn't right, the tone doesn't fit, or it's a narrow task. Then first try a better prompt with examples.
3. **Only if that isn't enough** does fine-tuning come into play.

A simple test: write the missing information directly into the prompt. If the answer is right now, it was a lack of knowledge. If it's still wrong, it's about the behaviour.

## 2. The order

```mermaid
flowchart TD
    A["Task + eval dataset"] --> B["Better prompt,<br/>examples, structured output"]
    B -->|"good enough"| Z["Done"]
    B -->|"knowledge is missing"| C["RAG or tools"]
    B -->|"behaviour isn't right"| D["Larger model,<br/>more effort"]
    C -->|"good enough"| Z
    D -->|"good enough"| E{"too expensive<br/>or too slow?"}
    E -->|"no"| Z
    E -->|"yes"| F["Fine-tune a small model"]
    D -->|"still not"| F
```

**How to read this diagram**

This is the order from cheap to expensive. "Done" on the right is reachable from nearly everywhere, and that's what you should aim for.

1. **The task and an eval dataset.** Without this, you can't answer the question "good enough?" at any point.
2. **A better prompt,** with examples and structured output. That's enough surprisingly often.
3. **Knowledge is missing:** RAG or tools.
4. **The behaviour isn't right:** a larger model or more thinking.
5. **It's good now, but too expensive or too slow?** Then fine-tune a small model that does the same thing.
6. **It's still not good:** also fine-tuning.

So there are only two good reasons at the end: it can't be done any other way, or it has to be cheaper and faster.

Each step is ten times as much work as the previous one. Without an eval dataset ([Building evaluation datasets](../../08_evals_and_observability/topic_01_measuring_quality/02_eval_datasets.md)), you can't go down this path at all, because you wouldn't notice whether anything has become better.

A decision helper that asks the right questions:

```python
def advise(evals: bool, knowledge_missing: bool, changes_often: bool, prompt_tried: bool, large_model_good: bool, calls_per_day: int, examples: int) -> str:
    if not evals: return "First build an eval dataset with 100 cases"
    if knowledge_missing or changes_often: return "RAG or a tool: knowledge belongs outside the model"
    if not prompt_tried: return "Improve the prompt, add 3 to 10 examples"
    if large_model_good and calls_per_day < 10_000: return "Keep the large model, use caching and batches"
    if examples < 300: return "Collect examples first, for example the checked answers of the large model"
    return "Fine-tune a small model, and compare it with the large one"

print(advise(False, False, False, False, False, 100, 0))
print(advise(True, True, True, False, False, 5_000, 0))
print(advise(True, False, False, True, True, 2_000, 500))
print(advise(True, False, False, True, True, 400_000, 6_000))
```

```text
First build an eval dataset with 100 cases
RAG or a tool: knowledge belongs outside the model
Keep the large model, use caching and batches
Fine-tune a small model, and compare it with the large one
```

## 3. RAG and fine-tuning in comparison

| | RAG | Fine-tuning |
|---|---|---|
| New knowledge | Good, immediately | Bad |
| Changes | Change the document | Train again |
| Sources | Yes | No |
| Rights per person | Yes ([Permissions, updates and deletion](../../07_rag/topic_03_production_rag/10_permission_aware_rag.md)) | No: what's in the weights, everybody can get out |
| Style and format | Limited | Very good |
| Costs per call | Long prompt | Short prompt, small model |
| Beginning | Days | Weeks |

The two aren't opposites. A strong combination: a small, customised model that has learned to use the documents found in the right way: with sources, in your format, and with a refusal if nothing is there.

**An important point about security:** never fine-tune with data that not all users may see. A model has no permissions, and training data can be drawn out of it.

## 4. When it's worthwhile

Four good reasons:

1. **Costs and speed** with a lot of traffic: a small model does **one** task as well as a large one.
2. **Reliability** in a special format, which the prompt only manages in 95% of cases.
3. **Data may not leave the building**, and the open model isn't good enough without adjustment.
4. A **long prompt** with 40 examples is sent along every time. Training can replace it.

The calculation:

```python
def monthly(calls, tokens_in, tokens_out, price_in, price_out):
    return calls * (tokens_in * price_in + tokens_out * price_out) / 1e6

GPU = 1.50 * 24 * 30                                                   # one rented GPU, all month
BUILD = 6_000                                                          # working time, data, attempts
print(f"{'calls/month':>12} {'large':>9} {'small, long prompt':>19} {'own, short prompt':>18}")
for calls in (50_000, 1_000_000, 10_000_000):
    large = monthly(calls, 3_000, 200, 2.0, 10.0)
    small = monthly(calls, 3_000, 200, 0.10, 0.50)
    print(f"{calls:12,} {large:9,.0f} {small:19,.0f} {GPU:18,.0f}")
saving = monthly(1_000_000, 3_000, 200, 2.0, 10.0) - GPU
print("against the large one, 1 million calls: paid back after", round(BUILD / saving, 1), "months")
```

```text
 calls/month     large  small, long prompt  own, short prompt
      50,000       400                  20              1,080
   1,000,000     8,000                 400              1,080
  10,000,000    80,000               4,000              1,080
against the large one, 1 million calls: paid back after 0.9 months
```

Look at the middle column. **Small models have become so cheap** that your own GPU only pays off against the large model, or from several million calls a month. So first ask: "Can the cheap one do it with a good prompt?" Fine-tuning only makes sense where the small one fails without adjustment and succeeds with it.

And the calculation has to include what's often forgotten: looking after the model, a new training when the base model gets old, monitoring, and somebody who's on call if the GPU fails.

## 5. What you need

- **Eval dataset** and a baseline: prompt with a large model, prompt with a small one.
- **Examples**: 300 to 500 for a simple format, 1,000 to 10,000 for a difficult task. Quality before quantity ([2: Preparing training data](02_training_data.md)).
- **Rights** to the data: customer texts may often not be used for training without permission. Some providers forbid using their answers for training competing models. Read the terms.
- **A plan for operation**: where does it run, who looks after it, how do you go back?

## 6. Ways

| Way | What you do | For |
|---|---|---|
| Managed in the cloud (Bedrock, Google Cloud, Azure) | Upload a file, start the job | Little effort, data stay in your cloud ([Model Evaluation and Fine-tuning](../../12_aws/topic_04_bedrock/21_model_evaluation_finetuning.md)) |
| Provider for open models (Together, Fireworks and others) | API, delivery included | Quick start, pay per token |
| Your own training with TRL on a rented GPU | Script, full control | Learning, special cases, own hardware ([3: LoRA and QLoRA](03_lora_and_qlora.md)) |

**Check beforehand whether the offer will still exist.** OpenAI is ending its own fine-tuning: no new trainings from January 2027, and existing models run until their base model is switched off. Whoever had built on it now has to rebuild. With **open models**, the weights belong to you and run anywhere. That's an argument that has nothing to do with quality.

## 7. Kinds of training

- **Continued pre-training**: millions of tokens of raw text from a field. Expensive, rarely necessary.
- **SFT** (supervised fine-tuning): examples with question and ideal answer. The normal case.
- **Preference tuning** (DPO): pairs of a better and a worse answer.
- **Reinforcement** (GRPO): a reward by a checking function, for example "do the tests pass?".
- **Distillation**: a small model learns from the answers of a large one.

The last three are in [4: Preference tuning and distillation](04_alignment_and_distillation.md).

## How an AI Engineer uses this

The legal department wants "a model trained with our 4,000 contracts, so that it can answer questions about them".

You ask what kinds of questions these are. "What's the notice period with Meyer?" That's knowledge, it changes, and there are rights per client. So RAG. Prototype in two weeks.

A second wish comes up in the conversation: 900 new contracts a month have to be assigned to 62 types of clauses, for a database. With a large model and a long prompt with definitions: 91% right, 18 seconds, 9 cents per contract. That's 81 dollars a month. **Fine-tuning would never pay off here in terms of costs.** But 91% isn't enough for the lawyers.

You collect 2,500 clauses that lawyers have already assigned in recent years, and fine-tune a small encoder ([Hugging Face basics](../../13_ml_and_deep_learning/topic_03_transformers/11_hugging_face_basics.md#7-a-classifier-with-your-own-data)). 96.5%, and 40 milliseconds on a CPU. Not because of the costs, but because the lawyers' own logic wasn't in any definition, only in their decisions.

Two wishes with the same words, two different solutions. The question "knowledge or behaviour?" had separated them.

## Common mistakes

- Fine-tuning for knowledge.
- Beginning without evals.
- Not trying the prompt with a few examples properly beforehand.
- Comparing only with the large model and not with the cheap one.
- Forgetting the operation in the calculation.
- Data in the training that not everybody may see.
- Depending on an offer that may be withdrawn.

## Interview questions with answers

**Question 1: When RAG, when fine-tuning?**

**Answer:** RAG if knowledge is missing, if it changes, if sources or rights per person are needed. Fine-tuning if the behaviour isn't right: format, style, a narrow task, or if a small model is supposed to replace a large one for reasons of costs and speed. I always begin with an eval dataset and a good prompt, then RAG, then possibly a larger model. Fine-tuning is the last step, because it brings along data, training and operation. The two can be combined.

**Why it matters:** The standard question. The sentence "knowledge into the context, behaviour into the weights" is what they'd like to hear, with a reason.

**Real example:** The legal department had one wish of each kind. RAG for questions about contracts, a customised classifier for the clauses.

**Follow-up:** Can fine-tuning not teach knowledge at all? **Answer:** It can, with many differently worded examples per fact, but unreliably, without a source, and it gets out of date. In addition, it can increase the tendency to invent things.

---

**Question 2: Your boss wants their own model. What do you ask?**

**Answer:** Which task, and how do we measure success? What do the current prompt with a large and with a cheap small model achieve? How many calls per month? Which data do we have, with which rights? Who runs it in a year's time? From that, I make a calculation with three options. Often it turns out that a better prompt or RAG is enough. If not, we know exactly what the training has to bring.

**Why it matters:** They check whether you can lead a conversation instead of just carrying out an order.

**Real example:** After the first question, it was clear that there was no measurement. We built 150 test cases in one week. With them, a better prompt went from 78 to 93%, and the training was off the table.

**Follow-up:** What would be a good reason nevertheless? **Answer:** Very many calls of a narrow task, data that can't leave the building, or behaviour that can only be shown with examples and not described.

### More questions, short answers

1. **What's SFT?** Training with pairs of input and ideal answer.
2. **How many examples do you need?** From a few hundred for a format, thousands for difficult tasks.
3. **Does a customised model get new knowledge from the internet?** No, it stays as it was at the time of training.
4. **Why are open models an advantage here?** The weights belong to you and run with any provider.

## Quick revision

- Knowledge: RAG. Behaviour: fine-tuning.
- Evals, prompt, RAG, larger model, only then training.
- Compare with the cheap small model as well.
- Rights to the data, no secrets in the weights.
- Calculate the operation too.

## Quick self-check

1. The assistant should answer in a fixed JSON form, but in 3% of cases doesn't. Fine-tuning?
2. The price list changes weekly. RAG or fine-tuning?
3. 2,000 calls a day, the large model costs 180 dollars a month. Is your own GPU worthwhile?

<details>
<summary>Answers</summary>

1. First structured output. That enforces the form without training.
2. RAG, or better still a tool that asks the database.
3. No. The GPU alone costs around 1,000 dollars a month.

</details>

## Resources

- [Hugging Face: fine-tuning in the LLM course](https://huggingface.co/learn/llm-course/chapter11/1): from the idea to the code
- [Amazon Bedrock: custom models](https://docs.aws.amazon.com/bedrock/latest/userguide/custom-models.html): the managed way
- [LoRA without regret](https://thinkingmachines.ai/blog/lora/): when a small adjustment is as good as a full one

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Fine-tuning.

**Previous:** [Hugging Face basics (Machine learning and deep learning)](../../13_ml_and_deep_learning/topic_03_transformers/11_hugging_face_basics.md) · **Next:** [2: Preparing training data](02_training_data.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2014_fine_tuning_and_llmops/topic_01_fine_tuning/01_when_to_fine_tune.md)*
