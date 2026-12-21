# Topic 12: Amazon Titan Embeddings

**Level 2: AWS Generative AI Services** · Topic 12 of 42 · Previous: [Topic 11: Bedrock APIs](11-bedrock-apis.md) · Next: [Topic 13: Bedrock Knowledge Bases](13-bedrock-knowledge-bases.md)

---

## PART A: Topic Overview

### 1. What are embeddings, and what is Titan Embeddings?

An **embedding** is a list of numbers (a vector) that represents the *meaning* of a piece of content. Texts with similar meaning get vectors that are close together, even when they share no words. "How do I reset my password?" and "I forgot my login credentials" end up near each other.

**Amazon Titan Text Embeddings V2** (`amazon.titan-embed-text-v2:0`) is Amazon's text embedding model on Bedrock. It takes up to 8,192 tokens (or 50,000 characters) and returns a vector of 1,024 (default), 512 or 256 dimensions. The Titan family also includes the older Titan Text Embeddings G1 and Titan Multimodal Embeddings G1 (text + images). Amazon's newer **Nova Multimodal Embeddings** model embeds text, documents, images, video and audio into one shared space.

Analogy: a library where every book is placed on a giant map by *topic*, not by title. Cookery books sit near each other, physics books in another area. To find books about "making bread", you drop a pin for your question and pick the nearest books. Embeddings are the map coordinates.

### 2. Why is it important for an AI engineer?

Embeddings are the engine of **semantic search and RAG**: every Knowledge Base, vector database and "chat with your documents" app depends on them. Choosing the model, dimensions, chunking and normalisation directly affects retrieval quality, storage cost and latency.

### 3. What problem does it solve?

| Problem | How embeddings help |
|---|---|
| Keyword search misses synonyms and paraphrases | Similar meanings → nearby vectors |
| LLMs can't read millions of documents per question | Retrieve only the top-k relevant chunks |
| Grouping support tickets by topic manually | Cluster vectors |
| Detecting duplicate questions | Cosine similarity above a threshold |
| Routing a request to the right workflow | Compare to embedded route descriptions |

### 4. Where is it used?

RAG retrieval, semantic search on a website, FAQ matching, duplicate detection, recommendation ("similar articles"), classification with few labels, clustering, semantic caching of LLM answers, anomaly detection on text.

### 5. Why do organisations choose Titan on Bedrock?

Runs inside AWS with IAM/VPC/KMS controls, cheap per-token pricing, built-in support in Bedrock Knowledge Bases and OpenSearch integrations, flexible dimensions to trade accuracy for storage, and multilingual support.

### 6. Advantages and limitations

| Advantages | Limitations |
|---|---|
| Inexpensive, fast, serverless | Optimised for English; multilingual and cross-language retrieval quality is lower |
| 256/512/1,024 dimensions to trade quality vs storage | You can't change dimensions later without re-embedding everything |
| Long input (8,192 tokens) | Long inputs blur meaning; chunking still needed |
| Normalised output option for cosine/dot product | Domain jargon may need evaluation vs alternatives (Cohere, Nova) |
| Batch inference for large corpora | Throttled by requests per minute: bulk loads need batching/backoff |

### 7. When to use Titan vs alternatives

| Need | Choose |
|---|---|
| English text RAG on AWS, low cost | **Titan Text Embeddings V2** |
| Strong multilingual retrieval | Cohere Embed (multilingual) on Bedrock, evaluate vs Titan |
| Text + images + video + audio in one space | **Nova Multimodal Embeddings** (or Titan Multimodal G1 for text+image) |
| Self-hosted open-source model | SageMaker AI endpoint or container with a sentence-transformers model |
| Keyword-exact matching (IDs, error codes) | BM25/keyword search, ideally hybrid with vectors (Topic 19) |

---

## PART B: Important Concepts

### 1. Key terminology

