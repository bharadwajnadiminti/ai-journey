# 2: Preparing training data

**[Topic 1: Fine-tuning](../README.md#topic-1-fine-tuning)** · **Sub-topic 2 of 7** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [1: Fine-tuning, RAG or a better prompt](01_when_to_fine_tune.md) · **Next:** [3: LoRA and QLoRA](03_lora_and_qlora.md)

---

## Overview

With fine-tuning, the data are the program. The training itself is a script with 30 lines. Whether the result is good is decided by 1,000 examples. In this sub-topic, you learn how such examples look, where you get them from, how you clean them, and how many you need.

**After this sub-topic you can**

- write examples in the right format, and check them
- choose sources: real cases, experts, synthetic ones
- find duplicates, contradictions and contaminated tests
- build a balanced dataset with cases of refusal
- document where data come from and what they may be used for

**Why an AI Engineer needs it:** this is 80% of the work in fine-tuning. In interviews, they'll ask "how did you build your dataset?", and by your answer they'll notice whether you've really done it.

## 1. The format

One example per line, as JSONL ([JSON and JSONL](../../01_python_basics/topic_03_data_and_errors/12_json_and_jsonl.md)), in the form of a conversation:

```json
{"messages": [
  {"role": "system", "content": "You assign support tickets. Answer only with JSON."},
  {"role": "user", "content": "Charged twice since the last update!!"},
  {"role": "assistant", "content": "{\"category\": \"billing\", \"urgency\": 2}"}
]}
```

(For reading, this is spread over several lines. In the file, it's one.)

Rules that save you a wasted training:

- The examples look **exactly like later in operation**: same system prompt, same form of the context, same typing mistakes of the users.
- The assistant's answer is the **ideal**. The model imitates everything, including your careless mistakes.
- Only the assistant's part is learned. System and user are only context (`assistant_only_loss`, or the format with `prompt` and `completion`).
- The chat template belongs to the model ([Hugging Face basics](../../13_ml_and_deep_learning/topic_03_transformers/11_hugging_face_basics.md#5-the-chat-template)), including the end token. If it's missing, the model never stops.

## 2. Where do the examples come from?

```mermaid
flowchart LR
    A["Real cases<br/>from operation"] --> F["Filter"]
    B["Experts<br/>write ideal answers"] --> F
    C["Large model<br/>suggests"] --> H["People check"] --> F
    F --> D["Deduplicate,<br/>balance, split"]
    D --> E["train.jsonl"]
    D --> G["test.jsonl"]
```

**How to read this diagram**

There are three sources on the left, and they all lead to the same filter.

1. **Real cases** go directly to the filter. They're the best ones.
2. **Experts** write ideal answers. Few, but good.
3. **A large model** makes suggestions, and people check them first. This station is only here, because invented examples can sound convincing and still be wrong.
4. **The filter** removes what's too long, broken or not allowed.
5. **Deduplicate, balance, split:** nearly identical examples are removed. If 80 percent come from one category, it's reduced. Only then is everything divided into training and test.

The order in the last step matters. If you divide first and look for duplicates afterwards, the same example can be in both parts.

1. **From operation.** The best, because they're real. Only take answers that were verifiably good: ticket solved without an enquiry, corrected by a person, thumbs up. Remove personal data ([Personal data, budgets and audit logs](../../10_auth_and_ai_security/topic_03_api_and_ai_security/12_privacy_and_audit.md)).
2. **From experts.** Expensive and valuable. First a guideline with borderline cases, or two experts will write two styles.
3. **Synthetic.** A large model generates inputs or answers. Quick and cheap, but monotonous if you don't pay attention.

With synthetic data, **variety** is the problem. Don't ask a hundred times for "a ticket", but combine properties:

```python
import itertools
import random

rng = random.Random(0)
AXES = {"topic": ["invoice", "login", "export", "outage"], "mood": ["friendly", "annoyed", "confused"], "length": ["one sentence", "a long paragraph"],
        "language": ["English", "Hinglish"], "special": ["nothing", "two requests in one", "typing mistakes", "an attached error message"]}
combinations = list(itertools.product(*AXES.values()))
print(len(combinations), "combinations")
for c in rng.sample(combinations, 3):
    print("Write a support ticket. " + ", ".join(f"{k}: {v}" for k, v in zip(AXES, c)))
```

```text
192 combinations
Write a support ticket. topic: export, mood: friendly, length: one sentence, language: English, special: typing mistakes
Write a support ticket. topic: export, mood: friendly, length: a long paragraph, language: English, special: an attached error message
Write a support ticket. topic: invoice, mood: friendly, length: a long paragraph, language: English, special: typing mistakes
```

Give real tickets along as style samples. And check the licence: may you use the answers of this provider for training?

## 3. How many?

| Aim | Examples |
|---|---|
| Fixed format, style | 100 to 500 |
| A narrow task (classification, extraction) | 500 to 5,000 |
| A difficult task with many cases | 5,000 to 50,000 |

Rather than guessing, measure the **learning curve**: train with a quarter, half, and all of it. If the value is still rising at the end, more data are worthwhile.

```python
points = {250: 0.78, 500: 0.84, 1000: 0.88, 2000: 0.90}
sizes = list(points)
for a, b in zip(sizes, sizes[1:]):
    print(f"{a} -> {b}: +{(points[b] - points[a]) * 100:.0f} points for {b - a} examples, {(b - a) * 2 / 60 / (points[b] - points[a]) / 100:.0f} hours of labelling per point")
```

```text
250 -> 500: +6 points for 250 examples, 1 hours of labelling per point
500 -> 1000: +4 points for 500 examples, 4 hours of labelling per point
1000 -> 2000: +2 points for 1000 examples, 17 hours of labelling per point
```

(Calculated with 2 minutes per example.) 1,000 clean ones beat 10,000 mixed ones. That's been shown many times.

## 4. Cleaning

Program these checks once, and use them for every dataset:

```python
import json
import re
from collections import Counter, defaultdict

def make(user, category, urgency=2, answer=None):
    return {"messages": [{"role": "user", "content": user}, {"role": "assistant", "content": answer or json.dumps({"category": category, "urgency": urgency})}]}

data = [make("Charged twice this month", "billing"), make("charged twice this month!", "billing"), make("Cannot log in", "login"), make("Cannot log in", "outage"),
        make("Export is empty", "export"), make("App is down", "outage", 9), make("Mail me at asha@example.com", "login"),
        make("Where is my invoice?", "", answer="The category is billing."), make("", "login")]
CATEGORIES = {"billing", "login", "export", "outage"}

def check(rows):
    problems, seen = defaultdict(list), {}
    for i, row in enumerate(rows):
        m = row["messages"]
        user, answer = m[0]["content"], m[-1]["content"]
        if m[-1]["role"] != "assistant" or not user.strip(): problems["empty or wrong role"].append(i)
        if re.search(r"[\w.]+@[\w.]+", user + answer): problems["personal data"].append(i)
        try:
            parsed = json.loads(answer)
            if parsed["category"] not in CATEGORIES or not 1 <= parsed["urgency"] <= 3: problems["invalid value"].append(i)
        except (json.JSONDecodeError, KeyError, TypeError):
            problems["wrong format"].append(i); continue
        key = re.sub(r"\W+", " ", user.lower()).strip()
        if key in seen:
            problems["duplicate" if json.loads(rows[seen[key]]["messages"][-1]["content"]) == parsed else "contradiction"].append((seen[key], i))
        else:
            seen[key] = i
    return dict(problems)

for name, where in check(data).items():
    print(f"{name:20} {where}")
```

```text
duplicate            [(0, 1)]
contradiction        [(2, 3)]
invalid value        [5]
personal data        [6]
wrong format         [7]
empty or wrong role  [8]
```

**Contradictions** are the most valuable find: two people judged the same thing differently. Mostly it's the guideline that's unclear, not the people. Clarify it, and then the model will also become better.

**Nearly the same** texts you find with embeddings: similarity over 0.95 ([Embeddings](../../07_rag/topic_01_retrieval_basics/02_embeddings.md)). 600 variations of the same standard answer make the model say exactly that all the time.

In addition, simply **read**. 100 random examples, slowly. No check replaces it.

## 5. Balance

If 80% of the examples are `billing`, the model learns: when in doubt, billing. So limit the frequent ones and collect more of the rare ones:

```python
import random

rng = random.Random(1)
raw = ["billing"] * 1600 + ["login"] * 250 + ["export"] * 120 + ["outage"] * 30
def balance(labels, most=300):
    groups = defaultdict(list)
    for i, l in enumerate(labels): groups[l].append(i)
    return sorted(i for ids in groups.values() for i in rng.sample(ids, min(most, len(ids))))

print(Counter(raw), "->", Counter(raw[i] for i in balance(raw)))
```

```text
Counter({'billing': 1600, 'login': 250, 'export': 120, 'outage': 30}) -> Counter({'billing': 300, 'login': 250, 'export': 120, 'outage': 30})
```

Not only categories should be balanced. Think of:

- **Refusals**: "That isn't in the documents." If all examples have an answer, the model learns that there's always an answer. 10 to 20% should be cases without one.
- **Difficult cases** and borderline cases, not only the smooth ones.
- **Lengths** and **languages** as in operation.
- **General examples**: a few percent of ordinary conversations help the model not to lose its other abilities.

## 6. Splitting without contamination

The test data have to be separate: by customer, by document or by time, and without near duplicates.

```python
import hashlib

def words(t): return set(re.findall(r"\w+", t.lower()))
def similar(a, b): return len(words(a) & words(b)) / len(words(a) | words(b))

train = ["The export to CSV is empty since Monday", "I was charged twice for March", "Password mail never arrives"]
test = ["the export to csv is empty since monday morning", "The dashboard loads slowly"]
print([(t, round(max(similar(t, x) for x in train), 2)) for t in test])

def part(customer: str) -> str:
    return "test" if int(hashlib.sha256(customer.encode()).hexdigest(), 16) % 10 == 0 else "train"

print(Counter(part(f"customer-{n}") for n in range(1000)))
```

```text
[('the export to csv is empty since monday morning', 0.89), ('The dashboard loads slowly', 0.09)]
Counter({'train': 913, 'test': 87})
```

The first test case is practically in the training. It would be counted as a success, and wouldn't say anything. Because the split depends on the customer ID, a customer always lands in the same part, also next month.

Your **eval dataset from operation** ([Building evaluation datasets](../../08_evals_and_observability/topic_01_measuring_quality/02_eval_datasets.md)) must never get into the training. Compare them automatically, before each training.

```text
wrong: divided by rows                          right: divided by customers

training   customer 7, message 1                training   customers 1, 2, 3, 5, 6, 8 ...
test       customer 7, message 2                test       customers 4, 7 ...
           nearly the same text:                           nobody is on both sides
           the model has seen the answer
```

**How to read this diagram**

You're dividing messages into training and test. The two halves show how it goes wrong, and how it's right.

1. **On the left, by rows:** customer 7 wrote two messages about the same problem. One lands in the training, and the other in the test. The two are nearly the same. So the model has already seen the answer, and the test gives you a wonderful number that isn't true.
2. **On the right, by customers:** all the messages of customer 7 are on the same side. The test consists only of customers that the model has never seen.

The number on the right will be lower, but it's honest. It's exactly what will happen with a new customer.

Always ask what belongs together: messages of a customer, passages of a document, several versions of a ticket. That's what you divide by.

## 7. Versions and origin

A dataset is a product, with a version, a date and a description:

```text
dataset      tickets-v4 (2026-12-12), 2,140 examples, sha256 9f3a...
sources      1,500 from operation (solved without an enquiry), 400 from experts, 240 synthetic, checked
rights       customer texts: consent clause 7.2, names removed, synthetic: model X, terms checked on ...
excluded     customers with an objection (14), health topics
known gaps   hardly any Tamil, outages only 180 examples
guideline    guideline-v3.md
```

When somebody asks in six months "what was this model trained with?", or a customer demands that their data be deleted, that's your answer. In the EU, such records are required for some AI systems.

Large files belong into S3 or onto the Hub (private) and not into Git. Git only gets the description and the hash.

## How an AI Engineer uses this

Your first fine-tuning brought 84%, less than the large model with a prompt at 90%. Your colleague suggests a larger base model. You take a day for the data first.

- The check finds 210 contradictions among 2,000. The same sentence "app doesn't open" is sometimes `login`, sometimes `outage`. You ask the support team: "outage if several customers are affected". That isn't in the text at all! So you add the number of similar reports in the last hour to the input.
- 340 examples are near duplicates of a single standard case.
- Not one example has the category "unclear". The model had never learned to say so.

You clarify the guideline, correct 210, remove 280 and add 120 for "unclear". The dataset is now **smaller**: 1,840. The same model with the same settings: 93%.

No larger model would have managed that. The mistake wasn't in the model.

## Common mistakes

- Examples that look different from operation.
- No refusals in the training.
- Leaving contradictions in, because "the model will average it out".
- Test cases that are nearly in the training.
- Synthetic data without checking and without variety.
- Not knowing later what the model was trained with.

## Interview questions with answers

**Question 1: How do you build a dataset for fine-tuning?**

**Answer:** First, I define the task and write a guideline with borderline cases. Then I collect real inputs from operation, with verifiably good answers, let experts write the difficult ones, and fill gaps synthetically, with a human check. I remove duplicates, contradictions and personal data, balance the categories, and include cases of refusal. The test part is separated by customer or time and checked for near duplicates. I read 100 examples myself. And the dataset gets a version and a record of its origin.

**Why it matters:** The description of the details shows whether you've done it.

**Real example:** 210 contradictions in 2,000 examples were the reason for the bad result. Clarifying the guideline brought nine points.

**Follow-up:** How many examples? **Answer:** I start with 500, train with growing parts and look at the learning curve. As long as it rises, I collect more.

---

**Question 2: What do you think of synthetic data?**

**Answer:** Useful for gaps, rare cases and as a start, if real data are missing. There are three risks: too little variety, mistakes of the generating model that are passed on, and licences. That's why I control the variety with properties such as topic, tone and length, give real examples as samples, have a second model and people check them, and only test on real data. If the synthetic part doesn't improve the value on real tests, it goes out again.

**Why it matters:** The interviewer wants a balanced view.

**Real example:** 240 synthetic outage tickets lifted the recall of the rare class from 55 to 81%.

**Follow-up:** What happens if a model is only ever trained with outputs of models? **Answer:** The variety gets smaller and mistakes accumulate, known as model collapse. A share of real data prevents it.

### More questions, short answers

1. **What's `assistant_only_loss`?** Only the assistant's answers count for learning.
2. **Why refusals in the training?** So that the model doesn't learn that there's always an answer.
3. **Quality or quantity?** Quality: 1,000 clean ones beat 10,000 mixed ones.
4. **How do you find near duplicates?** With embeddings or the overlap of words.

## Quick revision

- Same as in operation, ideal answer, end token.
- Real, experts, synthetic with a check.
- Duplicates, contradictions, personal data out.
- Balance, refusals, difficult cases in.
- Split by customer, check for contamination.
- Version, origin, rights.

## Quick self-check

1. Your model never stops writing. What do you check in the data?
2. Two experts label the same 100 cases and agree on 71. What do you do?
3. Why do you split by customer and not at random?

<details>
<summary>Answers</summary>

1. Whether the end token is in the examples, so the chat template.
2. Clarify the guideline with the 29 cases, and repeat. Don't train first.
3. Texts of the same customer resemble each other. Otherwise, the test would be too easy.

</details>

## Resources

- [TRL: dataset formats](https://huggingface.co/docs/trl/dataset_formats): which form for which training
- [LIMA: less is more for alignment](https://arxiv.org/abs/2305.11206): 1,000 good examples are enough
- [distilabel](https://distilabel.argilla.io/): generating and checking synthetic data

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Fine-tuning.

**Previous:** [1: Fine-tuning, RAG or a better prompt](01_when_to_fine_tune.md) · **Next:** [3: LoRA and QLoRA](03_lora_and_qlora.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2014_fine_tuning_and_llmops/topic_01_fine_tuning/02_training_data.md)*
