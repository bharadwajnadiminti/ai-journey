# Topic 19: Embeddings, Semantic Search, Hybrid Search and Reranking

**Level 3: Vector Databases and RAG on AWS** · Topic 19 of 42 · Previous: [Topic 18: Aurora PostgreSQL with pgvector](18-aurora-pgvector.md) · Next: [Topic 20: Production RAG](20-production-rag.md)

---

## PART A: Topic Overview

### 1. What are retrieval techniques?

Retrieval is the "R" in RAG: given a question, find the few pieces of text that contain the answer. This topic connects the pieces from Topics 12, 17 and 18 into a complete retrieval toolkit:

| Technique | One-line meaning |
|---|---|
| **Embeddings** | Turn text into vectors that capture meaning |
| **Semantic (dense) search** | Find chunks whose vectors are nearest to the query vector |
| **Keyword (sparse/lexical) search** | Find chunks containing the query's words, ranked by BM25 |
| **Hybrid search** | Combine semantic and keyword results |
| **Reranking** | Re-score a candidate list with a more accurate (slower) model |
| **Query transformation** | Rewrite, expand or decompose the question before searching |
| **Metadata filtering** | Restrict search to allowed or relevant subsets |

Analogy: hiring for a job. Keyword search is filtering CVs for exact skills ("Python", "AWS"). Semantic search finds CVs that *mean* the same ("built data pipelines in pandas" ≈ "Python"). Hybrid uses both shortlists. Reranking is the detailed interview of the top 30 candidates to pick the best 5. Metadata filtering is "only candidates in Hyderabad with work permits".

### 2. Why is it important for an AI engineer?

Most RAG failures are **retrieval failures**: the right chunk never reaches the model. Knowing these techniques, how to measure them and when to apply each is what separates a demo from a reliable system, and it's a favourite interview topic.

### 3. What problem does it solve?

| Retrieval failure | Technique that helps |
|---|---|
| Paraphrased questions miss documents | Semantic search |
| Exact codes, names, SKUs missed | Keyword/BM25 → hybrid |
| Right chunk at rank 15, only top 5 sent to LLM | Reranking |
| Vague or conversational questions ("and for Pune?") | Query rewriting with chat history |
| Multi-part questions | Query decomposition |
| Irrelevant departments' documents returned | Metadata filters |
| Chunks too small to answer | Parent-document / hierarchical retrieval |
| Many near-duplicate results | MMR (maximal marginal relevance) diversification |

### 4. Where is it used?

Every RAG app, enterprise search, support assistants, agent tool "search_docs", recommendation, deduplication, semantic caching.

### 5. Why do organisations care?

Better retrieval means fewer hallucinations, smaller prompts (lower cost), faster answers and higher user trust.

### 6. Advantages and limitations of each technique

| Technique | Advantages | Limitations |
|---|---|---|
| Semantic | Handles synonyms, paraphrases, multilingual (model-dependent) | Weak on exact tokens, numbers, rare names |
| Keyword (BM25) | Precise, explainable, no embedding cost | Misses meaning; vocabulary mismatch |
| Hybrid | Best of both, robust | Extra tuning (weights/fusion), two indexes |
| Reranking | Large precision gains | Extra latency and cost per query; limited candidates |
| Query rewriting/decomposition | Fixes vague/complex questions | Extra LLM call; can drift from intent |
| Metadata filters | Precision + access control | Requires good metadata |

### 7. When to use what

| Situation | Approach |
|---|---|
| Starting point | Semantic search with good chunking + metadata filters |
| Queries contain IDs, codes, names | Add hybrid |
| Top-k contains the answer but not at the top | Add reranker |
| Chatbot follow-up questions | Rewrite query with history first |
| Complex comparisons ("compare 2025 vs 2026 policy") | Decompose into sub-queries |
| Answers need surrounding context | Hierarchical/parent-document retrieval |

---

## PART B: Important Concepts

### 1. Dense vs sparse representations

