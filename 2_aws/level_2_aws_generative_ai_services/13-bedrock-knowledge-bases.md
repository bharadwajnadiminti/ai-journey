# Topic 13: Amazon Bedrock Knowledge Bases

**Level 2: AWS Generative AI Services** · Topic 13 of 42 · Previous: [Topic 12: Titan Embeddings](12-bedrock-embeddings.md) · Next: [Topic 14: Bedrock Agents](14-bedrock-agents.md)

---

## PART A: Topic Overview

### 1. What are Bedrock Knowledge Bases?

**Amazon Bedrock Knowledge Bases** is a fully managed **RAG (Retrieval-Augmented Generation)** service. You point it at your data (S3, web pages, Confluence, SharePoint, Salesforce, or custom sources), choose an embedding model and a vector store, and it handles parsing, chunking, embedding, indexing and syncing. At query time it retrieves relevant chunks and, if you want, generates an answer with **citations** using a foundation model.

Analogy: a librarian service. You hand over your documents; the librarian reads them, writes index cards (chunks + embeddings), files them (vector store), keeps the cards updated when documents change (sync), and when you ask a question, brings back the right pages (Retrieve) or writes you a short answer with page references (RetrieveAndGenerate).

### 2. Why is it important for an AI engineer?

"Chat with your company documents" is the most common enterprise GenAI project, and Knowledge Bases is AWS's managed way to build it. You need to know how it works, how to tune it, when it's enough, and when to build custom RAG instead.

### 3. What problem does it solve?

| DIY RAG pain | Knowledge Bases answer |
|---|---|
| Writing parsers for PDFs, Word, HTML, tables | Built-in parsing, plus foundation-model or Bedrock Data Automation parsing for complex documents |
| Choosing and coding chunking | Default, fixed-size, hierarchical, semantic, no chunking, or custom Lambda |
| Embedding pipeline with retries and throttling | Managed ingestion jobs |
| Keeping index in sync with changing documents | Incremental sync; direct document ingestion API |
| Building retrieval + prompt + citations | `Retrieve` and `RetrieveAndGenerate` APIs |
| Filtering by department or document type | Metadata filtering |
| Precision problems | Hybrid search (supported stores), reranking, query decomposition |

### 4. Where is it used?

Internal policy assistants, customer support over help-centre articles, technical documentation search, contract Q&A, sales enablement, and as the knowledge tool for Bedrock Agents.

### 5. Why do organisations choose it?

Fast time to production, AWS security controls, managed sync, built-in citations, integration with Agents and Guardrails, and choice of vector store.

### 6. Advantages and limitations

| Advantages | Limitations |
|---|---|
| Days instead of weeks to a working RAG system | Less control over every retrieval step than custom code |
| Managed parsing, chunking, embedding, sync | Chunking/embedding changes may require re-creating the data source and re-syncing |
| Citations out of the box | Some features depend on vector store type (e.g. hybrid search) |
| Metadata filtering, reranking, query decomposition | Costs: vector store (OpenSearch Serverless Classic collections bill a minimum capacity even when idle), embeddings, generation |
| Works with Agents and Guardrails | Connector limits and quotas (file size, number of files, sync frequency) |

### 7. When to use Knowledge Bases vs custom RAG

| Situation | Choose |
|---|---|
| Standard document Q&A, small team, need speed | **Knowledge Bases** |
| Need retrieval only, own prompt and model logic | KB **Retrieve** API + your own Converse call |
| Highly custom retrieval (multi-index fusion, custom scoring, complex graph logic) | Custom RAG with LangChain/LangGraph + OpenSearch/pgvector (Topics 17–20) |
| Questions over structured data (warehouse tables) | KB structured data store (natural language to SQL over Redshift), or custom text-to-SQL |
| Relationship-heavy questions | GraphRAG with Neptune Analytics as the vector store |

---

## PART B: Important Concepts

### 1. Components

