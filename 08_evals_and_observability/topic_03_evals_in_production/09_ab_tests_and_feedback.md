# 9: A/B tests and user feedback

**[Topic 3: Evals in production](../README.md#topic-3-evals-in-production)** · **Sub-topic 9 of 9** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [8: Tracing and monitoring](08_tracing_and_monitoring.md) · **Next:** [Agents and workflows (Agents and MCP)](../../09_agents_and_mcp/topic_01_agent_foundations/01_what_agents_are.md)

---

## Overview

Evals say whether a version is better on your cases. Whether it helps real people is only shown in use. For this, there are two sources: **feedback** (what people say and do) and **A/B tests** (half of the users get version B, and you compare). A/B tests are older than AI, and many websites use them for buttons and prices. Here you learn what's different with AI features.

**After this sub-topic you can**

- collect feedback that says something
- use behaviour as a signal, not only thumbs
- plan an A/B test: measure, number, duration
- evaluate the result and avoid the usual traps
- decide when an A/B test isn't worth it

**Why an AI Engineer needs it:** the final question from every manager is "does it bring anything?" And in product companies, A/B tests are part of nearly every interview.

## 1. Feedback that somebody gives

Under each answer: thumbs up, thumbs down. It costs nothing, and yet you have to know what it's worth:

- Only 1 to 5 percent of people click at all.
- Mostly those who are annoyed or delighted. So the share isn't a measure of quality.
- "Down" can mean: wrong, too long, I don't like the rule itself.

It becomes useful with these additions:

- After "down", **one** further click: "wrong", "incomplete", "outdated", "didn't understand me", and an optional text field.
- The trace ID is saved with it ([8: Tracing and monitoring](08_tracing_and_monitoring.md)).
- You watch **changes**, not the absolute value. From 4 to 9 percent of "down" is a signal, whatever 4 percent means.
- Somebody reads all the negative ones, every week, and turns them into cases ([2: Building evaluation datasets](../topic_01_measuring_quality/02_eval_datasets.md)).

## 2. Feedback that somebody gives without noticing

What people **do** is available for every request, and more honest:

| Signal | Probably means |
|---|---|
| Asks the same thing again in other words | Not answered |
| Copies the answer | Useful |
| Changes the suggested text only slightly before sending | Good suggestion |
| Deletes the suggestion and writes themselves | Useless |
| Asks for a person | Failed |
| Opens the source | Interested, or doesn't trust it |
| Opens a ticket within 24 hours after the chat | Not solved |

"Asks again" can be recognised roughly with little code:

```python
import re

STOP = {"the", "a", "an", "is", "do", "i", "how", "what", "my", "to", "can", "for", "and", "of", "in", "it"}

def words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}

def asked_again(first: str, second: str, seconds_between: int, limit: float = 0.4) -> bool:
    a, b = words(first), words(second)
    return bool(a and b) and seconds_between < 300 and len(a & b) / len(a | b) >= limit

print(asked_again("How do I cancel my subscription?", "cancel subscription how??", 40))        # True
print(asked_again("How do I cancel my subscription?", "What does the Pro plan cost?", 40))     # False
```

For real use, embeddings are better than common words, but this version is enough for a first look.

For suggested texts, the share that remains is a wonderful measure:

```python
import difflib

def kept(suggestion: str, sent: str) -> float:
    return round(difflib.SequenceMatcher(None, suggestion.split(), sent.split()).ratio(), 2)

print(kept("Your parcel was sent on Monday and arrives on Thursday.", "Hi! Your parcel was sent on Monday and arrives on Thursday."))   # 0.95
print(kept("Your parcel was sent on Monday and arrives on Thursday.", "Please call us."))                                             # 0.0
```

Careful with the interpretation. Long conversations can mean "exciting" or "it doesn't understand me". So check with 50 examples whether the signal really means what you think.

## 3. How an A/B test works

Users are divided at random into two groups. A gets the old version, B the new one. Everything else is the same. If B does better afterwards, it's because of the version.

```mermaid
flowchart LR
    A["Hypothesis<br/>and one main measure"] --> B["Calculate how many<br/>users are needed"]
    B --> C["Divide by user ID"]
    C --> D["Run for the planned time,<br/>at least one full week"]
    D --> E["Check the division,<br/>then evaluate"]
    E --> F{"Better, and no guard<br/>measure is worse?"}
    F -->|"yes"| G["Introduce"]
    F -->|"no"| H["Keep the old one,<br/>write down what was learned"]
```

**How to read this diagram**

Read the steps from left to right. The first two take place before a single user sees anything.

1. **A hypothesis and one main measure:** "With shorter answers, more questions are solved without a follow-up question." If you look at ten measures, one of them is always better by chance.
2. **Calculate how many users are needed.** For small differences, that can be thousands.
3. **Divide by user ID,** half gets A, half gets B.
4. **Let it run for the planned time,** at least a full week, because people ask differently on Mondays than on Saturdays. Don't stop earlier just because it looks good at the moment.
5. **Check the division,** then evaluate.
6. **The diamond has two conditions:** the main measure is better **and** nothing important has got worse, such as cost or response time.

"Keep the old one" isn't a failure. You now know something that you'd only have guessed before.

The division has to be **stable**: somebody must not get version A today and B tomorrow. A hash does this without a database:

```python
import hashlib
from collections import Counter

def group(user_id: str, experiment: str, share_b: float = 0.5) -> str:
    number = int(hashlib.sha256(f"{experiment}:{user_id}".encode()).hexdigest()[:8], 16) / 0xFFFFFFFF
    return "B" if number < share_b else "A"

print(group("u-17", "reranker"), group("u-17", "reranker"), group("u-17", "tone"))
print(Counter(group(f"u-{i}", "reranker") for i in range(10_000)))
# A A B
# Counter({'A': 5091, 'B': 4909})
```

The name of the experiment is part of the hash. Otherwise the same people would always be in group B, in all experiments.

Divide by **user**, not by request. With an assistant, one answer influences the next question. In a company tool, sometimes even by team, because colleagues show each other the answers.

## 4. The right measure

You need **one** main measure that you fix **beforehand**, and a few guard measures that must not get worse.

For a support assistant:

- Main measure: share of conversations without a ticket in the following 24 hours.
- Guards: p95, costs per conversation, complaints, share of handovers to a person.

A good main measure is close to the real benefit, can move within a few weeks, and can't be improved by cheating. "Number of messages" is bad: it rises when the assistant becomes worse, and people have to ask more often.

## 5. How long?

You calculate the number beforehand. For shares, it's the formula from [3](../topic_01_measuring_quality/03_metrics_and_statistics.md#5-how-many-cases-do-you-need):

```python
import math

def users_per_group(base: float, improvement: float) -> int:
    new = base + improvement
    average = (base + new) / 2
    top = 1.96 * math.sqrt(2 * average * (1 - average)) + 0.84 * math.sqrt(base * (1 - base) + new * (1 - new))
    return math.ceil((top / improvement) ** 2)

for improvement in (0.05, 0.03, 0.01):
    n = users_per_group(0.62, improvement)
    print(f"from 62% to {0.62 + improvement:.0%}: {n} per group, {math.ceil(2 * n / 900)} days with 900 users per day")
```

```text
from 62% to 67%: 1435 per group, 4 days with 900 users per day
from 62% to 65%: 4037 per group, 9 days with 900 users per day
from 62% to 63%: 36749 per group, 82 days with 900 users per day
```

If 82 days come out, you've learned something important before you start: this test isn't worth it. Test something bolder, or decide by evals.

At least one complete week, better two, because Monday is different from Sunday. And then there's the **novelty effect**: people try out new things. After two weeks, you know more.

## 6. Evaluating

```python
def evaluate(success_a: int, n_a: int, success_b: int, n_b: int) -> dict:
    a, b = success_a / n_a, success_b / n_b
    together = (success_a + success_b) / (n_a + n_b)
    z = (b - a) / math.sqrt(together * (1 - together) * (1 / n_a + 1 / n_b))
    p = math.erfc(abs(z) / math.sqrt(2))
    half = 1.96 * math.sqrt(a * (1 - a) / n_a + b * (1 - b) / n_b)
    return {"A": round(a, 3), "B": round(b, 3), "difference": (round(b - a - half, 3), round(b - a + half, 3)), "p": round(p, 4)}

print(evaluate(2521, 4070, 2664, 4055))
# {'A': 0.619, 'B': 0.657, 'difference': (0.017, 0.058), 'p': 0.0004}
```

Report the interval: "B solves 2 to 6 percentage points more". The p-value only says that it's probably not chance.

**Before** you look at the result, check the division. With a planned 50:50, you should have nearly the same number of users in each group. If 5,300 are in A and 4,700 in B, something's wrong (**sample ratio mismatch**), for example because version B is slower, and people leave before being counted. Then the result is worthless, however good it looks:

```python
def division_ok(n_a: int, n_b: int, share_b: float = 0.5) -> bool:
    n = n_a + n_b
    z = (n_b - n * share_b) / math.sqrt(n * share_b * (1 - share_b))
    return math.erfc(abs(z) / math.sqrt(2)) > 0.001

print(division_ok(4070, 4055), division_ok(5300, 4700))       # True False
```

The most frequent mistake is **peeking**: looking every day, and stopping as soon as p falls below 0.05. A simulation in which A and B are **identical** shows what this does:

```python
import numpy as np

rng = np.random.default_rng(0)
tests, days, per_day = 2000, 20, 200
a = rng.binomial(per_day, 0.62, (tests, days)).cumsum(axis=1)
b = rng.binomial(per_day, 0.62, (tests, days)).cumsum(axis=1)
n = per_day * np.arange(1, days + 1)
rate = (a + b) / (2 * n)
z = np.abs(b / n - a / n) / np.sqrt(rate * (1 - rate) * 2 / n)
print(f"only at the end: {np.mean(z[:, -1] > 1.96):.0%} false winners, looking every day: {np.mean((z > 1.96).any(axis=1)):.0%}")
# only at the end: 5% false winners, looking every day: 24%
```

In nearly a quarter of the tests, a "winner" would have been celebrated, although both versions are the same.

Fix the duration beforehand, and evaluate once. Only stop early for one reason: harm. There are also methods that allow looking in between (sequential tests), and the larger platforms offer them.

## 7. Safer steps

- **Shadow mode:** version B answers as well, but nobody sees it. You compare quality, time and costs without a risk. It costs twice as much.
- **Canary release:** first 1 percent, then 5, then 25. This is about safety, not about comparison ([Deployment and releases](../../11_docker_and_cicd/topic_02_cicd_and_kubernetes/05_deployment_strategies.md)).
- **Interleaving,** for search results: a mixed list of both versions, and you look at which hits are clicked. Needs far fewer users than an A/B test.

A sensible order for a larger change: evals, then shadow mode, then 5 percent, then A/B test, then everybody.

And when don't you do an A/B test? With fewer than a few thousand users, with changes that are obviously right (a mistake repaired), and where a bad version would do harm. In internal tools with 80 users, conversations with five of them tell you more.

## How an AI Engineer uses this

A bank has an assistant in its app, with 12,000 conversations per week. Your new version searches better: in the evals, right answers rise from 81 to 87 percent. The product manager wants proof.

Beforehand, you write one page: main measure "no call to the hotline within 24 hours", 71 percent today. You want to recognise 2 points, that's about 8,000 conversations per group, so nearly two weeks. Guards: p95 below 5 seconds, costs, complaints.

After two weeks: 71.2 against 73.6 percent, interval from 1.3 to 3.5 points. The division is right. But p95 has risen from 3.9 to 5.6 seconds, because of the reranker. So it isn't introduced yet. You limit the reranker to 20 candidates, check with the evals that the quality remains, and test again for a week. 73.4 percent and 4.3 seconds. Now everybody gets it.

2.2 points of 50,000 conversations per month are 1,100 calls fewer. With 6 euros per call, that's 6,600 euros per month, against 900 euros of additional costs. This sentence belongs at the top of your report.

## Common mistakes

- Choosing the measure after seeing the results.
- Stopping as soon as it looks good.
- Dividing by request, so that users get both versions mixed.
- Changing the prompt in the middle of the test.
- Looking at 20 subgroups and celebrating the one that's significant.
- Using thumbs as the only measure.
- "Not significant" sold as "no difference".

## Interview questions with answers

**Question 1: How would you test whether a new version of an AI assistant is better?**

**Answer:** In steps. First offline with evals on fixed cases, with attention to regressions, time and costs. If this is good, a short time in shadow mode or for a few percent of the users, to see problems in operation. Then an A/B test, divided by user, with a main measure fixed beforehand that's close to the benefit, for example "no ticket within 24 hours", and guard measures. I calculate the number of users beforehand, let it run for at least a full week, check the division, and report the difference with an interval.

**Why it matters:** The interviewer wants both worlds: offline evaluation and the effect on users.

**Real example:** A version with better evals was worse in the A/B test, because it was 3 seconds slower. The evals hadn't included the waiting time.

**Follow-up:** What if there are only 200 users? **Answer:** Then an A/B test only recognises huge differences. I'd rely on evals, on conversations with users, and on reading real courses.

---

**Question 2: What's peeking, and why is it a problem?**

**Answer:** Looking at the result repeatedly and stopping as soon as it's significant. With each look, there's another chance of being fooled by coincidence. If you look every day for three weeks, the false alarms rise from 5 to about 24 percent. So I fix the duration beforehand, or use a sequential method that's made for this. I only stop early in the case of harm.

**Why it matters:** This happens in nearly every company, often with the best intentions.

**Real example:** On day 4, our new version was 6 points ahead, and people wanted to introduce it. On day 14, the difference was 0.4.

**Follow-up:** What do you do when managers demand interim results? **Answer:** I show the guard measures and the number of users so far, and for the main measure the date on which it's evaluated.

### More questions, short answers

1. **What's a guard measure?** A value that must not get worse, such as waiting time or costs.
2. **What's shadow mode?** The new version calculates along, but its answers aren't shown.
3. **What's a sample ratio mismatch?** The groups don't have the planned sizes. The result can't be trusted.
4. **What's better than thumbs?** Behaviour: asks again, opens a ticket, keeps the suggestion.

## Quick revision

- Thumbs: only changes, and read the negative ones.
- Behaviour is available for every request.
- One main measure, fixed beforehand, plus guards.
- Divide by user, with a hash.
- Calculate the number, run for full weeks, evaluate once.
- Few users: evals and conversations.

## Quick self-check

1. Version B has more messages per conversation. Good or bad?
2. Why does the name of the experiment go into the hash?
3. After 5 of 14 days, p = 0.03. What do you do?

<details>
<summary>Answers</summary>

1. It can't be said from this alone. It can mean interest or misunderstandings. Look at whether the matter was solved.
2. So that the division is mixed anew for each experiment, and not always the same people get the new version.
3. Let it run on until the planned end, unless a guard measure shows harm.

</details>

## Resources

- [Evan Miller: how not to run an A/B test](https://www.evanmiller.org/how-not-to-run-an-ab-test.html): peeking, explained clearly
- [Trustworthy online controlled experiments](https://experimentguide.com/): the standard book, by Kohavi and others
- [Langfuse: user feedback](https://langfuse.com/docs/observability/features/user-feedback): connecting feedback with traces

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Evals in production.

**Previous:** [8: Tracing and monitoring](08_tracing_and_monitoring.md) · **Next:** [Agents and workflows (Agents and MCP)](../../09_agents_and_mcp/topic_01_agent_foundations/01_what_agents_are.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2008_evals_and_observability/topic_03_evals_in_production/09_ab_tests_and_feedback.md)*
