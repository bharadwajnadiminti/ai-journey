# Topic 20: Production RAG Architecture on AWS

**Level 3: Vector Databases and RAG on AWS** · Topic 20 of 42 · Previous: [Topic 19: Retrieval Techniques](19-retrieval-techniques.md) · Next: [Topic 21: AWS Lambda](../level_4_ai_application_development/21-lambda.md)

---

## PART A: Topic Overview

### 1. What is production RAG?

A **production RAG system** is a Retrieval-Augmented Generation application that real users depend on: it ingests changing documents reliably, retrieves the right context securely for each user, generates grounded answers with citations, stays within latency and cost budgets, is monitored and evaluated continuously, and survives failures.

A demo RAG is "PDF → chunks → vectors → prompt" in a notebook. Production RAG adds: ingestion pipelines, access control, evaluation, guardrails, caching, observability, versioning, scaling, and cost control.

Analogy: a home kitchen vs a restaurant chain. Both cook the same dish, but the restaurant needs supply chains (ingestion), hygiene rules (security, guardrails), recipes everyone follows (versioned prompts), quality checks (evaluation), ordering systems (APIs), and a way to keep serving when one cook is sick (fault tolerance).

### 2. Why is it important for an AI engineer?

This is the job. Interviewers at product companies and GCCs ask "design a RAG system for X" constantly, and your first projects at work will likely be RAG. You need to explain every component, trade-off, failure mode and metric.

### 3. What problem does it solve?

| Demo problem | Production solution |
|---|---|
| Documents change; index goes stale | Event-driven incremental ingestion with deletes |
| Everyone sees everything | Identity-aware retrieval (filters/separate indexes) |
| Hallucinations | Grounding prompts, thresholds, guardrail grounding checks, citations |
| Unknown quality | Offline evaluation sets + online feedback + LLM-judge sampling |
| Slow responses | Streaming, caching, smaller models, lean context |
| Costs spike | Token budgets, caching, model routing, batch for offline work |
| Silent failures | Tracing, metrics, alarms, dashboards |
| Changes break things | Versioned prompts/indexes/configs, CI evaluation gates, canaries |

### 4. Where is it used?

Enterprise knowledge assistants, customer support, developer documentation bots, legal/contract Q&A, sales enablement, healthcare/insurance document assistants, agent knowledge tools.

### 5. Build options on AWS

| Option | Description | Best for |
|---|---|---|
| **Managed**: Bedrock Knowledge Bases + RetrieveAndGenerate | Ingestion, retrieval, generation managed | Fast delivery, standard needs |
| **Hybrid**: KB for ingestion/retrieval + your own generation/orchestration | Control over prompts, models, output format | Most production teams |
| **Custom**: your pipeline + OpenSearch/pgvector + Converse + LangGraph | Full control | Complex retrieval, special requirements |
| Packaged enterprise assistant | Amazon Q Business (managed assistant with connectors) | Business users who want a ready assistant, not a custom app |

### 6. Advantages and limitations of the custom path

| Advantages | Limitations |
|---|---|
| Full control over chunking, retrieval, prompts, models | More code and operations |
| Portable framework skills | You own ingestion reliability and scaling |
| Easier advanced techniques (multi-index, custom rerank) | Security and evaluation entirely on you |

### 7. When to choose what

| Situation | Choose |
|---|---|
| Small team, standard documents, quick launch | Knowledge Bases (managed or hybrid) |
| Data in Postgres with complex joins/permissions | Custom with Aurora pgvector |
| Search-heavy, huge corpus, hybrid at scale | Custom with OpenSearch (or KB on OpenSearch) |
| Business users want an assistant over SaaS tools, minimal engineering | Amazon Q Business |

---

## PART B: Important Concepts

### 1. Reference architecture layers

