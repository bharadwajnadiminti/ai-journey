# 1: How AI Engineer interviews work

**[Topic 1: Preparing for interviews](../README.md#topic-1-preparing-for-interviews)** · **Sub-topic 1 of 5** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [Design: a multi-tenant AI product (System design)](../../15_system_design/topic_02_ai_system_design/11_design_multi_tenant_ai_saas.md) · **Next:** [2: Question bank: LLMs, RAG, agents and evals](02_ai_question_bank.md)

---

## Overview

An interview isn't an exam in which you have to know everything. It's a conversation in which somebody tries to find out in a short time what working with you would be like. In this sub-topic, you learn which rounds there are for AI Engineers, what's being judged in each one, and how to prepare without learning everything by heart.

**After this sub-topic you can**

- name the usual rounds and what counts in them
- classify a job advertisement: what do they really need?
- solve a coding task aloud, step by step
- structure an answer to a knowledge question in 90 seconds
- plan your practice by weaknesses and not by feeling

**Why an AI Engineer needs it:** many good people fail not because of their knowledge, but because they're silent for ten minutes while coding, or answer "it depends" and then nothing more. Both can be practised.

## 1. The rounds

| Round | Length | What's being judged | Where to prepare |
|---|---|---|---|
| First conversation | 20 to 30 min | Does the background fit, can you explain it clearly? | [4: Talking about projects and behaviour](04_project_and_behavioural.md) |
| Coding | 45 to 60 min | Solve problems, clean code, think aloud | [Data structures and algorithms](../../17_dsa/README.md), [Python basics](../../01_python_basics/README.md) |
| AI knowledge | 45 to 60 min | LLMs, RAG, agents, evals: understood or only used? | [2: Question bank: LLMs, RAG, agents and evals](02_ai_question_bank.md) |
| Practical task | 60 to 90 min or at home | Build a small RAG system or agent | Your projects |
| Backend | 45 min | APIs, databases, async, security | [3: Question bank: backend, data and cloud](03_backend_question_bank.md) |
| System design | 45 to 60 min | Requirements, trade-offs, numbers | [System design](../../15_system_design/README.md) |
| Project deep dive | 45 min | Was it really you? Why did you do it like that? | [4: Talking about projects and behaviour](04_project_and_behavioural.md) |
| Manager, values | 30 to 45 min | Cooperation, conflicts, motivation, product | [5: Product thinking for AI Engineers](05_product_thinking.md) |

Three to six of these are usual. Ask the recruiter in the first conversation: "Which rounds are there, and what's the focus of each one?" They'll nearly always tell you.

```mermaid
flowchart LR
    A["First<br/>conversation"] --> B["Coding"] --> C["AI knowledge or<br/>practical task"] --> D["System design"] --> E["Project and<br/>manager"] --> F["Offer"]
```

**How to read this diagram**

This is the usual course of an application, from left to right. Not every company has all of the rounds, and the order can be different.

1. **First conversation:** somebody from HR. It's about your background, your expectations and whether it fits.
2. **Coding:** a task in Python, live or at home.
3. **AI knowledge or a practical task:** questions about RAG, evals and agents, or you build something small.
4. **System design:** "How would you build a chatbot for 10,000 employees?"
5. **Project and manager:** you talk about your own work. Here it's about how you decide and how you work with others.
6. **The offer.**

Each round tests something different, so prepare for each one separately. Ask at the end of each conversation what comes next and what it's about. That's normal, and it helps you to prepare.

## 2. Different companies, different focuses

- **Product companies**: strong emphasis on coding and system design, often in a fixed procedure with a scoring sheet.
- **AI startups**: a practical task that resembles the daily work. "Here's a dataset, build a search in 90 minutes, any AI tool permitted."
- **Development centres of large corporations**: a mixture, plus questions about cloud, security and processes.
- **Service companies**: broad knowledge questions about tools and frameworks, plus the client's project.

And the same job title means three different jobs. Read the advertisement for verbs:

| Verbs | Job |
|---|---|
| "integrate, build, ship, API, agents, RAG" | AI Engineer: this curriculum |
| "train, optimise, PyTorch, distributed" | ML Engineer or research |
| "pipelines, deployment, Kubernetes, monitoring" | Platform or MLOps |

If "RAG" and "distributed training from scratch" are in the same advertisement, ask in the first conversation what the person will do on an ordinary Tuesday.

## 3. Coding: the procedure

What's judged is the way, not only the solution. The procedure that always works:

1. **Repeat the task** in your own words, and ask: sizes, duplicates, empty input, negative numbers?
2. **An example** by hand.
3. **Name the simple solution**, with its complexity. "With two loops, it would be O(n^2)."
4. **Improve it**: what's being calculated repeatedly? Which data structure would answer it at once?
5. **Ask for agreement**: "I'd do it with a dictionary, O(n). Shall I write it down?"
6. **Write**, and say what you're doing in the meantime.
7. **Test** by hand with the example and an edge case, **before** you say "finished".
8. **Name the complexity** of the final version.

How that sounds with a typical task for AI Engineers, "find the first chunk that contains all the words of the question":

```python
def first_match(chunks: list[str], question: str) -> int:
    """Index of the first chunk that contains all words of the question, otherwise -1."""
    wanted = set(question.lower().split())
    if not wanted:
        return -1                                   # asked beforehand: an empty question finds nothing
    for i, chunk in enumerate(chunks):
        if wanted <= set(chunk.lower().split()):    # subset: all the words are contained
            return i
    return -1

chunks = ["Travel costs are paid monthly", "Leave for parents is 30 days", "The leave policy"]
print(first_match(chunks, "leave days"), first_match(chunks, "salary"), first_match(chunks, ""), first_match([], "leave"))
```

```text
1 -1 -1 -1
```

What the interviewer writes down: asked about the empty question, sets instead of nested loops, sensible names, tested edge cases, O(total number of words).

**If you're stuck**: say what you're thinking about. "I'm looking for a way to avoid the second loop. Sorted, I could use two pointers." Then a hint often comes, and taking one is no failure. Silence is.

```mermaid
flowchart LR
    A["repeat the task,<br/>ask"] --> B["example<br/>by hand"] --> C["simple solution<br/>+ complexity"] --> D["improve it"] --> E["shall I<br/>write it?"] --> F["write<br/>and talk"] --> G["test,<br/>edge case"] --> H["name the<br/>complexity"]
```

**How to read this diagram**

Eight small steps for a coding task. Three of them come before you write the first line.

1. **Repeat the task and ask:** "Can the list be empty?"
2. **Go through an example by hand.**
3. **Say the simple solution and how fast it is.**
4. **Improve it,** if there's something to improve.
5. **Ask: "Shall I write it?"** This sounds trivial, but the interviewer can now still steer you. Perhaps the simple version is enough for them.
6. **Write and talk** at the same time.
7. **Test it,** also with an edge case. Find your own mistake before somebody else does.
8. **Name the complexity** once more at the end.

If you get stuck, say what you're thinking about at the moment. Silence is the only thing that nobody can judge.

## 4. Knowledge questions: 90 seconds

A good answer has four parts:

```text
1. One sentence that answers the question.
2. How it works, in two or three sentences.
3. A trade-off or a limit.
4. An example from your own work.
```

"What's hybrid search?" As an example:

> "Hybrid search combines vector search and word search, and merges the two lists. *(1)* The vectors find the same meaning with different words, the word search finds exact terms such as error codes or product names. The lists are mostly combined by rank, with reciprocal rank fusion. *(2)* It costs a second index and a little latency, but it's nearly always worthwhile, because users like to search for names. *(3)* In my project, recall rose from 71 to 88% with it, above all for questions with part numbers. *(4)*"

And then **stop**. Whoever carries on for four minutes takes away the interviewer's opportunity to ask.

If you don't know something: "I haven't used that yet. From the name, I'd suppose ... Is that right?" Never bluff. The next question uncovers it, and from then on, everything you say is doubted.

## 5. The practical task

"Build a question-answering system over these 50 documents in 90 minutes." What distinguishes good submissions:

- **First something that runs** (30 minutes), then improve.
- **A small evaluation**: 10 questions with expected answers. Hardly anybody does it, and it impresses everybody.
- **Decisions written down**: "Chunk size 400 because the paragraphs are around this length. With more time, I'd test it."
- **Known weaknesses named**.
- Errors handled, key not in the code, a README with a command to start.

With AI tools permitted: use them, but be able to explain **every line**. The follow-up round is usually "why is that there?".

## 6. Preparing with a plan

Feeling is a bad guide: one likes practising what one can already do. So keep a list with an honest score, and practise the weakest thing with the greatest weight:

```python
from datetime import date

AREAS = {  # score 1 to 5, how much it counts, last practised
    "coding": (2, 3, date(2026, 12, 20)), "rag": (4, 3, date(2026, 12, 26)), "agents": (3, 2, date(2026, 12, 10)),
    "system design": (2, 3, date(2026, 12, 1)), "sql": (5, 1, date(2026, 11, 15)), "projects": (3, 3, date(2026, 12, 22))}

def priority(score, weight, last, today=date(2026, 12, 28)):
    return (5 - score) * weight + (today - last).days / 10

for name, values in sorted(AREAS.items(), key=lambda kv: -priority(*kv[1])):
    print(f"{name:14} {priority(*values):5.1f}")
```

```text
system design   11.7
coding           9.8
projects         6.6
agents           5.8
sql              4.3
rag              3.2
```

What demonstrably works:

- **Aloud**, and with a clock. Knowing something and saying it are two abilities.
- **Repeat at intervals**: after 1 day, 3 days, 2 weeks.
- **Mock interviews** with a real person, from early on. The first three are terrible, and that's their purpose.
- **A mistakes notebook**: after every round, note down each question that you couldn't answer well, with the answer that you'd give today.

## 7. On the day

- Test sound, camera, screen sharing beforehand. A glass of water, paper, pen.
- Look at the company: what do they build, what's difficult about it? Prepare **three questions of your own**, for example "How do you evaluate your AI functions?", "What does the first month look like?", "What was the last thing that went wrong in production?". The answers tell you whether you want to work there.
- Nervous? Say so. "I'm a little nervous, I'll take a moment to think." Everybody understands that.
- Afterwards, ask for feedback. A refusal with a reason is worth more than one without.

## How an AI Engineer uses this

Somebody applies for an AI Engineer job. The advertisement lists 18 technologies. They sort them: what's in the first three lines, what's mentioned twice? "RAG, evaluation, Python, AWS". The rest is a wish list.

In the first conversation, they ask about the rounds: coding (medium difficulty), a practical task with their own laptop, system design, team conversation.

They plan backwards. The practical task counts most and is nearest to the work. So they prepare a template: FastAPI, retrieval, a small evaluation, a README. Not to submit it, but in order not to lose 30 minutes on the setup.

In the practical task, the retrieval finds wrong chunks for 3 of 10 questions. Instead of hiding it, they show the table: "These three fail, because the answer is spread over two chunks. My next step would be overlap, or a larger section around the hit." The conversation is about this for the remaining 20 minutes. That's exactly the conversation that the team has every day.

## Common mistakes

- Coding in silence.
- Beginning to write immediately, without asking.
- Learning answers by heart: one follow-up question, and it's over.
- Only solving coding tasks and never explaining anything aloud.
- Naming technologies in the CV that one can't explain.
- Having no questions of one's own.

## Interview questions with answers

**Question 1: Tell me about yourself.**

**Answer:** Two minutes, three parts: what I do now, how I got there, why I'm here. For example: "I'm an AI Engineer and build an assistant that answers questions from our internal documents. Before that, I worked as a data analyst, that's where I learned to define what 'good' means before building something. That helps me every day with evaluating LLM applications. Your position interests me because you use agents in real processes, and that's what I'd like to go deeper into." Then stop.

**Why it matters:** It's the first question nearly every time, and it steers the conversation. What you mention, they'll ask about. So mention what you'd like to talk about.

**Real example:** Whoever begins with "I was born in ..." has used up the two minutes before the interesting part comes.

**Follow-up:** You come from data analysis. What do you lack? **Answer:** Honest and with a plan: "I had to catch up on software engineering, above all tests and deployment. My last project has both. What I haven't done yet is operating something for very many users."

---

**Question 2: Where do you see your greatest weakness in technical terms?**

**Answer:** Something real, not a disguised strength, plus what I'm doing about it, plus proof. "I'm not yet quick with algorithms on graphs. I practise three times a week, and by now I solve medium tasks in 30 minutes, but not always at the first attempt."

**Why it matters:** They're checking self-assessment. "I'm too much of a perfectionist" is a wasted answer.

**Real example:** An honest gap with a plan has cost hardly anybody an offer. A bluff that was discovered has.

**Follow-up:** How do you learn something new? **Answer:** With a small project, tests, and by explaining it to somebody. Then name a concrete example from the last month.

### More questions, short answers

1. **What do you do if you can't solve the coding task?** Say the simple solution, write it down, and explain where you'd improve it.
2. **How long should an answer be?** 60 to 120 seconds, then wait.
3. **What do you ask at the end?** How they evaluate, what the first month looks like, what last went wrong.
4. **May you use AI?** Ask beforehand. If yes, explain every line.

## Quick revision

- Ask about the rounds, prepare for each one separately.
- Coding: ask, example, simple, better, write, test, complexity.
- Answer: sentence, how, trade-off, own example. Then stop.
- Practical task: running first, then a small evaluation.
- Practise the weakest thing, aloud, with a clock.

## Quick self-check

1. You're asked something that you don't know. What do you say?
2. After 5 minutes, you have a slow solution. Do you write it down?
3. Name the four parts of a good answer to a knowledge question.

<details>
<summary>Answers</summary>

1. That you haven't used it yet, what you'd suppose, and why.
2. Name it with its complexity, briefly look for a better one, and if none comes to mind, write it down. Running and slow beats nothing.
3. Direct answer, how it works, trade-off, own example.

</details>

## Resources

- [Tech Interview Handbook](https://www.techinterviewhandbook.org/): free, from the CV to negotiation
- [Hello Interview](https://www.hellointerview.com/): system design and behaviour, very close to reality
- [Pramp](https://www.pramp.com/): practise with other people

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Preparing for interviews.

**Previous:** [Design: a multi-tenant AI product (System design)](../../15_system_design/topic_02_ai_system_design/11_design_multi_tenant_ai_saas.md) · **Next:** [2: Question bank: LLMs, RAG, agents and evals](02_ai_question_bank.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2016_interview_preparation/topic_01_interview_topics/01_ai_engineer_interviews.md)*
