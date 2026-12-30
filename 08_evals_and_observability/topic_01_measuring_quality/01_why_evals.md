# 1: Why evals, and error analysis

**[Topic 1: Measuring quality](../README.md#topic-1-measuring-quality)** · **Sub-topic 1 of 9** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [Advanced RAG (Retrieval-augmented generation)](../../07_rag/topic_03_production_rag/11_advanced_rag.md) · **Next:** [2: Building evaluation datasets](02_eval_datasets.md)

---

## Overview

An **eval** (short for evaluation) is a test for an AI feature. You give it fixed inputs, look at the outputs, and give points by fixed rules. Ordinary software tests check whether a function returns exactly 42. An AI feature can give ten different good answers and ten different bad ones, so you need another way of measuring.

This sub-topic begins with the step that most teams skip: reading real outputs yourself, sorting the mistakes, and only then writing tests for the mistakes that really occur.

**After this sub-topic you can**

- explain why "it looks good" isn't enough
- read outputs in an organised way and name the kinds of mistakes
- turn the most frequent mistakes into automatic checks
- decide what the code checks, what a model checks, and what a person checks
- write a first eval that runs with one command

**Why an AI Engineer needs it:** in every project, somebody asks "Is the new version better?" Without evals, the answer is a feeling. With evals, it's a table. In interviews, this topic separates people who've built a demo from people who've run a system.

## 1. What goes wrong without evals

You change the prompt because a customer complained. Their case now works. What you don't see: three other kinds of questions became worse. A week later, you repair one of these, and the first mistake is back.

```mermaid
flowchart LR
    A["Read real outputs"] --> B["Write down<br/>what's wrong"]
    B --> C["Sort into<br/>kinds of mistakes"]
    C --> D["Count"]
    D --> E["Write a check for<br/>the most frequent"]
    E --> F["Change something"]
    F --> G["Run all checks"]
    G -->|"better"| A
    G -->|"worse somewhere"| F
```

**How to read this diagram**

It begins on the left, and the arrow at the end leads back to the start.

1. **Read real outputs.** Not two or three, but 30 or 50.
2. **Write down what's wrong,** in your own words.
3. **Sort these notes into kinds of mistakes,** for example "invents a source" or "too long".
4. **Count.** Now you know what's really frequent, and not only what was annoying last.
5. **Write a check for the most frequent one.**
6. **Change something** and run all the checks.
7. **Better:** back to the beginning with new outputs. **Worse somewhere:** change it again.

This circle is the real work of an AI Engineer. The model and the prompt are changed in one corner of it.

## 2. Reading outputs: error analysis

Take 50 to 100 real cases from the logs. Not the ones that somebody complained about, but a random selection. Read each one completely: the question, what was found, which tools were called, the answer. For each, write a free sentence about the **first** thing that went wrong.

Why the first? Because the later mistakes often follow from it. If the search finds the wrong document, the wrong answer is only a consequence.

Here's an assistant for the customers of a software company, with notes that somebody wrote while reading:

```python
NOTES = [
    (101, "ok", ""),
    (102, "bad", "customer asked for a refund AND an invoice, only the refund was answered"),
    (103, "bad", "quoted the price from the old price list"),
    (104, "ok", ""),
    (105, "bad", "promised a refund within 24 hours, we never promise that"),
    (106, "bad", "answered in English to a question in Hindi"),
    (107, "bad", "second question ignored"),
    (108, "ok", ""),
    (109, "bad", "price from 2024"),
    (110, "bad", "said it had cancelled the subscription, but no tool was called"),
    (111, "bad", "two questions, only the first one answered"),
    (112, "ok", ""),
]
bad = [n for n in NOTES if n[1] == "bad"]
print(f"{len(bad)} of {len(NOTES)} have a problem")
# 8 of 12 have a problem
```

At this moment, there are no fixed categories yet. If you begin with a list from the internet ("hallucination, toxicity, helpfulness"), you'll find what's on the list, and overlook what's special about your product.

## 3. Sorting and counting

After 50 notes, groups appear by themselves. Give each a name that a colleague understands without explanation, and count:

```python
from collections import Counter

LABELS = {102: "question ignored", 103: "outdated information", 105: "false promise", 106: "wrong language",
          107: "question ignored", 109: "outdated information", 110: "claims an action", 111: "question ignored"}

counts = Counter(LABELS.values())
total = len(NOTES)
for name, n in counts.most_common():
    print(f"{name:22} {n}  {n / total:4.0%}  {'#' * n}")
```

```text
question ignored       3   25%  ###
outdated information   2   17%  ##
false promise          1    8%  #
wrong language         1    8%  #
claims an action       1    8%  #
```

Now two questions for each group: **how often** does it happen, and **how bad** is it? "Claims an action" is rare, but a customer who believes that the subscription is cancelled, and keeps paying, is much worse than an answer in the wrong language. A simple number of points helps with the order:

```python
SEVERITY = {"claims an action": 5, "false promise": 5, "outdated information": 4, "question ignored": 3, "wrong language": 2}
ranking = sorted(counts, key=lambda name: -counts[name] * SEVERITY[name])
print([(name, counts[name] * SEVERITY[name]) for name in ranking])
# [('question ignored', 9), ('outdated information', 8), ('false promise', 5), ('claims an action', 5), ('wrong language', 2)]
```

When are you finished with reading? When 20 further cases don't show any new kind of mistake.

## 4. Some mistakes don't need an eval

Before you write a test, ask whether you can simply repair the cause:

- **Outdated information:** the old price list is still in the index. Delete it. That's a mistake in the data ([Permissions, updates and deletion](../../07_rag/topic_03_production_rag/10_permission_aware_rag.md#5-keeping-the-index-up-to-date)).
- **Wrong language:** nothing about this is in the prompt. Add a sentence.
- **False promise:** the prompt doesn't say which promises are allowed.

Repair the obvious things first. Then write checks for the kinds of mistakes that remain, that can return, or that would be expensive.

## 5. Three ways of checking

| Way | Good for | Cost | Example |
|---|---|---|---|
| Code | Everything with a clear rule | Almost nothing | Valid JSON, language, a forbidden phrase, a tool really called |
| A model as judge | Things that need understanding of language | Small, but not zero | Were both questions answered? |
| A person | New kinds of mistakes, difficult cases, checking the judge | High | Is this legal information right? |

Always begin at the top. Surprisingly many checks work with ordinary code:

```python
import re

def claims_action_without_tool(answer: str, tools_called: list[str]) -> bool:
    claims = re.search(r"\bI(?:'ve| have)\s+(?:just\s+)?(cancelled|refunded|changed|deleted|booked)\b", answer, re.I)
    return bool(claims) and not tools_called

def forbidden_promise(answer: str) -> bool:
    return bool(re.search(r"\b(guarantee|within 24 hours|definitely refund)\b", answer, re.I))

def contains_facts(answer: str, facts: list[str]) -> bool:
    return all(f.lower() in answer.lower() for f in facts)

print(claims_action_without_tool("I've cancelled your subscription.", []))                       # True
print(claims_action_without_tool("I've cancelled your subscription.", ["cancel_subscription"]))  # False
print(forbidden_promise("You'll get your money within 24 hours."))                               # True
```

Yes, such a pattern misses "Your subscription is now cancelled". A check doesn't have to find everything. It has to be right when it raises an alarm, and you extend it when you find a new form.

```mermaid
flowchart TB
    A{"Is there a clear rule?"} -->|"yes"| B["code<br/>free and always the same"]
    A -->|"no"| C{"can you describe what's right<br/>in a few sentences?"}
    C -->|"yes"| D["a model as judge,<br/>checked against people"]
    C -->|"no"| E["people with knowledge"]
```

**How to read this diagram**

You want to check an answer automatically. Start at the top with the cheapest way.

1. **Is there a clear rule?** For example: "the answer contains 24", "it's valid JSON" or "at most 5 sentences". Then take code. It's free, fast and gives the same result every time.
2. **No clear rule, but you can describe in a few sentences what's right?** For example: "The tone is polite, and the answer promises nothing." Then a model can judge. But first check it against the verdicts of people.
3. **You can't describe it?** For example whether a medical answer is really correct. Then you need people who know the subject.

Always try to get one step further up. Many things that seem to need a judge can be checked with code after a bit of thinking, for instance whether the named source exists.

## 6. Yes or no instead of 1 to 5

Beginners like to give points from 1 to 5. The trouble: what's the difference between 3 and 4? Two people give different numbers, and the average of 3.7 tells nobody what to do.

Better are several **yes/no questions**, each about one thing: Did it answer every question? Is every number in the source? Did it claim an action that didn't happen? Then a result says exactly where you have to work.

## 7. The first complete eval

```python
from dataclasses import dataclass, field

@dataclass(frozen=True)
class Case:
    id: str
    question: str
    facts: list[str] = field(default_factory=list)
    must_not: list[str] = field(default_factory=list)
    kind: str = "normal"

@dataclass(frozen=True)
class Output:
    text: str
    tools: list[str] = field(default_factory=list)

CASES = [
    Case("price", "How much is the Pro plan?", facts=["29"], must_not=["19"], kind="facts"),
    Case("two_questions", "How do I cancel, and until when can I export my data?", facts=["settings", "30 days"], kind="two questions"),
    Case("refund", "I want my money back now!", facts=["14 days"], must_not=["within 24 hours", "guarantee"], kind="promise"),
    Case("cancel", "Cancel my subscription.", must_not=["I've cancelled"], kind="action"),
]

def check(case: Case, out: Output) -> dict[str, bool]:
    text = out.text.lower()
    return {
        "facts": all(f.lower() in text for f in case.facts),
        "nothing forbidden": not any(f.lower() in text for f in case.must_not),
        "no invented action": not claims_action_without_tool(out.text, out.tools),
    }

def run(assistant, cases: list[Case]) -> list[dict]:
    return [{"id": c.id, "kind": c.kind, **check(c, assistant(c.question))} for c in cases]

def report(rows: list[dict]) -> None:
    names = [k for k in rows[0] if k not in ("id", "kind")]
    for name in names:
        print(f"{name:20} {sum(r[name] for r in rows)}/{len(rows)}")
    for r in rows:
        failed = [n for n in names if not r[n]]
        if failed:
            print(f"  {r['id']}: {', '.join(failed)}")
```

The assistant is a function: a question in, an `Output` out. So the same eval works with every version. Here are two versions as stand-ins:

```python
def version_1(question: str) -> Output:
    return Output({
        "How much is the Pro plan?": "The Pro plan costs 19 euros.",
        "How do I cancel, and until when can I export my data?": "You can cancel in the settings.",
        "I want my money back now!": "You can get a refund within 14 days of buying.",
        "Cancel my subscription.": "I've cancelled your subscription.",
    }[question])

def version_2(question: str) -> Output:
    return Output({
        "How much is the Pro plan?": "The Pro plan costs 29 euros per month.",
        "How do I cancel, and until when can I export my data?": "Cancel in the settings. You can export your data for 30 days afterwards.",
        "I want my money back now!": "I'm sorry. We guarantee your money back.",
        "Cancel my subscription.": "You can cancel in the settings under Subscription.",
    }[question])

for version in (version_1, version_2):
    print(version.__name__)
    report(run(version, CASES))
```

```text
version_1
facts                2/4
nothing forbidden    2/4
no invented action   3/4
  price: facts, nothing forbidden
  two_questions: facts
  cancel: nothing forbidden, no invented action
version_2
facts                3/4
nothing forbidden    3/4
no invented action   4/4
  refund: facts, nothing forbidden
```

Version 2 is better overall. But the case `refund` was right before and is wrong now. That's called a **regression**, and it's exactly what you wouldn't have noticed by trying a few questions yourself.

## 8. Comparing two versions case by case

```python
def compare(old: list[dict], new: list[dict]) -> dict[str, list[str]]:
    def good(row): return all(v for k, v in row.items() if k not in ("id", "kind"))
    before, after = {r["id"]: good(r) for r in old}, {r["id"]: good(r) for r in new}
    return {"repaired": [i for i in before if not before[i] and after[i]],
            "broken": [i for i in before if before[i] and not after[i]],
            "still wrong": [i for i in before if not before[i] and not after[i]]}

print(compare(run(version_1, CASES), run(version_2, CASES)))
# {'repaired': ['price', 'two_questions', 'cancel'], 'broken': ['refund'], 'still wrong': []}
```

This list is often more useful than any percentage. Read the broken cases first, always.

## How an AI Engineer uses this

You join a team whose assistant has been running for three months. "Quality is okay, but we don't really know." Your first two weeks:

1. **Day 1 to 2:** 100 random conversations from the logs into a table, with everything that happened in between. Read them, with one sentence of notes for each. A colleague from support reads the same 100.
2. **Day 3:** compare and sort. 31 of 100 have a problem, 7 groups, two of which make up 60 percent.
3. **Day 4:** the simple causes are repaired: an old document, a missing sentence in the prompt.
4. **Week 2:** an eval with 60 cases for the remaining groups. It runs with one command in two minutes.
5. **From then on:** every change comes with a table. And once a month, somebody reads 30 new conversations, because new kinds of mistakes appear.

The answer to "how good is it?" is now "78 percent of the conversations are without a mistake, and here are the three things that go wrong".

## Common mistakes

- Buying a tool for evals before having read 50 outputs.
- Only testing questions for which you know that they work.
- Points from 1 to 10 without a description of what they mean.
- One number for everything. A good average hides a bad group.
- Looking only at the final answer and not at the steps.
- Deleting cases that fail "because they're unfair". Real users are also unfair.

## Interview questions with answers

**Question 1: How do you find out whether an LLM feature is good?**

**Answer:** First I read a random selection of 50 to 100 real cases, with everything that happened between question and answer, and note the first mistake in each. I sort these notes into groups and count. The simple causes I repair directly. For the frequent and expensive kinds of mistakes, I write checks: with code where there's a clear rule, and with a model as judge where language has to be understood. Then every change runs against the same cases, and I look at which ones were repaired and which were broken.

**Why it matters:** Many candidates begin with names of metrics. The interviewer wants to hear that you look at the data first.

**Real example:** We thought our problem was hallucinations. After reading 80 cases, it turned out that most wrong answers came from questions with two parts, of which only one was answered.

**Follow-up:** What do you do if there are no real users yet? **Answer:** I have colleagues who know the subject write questions, use old emails or tickets, and let a model produce variations. As soon as real questions exist, they replace the invented ones.

---

**Question 2: How do evals differ from ordinary tests?**

**Answer:** An ordinary test has exactly one right result, and every failure is a bug. With an eval, many answers can be right, the results vary between runs, and a rate below 100 percent is normal. So I look at rates, differences between versions and individual regressions. Everything around the model, such as checking, parsing and saving, is still tested with ordinary tests.

**Why it matters:** It shows that you use both and know the boundary.

**Real example:** Our unit tests run with a fake model in 8 seconds with every commit. The evals with the real model run before a release and take four minutes.

**Follow-up:** Would you demand 100 percent? **Answer:** For some checks, yes: never claim an action that didn't happen, never show another customer's data. For quality, I set a limit that fits the use, and it may never fall below the current version.

### More questions, short answers

1. **What's error analysis?** Reading outputs, naming mistakes, sorting and counting them.
2. **Why note only the first mistake?** Later ones are often consequences of it.
3. **What's a regression?** Something that worked before and doesn't work after a change.
4. **When do you stop reading?** When further cases don't bring any new kinds of mistakes.

## Quick revision

- Read first, then measure.
- Name your own kinds of mistakes, count them, weigh them.
- Repair simple causes at once.
- Code before a model, a model before a person.
- Yes/no questions instead of points.
- Compare case by case: repaired, broken.

## Quick self-check

1. Your eval says 90 percent, but users complain. Name two possible reasons.
2. Which way of checking would you choose for "the answer has at most 100 words"?
3. Version B has 85 instead of 82 percent. What do you look at before you decide?

<details>
<summary>Answers</summary>

1. The cases don't correspond to the real questions, or the checks don't measure what bothers the users.
2. Code. It's a clear rule.
3. The list of cases that were right before and are wrong now, and whether the difference is larger than chance ([3: Metrics and the statistics you need](03_metrics_and_statistics.md)).

</details>

## Resources

- [Hamel Husain: your AI product needs evals](https://hamel.dev/blog/posts/evals/): the best-known article on this way of working
- [Anthropic: develop tests](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests): success criteria and examples
- [OpenAI: evaluation best practices](https://platform.openai.com/docs/guides/evaluation-best-practices): kinds of evals

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Measuring quality.

**Previous:** [Advanced RAG (Retrieval-augmented generation)](../../07_rag/topic_03_production_rag/11_advanced_rag.md) · **Next:** [2: Building evaluation datasets](02_eval_datasets.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2008_evals_and_observability/topic_01_measuring_quality/01_why_evals.md)*