| Component | What it is |
|---|---|
| **Knowledge base** | The top-level resource: embedding model + vector store config + IAM service role |
| **Data source** | Where documents come from (S3 bucket/prefix, web crawler, Confluence, SharePoint, Salesforce, custom) with parsing and chunking settings |
| **Ingestion job (sync)** | Reads the data source, parses, chunks, embeds, writes to vector store; incremental for changed content |
| **Direct ingestion** | `IngestKnowledgeBaseDocuments` API to add/update documents immediately (e.g. custom data sources) |
| **Vector store** | Where vectors + text + metadata live |
| **Service role** | IAM role Bedrock assumes to read data, call the embedding model and write to the vector store |

### 2. Supported vector stores

| Vector store | Notes |
|---|---|
| Amazon OpenSearch Serverless | Can be created automatically ("quick create"); supports hybrid search |
| Amazon OpenSearch Service managed clusters | Use an existing domain |
| Amazon S3 Vectors | Low-cost, serverless vector storage; good for large, less latency-sensitive corpora |
| Amazon Aurora PostgreSQL (pgvector) | Use your existing Postgres skills; supports hybrid search |
| Amazon Neptune Analytics | GraphRAG (entities and relationships) |
| Pinecone, Redis Enterprise Cloud, MongoDB Atlas | Third-party stores; credentials in Secrets Manager |

Check the docs for which features (hybrid search, filtering operators) each store supports.

### 3. Parsing options

| Option | Use for |
|---|---|
| Default parser | Plain text extraction from common formats |
| Foundation model as parser | Complex PDFs with tables, charts, images (a multimodal model interprets pages) |
| Bedrock Data Automation | Managed multimodal document/media processing |

Advanced parsing costs more (model or BDA usage), so use it where documents need it.

### 4. Chunking options

| Strategy | Behaviour | When |
|---|---|---|
| Default | ~300-token chunks respecting sentence boundaries | Quick start |
| Fixed-size | You set max tokens and overlap % | Uniform documents |
| Hierarchical | Small child chunks for search, larger parent chunks returned for context | Long structured documents (manuals, policies) |
| Semantic | Splits by meaning using embeddings (buffer size, breakpoint threshold) | Documents with topic shifts |
| No chunking | Each file is one chunk | Pre-chunked files (e.g. one FAQ per file) |
| Custom (Lambda transformation) | Your Lambda chunks or enriches content | Special formats or business rules |

Chunking is set on the **data source** at creation; changing it means a new data source and re-sync.

### 5. Metadata

For S3 data sources, put a sidecar file next to each document: `policy-leave.pdf.metadata.json`

```json
{"metadataAttributes": {"department": "hr", "country": "IN", "year": 2026}}
```

At query time filter with operators like `equals`, `notEquals`, `in`, `greaterThan`, `startsWith` (store-dependent), combined with `andAll` / `orAll`. Connectors like Confluence and SharePoint auto-detect some metadata fields.

### 6. Query APIs (`bedrock-agent-runtime`)

| API | Returns | Use when |
|---|---|---|
| `Retrieve` | Chunks with text, score, source location, metadata | You build the prompt and call the model yourself |
| `RetrieveAndGenerate` | Generated answer + citations (+ session ID for follow-ups) | Fastest path to an answer |
| `RetrieveAndGenerateStream` | Streamed answer + citations | Chat UX |

Retrieval configuration options include `numberOfResults`, `overrideSearchType` (`HYBRID` or `SEMANTIC` on supported stores), `filter`, reranking configuration, and (for RetrieveAndGenerate) prompt template, model, inference config, guardrail, and query decomposition.

### 7. Advanced retrieval features

| Feature | What it does |
|---|---|
| Hybrid search | Combines keyword and vector search (good for codes, names) |
| Reranking | Re-scores retrieved results with a reranker model for better precision |
| Query decomposition | Breaks complex questions into sub-queries |
| Custom prompt template | Control answer style, citations, refusals (`$search_results$` placeholder) |
| Session context | RetrieveAndGenerate `sessionId` keeps conversation context |
| Guardrails | Apply a guardrail to generated answers |

### 8. Structured and graph knowledge bases