| | Dense (embeddings) | Sparse (BM25, learned sparse) |
|---|---|---|
| Vector | ~256–3,072 floats, all non-zero | Vocabulary-sized, mostly zeros |
| Captures | Meaning | Exact terms (weighted) |
| Index | ANN (HNSW, IVF) | Inverted index |
| AWS | Titan/Cohere/Nova embeddings + OpenSearch/pgvector/S3 Vectors | OpenSearch BM25, Postgres full-text, OpenSearch neural sparse (managed domains) |

### 2. BM25 in one paragraph

BM25 scores a document higher when it contains the query's terms often (term frequency, with diminishing returns), when those terms are rare across the corpus (inverse document frequency), and adjusts for document length. It's the default ranking in OpenSearch.

### 3. Fusion methods for hybrid search

| Method | How | Notes |
|---|---|---|
| Weighted score combination | Normalise scores (min-max, L2) and combine with weights | Needs tuning; OpenSearch normalization processor |
| Reciprocal Rank Fusion (RRF) | score = Σ 1/(k + rank), k ≈ 60 | Robust, little tuning; works across any systems |
| Convex combination per query type | Different weights for "code-like" vs natural-language queries | Requires query classification |

### 4. Reranking

| Type | How | Example on AWS |
|---|---|---|
| **Cross-encoder reranker** | Scores each (query, chunk) pair jointly; more accurate than comparing separate embeddings | Bedrock **Rerank API** (`bedrock-agent-runtime`) with `amazon.rerank-v1:0` or `cohere.rerank-v3-5:0`; KB `Retrieve` reranking configuration |
| LLM reranking | Ask an LLM to order or score candidates | Converse with a small model |
| Rule-based boosts | Recency, source authority | Your code / OpenSearch function score |

Typical pipeline: retrieve 30–100 candidates (cheap) → rerank → keep top 3–8 for the LLM.

Region note (verified Dec 2026): Bedrock reranker models are offered in a limited set of Regions (e.g. Amazon Rerank 1.0 in ap-northeast-1, ca-central-1, eu-central-1, us-west-2; Cohere Rerank 3.5 additionally in us-east-1). They're **not listed for ap-south-1**, so a Mumbai app would call a reranker in another Region (data residency check!) or host one on SageMaker.

### 5. Query transformation techniques

| Technique | What it does |
|---|---|
| **Query rewriting** | Turn "what about for Pune?" into "What is the leave policy for employees in Pune?" using chat history |
| **Multi-query** | Generate 3–5 paraphrases, retrieve for each, fuse results |
| **Decomposition** | Split complex questions into sub-questions (Bedrock KB supports query decomposition) |
| **HyDE** (hypothetical document embeddings) | LLM writes a hypothetical answer; embed that to search |
| **Step-back prompting** | Ask a more general question first to fetch background |
| **Self-query / filter extraction** | LLM extracts filters ("2026", "HR") from the question into metadata filters |

### 6. Retrieval structure techniques

| Technique | Idea |
|---|---|
| Parent-document / hierarchical | Search small chunks, return their parent sections |
| Sentence window | Search sentences, return neighbouring sentences too |
| Contextual chunk headers | Prepend document title/section to each chunk before embedding |
| Contextual retrieval | LLM writes a short context summary per chunk before embedding (improves recall at ingestion cost) |
| MMR | Pick results that are relevant *and* different from each other |
| Multi-vector | Store several embeddings per document (summary, questions it answers) |
| GraphRAG | Use entity relationships (Neptune Analytics) for multi-hop questions |

### 7. Retrieval evaluation metrics

| Metric | Definition | Use |
|---|---|---|
| **Recall@k** (hit rate) | % of questions where a relevant chunk is in the top k | Did we find it at all? |
| **Precision@k** | % of top-k chunks that are relevant | How much noise? |
| **MRR** (mean reciprocal rank) | Average of 1/rank of the first relevant result | Is it near the top? |
| **nDCG@k** | Rank-weighted relevance with graded labels | Overall ranking quality |
| Context relevance / coverage (LLM-judged) | Judge model rates retrieved context | When labels are scarce (Bedrock RAG evaluation) |

### 8. Latency and cost budget (typical)

| Step | Typical latency | Cost |
|---|---|---|
| Query embedding | ~20–100 ms | Tiny |
| Vector/hybrid search | ~10–100 ms | Store-dependent |
| Reranking 30–50 candidates | ~100–400 ms | Per query/doc unit |
| Query rewriting (LLM) | ~300–1,000 ms | Tokens |
| Generation | Seconds | Largest token cost |

