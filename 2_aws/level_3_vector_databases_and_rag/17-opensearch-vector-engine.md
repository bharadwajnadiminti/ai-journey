# Topic 17: Amazon OpenSearch Vector Engine

**Level 3: Vector Databases and RAG on AWS** · Topic 17 of 42 · Previous: [Topic 16: Model Evaluation and Fine-Tuning](../level_2_aws_generative_ai_services/16-model-evaluation-finetuning.md) · Next: [Topic 18: Aurora PostgreSQL with pgvector](18-aurora-pgvector.md)

---

## PART A: Topic Overview

### 1. What is the OpenSearch vector engine?

**Amazon OpenSearch Service** is AWS's managed version of OpenSearch, an open-source search and analytics engine (a fork of Elasticsearch). Its **k-NN / vector search** features let you store embeddings in a `knn_vector` field and find the nearest vectors quickly, while still offering classic **keyword (BM25) search**, filters and aggregations. That combination makes it one of the most common vector databases for RAG on AWS.

It comes in two deployment options:

| Option | What it is |
|---|---|
| **OpenSearch Service managed domains (clusters)** | You choose instance types, node counts, storage; full control of plugins and tuning |
| **OpenSearch Serverless** (vector search collection type) | No clusters to size; capacity in OpenSearch Compute Units (OCUs) scales automatically. Since late 2026 there are two architectures: **Classic** (minimum capacity always billed) and **NextGen** (console default; compute and storage decoupled, compute scales to zero when idle) |

Analogy: a huge library with two catalogues in one system. The old card catalogue finds books by exact words in the title (keyword search). The new "similar books" map finds books by meaning (vector search). OpenSearch lets a librarian use both catalogues at once and merge the results (hybrid search).

### 2. Why is it important for an AI engineer?

- It's the default vector store for Bedrock Knowledge Bases (quick create).
- It's the go-to choice when you need **hybrid search** (keyword + vector) with filters at scale.
- Many enterprises already run OpenSearch/Elasticsearch for logs and search, so adding vectors is natural.
- Interviewers ask about HNSW, k-NN parameters, hybrid scoring and Serverless vs managed trade-offs.

### 3. What problem does it solve?

| Problem | OpenSearch answer |
|---|---|
| Find semantically similar chunks among millions in milliseconds | Approximate k-NN (HNSW/IVF via Faiss or Lucene engines) |
| Pure vector search misses exact codes/names | BM25 keyword search + **hybrid query** with score normalisation |
| Restrict results by tenant, date, department | Filters on metadata fields during k-NN search |
| Scale and HA without running servers | Serverless collections or multi-AZ managed domains |
| Memory cost of billions of vectors | Quantisation (fp16, byte, binary) and disk-based vector search on managed domains |

### 4. Where is it used?

RAG retrieval, semantic product search, hybrid enterprise search, recommendations, duplicate detection, log/semantic analytics, and as the memory store for agents.

### 5. Why do organisations choose it?

Mature full-text search plus vectors in one engine, horizontal scaling, rich filtering, managed security (IAM, VPC, encryption, fine-grained access control), and native integration with Bedrock Knowledge Bases.

### 6. Advantages and limitations

| Advantages | Limitations |
|---|---|
| Hybrid search, filters, aggregations in one query | More concepts to learn (mappings, engines, shards, pipelines) |
| Scales to billions of vectors | Managed domains need sizing and ops; HNSW memory heavy |
| Serverless option (NextGen scales to zero) | Serverless has feature differences vs managed (e.g. no in-cluster ML inference on NextGen vector collections: embed in your app) |
| Integrated with Bedrock KBs | Classic Serverless has an always-on minimum cost |
| Open source, portable skills | Eventual consistency: newly indexed docs appear after refresh |

### 7. When to choose OpenSearch vs alternatives