- **Structured data store**: connect Redshift (and Glue Data Catalog tables via Redshift); the KB converts natural language to SQL and can return results or generate answers.
- **GraphRAG**: with Neptune Analytics, Bedrock builds a graph of entities/relationships from your documents to improve answers that connect facts across documents.

### 9. Cost model

| Component | Cost |
|---|---|
| Embeddings during ingestion | Per token |
| Advanced parsing | Model or BDA usage |
| Vector store | OpenSearch Serverless OCUs + storage (Classic: minimum OCUs always billed; NextGen: compute can scale to zero when idle), S3 Vectors storage/query, Aurora instance/ACU |
| RetrieveAndGenerate | The generation model's tokens (+ reranking model if used) |
| Guardrails | Per text unit evaluated |

OpenSearch Serverless now has two architectures: **Classic** collections bill a minimum number of OCUs every hour even when idle, while **NextGen** collections (the console default since late 2026) scale compute to zero after about 10 idle minutes, leaving only storage billed. Check which generation your knowledge base's collection uses, **delete labs promptly**, or choose S3 Vectors for low-cost experiments.

### 10. Comparison: Knowledge Bases vs custom RAG

| | Knowledge Bases | Custom RAG |
|---|---|---|
| Time to build | Hours–days | Weeks |
| Control | Configurable | Total |
| Maintenance | AWS manages pipeline | You maintain code |
| Evaluation | Bedrock RAG evaluation available | Your own (RAGAS etc.) or Bedrock evaluation |
| Lock-in | Bedrock APIs | Framework-level portability |

---

## PART C: Visual Learning

> Official diagrams are on the linked pages; diagrams here are Mermaid.

### Diagram 1: Ingestion and query

```mermaid
flowchart TB
    subgraph ING["Ingestion (StartIngestionJob / sync)"]
        DS["Data source<br/>S3 / Web / Confluence / SharePoint / Salesforce / custom"] --> PA["Parse<br/>(default / FM parser / BDA)"]
        PA --> CH["Chunk<br/>(default / fixed / hierarchical / semantic / Lambda)"]
        CH --> EM["Embed<br/>(Titan / Cohere / Nova)"]
        EM --> VS["Vector store<br/>(OpenSearch Serverless / S3 Vectors / Aurora / Neptune / ...)"]
    end
    subgraph QRY["Query"]
        Q["Question + filters"] --> R["Retrieve<br/>(semantic or hybrid, rerank)"]
        VS --> R
        R --> G["Generate with FM<br/>(prompt template + guardrail)"]
        G --> A["Answer + citations"]
    end
```

Official reference: [How Amazon Bedrock Knowledge Bases work](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-how-it-works.html)

**Explanation:** ingestion happens when you sync; query time is either Retrieve (you generate) or RetrieveAndGenerate (Bedrock generates with citations).

### Diagram 2: Hierarchical chunking

```mermaid
flowchart LR
    P1["Parent chunk (~1,500 tokens)<br/>Section 4: Leave policy"] --> C1["Child ~300: annual leave days"]
    P1 --> C2["Child ~300: carry-forward rules"]
    P1 --> C3["Child ~300: leave encashment"]
    Q["Query: 'can I carry forward leave?'"] -.matches.-> C2
    C2 -.returns parent for context.-> P1
```

Official reference: [How content chunking works for knowledge bases](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-chunking.html)

**Explanation:** search runs on small, precise child chunks, but the model receives the larger parent, so it sees enough context to answer well.

---

## PART D: AI Engineering Use Case

### Business problem

An IT services company has 15,000 internal documents (S3 and Confluence): HR policies per country, security standards, project templates. Employees should get accurate answers with citations, only from documents for their country and role.

### Services involved

Bedrock Knowledge Bases (two data sources: S3 and Confluence), Titan Text Embeddings V2, OpenSearch Serverless (hybrid search), Cohere/Amazon reranker, Bedrock Guardrails, Lambda + API Gateway (or FastAPI on ECS), Cognito for identity, EventBridge for scheduled syncs, Secrets Manager (Confluence credentials).

### Architecture

