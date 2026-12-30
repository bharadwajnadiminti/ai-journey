# 5: Product thinking for AI Engineers

**[Topic 1: Preparing for interviews](../README.md#topic-1-preparing-for-interviews)** · **Sub-topic 5 of 5** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [4: Talking about projects and behaviour](04_project_and_behavioural.md)

---

## Overview

An AI Engineer who only builds what's in the ticket is replaceable. One who asks "whom does this help, and how do we notice?" isn't. In this sub-topic, you learn to judge an idea for an AI function, to make it small, to measure its effect, and to say no with good reasons.

**After this sub-topic you can**

- find the problem behind a request for "AI"
- judge whether AI is the right means
- cut a first version that's finished in two weeks
- choose metrics and calculate the benefit
- plan for mistakes: what happens when the AI is wrong?

**Why an AI Engineer needs it:** most AI projects don't fail because of the technology, but because nobody uses the result. Companies ask about it in the manager round: "How would you find out whether this function is successful?"

## 1. The problem first

"We need a chatbot." That's a solution. Ask back until you're at the problem:

- **Who** has it? How many people, how often?
- **What do they do today**, step by step? Where do they lose time?
- **What does it cost**, in hours, mistakes, lost customers?
- **What would be different** if it worked?

Best: sit beside somebody for an hour and watch. People describe their work differently from how they do it.

## 2. Is AI the right thing?

```mermaid
flowchart TD
    A["Task"] --> B{"Clear rules?"}
    B -->|"yes"| C["Ordinary program"]
    B -->|"no"| D{"Is a mistake<br/>noticed and bearable?"}
    D -->|"no"| E["Person decides,<br/>AI prepares"]
    D -->|"yes"| F{"Can one say what<br/>a good result is?"}
    F -->|"no"| G["First define it<br/>with examples"]
    F -->|"yes"| H["AI function with evals"]
```

**How to read this diagram**

Somebody says "We need AI for this". Go through these questions from top to bottom before you build anything.

1. **Are there clear rules?** "Over 500 euros, the boss has to agree" needs no AI. A normal program is cheaper and always right.
2. **Is a mistake noticed, and is it bearable?** If a wrong answer causes great damage and nobody sees it, a person decides, and the AI only prepares.
3. **Can one say what a good result is?** If nobody in the room can describe it, you can't measure it either. Then collect examples first and define it.
4. **Only then:** build the AI function, with evals.

Three of the four ways don't lead to a finished AI function. If you go through this openly in an interview or in a meeting, you show more experience than with any list of technologies.

AI is good at language, ambiguity and variety. It's bad at exact calculation, at always doing the same thing, and with tasks where a mistake costs a lot and nobody notices it.

The best AI function is often **not a chat**. A button "suggest a reply", a field that's already filled in, a list sorted by importance: the user doesn't have to think about what to type.

## 3. Which idea first?

```python
IDEAS = {  # hours saved a month, probability that it works, weeks of work, damage by a mistake (1 to 3)
    "chatbot for everything":          (400, 0.3, 16, 2),
    "suggested replies in support":    (250, 0.8, 4, 1),
    "read invoices automatically":     (300, 0.7, 8, 2),
    "contracts checked without people": (150, 0.3, 12, 3),
    "summary before customer meetings": (90, 0.9, 2, 1)}

def value(hours, probability, weeks, damage): return hours * probability / weeks / damage

for name, v in sorted(IDEAS.items(), key=lambda kv: -value(*kv[1])):
    print(f"{value(*v):5.1f}  {name}")
```

```text
 50.0  suggested replies in support
 40.5  summary before customer meetings
 13.1  read invoices automatically
  3.8  chatbot for everything
  1.2  contracts checked without people
```

The numbers are estimates. The value lies in the conversation that they cause: "Why only 30%?" The small, dull idea wins surprisingly often. And it creates trust for the larger one.

## 4. Cut it small

The first version should answer a question: **do people use it?** Not: is it complete?

- One group of users instead of all.
- One type of case instead of twenty.
- The AI **suggests**, the person decides. This gives you corrections as data.
- By hand in the background, if necessary: before building a pipeline for weeks, create the summaries for five people by script for a week. Do they ask for them if they don't come on a Thursday?

That last question is the best test of all.

**From the wish to a specification.** Before anybody writes code, half a page is enough:

```text
Problem       Support employees need 14 minutes per case, 7 of them for searching (measured, 40 cases)
For whom      14 employees, first 4 of them
First version A panel with order, delivery, suitable rule with a source, draft. English only. No sending.
Not included  Refunds, chat with customers, telephone
Good means    Right rule among the first 3 in 90% of 100 test cases, visible within 2 seconds
Success       Under 10 minutes per case after 4 weeks, satisfaction unchanged
Stop if       Fewer than 2 of 4 still use it after 3 weeks
```

"Good means" becomes your eval dataset, "success" your measurement, and "not included" protects you from the 20 additional wishes in the second week.

## 5. Measure

| Level | Question | Example |
|---|---|---|
| Quality | Is the answer good? | Evals: 91% right |
| Use | Do they use it, again and again? | 60% of the team every week |
| Effect | Does it change what matters? | Processing time from 14 to 9 minutes |
| Counterweight | What mustn't get worse? | Customer satisfaction, complaints |

Without a counterweight, you're fooling yourself: replies can become quicker because they've become worse.

Beware of beautiful numbers without a meaning: "12,000 messages to the bot" can also mean that nobody gets their answer at the first attempt.

And calculate honestly:

```python
def monthly_benefit(cases, minutes_before, minutes_after, used_share, wage_hour, ai_cost_case, wrong_share, repair_minutes):
    saved = cases * used_share * (minutes_before - minutes_after)
    repair = cases * used_share * wrong_share * repair_minutes
    return round((saved - repair) / 60 * wage_hour), round(cases * used_share * ai_cost_case)

for name, used, wrong in (("as in the presentation", 1.0, 0.0), ("as measured", 0.55, 0.08), ("if one mistake costs 45 minutes", 0.55, 0.15)):
    benefit, cost = monthly_benefit(8_000, 14, 9, used, 15, 0.03, wrong, 20 if wrong < 0.1 else 45)
    print(f"{name:33} benefit {benefit:7,} dollars, AI costs {cost:4} dollars")
```

```text
as in the presentation            benefit  10,000 dollars, AI costs  240 dollars
as measured                       benefit   3,740 dollars, AI costs  132 dollars
if one mistake costs 45 minutes   benefit  -1,925 dollars, AI costs  132 dollars
```

The third row: with 15% mistakes that take a long time to repair, the function **does damage**. Quality isn't an end in itself, it decides whether there's any benefit at all.

## 6. Plan for the AI being wrong

It will be. So design the mistake:

- **Show uncertainty**: "I found two different statements" instead of choosing one.
- **Sources** to click on, so that checking takes 5 seconds.
- **Easy correction**: edit, undo, regenerate.
- **Way out**: to a person, without having to repeat everything.
- **Expectations**: say what it can and can't do. "Answers questions about leave and travel" is better than "Ask me anything".
- **Too much trust** is as dangerous as too little: if people wave through everything, the checking is only for show.

Classify by consequences: a wrong film suggestion doesn't matter, a wrong medicine does. In between lies the amount of effort for checks.

## 7. Saying no

"No" with a reason and an alternative is a service:

> "I'd advise against the bot that approves refunds by itself. In our test, 6% of the decisions were wrong, that would be 11,000 dollars a month. What works: the bot prepares the decision with reasons, and an employee confirms with one click. That saves 70% of the time, and we collect data. In three months, we'll look at whether small amounts can go through automatically."

Number, reason, alternative, next step.

## 8. Explaining to people without technical knowledge

- First the effect, then the way. Nobody asks about embeddings.
- Percentages as counts: "9 of 100 answers are wrong" instead of "91% accuracy".
- Show a **bad** example too. Otherwise the first mistake in operation will be a shock.
- Give ranges: "two to four weeks, depending on how clean the documents are".

## How an AI Engineer uses this

The head of support would like a chatbot, "like the competitors". You ask for two half days in support.

What you see: the 14 employees don't lose their time with answering. They lose it with **searching**: order status in one system, delivery in another, returns rules in a PDF. Seven minutes of the fourteen per case.

Your suggestion: not a chatbot, but a panel beside each case. It shows the order, delivery, the suitable rule with a source, and a draft. Three weeks, four people first.

- **Week 1 in use:** two of the four don't use it. You ask: the panel loads for 6 seconds. By then, they've opened the systems themselves. You load it as soon as the case is assigned.
- **Week 3:** all four use it. 14 minutes have become 8. The counterweight, satisfaction, is unchanged.
- **A side effect:** 31% of the cases are "where's my parcel?". That needs neither AI nor an employee, but a link in the confirmation e-mail. This saves more than your whole panel.

You present both. Some months later, you're asked **before** something has been decided. That's the difference between a developer who gets tickets and one who's in the room.

## Common mistakes

- Beginning with the technology.
- A chat where a button would do.
- Counting use and calling it success.
- Showing only good examples.
- Building everything before the first person has seen it.
- Saying "no" without an alternative.

## Interview questions with answers

**Question 1: How do you find out whether an AI function is successful?**

**Answer:** Before building, I define what should change for the user or the company, for example the processing time per case, and measure the value today. Then four levels: quality through evals, use, especially whether people come back, the effect, and a counterweight that mustn't get worse. If possible with an A/B test, otherwise before and after with a small group. In addition, I talk to people who **don't** use it. And I set a limit beforehand from which we stop.

**Why it matters:** The manager round. "Users like it" isn't enough, "91% in evals" isn't either.

**Real example:** Processing time from 14 to 8 minutes with the same satisfaction. The number of chat messages would have told us nothing.

**Follow-up:** Evals good, use low. What now? **Answer:** Then it isn't the quality of the answers, but speed, the place in the workflow, trust, or the problem isn't one. Watch five people.

---

**Question 2: The management wants a fully autonomous agent for refunds. What do you say?**

**Answer:** I ask about the aim: quicker decisions, fewer costs? Then I make the consequences of mistakes visible: with 5,000 cases a month and 6% wrong decisions, that's 300 a month, with an average amount of so and so. I suggest a way in stages: first the agent suggests and a person decides, and we measure the agreement. Then small, clear cases go through automatically, with limits, a sample and a protocol. Each stage is only extended if the numbers permit it. That way, they get the benefit early without the risk.

**Why it matters:** They check whether you can say no without blocking.

**Real example:** After three months, 45% ran automatically, all of them under 20 dollars and with a clear rule. Nobody asked about "fully autonomous" any more.

**Follow-up:** And if they insist? **Answer:** I write down the risks and the numbers, suggest the smallest version with a stop button, and then it's their decision, as long as it isn't illegal or dangerous.

### More questions, short answers

1. **When not AI?** With clear rules, exact calculation, or when nobody notices expensive mistakes.
2. **What's a counterweight metric?** A value that mustn't get worse while the target value improves.
3. **What's the best test for a prototype?** Do people complain when it's missing?
4. **How do you explain 91% accuracy?** "9 of 100 answers are wrong, and that's how you recognise them."

## Quick revision

- Problem, people, today's costs. Then the solution.
- Small, one group, suggestion instead of decision.
- Quality, use, effect, counterweight.
- Design the mistake: sources, correction, way out.
- No with a number, a reason, an alternative.

## Quick self-check

1. "We need AI for our leave applications." What do you ask first?
2. The bot has twice as many messages as last month. Good?
3. Name three ways to make a wrong AI answer less harmful.

<details>
<summary>Answers</summary>

1. What's going wrong today, for whom and how often? Presumably, a form with rules is enough.
2. Not known. Perhaps people have to ask twice. Look at solved cases.
3. Sources to check, easy correction or undo, handing over to a person, show uncertainty.

</details>

## Resources

- [Google: People + AI Guidebook](https://pair.withgoogle.com/guidebook/): designing AI products for people
- [Microsoft: guidelines for human-AI interaction](https://www.microsoft.com/en-us/haxtoolkit/ai-guidelines/): 18 rules with examples
- [The Mom Test](https://www.momtestbook.com/): asking questions so that people tell you the truth

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Preparing for interviews.

**Previous:** [4: Talking about projects and behaviour](04_project_and_behavioural.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2016_interview_preparation/topic_01_interview_topics/05_product_thinking.md)*