| Term | Meaning |
|---|---|
| **Vector / embedding** | Fixed-length list of floats representing meaning |
| **Dimension** | Length of the vector (Titan V2: 1,024, 512 or 256) |
| **Normalisation** | Scaling a vector to length 1; then dot product = cosine similarity |
| **Cosine similarity** | Angle-based similarity from -1 to 1; higher = more similar |
| **Euclidean (L2) distance** | Straight-line distance; lower = more similar |
| **Chunk** | A piece of a document (e.g. 300–800 tokens) embedded separately |
| **Top-k** | Number of nearest chunks retrieved |
| **ANN (approximate nearest neighbour)** | Fast approximate search (HNSW, IVF) used by vector DBs |
| **Binary embedding** | Vector of bits instead of floats; much smaller, slightly less accurate (Titan V2 supports float and binary output) |
| **Embedding drift** | Mixing vectors from different models/versions; they're not comparable |

### 2. Titan Text Embeddings V2 request and response

Request body (InvokeModel):

| Field | Meaning |
|---|---|
| `inputText` | Text to embed (required, non-empty) |
| `dimensions` | 1024 (default), 512, or 256 |
| `normalize` | `true` to return unit-length vectors (recommended for cosine/dot) |
| `embeddingTypes` | `["float"]`, `["binary"]`, or both |

Response:

| Field | Meaning |
|---|---|
| `embedding` | Float vector |
| `embeddingsByType` | Vectors by type when `embeddingTypes` is used |
| `inputTextTokenCount` | Tokens billed |

There are no `temperature`/`topP` parameters for embedding models.

### 3. Dimension trade-off

| Dimensions | Storage per vector (float32) | Quality | Use when |
|---|---|---|---|
| 1,024 | ~4 KB | Best | Default; quality matters most |
| 512 | ~2 KB | Slightly lower | Large corpora, cost-sensitive |
| 256 | ~1 KB | Lower | Very large corpora, quick filtering |
| Binary (1,024 bits) | 128 bytes | Lower, often re-ranked | Massive scale, first-stage retrieval |

Storage example: 1 million chunks × 1,024 float32 dims ≈ 4 GB of raw vectors (plus index overhead).

### 4. Similarity metrics

| Metric | Formula idea | Notes |
|---|---|---|
| Cosine | dot(a,b) / (‖a‖‖b‖) | Most common for text |
| Dot product | Σ aᵢbᵢ | Equals cosine if normalised; fastest |
| Euclidean | √Σ(aᵢ−bᵢ)² | Equivalent ranking to cosine for normalised vectors |

Rule: use the **same metric in your vector index** that the model expects (normalised + cosine/dot for Titan V2 with `normalize: true`).

### 5. Chunking strategies

| Strategy | How | Pros | Cons |
|---|---|---|---|
| Fixed size + overlap | e.g. 500 tokens, 50 overlap | Simple, predictable | Can cut sentences/sections |
| Sentence/paragraph | Split on structure | Natural units | Uneven sizes |
| Semantic | Split where meaning changes (using embeddings) | Coherent chunks | More compute |
| Hierarchical | Small child chunks for search, larger parent for context | Precise search + rich context | More complex |
| Document-aware | Use headings, tables, page structure | Best for manuals/PDFs | Needs parsing |

Bedrock Knowledge Bases offer default, fixed-size, hierarchical, semantic, no-chunking and custom (Lambda) options (Topic 13).

### 6. Query vs document embeddings

Embed queries and documents with the **same model and settings**. Some embedding models (e.g. Cohere) take an `input_type` (`search_document` vs `search_query`); Titan V2 uses the same call for both. Store the model ID and dimensions as metadata with every vector.

### 7. Quotas and throughput

Embedding models are throttled by **requests per minute (RPM)**, not tokens per minute. For bulk ingestion, use concurrency with backoff, or **batch inference** for very large corpora.

### 8. Cost

Embedding is priced per input token and is very cheap compared with generation, but large corpora and re-embedding (after changing chunking or model) add up. Store vectors; don't re-embed unchanged documents (use content hashes).

### 9. Comparison of embedding models on Bedrock