| Layer | Components (AWS) |
|---|---|
| Sources | S3, SharePoint, Confluence, databases, web |
| Ingestion | S3 events / EventBridge → SQS → Lambda or Step Functions; parsing (Textract, Bedrock Data Automation, FM parser); chunking; embedding (Titan); indexing |
| Storage | Raw docs in S3; vectors in OpenSearch / Aurora pgvector / S3 Vectors; metadata and ACLs in DynamoDB/Aurora |
| Retrieval | Query rewrite, filters, hybrid search, rerank, thresholds |
| Generation | Bedrock Converse/Stream with versioned prompts, guardrails, structured citations |
| API and auth | API Gateway or ALB, Cognito/IAM Identity Center/OIDC, WAF |
| Compute | Lambda (light, spiky), ECS Fargate (streaming, steady), EKS (platform teams) |
| State | Conversation history (DynamoDB), semantic cache, feedback |
| Observability | CloudWatch metrics/logs, X-Ray/OpenTelemetry traces, Bedrock invocation logs (careful), dashboards |
| Evaluation | Offline datasets in S3, Bedrock evaluations or RAGAS/DeepEval in CI, online sampling |
| Governance | IAM least privilege, KMS, VPC endpoints, guardrails, audit (CloudTrail) |

### 2. Ingestion pipeline requirements

| Requirement | How |
|---|---|
| Incremental | Content hash per chunk; process only changed docs |
| Deletes | Remove vectors when source docs are deleted (S3 delete events, sync reconciliation) |
| Idempotent | Deterministic chunk IDs (`doc_id#chunk_no`), upserts |
| Retry/DLQ | SQS with dead-letter queues; Step Functions retries |
| Metadata | doc_id, title, section, URL, version, ACL groups, tenant, language, updated_at, embedding model/version |
| Quality | Parsing checks (empty text, OCR confidence), chunk length stats |
| Versioning | New index version for chunking/model changes; alias switch |

### 3. Serving pipeline (request path)

1. Authenticate user → derive tenant, groups.
2. Load conversation state; rewrite query if follow-up.
3. Check semantic cache (scoped by tenant + doc version).
4. Retrieve (hybrid + filters) → rerank → threshold.
5. Build prompt from a versioned template with numbered sources.
6. Generate with guardrail; stream.
7. Validate citations (each cited source was provided).
8. Log trace (IDs, latencies, tokens, scores; not raw PII), return answer + citations.

### 4. Prompt design for grounded answers

- Instructions: answer only from sources; cite like `[2]`; say "I don't know" when sources don't contain the answer.
- Sources clearly delimited (XML-like tags), with IDs and titles.
- Put the question after the sources; keep system prompt stable (cacheable).
- Ask for structured output when the UI needs citations separately.

### 5. Quality metrics (offline and online)

| Stage | Metrics |
|---|---|
| Retrieval | Recall@k, MRR, context relevance |
| Generation | Faithfulness/groundedness, correctness, completeness, citation accuracy |
| Safety | Guardrail intervention rate, PII leakage tests |
| Product | Thumbs up/down, "not found" rate, escalation rate, resolution rate |
| Ops | p50/p95 latency, TTFT, error rate, throttles, tokens and cost per answer |

### 6. Caching layers

| Cache | What | Notes |
|---|---|---|
| Embedding cache | Query → vector | Exact-match, cheap win |
| Retrieval cache | Query + filters → chunk IDs | Invalidate on index updates |
| Semantic answer cache | Similar question → answer | Strict thresholds, tenant/version scoping, TTL |
| Prompt caching (Bedrock) | Stable prompt prefix | Lower latency/cost on supported models |

### 7. Multi-tenancy patterns

| Pattern | Isolation | Cost/ops |
|---|---|---|
| Shared index + tenant filter | Logical | Cheapest, needs rigorous filter enforcement |
| Index per tenant | Stronger | More indexes to manage |
| Knowledge base/collection/account per tenant | Strongest | Highest overhead; for regulated/enterprise tenants |

(Covered deeply in Topic 39.)

### 8. Cost model of a RAG request