```mermaid
flowchart TB
    S3["S3: policies + .metadata.json"] --> KB["Knowledge Base"]
    CF["Confluence (OAuth via Secrets Manager)"] --> KB
    EB["EventBridge: nightly sync"] -->|"StartIngestionJob"| KB
    KB --> AOSS["OpenSearch Serverless index"]
    U["Employee (Cognito JWT: country, role)"] --> API["API (Lambda)"]
    API -->|"RetrieveAndGenerate<br/>filter: country = user.country<br/>hybrid + rerank + guardrail"| KB
    KB --> FM["Bedrock FM"]
    API --> U
```

### Flow

1. Policies uploaded with metadata (`country`, `audience`, `version`); Confluence synced nightly.
2. User signs in (Cognito). API reads `country` and `role` from the verified token, never from the request body.
3. API calls RetrieveAndGenerate with a metadata filter, hybrid search, 20 candidates reranked to 5, a custom prompt ("answer only from sources, say you don't know otherwise"), and a guardrail.
4. Answer and citations (S3 URIs / Confluence URLs) returned; UI shows source links.

### Why this design

Managed ingestion for two sources; metadata filter enforces document-level access; hybrid search catches policy codes like "SEC-104"; reranking improves precision; guardrail blocks off-topic or sensitive outputs.

### Failure handling

| Failure | Handling |
|---|---|
| Sync job fails for some files | Check ingestion job statistics/failure reasons; fix files; re-sync |
| Answer not grounded | Custom prompt with refusal; evaluate with Bedrock RAG evaluation |
| Confluence token expired | Secrets Manager rotation; alarm on sync failures |
| Throttling at peak | Retries, cross-Region profile for generation model, quotas |

### Security and performance

Service role scoped to the specific bucket/prefix, embedding model ARN and collection; OpenSearch Serverless encryption + network policies; filters derived from the identity token; guardrail with PII filters; CloudTrail on KB APIs.

---

## PART E: Integration with AI Engineering Technologies

### boto3: Retrieve (you generate)

```python
import boto3

s = boto3.Session(profile_name="learn", region_name="ap-south-1")
kb_rt = s.client("bedrock-agent-runtime")
rt = s.client("bedrock-runtime")
KB_ID = "<knowledge-base-id>"
MODEL_ID = "<model-or-inference-profile-id>"

def retrieve(question: str, country: str, k: int = 5):
    r = kb_rt.retrieve(
        knowledgeBaseId=KB_ID,
        retrievalQuery={"text": question},
        retrievalConfiguration={"vectorSearchConfiguration": {
            "numberOfResults": k,
            "filter": {"equals": {"key": "country", "value": country}},
        }},
    )
    return r["retrievalResults"]

def answer(question: str, country: str) -> str:
    chunks = retrieve(question, country)
    context = "\n\n".join(f"[{i+1}] {c['content']['text']}" for i, c in enumerate(chunks))
    prompt = (f"Answer using only the sources below and cite them like [1]. "
              f"If the answer isn't there, say you don't know.\n\n{context}\n\nQuestion: {question}")
    r = rt.converse(modelId=MODEL_ID,
                    messages=[{"role": "user", "content": [{"text": prompt}]}],
                    inferenceConfig={"maxTokens": 500, "temperature": 0})
    return r["output"]["message"]["content"][0]["text"]
```

### boto3: RetrieveAndGenerate (Bedrock generates)

```python
model_arn = "arn:aws:bedrock:ap-south-1::foundation-model/<model-id>"   # or an inference profile ARN
r = kb_rt.retrieve_and_generate(
    input={"text": "How many days of annual leave do I get?"},
    retrieveAndGenerateConfiguration={
        "type": "KNOWLEDGE_BASE",
        "knowledgeBaseConfiguration": {
            "knowledgeBaseId": KB_ID,
            "modelArn": model_arn,
            "retrievalConfiguration": {"vectorSearchConfiguration": {
                "numberOfResults": 5,
                "filter": {"equals": {"key": "country", "value": "IN"}}}},
        },
    },
)
print(r["output"]["text"])
for c in r["citations"]:
    for ref in c["retrievedReferences"]:
        print("-", ref["location"])
session_id = r["sessionId"]   # pass as sessionId=... for follow-up questions
```