| Need | Choose |
|---|---|
| Hybrid keyword + vector search with heavy filtering, high QPS | **OpenSearch** |
| Already on PostgreSQL, moderate scale, want SQL joins and transactions | Aurora PostgreSQL + pgvector (Topic 18) |
| Very large, low-cost vector storage with relaxed latency | Amazon S3 Vectors |
| Graph relationships + vectors | Neptune Analytics |
| Tiny dataset/prototype | In-memory (FAISS, LangChain InMemoryVectorStore) |

---

## PART B: Important Concepts

### 1. Core terminology

| Term | Meaning |
|---|---|
| **Domain** | A managed OpenSearch cluster |
| **Collection** | Serverless grouping of indexes (types: search, time series, vector search) |
| **Index** | Like a table: documents with a mapping (schema) |
| **Mapping** | Field types: `text`, `keyword`, `integer`, `date`, `knn_vector` |
| **Shard / replica** | Partitions of an index and their copies (managed domains) |
| **`knn_vector`** | Field type for embeddings with `dimension` and a `method` |
| **Engine** | Library implementing ANN: `faiss` (recommended in most cases) or `lucene` (older `nmslib` deprecated) |
| **Space type** | Distance: `l2`, `cosinesimil`, `innerproduct` |
| **OCU** | OpenSearch Compute Unit (Serverless capacity) |
| **Search pipeline** | Processors applied at query time (e.g. score normalisation for hybrid) |

### 2. ANN algorithms

| Algorithm | How it works | Pros | Cons |
|---|---|---|---|
| **HNSW** (Hierarchical Navigable Small World) | Multi-layer graph; search hops from coarse to fine layers | High recall, low latency, no training | Memory heavy; slower builds |
| **IVF** (Inverted File) | Clusters vectors; searches nearest clusters | Less memory, good for huge sets | Needs training; tuning `nlist`/`nprobes` |
| Exact (script score / brute force) | Compares with every vector | Perfect recall | Slow at scale; OK after strict filters |

HNSW parameters:

| Parameter | Effect | Trade-off |
|---|---|---|
| `m` | Links per node | Higher = better recall, more memory |
| `ef_construction` | Candidates during build | Higher = better graph, slower indexing |
| `ef_search` | Candidates during query | Higher = better recall, slower queries |

### 3. Index mapping example

```json
{
  "settings": {"index.knn": true},
  "mappings": {"properties": {
    "text":      {"type": "text"},
    "doc_id":    {"type": "keyword"},
    "tenant_id": {"type": "keyword"},
    "updated":   {"type": "date"},
    "embedding": {"type": "knn_vector", "dimension": 1024,
                  "method": {"name": "hnsw", "space_type": "cosinesimil", "engine": "faiss",
                             "parameters": {"m": 16, "ef_construction": 128}}}
  }}
}
```

The `dimension` must equal the embedding model's output (Titan V2 default 1,024).

### 4. Query types

| Query | Purpose |
|---|---|
| `knn` | Vector similarity: `{"knn": {"embedding": {"vector": [...], "k": 10, "filter": {...}}}}` |
| `match` / `multi_match` | BM25 keyword search |
| `bool` + `filter` | Exact constraints (tenant, date) |
| `hybrid` | Runs several sub-queries (e.g. match + knn); a **search pipeline** normalises and combines scores |

### 5. Hybrid search and score normalisation

BM25 scores (unbounded) and vector scores (0–1-ish) are on different scales. A **normalization processor** in a search pipeline rescales each sub-query's scores (e.g. `min_max`) and combines them (e.g. weighted `arithmetic_mean`, weights like 0.3 keyword / 0.7 vector). Alternatively, **Reciprocal Rank Fusion (RRF)** combines by rank instead of score (supported in recent OpenSearch versions).

### 6. Filtering strategies