| Model | Modalities | Dimensions | Notes |
|---|---|---|---|
| Titan Text Embeddings V2 | Text | 256/512/1,024 | English-optimised, multilingual support, binary output |
| Titan Multimodal Embeddings G1 | Text + image | 256/384/1,024 | Image search with text queries |
| Nova Multimodal Embeddings | Text, documents, images, video, audio | 256/384/1,024/3,072 | Unified space; video/audio via async API |
| Cohere Embed (various) | Text (and images for newer versions) | Model-dependent | Strong multilingual |

Always confirm current models, dimensions and Region availability on the model cards.

---

## PART C: Visual Learning

> Official diagrams are on the linked pages; diagrams here are Mermaid.

### Diagram 1: Embedding pipeline (indexing and querying)

```mermaid
flowchart LR
    subgraph INDEX["Indexing (offline)"]
        D["Documents in S3"] --> P["Parse + clean"] --> C["Chunk (e.g. 500 tokens, 10% overlap)"]
        C --> E1["Titan Embeddings V2<br/>InvokeModel"] --> V["Vector store<br/>vector + text + metadata"]
    end
    subgraph QUERY["Querying (online)"]
        Q["User question"] --> E2["Titan Embeddings V2<br/>(same model + dims)"] --> S["k-NN search (cosine)"]
        V --> S
        S --> K["Top-k chunks"] --> LLM["LLM via Converse<br/>answer with citations"]
    end
```