Cost per answer ≈ query embedding + retrieval (store cost amortised) + rerank + **LLM input tokens (system prompt + history + chunks + question)** + **LLM output tokens** + guardrail text units.

Example: 5 chunks × 400 tokens + 600 tokens of prompt/history = 2,600 input tokens + 300 output tokens per answer. At 100,000 answers/month, input tokens dominate, so **fewer, better chunks (via reranking) are the main cost lever**, then model choice and caching.

### 9. Failure modes checklist

| Failure | Symptom | Mitigation |
|---|---|---|
| Stale index | Old answers | Event-driven sync, freshness metric |
| Missing deletes | Deleted docs still cited | Delete handling + reconciliation job |
| ACL leak | Users see restricted content | Server-side filters, tests, separate indexes |
| Retrieval miss | "I don't know" or hallucination | Hybrid, rerank, chunking fixes |
| Context overflow | Truncation/validation errors | Token budgeting |
| Model throttling | 429s | Backoff, cross-Region profiles, quotas |
| Prompt injection via docs | Weird instructions followed | Guardrails, source trust, instruction hierarchy |

### 10. Comparison: managed KB vs custom pipeline

| | Bedrock KB | Custom |
|---|---|---|
| Ingestion | Managed sync, connectors | Your Lambdas/Step Functions |
| Retrieval features | Hybrid (store-dependent), rerank, filters, decomposition | Anything you code |
| Generation | RetrieveAndGenerate or your own | Your own |
| Evaluation | Bedrock RAG evaluation | Bedrock evaluation or open-source |
| Time to production | Fast | Slower |

---

## PART C: Visual Learning

> Official diagrams are on the linked pages; diagrams here are Mermaid.

### Diagram 1: End-to-end production RAG

```mermaid
flowchart TB
    subgraph INGEST["Ingestion"]
        SRC["S3 / SharePoint / Confluence"] -->|"events"| EB["EventBridge"] --> Q["SQS (+DLQ)"]
        Q --> SF["Step Functions: parse → chunk → embed → upsert/delete"]
        SF --> PAR["Textract / Bedrock Data Automation"]
        SF --> EMB["Titan Embeddings"]
        SF --> VS["Vector store (OpenSearch / Aurora / S3 Vectors)"]
        SF --> META["DynamoDB: doc registry, hashes, ACLs, versions"]
    end
    subgraph SERVE["Serving"]
        U["User"] --> WAF["WAF"] --> APIGW["API Gateway / ALB"]
        APIGW --> AUTH["Cognito / OIDC"]
        APIGW --> APP["FastAPI on ECS (or Lambda)"]
        APP --> HIST["DynamoDB: chat history, feedback"]
        APP --> CACHE["Semantic cache"]
        APP --> VS
        APP --> RR["Reranker"]
        APP --> FM["Bedrock Converse + Guardrail"]
    end
    subgraph OPS["Operations"]
        APP -.traces/metrics.-> CW["CloudWatch / X-Ray"]
        EVAL["CI evaluation (S3 datasets)"] -.gates.-> APP
    end
```