| Strategy | Behaviour | Risk |
|---|---|---|
| Efficient filtering in k-NN (filter inside the `knn` clause) | Engine applies filter during/around ANN search | Recommended for most cases |
| Post-filtering (bool filter after knn) | k results found first, then filtered | May return fewer than k results |
| Exact search after strict filter | Brute force on the small filtered set | Fine when filter is very selective |

### 7. Memory and quantisation (managed domains)

Approximate memory for HNSW float32 ≈ `1.1 × (4 × dimension + 8 × m) × number_of_vectors` bytes.

Example: 10 million vectors × 1,024 dims, m = 16 → about 1.1 × (4,096 + 128) × 10M ≈ 46 GB of native memory for graphs (plus replicas).

| Technique | Saving | Cost |
|---|---|---|
| fp16 / byte quantisation | 2× / 4× less memory | Small recall loss |
| Binary quantisation | Up to 32× | Larger recall loss; rescoring helps |
| Disk-based vector search (`on_disk` mode with compression) | Much lower memory; vectors on disk, rescoring | Higher latency |
| Smaller embedding dimension | Proportional | Re-embed; possible quality loss |

### 8. Security

| Layer | Managed domain | Serverless |
|---|---|---|
| Network | VPC access or public with policies | Network policies (public or VPC endpoint) |
| Encryption at rest | KMS | Encryption policies (AWS-owned or customer managed KMS key) |
| AuthN/AuthZ | IAM (SigV4), fine-grained access control (users, roles, document/field-level security) | **Data access policies** mapping IAM principals to collections/indexes |
| Signing service name | `es` | `aoss` |

### 9. Cost model

| Option | Cost drivers |
|---|---|
| Managed domain | Instance hours (data + master nodes), EBS storage, UltraWarm/cold storage, data transfer |
| Serverless Classic | Indexing + search OCU-hours with minimum capacity, storage |
| Serverless NextGen | Indexing and search OCU-hours billed independently (scale to zero after ~10 idle minutes), storage, GPU acceleration line item for vector index builds |

### 10. Managed domain vs Serverless

| | Managed domain | Serverless |
|---|---|---|
| Capacity planning | You size instances/shards | Automatic |
| Control and plugins | Full (ML Commons, custom settings) | Limited, curated |
| Idle cost | Instances always billed | Classic: minimum OCUs; NextGen: compute to zero |
| Best for | Large, steady, highly tuned workloads | Spiky/unpredictable or quick-start workloads, Bedrock KBs |

---

## PART C: Visual Learning

> Official diagrams are on the linked pages; diagrams here are Mermaid.

### Diagram 1: HNSW search intuition

```mermaid
flowchart TB
    subgraph L2["Layer 2 (few nodes, long links)"]
        A2(("entry")) --> B2(("n7"))
    end
    subgraph L1["Layer 1 (more nodes)"]
        B1(("n7")) --> C1(("n12")) --> D1(("n30"))
    end
    subgraph L0["Layer 0 (all vectors, short links)"]
        D0(("n30")) --> E0(("n31")) --> F0(("n33 ✓ nearest"))
    end
    B2 -.descend.-> B1
    D1 -.descend.-> D0
```