Official reference: [Amazon Titan Text Embeddings models](https://docs.aws.amazon.com/bedrock/latest/userguide/titan-embedding-models.html)

**Explanation:** documents are chunked and embedded once; at query time only the question is embedded, then compared to stored vectors. Same model and dimensions on both sides.

### Diagram 2: Meaning space (conceptual)

```mermaid
flowchart TB
    subgraph A["Region of 'account access'"]
        a1["reset my password"]
        a2["forgot login credentials"]
        a3["can't sign in"]
    end
    subgraph B["Region of 'billing'"]
        b1["refund my payment"]
        b2["charged twice"]
    end
    Q["Query: 'locked out of my account'"] -.closest.-> a3
    Q -.close.-> a2
    Q -.far.-> b1
```

Official reference: [Nova Multimodal Embeddings model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-amazon-nova-multimodal-embeddings.html)

**Explanation:** this is a 2-D cartoon of a 1,024-D space: phrases about the same intent cluster together, so the query lands near them.

---

## PART D: AI Engineering Use Case

### Business problem

An HR team gets 2,000 employee questions a month that are already answered in 400 policy PDFs. They want semantic search plus deduplication of incoming questions ("has this been asked before?") and a semantic cache to avoid paying for repeat LLM answers.

### Services involved

S3 (PDFs), Lambda (chunk + embed on upload), Bedrock Titan Text Embeddings V2, a vector store (OpenSearch Serverless or S3 Vectors or Aurora pgvector: Topics 17–18), DynamoDB (cache metadata), Bedrock Converse for answers.

### Architecture

```mermaid
flowchart TB
    U["Upload PDF to S3"] -->|"S3 event"| L["Lambda: parse, chunk, hash"]
    L -->|"InvokeModel (normalize, 1024 dims)"| T["Titan Embeddings V2"]
    L --> VS["Vector store: chunks"]
    Q["Employee question"] --> API["API (Lambda/FastAPI)"]
    API --> T
    API -->|"k-NN on cache index"| CACHE["Vector store: answered questions"]
    CACHE -->|"similarity ≥ 0.92 → cached answer"| API
    API -->|"else k-NN on chunks"| VS
    API -->|"Converse with top 5 chunks"| LLM["Bedrock LLM"]
    LLM --> API
    API -->|"store Q vector + answer"| CACHE
```

### Flow

1. New PDF lands in S3 → Lambda extracts text, chunks by headings, computes a SHA-256 hash per chunk, embeds only new/changed chunks, writes vector + text + metadata (`doc_id`, `section`, `model_id`, `dims`).
2. A question arrives → embed it → search the cache index. If a very similar question was answered recently (cosine ≥ threshold), return that answer.
3. Otherwise retrieve top-k policy chunks, call the LLM, return the answer with citations, and store the question vector + answer in the cache.

### Why this design

Embeddings make search robust to wording; hashing avoids re-embedding; the semantic cache cuts LLM spend for repeated questions; metadata enables filtering (e.g. by country policy).

### Failure handling

| Failure | Mitigation |
|---|---|
| Throttling during bulk ingest | Backoff; limit concurrency (SQS + Lambda reserved concurrency); batch inference for big loads |
| Cache returns wrong answer for a near-but-different question | Conservative threshold; include policy version in cache key; TTL |
| Policy updated | Invalidate cache entries tied to changed `doc_id`s |
| Scanned PDFs without text | OCR (Textract) or Bedrock Data Automation before chunking |

### Security and performance

Lambda role allows only `bedrock:InvokeModel` on the Titan model ARN; S3 and vector store encrypted with KMS; filter by employee's country/department metadata so they only retrieve allowed policies; 1,024 dims for quality (corpus is small).

---

## PART E: Integration with AI Engineering Technologies

### boto3: embed and compare

```python
import json, math
import boto3

rt = boto3.Session(profile_name="learn").client("bedrock-runtime", region_name="ap-south-1")
EMBED_ID = "amazon.titan-embed-text-v2:0"

def embed(text: str, dims: int = 1024) -> list[float]:
    body = {"inputText": text, "dimensions": dims, "normalize": True}
    r = rt.invoke_model(modelId=EMBED_ID, body=json.dumps(body),
                        contentType="application/json", accept="application/json")
    return json.loads(r["body"].read())["embedding"]

def cosine(a, b):
    # vectors are normalised, so the dot product is the cosine similarity
    return sum(x * y for x, y in zip(a, b))

q = embed("I'm locked out of my account")
for s in ["How do I reset my password?", "I was charged twice", "Can't sign in to the portal"]:
    print(f"{cosine(q, embed(s)):.3f}  {s}")
```

### Chunk-and-embed helper with hashing

```python
import hashlib

def chunk_words(text: str, size: int = 350, overlap: int = 40) -> list[str]:
    words = text.split()
    step = size - overlap
    return [" ".join(words[i:i + size]) for i in range(0, max(len(words) - overlap, 1), step)]

def chunk_records(doc_id: str, text: str, seen_hashes: set[str]) -> list[dict]:
    records = []
    for i, chunk in enumerate(chunk_words(text)):
        h = hashlib.sha256(chunk.encode()).hexdigest()
        if h in seen_hashes:          # unchanged chunk: skip re-embedding
            continue
        records.append({"id": f"{doc_id}#{i}", "doc_id": doc_id, "text": chunk, "hash": h,
                        "vector": embed(chunk), "model_id": EMBED_ID, "dims": 1024})
    return records
```

(Word count is a rough stand-in for tokens. For production use a tokenizer or structure-aware splitter.)

### FastAPI semantic search endpoint (in-memory demo)

```python
from fastapi import FastAPI
app = FastAPI()
DOCS = ["Employees get 24 days of paid leave.", "Laptops are replaced every 3 years.",
        "Expense claims must be filed within 30 days."]
VECS = [embed(d) for d in DOCS]          # done once at startup

@app.get("/search")
def search(q: str, k: int = 2):
    qv = embed(q)
    scored = sorted(zip(DOCS, (cosine(qv, v) for v in VECS)), key=lambda x: -x[1])
    return [{"text": t, "score": round(s, 3)} for t, s in scored[:k]]
```

Use a real vector store instead of a Python list beyond a few thousand chunks.

### LangChain

```python
from langchain_aws import BedrockEmbeddings
from langchain_core.vectorstores import InMemoryVectorStore

emb = BedrockEmbeddings(model_id=EMBED_ID, region_name="ap-south-1",
                        model_kwargs={"dimensions": 512, "normalize": True})
store = InMemoryVectorStore.from_texts(DOCS, embedding=emb)
print(store.similarity_search("how many holidays do I get?", k=1))
```

Swap `InMemoryVectorStore` for `OpenSearchVectorSearch` or `PGVector` in later topics.

### LangGraph

A retrieval node embeds the question and queries the vector store; a grading node decides whether results are relevant enough or the query should be rewritten (corrective RAG), all using the same `BedrockEmbeddings` instance.

### Vector databases

Configure the index dimension (e.g. 1,024) and metric (cosine/inner product) to match the model. Store `model_id` and `dims` in metadata so you can detect mixed vectors.

### Docker / compute

Embedding calls need only boto3 and an IAM role. Bulk ingestion: Lambda fan-out from SQS, ECS tasks, or Bedrock batch inference for millions of chunks.

---

## PART F: Practical Implementation

> **Cost:** embedding a few hundred sentences costs a fraction of a rupee. Nothing persists unless you create a vector store (not in this lab).

### 1. Prerequisites

Topic 11 setup; Titan Text Embeddings V2 available in your Region (check the model catalog; if not in `ap-south-1`, use a Region where it is, and note that in your config).

### 2. Console

Model catalog → search "Titan Text Embeddings V2" → open the card (model ID, dimensions, Regions, pricing). The chat playground doesn't apply to embeddings; use code.

### 3. CLI

```powershell
aws bedrock-runtime invoke-model --profile learn --region ap-south-1 `
  --model-id amazon.titan-embed-text-v2:0 `
  --body '{\"inputText\":\"What is RAG?\",\"dimensions\":256,\"normalize\":true}' `
  --cli-binary-format raw-in-base64-out emb.json
Get-Content emb.json | ConvertFrom-Json | Select-Object inputTextTokenCount
```

### 4. Project structure

```
embeddings-lab/
├── embed.py          # embed(), cosine()
├── chunking.py       # chunk_words(), hashing
├── compare_dims.py   # same queries at 256/512/1024, compare rankings
├── search_api.py     # FastAPI /search
└── data/policies.txt
```

### 5. Experiment: does dimension matter for your data?

1. Write 20 short policy sentences and 10 questions with the known correct sentence.
2. Embed everything at 256, 512 and 1,024 dims.
3. For each question, check if the correct sentence is the top-1 and in the top-3 (hit rate).
4. Compare hit rates and storage. This is a miniature retrieval evaluation, the habit you'll use in Topic 19–20.

### 6. IAM

```json
{"Effect": "Allow", "Action": "bedrock:InvokeModel",
 "Resource": "arn:aws:bedrock:ap-south-1::foundation-model/amazon.titan-embed-text-v2:0"}
```

### 7. Network

Same `bedrock-runtime` endpoint as chat models; VPC interface endpoint for private workloads.

### 8. Security

Embeddings are derived from your data and can leak information (approximate text can sometimes be reconstructed), so protect vector stores like the source data: encryption, access control, per-tenant filtering. Don't embed secrets.

### 9. Common errors

| Error | Cause | Fix |
|---|---|---|
| `ValidationException: Malformed input request` | Wrong field names (e.g. `text` instead of `inputText`) | Use the documented body |
| `ValidationException` on empty input | Empty string | Skip empty chunks |
| `ValidationException` on too-long input | > 8,192 tokens / 50,000 chars | Chunk first |
| Dimension mismatch in vector DB | Index 1,536, model 1,024 | Recreate index with correct dimension |
| `ThrottlingException` | RPM quota during bulk loads | Backoff, lower concurrency, batch inference |
| Poor results | Mixed models/dims, no normalisation, bad chunking | Re-embed consistently; evaluate |

### 10. Debugging

Print vector length and the norm (should be ~1.0 when normalised). Inspect top-k results for test questions. Check `inputTextTokenCount` to understand cost.

### 11. Cost

Embed once; hash to skip unchanged chunks; choose dims based on evaluation; use batch inference for big backfills.

### 12. Cleanup

Delete `emb.json`. Nothing else was created.

### Development vs production

| Dev | Prod |
|---|---|
| Python list + cosine | Vector DB with ANN index |
| Re-embed on every run | Hash-based incremental ingestion |
| Fixed-size chunks | Structure-aware chunking, evaluated |
| No metadata | `doc_id`, section, version, ACL tags, `model_id`, `dims` |

---

## PART G: Interview Preparation

**Question 1: What is an embedding and how is it used in RAG?**

**Answer:**
An embedding is a fixed-length numeric vector that captures the semantic meaning of content, so similar meanings produce nearby vectors. In RAG, documents are split into chunks, each chunk is embedded and stored in a vector database with its text and metadata. At query time the question is embedded with the same model, the vector database returns the nearest chunks by cosine similarity (or dot product), and those chunks are passed to the LLM as context to generate a grounded answer with citations.

**Why:**
It's the foundation of every retrieval system.

**Real-world example:**
An HR assistant embedding 400 policy PDFs with Titan V2 and retrieving the top 5 chunks for each employee question.

**Possible follow-up question:**
Why not just use keyword search?

**Follow-up answer:**
Keyword search misses synonyms and paraphrases ("leave" vs "holiday"), while embeddings capture meaning. But embeddings can miss exact matches like product codes or error IDs, so production systems often use hybrid search combining BM25 and vectors, then rerank.

---

**Question 2: How do you choose the embedding dimension, and what happens if you change it later?**

**Answer:**
Higher dimensions usually give better retrieval quality but cost more storage, memory and search latency. Titan V2 supports 1,024, 512 and 256. I'd run a retrieval evaluation on a labelled set of questions (hit rate, recall@k, MRR) at each dimension and pick the smallest that meets the quality bar given corpus size. Changing dimension (or model) later means re-embedding the entire corpus and rebuilding the index, because vectors from different models or dimensions aren't comparable.

**Why:**
It's a real cost/quality trade-off and a migration risk.

**Real-world example:**
A team with 50 million chunks chose 512 dims after evaluation showed a 1% recall drop but half the storage and faster queries.

**Possible follow-up question:**
How would you migrate to a new embedding model with zero downtime?

**Follow-up answer:**
Build a new index in parallel, re-embed everything into it (batch inference), dual-write new documents to both, evaluate the new index offline and with shadow traffic, then switch reads via config, and delete the old index after a rollback window.

---

**Question 3: Your RAG system retrieves irrelevant chunks. How do you debug embedding-related causes?**

**Answer:**
First confirm consistency: the same model, dimensions and normalisation for documents and queries, and the vector index metric matches (cosine/inner product for normalised vectors). Check chunking: chunks too large dilute meaning, too small lose context, and splitting tables or headings breaks coherence. Inspect retrieved chunks for test questions, and build an evaluation set to measure recall@k. Check language mismatch (query language vs document language). Add metadata filters to narrow the search, try hybrid search for exact terms, and add a reranker. Finally compare embedding models on your data.

**Why:**
Retrieval quality usually limits RAG quality more than the LLM.

**Real-world example:**
A team found half their index used an old model's vectors after a partial migration; re-embedding fixed precision.

**Possible follow-up question:**
What's a reranker?

**Follow-up answer:**
A cross-encoder model (e.g. Cohere Rerank or Amazon Rerank on Bedrock) that scores each query–chunk pair jointly. You retrieve, say, 50 candidates by vectors and rerank to the best 5, improving precision at modest cost. Covered in Topic 19.

---

**Question 4: What is a semantic cache and what are its risks?**

**Answer:**
A semantic cache stores previous question embeddings and their answers. When a new question's embedding is very close to a cached one (above a similarity threshold), you return the cached answer instead of calling the LLM, cutting cost and latency. Risks: returning a wrong answer when two questions are similar but differ in a key detail (dates, product names, user-specific data), serving stale answers after source documents change, and leaking one user's personalised answer to another. Mitigate with conservative thresholds, caching only non-personalised answers, scoping cache entries by tenant and document version, and TTLs.

**Why:**
It's a common cost optimisation question.

**Real-world example:**
An internal IT helpdesk bot served 35% of questions from cache with a 0.93 threshold and per-department cache scopes.

**Possible follow-up question:**
How do you choose the threshold?

**Follow-up answer:**
Label pairs of questions as "same answer" or "different answer", compute similarity distributions for both, and pick a threshold that keeps false matches very low; monitor user feedback after launch.

---

## PART H: Production Notes and Troubleshooting

### Production recommendations

- One embedding model + dimension per index, recorded in metadata and config.
- Incremental ingestion with content hashes; batch inference for backfills.
- Structure-aware chunking evaluated on real questions.
- Retrieval evaluation set maintained like unit tests.
- Access-control metadata on every chunk; filter at query time.

### Security vulnerabilities

| Risk | Prevention |
|---|---|
| Vector store exposes sensitive text/metadata | Encryption, IAM/fine-grained access, private networking |
| Cross-tenant retrieval | Tenant ID filter enforced server-side, or separate indexes |
| Poisoned documents in corpus | Ingestion review, source allow-lists, provenance metadata |
| Embedding inversion | Treat vectors as sensitive as the text |

### Performance and scalability

Parallel embedding with bounded concurrency; batch inference for millions of chunks; smaller dims or binary vectors at massive scale; ANN indexes tuned (Topic 17).

### Common mistakes

Different models for docs and queries; forgetting `normalize`; wrong index dimension; chunking tables badly; re-embedding everything nightly; no metadata.

### Troubleshooting

| Symptom | Check |
|---|---|
| Similarity scores all ~0.9 | Very short/generic chunks; boilerplate text dominating |
| Exact codes not found | Add keyword/hybrid search |
| Results good in English, poor in Hindi | Multilingual model evaluation |
| Ingestion slow / throttled | RPM quota, concurrency, batch inference |

### Cost and fault tolerance

Embedding cost is low; storage and re-embedding are the real costs. Make ingestion idempotent (same chunk ID + hash) so retries are safe.

---

## PART I: Quick Revision

**Important points**

1. Embedding = vector of meaning; similar meaning → close vectors.
2. Titan Text Embeddings V2: `amazon.titan-embed-text-v2:0`, 8,192 tokens, 1,024/512/256 dims, `normalize`, float/binary.
3. Called via InvokeModel; throttled by RPM.
4. Same model + dims + normalisation for documents and queries; index metric must match.
5. Chunking quality strongly affects retrieval.
6. Changing model/dims = re-embed everything.
7. Nova Multimodal Embeddings for text + images + video + audio in one space.

**Key terminology:** embedding, dimension, normalisation, cosine similarity, chunking, overlap, top-k, ANN, binary embeddings, semantic cache.

**Interview concepts:** embeddings in RAG, dimension trade-offs, debugging bad retrieval, semantic cache risks, zero-downtime model migration.

**Real-world takeaway:** retrieval quality is mostly decided by chunking and embedding consistency, so evaluate it like code.

**Common mistakes:** mixed models, wrong dimensions, no metadata, re-embedding unchanged data.

**Production considerations:** incremental ingestion, ACL metadata, evaluation sets, batch inference for backfills.

**Next topic:** [Topic 13: Amazon Bedrock Knowledge Bases](13-bedrock-knowledge-bases.md)

---

### References

- [Amazon Titan Text Embeddings models](https://docs.aws.amazon.com/bedrock/latest/userguide/titan-embedding-models.html)
- [Amazon Nova Multimodal Embeddings model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-amazon-nova-multimodal-embeddings.html)
- [Batch inference](https://docs.aws.amazon.com/bedrock/latest/userguide/batch-inference.html)
- [Inference using the Invoke API](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-api.html)
