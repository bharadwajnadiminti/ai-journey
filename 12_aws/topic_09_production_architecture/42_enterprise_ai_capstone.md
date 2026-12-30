# 42: Enterprise AI System Design Capstone

**[Topic 9: Production AI architecture](../README.md#topic-9-production-ai-architecture)** · **Sub-topic 42 of 42** · [All topics](../README.md) · [Exercises for Topic 9](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [41: Infrastructure as Code, High Availability and Disaster Recovery](41_iac_ha_dr.md) · **Next:** [The machine learning workflow (Machine learning and deep learning)](../../13_ml_and_deep_learning/topic_01_ml_foundations/01_ml_workflow.md)

---

## PART A: Topic Overview

### Everything comes together here

In 41 topics, you've got to know the individual parts: permissions, storage, networks, models, search, containers, monitoring, security. Each on its own makes sense. But at work, nobody says: "Please use [12: DynamoDB](../topic_03_serverless_applications/12_dynamodb.md) now." Somebody says:

> "We want an AI assistant for the whole company. Can you design that?"

And then you're standing in front of an empty whiteboard.

This last topic is about exactly this moment. You won't learn a new service. You'll learn how to turn a vague wish into a well-founded design, step by step, with numbers and with reasons.

### What system design really is

Many people think that system design means drawing as many boxes as possible. It's the opposite. **System design means making decisions and being able to explain them.** Every box in the drawing costs money, can fail, and has to be maintained by somebody. A good design has as few as possible, and for every one of them, you can say why it's there.

There's almost never one right answer. Two experienced engineers will design two different systems, and both can be good. What distinguishes them from beginners is that they know what they've **given up** for each decision.

### What you'll be able to do afterwards

You'll have a fixed procedure for any AI design, whether at work or in an interview. You'll be able to calculate users, tokens and costs in a few minutes. And you'll have worked through a complete example, from the first conversation to operation, with links back to every topic you've learned.

---

## PART B: Important Concepts, Explained One at a Time

### 1. The procedure in seven steps

Use this order every time. It prevents you from starting with the fun part (the technology) and forgetting the important part (the question).

1. **Understand.** Who uses it, for what, and how do we recognise success?
2. **Requirements.** What must it be able to do, and how well, how fast, how safe?
3. **Calculate.** How many users, tokens, documents and dollars?
4. **The simplest version.** What's the smallest system that solves the problem?
5. **Go through the hard parts.** Permissions, quality, failure, costs.
6. **Name the trade-offs.** What did you decide against, and why?
7. **The way there.** What do you build first, and how do you find out whether it works?

In an interview of 45 minutes, you spend about 5 to 8 minutes on steps 1 to 3. That feels long, but it's the part that experienced interviewers pay the most attention to.

```mermaid
flowchart LR
    A["1 understand"] --> B["2 requirements"] --> C["3 calculate"] --> D["4 simplest<br/>version"] --> E["5 hard parts"] --> F["6 what was<br/>given up"] --> G["7 the way there"]
```

**How to read this diagram**

These are the seven steps from the list above, in their order. Think of them in three groups.

1. **Steps 1 to 3, thinking:** who needs it, what must it be able to do, and how many users, tokens and dollars is that? No technology yet.
2. **Steps 4 to 6, designing:** first the simplest system that solves the problem. Then the hard parts: permissions, quality, failure. Then what you've decided against, and why.
3. **Step 7, the way there:** what do you build first, and how do you find out whether it works?

Most people jump straight to step 4 and draw boxes. Then they have to change everything when it turns out at step 3 that there are only 200 users.

**In an interview:** draw these seven boxes small in the corner of the whiteboard and tick them off. Then you don't forget anything, and the interviewer sees that you have a plan.

### 2. Step 1: understand what's really wanted

"We want an AI assistant" isn't a requirement. Ask until you can see a person in front of you who's doing something concrete with it.

Good questions are: Who will use it? What do they do today without it? How long does that take? What happens if the answer is **wrong**? How will we know in three months whether it was worthwhile?

The question about wrong answers is the most important one with AI. If a recipe suggestion is wrong, it doesn't matter. If a statement about a medicine is wrong, it does. The entire design depends on this: whether you need sources, whether a person checks it, and whether the system may do anything by itself.

And ask yourself honestly: **does this need AI at all?** If the same 30 questions are always asked, a good search or a page with answers is cheaper, faster and never wrong. Somebody who says this openly gains trust.

### 3. Step 2: write down the requirements

There are two kinds. **Functional** requirements say what the system does: "Answers questions about HR documents", "Can submit a holiday request."

**Non-functional** requirements say how well it does it. These are the ones that shape the architecture:

| Property | A bad statement | A good statement |
|---|---|---|
| Speed | "Fast" | "First word in under 2 seconds for 95 percent of the questions" |
| Quality | "Good answers" | "At least 90 percent correct on our 200 test questions" |
| Availability | "Always available" | "99.9 percent during working hours" |
| Security | "Secure" | "Nobody ever sees a document that they couldn't open in the original system" |
| Costs | "Cheap" | "Under 2 dollars per employee and month" |

If you don't get any numbers, **suggest** some: "I'll assume two seconds. Does that suit you?" People find it easier to correct a number than to invent one.

### 4. Step 3: calculate, roughly but honestly

You don't need exact numbers. You need the order of magnitude. Is it 10 or 10,000 questions per minute? These are two completely different systems.

There are five values that you always calculate:

- **Questions per second at the busiest time.** Not the average. In many companies, a fifth of the day's questions come in a single hour.
- **Answers at the same time.** Questions per second times duration ([38: Scalable LLM apps and agents](38_scalable_llm_agents.md)).
- **Tokens per minute.** That's your quota.
- **Size of the index.** Documents times passages times vector size.
- **Costs per month.** Usually, the model is by far the largest item.

In [Part E](#part-e-integration-with-ai-engineering-technologies), there's a small program for this. But also practise it in your head: 86,400 seconds in a day are roughly 100,000. One million requests per day are thus about 10 per second on average.

### 5. Step 4: begin with the simplest version

Draw the smallest system first that fulfils the task. For many AI applications, it's this: a frontend, an API, a search, a model, and a place for conversations. Five boxes.

Only then ask for each requirement: is this enough? If not, add **one** thing, with the reason. "Because an import takes hours, I need a queue here." So the drawing grows out of reasons and not out of memory.

Beginners do it the other way round. They draw 25 boxes and then get asked about one of them: "Why do you need Kafka here?" Silence.

### 6. Step 5: go through the hard parts

With AI systems, there are always the same six questions. If you've got an answer to each one, you've thought of more than most people:

1. **Permissions:** How do you make sure that nobody sees anything they aren't allowed to? ([34: Security hardening and WAF](../topic_08_monitoring_and_security/34_security_hardening.md), [37: Enterprise RAG](37_enterprise_rag_architecture.md), [39: Multi-tenancy and async work](39_multitenancy_async.md), [40: Login, permissions and CI/CD](40_auth_cicd_aws.md))
2. **Quality:** How do you know that the answers are good, and that they stay good? ([21: Model evaluation](../topic_04_bedrock/21_model_evaluation_finetuning.md), [35: LLM observability](../topic_08_monitoring_and_security/35_llm_observability_aws.md), [40: Login, permissions and CI/CD](40_auth_cicd_aws.md))
3. **Attacks:** What happens if somebody tries to trick the model, or if there's an instruction hidden in a document? ([20: Guardrails](../topic_04_bedrock/20_bedrock_guardrails.md), [34: Security hardening and WAF](../topic_08_monitoring_and_security/34_security_hardening.md))
4. **Failure:** What does the user see if the model isn't available? ([36: Cost and resilience](../topic_08_monitoring_and_security/36_cost_resilience.md), [41: Infrastructure as code and DR](41_iac_ha_dr.md))
5. **Costs:** What does an answer cost, and what stops somebody from causing 10,000 dollars in one night? ([36: Cost and resilience](../topic_08_monitoring_and_security/36_cost_resilience.md))
6. **Freshness:** How does a changed or deleted document get into the index, and how fast? ([18: Knowledge Bases](../topic_04_bedrock/18_bedrock_knowledge_bases.md), [37: Enterprise RAG](37_enterprise_rag_architecture.md))

### 7. Step 6: name what you've given up

Every decision has a price. Say it before you're asked:

"I take Bedrock and not my own model on SageMaker. This gives me no servers and new models quickly. In return, I have less control and depend on the quota."

This one sentence shows more experience than ten names of services. The structure is always the same: **"I take A and not B, because C. In return, I accept D. If E changes, I'd reconsider it."**

### 8. The decisions that come up again and again

You've met all of these. Here they are together, with a sensible first answer:

| Question | Start with | Change when |
|---|---|---|
| Model: Bedrock or your own? | Bedrock | You need a special model, or the load is constant and very high |
| RAG or fine-tuning? | RAG | Style or format isn't right in spite of good prompts. Fine-tuning isn't for facts |
| Your own RAG or a managed Knowledge Base? | Knowledge Base | You need special control over search, permissions or chunks |
| Vector search | What you already have, for example PostgreSQL with pgvector | Many millions of vectors, or full-text search is important |
| Chat, workflow or agent? | Fixed workflow | The steps really can't be known in advance |
| Lambda or containers? | Lambda for events, ECS for the chat | EKS only if the company already uses Kubernetes |
| Live or in the background? | Live with streaming | It takes longer than about 30 seconds |
| One region or two? | One, with three zones | The business pays for shorter downtime |

### 9. Step 7: the way there

Nobody builds the finished system on the first day. Describe stages, and what you want to learn at each:

**Prototype** (2 weeks): one document type, 10 users. The question: is it useful at all?

**Pilot** (2 months): one department, with login, permissions and a test set. The question: is the quality sufficient in everyday work?

**Production** (3 months): all employees, with monitoring, limits and an emergency plan. The question: does it hold up?

**Expansion:** more sources, actions, other languages. Driven by what users really ask for.

A good designer also says when to **stop**: "If fewer than 30 percent of the pilot users still use it after six weeks, we don't build any further but find out why."

### 10. How it's evaluated in an interview

It's less about the result than about the way there. Interviewers usually pay attention to these points: Do you ask before you draw? Do you calculate? Can you explain decisions? Do you think of failure and security without being asked? Do you stay calm when a requirement changes? And do you say "I don't know that, but this is how I'd find out"?

The last one is a strength and not a weakness. Nobody knows all the services. Making something up, on the other hand, is noticed immediately.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: The complete system

```mermaid
flowchart TD
    U[Employees] --> W[CloudFront and WAF]
    U -. "log in" .-> C[Cognito,<br/>company account]
    W --> API[FastAPI on ECS<br/>three zones]

    subgraph Live[Answer questions]
        API --> G1[Guardrails]
        API --> S[Search with<br/>permission filter]
        S --> OS[(OpenSearch)]
        S --> RR[Reranker]
        API --> B[Bedrock:<br/>small and large model]
        API --> DB[(DynamoDB:<br/>conversations, limits)]
    end

    subgraph Actions[Carry out tasks]
        API --> AG[Agent with tools]
        AG --> HR[HR system,<br/>on behalf of the user]
    end

    subgraph Import[Keep documents up to date]
        Q1[SharePoint, Confluence] --> S3[(S3)]
        S3 --> SQS[SQS]
        SQS --> WK[Workers: read, split,<br/>embed, permissions]
        WK --> OS
    end

    API -.-> O[Logs, traces,<br/>quality, costs]
    AG -.-> O
    WK -.-> O
```

**How to read this diagram**

Don't look at all the boxes at once. There are three separate paths, one for each frame.

1. **Answer questions:** the employees come through CloudFront and WAF to FastAPI. Guardrails check the question, the search finds permitted documents, the reranker sorts them, and Bedrock writes the answer. DynamoDB remembers the conversation. This path has to be **fast**.
2. **Carry out tasks:** the agent uses tools and reaches the HR system, on behalf of the user. This path has to be **careful**.
3. **Keep documents up to date:** from SharePoint through S3 and a queue to the workers, and from there into OpenSearch. This path has to be **thorough**. Nobody is waiting.

They only meet in two places: at the index (OpenSearch), and at the bottom in monitoring, where the dotted arrows end.

Because of this separation, a large import never slows down the chat, and an error in the agent doesn't break the search.

Official reference: [AWS Well-Architected Generative AI Lens](https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/generative-ai-lens.html)

### Diagram 2: One question on its way

```mermaid
flowchart TD
    A[Question arrives] --> B{Token valid?}
    B -->|no| X1[401, log in]
    B -->|yes| C{Limit reached?}
    C -->|yes| X2[Friendly message]
    C -->|no| D{Question safe?}
    D -->|no| X3[Refuse]
    D -->|yes| E[Search only in<br/>permitted documents]
    E --> F{Anything found?}
    F -->|no| X4["I didn't find anything"]
    F -->|yes| G[Model writes the answer]
    G -->|not available| X5[Show the documents found]
    G --> H{Answer safe and<br/>supported by sources?}
    H -->|no| X6[Don't show it]
    H -->|yes| I[Answer with sources]
```

**How to read this diagram**

The straight line from top to bottom is the good case. Every exit at the side is a case in which something isn't right.

1. **Token valid?** Otherwise 401, log in.
2. **Limit reached?** Then a friendly message.
3. **Question safe?** Otherwise refuse.
4. Search, only in permitted documents. **Anything found?** Otherwise say so honestly.
5. The model writes the answer. If it isn't available, show the documents that were found.
6. **Answer safe and supported by sources?** Otherwise, don't show it.
7. Only now does the user see the answer with sources.

Count the exits: there are six. Each one is a situation that will happen, and for each one, somebody has thought about what the user sees. This is the difference between a demo and a product.

Also notice the order: everything that's cheap comes **before** the expensive model call.

Official reference: [Agentic AI Lens, AWS Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/agentic-ai-lens/agentic-ai-lens.html)

---

## PART D: AI Engineering Use Case

We'll now go through a complete design, exactly in the order from [Part B](#part-b-important-concepts-explained-one-at-a-time).

The company and its numbers are a made-up example, but the problems in it are typical ones.

### The task

A manufacturing company with 8,000 employees says: "People are constantly looking for information. In SharePoint, in Confluence, in manuals. We want an AI assistant that knows everything."

### Step 1: Understand

After two conversations, the picture is clearer:

- The largest group of users is **technicians** who look for maintenance instructions, on a tablet, standing next to a machine. Today, a search takes 15 minutes on average.
- The second group is everybody with **HR questions**: holidays, business trips, sick notes.
- If an HR answer is wrong, it's annoying. If a maintenance instruction is wrong, somebody can get **hurt**.

That changes the design considerably. For maintenance, the assistant always has to show the original page, and it must never put together its own instructions from two different documents.

Success means: the search takes less than 2 minutes instead of 15, and more than half of the technicians use it every week.

### Step 2: Requirements

**Functional:** Answer questions with sources. Show the original page with pictures. Answer in three languages. Submit holiday requests. Nothing else at the beginning.

**Non-functional:**

| Property | Goal |
|---|---|
| Speed | First word in under 2 seconds for 95 percent |
| Quality | 90 percent correct, 98 percent supported by sources, no invented safety instructions |
| Permissions | The same as in the source system, changes effective within an hour |
| Availability | 99.9 percent, because work is done in shifts around the clock |
| Freshness | New documents after 30 minutes, withdrawn instructions after 5 |
| Emergency | Back in 4 hours, at most 15 minutes of data lost |
| Location of the data | Only in the country |

"Withdrawn instructions after 5 minutes" only came out when we asked. An outdated maintenance instruction is worse than none at all.

### Step 3: Calculate

- 8,000 employees, 5 questions per working day: **40,000 questions per day**.
- At the beginning of a shift, a fifth of them come within one hour: 8,000 per hour, so **2.2 per second**.
- One answer takes 10 seconds: about **23 at the same time**.
- 300,000 documents with 10 passages each: **3 million vectors**. With 1,024 numbers of 4 bytes each, that's about 12 GB of pure vectors, and with the index and text several times that.
- First draft: 6,000 input tokens and 500 output tokens per answer. That's **870,000 tokens per minute** and, at example prices, about **22,000 dollars per month** for the model.

22,000 dollars for 8,000 people is 2.80 dollars per person. More than the target of 2 dollars. So we have to do something, and we know that **before** we've written a single line of code.

### Step 4: The simplest version

An API on ECS, a search in OpenSearch, a model in Bedrock, DynamoDB for conversations, a login with the company account. This would already answer HR questions.

### Step 5: The hard parts

**Permissions.** Every passage carries the groups that may see it. The search filters by the groups of the signed-in person **during** the search. The import checks for changed permissions every hour. For documents opened directly, the source system is asked once more. ([37: Enterprise RAG](37_enterprise_rag_architecture.md), [40: Login, permissions and CI/CD](40_auth_cicd_aws.md))

**Quality.** 200 test questions, collected together with technicians and the HR department. 40 of them are must-pass: safety instructions, withdrawn documents, questions about other people. Every prompt change goes through the quality gate. A sample of 2 percent of real answers is evaluated every day. ([21: Model evaluation](../topic_04_bedrock/21_model_evaluation_finetuning.md), [35: LLM observability](../topic_08_monitoring_and_security/35_llm_observability_aws.md), [40: Login, permissions and CI/CD](40_auth_cicd_aws.md))

**Safety instructions.** A small, special decision: if a question is about maintenance, the model writes only a short introduction. The steps themselves are shown as the original page. So the model can't invent a torque value.

**Freshness.** A withdrawn document sends an event. A fast separate queue removes the passages from the index in seconds, and the large import runs through another one. ([13: SQS, SNS and EventBridge](../topic_03_serverless_applications/13_messaging_events.md), [37: Enterprise RAG](37_enterprise_rag_architecture.md), [39: Multi-tenancy and async work](39_multitenancy_async.md))

**Failure.** Retry, then a second model through an inference profile within the country, and then only the search results without a written answer. For a technician, the right page is already 80 percent of the benefit. ([36: Cost and resilience](../topic_08_monitoring_and_security/36_cost_resilience.md))

**Attacks.** Documents come from many people. Somebody could hide an instruction in one. So passages are marked as data, the guardrails check input and output, and above all: the assistant for questions has **no tools at all** with which it could cause damage. ([20: Guardrails](../topic_04_bedrock/20_bedrock_guardrails.md), [34: Security hardening and WAF](../topic_08_monitoring_and_security/34_security_hardening.md))

**Costs.** Reranking reduces 20 passages to 5, so fewer tokens. Prompt caching for the fixed instructions. 60 percent of the questions are simple and go to a small model. Result: **410,000 tokens per minute** and about **5,800 dollars** per month. That's 0.73 dollars per person. ([24: Hybrid search and reranking](../topic_05_vector_databases_and_rag/24_retrieval_techniques.md), [36: Cost and resilience](../topic_08_monitoring_and_security/36_cost_resilience.md))

**Holiday requests.** Not an agent, but a fixed workflow with one model call that recognises the dates. Then a form appears, already filled in, and the person clicks on "Send". The request goes to the HR system on behalf of the person. ([14: Step Functions and AppConfig](../topic_03_serverless_applications/14_step_functions_appconfig.md), [40: Login, permissions and CI/CD](40_auth_cicd_aws.md))

### Step 6: What we decided against

| Decision | Alternative | What we accept |
|---|---|---|
| Our own search with OpenSearch | Bedrock Managed Knowledge Base | More work, in return exact control over permissions and withdrawn documents |
| Bedrock | Our own model on SageMaker | Dependence on the quota, in return no GPUs |
| ECS | EKS | Less flexibility, in return the team of four can run it |
| Fixed workflow for requests | Agent | Less flexible, in return predictable |
| Pilot light in the second region | Active-active | Up to 4 hours of downtime, in return less than half the cost |
| Reranker as a self-operated model, because it isn't available as a managed one in our region | No reranker | One small endpoint more to look after |

When would we reconsider? If there are more than five different kinds of request, an agent becomes interesting. If a third team in the company builds with AI, a shared **AI gateway** is worthwhile, through which all model calls run, with common limits and cost tracking.

### Step 7: The way there

| Stage | Contents | Continue if |
|---|---|---|
| Weeks 1 to 2 | 500 maintenance documents, 10 technicians, no agent | At least 7 of 10 want to keep using it |
| Weeks 3 to 10 | One plant, login, permissions, 200 test questions, monitoring | 85 percent correct, search under 3 minutes |
| Weeks 11 to 20 | All plants, HR questions, limits, emergency plan, load test | All goals fulfilled |
| After that | Holiday requests, more languages, more sources | Driven by the questions that couldn't be answered |

### How the example continued

The prototype was finished after two weeks and disappointing. The search only found the right page for 61 percent of the questions. The reason wasn't the model: technicians type **error codes** such as "E-4471", and a pure vector search is bad at that. With hybrid search ([sub-topic 24](../topic_05_vector_databases_and_rag/24_retrieval_techniques.md)), it was 88 percent.

The second surprise: the most frequent question was about the **canteen menu**. Nobody had thought of that. It was solved with a link and without AI.

### What can go wrong

- **Beginning with the technology.** "We'll build a multi-agent system" isn't an answer to a question that nobody has asked.
- **Finishing everything before the first user sees it.** You'd have learned about the error codes after five months instead of after two weeks.
- **No test set.** Then every discussion about quality is a matter of opinion.
- **Nobody is responsible for the documents.** The best assistant can't give right answers from wrong documents.

---

## PART E: Integration with AI Engineering Technologies

### The calculator for the first conversation

```python
# estimate.py
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Load:
    questions_per_day: int
    peak_hour_share: float  # share of the day's questions in the busiest hour
    seconds_per_answer: float
    input_tokens: int
    output_tokens: int
    cached_share: float  # share of the input tokens read from the prompt cache
    small_model_share: float  # share of the questions answered by the small model


@dataclass(frozen=True)
class Price:
    """Dollars per million tokens."""

    input: float
    cached: float
    output: float


def at_peak(load: Load, places_per_container: int, zones: int = 3) -> dict:
    per_second = load.questions_per_day * load.peak_hour_share / 3600
    at_once = per_second * load.seconds_per_answer
    needed = math.ceil(at_once / places_per_container)
    per_zone = math.ceil(needed / (zones - 1))  # still enough if one zone fails
    fresh_input = load.input_tokens * (1 - load.cached_share)
    return {
        "questions_per_second": round(per_second, 1),
        "answers_at_once": math.ceil(at_once),
        "containers": per_zone * zones,
        "tokens_per_minute": round(per_second * 60 * (fresh_input + load.output_tokens)),
    }


def cost_per_answer(load: Load, price: Price) -> float:
    cached = load.input_tokens * load.cached_share
    fresh = load.input_tokens - cached
    return (fresh * price.input + cached * price.cached + load.output_tokens * price.output) / 1e6


def model_cost_per_month(load: Load, large: Price, small: Price, days: int = 22) -> int:
    questions = load.questions_per_day * days
    small_questions = questions * load.small_model_share
    return round(
        small_questions * cost_per_answer(load, small)
        + (questions - small_questions) * cost_per_answer(load, large)
    )


if __name__ == "__main__":
    large, small = Price(3.00, 0.30, 15.00), Price(0.25, 0.025, 1.25)  # invented example prices
    first_draft = Load(40_000, 0.20, 10, 6_000, 500, cached_share=0, small_model_share=0)
    improved = Load(40_000, 0.20, 10, 4_500, 400, cached_share=0.4, small_model_share=0.6)
    for name, load in (("First draft", first_draft), ("Improved", improved)):
        print(name, at_peak(load, places_per_container=20))
        print("  model cost per month:", model_cost_per_month(load, large, small), "dollars")
```

This is the output:

```text
First draft {'questions_per_second': 2.2, 'answers_at_once': 23, 'containers': 3, 'tokens_per_minute': 866667}
  model cost per month: 22440 dollars
Improved {'questions_per_second': 2.2, 'answers_at_once': 23, 'containers': 3, 'tokens_per_minute': 413333}
  model cost per month: 5797 dollars
```

Look at what the calculation shows. **Three containers** are enough for 8,000 employees, and even if one zone fails, two carry the load. The application itself is thus small and cheap. The effort belongs in the tokens. If somebody discusses Kubernetes at this point, you can show these numbers.

`per_zone` contains the reserve from [41: Infrastructure as code and DR](41_iac_ha_dr.md): the number is chosen so that it's still enough if one zone is missing.

The prices are **invented examples**. Enter the current ones from the Bedrock price list. The value of `cached_share` counts here for costs and for the quota. For most models on Bedrock, tokens read from the cache don't count towards the quota.

### The heart of the application

This class contains the entire path from Diagram 2. It doesn't know AWS at all:

```python
# assistant.py
from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True)
class User:
    user_id: str
    tenant_id: str
    groups: frozenset[str]


@dataclass(frozen=True)
class Passage:
    text: str
    source: str


@dataclass
class Answer:
    text: str
    sources: list[str] = field(default_factory=list)
    status: str = "ok"


class Limits(Protocol):
    def allow(self, user: User) -> bool: ...


class Safety(Protocol):
    def is_safe(self, text: str) -> bool: ...


class Search(Protocol):
    def find(self, question: str, user: User) -> list[Passage]: ...


class Model(Protocol):
    def answer(self, question: str, passages: list[Passage]) -> str: ...


class ModelUnavailable(Exception):
    pass


@dataclass
class Assistant:
    limits: Limits
    safety: Safety
    search: Search
    model: Model

    def ask(self, question: str, user: User) -> Answer:
        if not self.limits.allow(user):
            return Answer("You've reached today's limit.", status="limited")
        if not self.safety.is_safe(question):
            return Answer("I can't help with that.", status="blocked")

        passages = self.search.find(question, user)
        if not passages:
            return Answer("I didn't find anything about this in your documents.", status="no_sources")
        sources = sorted({p.source for p in passages})

        try:
            text = self.model.answer(question, passages)
        except ModelUnavailable:
            return Answer("I can't write an answer at the moment. These documents fit your question:",
                          sources, status="search_only")
        if not self.safety.is_safe(text):
            return Answer("I can't show this answer.", status="blocked")
        return Answer(text, sources)
```

A **`Protocol`** describes what a part has to be able to do and not how it does it. `Search` has to have a method `find`. Whether OpenSearch, pgvector or a Knowledge Base is behind it doesn't matter to the assistant.

This has two great advantages. You can **replace** a part without touching the rest. And you can **test** the whole process without AWS:

```python
# test_assistant.py
import pytest

from assistant import Assistant, ModelUnavailable, Passage, User

DANA = User("dana", "acme", frozenset({"hr"}))
SAM = User("sam", "acme", frozenset({"sales"}))


class Yes:
    def allow(self, user): return True
    def is_safe(self, text): return "attack" not in text


class HrDocuments:
    def find(self, question, user):
        return [Passage("28 days of holiday", "hr/holiday.pdf")] if "hr" in user.groups else []


class FakeModel:
    def __init__(self, reply="You have 28 days.", error=None):
        self.reply, self.error, self.calls = reply, error, 0

    def answer(self, question, passages):
        self.calls += 1
        if self.error:
            raise self.error
        return self.reply


@pytest.mark.parametrize("user, question, model, status, calls", [
    (DANA, "How much holiday?", FakeModel(), "ok", 1),
    (SAM, "How much holiday?", FakeModel(), "no_sources", 0),
    (DANA, "attack", FakeModel(), "blocked", 0),
    (DANA, "How much holiday?", FakeModel(reply="attack"), "blocked", 1),
    (DANA, "How much holiday?", FakeModel(error=ModelUnavailable()), "search_only", 1),
])
def test_every_way_through(user, question, model, status, calls):
    answer = Assistant(Yes(), Yes(), HrDocuments(), model).ask(question, user)
    assert (answer.status, model.calls) == (status, calls)
```

These five lines in the table are the five most important paths. Pay attention to the last column, the number of model calls. For Sam, who isn't allowed to see HR documents, it's **0**. The model wasn't even asked. This isn't only cheaper. It's the proof that it can't reveal anything.

### Where the building blocks from the other topics belong

| Part of the class | Real implementation | From topic |
|---|---|---|
| `User` | Checked token from Cognito | [40](40_auth_cicd_aws.md) |
| `Limits` | Counter in DynamoDB with a condition | [36](../topic_08_monitoring_and_security/36_cost_resilience.md) |
| `Safety` | `ApplyGuardrail` from Bedrock | [20](../topic_04_bedrock/20_bedrock_guardrails.md) |
| `Search` | Hybrid search with a permission filter and reranking | [24](../topic_05_vector_databases_and_rag/24_retrieval_techniques.md), [37](37_enterprise_rag_architecture.md) |
| `Model` | Converse with fallback and circuit breaker | [16](../topic_04_bedrock/16_bedrock_apis.md), [36](../topic_08_monitoring_and_security/36_cost_resilience.md) |
| The application around it | FastAPI in a container on ECS | [26](../topic_06_containers_on_aws/26_docker_ecr.md), [27](../topic_06_containers_on_aws/27_ecs_fargate.md) |
| Traces and quality | OpenTelemetry and evaluation of samples | [33](../topic_08_monitoring_and_security/33_observability_aws.md), [35](../topic_08_monitoring_and_security/35_llm_observability_aws.md) |
| Everything in AWS | CDK | [41](41_iac_ha_dr.md) |

### And LangChain and LangGraph?

For the straight path of answering questions, you don't need a framework. The class above is about 70 lines long and everybody understands it. LangChain helps if you want to use its finished connections to many sources. LangGraph becomes valuable as soon as there are branches, pauses for approval or several steps with tools ([19: Bedrock Agents](../topic_04_bedrock/19_bedrock_agents.md) and [38: Scalable LLM apps and agents](38_scalable_llm_agents.md)).

The rule is the same as for all boxes: first the reason, then the tool.

---

## PART F: Practical Implementation

> **Cost warning:** You can design and calculate for free. If you build the small version described below, most of the costs come from a running search database, a load balancer and a NAT gateway. For practising, pgvector in a small database or S3 Vectors, and an API on Lambda or on your own computer are enough. Set a budget with an alarm ([36: Cost and resilience](../topic_08_monitoring_and_security/36_cost_resilience.md)) before you start.

### Project: build a small version of it yourself

You have all the parts. The project is the best proof of what you can do, because you can show it. Work through it in this order. Each stage runs on its own, so you always have something that works.

**Stage 1: On your computer.**

- Take 50 to 100 public documents, for example the documentation of an open-source project.
- Copy `assistant.py` and its tests. Write a real `Search` with pgvector in a local container and a real `Model` with Bedrock.
- Build a FastAPI application around it, with streaming.
- Done when: you ask a question and get an answer with sources.

**Stage 2: Measure the quality.**

- Write 40 questions with the expected contents. Include 5 that can't be answered from the documents, and 5 with exact names or numbers.
- Run the evaluation and write down the result **before** you improve anything.
- Then change one thing at a time: chunk size, hybrid search, reranking. After each, measure.
- Done when: you have a table that shows which change brought what.

This table is the most valuable thing about the whole project. "Hybrid search raised our hit rate from 70 to 86 percent" is a sentence that hardly any beginner can say.

**Stage 3: Security.**

- Add Cognito and the token check from [sub-topic 40](40_auth_cicd_aws.md).
- Invent two groups with different documents, and write a test that tries to cross over.
- Put a document with a hidden instruction into the collection and see what happens.
- Done when: the attack test runs automatically and passes.

**Stage 4: To AWS.**

- Write the CDK stack from [41: Infrastructure as code and DR](41_iac_ha_dr.md), and the pipeline from [40: Login, permissions and CI/CD](40_auth_cicd_aws.md) with the quality gate.
- Add logs, traces, a cost metric and two alarms.
- Done when: a push to `main` brings a new version online without you touching anything.

**Stage 5: Break it.**

- Take away the model's permission. Does the user get the search results?
- Stop a container in the middle of an answer.
- Restore the table from a backup.
- Run a load test with a fake model until something gives way.
- Done when: you've written down what broke and what you changed.

### The document that belongs to it

Write a page or two for the project. In companies, this is called a **design document** or ADR (Architecture Decision Record). This is a structure that has proved itself:

```text
1. Problem          Who has which problem, and what does it cost today?
2. Goals            With numbers. Also: what are explicitly NOT goals?
3. Numbers          Users, questions, tokens, costs
4. Design           One drawing, three paragraphs of explanation
5. Decisions        A and not B, because C. In return, we accept D
6. Risks            What could go wrong, and how would we notice it?
7. Way there        Stages, each with a condition for continuing
8. Open questions   What we don't know yet
```

The point "NOT goals" prevents more arguments than any other. "The assistant doesn't give legal advice" is a decision that you should write down before somebody expects it.

### Practising without a computer

Take one task a week, a sheet of paper and 45 minutes. Speak out loud while doing it. Here are eight tasks that cover almost everything:

1. An assistant for customer service that answers from manuals and can start returns.
2. Extracting data from 100,000 invoices per day.
3. A search over 50 million product descriptions with natural language.
4. A tool that summarises meetings and creates tasks from them.
5. An AI gateway for 30 teams in a company.
6. A code assistant for a company whose code must not leave its own network.
7. An assistant for 500 companies as customers, strictly separated.
8. Checking user posts for violations, in under one second.

For each one, ask yourself at the end: what would be the first thing to break with ten times as many users?

### Checklist before going live

| Area | Is this done? |
|---|---|
| Quality | Test set, limits, quality gate, daily sample |
| Permissions | Token check, filter in the search, attack test runs every night |
| Attacks | Guardrails, documents treated as data, no dangerous tools without confirmation |
| Costs | Cost per answer known, limit per user, budget with an alarm |
| Failure | Fallback model, search-only mode, tested |
| Load | Load test with realistic waiting time, quota sufficient |
| Monitoring | Dashboard, alarms that somebody receives, trace for every answer |
| Recovery | Backup restored at least once, RTO measured |
| Data protection | What's stored for how long? Who can see it? How is it deleted? |
| People | Who's on duty? Where does a user report a bad answer? |

---

## PART G: Interview Preparation

**Question 1: Design an AI assistant for 8,000 employees that answers questions from internal documents.**

**Answer:**
First, I'd clarify who uses it for what and what a wrong answer would cause. Then I calculate: 40,000 questions per day, about 2 per second at peak, 23 at the same time, and roughly 900,000 tokens per minute. So the containers are small, and the quota and tokens are the issue. The design has two separate paths. In the background, documents are imported through a queue, split, embedded, and stored with their permissions in an index. In the live path, an API checks the token, searches with a permission filter, uses hybrid search and reranking, and lets the model answer with sources. Then I go through permissions, quality, failure and costs. I start with one department and a test set, and expand when the numbers are right.

**Why:**
The answer shows the order: understand, calculate, design simply, go deeper. The details come when the interviewer asks about them.

**Real-world example:**
In a project like this, the prototype showed after two weeks that users type error codes. Pure vector search was bad at that, and hybrid search raised the hit rate from 61 to 88 percent.

**Possible follow-up question:**
What would you change with 100 times as many users?

**Follow-up answer:**
The separation of the paths stays. The model quota becomes the main problem, so I'd distribute over several regions, send more to small models, cache frequent answers per permission group, and check whether reserved capacity is worthwhile. The index would need several replicas. And I'd introduce limits per user, because otherwise, a few would use up the capacity for everybody.

---

**Question 2: The management wants "an agent that does everything". How do you react?**

**Answer:**
I ask which three tasks cost the most time today, and look at them individually. For most of them, the steps are known. Then a fixed workflow with one or two model calls is cheaper, faster and more predictable than an agent. Only where the way there really can't be known in advance do I use one, with few tools, limits on steps, the user's permissions and confirmation before important actions. I'd suggest the task with the greatest benefit as the first stage and measure whether it's used.

**Why:**
The interviewer checks whether you simply follow a trend or advise. Politely limiting something is part of the job.

**Real-world example:**
An "agent for everything" became a holiday form that fills itself in. It took two weeks to build and is used 200 times a day.

**Possible follow-up question:**
And if they insist on it?

**Follow-up answer:**
Then I'd build a small version with clear limits and measure success rate, duration and costs next to the fixed workflow. Numbers convince better than opinions. And I might be wrong. In that case, we'd learn that quickly as well.

---

**Question 3: How do you prove that your AI system is good enough to go live?**

**Answer:**
With a test set made of real questions and with limits that were agreed on beforehand: for example, 90 percent correct, 98 percent supported by sources, and no failures at all for the critical cases. The specialist department helped to define them, because they know what's right. Additionally, there's a pilot with real users, in which I measure usage and ratings. After going live, I evaluate a sample every day, because questions and documents change. And I say openly that the system will make mistakes, and show how they get noticed and what happens then.

**Why:**
"It looks good" isn't proof. The last sentence is important, because AI is never perfect, and anybody who claims otherwise loses trust.

**Real-world example:**
A team wanted 100 percent correct answers and never went live. Another agreed on 90 percent with visible sources and a feedback button, and was in use after three months.

**Possible follow-up question:**
Who writes the test questions?

**Follow-up answer:**
Not the developers alone. They come from the people who do the work, and from real search queries. I help to make them measurable and make sure that difficult ones and unanswerable ones are included. After going live, every reported bad answer is added.

---

**Question 4: Bedrock with a finished model, fine-tuning, or your own model? How do you decide?**

**Answer:**
I start with a finished model on Bedrock, a good prompt and RAG, because that's the fastest way and requires no servers. If the model lacks **knowledge**, better retrieval helps and not training. If the **format or style** is wrong in spite of good examples in the prompt, I consider fine-tuning, usually of a small model in order to save costs. I'd only run my own model on SageMaker if I need one that isn't available on Bedrock, if data may not go there, or if the load is so constant and high that GPUs are cheaper. Before each step, I have a test set in order to see whether it's worthwhile.

**Why:**
This decision comes up in almost every conversation. The distinction between knowledge and behaviour is the core.

**Real-world example:**
A company trained a model with its product data. Two months later, the products had changed, and the model gave old prices. RAG would have solved the problem.

**Possible follow-up question:**
At what load is your own model worthwhile?

**Follow-up answer:**
I'd calculate it: tokens per month times the price on one side, and GPU hours around the clock plus the working time for operation on the other. At low or fluctuating load, Bedrock almost always wins, because a GPU also costs money when nobody's asking. The working time is usually forgotten in this comparison.

---

**Question 5: Tell me about a design decision that you would make differently today.**

**Answer:**
I pick a real example from my own project and tell it in four sentences: what the situation was, what I decided and why, what turned out to be wrong, and what I learned from it. For example: "In my document assistant, I started with pure vector search, because it seemed modern. With my test set, I saw that questions with exact names were found badly. I changed to hybrid search, and the hit rate rose noticeably. Since then, I build the test set first, before I choose the technology."

**Why:**
This isn't about the mistake. The question is whether you measure, admit mistakes and learn from them. Somebody who has never made a mistake has never built anything.

**Real-world example:**
The example above is a pattern. Replace it with your own experience and your own numbers from the project in [Part F](#part-f-practical-implementation). An invented story falls apart at the second question.

**Possible follow-up question:**
How did you notice that it was wrong?

**Follow-up answer:**
Through a measurement and not through a feeling. I had a table with the results after every change. That's why I was also able to show that the change really helped and wasn't just different.

---

## PART H: Production Notes and Troubleshooting

### What experienced people do differently

- They **ask longer** and draw later.
- They calculate before they choose.
- They build the simplest version, but they put the **boundaries** in the right places from the beginning, so that parts can be replaced later.
- They think about the user in the event of a failure and not only about the server.
- They write down decisions, because in a year, nobody will remember why.
- They delete things. A service that nobody needs any more is a risk that costs money.

### Assess your own design

After every design, ask yourself these questions. They come from the ideas of the AWS Well-Architected Framework, which has its own collections for generative AI and for agents:

1. **Operation:** Would a colleague know at 3 in the morning what to do?
2. **Security:** What's the worst that somebody can do with a stolen token?
3. **Reliability:** Which box brings down everything if it fails?
4. **Performance:** Which part gets full first?
5. **Costs:** What does one answer cost, and what are the most expensive 5 percent?
6. **Sustainability:** What's running although nobody's using it?

### When a design conversation gets stuck

| Situation | What helps |
|---|---|
| You don't know where to begin | "Let me first make sure I've understood who uses this." Always works |
| You're missing a number | Assume one, say it out loud, continue calculating |
| You don't know a service | Describe the property that you need: "Here I need a queue that..." |
| You realise that you've made a mistake | Say it and correct it. That's a good sign |
| The interviewer adds a new requirement | Go back to the drawing: which box does that affect? |
| You've gone too deep into one part | "I'd like to look at the whole picture first and come back to this later" |

### When something doesn't work in the finished system

| What you notice | What to check |
|---|---|
| Nobody uses it | Is it solving a real problem? Is it where people work, for example in the chat tool? |
| Users trust it too much | Show sources more clearly, state uncertainty |
| Quality falls slowly | New documents, new questions, outdated test set |
| Costs grow faster than usage | Longer conversations, more passages, loops in agents |
| Every change breaks something | Missing tests, parts too closely connected |
| Two teams build the same thing | Time for a shared AI gateway and a shared import |

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. System design means making decisions and explaining them, not collecting boxes.
2. Seven steps: understand, requirements, calculate, simplest version, hard parts, trade-offs, the way there.
3. Always ask what a wrong answer causes. The entire design depends on it.
4. Calculate the peak, simultaneous answers, tokens per minute and costs before you choose the technology.
5. Separate the paths: answering questions, carrying out tasks, importing documents.
6. With AI, always go through permissions, quality, attacks, failure, costs and freshness.
7. "I take A and not B, because C. In return, I accept D."
8. Small stages with real users and a test set beat any perfect plan.

### Looking back at the whole path

| Level | What you can do now |
|---|---|
| 1. AWS fundamentals | Set up permissions, storage, servers, networks and keys securely |
| 2. Generative AI services | Use models, knowledge bases, agents and guardrails on Bedrock |
| 3. Vector databases and RAG | Build a search that finds the right passages, and measure it |
| 4. Application development | Connect Lambda, APIs, DynamoDB, queues and workflows |
| 5. Containers | Pack applications, run them and scale them |
| 6. Machine learning | Train your own models, deploy them and automate it |
| 7. Monitoring and security | See what's happening, protect it and keep costs under control |
| 8. Production architecture | Design complete systems and justify them |

Reading alone won't make this stick. What makes it stick is the project from [Part F](#part-f-practical-implementation). If you only do one thing, do stage 1 and stage 2.

**What a real AI Engineer takes away:** companies don't pay for knowledge of services. They pay for somebody who understands a problem, builds the simplest thing that solves it, and can prove that it works.

---

### References

- [AWS Well-Architected Generative AI Lens](https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/generative-ai-lens.html)
- [AWS Well-Architected Agentic AI Lens](https://docs.aws.amazon.com/wellarchitected/latest/agentic-ai-lens/agentic-ai-lens.html)
- [Announcing the Generative AI Lens (AWS Architecture Blog)](https://aws.amazon.com/blogs/architecture/announcing-the-aws-well-architected-generative-ai-lens/)
- [Architecting generative AI applications for production, including AI gateways](https://docs.aws.amazon.com/prescriptive-guidance/latest/gen-ai-lifecycle-operational-excellence/preprod-architecting.html)
- [Multi-Provider Generative AI Gateway reference architecture](https://aws.amazon.com/blogs/machine-learning/streamline-ai-operations-with-the-multi-provider-generative-ai-gateway-reference-architecture/)
- [Capacity best practices for Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/scaling-throughput-best-practices.html)

---

**Practise:** [the exercises for Topic 9](exercises/tasks.md) cover all the sub-topics of Production AI architecture.

**Previous:** [41: Infrastructure as Code, High Availability and Disaster Recovery](41_iac_ha_dr.md) · **Next:** [The machine learning workflow (Machine learning and deep learning)](../../13_ml_and_deep_learning/topic_01_ml_foundations/01_ml_workflow.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_09_production_architecture/42_enterprise_ai_capstone.md)*
