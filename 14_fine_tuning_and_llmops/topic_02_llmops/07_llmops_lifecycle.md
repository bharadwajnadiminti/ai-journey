# 7: The LLMOps lifecycle

**[Topic 2: LLMOps](../README.md#topic-2-llmops)** · **Sub-topic 7 of 7** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [6: Serving models with vLLM](06_serving_with_vllm.md) · **Next:** [A method for design questions (System design)](../../15_system_design/topic_01_building_blocks/01_design_method.md)

---

## Overview

One prompt, one model, one document changes, and your product behaves differently. **LLMOps** is the discipline of keeping control of this: every version is known, every change is checked, everything is observed, and everything can be undone. In this sub-topic, you put together the pieces from the previous subjects into one cycle.

**After this sub-topic you can**

- name everything that has a version in an LLM application
- record which combination has answered
- keep a register for prompts and models, with approval
- plan the change when a provider switches off a model
- recognise when quality is drifting

**Why an AI Engineer needs it:** the first version of an AI product takes weeks. Then it runs for years. Companies look for people who can say on Tuesday why the answers have been different since Friday.

## 1. The cycle

```mermaid
flowchart LR
    A["Collect<br/>traces, feedback"] --> B["Analyse<br/>groups of mistakes"]
    B --> C["Eval dataset<br/>grows"]
    C --> D["Change<br/>prompt, model, data"]
    D --> E["Evals<br/>in CI"]
    E --> F["Roll out<br/>gradually"]
    F --> G["Observe"]
    G --> A
```

**How to read this diagram**

An AI application is never finished. This circle goes on for as long as it's in operation.

1. **Collect** traces and feedback from real users.
2. **Analyse:** which groups of mistakes are there?
3. **The eval dataset grows** by exactly these cases.
4. **Change** the prompt, the model or the data.
5. **Evals in CI** check whether it's really better and nothing else is broken.
6. **Roll out gradually.**
7. **Observe,** and back to the beginning.

Ask about each arrow: is it done by a program or by a person who has to remember it? Everything that somebody has to remember will be left out at some point. Most teams are good at steps 4 and 6 and have a gap at 2 and 3. Then they change things a lot without knowing what's really wrong.

How is it different from ordinary operation (DevOps) and from classical ML operation (MLOps)?

| | DevOps | MLOps | LLMOps |
|---|---|---|---|
| Changes | Code | Code, data, model | Prompt, model of the provider, documents, tools |
| Test | Right or wrong | Metric on test data | Evals with judges and people |
| Training | None | Your own | Rare |
| Outside dependency | Little | Little | The provider can change or switch off the model |
| Typical failure | Error 500 | Drift | A politely worded wrong answer |

## 2. What has a version?

The behaviour of an answer depends on all of this together:

```python
import hashlib
import json
from dataclasses import asdict, dataclass

@dataclass(frozen=True)
class Release:
    code: str
    prompt: str
    model: str
    settings: tuple
    tools: str
    index: str                   # documents, chunking, embedding model
    guardrails: str

    @property
    def id(self) -> str:
        return hashlib.sha256(json.dumps(asdict(self), sort_keys=True).encode()).hexdigest()[:10]

old = Release("git-3f9a1c2", "answer-v6", "claude-sonnet-5-6", (("effort", "medium"),), "tools-v3", "handbook-2026-12-10", "guard-v2")
new = Release(**{**asdict(old), "prompt": "answer-v7", "settings": (("effort", "low"),)})
print(old.id, new.id)
print("changed:", {k: (v, asdict(new)[k]) for k, v in asdict(old).items() if v != asdict(new)[k]})
```

```text
293e278609 4444197753
changed: {'prompt': ('answer-v6', 'answer-v7'), 'settings': ((('effort', 'medium'),), (('effort', 'low'),))}
```

This ID is in every trace ([Tracing and monitoring](../../08_evals_and_observability/topic_03_evals_in_production/08_tracing_and_monitoring.md)). If the thumbs down increase on Friday, a single query shows whether a new release began on Friday. The question "what's different?" is answered by the comparison, and not by memory.

## 3. A register for prompts

Prompts begin in the code. That's fine: Git has versions, reviews and a history. At some point, colleagues from the specialist department would like to change prompts without a deployment. Then you need a **register**:

```python
class Registry:
    def __init__(self):
        self.versions: dict[str, list[dict]] = {}
        self.labels: dict[tuple[str, str], int] = {}
        self.history: list[tuple] = []

    def add(self, name: str, text: str, author: str) -> int:
        self.versions.setdefault(name, []).append({"text": text, "author": author, "evals": None})
        return len(self.versions[name])

    def record_evals(self, name: str, version: int, score: float) -> None:
        self.versions[name][version - 1]["evals"] = score

    def promote(self, name: str, version: int, label: str, by: str, max_loss: float = 0.01) -> None:
        entry = self.versions[name][version - 1]
        if label == "production":
            if entry["evals"] is None: raise ValueError("no evals, no production")
            if entry["author"] == by: raise ValueError("somebody else has to approve it")
            current = self.labels.get((name, label))
            if current and entry["evals"] < self.versions[name][current - 1]["evals"] - max_loss:
                raise ValueError(f"worse than v{current}: {entry['evals']} instead of {self.versions[name][current - 1]['evals']}")
        self.history.append((name, label, self.labels.get((name, label)), version, by))
        self.labels[name, label] = version

    def get(self, name: str, label: str = "production") -> tuple[int, str]:
        v = self.labels[name, label]
        return v, self.versions[name][v - 1]["text"]

r = Registry()
for text, author, score in (("Answer briefly.", "asha", 0.88), ("Answer briefly, with a source.", "asha", 0.93), ("Be friendly!", "ben", 0.71)):
    r.record_evals("answer", r.add("answer", text, author), score)
r.promote("answer", 1, "production", "ben"); r.promote("answer", 2, "production", "ben")
for version, by in ((3, "asha"), (2, "asha")):
    try:
        r.promote("answer", version, "production", by)
    except ValueError as error:
        print("refused:", error)
print(r.get("answer"), "| before that:", r.history[-1][2])
```

```text
refused: worse than v2: 0.71 instead of 0.93
refused: somebody else has to approve it
(2, 'Answer briefly, with a source.') | before that: 1
```

Three rules are built in: no production without evals, nobody approves their own, no step backwards without noticing. Ready-made: Langfuse, LangSmith, MLflow, Bedrock Prompt Management. The program loads the prompt with a short cache, and has a built-in copy in case the register can't be reached.

```mermaid
flowchart LR
    A["new version 8<br/>somebody has written it"] --> E{"evals<br/>passed?"}
    E -->|"yes"| P["the label production<br/>moves from 7 to 8"]
    E -->|"no"| X["stays a draft"]
    P -->|"problems"| R["move the label back to 7,<br/>no deployment"]
```

**How to read this diagram**

A new version of a prompt doesn't go straight to the users. Read it from left to right.

1. **Somebody has written version 8.** Version 7 is running at the moment.
2. **The evals run.** If they aren't passed, version 8 stays a draft, and nobody notices anything.
3. **If they're passed, the label `production` moves** from 7 to 8. Your application always asks for the version with this label. So it gets the new one without a new deployment.
4. **If there are problems,** the label is moved back to 7. That takes seconds.

The label is like a bookmark. The versions themselves never change. That's why you can say later exactly which text produced a certain answer: the number of the version is stored in the trace.

## 4. A register for models

If you customise models ([3: LoRA and QLoRA](../topic_01_fine_tuning/03_lora_and_qlora.md)), you need the same thing for them:

```text
tickets-classifier v7
  base        Qwen3-4B @ 8f2c...
  data        tickets-v4 (sha256 9f3a...), guideline-v3
  training    train.py @ git-77ab, run 412, r=16, 1.4 epochs, seed 0
  evals       93.0% (v6: 91.2%), Hindi 90%, attacks 60/60
  approved    Meera, 12 December 2026
  runs in     production since 14 December, 5% canary for two days
  way back    v6, stays loaded until 14 January
```

With this, three questions can be answered that are sure to come: What was it trained with? Why did we take it? How do we get back?

## 5. When the provider changes something

You don't control the most important part of your system. Models are switched off, usually with a notice of 6 to 12 months. So:

- **Exact names** of models, never "latest". So the behaviour doesn't change by itself.
- **A calendar** with the dates of the models you use.
- **One place** in the code that calls models ([Clean code and design patterns](../../03_professional_python/topic_03_testing_and_design/11_clean_code_and_design_patterns.md)).
- **Evals that run without preparation.** Whoever has them needs three days for a change. Whoever doesn't needs a quarter.

```python
from datetime import date, timedelta

USED = {"answer": ("model-a", date(2027, 3, 1)), "classify": ("model-b", date(2028, 6, 1)), "judge": ("model-c", date(2027, 1, 20))}
def due(today, warning_days=90):
    return sorted((end - today).days for _, end in USED.values() if end - today < timedelta(days=warning_days)), [f"{task}: {m} ends {end}" for task, (m, end) in USED.items() if end - today < timedelta(days=warning_days)]

print(due(date(2026, 12, 28)))
```

```text
([23, 63], ['answer: model-a ends 2027-03-01', 'judge: model-c ends 2027-01-20'])
```

When changing, remember: **the prompt belongs to the model**. A prompt that was optimised for the old one is often too detailed for the new one. Don't only exchange the name, but also try the prompt again.

And if the **judge** changes, all the old values are no longer comparable. So first measure the old and new judge on the same answers ([LLM as a judge](../../08_evals_and_observability/topic_01_measuring_quality/04_llm_as_judge.md)).

```mermaid
flowchart LR
    C["calendar: model-a<br/>ends in March"] --> N["try the new<br/>model"] --> E["run the evals"] --> D{"as good?"}
    D -->|"yes"| S["change it in ONE place,<br/>first for a few users"]
    D -->|"no"| P["adapt the prompt"] --> E
```

**How to read this diagram**

Providers switch off old models. Read from left to right how you deal with it calmly.

1. **The calendar:** you've written down that model-a ends in March. If you only find out when the calls fail, it's too late.
2. **Try the new model.**
3. **Run the evals.** Because you already have them, this takes an hour and not three weeks.
4. **As good?** Then change it in one place, and first for a few users.
5. **Worse?** Adapt the prompt and measure again. The arrow leads back to the evals.

The words in capital letters show what you have to prepare: the name of the model is in **ONE** place, in the settings. If it's spread over 30 files, you'll forget one, and this one fails in March.

## 6. Drift: it changes without you doing anything

Even with everything fixed, quality can fall:

- **Questions** change: a new product, a new customer group, another language.
- **Documents** become outdated.
- **The world** changes: what was right in summer is wrong in winter.

A simple check compares the distribution of topics per week with a reference period, with the **PSI** (population stability index):

```python
import math

def psi(reference: dict, current: dict) -> float:
    total_r, total_c, value = sum(reference.values()), sum(current.values()), 0.0
    for k in reference | current:
        a, b = max(reference.get(k, 0) / total_r, 1e-3), max(current.get(k, 0) / total_c, 1e-3)
        value += (b - a) * math.log(b / a)
    return round(value, 3)

reference = {"leave": 400, "travel": 300, "it": 250, "other": 50}
print("ordinary week:", psi(reference, {"leave": 95, "travel": 80, "it": 62, "other": 13}))
print("new topic    :", psi(reference, {"leave": 60, "travel": 45, "it": 40, "other": 15, "merger": 90}))
```

```text
ordinary week: 0.002
new topic    : 2.298
```

Rule of thumb: below 0.1 is normal, from 0.25 on, have a look. Other early signs: more refusals, lower similarity values in the search, more thumbs down, more enquiries, longer conversations.

Automatic alarms find **that** something has changed. **What** it means, you'll only see if you read 30 conversations.

## 7. The week of a team

LLMOps isn't a tool but a habit:

| When | What |
|---|---|
| Every day | Look at the dashboard: errors, costs, refusals, feedback |
| Every week, one hour | Read 30 to 50 conversations, name mistakes, 5 become eval cases |
| With every change | Evals in CI, canary, record |
| Every month | Costs per function, new models in comparison, outdated documents |
| Every quarter | Practise the way back and the failure of the provider, clean up rights |

The weekly hour is the one with the greatest effect, and the first one that's cancelled when things get stressful. Defend it.

**After an incident:** write a short report without looking for somebody to blame. What happened, whom did it affect, why wasn't it noticed earlier, what do we change? And always: an eval case, so that it doesn't happen again.

## 8. Which tools?

Start small. For a team of three, this is enough:

- Prompts and evals in Git, CI with GitHub Actions
- Traces in Langfuse or something similar
- Settings in one file or AppConfig
- A document with a table: release, date, what, evals, who

A platform comes when several teams have the same problems. Not before.

## How an AI Engineer uses this

Monday morning: "The assistant has been giving strange answers since the weekend." Nobody has released anything.

You look at the traces, grouped by release ID. The last change was on Wednesday. Thumbs down began on Saturday at 02:10. The ID changed there, although nobody deployed anything: the `index` field is new. The nightly job had read in the documents again.

The comparison of the two indexes: 1,900 instead of 2,300 documents. A supplier's system had been unreachable that night, and the job had taken "0 documents" for the truth and deleted 400.

- **09:20** back to the index from Friday. One change of the setting.
- **09:25** message to the users.
- **Afternoon:** the job now stops if more than 5% of the documents would disappear. An eval case for each of the three most affected topics.

35 minutes from the message to the solution. Without the index in the release ID, you'd have looked at the prompt and the model for a whole day.

## Common mistakes

- Only versioning code, not prompts, index and settings.
- "latest" as the model name.
- Changing a prompt directly in production "just quickly".
- An eval dataset that hasn't grown since the start.
- Changing the judge and comparing the numbers with the old ones.
- Buying a platform before there's a habit.

## Interview questions with answers

**Question 1: What's LLMOps, and how does it differ from MLOps?**

**Answer:** The practices with which one develops and operates LLM applications reliably: versions, evaluation, rollout, observation, improvement. MLOps revolves around your own training: data, features, models. With LLMs, mostly somebody else trains. What changes are the prompts, the model of the provider, documents and tools. The tests are evals with judges instead of a single metric. And there's a dependency on a provider who can switch off models. The cycle is the same: observe, understand, improve, check, roll out.

**Why it matters:** They're checking whether it's more than a buzzword to you.

**Real example:** Our most frequent cause of changed answers was the document index and not the prompt. Only since it has had a version have we been able to see that.

**Follow-up:** What would you introduce first? **Answer:** Traces with a release ID and one hour a week in which we read conversations. Everything else follows from what we find there.

---

**Question 2: The model you use is being switched off in three months. How do you proceed?**

**Answer:** First, a list of where we use it, including the judge and nightly jobs. Then candidates: the successor from the same provider, a cheaper one, one from another provider. With the existing evals, I compare quality, costs and latency, first with the old prompt and then with one that has been simplified and adjusted. After that a canary, function by function, beginning with the least important. The old one remains available as the way back until the end. If the judge is affected, I calibrate the new one on the same answers beforehand.

**Why it matters:** It happens in every company, once or twice a year.

**Real example:** Three functions in eight days. The new model was better with a prompt that was half as long.

**Follow-up:** How do you make it easier for next time? **Answer:** One place for calls, exact names, a calendar, and evals that can be started with one command.

### More questions, short answers

1. **What belongs in the release ID?** Code, prompt, model, settings, tools, index, guardrails.
2. **What's drift?** Inputs or the world change, and quality falls without a change on your part.
3. **Who may put a prompt into production?** Somebody other than the author, with passed evals.
4. **What does every incident bring?** A new eval case.

## Quick revision

- Collect, analyse, evals, change, check, roll out, observe.
- Everything that influences the behaviour has a version, and the ID is in every trace.
- Register with evals and approval.
- Calendar for switch-offs. Prompt belongs to the model.
- One hour of reading a week.

## Quick self-check

1. The answers have been worse since yesterday, and no code was deployed. What do you check?
2. You exchange the judge, and the value rises from 84 to 91%. Better?
3. Why does a new model need a look at the prompt?

<details>
<summary>Answers</summary>

1. The release ID: index, prompt register, settings, tools. Then a change in the questions, and the status page of the provider.
2. Not known. The new judge may simply be more lenient. Measure both on the same answers.
3. It was optimised for the behaviour of the old one. New ones often need less instruction.

</details>

## Resources

- [Google: MLOps, continuous delivery](https://docs.cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning): the classic about stages of maturity
- [Langfuse: prompt management](https://langfuse.com/docs/prompt-management/overview): a register with labels
- [What we learned from a year of building with LLMs](https://applied-llms.org/): practical experience, very readable

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of LLMOps.

**Previous:** [6: Serving models with vLLM](06_serving_with_vllm.md) · **Next:** [A method for design questions (System design)](../../15_system_design/topic_01_building_blocks/01_design_method.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2014_fine_tuning_and_llmops/topic_02_llmops/07_llmops_lifecycle.md)*
