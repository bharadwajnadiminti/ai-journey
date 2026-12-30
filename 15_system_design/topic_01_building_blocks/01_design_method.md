# 1: A method for design questions

**[Topic 1: Building blocks](../README.md#topic-1-building-blocks)** · **Sub-topic 1 of 11** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [The LLMOps lifecycle (Fine-tuning and LLMOps)](../../14_fine_tuning_and_llmops/topic_02_llmops/07_llmops_lifecycle.md) · **Next:** [2: Scaling and load balancing](02_scaling_and_load_balancing.md)

---

## Overview

"Design a chatbot for 10 million users." Silence. Where do you begin? System design has no single right answer, but there's a method that always works: clarify, estimate, sketch, go deeper, look for weak points. In this sub-topic, you learn the seven steps with a continuous example, plus the numbers that you should know by heart.

**After this sub-topic you can**

- ask the right questions before you draw anything
- estimate requests, storage and costs in your head
- derive an interface and a data model
- draw a diagram and explain it aloud
- find weak points yourself before somebody else does

**Why an AI Engineer needs it:** at every new feature, you design a small system. And in interviews for product companies, one whole round is about nothing else. They aren't testing whether you know the solution, but how you think.

## 1. The seven steps

```mermaid
flowchart LR
    A["1 Clarify<br/>5 min"] --> B["2 Estimate<br/>3 min"] --> C["3 Interface<br/>3 min"] --> D["4 Data<br/>4 min"] --> E["5 Diagram<br/>7 min"] --> F["6 Go deeper<br/>13 min"] --> G["7 Weak points<br/>5 min"]
```

**How to read this diagram**

The seven steps with their times, from left to right.

1. **Clarify, 5 minutes:** who uses it, how many, and what isn't included?
2. **Estimate, 3 minutes:** requests per second, tokens, cost. Rough numbers are enough.
3. **Interface, 3 minutes:** which calls are there?
4. **Data, 4 minutes:** what's stored, and which queries are frequent?
5. **Diagram, 7 minutes:** boxes and arrows.
6. **Go deeper, 13 minutes:** one or two difficult places in detail. This is where you show what you can do.
7. **Weak points, 5 minutes:** what fails first, and what then?

Look at the largest number. Many people draw boxes for 25 minutes and have no time left for step 6.

The times are for an interview of 40 minutes. At work, it's days instead of minutes, but the order is the same.

Our example: **a service that summarises uploaded PDF contracts.**

## 2. Step 1: clarify

There are two kinds of requirements:

**Functional:** what should it do?

- Who uses it? Employees or customers?
- What goes in, what comes out? Up to how many pages?
- Does the answer have to come immediately, or may it take minutes?
- What **doesn't** belong to it? Write it down too.

**Non-functional:** how well should it do it?

- How many users, how many documents per day, how unevenly distributed?
- How quick? As a percentile: "95% in under 60 seconds".
- What happens if it fails for one hour?
- How sensitive are the data? Where may they be stored?
- For AI: how is quality measured, and what does a mistake cost?

For our example, we agree on: 2,000 employees, 20,000 contracts a month, up to 200 pages, result within 5 minutes, sources with page numbers, data must stay in the EU, no chat (for now).

Say your assumptions aloud: "I assume that we're building on AWS. Is that all right?" A wrong assumption that's been said aloud can be corrected. A silent one costs you the round.

## 3. Step 2: estimate

It's not about exactness, but about the order of magnitude. Is it 1 request per second or 10,000? These are two different systems.

```python
def estimate(per_month, pages, peak_factor=10, workdays=22, hours=8):
    average = per_month / (workdays * hours * 3600)
    tokens = pages * 700                                   # one page has around 700 tokens
    return {"per second, average": round(average, 3), "per second, peak": round(average * peak_factor, 2),
            "tokens per document": tokens, "tokens per month (billions)": round(per_month * tokens / 1e9, 2),
            "PDF storage per year (GB)": round(per_month * 12 * pages * 0.1 / 1000)}      # 100 KB per page

for name, value in estimate(20_000, 40).items():
    print(f"{name:29} {value:>8}")

tokens_in, tokens_out = 20_000 * 40 * 700, 20_000 * 1_000
for model, a, b in (("small", 0.10, 0.50), ("medium", 2, 10), ("large", 4, 20)):
    print(f"{model:7} {(tokens_in * a + tokens_out * b) / 1e6:8,.0f} dollars per month")
```

```text
per second, average              0.032
per second, peak                  0.32
tokens per document              28000
tokens per month (billions)       0.56
PDF storage per year (GB)          960
small         66 dollars per month
medium     1,320 dollars per month
large      2,640 dollars per month
```

What do we learn? The load is **tiny**: one server is enough, no Kafka, no sharding. The interesting things are elsewhere: long processing, costs of the model, quality. This realisation is worth more than any diagram.

**Numbers to know:**

| | |
|---|---|
| One day | 86,400 seconds, so roughly 100,000 |
| 1 million a day | 12 per second |
| One simple FastAPI process | hundreds to a few thousand simple requests per second |
| PostgreSQL on an ordinary server | thousands of simple queries per second, several hundred GB without problems |
| Redis | 100,000 operations per second |
| One token | around 4 characters or 0.75 words |
| One embedding with 1,024 numbers | 4 KB |

**Latencies:**

| | |
|---|---|
| Memory | 0.0001 ms |
| Redis in the same network | 0.5 ms |
| Database query with an index | 1 to 5 ms |
| Within a region | 1 ms |
| India to the USA and back | 200 ms |
| Embedding of a question | 20 to 100 ms |
| Vector search | 10 to 50 ms |
| First token of an LLM | 300 to 2,000 ms |
| 500 tokens of answer | 5 to 15 seconds |

With an AI product, the model determines nearly all the time. Whoever optimises the database from 5 to 3 milliseconds is working in the wrong place.

## 4. Step 3: interface

Before you draw boxes: what does the user see? A few lines are enough:

```text
POST /documents              -> 202 {"id": "d1", "status": "processing"}     upload address or file
GET  /documents/d1           -> {"status": "done", "summary": {...}}
GET  /documents/d1/events    -> progress as a stream
POST /documents/d1/feedback  {"useful": false, "reason": "wrong date"}
```

`202` instead of `200` already contains the most important decision: it's worked on in the background ([Background jobs and queues](../../05_fastapi/topic_03_ai_api_patterns/09_background_jobs_and_queues.md)). Don't forget feedback in AI systems. You need it later for evals.

## 5. Step 4: data

What do we store, how is it queried, where?

```text
documents(id, tenant_id, owner_id, file_key, sha256, pages, status, created_at)
summaries(id, document_id, release_id, content jsonb, input_tokens, output_tokens, cost, created_at)
feedback(summary_id, user_id, useful, reason)
files                -> object storage (S3), encrypted, in the EU
```

Always ask: **which queries are frequent?** "The latest documents of one user" needs an index on `(owner_id, created_at)`. `sha256` prevents the same contract from being calculated twice. `release_id` says with which prompt and model it was made ([The LLMOps lifecycle](../../14_fine_tuning_and_llmops/topic_02_llmops/07_llmops_lifecycle.md)).

## 6. Step 5: the diagram

First the simplest system that works:

```mermaid
flowchart LR
    U["Browser"] --> A["API<br/>FastAPI"]
    A --> P[("PostgreSQL")]
    U -->|"upload directly"| S[("S3")]
    A --> Q["Queue"]
    Q --> W["Worker"]
    W --> S
    W --> L["LLM"]
    W --> P
```

**How to read this diagram**

This is the diagram for the example, summarising documents. First look for the user, then follow the arrows.

1. **The browser talks to the API.** That's where small things go, such as "give me the status".
2. **The large file goes directly to S3** and not through the API. That's the arrow with the text.
3. **The API puts a job into the queue.**
4. **The worker** takes it, fetches the file from S3, calls the LLM, and writes the result into PostgreSQL.

Then **walk through one request**: "The user asks for an upload address, uploads directly to S3 so that the API isn't burdened. The API creates a row and puts a message into the queue. A worker fetches the file, extracts the text, calls the model, checks the page numbers and saves. The browser asks for the status."

If you can't tell this for each arrow, it doesn't belong into the picture.

## 7. Step 6: go deeper

You can't deepen everything. Choose the two or three most interesting points, or ask: "I find the long documents and the checking of the sources the most interesting. Or would you like to see something else?"

For our example:

- **200 pages**: 140,000 tokens fit into the context, but cost, and details get lost. Options: everything at once, or per chapter and then together. I'd measure both with 50 contracts.
- **Sources**: the model has to give a page and a quote for each statement. Program code checks whether the quote is on the page.
- **Costs**: small model for extracting, medium one for summarising, batches at half the price if 5 minutes may become hours.

Always name **two possibilities with their disadvantages**, and then decide. "I take PostgreSQL, because we have relations and little load. If we had 100 times as much, I'd think about it again" is a complete sentence.

## 8. Step 7: weak points

Go through the diagram and ask at each box: what if it's missing, slow or full?

```python
CHAIN = {"load balancer": 0.9999, "API": 0.999, "database": 0.9995, "queue": 0.9999, "LLM provider": 0.995}

def together(parts):
    total = 1.0
    for share in parts: total *= share
    return total

def minutes_down(availability): return round((1 - availability) * 30 * 24 * 60)

everything = together(CHAIN.values())
print(f"everything in a row: {everything:.2%}, {minutes_down(everything)} minutes a month")
two_providers = 1 - (1 - 0.995) ** 2
better = together([v for k, v in CHAIN.items() if k != "LLM provider"] + [two_providers])
print(f"with a second provider: {better:.2%}, {minutes_down(better)} minutes a month")
```

```text
everything in a row: 99.33%, 289 minutes a month
with a second provider: 99.83%, 74 minutes a month
```

The weakest link determines everything. Here, it's the model provider, not your own server.

A list for the end: failure of a part, ten times the load, wrong answers, attacks ([Prompt injection and AI risks](../../10_auth_and_ai_security/topic_03_api_and_ai_security/11_prompt_injection.md)), costs that get out of control, deletion of data, monitoring, rollout.

## 9. What a good answer looks like

- **Begin simply** and only extend it when a number demands it.
- **Think aloud.** Silence for two minutes looks like not knowing.
- **Numbers instead of adjectives**: not "a lot of traffic", but "20 per second".
- **Name disadvantages** of your own choice.
- **React**: if they ask "are you sure?", it's often a hint. Consider it again.
- For AI systems, always: evaluation, costs per request, wrong answers, a human in the process.

## How an AI Engineer uses this

Your team leader: "The sales department wants AI that searches all e-mails. How long does it take?"

You don't answer with weeks, but with the seven steps, on one page:

1. **Clarify** (30 minutes with sales): it's about "what did we promise the customer?". Not all e-mails, but those with customers. 80 people. An answer in 5 seconds.
2. **Estimate:** 1.2 million e-mails, 600 million tokens, embeddings for once 12 dollars, 5 GB of vectors. 400 questions a day.
3. **Interface, data:** one question, optionally a customer. Rights: each person only sees their own and those of their team.
4. **Diagram:** PostgreSQL with pgvector is enough.
5. **Weak point:** rights and data protection, not the technology.

The result: "Two weeks for a trial with ten people. Before that, we need a yes from the data protection officer, because it's about e-mails from people." The conversation is now about the right question.

The page stays in the repository as a **design document**. After half a year, it answers the question of why you didn't take a special vector database.

## Common mistakes

- Starting to draw immediately.
- Google-scale for 200 users.
- Buzzwords (Kafka, Kubernetes) without a reason from the numbers.
- Only the good case.
- Not mentioning evaluation and costs in AI systems.
- Holding on to the first idea when the interviewer gives a hint.

## Interview questions with answers

**Question 1: How do you proceed with a system design task?**

**Answer:** I first clarify what it should do and what it needn't do, who uses it, and how quick, reliable and secure it has to be. Then I estimate requests, data and costs, because the order of magnitude decides the architecture. After that I define the interface and the data model, draw the simplest version that fulfils the requirements, and go through one request. Then I go deeper into the two or three difficult points, with alternatives and their disadvantages. At the end, I look for weak points: failures, ten times the load, abuse, monitoring. For AI, I also plan evaluation and what happens with wrong answers.

**Why it matters:** Some ask for the method directly. It shows that you're not just reproducing a diagram learned by heart.

**Real example:** The estimate of 0.3 requests per second at the peak saved us a whole streaming platform.

**Follow-up:** What if you don't know an area at all? **Answer:** I say so, derive what's possible from the basics, and name what I'd look up or try out.

---

**Question 2: Estimate: how much does it cost to store and search the embeddings of 10 million documents?**

**Answer:** Let's say 5 chunks per document, so 50 million vectors. With 1,024 numbers of 4 bytes, that's 4 KB each, so 200 GB, with the index around 300 GB. That no longer fits comfortably into the memory of one small server. With 8 bits per number, it's a quarter, 50 GB, and that fits. The one-time calculation: 50 million x 500 tokens = 25 billion tokens. At 2 cents per million, that's 500 dollars. So calculating is cheap, holding it in memory permanently is what costs.

**Why it matters:** They'd like to see that you calculate step by step, with round numbers.

**Real example:** Through 8-bit vectors with a second exact ordering, we came from a server with 384 GB to one with 64 GB.

**Follow-up:** Which assumption is the most uncertain? **Answer:** Chunks per document. I'd measure it with 1,000 real documents.

### More questions, short answers

1. **1 million requests a day: how many per second?** Around 12 on average, with a peak of perhaps 50 to 100.
2. **Functional or non-functional: "answers in 2 seconds"?** Non-functional.
3. **What's a bottleneck?** The part that's full first and thereby limits everything.
4. **Why the simplest design first?** Because each additional part has to be operated, paid for and repaired.

## Quick revision

```text
clarify -> estimate -> interface -> data -> diagram -> go deeper -> weak points
```

- A day = 100,000 seconds. 4 characters = 1 token.
- State assumptions aloud, numbers instead of adjectives.
- Two possibilities with disadvantages, then decide.
- AI: quality, costs, wrong answers, people.

## Quick self-check

1. 5 million messages a day, the peak is 5 times the average. How many per second?
2. The interviewer asks "design Instagram". What's your first sentence?
3. Three services in a row, each with 99.9%. What's the availability together?

<details>
<summary>Answers</summary>

1. 5,000,000 / 86,400 = 58 on average, so around 290 at the peak.
2. A question about the scope: "Which part should we concentrate on: uploading, the feed, or searching?"
3. Around 99.7%.

</details>

## Resources

- [System Design Primer](https://github.com/donnemartin/system-design-primer): free and complete, a classic
- [Hello Interview: system design in a hurry](https://www.hellointerview.com/learn/system-design/in-a-hurry/introduction): short, close to real interviews
- [Latency numbers every programmer should know](https://gist.github.com/jboner/2841832): the famous list

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Building blocks.

**Previous:** [The LLMOps lifecycle (Fine-tuning and LLMOps)](../../14_fine_tuning_and_llmops/topic_02_llmops/07_llmops_lifecycle.md) · **Next:** [2: Scaling and load balancing](02_scaling_and_load_balancing.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2015_system_design/topic_01_building_blocks/01_design_method.md)*
