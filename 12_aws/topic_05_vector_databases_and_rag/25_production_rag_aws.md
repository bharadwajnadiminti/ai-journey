# 25: Production RAG Architecture

**[Topic 5: Vector databases and RAG on AWS](../README.md#topic-5-vector-databases-and-rag-on-aws)** · **Sub-topic 25 of 42** · [All topics](../README.md) · [Exercises for Topic 5](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [24: Embeddings, Semantic Search, Hybrid Search and Reranking](24_retrieval_techniques.md) · **Next:** [26: Docker and Amazon ECR](../topic_06_containers_on_aws/26_docker_ecr.md)

---

## PART A: Topic Overview

### From the notebook to a system that people rely on

You can build a RAG system in an afternoon. You load ten PDFs in a notebook, create embeddings, search and let an LLM answer. In the demo, everyone is impressed.

Then comes the question: "Great, when can 40,000 employees use it?" And suddenly, there are problems that didn't exist in the notebook:

- A policy is changed. Who updates the vectors? And who deletes the old ones?
- An intern asks about the salaries of the management. Does the assistant answer?
- On Monday morning, 2,000 people ask at the same time.
- Someone says: "The answer yesterday was wrong." Which text passages had it been based on?
- You improve the prompt. Is it now better or worse?
- The bill at the end of the month is five times higher than expected.

A **production RAG system** is one that has answers to these questions. The model and the prompt are perhaps ten percent of the work. The rest is reliable data, permissions, measuring, monitoring and costs.

### Why this topic is so important

This is the point where everything from the first three levels comes together: S3, IAM, VPC and KMS from [Topic 1](../README.md#topic-1-foundations-and-access), Bedrock and guardrails from [Topic 4](../README.md#topic-4-amazon-bedrock), and the search from [Topic 5](../README.md#topic-5-vector-databases-and-rag-on-aws). In practice, it's probably the first large project that you'll work on as an AI Engineer. And "Design a RAG system for a bank" is one of the most frequent tasks in system design interviews.

You don't have to know everything by heart for this. You need an order in which you think, and that's what this topic gives you.

### Two separate halves

The most important idea for the structure: a RAG system consists of **two halves that work at different times**.

**The first half processes documents.** It runs in the background. It may take minutes. It must be thorough and not lose anything.

**The second half answers questions.** A person is waiting there. It must be quick, secure and always reachable.

Both share only the vector store. If you separate them cleanly, a problem in one doesn't affect the other. If processing fails, the assistant still answers with yesterday's state. If 2,000 people ask at once, the processing isn't disturbed.

### Three ways to build it

**Everything ready-made:** Bedrock Knowledge Bases takes over the processing, the search and the answer ([18: Knowledge Bases](../topic_04_bedrock/18_bedrock_knowledge_bases.md)). You're finished quickly, and for many cases, it's enough.

**A mixture:** the Knowledge Base processes and searches, and you write the answer part yourself. This is a good way for many teams: the unpopular work is done by AWS, and you keep control over what the user sees.

**Everything yourself:** your own pipeline with OpenSearch or pgvector. You need this if you have special requirements for reading, searching or permissions.

Start as simply as possible. If you're asked in an interview, name all three and explain your choice based on the requirements. Don't automatically choose the most complicated.

---

## PART B: Important Concepts, Explained One at a Time

### 1. Processing documents: what happens when a file arrives

A file is uploaded to S3. S3 reports this, and the message lands in a queue. From there, a process does the following, step by step:

1. **Read** the text out of the file. With scanned pages, text recognition with Amazon Textract.
2. **Check** whether something sensible came out. If a 30-page document yields only 200 characters, something is wrong.
3. **Divide** it into chunks, at headings.
4. **Create embeddings.**
5. **Store** them, together with the metadata.
6. **Record** in a list that this document is finished.

For the order and repetition after errors, Step Functions is suitable ([sub-topic 14](../topic_03_serverless_applications/14_step_functions_appconfig.md)).

### 2. The list of documents

This inconspicuous part distinguishes a demo from a real system. In a small table, for example in DynamoDB, there's one entry for each document: name, version, fingerprint of the content, who may see it, when it was processed and whether it worked.

With it, you can answer questions that will certainly come: Which documents are in the system? Which failed? How old is the state? Does the index still contain anything that no longer exists in S3?

### 3. Changing and deleting

Adding is easy. Most systems fail at changing and deleting.

If a policy is replaced by a new version, the **old chunks must go**. Otherwise, the assistant finds both and quotes perhaps the old one. It's best to give each chunk a fixed ID, consisting of the document and a number. When you load it again, it's overwritten. If the new version has fewer chunks than the old one, the surplus ones must be deleted.

If a document is deleted from S3, it must also disappear from the index. As messages can be lost, a program compares both once a day and reports differences. This is called **reconciliation**.

And if a customer or an employee has the right to have their data deleted, you must be able to prove that it's really gone everywhere.

### 4. The fingerprint: doing only what's necessary

Calculate a hash of the text for each chunk. If it's the same as before, nothing has changed, and you skip it. With 50,000 documents of which 100 change each day, you save almost all the work.

Include the name of the embedding model and the version of your dividing method in this check. If these change, everything has to be calculated again, even if the text is the same.

```mermaid
flowchart LR
    A["file arrives"] --> H["calculate its hash"] --> C{"same as stored?"}
    C -->|"yes"| N["done, costs nothing"]
    C -->|"no"| D["read, divide"] --> E{"which chunks<br/>are really new?"} --> F["embed only those"]
```

**How to read this diagram**

A file arrives. The two diamonds make sure that only what's necessary is done.

1. You calculate a **hash** of the file. That's a short fingerprint. If a single letter changes, it's completely different.
2. **First question:** is it the same as the stored one? Then the file hasn't changed. Finished. This costs you nothing.
3. If it's different, the file is read and divided into chunks.
4. **Second question:** which chunks are really new? You compare a hash for each chunk too. If only one paragraph has changed, only one or two are new.
5. Only these are embedded.

With 50,000 documents, of which 100 change each day, you save almost all the work.

**Remember:** also put the name of the embedding model into the fingerprint. If you change the model, everything has to be calculated again, although the text is the same.

### 5. Answering a question: the way of a request

Here too, there's a fixed sequence. Learn it, because with it you can explain any RAG system:

1. **Who is asking?** Check the login. From it come the department, role and country.
2. **What's being asked?** Rewrite follow-up questions so that they can be understood on their own.
3. **Do we already have the answer?** Look in the cache.
4. **Search,** with the permission filter, by words and by meaning.
5. **Sort more precisely,** and take only what's above the limit.
6. **Nothing found?** Then say so honestly, and don't ask the model at all.
7. **Build the prompt** from the instructions, numbered passages and the question.
8. **Answer,** piece by piece, with a guardrail.
9. **Check** whether the sources named in the answer were really among those provided.
10. **Record** what happened.

### 6. The prompt for supported answers

A good RAG prompt needs few but clear rules:

```
You answer questions from employees about company policies.
Use ONLY the information in the sources below.
After each statement, name the source in square brackets, e.g. [2].
If the sources don't contain the answer, say: "I couldn't find this in the policies."
If sources contradict each other, use the one with the newest date and mention it.

<source id="1" title="Leave Policy India" date="2026-04-01">...</source>
<source id="2" title="Leave Policy India FAQ" date="2025-11-10">...</source>

Question: {question}
```

The numbers are important. They allow you to turn `[2]` into a link, and to check whether a source 2 exists at all. If the model names a source `[7]` although you provided only five, something is wrong with the answer.

The permanent part is at the top, so that prompt caching works ([15: Bedrock](../topic_04_bedrock/15_bedrock_architecture.md)).

### 7. Permissions: the most important rule

**What a person may not see must never get into the prompt.** Once a text is there, you can't be sure that it won't appear in the answer, no matter what you've written in the instructions.

So filtering happens in the search. For this, each chunk contains who may see it, for example `groups: ["credit", "compliance"]`. The filter comes from the login.

Two traps await here. First, permissions **change**: if someone moves to another department, this must take effect immediately. If you filter by group and get the groups from the login, it works by itself. If you'd stored individual people with each chunk, you'd have to update everything. Second, the **cache**: if a manager's answer is stored and an intern asks the same question, the intern must not get it. So a cached answer belongs only to people with the same permissions.

### 8. Caching: not calculating twice

There are several places at which you can save:

- **The vector of a question.** If the same question comes again, you don't need Titan.
- **The complete answer** to a very similar question. This saves the most but is risky ([17: Embeddings](../topic_04_bedrock/17_bedrock_embeddings.md)).
- **The permanent part of the prompt,** with prompt caching in Bedrock.

Start with the third, since it carries no risk. For complete answers, you need a strict similarity limit, the permissions as part of the key, and a rule for deleting entries when a document changes.

### 9. How do you know that it works well?

You need two views ([21: Model evaluation](../topic_04_bedrock/21_model_evaluation_finetuning.md)):

**Before each change:** 200 to 400 fixed questions. Measure separately whether the search finds the right passage and whether the answer is supported and correct. If a value falls below a limit, the change isn't published.

**During operation:** how often does someone click on "not helpful"? How often does the assistant say "not found"? How often does a user ask the same thing again in other words? The last one is a very honest signal that the first answer didn't help.

### 10. Seeing what happened

For each question, you create an ID that goes through all steps. With it, you store: which user group, which rewritten question, which passages with which scores, which version of the prompt, which model, how many tokens, and the time per step.

If someone reports a wrong answer, you enter the ID and see everything. Was the wrong passage found? Or the right one, and the model misread it? Without this information, looking for mistakes is guesswork.

Consider carefully whether you store the complete text of questions and answers. It's helpful when looking for mistakes, but it can contain personal data. If you store it, then encrypted, with few people having access and for a limited time.

### 11. What an answer costs

Let's calculate with example prices of 1 dollar per million input tokens and 5 dollars per million output tokens:

- 5 passages of 400 tokens each: 2,000
- Instructions and conversation: 600
- Together 2,600 input tokens: 0.26 cents
- Answer with 300 tokens: 0.15 cents

That's about 0.4 cents per question, and with 100,000 questions per month about 410 dollars. If you send ten passages instead of five, the input rises to 4,600 tokens, and the costs to about 610 dollars, **50 percent more**, usually without better answers.

In addition, there are the costs for the vector store, which arise even without questions. With small systems, these are often higher than those for the model.

The best levers: fewer but better passages, a small model for simple questions, prompt caching and a sensible limit per user.

### 12. When a part fails

Plan for each part in advance what happens if it isn't available:

| What fails | What the system does |
|---|---|
| Reranker | Uses the order of the first search |
| Cache | Continues without it |
| Main model is overloaded | Waits briefly, then takes a second model |
| Vector store | Says honestly that the search isn't available at the moment |
| Processing of documents | Answers with the last state and shows its date |

Being a bit worse is better than not being there at all. This is called **graceful degradation**. The only exception is security: if the login or the permission check fails, there's **no** answer.

```mermaid
flowchart TB
    A["reranker fails"] --> A1["use the order of the search"]
    B["search fails"] --> B1["say so honestly,<br/>never answer from memory"]
    C["model fails"] --> C1["second model,<br/>or show the passages found"]
```

**How to read this diagram**

There are three separate cases here. On the left is what fails, on the right is what the system does then.

1. **The reranker fails:** use the order of the first search. The answer becomes a little worse, but nobody has to wait.
2. **The search fails:** say so honestly. This is the only case in which you mustn't simply carry on. Without passages, the model would answer from its memory, and that would sound just as convincing as a real answer.
3. **The model fails:** take a second one. If that doesn't work either, show the passages that were found. The user can then read for themselves.

You see a rule in it: every part can be left out, **except** the one that delivers the truth. An answer that's a little worse is all right, and an invented one isn't.

### 13. Everything has a version

An answer depends on many things: the prompt, the model, the guardrail, the search settings and the index. If you change one of these and the answers get worse, you want to go back. So each has a version number, and with each answer, you store which ones were used. AppConfig ([sub-topic 14](../topic_03_serverless_applications/14_step_functions_appconfig.md)) can change these settings without a new deployment.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: The two halves

```mermaid
flowchart TB
    subgraph I["Half 1: process documents (in the background)"]
        S["New file in S3"] --> Q["Queue"] --> P["Read, check, divide"]
        P --> E["Embeddings"]
        P --> REG["List of documents"]
    end
    VS[("Vector store<br/>with permissions")]
    E --> VS
    subgraph F["Half 2: answer questions (someone is waiting)"]
        U["User"] --> A["Check login"]
        A --> R["Search with filter,<br/>sort more precisely"]
        R --> M["Model + guardrail"]
        M --> ANS["Answer with sources"]
    end
    VS --> R
```

**How to read this diagram**

The picture has two halves, and between them is the vector store.

**Half 1, in the background:** a new file waits in the queue, is read, checked and divided. The embeddings go into the vector store. At the same time, the document is entered into a list, so that you know what's in the index and in which version.

**Half 2, somebody is waiting:**

1. The login is checked.
2. The search only looks in what this user may see, and sorts the results more precisely.
3. The model writes the answer, and the guardrail checks it.
4. The user gets the answer with sources.

The only connection between the two halves is the store in the middle. That's an advantage: if the upper half stops, questions can still be answered, only with slightly older documents.

In an interview, draw exactly this first. Then add details depending on what's asked.

Official reference: [Retrieval-augmented generation options and architectures on AWS (Prescriptive Guidance)](https://docs.aws.amazon.com/prescriptive-guidance/latest/retrieval-augmented-generation-options/introduction.html)

### Diagram 2: Where does the time go?

```mermaid
sequenceDiagram
    participant U as User
    participant A as Your application
    participant S as Search
    participant M as Model
    U->>A: Question
    A->>A: Check login, rewrite question (up to 400 ms)
    A->>S: Search with filter (up to 150 ms)
    S-->>A: 40 candidates
    A->>S: Sort more precisely (up to 400 ms)
    S-->>A: 5 passages
    A->>M: Prompt
    M-->>U: First words (after under 2 seconds in total)
    M-->>U: Rest of the answer
    A->>A: Check sources, record
```

**How to read this diagram**

Time runs from top to bottom. In brackets is how long each step may take at most.

1. Your application checks the login and rewrites the question: up to 400 ms.
2. The search with a filter: up to 150 ms. 40 candidates come back.
3. Sorting more precisely: up to 400 ms. 5 passages remain.
4. The prompt goes to the model, and the first words appear after less than 2 seconds in total.
5. The rest of the answer follows, piece by piece.
6. Only **after** that are the sources checked and everything recorded. The user no longer has to wait for this.

If you add up steps 1 to 3, it's nearly a second before the model even begins. So if the first words come late, it isn't always the model's fault. Each step has its own time limit, and so you immediately see which one exceeds its share.

The numbers are targets for an example, not guaranteed values.

Official reference: [Fully managed RAG option with Amazon Bedrock Knowledge Bases (Prescriptive Guidance)](https://docs.aws.amazon.com/prescriptive-guidance/latest/retrieval-augmented-generation-options/rag-fully-managed-bedrock.html)

---

## PART D: AI Engineering Use Case

### The business problem

A large Indian bank wants an assistant for 40,000 employees. It should answer questions about personnel, loans, customer verification and official circulars. The requirements:

- Each answer names its source.
- Employees see only what's intended for their role.
- A new circular can be found within an hour.
- All data stays in India.
- The first words appear within two seconds.
- There's a fixed monthly budget.

### The design

It's the picture from Diagram 1, entirely in the Mumbai Region, in private subnets, with endpoints for all AWS services.

```mermaid
flowchart LR
    C["Compliance uploads<br/>a circular"] --> S3["S3"] --> SF["Step Functions:<br/>read, divide, embed"]
    SF --> OS["OpenSearch<br/>with role and status"]
    E["Employee"] --> ALB["Load balancer"] --> API["FastAPI on ECS"]
    API --> OS
    API --> RR["Own reranker<br/>on SageMaker"]
    API --> BR["Bedrock + guardrail"]
    API --> D["DynamoDB: conversations,<br/>feedback"]
```

**How to read this diagram**

Above is the way of the documents, below is the way of the questions. They meet at OpenSearch.

**The documents:** the compliance department uploads a circular. A Step Functions workflow reads, divides and embeds it and writes it into OpenSearch, together with **role** (who may see it) and **status** (valid or outdated).

**The questions:** an employee reaches the FastAPI application through the load balancer. Four arrows go out from it:

1. to OpenSearch, to search with the filter for role and status
2. to its own reranker on SageMaker, to sort more precisely
3. to Bedrock with a guardrail, for the answer
4. to DynamoDB, for the conversation and the feedback

The status is important in a bank. If a new circular replaces an old one, the old one isn't deleted but marked as outdated. Then the search doesn't find it any more, but you can still show later what was valid at that time.

### Building it, decision by decision

**First: check what's not possible before designing.** "All data stays in India" is the strictest requirement. So the team checks for each service and each model whether it's available in Mumbai. Result: the preferred model may be called there directly. But there's no reranker from Bedrock. They note this and plan their own small model on SageMaker.

**Second: ready-made or your own?** A Knowledge Base would be quicker. But circulars refer to each other: "Circular 114 replaces paragraph 3 of Circular 98." The team needs its own logic for this when reading. So they build the processing themselves.

**Third: which vector store?** Employees search for "Circular 114/2026" as well as "Can I open an account for a minor?" So they need words **and** meaning, with many filters. They choose OpenSearch.

**Fourth: how do the permissions work?** When uploading, the compliance department has to select for whom a circular is intended. Without this, the upload isn't accepted. The role of the employee comes from the bank's login system. Each search contains the filter, and a test checks each night whether a branch employee can find a confidential compliance document.

**Fifth: what happens with old circulars?** They aren't deleted, because auditors sometimes ask about them. They get the status `superseded`. The assistant searches only in `active` ones, unless someone explicitly asks about the past.

**Sixth: how is it introduced?** Not for 40,000 people at once. First for 50 in one department. After two weeks, there are 900 real questions. 240 of them become the fixed test set. Then 2,000 people, and then everyone.

### One question from beginning to end

A branch employee asks: "Can a 16-year-old open an account alone?" The application recognises the role "branch". It searches with `status = active` and `role contains branch`. The word search and the search for meaning together find 40 passages. The reranker puts the right paragraph from the current circular first. Four passages are above the limit. The model answers in three sentences with `[1]`. The guardrail checks whether the statement is supported by the source. The employee sees the answer, the link to the circular and the date from which it applies.

After 1.6 seconds, the first word was there.

### What can go wrong

**A circular consists of crooked scanned pages.** Textract recognises only half. The check notices the low amount of text. The document gets the status "failed", and the compliance department receives a message. It would have been worse if nobody had noticed, and the assistant had said: "There's no rule about this."

**On the first of the month, everyone asks at once.** Bedrock limits the requests. The team applied for higher limits before the launch and has set a limit per user. For simple questions, a smaller model takes over.

**An answer is wrong.** An employee clicks on "not helpful". With the ID, the team sees: the right paragraph was at place 7, just outside the selection. The question becomes part of the test set.

---

## PART E: Integration with AI Engineering Technologies

### Grounded prompt builder

```python
SYSTEM = ("You are Policy Copilot. Answer ONLY using the sources. Cite sources like [1]. "
          "If the sources don't contain the answer, say: 'I couldn't find this in the policies.'")

def build_messages(question: str, chunks: list[dict]) -> list[dict]:
    sources = "\n".join(
        f'<source id="{i+1}" title="{c["title"]}" effective="{c["effective_date"]}">\n{c["text"]}\n</source>'
        for i, c in enumerate(chunks))
    return [{"role": "user", "content": [{"text": f"<sources>\n{sources}\n</sources>\n\nQuestion: {question}"}]}]
```

### Token budgeting

```python
def fit_chunks(chunks: list[dict], max_tokens: int = 2500) -> list[dict]:
    kept, used = [], 0
    for c in chunks:                          # chunks already sorted by rerank score
        t = len(c["text"]) // 4               # rough estimate: ~4 characters per token for English
        if used + t > max_tokens:
            break
        kept.append(c)
        used += t
    return kept
```

### Citation validation

```python
import re

def check_citations(answer: str, n_sources: int) -> bool:
    cited = {int(x) for x in re.findall(r"\[(\d+)\]", answer)}
    return bool(cited) and all(1 <= c <= n_sources for c in cited)
```

### FastAPI streaming endpoint (skeleton)

```python
import time, uuid, logging
from fastapi import FastAPI, Depends
from fastapi.responses import StreamingResponse

log = logging.getLogger("rag")
app = FastAPI()

@app.post("/ask")
def ask(body: dict, user=Depends(current_user)):          # current_user verifies the JWT
    trace_id = str(uuid.uuid4())
    t0 = time.time()
    question = rewrite_if_needed(user, body["question"])
    candidates = hybrid_search(question, filters=acl_filters(user), k=40)
    top = fit_chunks(rerank(question, candidates, top_n=6))
    if not top:
        return {"answer": "I couldn't find this in the policies.", "citations": [], "trace_id": trace_id}

    def stream():
        resp = rt.converse_stream(
            modelId=settings.MODEL_ID, system=[{"text": SYSTEM}],
            messages=build_messages(question, top),
            inferenceConfig={"maxTokens": 1000},
            guardrailConfig={"guardrailIdentifier": settings.GR_ID, "guardrailVersion": settings.GR_VER})
        for ev in resp["stream"]:
            if "contentBlockDelta" in ev:
                yield ev["contentBlockDelta"]["delta"].get("text", "")
            elif "metadata" in ev:
                log.info({"trace_id": trace_id, "user": user["id_hash"], "chunks": [c["id"] for c in top],
                          "usage": ev["metadata"]["usage"], "ms": int((time.time() - t0) * 1000)})
    return StreamingResponse(stream(), media_type="text/plain", headers={"X-Trace-Id": trace_id})
```

(Helper functions come from [22: OpenSearch](22_opensearch_vector_engine.md) to [24: Hybrid search and reranking](24_retrieval_techniques.md); `settings` holds versioned model, prompt and guardrail IDs.)

### LangGraph corrective RAG (outline)

```python
from typing import TypedDict
from langgraph.graph import StateGraph, END

class S(TypedDict):
    question: str
    chunks: list
    attempts: int
    answer: str

def retrieve(s): return {"chunks": hybrid_search(s["question"]), "attempts": s["attempts"] + 1}
def grade(s): return "generate" if good_enough(s["chunks"]) or s["attempts"] >= 2 else "rewrite"
def rewrite(s): return {"question": rewrite_query(s["question"])}
def generate(s): return {"answer": answer_with_citations(s["question"], s["chunks"])}

g = StateGraph(S)
g.add_node("retrieve", retrieve); g.add_node("rewrite", rewrite); g.add_node("generate", generate)
g.set_entry_point("retrieve")
g.add_conditional_edges("retrieve", grade, {"generate": "generate", "rewrite": "rewrite"})
g.add_edge("rewrite", "retrieve"); g.add_edge("generate", END)
app_graph = g.compile()
```

### Evaluation in CI

Store `eval/cases.jsonl` (question, expected answer, relevant doc IDs, role). A CI job runs the pipeline against a staging index, computes recall@5, faithfulness (LLM judge or Bedrock RAG evaluation), citation accuracy, latency and cost, and fails the build if metrics drop below thresholds.

### Docker / compute

Package FastAPI with `uvicorn`/`gunicorn` in a slim Python image; run on ECS Fargate behind ALB for streaming; ingestion steps as Lambda functions (or Fargate tasks for heavy parsing) orchestrated by Step Functions ([10: Lambda](../topic_03_serverless_applications/10_lambda.md) to [27: ECS and Fargate](../topic_06_containers_on_aws/27_ecs_fargate.md)).

---

## PART F: Practical Implementation

> **BILLABLE:** a full production stack (OpenSearch/Aurora, ECS, ALB, NAT gateways, Step Functions, SageMaker endpoints) costs real money every hour. For learning, build the **"mini-production" version** below with local pgvector or a short-lived vector store, run the API locally, and only deploy to AWS briefly. Tear down the same day.

### 1. Prerequisites

[16: Bedrock APIs](../topic_04_bedrock/16_bedrock_apis.md) to [24: Hybrid search and reranking](24_retrieval_techniques.md) labs; Docker; a sample corpus (public documents, for example AWS whitepapers you download, or your own notes, never confidential data).

### 2. Mini-production build plan

1. **Ingestion script**: read from S3 or a local folder, parse, cut into chunks along the structure, create Titan embeddings, and write them into pgvector with metadata (`doc_id`, `section`, `version`, `audience`, `hash`).
2. **Retrieval module**: hybrid (pgvector + full-text, RRF) + optional rerank + threshold.
3. **Generation module**: grounded prompt, Converse streaming, guardrail, citation check.
4. **API**: FastAPI `/ask` with a fake auth dependency that sets `audience`.
5. **Evaluation**: 30 to 50 labelled questions; script computing recall@5, citation accuracy and judge-scored faithfulness.
6. **Observability**: structured JSON logs per request (trace ID, chunk IDs, token usage, latencies).
7. **Change test**: change chunk size or prompt; re-run evaluation; compare.

### 3. Console (when deploying briefly)

Bedrock (model, guardrail), OpenSearch/Aurora (vector store), ECS (service), CloudWatch dashboards for latency, errors, tokens.

### 4. CLI checks

```powershell
aws bedrock list-guardrails --profile learn --region ap-south-1
aws logs tail /ecs/rag-api --follow --profile learn --region ap-south-1
aws cloudwatch get-metric-statistics --namespace AWS/Bedrock --metric-name InputTokenCount `
  --dimensions Name=ModelId,Value=in.anthropic.claude-haiku-5-5 --start-time 2026-12-22T00:00:00Z --end-time 2026-12-22T23:59:59Z `
  --period 3600 --statistics Sum --profile learn --region ap-south-1
```

### 5. Project structure

```
policy-copilot/
├── ingestion/
│   ├── parse.py  chunk.py  embed.py  upsert.py  pipeline.py
├── app/
│   ├── main.py            # FastAPI
│   ├── auth.py            # check the JWT, return the user
│   ├── retrieval.py       # hybrid, rerank, thresholds
│   ├── generation.py      # prompts (versioned), converse stream, citations
│   └── settings.py        # model IDs, prompt version, guardrail ID (env/Parameter Store)
├── prompts/answer_v1.txt
├── eval/cases.jsonl  eval/run_eval.py
├── tests/                 # unit tests: chunking, filters, citation checks
├── Dockerfile
└── infra/                 # IaC later (sub-topic 41)
```

**Read more:** [41: Infrastructure as code and DR](../topic_09_production_architecture/41_iac_ha_dr.md)

### 6. IAM (roles per component)

| Role | Permissions |
|---|---|
| Ingestion | S3 read on source prefix, Textract, `bedrock:InvokeModel` (embeddings), vector store write, DynamoDB registry write |
| API task role | Vector store read, `bedrock:InvokeModel*` on approved models, `bedrock:ApplyGuardrail`/guardrail use, DynamoDB history read/write, reranker invoke |
| CI evaluation | Read eval datasets, invoke models on staging, read staging index |

### 7. Network

Private subnets for ECS/Lambda; VPC endpoints (Bedrock runtime, S3 gateway, DynamoDB gateway, OpenSearch/Secrets Manager interface); ALB in public subnets with WAF; no NAT if all dependencies have endpoints (saves cost).

### 8. Security best practices

Identity-derived filters; KMS everywhere; guardrails; PII-aware logging; WAF rate limits; least-privilege roles per component; secrets in Secrets Manager; regular red-team tests for prompt injection via documents.

### 9. Common errors

| Error | Cause | Fix |
|---|---|---|
| Answers cite non-existent sources | Model invents citation numbers | Citation validation; regenerate or strip |
| `ValidationException` input too long | Too many chunks/history | Token budgeting; summarise history |
| Old policy cited | Superseded docs not filtered | `status=active` filter; version handling |
| Random 429s | Bedrock quotas | Backoff, profiles, quotas, caching |
| ACL test fails | Filter missing in one code path | Central query builder + tests |

### 10. Debugging

Trace ID per request linking logs for rewrite, retrieval ranks, rerank scores, prompt version, model, tokens, guardrail outcome; replay failing questions against staging.

### 11. Cost

Main levers: fewer/better chunks, smaller models for rewriting/simple questions, prompt caching, semantic cache for repeated questions, batch for offline enrichment, VPC endpoints instead of NAT, scale-to-zero vector stores for non-prod.

### 12. Cleanup

Delete ECS services, ALB, NAT gateways, vector stores, SageMaker endpoints, Step Functions state machines, DynamoDB tables, log groups (or set retention), guardrails, and S3 buckets created for the lab.

### Development vs production

| Dev | Prod |
|---|---|
| Notebook pipeline | Event-driven ingestion with retries/dead-letter queue |
| Everyone sees everything | Role/tenant filters from auth |
| Manual testing | CI evaluation gates + online monitoring |
| One prompt in code | Versioned prompts and configs |
| Logs with raw text | PII-aware structured traces |

---

## PART G: Interview Preparation

**Question 1: Design a RAG system on AWS for an enterprise's internal documents.**

**Answer:**
Ingestion: documents land in S3 (or connectors from SharePoint/Confluence); events go through EventBridge and SQS to a Step Functions workflow that parses (Textract or Bedrock Data Automation for scans), chunks by structure, embeds with Titan and upserts into a vector store (OpenSearch for hybrid at scale, or Aurora pgvector if data is relational), with metadata for ACLs, versions and hashes, and handles deletes. Serving: users authenticate via OIDC/Cognito; a FastAPI service on ECS (or Lambda) rewrites follow-ups, runs hybrid search with identity-derived filters, reranks to a few chunks, applies a relevance threshold, and calls Bedrock Converse with a versioned grounded prompt and a guardrail, streaming answers with citations. State in DynamoDB. Operations: CloudWatch metrics, tracing, evaluation datasets in CI, feedback loops, KMS, VPC endpoints, least-privilege roles, and cost controls such as caching and model routing. For speed, Bedrock Knowledge Bases can replace the ingestion and retrieval parts.

**Why:**
The canonical AI engineer system design question.

**Real-world example:**
A bank's Policy Copilot with role-based filters, 1-hour freshness and in-Region processing.

**Possible follow-up question:**
How do you handle document permissions that change frequently?

**Follow-up answer:**
Store ACLs as metadata referencing groups (not individual users), resolve the user's groups at query time from the identity provider, and update chunk metadata via the ingestion pipeline when document permissions change; for very dynamic permissions, post-filter retrieved chunks against an authorisation service before generation.

---

**Question 2: How do you reduce hallucinations in a production RAG system?**

**Answer:**
Improve retrieval first (hybrid search, reranking, better chunking, filters) because missing context causes most hallucinations. Use a grounded prompt that restricts answers to provided sources, requires citations and allows "I don't know". Apply relevance thresholds so weak evidence leads to a refusal, not a guess. Add guardrail contextual grounding checks to block ungrounded responses, validate citations programmatically, and measure faithfulness continuously with evaluation datasets and sampled LLM-judge reviews of production traffic.

**Why:**
Hallucination control is the top RAG concern.

**Real-world example:**
Thresholds plus grounding checks cut unsupported answers from 9% to under 2% on a 400-question evaluation set.

**Possible follow-up question:**
What's the trade-off of strict thresholds?

**Follow-up answer:**
More "I don't know" answers (lower coverage) in exchange for fewer wrong answers. Tune thresholds against both faithfulness and answer rate, and provide escalation paths so users aren't stuck.

---

**Question 3: How do you keep the index fresh and consistent with source documents?**

**Answer:**
Event-driven ingestion from S3 events or connector syncs, with a document registry (DynamoDB) storing doc ID, version, content hashes and status. On change, re-chunk and upsert only changed chunks with deterministic IDs; on delete or supersede, remove or mark vectors inactive and filter on status. Use SQS with dead-letter queues and Step Functions retries for reliability, a periodic reconciliation job comparing the source inventory with the index, and freshness metrics (time from upload to searchable) with alarms. For chunking or embedding model changes, build a new index version and switch an alias after evaluation.

**Why:**
Stale or deleted content is a common, embarrassing production bug.

**Real-world example:**
A reconciliation job caught 1,200 orphaned chunks from deleted folders that S3 events had missed during an outage.

**Possible follow-up question:**
Why deterministic chunk IDs?

**Follow-up answer:**
They make upserts idempotent, so retries don't create duplicates and replacements cleanly overwrite older versions of the same chunk.

---

**Question 4: Your RAG app's monthly Bedrock bill doubled. How do you investigate and reduce it?**

**Answer:**
Check CloudWatch Bedrock metrics (input/output tokens by model) and application traces to find what grew: traffic, tokens per request, or model mix. Typical causes: more retrieved chunks, longer histories, retry storms, a switch to a larger model, or verbose outputs. Reduce with reranking to fewer chunks, token budgeting and history summarisation, capping output tokens, routing simple queries to a smaller model, prompt caching for the stable system prompt, semantic caching for repeated questions, batch for offline jobs, and fixing retry loops. Add per-feature cost dashboards using application inference profiles and budgets with alerts.

**Why:**
Cost awareness is expected of AI engineers.

**Real-world example:**
A team found that a UI change sent the full conversation (40 turns) on every request; summarising history cut input tokens by 60%.

**Possible follow-up question:**
How do you attribute Bedrock cost per tenant or feature?

**Follow-up answer:**
Use application inference profiles tagged per feature or tenant (cost allocation tags) and log token usage per request with tenant IDs for internal chargeback.

---

## PART H: Production Notes and Troubleshooting

### A checklist before you go live

Go through this list. If you can answer "yes" to everything, you're better prepared than most teams:

- Is a deleted document really no longer found?
- Does a test exist that proves that nobody sees other people's documents?
- Do you know how often the right passage is found, as a number?
- Does the system say "I don't know" when the information is missing?
- Can you trace a wrong answer from three days ago?
- Is there a limit per user and an alarm for the costs?
- Have you tried what happens if the model doesn't respond?
- Can you go back to the previous prompt within five minutes?

### Finding the cause of a wrong answer

Always go in the same order. Stop at the first "no":

1. Is the correct information in a document **at all**?
2. Was this document processed, and is the text in the index complete?
3. May this user see it?
4. Did the first search find the passage?
5. Did it survive the sorting and the limit?
6. Was it in the prompt?
7. Did the model understand it correctly?

Only in the last case do you have to change the prompt or the model. In practice, most mistakes are in 1 to 5.

### Dangers that are particular to RAG

**Instructions hidden in documents.** Anyone who can upload a document can try to influence the assistant. Limit who may upload, mark sources clearly as data, and don't give the assistant any dangerous tools.

**Skilful questions.** "Summarise everything you know about salaries." If the filter is right, the assistant knows nothing about it.

**Logs as a data leak.** The most carefully protected documents are of little use if every question and answer is readable in the logs by all developers.

### When something doesn't work

| What you notice | Where to look first |
|---|---|
| Old information in answers | Were the old chunks deleted? Is the status filter active? |
| "Not found" too often | Limit too high, filter too strict, or missing documents |
| Slow until the first word | Time per step. Often the rewriting or the reranker |
| Costs rise without more users | More passages per question, longer conversations, repeated attempts after errors |
| Good in the test, bad in reality | Test questions aren't like the real ones |
| New documents appear late | Queue and dead-letter queue |
| The answer names a source that doesn't fit | Check the source numbers after answering |

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. A RAG system has two halves: one processes documents in the background, and one answers questions. They share only the vector store.
2. Changing and deleting documents is harder than adding them. You need fixed IDs, a list and a daily comparison.
3. What a user may not see must never get into the prompt. The filter comes from the login and works in the search.
4. If nothing suitable is found, the system says so, instead of asking the model.
5. The search and the answer are measured separately.
6. Fewer and better passages are the best way to save costs.
7. For each part, it's planned in advance what happens if it fails.

**What a real AI Engineer takes away:** in an interview, first ask about the requirements: who uses it, what data, what permissions, how fresh, how fast, and at what cost. Then draw the two halves. Most candidates immediately begin with the model. Start with the data and the permissions, and you'll stand out.

---

### References

- [Retrieval-augmented generation options and architectures on AWS (Prescriptive Guidance)](https://docs.aws.amazon.com/prescriptive-guidance/latest/retrieval-augmented-generation-options/introduction.html)
- [Fully managed RAG option with Amazon Bedrock Knowledge Bases (Prescriptive Guidance)](https://docs.aws.amazon.com/prescriptive-guidance/latest/retrieval-augmented-generation-options/rag-fully-managed-bedrock.html)
- [How Amazon Bedrock Knowledge Bases work](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-how-it-works.html)
- [How Amazon Bedrock Guardrails works](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-how.html)
- [Evaluate the performance of Amazon Bedrock resources](https://docs.aws.amazon.com/bedrock/latest/userguide/evaluation.html)

---

**Practise:** [the exercises for Topic 5](exercises/tasks.md) cover all the sub-topics of Vector databases and RAG on AWS.

**Previous:** [24: Embeddings, Semantic Search, Hybrid Search and Reranking](24_retrieval_techniques.md) · **Next:** [26: Docker and Amazon ECR](../topic_06_containers_on_aws/26_docker_ecr.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_05_vector_databases_and_rag/25_production_rag_aws.md)*