(Order-of-magnitude guidance only; measure your own system.)

### 9. Comparison of retrieval setups

| Setup | Quality | Latency | Complexity |
|---|---|---|---|
| Dense only | Good | Low | Low |
| Hybrid | Better | Low–medium | Medium |
| Hybrid + rerank | Best typical | Medium | Medium |
| + query rewriting/decomposition | Best for chat/complex | Higher | Higher |

---

## PART C: Visual Learning

> Official diagrams are on the linked pages; diagrams here are Mermaid.

### Diagram 1: Two-stage retrieval

```mermaid
flowchart LR
    Q["User question + chat history"] --> RW["Query rewrite (small LLM)"]
    RW --> F["Filters from auth + extracted metadata"]
    F --> D["Dense search (k=40)"]
    F --> S["BM25 search (k=40)"]
    D --> FU["Fusion (RRF)"]
    S --> FU
    FU --> RR["Reranker (cross-encoder)<br/>top 40 → top 5"]
    RR --> LLM["LLM answer with citations"]
```

Official reference: [Use a reranker model in Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/rerank-use.html)

**Explanation:** stage one is wide and cheap (recall); stage two is narrow and accurate (precision). Only the best few chunks reach the expensive LLM.

### Diagram 2: Bi-encoder vs cross-encoder

```mermaid
flowchart TB
    subgraph BI["Bi-encoder (embeddings): fast, precomputed"]
        Q1["Query"] --> EQ["Encoder"] --> VQ["vector q"]
        D1["Chunk"] --> ED["Encoder"] --> VD["vector d"]
        VQ --> SIM["cosine(q, d)"]
        VD --> SIM
    end
    subgraph CROSS["Cross-encoder (reranker): slower, more accurate"]
        P["[Query + Chunk] together"] --> CE["Encoder reads both"] --> SC["relevance score"]
    end
```

Official reference: [Supported Regions and models for reranking in Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/rerank-supported.html)

**Explanation:** embeddings encode query and chunk separately (so chunks can be pre-computed); a reranker reads them together, catching subtle relevance, but must run per pair at query time.

---

## PART D: AI Engineering Use Case

### Business problem

A pharmaceutical company's internal assistant answers questions over 120,000 SOPs and regulatory documents. Questions mix drug codes ("PX-2041"), regulation clauses ("21 CFR Part 11") and natural language. Baseline dense-only RAG has 61% recall@5; target 90%+, p95 retrieval latency under 800 ms.

### Services involved

OpenSearch (hybrid), Titan Text Embeddings V2, Bedrock Rerank (in a supported Region approved for this data) or a SageMaker-hosted reranker, Bedrock Converse (query rewriting with a small model; answering with a larger model), Bedrock evaluations, CloudWatch.

### Architecture

```mermaid
flowchart TB
    U["Scientist (SSO: site, role)"] --> API["Retrieval service (ECS)"]
    API --> RW["Converse small model:<br/>rewrite + extract filters (doc_type, year)"]
    API --> OS["OpenSearch hybrid query<br/>BM25 + k-NN, filters: site, role, doc_type"]
    OS --> RR["Rerank 50 → 6"]
    RR --> GEN["Converse large model: answer + citations"]
    API -.logs: query, ranks, latency.-> CW["CloudWatch + S3 for evaluation"]
```

### Flow

1. Rewrite follow-ups into standalone questions; extract filters like `doc_type = SOP`, `year >= 2024`.
2. Hybrid query with access filters from SSO claims; 50 candidates.
3. Rerank to top 6; drop candidates below a relevance threshold.
4. Generate answer with citations; if no candidate passes the threshold, say "not found".
5. Log retrieval traces for offline evaluation.

### Results pattern (illustrative of what teams typically measure)

| Configuration | Recall@5 | p95 latency |
|---|---|---|
| Dense only | 61% | 150 ms |
| + hybrid (RRF) | 79% | 190 ms |
| + reranking | 91% | 520 ms |
| + query rewriting for follow-ups | 93% | 780 ms |

