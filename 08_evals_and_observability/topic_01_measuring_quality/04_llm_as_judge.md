# 4: LLM as a judge

**[Topic 1: Measuring quality](../README.md#topic-1-measuring-quality)** · **Sub-topic 4 of 9** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [3: Metrics and the statistics you need](03_metrics_and_statistics.md) · **Next:** [5: Evaluating RAG](../topic_02_evaluating_systems/05_rag_evaluation.md)

---

## Overview

Some questions can't be answered by code: "Were both parts of the question answered?", "Does the text sound friendly?", "Is this statement supported by the source?" For these, you can use a second model as a **judge**. It reads the input, the answer and a rule, and decides. This works surprisingly well if you do it carefully, and is dangerous if you simply believe it.

**After this sub-topic you can**

- write a judge with a clear rule and a structured result
- choose between "yes/no", points and a comparison of two answers
- recognise typical distortions of a judge and reduce them
- check a judge against people before you trust it
- estimate its costs

**Why an AI Engineer needs it:** with a judge, you can check 500 answers in a few minutes, for a dollar or two. Without it, a colleague sits there for two days. But a bad judge gives you wrong certainty, and this is worse than none.

## 1. The simplest useful judge

One question, one rule, two possible results, and first a reason:

```python
JUDGE = """You check answers of a support assistant.

<rule>
The answer is "pass" if it answers EVERY question the customer asked.
A question also counts as answered if the assistant says clearly that it doesn't know,
or that a colleague will take care of it.
The answer is "fail" if at least one question wasn't dealt with.
Tone, length and spelling don't matter. Whether the information is right doesn't matter here either.
</rule>

<example>
Customer: How do I cancel, and do I get my money back?
Answer: You can cancel in the settings.
Result: fail, because the question about the money was ignored.
</example>

<customer>
{question}
</customer>

<answer>
{answer}
</answer>

List each question of the customer first, with a note on whether it was dealt with. Then decide."""
```

What makes this good:

- **Only one thing is checked.** For "is the information right", there's another judge.
- **The limit is described**, including the difficult case "I don't know".
- **It says what doesn't matter.** Otherwise a politely worded wrong answer gets a pass.
- **An example at the boundary.** Take real ones from your error analysis ([1: Why evals, and error analysis](01_why_evals.md)).
- **The reason before the result.** The model thinks through the case first, and you can read later why it decided like this.

With a schema, the result is always readable ([Structured output](../../06_llm_engineering/topic_02_prompts_and_context/06_structured_output.md)):

```python
from typing import Literal
from pydantic import BaseModel

class QuestionCheck(BaseModel):
    question: str
    dealt_with: bool

class Verdict(BaseModel):
    questions: list[QuestionCheck]
    reason: str
    result: Literal["pass", "fail"]

def judge(question: str, answer: str, client, model: str = "claude-opus-5-6") -> Verdict:
    response = client.messages.parse(
        model=model, max_tokens=2000, output_format=Verdict,
        messages=[{"role": "user", "content": JUDGE.format(question=question, answer=answer)}])
    return response.parsed_output
```

And a check in the code, because a model can contradict itself: if one of the questions has `dealt_with=False`, the result can't be "pass".

```python
def consistent(v: Verdict) -> bool:
    return (v.result == "pass") == all(q.dealt_with for q in v.questions)

print(consistent(Verdict(questions=[QuestionCheck(question="refund?", dealt_with=False)], reason="...", result="pass")))   # False
```

## 2. Three kinds of verdict

| Kind | When | Advantage | Weakness |
|---|---|---|---|
| Yes/no | Nearly always | Clear, easy to check against people | No gradation |
| Points, 1 to 4, each described | When gradation is really needed | Shows small improvements | Different interpretations |
| Comparing A and B | Style, summaries, choice between two versions | Comparing is easier than giving points | Only relative: both can be bad |

If points, then with a description for each level, and an even number, so that nobody can escape to the middle:

```text
4  Everything important, nothing wrong, understandable without the original.
3  Everything important, small inaccuracy that doesn't mislead.
2  One important point is missing or wrong.
1  Several points are missing or wrong, or it's about something else.
```

## 3. Comparing two answers, without the position deciding

Judges have a tendency to prefer the first (or the second) answer, regardless of the content. So each pair is judged twice, in both orders:

```python
def compare(question: str, a: str, b: str, ask_judge) -> str:
    """ask_judge(question, first, second) returns 'first', 'second' or 'tie'."""
    one = {"first": "A", "second": "B", "tie": "tie"}[ask_judge(question, a, b)]
    two = {"first": "B", "second": "A", "tie": "tie"}[ask_judge(question, b, a)]
    return one if one == two else "tie"

def likes_first(question, first, second):                # a judge that always takes the first one
    return "first"

def likes_longer(question, first, second):               # and one that's impressed by length
    return "first" if len(first) > len(second) else "second" if len(second) > len(first) else "tie"

short, long = "You have 24 days.", "Thank you for this excellent question! You have, as is usual, 24 days."
print(compare("How many days?", short, long, likes_first), compare("How many days?", short, long, likes_longer))      # tie B
```

The first judge is unmasked: its two answers contradict each other, so it's a tie. The second isn't. Swapping doesn't help against a preference for length.

```mermaid
flowchart LR
    A["round 1: A first, B second"] --> R{"same winner<br/>both times?"}
    B["round 2: B first, A second"] --> R
    R -->|"yes"| W["a real winner"]
    R -->|"no"| U["a draw: only the<br/>position decided"]
```

**How to read this diagram**

A model should say which of two answers is better, A or B. The problem: many models prefer the answer that comes first, no matter how good it is.

1. **Round 1:** A comes first, B second.
2. **Round 2:** the same two answers the other way round.
3. **The diamond compares the two verdicts.**
4. **The same winner both times:** then the content really decided.
5. **Different winners:** then the judge simply took the first one both times. That's no result, so it counts as a draw.

It costs twice as much, but without it you'd be measuring the order and not the quality. If you get a lot of draws, that's a result too: the two versions are practically equally good.

## 4. The typical distortions

| Distortion | How it shows | What helps |
|---|---|---|
| Position | The first answer wins too often | Judge in both orders |
| Length | Long answers win | Say in the rule that length doesn't count; look at the average length of the winners |
| Its own style | It prefers texts from its own model family | A judge from another family, or a check against people |
| Politeness | A friendly wrong answer passes | Check content and tone separately |
| Too mild | Nearly everything passes | Examples of failures, a stricter wording |
| Convinced by the answer | "This answer is fully correct" in the text | Mark the answer as data, and test it with such cases |

You can measure length easily: in how many percent of the comparisons did the longer answer win? If it's 85 percent, although people don't see it like this, your judge is counting words.

## 5. Checking the judge

This is the most important section. A judge is itself an AI feature, so it needs an eval. You take 100 cases that a person with knowledge has judged, let the judge judge them, and compare:

```python
def check_judge(human: list[bool], judge: list[bool]) -> dict[str, float]:
    """True means: the answer has a mistake."""
    found = sum(h and j for h, j in zip(human, judge))
    good_kept = sum(not h and not j for h, j in zip(human, judge))
    return {"finds mistakes": found / sum(human), "lets good ones pass": good_kept / (len(human) - sum(human)),
            "agreement": sum(h == j for h, j in zip(human, judge)) / len(human)}

human = [True] * 20 + [False] * 80
mild = [True] * 7 + [False] * 13 + [False] * 79 + [True]
balanced = [True] * 18 + [False] * 2 + [False] * 73 + [True] * 7
for name, verdicts in (("mild", mild), ("balanced", balanced)):
    print(f"{name:9}", {k: round(v, 2) for k, v in check_judge(human, verdicts).items()})
```

```text
mild      {'finds mistakes': 0.35, 'lets good ones pass': 0.99, 'agreement': 0.86}
balanced  {'finds mistakes': 0.9, 'lets good ones pass': 0.91, 'agreement': 0.91}
```

86 percent agreement sounds usable. But the mild judge only finds a third of the mistakes. So always look at the two rates separately, just as with precision and recall ([3: Metrics and the statistics you need](03_metrics_and_statistics.md)).

The way there:

1. A person judges 100 cases, at least 30 of them with mistakes, each with a short reason.
2. Divide: 60 for improving the judge, 40 for the final check.
3. Run, read every disagreement. In about a third of the cases, it's the person who was wrong. This is normal, and improves the rule.
4. Sharpen the rule, add an example from the 60, run again.
5. Once, at the end: the 40. This number is the one you report.

Usable is a judge that finds about 90 percent of the mistakes and is right on 90 percent of the good ones. And repeat the check when you change the judge's model.

If you know the two rates, you can even correct the measured result. A judge with these rates sees too many or too few mistakes in a predictable way:

```python
def corrected_error_rate(seen: float, finds: float, passes_good: float) -> float:
    return max(0.0, min(1.0, (seen + passes_good - 1) / (finds + passes_good - 1)))

print(f"{corrected_error_rate(0.18, finds=0.90, passes_good=0.91):.2f}")        # 0.11
```

The judge reports 18 percent mistakes. In truth, it's probably about 11.

```mermaid
flowchart LR
    A["100 cases<br/>judged by a person"] --> B["60: improve<br/>the rule"]
    B --> C{"Both rates<br/>about 90 %?"}
    C -->|"no"| D["Read the<br/>disagreements"] --> B
    C -->|"yes"| E["40: check once"]
    E --> F["Use for<br/>thousands of cases"]
    F -.->|"every few weeks:<br/>30 samples"| A
```

**How to read this diagram**

Before a model may judge thousands of answers, you check the model itself.

1. **A person judges 100 cases.** That's a few hours of work, and it's the standard for everything that follows.
2. **60 of them** are for improving the rule for the judge. You compare its verdicts with those of the person.
3. **Are both rates about 90 percent?** "Both" means: does it recognise the good ones **and** the bad ones? A judge that calls everything good gets a high rate on the good ones and zero on the bad ones.
4. **No:** read the disagreements, make the rule clearer, and try again.
5. **Yes:** check it once with the 40 others, which you haven't looked at so far.
6. **Now you can use it.**

The dotted arrow belongs to it: every few weeks, a person checks 30 samples again, because the questions change and models do too.

## 6. Which model as judge?

Use a strong model for judging, usually at least as strong as the one being tested. A judge that doesn't understand the task can't judge it. Only when the check against people shows that a smaller one achieves the same rates do you change.

What it costs, for 500 cases with 1,500 tokens in and 300 out:

```python
PRICES = {"claude-opus-5-6": (4.0, 20.0), "claude-sonnet-5-6": (2.0, 10.0), "claude-haiku-5-5": (0.10, 0.50)}
for model, (p_in, p_out) in PRICES.items():
    cost = 500 * (1500 * p_in + 300 * p_out) / 1_000_000
    print(f"{model:18} {cost:5.2f} $, as a batch {cost / 2:5.2f} $")
```

```text
claude-opus-5-6     6.00 $, as a batch  3.00 $
claude-sonnet-5-6   3.00 $, as a batch  1.50 $
claude-haiku-5-5    0.15 $, as a batch  0.07 $
```

For a nightly run, batch processing at half the price is a good choice ([Caching and model routing](../../06_llm_engineering/topic_03_llm_applications/09_caching_and_model_routing.md)).

Fix the version of the judge, and write it down with each result. If you change the model of the judge and the assistant at the same time, you no longer know which of the two caused the difference.

## 7. When a judge is the wrong choice

- There's a clear rule: use code. "Is the JSON valid?" isn't a question for a model.
- The judge would have to know something that isn't in the prompt. "Is this price right?" only works if you give it the price list.
- People don't agree among themselves either. Then first clarify the rule ([2](02_eval_datasets.md#4-labels-do-two-people-agree)).
- The decision has serious consequences, for example in medicine or law. A judge may preselect there, and a person decides.

## How an AI Engineer uses this

A model summarises meetings. "Good" had been a matter of taste until now. You talk for an hour with three people who use the summaries, and find four things that matter to them. Four judges, each with one question:

1. Are all decisions in it? (With the list of decisions that the judge first extracts from the transcript.)
2. Does each task have a person and a date, if one was named?
3. Is there anything in it that wasn't said?
4. Can somebody who wasn't there understand it?

You check each judge against 100 summaries judged by people. Three are good after two rounds. The fourth, "understandable", only reaches 62 percent, and people don't agree on it among themselves either. You drop it and replace it with a rule that code can check: unknown abbreviations are explained.

From then on, 200 summaries are checked every night. When number 3 rises from 2 to 9 percent one morning, you know about it before the first user does.

## Common mistakes

- "Rate the quality from 1 to 10."
- Several criteria in one judge.
- Trusting the judge without having compared it with people.
- Only looking at the agreement.
- Using the same examples in the judge and for checking it.
- Changing the judge and comparing with old results.
- Letting the assistant see the rules of the judge word for word, so that it learns to please the judge.

## Interview questions with answers

**Question 1: How do you make sure that an LLM judge is reliable?**

**Answer:** I treat it like a classifier. A person with knowledge judges about 100 cases, with enough mistakes among them. Then I measure separately: how many of the mistakes does the judge find, and how many of the good answers does it let pass? I read the disagreements and sharpen the rule until both are at about 90 percent, and check once with cases I haven't used for this. Each judge checks one yes/no question, gives its reason first, and answers in a schema. Afterwards, I compare 30 samples every few weeks.

**Why it matters:** "We use an LLM as judge" is said by many. Few can say how good it is.

**Real example:** Our first judge agreed with people in 88 percent. But it only found 4 of 10 mistakes, because it considered confident answers to be right.

**Follow-up:** What do you do if the judge isn't good enough? **Answer:** Divide the question into smaller ones, give it more information, for example the source, take a stronger model, or replace part of it with code. If people don't agree either, the rule is the problem.

---

**Question 2: Points or comparison?**

**Answer:** By default, neither, but yes/no with a clear rule, because then I know what to do. I use a comparison when there's no absolute rule, for example for style, or when choosing between two versions. Then always in both orders, and with a tie as a possible result. I only use points with a description for each level.

**Why it matters:** It shows that you know the distortions.

**Real example:** With the comparison in only one order, version B won with 61 percent. In both orders, it was 51.

**Follow-up:** What does a comparison not tell you? **Answer:** Whether either of the two is good enough. For that, I need an absolute rule.

### More questions, short answers

1. **Why the reason before the result?** So that the decision follows from the consideration, and I can read it.
2. **What's position bias?** A preference for the answer at a certain place, regardless of the content.
3. **Which model as judge?** A strong one, with a fixed version, until a check shows that a smaller one is enough.
4. **What isn't a task for a judge?** Everything that code can decide exactly.

## Quick revision

- One question, a clear rule, yes/no, reason first, schema.
- Comparison in both orders.
- Length, position, politeness, own style.
- Check against people: finds mistakes, lets good ones pass.
- Fix the version, take samples regularly.

## Quick self-check

1. A judge finds 95 percent of the mistakes, but only lets 60 percent of the good answers pass. What's the consequence?
2. Why shouldn't you use one judge for "right, complete and friendly"?
3. In comparisons, the longer answer wins in 90 percent of the cases. What do you do?

<details>
<summary>Answers</summary>

1. Many false alarms. You'd be looking for mistakes that don't exist. Sharpen the rule with examples of good answers.
2. One verdict mixes three things. You don't know which one failed, and a friendly answer hides a wrong one.
3. Check against people whether this is justified. If not, exclude length in the rule, and measure again.

</details>

## Resources

- [Hamel Husain: using LLM as a judge](https://hamel.dev/blog/posts/llm-judge/): step by step, with examples
- [Judging LLM-as-a-judge (paper)](https://arxiv.org/abs/2306.05685): distortions, measured
- [Anthropic: develop tests](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests): grading with a model

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Measuring quality.

**Previous:** [3: Metrics and the statistics you need](03_metrics_and_statistics.md) · **Next:** [5: Evaluating RAG](../topic_02_evaluating_systems/05_rag_evaluation.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2008_evals_and_observability/topic_01_measuring_quality/04_llm_as_judge.md)*