### boto3: start a sync

```python
agent = s.client("bedrock-agent")
job = agent.start_ingestion_job(knowledgeBaseId=KB_ID, dataSourceId="<data-source-id>")
print(job["ingestionJob"]["status"])
```

### FastAPI

```python
from fastapi import FastAPI, Depends
from pydantic import BaseModel

app = FastAPI()

class Q(BaseModel):
    question: str

def current_user():
    # In production: verify the JWT (Cognito) and read claims. Never trust client-sent country.
    return {"country": "IN"}

@app.post("/ask")
def ask(q: Q, user=Depends(current_user)):
    return {"answer": answer(q.question, user["country"])}
```

### LangChain

```python
from langchain_aws import AmazonKnowledgeBasesRetriever, ChatBedrockConverse
from langchain_core.prompts import ChatPromptTemplate

retriever = AmazonKnowledgeBasesRetriever(
    knowledge_base_id=KB_ID, region_name="ap-south-1",
    retrieval_config={"vectorSearchConfiguration": {"numberOfResults": 5}})
llm = ChatBedrockConverse(model=MODEL_ID, region_name="ap-south-1", temperature=0)
prompt = ChatPromptTemplate.from_template("Use only this context:\n{context}\n\nQuestion: {q}")
docs = retriever.invoke("leave carry forward")
print(llm.invoke(prompt.format(context="\n".join(d.page_content for d in docs), q="Can I carry forward leave?")).content)
```

### LangGraph

Use the KB retriever as a tool or node; add a "grade documents" node and a "rewrite query" node for corrective RAG; route to "I don't know" when grades are low.

### Agents

Bedrock Agents can attach a knowledge base directly (Topic 14); AgentCore/Strands agents can call `Retrieve` as a tool.

### Docker / compute

KB querying is just API calls: Lambda or a small Fargate service is enough.

---

## PART F: Practical Implementation

> **⚠️ BILLABLE:** an OpenSearch Serverless **Classic** collection has a minimum capacity charge per hour even when idle, which can add up to thousands of rupees a month. **NextGen** collections scale compute to zero when idle but still bill storage, and the first request after idling takes about 10 seconds. For learning, prefer **S3 Vectors** as the vector store, and **delete the knowledge base and vector store the same day** if you use OpenSearch Serverless. Embedding and generation calls are cheap for a few documents.

### 1. Prerequisites

SSO admin profile for setup; embedding model and a generation model available in your Region; an S3 bucket with 3–5 small PDFs or text files (no confidential data).

### 2. Console steps

1. S3: create `kb-lab-<account>-aps1`, upload documents; optionally add `file.pdf.metadata.json` sidecars.
2. Bedrock → **Knowledge Bases** → Create → *Knowledge Base with vector store*.
3. Name it, let Bedrock **create a new service role**.
4. Data source: S3 → choose bucket. Parsing: default. Chunking: default (try hierarchical in a second KB later).
5. Embedding model: Titan Text Embeddings V2 (1,024 dims).
6. Vector store: **S3 Vectors** (quick create) for low cost, or OpenSearch Serverless quick create.
7. Create → open the data source → **Sync**. Wait until complete; check the sync history for failures.
8. **Test knowledge base** panel: ask a question; toggle "Generate responses"; inspect citations and retrieved chunks.

### 3. CLI

```powershell
aws bedrock-agent list-knowledge-bases --profile learn --region ap-south-1
aws bedrock-agent start-ingestion-job --knowledge-base-id <KB_ID> --data-source-id <DS_ID> --profile learn --region ap-south-1
aws bedrock-agent-runtime retrieve --knowledge-base-id <KB_ID> `
  --retrieval-query '{\"text\":\"leave policy\"}' --profile learn --region ap-south-1