(Numbers are an example of the evaluation table you should build; your data will differ.)

### Why this design

Codes and clauses need BM25; paraphrases need dense; reranking moves the right chunk into the top 6; rewriting fixes conversational queries; thresholds prevent answering from weak evidence.

### Failure handling

| Failure | Handling |
|---|---|
| Reranker unavailable/throttled | Fall back to fused order (degraded quality, logged) |
| Rewrite changes meaning | Keep original query as an extra sub-query; evaluate rewrite quality |
| Latency budget exceeded | Fewer candidates; skip rewrite for first-turn questions |
| No relevant results | "Not found" response + feedback capture |

### Security and performance

Filters from SSO claims; cross-Region reranking only if data residency allows (otherwise self-host); cache embeddings for repeated queries; parallelise dense and BM25 calls.

---

## PART E: Integration with AI Engineering Technologies

### Bedrock Rerank API

```python
import boto3

RERANK_REGION = "us-west-2"     # a Region where your chosen reranker is offered and allowed for your data
agent_rt = boto3.Session(profile_name="learn").client("bedrock-agent-runtime", region_name=RERANK_REGION)
RERANK_ARN = f"arn:aws:bedrock:{RERANK_REGION}::foundation-model/amazon.rerank-v1:0"

def rerank(query: str, docs: list[str], top_n: int = 5) -> list[tuple[float, str]]:
    resp = agent_rt.rerank(
        queries=[{"type": "TEXT", "textQuery": {"text": query}}],
        sources=[{"type": "INLINE", "inlineDocumentSource": {"type": "TEXT", "textDocument": {"text": d}}}
                 for d in docs],
        rerankingConfiguration={"type": "BEDROCK_RERANKING_MODEL", "bedrockRerankingConfiguration": {
            "numberOfResults": top_n, "modelConfiguration": {"modelArn": RERANK_ARN}}},
    )
    return [(r["relevanceScore"], docs[r["index"]]) for r in resp["results"]]
```

### Reciprocal Rank Fusion in Python (works across any two retrievers)

```python
def rrf(result_lists: list[list[str]], k: int = 60, top_n: int = 40) -> list[str]:
    scores: dict[str, float] = {}
    for results in result_lists:
        for rank, doc_id in enumerate(results, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)
    return [d for d, _ in sorted(scores.items(), key=lambda x: -x[1])[:top_n]]

# fused = rrf([dense_ids, bm25_ids])
```

### Query rewriting with history (Converse)

```python
rt = boto3.Session(profile_name="learn").client("bedrock-runtime", region_name="ap-south-1")

def rewrite(history: list[str], question: str) -> str:
    convo = "\n".join(history[-6:])
    prompt = (f"Conversation so far:\n{convo}\n\nRewrite the last question as a standalone search query. "
              f"Keep codes and names exactly. Return only the query.\nLast question: {question}")
    r = rt.converse(modelId="<small-model-id>", messages=[{"role": "user", "content": [{"text": prompt}]}],
                    inferenceConfig={"maxTokens": 80, "temperature": 0})
    return r["output"]["message"]["content"][0]["text"].strip()
```

### MMR diversification (simple)

```python
def mmr(query_vec, cand_vecs, cand_ids, k=5, lam=0.7):
    dot = lambda a, b: sum(x * y for x, y in zip(a, b))          # vectors normalised
    selected = []
    while cand_ids and len(selected) < k:
        def score(i):
            rel = dot(query_vec, cand_vecs[i])
            red = max((dot(cand_vecs[i], cand_vecs[j]) for j in selected), default=0)
            return lam * rel - (1 - lam) * red
        best = max(range(len(cand_ids)), key=lambda i: score(i) if i not in selected else -1e9)
        selected.append(best)
        if len(selected) == len(cand_ids):
            break
    return [cand_ids[i] for i in selected]
```

### Evaluating retrieval (recall@k and MRR)