Official reference: [Approximate k-NN search (OpenSearch documentation)](https://docs.opensearch.org/docs/latest/vector-search/vector-search-techniques/approximate-knn/)

**Explanation:** search starts at the sparse top layer, jumps close to the target quickly, then refines in denser layers, which is why HNSW is fast without comparing against every vector.

### Diagram 2: Hybrid search pipeline

```mermaid
flowchart LR
    Q["Query: 'error E-4012 when uploading'"] --> K["BM25 match on text<br/>(finds exact 'E-4012')"]
    Q --> EMB["Embed query (Titan)"] --> V["k-NN on embedding<br/>(finds 'upload fails' docs)"]
    K --> N["Search pipeline:<br/>normalise (min_max) + combine (0.3 / 0.7)"]
    V --> N
    N --> R["Top-k hybrid results → reranker → LLM"]
```

Official reference: [The next generation of Amazon OpenSearch Serverless (AWS Big Data blog)](https://aws.amazon.com/blogs/big-data/the-next-generation-of-amazon-opensearch-serverless-built-from-the-ground-up-for-agents/)

**Explanation:** each sub-query finds different strengths; normalisation puts scores on the same scale before combining.

---

## PART D: AI Engineering Use Case

### Business problem

A SaaS company offers an in-app "Ask the docs" assistant for 800 customer tenants. Each tenant uploads its own runbooks and tickets (40 million chunks total). Users search error codes and natural-language questions. Strict tenant isolation, sub-300 ms retrieval, spiky traffic during business hours.

### Services involved

OpenSearch Serverless (NextGen vector search collection), Titan Text Embeddings V2, Bedrock Rerank (in a supported Region) or self-hosted reranker, Bedrock Converse, Lambda ingestion from SQS, S3, IAM data access policies, CloudWatch.

### Architecture

```mermaid
flowchart TB
    UP["Tenant uploads to S3 (prefix per tenant)"] --> SQS["SQS"] --> ING["Lambda: parse, chunk, embed"]
    ING -->|"bulk index (tenant_id field)"| AOSS["OpenSearch Serverless<br/>vector collection"]
    U["User (JWT: tenant_id)"] --> API["API (ECS/Lambda)"]
    API -->|"hybrid query + filter tenant_id"| AOSS
    API --> RR["Rerank top 30 → 5"]
    API -->|"Converse with 5 chunks"| FM["Bedrock FM"]
    AOSS -.metrics.-> CW["CloudWatch"]
```

### Flow

1. Ingestion Lambda chunks documents, embeds with Titan, bulk-indexes `{text, embedding, tenant_id, doc_id, updated}`.
2. Query: API takes `tenant_id` from the verified JWT, runs a hybrid query (BM25 + k-NN) with a `tenant_id` filter in both sub-queries.
3. Reranks 30 candidates to 5, sends them to the LLM, returns answer with citations.

### Why this design

Hybrid handles error codes and paraphrases; filter-based tenancy keeps one index manageable for 800 tenants; NextGen scales down overnight; reranking improves precision.

### Failure handling

| Failure | Handling |
|---|---|
| Bulk indexing throttled (429) | Backoff; SQS buffering; smaller batches |
| First request after idle is slow (~10 s) | Warm-up query before business hours |
| Missing tenant filter bug | Centralised query builder with tests; separate index per large tenant |
| Index mapping wrong dimension | Versioned index templates; alias switch on re-index |

### Security and performance

Data access policy grants the API role read-only and the ingestion role write on the index only; network policy restricts to VPC endpoint; KMS encryption policy; aliases (`docs-current`) to swap re-built indexes without downtime.

---

## PART E: Integration with AI Engineering Technologies

### Python client with IAM signing (Serverless)

```python
# pip install opensearch-py boto3
import boto3
from opensearchpy import OpenSearch, RequestsHttpConnection, AWSV4SignerAuth

REGION = "ap-south-1"
HOST = "<collection-id>.<region>.aoss.amazonaws.com"     # use the endpoint shown for your collection
creds = boto3.Session(profile_name="learn").get_credentials()
auth = AWSV4SignerAuth(creds, REGION, "aoss")             # "es" for managed domains

client = OpenSearch(hosts=[{"host": HOST, "port": 443}], http_auth=auth, use_ssl=True,
                    verify_certs=True, connection_class=RequestsHttpConnection, timeout=30)
```

### Create index and bulk-index embeddings

```python
import json
from opensearchpy import helpers

rt = boto3.Session(profile_name="learn").client("bedrock-runtime", region_name=REGION)

def embed(text: str) -> list[float]:
    r = rt.invoke_model(modelId="amazon.titan-embed-text-v2:0",
                        body=json.dumps({"inputText": text, "dimensions": 1024, "normalize": True}))
    return json.loads(r["body"].read())["embedding"]

INDEX = "docs-v1"
client.indices.create(index=INDEX, body={
    "settings": {"index.knn": True},
    "mappings": {"properties": {
        "text": {"type": "text"}, "tenant_id": {"type": "keyword"}, "doc_id": {"type": "keyword"},
        "embedding": {"type": "knn_vector", "dimension": 1024,
                      "method": {"name": "hnsw", "space_type": "cosinesimil", "engine": "faiss"}}}}})

chunks = [("t1", "kb-1", "Error E-4012 means the upload exceeded 25 MB."),
          ("t1", "kb-2", "To reset your API key, open Settings > Security."),
          ("t2", "kb-9", "Our refund window is 14 days.")]
actions = [{"_index": INDEX, "_source": {"tenant_id": t, "doc_id": d, "text": x, "embedding": embed(x)}}
           for t, d, x in chunks]
helpers.bulk(client, actions)   # Serverless doesn't support custom _id on some collection types; let it assign IDs
```

### k-NN query with tenant filter

```python
def vector_search(question: str, tenant: str, k: int = 5):
    body = {"size": k, "_source": ["text", "doc_id"],
            "query": {"knn": {"embedding": {"vector": embed(question), "k": k,
                                            "filter": {"term": {"tenant_id": tenant}}}}}}
    return [(h["_score"], h["_source"]["text"]) for h in client.search(index=INDEX, body=body)["hits"]["hits"]]

print(vector_search("upload too big error", "t1"))
```

### Hybrid query with a normalisation pipeline

```python
client.transport.perform_request("PUT", "/_search/pipeline/hybrid-pipe", body={
    "phase_results_processors": [{"normalization-processor": {
        "normalization": {"technique": "min_max"},
        "combination": {"technique": "arithmetic_mean", "parameters": {"weights": [0.3, 0.7]}}}}]})

def hybrid_search(question: str, tenant: str, k: int = 5):
    f = {"term": {"tenant_id": tenant}}
    body = {"size": k, "_source": ["text"], "query": {"hybrid": {"queries": [
        {"bool": {"must": {"match": {"text": question}}, "filter": f}},
        {"knn": {"embedding": {"vector": embed(question), "k": k, "filter": f}}}]}}}
    res = client.search(index=INDEX, body=body, params={"search_pipeline": "hybrid-pipe"})
    return [h["_source"]["text"] for h in res["hits"]["hits"]]
```

Check that your collection/domain version supports the hybrid query and pipeline features you use.

### FastAPI

Create the OpenSearch client once at startup; expose `/search` and `/ask`; derive `tenant` from the auth dependency; set timeouts; return scores for debugging in non-prod only.

### LangChain

```python
from langchain_aws import BedrockEmbeddings
from langchain_community.vectorstores import OpenSearchVectorSearch

emb = BedrockEmbeddings(model_id="amazon.titan-embed-text-v2:0", region_name=REGION)
vs = OpenSearchVectorSearch(opensearch_url=f"https://{HOST}", index_name=INDEX, embedding_function=emb,
                            http_auth=auth, use_ssl=True, verify_certs=True,
                            connection_class=RequestsHttpConnection, engine="faiss",
                            vector_field="embedding", text_field="text")
docs = vs.similarity_search("upload error", k=3, efficient_filter={"term": {"tenant_id": "t1"}})
```

(Parameter names vary across `langchain-community` versions; check the docstring.)

### LangGraph

Use hybrid search as a retrieval node; add a grading node and, if grades are low, a query-rewrite node that retries with different keywords.

### Bedrock Knowledge Bases

Point a KB at an OpenSearch Serverless or managed index (field mapping for vector, text, metadata) to get managed ingestion while keeping OpenSearch for custom queries.

---

## PART F: Practical Implementation

> **⚠️ BILLABLE:** OpenSearch Serverless bills OCU-hours and storage. **Classic** collections bill a minimum capacity every hour even when idle; **NextGen** collections scale compute to zero after ~10 idle minutes but still bill storage. A managed domain bills instance hours continuously (a small dev domain may be Free Tier-eligible on some instance types; check). **Delete the collection and its policies after the lab.**

### 1. Prerequisites

SSO profile; Titan embeddings access; Python packages `opensearch-py`, `boto3`.

### 2. Console steps (Serverless)

1. OpenSearch Service → **Serverless → Collections → Create collection**.
2. Type: **Vector search**. Use **Express Create** for the quickest start (policies can be added later) or standard create to set encryption, network and data access policies.
3. Data access policy: grant your SSO role (and later app roles) `aoss:*Index` and `aoss:*Document` permissions on the collection's indexes.
4. Note the collection endpoint.
5. Run the Python code above to create the index, index sample chunks and search.
6. Open **Dashboards** (if enabled) or use the API to inspect the index.

### 3. CLI

```powershell
aws opensearchserverless list-collections --profile learn --region ap-south-1
aws opensearchserverless batch-get-collection --names my-vectors --profile learn --region ap-south-1 `
  --query "collectionDetails[0].collectionEndpoint"
aws opensearchserverless list-access-policies --type data --profile learn --region ap-south-1
```

### 4. Project structure

```
opensearch-lab/
├── os_client.py         # signed client factory
├── create_index.py      # versioned mapping (docs-v1) + alias docs-current
├── ingest.py            # chunk, embed, bulk
├── search.py            # vector, keyword, hybrid; compare results
└── eval_retrieval.py    # recall@5 on labelled questions
```

### 5. IAM / data access

- IAM: `aoss:APIAccessAll` on the collection ARN for principals that call the data plane, plus management actions for admins.
- Data access policy (resource-based, inside OpenSearch Serverless): which principals can do which index/document operations. Both are required.

### 6. Network

Public network policy for the lab; in production use VPC endpoints (`aoss` interface endpoint) and restrict network policies to them. Managed domains: VPC-only domains with security groups.

### 7. Security best practices

Separate roles for ingest (write) and query (read); tenant filters from verified identity (or index per tenant for strict isolation); KMS customer managed keys for regulated data; fine-grained access control on managed domains; audit logs.

### 8. Common errors

| Error | Cause | Fix |
|---|---|---|
| 403 `security_exception` | Missing data access policy or IAM `aoss:APIAccessAll` | Add both |
| 403 on signing | Wrong service name (`es` vs `aoss`) or Region | Use `aoss` for Serverless |
| `mapper_parsing_exception` dimension | Vector length ≠ mapping dimension | Match model dims |
| Search returns fewer than k with filters | Post-filtering | Put filter inside `knn` clause |
| New docs not found immediately | Refresh interval / eventual consistency | Wait or refresh (managed); design for delay |
| 429 Too Many Requests | Indexing/search capacity limits | Backoff, batch, raise max OCU |

### 9. Debugging

Use `_explain` / profile API on managed domains; compare vector-only vs keyword-only vs hybrid results for a test set; check OCU metrics and search latency in CloudWatch.

### 10. Cost

NextGen Serverless for spiky workloads; managed domains with reserved instances for steady large workloads; quantisation or disk mode for memory; smaller dims; delete idle collections; set max OCU limits.

### 11. Cleanup

Delete index → collection → data access, network and encryption policies (and collection group for NextGen) → VPC endpoints if created.

### Development vs production

| Dev | Prod |
|---|---|
| Express Create, public | VPC endpoints, KMS, strict data access policies |
| Single index | Versioned indexes + aliases |
| Default HNSW params | Tuned on recall/latency benchmarks |
| Manual tests | Retrieval evaluation in CI; dashboards and alarms |

---

## PART G: Interview Preparation

**Question 1: How does vector search work in OpenSearch?**

**Answer:**
You create an index with `index.knn` enabled and a `knn_vector` field whose dimension matches the embedding model, choosing a method (usually HNSW), engine (Faiss or Lucene) and space type (cosine, L2 or inner product). Documents are indexed with their text, metadata and embedding, and the engine builds an approximate nearest neighbour graph. At query time you embed the question and send a `knn` query with the vector and k, optionally with a filter, and OpenSearch returns the closest documents by the chosen distance. It can be combined with BM25 keyword queries in a hybrid query, using a search pipeline to normalise and combine scores.

**Why:**
Core knowledge for the most common AWS vector store.

**Real-world example:**
A support search over 40 million chunks using Faiss HNSW with tenant filters and hybrid scoring.

**Possible follow-up question:**
What do `m`, `ef_construction` and `ef_search` control?

**Follow-up answer:**
`m` is the number of graph links per node (recall vs memory), `ef_construction` the candidate list size while building (graph quality vs indexing speed), and `ef_search` the candidate list size while querying (recall vs latency). Tune them on a benchmark of your own queries.

---

**Question 2: Why use hybrid search, and how do you combine keyword and vector scores?**

**Answer:**
Vector search captures meaning but can miss exact tokens like error codes, product SKUs or names, while BM25 is precise on exact terms but misses paraphrases. Hybrid search runs both and merges results. Because BM25 scores are unbounded and vector scores are on a different scale, you normalise each sub-query's scores (for example min-max) and combine them with weights (for example 0.3 keyword, 0.7 vector) using a search pipeline normalisation processor, or use reciprocal rank fusion, which combines by rank. Weights are tuned on an evaluation set.

**Why:**
Hybrid search is a standard production RAG improvement.

**Real-world example:**
Adding BM25 raised recall@5 for queries containing error codes from 58% to 91%.

**Possible follow-up question:**
When would RRF be better than score normalisation?

**Follow-up answer:**
When score distributions are unstable or not comparable across queries; RRF only uses rank positions, so it's robust and needs little tuning, though weighted normalisation can perform better when carefully tuned.

---

**Question 3: OpenSearch Serverless or a managed domain for a vector workload?**

**Answer:**
Serverless removes capacity planning and suits spiky or unpredictable traffic, quick starts, and Bedrock Knowledge Bases. The NextGen architecture decouples compute and storage, autoscales in seconds and scales compute to zero when idle, while Classic collections bill a minimum capacity. Managed domains give full control: instance types, shard layout, plugins like ML Commons, quantisation and disk-based modes, and can be cheaper for large steady workloads with reserved instances. I'd choose Serverless for variable or moderate workloads and a managed domain for very large, steady, highly tuned workloads or when needing features Serverless doesn't support.

**Why:**
Tests cost and operations judgement.

**Real-world example:**
A team moved a dev/test KB fleet to NextGen collections to stop paying for idle capacity overnight.

**Possible follow-up question:**
What's a cold-start consideration with scale-to-zero?

**Follow-up answer:**
After about 10 idle minutes compute is released; the next request is queued while capacity returns (roughly 10 seconds). Warm the collection with a lightweight query before known traffic spikes.

---

**Question 4: How do you implement multi-tenant isolation in an OpenSearch vector index?**

**Answer:**
Options: a shared index with a `tenant_id` keyword field and a mandatory filter on every query (efficient filtering inside the k-NN clause), built server-side from verified identity; an index (or collection) per tenant for stronger isolation and easier deletion; or a hybrid with large tenants on dedicated indexes. Access control via data access policies or fine-grained access control can restrict which roles access which indexes, and document-level security on managed domains can enforce tenant filters in the engine. Testing must verify no query path omits the filter.

**Why:**
Multi-tenancy is a frequent SaaS AI interview scenario.

**Real-world example:**
800 small tenants on a shared index with filters; three enterprise tenants with dedicated indexes and customer managed keys.

**Possible follow-up question:**
What's the downside of an index per tenant?

**Follow-up answer:**
Operational overhead and resource usage grow with tenant count (many small indexes and shards, mapping changes applied everywhere), so it suits fewer, larger tenants.

---

## PART H: Production Notes and Troubleshooting

### Production recommendations

- Versioned indexes behind aliases; re-index and switch alias for mapping/model changes.
- Hybrid search + reranking for RAG; tune weights with evaluation data.
- Efficient filtering for tenancy/ACLs; identity-derived filters.
- Capacity limits (max OCU) and alarms; warm-up for scale-to-zero.
- Snapshots/backups (managed) and IaC for collections and policies.

### Security vulnerabilities

| Risk | Prevention |
|---|---|
| Public collection with broad data access | VPC endpoints, least-privilege data access policies |
| Cross-tenant leakage | Mandatory filters, per-tenant indexes, tests |
| Unencrypted sensitive data | Customer managed KMS keys |
| Over-privileged app role writing to index | Separate read/write roles |

### Performance and scalability

Tune HNSW parameters; quantisation for memory; keep `k` and `size` small; filter early; batch bulk indexing; monitor p95 latency and recall.

### Common mistakes

Wrong signing service; mapping dimension mismatch; post-filtering instead of efficient filtering; no aliases; leaving Classic collections idle; no retrieval evaluation.

### Troubleshooting

| Symptom | Check |
|---|---|
| Good docs missing | Hybrid weights, filters, ef_search, chunking |
| High latency | k/size, filters, OCU limits, cold start |
| Indexing slow | Bulk size, refresh interval, GPU acceleration (NextGen), capacity |
| Costs high | Idle Classic collection, over-provisioned domain, unquantised vectors |

### Fault tolerance

Serverless and multi-AZ managed domains replicate data across AZs; use snapshots (managed) and keep source data in S3 to rebuild indexes.

---

## PART I: Quick Revision

**Important points**

1. `knn_vector` field + HNSW (Faiss/Lucene) + space type; dimension = model dims.
2. Hybrid = BM25 + k-NN with normalisation (min-max + weights) or RRF.
3. Put filters inside the `knn` clause (efficient filtering).
4. Serverless: Classic (minimum OCUs) vs NextGen (compute scales to zero, ~10 s warm-up); managed domains for full control.
5. Security: IAM + data access policies (`aoss`), network policies, KMS.
6. Aliases for zero-downtime re-indexing.

**Key terminology:** domain, collection, index, mapping, knn_vector, HNSW, m, ef_search, engine, space type, hybrid query, search pipeline, RRF, OCU, data access policy.

**Interview concepts:** how k-NN works, hybrid scoring, Serverless vs managed, multi-tenancy.

**Real-world takeaway:** OpenSearch shines when you need keyword + vector + filters together at scale.

**Common mistakes:** signing/service errors, dimension mismatch, post-filtering, idle costs.

**Production considerations:** aliases, evaluation, capacity limits, warm-up, least-privilege policies.

**Next topic:** [Topic 18: Amazon Aurora PostgreSQL with pgvector](18-aurora-pgvector.md)

---

### References

- [Approximate k-NN search (OpenSearch documentation)](https://docs.opensearch.org/docs/latest/vector-search/vector-search-techniques/approximate-knn/)
- [The next generation of Amazon OpenSearch Serverless (AWS Big Data blog)](https://aws.amazon.com/blogs/big-data/the-next-generation-of-amazon-opensearch-serverless-built-from-the-ground-up-for-agents/)
- [The role of vector datastores in generative AI applications (AWS Database blog)](https://aws.amazon.com/blogs/database/the-role-of-vector-datastores-in-generative-ai-applications/)
- [Amazon OpenSearch Serverless NextGen considerations](https://docs.aws.amazon.com/solutions/latest/migration-assistant-for-amazon-opensearch-service/tdvk-serverless.html)