Official reference: [Retrieval-augmented generation options and architectures on AWS (Prescriptive Guidance)](https://docs.aws.amazon.com/prescriptive-guidance/latest/retrieval-augmented-generation-options/introduction.html)

**Explanation:** ingestion and serving are separate pipelines sharing the vector store and metadata registry; operations wrap both with observability and evaluation gates.

### Diagram 2: Request lifecycle with budgets

```mermaid
sequenceDiagram
    participant U as User
    participant A as API (FastAPI)
    participant R as Retrieval
    participant G as Bedrock (Converse + Guardrail)
    U->>A: question (JWT)
    A->>A: auth → tenant/groups; rewrite if follow-up (≤ 400 ms)
    A->>R: hybrid search + filters (≤ 150 ms)
    R-->>A: 40 candidates
    A->>R: rerank → 5 (≤ 400 ms)
    A->>G: prompt v12 + 5 sources (stream)
    G-->>U: first tokens (TTFT ≤ 1.5 s)
    G-->>A: done + usage
    A->>A: validate citations, log trace, store history
```

Official reference: [Fully managed RAG option with Amazon Bedrock Knowledge Bases (Prescriptive Guidance)](https://docs.aws.amazon.com/prescriptive-guidance/latest/retrieval-augmented-generation-options/rag-fully-managed-bedrock.html)

**Explanation:** each stage has a latency budget; streaming makes the first tokens arrive while generation continues.

---

## PART D: AI Engineering Use Case

### Business problem

A large Indian bank wants an internal "Policy Copilot" for 40,000 employees across branches: answers about HR, credit, KYC and compliance circulars, with citations, strictly by role (branch staff vs credit officers vs compliance), updated within 1 hour of new circulars, data in India (ap-south-1), p95 TTFT under 2 seconds, budget-capped.

### Services involved

S3 (circulars), EventBridge, SQS, Step Functions, Textract, Titan Embeddings, OpenSearch Serverless (hybrid, NextGen), DynamoDB (registry, history, feedback), ECS Fargate (FastAPI), ALB + WAF, IAM Identity Center/OIDC via Cognito, Bedrock Converse (in-Region model or approved geography profile), Bedrock Guardrails, CloudWatch, X-Ray, KMS, VPC endpoints. Reranker self-hosted on SageMaker in ap-south-1 (since Bedrock rerankers aren't offered there).

### Architecture

(As in Diagram 1, with all services in ap-south-1 and private connectivity.)

### Flow

1. Compliance uploads a circular to S3 with metadata (`audience=credit,compliance`, `effective_date`).
2. EventBridge → SQS → Step Functions: Textract (scanned PDFs) → structure-aware chunking → embed → upsert into OpenSearch with ACL fields; registry updated; older version marked superseded.
3. Employee asks a question in the portal; API derives role from OIDC claims; rewrite → hybrid search with `audience` filter and `status=active` → self-hosted rerank → Converse with guardrail (PII, denied topics like legal advice to customers, grounding check) → streamed answer with citations and effective dates.
4. Feedback stored; weekly evaluation over a 400-question set; CI blocks prompt/config changes that drop faithfulness or recall.

### Why this design

Event-driven ingestion meets 1-hour freshness; ACL filters enforce roles; in-Region services satisfy data residency; hybrid + rerank handle circular numbers and paraphrases; guardrails and grounding reduce risk; evaluation gates prevent regressions.

### Failure handling

| Failure | Handling |
|---|---|
| Textract fails on a file | Retry, DLQ, alert compliance team; doc marked "not indexed" |
| Model throttling | Retries with jitter; quota increases; smaller model fallback for simple queries |
| Reranker endpoint down | Fallback to fused ranking; alarm |
| Superseded circular still retrieved | `status=active` filter + reconciliation job |
| Budget exceeded | Per-user rate limits; alarms; route to smaller model |

### Security and performance

VPC endpoints for Bedrock, S3, OpenSearch, DynamoDB; KMS customer managed keys; no raw prompts in logs (hashed IDs + metadata); WAF rate limits; prompt caching for the system prompt; streaming via ALB → ECS.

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
            inferenceConfig={"maxTokens": 600, "temperature": 0},
            guardrailConfig={"guardrailIdentifier": settings.GR_ID, "guardrailVersion": settings.GR_VER})
        for ev in resp["stream"]:
            if "contentBlockDelta" in ev:
                yield ev["contentBlockDelta"]["delta"].get("text", "")
            elif "metadata" in ev:
                log.info({"trace_id": trace_id, "user": user["id_hash"], "chunks": [c["id"] for c in top],
                          "usage": ev["metadata"]["usage"], "ms": int((time.time() - t0) * 1000)})
    return StreamingResponse(stream(), media_type="text/plain", headers={"X-Trace-Id": trace_id})
```

(Helper functions come from Topics 17–19; `settings` holds versioned model, prompt and guardrail IDs.)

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

Package FastAPI with `uvicorn`/`gunicorn` in a slim Python image; run on ECS Fargate behind ALB for streaming; ingestion steps as Lambda functions (or Fargate tasks for heavy parsing) orchestrated by Step Functions (Topics 21–27).

---

## PART F: Practical Implementation

> **⚠️ BILLABLE:** a full production stack (OpenSearch/Aurora, ECS, ALB, NAT gateways, Step Functions, SageMaker endpoints) costs real money every hour. For learning, build the **"mini-production" version** below with local pgvector or a short-lived vector store, run the API locally, and only deploy to AWS briefly. Tear down the same day.

### 1. Prerequisites

Topics 11–19 labs; Docker; a sample corpus (public documents, e.g. AWS whitepapers you download, or your own notes, never confidential data).

### 2. Mini-production build plan

1. **Ingestion script**: S3 (or local folder) → parse → structure-aware chunks → Titan embeddings → upsert into pgvector with metadata (`doc_id`, `section`, `version`, `audience`, `hash`).
2. **Retrieval module**: hybrid (pgvector + full-text, RRF) + optional rerank + threshold.
3. **Generation module**: grounded prompt, Converse streaming, guardrail, citation check.
4. **API**: FastAPI `/ask` with a fake auth dependency that sets `audience`.
5. **Evaluation**: 30–50 labelled questions; script computing recall@5, citation accuracy and judge-scored faithfulness.
6. **Observability**: structured JSON logs per request (trace ID, chunk IDs, token usage, latencies).
7. **Change test**: change chunk size or prompt; re-run evaluation; compare.

### 3. Console (when deploying briefly)

Bedrock (model, guardrail), OpenSearch/Aurora (vector store), ECS (service), CloudWatch dashboards for latency, errors, tokens.

### 4. CLI checks

```powershell
aws bedrock list-guardrails --profile learn --region ap-south-1
aws logs tail /ecs/rag-api --follow --profile learn --region ap-south-1
aws cloudwatch get-metric-statistics --namespace AWS/Bedrock --metric-name InputTokenCount `
  --dimensions Name=ModelId,Value=<model-id> --start-time 2026-12-22T00:00:00Z --end-time 2026-12-22T23:59:59Z `
  --period 3600 --statistics Sum --profile learn --region ap-south-1
```

### 5. Project structure

```
policy-copilot/
├── ingestion/
│   ├── parse.py  chunk.py  embed.py  upsert.py  pipeline.py
├── app/
│   ├── main.py            # FastAPI
│   ├── auth.py            # JWT verification → user context
│   ├── retrieval.py       # hybrid, rerank, thresholds
│   ├── generation.py      # prompts (versioned), converse stream, citations
│   └── settings.py        # model IDs, prompt version, guardrail ID (env/Parameter Store)
├── prompts/answer_v1.txt
├── eval/cases.jsonl  eval/run_eval.py
├── tests/                 # unit tests: chunking, filters, citation checks
├── Dockerfile
└── infra/                 # IaC later (Topic 41)
```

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
| Notebook pipeline | Event-driven ingestion with retries/DLQ |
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
Improve retrieval first (hybrid search, reranking, better chunking, filters) because missing context causes most hallucinations. Use a grounded prompt that restricts answers to provided sources, requires citations and allows "I don't know". Apply relevance thresholds so weak evidence leads to a refusal, not a guess. Add guardrail contextual grounding checks to block ungrounded responses, validate citations programmatically, use low temperature, and measure faithfulness continuously with evaluation datasets and sampled LLM-judge reviews of production traffic.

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
Event-driven ingestion from S3 events or connector syncs, with a document registry (DynamoDB) storing doc ID, version, content hashes and status. On change, re-chunk and upsert only changed chunks with deterministic IDs; on delete or supersede, remove or mark vectors inactive and filter on status. Use SQS with DLQs and Step Functions retries for reliability, a periodic reconciliation job comparing the source inventory with the index, and freshness metrics (time from upload to searchable) with alarms. For chunking or embedding model changes, build a new index version and switch an alias after evaluation.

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

### Production recommendations

- Separate, reliable ingestion with registry, deletes, reconciliation and freshness SLOs.
- Identity-aware retrieval; hybrid + rerank + thresholds.
- Versioned prompts, models, guardrails and index versions, all in config.
- Evaluation gates in CI; online feedback and sampling.
- Streaming, caching, token budgets, model routing.
- Observability with trace IDs; PII-aware logs; dashboards for quality, latency, cost.

### Security vulnerabilities

| Risk | Prevention |
|---|---|
| ACL bypass | Server-side filters, tests, separate indexes for sensitive data |
| Indirect prompt injection in documents | Guardrails, source allow-lists, instruction hierarchy, output checks |
| Data exfiltration via answers | PII filters, denied topics, rate limits |
| Over-privileged components | Separate least-privilege roles |
| Sensitive logs | Hash IDs, avoid raw prompts, restricted log access, retention |

### Performance and scalability

Stateless API scales horizontally; vector store sized for QPS; parallel retrieval; streaming; prompt caching; queue-based ingestion absorbs bursts.

### Common mistakes

No delete handling; trusting client-side filters; no evaluation set; too many chunks; ignoring Region availability; NAT costs from not using VPC endpoints.

### Troubleshooting

| Symptom | First place to look |
|---|---|
| Wrong answer | Trace: were the right chunks retrieved? Ranked? Included? |
| "I don't know" too often | Thresholds, retrieval recall, filters too strict |
| Slow TTFT | Rewrite step, rerank latency, prompt size, model |
| Stale answers | Registry/freshness metrics, sync failures in DLQ |

### Cost optimisation and fault tolerance

Multi-AZ by default for managed services; retries with jitter; fallbacks (skip rerank, smaller model); budget alarms; reserved capacity only for proven steady load.

---

## PART I: Quick Revision

**Important points**

1. Production RAG = reliable ingestion + secure retrieval + grounded generation + evaluation + observability + cost control.
2. Ingestion: event-driven, incremental, idempotent, handles deletes, versioned indexes.
3. Retrieval: identity filters, hybrid, rerank, thresholds.
4. Generation: versioned grounded prompts, citations, guardrails, streaming.
5. Quality: offline eval gates + online feedback; measure retrieval and generation separately.
6. Cost: fewer better chunks, model routing, caching, budgets.

**Key terminology:** ingestion pipeline, document registry, reconciliation, ACL filters, grounded prompt, citation validation, relevance threshold, semantic cache, prompt caching, evaluation gate, trace ID, token budget.

**Interview concepts:** RAG system design, hallucination reduction, freshness/consistency, cost investigation.

**Real-world takeaway:** the model is the easy part; data pipelines, security and evaluation make RAG production-grade.

**Common mistakes:** stale/deleted docs, client-side filters, no evaluation, oversized prompts.

**Production considerations:** versioning, gates, observability, least privilege, data residency.

**Next topic:** [Topic 21: AWS Lambda](../level_4_ai_application_development/21-lambda.md) (Level 4: AI Application Development)

---

### References

- [Retrieval-augmented generation options and architectures on AWS (Prescriptive Guidance)](https://docs.aws.amazon.com/prescriptive-guidance/latest/retrieval-augmented-generation-options/introduction.html)
- [Fully managed RAG option with Amazon Bedrock Knowledge Bases (Prescriptive Guidance)](https://docs.aws.amazon.com/prescriptive-guidance/latest/retrieval-augmented-generation-options/rag-fully-managed-bedrock.html)
- [How Amazon Bedrock Knowledge Bases work](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-how-it-works.html)
- [How Amazon Bedrock Guardrails works](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-how.html)
- [Evaluate the performance of Amazon Bedrock resources](https://docs.aws.amazon.com/bedrock/latest/userguide/evaluation.html)