```python
def evaluate(retriever, cases: list[dict], k: int = 5) -> dict:
    hits, rr = 0, 0.0
    for c in cases:                                 # {"question": ..., "relevant_ids": [...]}
        ids = retriever(c["question"])[:k]
        ranks = [i + 1 for i, d in enumerate(ids) if d in c["relevant_ids"]]
        hits += bool(ranks)
        rr += 1 / ranks[0] if ranks else 0
    n = len(cases)
    return {"recall@k": round(hits / n, 3), "mrr": round(rr / n, 3)}
```

Run it for dense, hybrid, hybrid+rerank and keep the table in your repo.

### Knowledge Bases with hybrid + reranking

```python
kb = boto3.client("bedrock-agent-runtime", region_name="<kb-region>")
kb.retrieve(knowledgeBaseId="<KB_ID>", retrievalQuery={"text": "PX-2041 storage temperature"},
            retrievalConfiguration={"vectorSearchConfiguration": {
                "numberOfResults": 20,
                "overrideSearchType": "HYBRID",
                "rerankingConfiguration": {"type": "BEDROCK_RERANKING_MODEL",
                    "bedrockRerankingConfiguration": {"numberOfRerankedResults": 5,
                        "modelConfiguration": {"modelArn": "<reranker-model-arn>"}}}}})
```

(Hybrid depends on the vector store; reranking depends on model/Region support.)

### LangChain / LangGraph

- LangChain: `EnsembleRetriever` (weighted RRF over a BM25 retriever and a vector retriever), `ContextualCompressionRetriever` with a reranker, `MultiQueryRetriever`, `ParentDocumentRetriever`, `max_marginal_relevance_search`.
- LangGraph: nodes for rewrite → retrieve → grade → (rewrite again | generate); this "corrective RAG" loop stops after N attempts.

### FastAPI and Docker

Expose `/retrieve` returning chunks, scores and ranks per stage (debug mode) so you can inspect failures; run dense and BM25 searches concurrently with `asyncio.gather` or threads.

---

## PART F: Practical Implementation

> **Cost:** embeddings and a few rerank calls cost very little. Reranking is billed per query (and documents) on supported models; LLM rewriting costs tokens. Reuse the local pgvector (Topic 18) or a short-lived OpenSearch collection (Topic 17) to avoid idle costs.

### 1. Prerequisites

A vector store with sample data (local pgvector is easiest), 30–50 labelled questions with relevant chunk IDs, access to a reranker in some Region (or skip that step).

### 2. Experiment plan (the core skill)

1. **Baseline:** dense top-5 → measure recall@5 and MRR.
2. **Hybrid:** add BM25/full-text; fuse with RRF → measure.
3. **Rerank:** retrieve 30 with hybrid, rerank to 5 → measure + latency.
4. **Query rewriting:** for follow-up questions only → measure.
5. **Chunking variants:** 300 vs 800 tokens; with contextual headers → measure.
6. Record a results table with quality, latency and cost per query.

### 3. Console

- Bedrock console → model catalog: check reranker availability per Region.
- Knowledge Base test panel: toggle hybrid search and reranking (if available) and compare retrieved chunks.

### 4. CLI

```powershell
aws bedrock list-foundation-models --region us-west-2 --profile learn `
  --query "modelSummaries[?contains(modelId,'rerank')].modelId"