```

### 4. Project structure

```
kb-lab/
├── docs/                    # sample files + .metadata.json sidecars
├── sync.py                  # start ingestion job, poll status
├── retrieve_only.py         # Retrieve + own Converse prompt
├── rag_managed.py           # RetrieveAndGenerate with citations
├── eval_questions.jsonl     # question, expected source
└── api.py                   # FastAPI /ask
```

### 5. IAM

Caller (app) permissions:

```json
{
  "Effect": "Allow",
  "Action": ["bedrock:Retrieve", "bedrock:RetrieveAndGenerate"],
  "Resource": "arn:aws:bedrock:ap-south-1:<ACCOUNT_ID>:knowledge-base/<KB_ID>"
}
```

Plus `bedrock:InvokeModel` on the generation model (for RetrieveAndGenerate or your own Converse call). The KB **service role** needs `s3:GetObject`/`s3:ListBucket` on the data bucket, `bedrock:InvokeModel` on the embedding model, and access to the vector store (e.g. `aoss:APIAccessAll` on the collection, or S3 Vectors permissions). The console creates it for you; review it.

### 6. Network

Use VPC interface endpoints for `bedrock-agent-runtime` and `bedrock-runtime` from private subnets. OpenSearch Serverless collections can be restricted with network policies and VPC endpoints.

### 7. Security best practices

- Derive filters from authenticated identity.
- Separate KBs (or strict filters) per tenant/sensitivity.
- KMS encryption for data source, vector store and transient ingestion data.
- Guardrails on generated answers.
- Review what's in the bucket: anything ingested can be retrieved.

### 8. Common errors

| Error | Cause | Fix |
|---|---|---|
| Sync completes with failed documents | Unsupported format, file too large, metadata JSON invalid | Check sync failure details; fix files |
| `AccessDeniedException` on Retrieve | Caller lacks `bedrock:Retrieve` | Add permission on KB ARN |
| Ingestion fails writing to store | Service role lacks vector store access, wrong index/field mapping | Fix role/data access policy, index config |
| Answers ignore new document | Not synced | Run sync (or direct ingestion) |
| Filter returns nothing | Key name/type mismatch, metadata file not named `<file>.metadata.json` | Check metadata naming and types |
| `ValidationException` on modelArn | Model not supported for RetrieveAndGenerate or wrong ARN | Use a supported model/profile ARN |

### 9. Debugging

Use the console test panel to see retrieved chunks and scores. Use `Retrieve` to inspect what the model would see. Track ingestion job statistics (scanned, indexed, failed). Enable KB logging to CloudWatch for ingestion events.

### 10. Cost

Choose S3 Vectors for low-traffic or large, cheap storage; OpenSearch Serverless for low-latency, hybrid search at higher cost; limit `numberOfResults`; rerank instead of sending many chunks; advanced parsing only for complex documents.

### 11. Cleanup (do this!)

1. Delete the knowledge base (and its data source).
2. Delete the vector store: OpenSearch Serverless **collection** (and its policies) or S3 vector bucket/index. Deleting the KB may not delete the store.
3. Delete the S3 documents bucket.
4. Delete the service role if no longer needed.
5. Check Billing next day.

### Development vs production

| Dev | Prod |
|---|---|
| Quick create, default chunking | Evaluated chunking/parsing per document type |
| Manual sync | Scheduled/event-driven sync, monitored |
| No filters | Identity-derived metadata filters |
| Console testing | Evaluation set + Bedrock RAG evaluation in CI |

---

## PART G: Interview Preparation

**Question 1: Explain how Amazon Bedrock Knowledge Bases works end to end.**

**Answer:**
You create a knowledge base with an embedding model, a vector store and a service role, then add data sources such as S3, Confluence or SharePoint, each with parsing and chunking settings. A sync (ingestion job) reads the documents, parses them, chunks them, embeds each chunk and writes vectors with text and metadata to the vector store; later syncs are incremental. At query time, the `Retrieve` API embeds the question and returns the most relevant chunks (semantic or hybrid search, optional metadata filters and reranking). `RetrieveAndGenerate` additionally builds a prompt with those chunks, calls a foundation model, and returns an answer with citations, with optional guardrails and session context.

**Why:**
Tests whether you understand the managed RAG pipeline, not just the console.

**Real-world example:**
An HR assistant syncing S3 policies nightly and answering with citations filtered by country.

**Possible follow-up question:**
When would you use Retrieve instead of RetrieveAndGenerate?

**Follow-up answer:**
When you need full control over the prompt, model choice, output format (structured JSON), multi-step logic, or you're using retrieval inside an agent or LangGraph workflow. RetrieveAndGenerate is best for a quick, standard Q&A with citations.

---

**Question 2: How do you implement document-level access control in a Knowledge Base?**

**Answer:**
Attach metadata to each document (for S3, a `<file>.metadata.json` sidecar with attributes such as department, country or allowed groups), sync, then pass a metadata filter on every Retrieve/RetrieveAndGenerate call. Crucially, the filter values come from the authenticated user's verified identity (e.g. Cognito JWT claims) on the server side, never from client input. For strong isolation between tenants or highly sensitive data, use separate knowledge bases or vector indexes, with IAM restricting which KB each application role can query.

**Why:**
Data leakage across users is the biggest enterprise RAG risk.

**Real-world example:**
Employees in India only retrieve India policies; HR managers additionally retrieve manager-only documents via an `audience` attribute.

**Possible follow-up question:**
What's the weakness of metadata filtering alone?

**Follow-up answer:**
It depends on correct metadata on every document and correct filter construction in code; one missing filter or mislabelled document leaks data. Separate indexes/KBs plus IAM give a stronger boundary, and tests should verify filters are always applied.

---

**Question 3: Users say answers miss obvious facts from the documents. How do you improve a Knowledge Base?**

**Answer:**
First inspect retrieval with `Retrieve` or the test panel for failing questions. If the right chunk isn't retrieved: fix parsing (use foundation-model parsing for tables/scans), change chunking (hierarchical for long structured docs, semantic for topic shifts), enable hybrid search for exact terms, add metadata filters to remove noise, increase candidates and add reranking, or use query decomposition for multi-part questions. If the chunk is retrieved but the answer is wrong: adjust the prompt template, use a stronger model, or reduce irrelevant context. Measure with an evaluation set and Bedrock's RAG evaluation (retrieval and generation metrics) before and after.

**Why:**
Shows a systematic retrieval-vs-generation debugging approach.

**Real-world example:**
Switching scanned policy PDFs to FM-based parsing and hierarchical chunking raised the correct-answer rate on 100 test questions from 62% to 84%.

**Possible follow-up question:**
Can you change chunking on an existing data source?

**Follow-up answer:**
Chunking is configured when the data source is created, so changing it generally means creating a new data source (or knowledge base) with the new settings and re-syncing, then switching traffic after evaluation.

---

**Question 4: Which vector store would you choose for a Knowledge Base, and why?**

**Answer:**
It depends on scale, latency, features and existing skills. OpenSearch Serverless is the default, supports hybrid search and low latency; Classic collections have a minimum capacity cost, while NextGen collections can scale compute to zero when idle. S3 Vectors is very cheap and serverless for large corpora where sub-second but not ultra-low latency is fine. Aurora PostgreSQL with pgvector suits teams already on Postgres who want SQL and hybrid search. Neptune Analytics enables GraphRAG for relationship-heavy questions. Pinecone, Redis or MongoDB Atlas fit organisations standardised on those. I'd pick based on cost at expected volume, needed features (hybrid, filters), latency SLOs and operational familiarity.

**Why:**
Architecture choices with cost trade-offs are core AI engineer interview material.

**Real-world example:**
A startup prototyped on OpenSearch Serverless, then moved an archive of 20 million rarely queried chunks to S3 Vectors to cut cost.

**Possible follow-up question:**
What hidden cost catches teams with OpenSearch Serverless labs?

**Follow-up answer:**
With Classic collections, the minimum OCU capacity is billed hourly even with no traffic, so forgotten lab collections cost money every hour. NextGen collections scale compute to zero after about 10 idle minutes, but storage is still billed and the first request after idling is slower. Either way, delete collections after experiments and set budgets.

---

## PART H: Production Notes and Troubleshooting

### Production recommendations

- Evaluate parsing and chunking per document type before go-live.
- Scheduled or event-driven syncs with alarms on failures.
- Identity-derived metadata filters; separate KBs for strong isolation.
- Hybrid search + reranking for precision; limit context size.
- Custom prompt template with grounded-answer rules and citations.
- Guardrails on output; RAG evaluation in CI when content or config changes.

### Security vulnerabilities

| Risk | Prevention |
|---|---|
| Cross-user leakage | Server-side filters, separate KBs, tests |
| Indirect prompt injection in documents | Guardrails prompt-attack filters, trusted sources, content review |
| Sensitive data ingested accidentally | Bucket governance, Macie scans, ingestion allow-lists |
| Over-permissive service role | Scope to bucket prefix, model and collection |

### Performance and scalability

Use reranking instead of large `numberOfResults`; stream answers; cache frequent questions; choose store by latency needs; monitor sync durations for large corpora.

### Common mistakes

Forgetting to sync; trusting client-provided filters; leaving OpenSearch Serverless running; default chunking for complex PDFs; no evaluation set.

### Troubleshooting

| Symptom | Check |
|---|---|
| Correct doc never retrieved | Parsing output, chunk boundaries, hybrid search, filters |
| Answers include outdated info | Old document versions in bucket; sync deletions |
| High cost | Vector store fixed cost, advanced parsing, large contexts |
| Slow answers | Model size, context size, reranking latency, streaming |

### Fault tolerance and cost

KB and vector stores are managed and regional; data sources (S3) are durable; keep IaC to recreate KBs; budget alarms for vector store costs.

---

## PART I: Quick Revision

**Important points**

1. Knowledge Bases = managed RAG: data source → parse → chunk → embed → vector store; then Retrieve / RetrieveAndGenerate.
2. Vector stores: OpenSearch Serverless/managed, S3 Vectors, Aurora pgvector, Neptune Analytics, Pinecone, Redis, MongoDB Atlas.
3. Chunking: default, fixed, hierarchical, semantic, none, custom Lambda (set at data source creation).
4. Metadata sidecars + filters for access control (filters from verified identity).
5. Hybrid search, reranking, query decomposition improve retrieval.
6. OpenSearch Serverless has a minimum cost: delete labs.

**Key terminology:** knowledge base, data source, ingestion job, sync, service role, Retrieve, RetrieveAndGenerate, citations, metadata filter, hierarchical chunking, hybrid search, reranking, GraphRAG.

**Interview concepts:** end-to-end flow, access control, improving retrieval, vector store choice.

**Real-world takeaway:** Knowledge Bases gets you to production fast; quality comes from parsing, chunking, filters and evaluation.

**Common mistakes:** no sync, client-supplied filters, idle OpenSearch Serverless costs, no evaluation.

**Production considerations:** monitored syncs, identity-based filters, guardrails, RAG evaluation, budgets.

**Next topic:** [Topic 14: Amazon Bedrock Agents](14-bedrock-agents.md)

---

### References

- [How Amazon Bedrock Knowledge Bases work](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-how-it-works.html)
- [How content chunking works for knowledge bases](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-chunking.html)
- [Retrieval-augmented generation options: fully managed Bedrock (AWS Prescriptive Guidance)](https://docs.aws.amazon.com/prescriptive-guidance/latest/retrieval-augmented-generation-options/rag-fully-managed-bedrock.html)
- [StorageConfiguration (vector store types)](https://docs.aws.amazon.com/bedrock/latest/APIReference/API_agent_StorageConfiguration.html)
- [The next generation of Amazon OpenSearch Serverless (AWS Big Data blog)](https://aws.amazon.com/blogs/big-data/the-next-generation-of-amazon-opensearch-serverless-built-from-the-ground-up-for-agents/)
- [Amazon Bedrock pricing](https://aws.amazon.com/bedrock/pricing/)
