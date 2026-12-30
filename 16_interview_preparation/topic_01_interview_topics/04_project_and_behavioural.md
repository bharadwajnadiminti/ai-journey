# 4: Talking about projects and behaviour

**[Topic 1: Preparing for interviews](../README.md#topic-1-preparing-for-interviews)** · **Sub-topic 4 of 5** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [3: Question bank: backend, data and cloud](03_backend_question_bank.md) · **Next:** [5: Product thinking for AI Engineers](05_product_thinking.md)

---

## Overview

"Tell me about a project you're proud of." That's where most offers are won or lost, because nobody else can tell your story. In this sub-topic, you learn to present a project so that it stands up to follow-up questions, and to answer questions about behaviour with real situations.

**After this sub-topic you can**

- present a project in 2 minutes and in 15
- answer "why?" for every decision
- tell stories in the STAR form
- choose the 6 to 8 stories that cover nearly all questions
- write a README and CV lines that say something

**Why an AI Engineer needs it:** knowledge can be read up on. Whether somebody finishes things, admits mistakes and works well with others, one only finds out from what they've done.

## 1. A project in two minutes

```text
1. Problem     Who had which problem?                                 15 s
2. Solution    What did you build, in one sentence, then the idea      30 s
3. Difficulty  What was hard, and what did you decide?                 45 s
4. Result      With numbers                                            20 s
5. Learned     What would you do differently today?                    10 s
```

An example:

> "Our support team searched for answers in 2,000 documents, and needed 7 minutes for each case. I built an assistant that searches them and suggests an answer with a source. The most difficult thing was that it often found the wrong document: I first built 150 test questions and saw that part numbers were the problem. With hybrid search and reranking, the hit rate rose from 71 to 89%. Today, 14 people use it every day, and the search takes under one minute. If I did it again, I'd build the test questions in the first week and not in the fourth."

What's **not** in it: a list of technologies. They come up when asked.

Say **"I"** for what you did, and "we" for what the team did. Interviewers listen for this. And only tell what's true: for a practice project, "I built it to learn X, used by nobody, tested with 100 questions" is a completely respectable statement.

## 2. The 15 minutes afterwards

Then come the questions. For each project, you should have an answer to these:

| Question | What they want to hear |
|---|---|
| Why this database / framework / model? | Alternatives and reasons, not "it's popular" |
| How did you measure quality? | Dataset, metric, number before and after |
| What was the hardest bug? | A trail: assumption, measurement, cause |
| What happens with 100 times the load? | Which part breaks first |
| What does a request cost? | A number |
| What if the model provides a wrong answer? | Sources, checks, people |
| What would you do differently? | Honest and specific |
| Which part is really yours? | Clear boundary |

Prepare the diagram so that you can draw it from memory in 2 minutes. Whoever has built something themselves can do that.

**The trap**: "Why did you take LangChain?" "Because everybody uses it." Better: "At the beginning, because of the ready-made connectors. Later, I replaced the chain with 60 lines of my own, because I couldn't see the prompt when debugging." This answer can't be made up.

## 3. STAR for questions about behaviour

"Tell me about a time when ..." wants a real situation:

- **S**ituation: context, two sentences.
- **T**ask: what was your responsibility?
- **A**ction: what did **you** do, step by step? 60% of the time.
- **R**esult: what came out, with a number? And what did you learn?

Weak: "I'm a team player and communicate a lot."

Strong:

> "**S** In my second month, the figures in a report that 40 people used were wrong. **T** I'd written the query. **A** I noticed it at 9 in the morning while comparing with the raw data. I wrote to the recipients immediately that the report was wrong and when a corrected one would come. Then I looked for the cause: a join that counted rows twice. I corrected it, had a colleague check it, and sent it out at 12. In the week after, I built a check that compares the sums with the source every morning. **R** Since then, it has caught two mistakes before anybody saw them. I learned that an early message costs less trust than a late one."

## 4. Your collection of stories

Six to eight stories cover nearly everything. Look for them in your real work, including the time before AI:

| Theme | Typical question |
|---|---|
| Difficult technical problem | "The hardest bug?" |
| Mistake of your own | "When did you fail?" |
| Disagreement | "When did you disagree with your boss or a colleague?" |
| Unclear task | "How do you deal with vague requirements?" |
| Learned something quickly | "Something new under time pressure?" |
| Took responsibility without being asked | "When did you do more than expected?" |
| Deadline in danger | "When was something late?" |
| Helped somebody | "How do you explain technical matters to others?" |

One story often fits several themes. A little helper shows the gaps:

```python
STORIES = {"report with wrong figures": {"mistake", "responsibility"},
           "search with part numbers": {"difficult problem", "learned quickly"},
           "dashboard nobody needed": {"disagreement", "unclear task"}}
THEMES = {"difficult problem", "mistake", "disagreement", "unclear task", "learned quickly", "responsibility", "deadline", "helped somebody"}

covered = set().union(*STORIES.values())
print("missing:", sorted(THEMES - covered))
print("only one story:", sorted(t for t in covered if sum(t in s for s in STORIES.values()) == 1)[:3], "...")
```

```text
missing: ['deadline', 'helped somebody']
only one story: ['difficult problem', 'disagreement', 'learned quickly'] ...
```

Write each one down in key words, not as a text. Texts learned by heart sound like it.

## 5. The difficult questions

- **"Tell me about a mistake."** A real one, with consequences, that you noticed or admitted yourself, and what you changed. Not: "I work too much."
- **"Why do you want to leave?"** Talk about what you're looking for, not about what's bad. "I'd like to work on systems with more users" instead of "my boss ...".
- **"You have little experience with X."** Agree, show how quickly you learned something comparable, and name a first step.
- **"A conflict with a colleague?"** About the matter, not the person. What did you do to understand the other side? What was the result?
- **"Where do you want to be in five years?"** A direction, not a job title: "I'd like to be the person who's asked when an AI system has to be reliable."

## 6. Showing projects: README and code

An interviewer looks at your repository for 3 minutes. In this order: README, structure, one file, tests, commits.

The README of a project:

```text
1. One sentence: what does it do, and for whom?
2. A picture or a short recording.
3. Results: the table with evals. That's what's missing in 95% of all projects.
4. Diagram and the most important decisions with reasons.
5. Start with one command.
6. Known limits.
```

Two finished, evaluated, deployed projects beat ten started ones. "Finished" means: somebody else can start it, there are tests, and there's a number about quality.

For the lines in the CV: **verb, what, how, effect.**

| Weak | Strong |
|---|---|
| "Worked on RAG with LangChain" | "Built a search over 2,000 documents with hybrid retrieval, raised recall@5 from 71 to 89%, used by 14 employees daily" |
| "Responsible for reports" | "Automated 12 weekly reports with SQL and Python, saving 6 hours a week" |
| "Knowledge of agents, LLMs, vector DBs" | Leave it out, or show it in a project |

Every number needs an answer to "how did you measure that?".

## 7. Asking about pay

Prepare for it, or somebody else will decide it:

- Know the usual range for the role, place and experience, from several sources.
- Let them name a range first, if possible: "Which range is planned for the position?"
- Distinguish between fixed, variable, shares and one-off payments.
- After an offer, thank them, ask for time to think, and ask **one** time in a friendly way with a reason. An offer is practically never withdrawn because of a polite question.
- Never invent another offer.

## How an AI Engineer uses this

Practice with a friend, who only asks "why?" for 20 minutes.

"I used pgvector." Why? "Because it was easy." Why not a real vector database? Silence.

That evening, they write down the real reasons: 60,000 chunks, PostgreSQL was already there, rights in the same query, measured at 12 ms. And the limit: "from several million on, or if I needed the built-in hybrid search, I'd take another look."

In the real interview, exactly this question comes. The answer takes 40 seconds, with a number. The interviewer smiles: "We came to the same decision." From then on, it's a conversation among colleagues.

It wasn't luck. There were eleven such "why?" questions about the project, and they'd found the weak answers **beforehand**.

## Common mistakes

- Listing technologies instead of problem and result.
- "We" for everything, so that nobody knows what you did.
- Exaggerated numbers that don't stand up to one follow-up question.
- Speaking badly about earlier colleagues.
- Stories of four minutes without a result.
- Ten half-finished projects on GitHub.

## Interview questions with answers

**Question 1: Tell me about a project where something went wrong.**

**Answer:** (Structure for your own story.) What was planned, what went wrong and what effect it had, in two sentences. My part in it, openly. What I did immediately, above all whom I told. How I found the cause. What I've changed permanently since, and proof that it works. For example: an import job had deleted 400 documents, because a source had been unreachable. Search from the backup within 35 minutes, message to the users, then a protection that stops with more than 5% deletions. It has triggered twice since.

**Why it matters:** They're looking for honesty and learning. Somebody without mistakes has either done little or isn't telling the truth.

**Real example:** The strongest part of such answers is nearly always the last sentence: the protection that has worked since.

**Follow-up:** What would you have needed to notice it earlier? **Answer:** An alarm on the number of documents. That's what I built next.

---

**Question 2: You and a colleague disagree about an approach. What do you do?**

**Answer:** First, I try to describe the other view so well that they say "exactly". Often, it's then clear that we're assuming different aims. Then I look for something that can be measured: a small test with real data usually takes less time than the discussion. If that isn't possible, we look at which decision is easier to undo, and take that one. If somebody else decides, I support it, even if I'd have done it differently. Then a real example of my own.

**Why it matters:** They check whether you'd be pleasant to argue with.

**Real example:** We argued about the chunk size for two days. The test with 80 questions took two hours. Both of us had been wrong.

**Follow-up:** And if you're convinced that the decision does harm? **Answer:** I say so clearly, once, in writing with reasons and a suggestion. With safety or law, I don't let it rest.

### More questions, short answers

1. **How long is a STAR answer?** Around two minutes, most of it about what you did.
2. **May you talk about practice projects?** Yes, openly as such, with measurement and reasons.
3. **What's the first thing to look at in your repository?** The README with results.
4. **"Do you have any questions?"** Always yes: about evaluation, everyday work, what's difficult at the moment.

## Quick revision

- Problem, solution, difficulty, result, learned.
- For each decision: alternatives and a number.
- STAR, with 60% on the action.
- Six to eight true stories, in key words.
- CV: verb, what, how, effect.

## Quick self-check

1. Tell your last project in two minutes, aloud, with a clock. Was there a number in it?
2. Which of your themes from the table has no story yet?
3. Improve: "Worked with SQL and Power BI."

<details>
<summary>Answers</summary>

1. If not: what could you measure or count now, afterwards?
2. Think about work, studies and private life. One is enough.
3. For example: "Built 9 dashboards with SQL and Power BI for 60 users and shortened the monthly closing by one day." Only with your real numbers.

</details>

## Resources

- [Tech Interview Handbook: behavioural interviews](https://www.techinterviewhandbook.org/behavioral-interview/): questions and structure
- [Make a README](https://www.makeareadme.com/): what belongs in it
- [levels.fyi](https://www.levels.fyi/): pay by company, role and place

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Preparing for interviews.

**Previous:** [3: Question bank: backend, data and cloud](03_backend_question_bank.md) · **Next:** [5: Product thinking for AI Engineers](05_product_thinking.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2016_interview_preparation/topic_01_interview_topics/04_project_and_behavioural.md)*