```

### 5. Project structure

```
retrieval-lab/
├── retrievers/dense.py, bm25.py, hybrid.py
├── rerank.py
├── rewrite.py
├── data/eval_cases.jsonl
├── evaluate.py              # recall@k, MRR, latency per configuration
└── results.md               # your table of findings
```

### 6. IAM

`bedrock:InvokeModel` on embedding/rewrite models; `bedrock:Rerank` plus `bedrock:InvokeModel` on the reranker model ARN (check the Rerank docs for the exact actions your setup needs); read access to the vector store.

### 7. Network and data residency

Cross-Region reranking sends query and chunk text to another Region. Get approval for the data classification, or self-host a reranker (SageMaker, Topic 31) in your Region.

### 8. Security best practices

Filters from auth, never from the model alone; log queries carefully (they may contain PII); validate LLM-extracted filters against an allow-list of fields/values.

### 9. Common errors

| Error | Cause | Fix |
|---|---|---|
| `ValidationException` on Rerank | Model not in Region, too many sources, wrong ARN | Check supported Regions/limits |
| Hybrid results worse than dense | Bad weights; BM25 analyser mismatch (language) | Tune weights or use RRF; check analysers |
| Rewrite drops codes | Prompt doesn't preserve exact tokens | Instruct to keep codes; add original query as extra search |
| Recall improves but answers don't | Generation/prompt issue or too many chunks | Evaluate generation separately |

### 10. Debugging

For each failing question log: rewritten query, filters, dense ranks, BM25 ranks, fused ranks, reranker scores. Most fixes are obvious once you see where the right chunk fell out.

### 11. Cost

Rerank only the top 20–50; skip rewriting for first-turn questions; cache query embeddings and rerank results for popular queries; small models for rewriting.

### 12. Cleanup

Delete any temporary OpenSearch collections or Aurora clusters used; local Docker containers can stay.

### Development vs production

| Dev | Prod |
|---|---|
| Dense top-5 | Hybrid + rerank + thresholds |
| Eyeballing results | Labelled evaluation set + metrics in CI |
| No stage logging | Per-stage traces and latency |
| Single Region | Data-residency-aware reranker choice |

---

## PART G: Interview Preparation

**Question 1: What is hybrid search and why does it improve RAG?**

**Answer:**
Hybrid search combines dense semantic search (embeddings + ANN) with sparse keyword search (BM25) and fuses the results, using weighted normalised scores or reciprocal rank fusion. Dense search handles paraphrases and synonyms but struggles with exact tokens like product codes, error IDs, names and numbers; BM25 handles those precisely but misses meaning. Combining them raises recall across both query types, which reduces cases where the right chunk never reaches the LLM.

**Why:**
A standard production RAG improvement.

**Real-world example:**
A pharma assistant improved recall@5 on queries containing drug codes after adding BM25 with RRF.

**Possible follow-up question:**
How do you choose fusion weights?

**Follow-up answer:**
Empirically on a labelled evaluation set: grid-search weights (or compare to RRF) and pick the best recall/MRR; optionally different weights for code-like versus natural-language queries.

---

**Question 2: What does a reranker do and why not just use it for everything?**

**Answer:**
A reranker, usually a cross-encoder, reads the query and each candidate chunk together and outputs a relevance score, which is more accurate than comparing independently computed embeddings. It's used as a second stage: retrieve 30–100 candidates cheaply, rerank, and keep the top few for the LLM. You can't rerank the whole corpus because it runs one model inference per (query, chunk) pair at query time, which is far too slow and expensive for millions of chunks; embeddings can be precomputed and indexed, rerank scores can't.

**Why:**
Tests understanding of bi-encoders vs cross-encoders and latency trade-offs.

**Real-world example:**
Reranking 40 hybrid candidates to 5 raised MRR from 0.52 to 0.78 at +300 ms.

**Possible follow-up question:**
What AWS options exist for reranking?

**Follow-up answer:**
The Bedrock Rerank API with Amazon Rerank or Cohere Rerank models (limited Regions), reranking configuration in Knowledge Base Retrieve, LLM-based reranking with Converse, or a self-hosted cross-encoder on SageMaker or ECS.

---

**Question 3: How do you measure retrieval quality?**

**Answer:**
Build a labelled set of realistic questions with the IDs of chunks or documents that contain the answer. Measure recall@k (is any relevant chunk in the top k), precision@k, MRR (how high the first relevant result ranks) and nDCG for graded relevance. When labels are limited, use LLM-judged context relevance and coverage (for example Bedrock RAG evaluation), calibrated against human labels. Track latency and cost per query for each configuration, and evaluate retrieval separately from generation so you know which stage to fix.

**Why:**
Measurement discipline is a senior signal.

**Real-world example:**
A team discovered recall@5 was 95% but faithfulness was low, so the problem was the prompt, not retrieval.

**Possible follow-up question:**
How do you get labels cheaply?

**Follow-up answer:**
Sample real queries and have domain experts mark relevant chunks from a pooled candidate list; generate synthetic questions from chunks with an LLM (then review a sample); and harvest implicit labels from user clicks or citations marked helpful.

---

**Question 4: A chatbot answers the first question well but fails on follow-ups like "what about Pune?". Why and how do you fix it?**

**Answer:**
The follow-up alone has no searchable meaning; embedding "what about Pune?" retrieves random chunks mentioning Pune. Fix it with query rewriting: use a small LLM with the recent conversation to produce a standalone query ("What is the leave policy for employees in Pune?") before retrieval, preserving codes and names. Also carry structured context (current topic, filters) in session state, and evaluate on multi-turn test conversations.

**Why:**
Conversational RAG is a very common real-world failure.

**Real-world example:**
Adding rewriting raised follow-up question accuracy from 40% to 85% in an HR bot.

**Possible follow-up question:**
What's the risk of rewriting?

**Follow-up answer:**
The rewrite can change the meaning or drop details. Mitigate by keeping the original query as an additional search, constraining the rewrite prompt, using low temperature, and evaluating rewrites.

---

## PART H: Production Notes and Troubleshooting

### Production recommendations

- Two-stage retrieval (hybrid → rerank) with relevance thresholds.
- Query rewriting for multi-turn chat; filter extraction validated against allow-lists.
- Per-stage tracing; labelled evaluation in CI; dashboards for recall proxies (citation clicks, "not found" rate).
- Latency budgets per stage with fallbacks.

### Security vulnerabilities

| Risk | Prevention |
|---|---|
| LLM-extracted filters used for access control | Access filters only from auth; extracted filters only narrow further |
| Prompt injection inside retrieved chunks | Guardrails, treat chunks as data, trusted sources |
| Cross-Region data transfer for reranking | Data classification approval or in-Region hosting |

### Performance and scalability

Parallel retrievers; cap candidates; cache embeddings/rerank results; small rewrite model; skip optional stages when confident.

### Common mistakes

Dense-only for code-heavy domains; reranking too many candidates; no thresholds; evaluating only end answers; ignoring Region availability of rerankers.

### Troubleshooting

| Symptom | Check |
|---|---|
| Right doc never retrieved | Chunking, filters, hybrid, embedding consistency |
| Right doc retrieved but low rank | Reranker, fusion weights |
| Follow-ups fail | Rewriting |
| Latency too high | Candidate counts, rewrite step, reranker Region distance |

### Cost and fault tolerance

Rerank and rewrite cost scale per query; degrade gracefully (skip rerank) on failures; monitor fallback rates.

---

## PART I: Quick Revision

**Important points**

1. Retrieval failures cause most RAG failures.
2. Dense = meaning; BM25 = exact terms; hybrid fuses (weights or RRF).
3. Rerankers (cross-encoders) boost precision on a small candidate set.
4. Query rewriting/decomposition for chat and complex questions.
5. Measure recall@k, MRR, nDCG, latency, cost per configuration.
6. Bedrock rerankers are Region-limited (not listed in ap-south-1 as of Dec 2026).

**Key terminology:** dense/sparse, BM25, hybrid, RRF, normalisation, cross-encoder, bi-encoder, reranking, query rewriting, HyDE, MMR, parent-document retrieval, recall@k, MRR, nDCG.

**Interview concepts:** why hybrid, how reranking works, measuring retrieval, conversational query rewriting.

**Real-world takeaway:** wide-and-cheap then narrow-and-accurate, measured at every step.

**Common mistakes:** no evaluation, dense-only for codes, reranking everything, unvalidated filters.

**Production considerations:** thresholds, fallbacks, tracing, data residency.

**Next topic:** [Topic 20: Production RAG Architecture on AWS](20-production-rag.md)

---

### References

- [Use a reranker model in Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/rerank-use.html)
- [Supported Regions and models for reranking in Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/rerank-supported.html)
- [Cohere Rerank 3.5 in Amazon Bedrock via the Rerank API (AWS ML blog)](https://aws.amazon.com/blogs/machine-learning/cohere-rerank-3-5-is-now-available-in-amazon-bedrock-through-rerank-api/)
- [Approximate k-NN search (OpenSearch documentation)](https://docs.opensearch.org/docs/latest/vector-search/vector-search-techniques/approximate-knn/)
- [Evaluate the performance of Amazon Bedrock resources](https://docs.aws.amazon.com/bedrock/latest/userguide/evaluation.html)
