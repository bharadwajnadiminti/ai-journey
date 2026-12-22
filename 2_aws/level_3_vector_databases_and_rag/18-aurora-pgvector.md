# Topic 18: Amazon Aurora PostgreSQL with pgvector

**Level 3: Vector Databases and RAG on AWS** · Topic 18 of 42 · Previous: [Topic 17: OpenSearch Vector Engine](17-opensearch-vector-engine.md) · Next: [Topic 19: Retrieval Techniques](19-retrieval-techniques.md)

---

## PART A: Topic Overview

### 1. What is Aurora PostgreSQL with pgvector?

**Amazon Aurora PostgreSQL-Compatible Edition** is AWS's managed, high-performance PostgreSQL database: storage replicated six ways across three Availability Zones, fast failover, read replicas and an **Aurora Serverless** option (called Aurora Serverless until AWS renamed it in April 2026) that scales capacity in ACUs (Aurora Capacity Units). **pgvector** is an open-source PostgreSQL extension that adds a `vector` data type, distance operators and ANN indexes (**HNSW** and **IVFFlat**). Together they turn a regular relational database into a vector database.

Recent Aurora PostgreSQL versions (17.4+, 16.8+, 15.12+, 14.17+, 13.20+) support **pgvector 0.8.0**, which added iterative index scans for better filtered queries.

Analogy: instead of building a separate warehouse for your "similar items" catalogue, you add a new aisle to the supermarket you already run. Same staff, same security guards, same tills (SQL, backups, IAM), one more kind of shelf (vectors).

### 2. Why is it important for an AI engineer?

- Many companies already store users, documents, orders and permissions in PostgreSQL. Keeping vectors next to that data allows **SQL joins, transactions and permission checks** in one query.
- It's a supported vector store for Bedrock Knowledge Bases.
- Data analysts and backend engineers already know SQL, which lowers the learning curve. That's a real advantage for you coming from a data analyst background.
- "Postgres + pgvector vs a dedicated vector DB" is a classic interview discussion.

### 3. What problem does it solve?

| Problem | pgvector on Aurora |
|---|---|
| Running and syncing a separate vector database | Vectors live in the same database as business data |
| Filtering by complex business rules (joins, permissions) | Plain SQL `WHERE` and `JOIN` with vector ordering |
| Keyword + vector (hybrid) search | PostgreSQL full-text search (`tsvector`) + pgvector, combined in SQL |
| Consistency between metadata and vectors | ACID transactions |
| HA and backups | Aurora multi-AZ storage, automated backups, point-in-time recovery |

### 4. Where is it used?

RAG over product catalogues and documents stored in Postgres, semantic search inside SaaS apps, recommendation ("customers who viewed similar"), deduplication, agent memory stores, multi-tenant document assistants.

### 5. Why do organisations choose it?

Familiar tooling and skills, one fewer system to secure and operate, transactional consistency, cost efficiency at small-to-medium scale, and Aurora's availability features.

### 6. Advantages and limitations

| Advantages | Limitations |
|---|---|
| SQL joins, filters, transactions with vectors | At very large scale (hundreds of millions+ vectors, high QPS) needs careful tuning/partitioning |
| Same security, backup, monitoring as your app DB | HNSW index builds are memory- and time-intensive |
| Hybrid search possible in SQL | Full-text relevance less advanced than OpenSearch BM25 features |
| Aurora Serverless scales capacity (including to 0 ACUs when configured, with resume latency) | Vector search load competes with OLTP traffic unless separated (read replicas) |
| Bedrock KB integration | Filtered ANN queries need care (iterative scans, partial indexes, partitions) |

### 7. When to choose pgvector vs alternatives

| Situation | Choose |
|---|---|
| Data already in Postgres; < tens of millions of vectors; need joins/permissions | **Aurora pgvector** |
| Heavy hybrid search with advanced text relevance, very high QPS | OpenSearch (Topic 17) |
| Massive, rarely queried vector archive at the lowest cost | S3 Vectors |
| Simple managed RAG with no DB skills | Bedrock KB with any supported store |
| Tiny prototype | Local Postgres in Docker or in-memory store |

---

## PART B: Important Concepts

### 1. pgvector data types

| Type | Meaning | Use |
|---|---|---|
| `vector(n)` | float32 vector, n dimensions | Default |
| `halfvec(n)` | float16 vector | Half the storage/memory; small recall impact |
| `bit(n)` | Binary vector | Binary quantisation, first-stage retrieval |
| `sparsevec(n)` | Sparse vector | Sparse embeddings |

### 2. Distance operators

| Operator | Distance | Index opclass | Use when |
|---|---|---|---|
| `<->` | Euclidean (L2) | `vector_l2_ops` | Model expects L2 |
| `<=>` | Cosine distance (1 − cosine similarity) | `vector_cosine_ops` | Most text embeddings |
| `<#>` | Negative inner product | `vector_ip_ops` | Normalised vectors (fastest; equals cosine ranking) |
| `<~>` | Hamming (bit vectors) | `bit_hamming_ops` | Binary quantisation |

Important: the **query operator must match the index opclass**, or PostgreSQL won't use the index.

### 3. Index types

| Index | How | Pros | Cons | Key parameters |
|---|---|---|---|---|
| **HNSW** | Multi-layer graph | High recall, fast, accepts inserts without rebuild | Slower, memory-heavy builds | `m`, `ef_construction` (build); `hnsw.ef_search` (query) |
| **IVFFlat** | k-means clusters | Faster/cheaper builds, less memory | Recall drops as data changes; needs rebuilds | `lists` (build); `ivfflat.probes` (query) |
| No index | Sequential (parallel) scan | 100% recall; no build | Slow on large tables | Good for ~10k–50k vectors or small partitions |

AWS guidance: HNSW is the default for production RAG; IVFFlat for large mostly static corpora with scheduled rebuilds; no index for small tables or bounded partitions needing perfect recall.

### 4. Filtered vector search and iterative scans

Problem: `ORDER BY embedding <=> $q LIMIT 10` with `WHERE tenant_id = 42` may return fewer than 10 rows if the index finds the nearest vectors first and most belong to other tenants.

pgvector 0.8.0 adds **iterative index scans**: `SET hnsw.iterative_scan = relaxed_order;` (or `strict_order`), so the scan continues until enough rows pass the filter (bounded by `hnsw.max_scan_tuples`). Other techniques: partial indexes per large tenant, table partitioning by tenant, or B-tree indexes on filter columns so the planner can pick exact search on small filtered sets.

### 5. Hybrid search in SQL

PostgreSQL full-text search: a `tsvector` column (generated from text) with a GIN index, queried with `to_tsquery`/`websearch_to_tsquery` and ranked by `ts_rank`. Combine with vector results using **Reciprocal Rank Fusion** in SQL (CTEs ranking both lists and summing `1/(k + rank)`).

### 6. Aurora features that matter for vectors

| Feature | Why it matters |
|---|---|
| Aurora Serverless (ACUs) | Scales with load; can be configured to scale down to 0 ACUs when idle (with resume delay) |
| Read replicas (up to 15) | Offload vector queries from the writer |
| Aurora Optimized Reads (supported instance classes) | Local NVMe cache helps when the working set exceeds memory |
| RDS Data API | HTTP-based SQL without connection management (used by Bedrock KBs) |
| RDS Proxy | Connection pooling for Lambda-heavy apps |
| IAM database authentication | Tokens instead of static passwords |
| Secrets Manager integration | Managed master password and rotation |

### 7. Memory sizing (rule of thumb)

Raw vector size = 4 bytes × dimension (float32). 5 million chunks × 1,024 dims ≈ 20 GB of vectors; HNSW adds graph overhead. For low latency the HNSW index should fit in memory (shared buffers + OS cache). Use `halfvec` (≈ half), binary quantisation with rescoring, or partitioning to shrink the working set.

### 8. Bedrock Knowledge Base integration

Bedrock KBs can use Aurora PostgreSQL as the vector store. You prepare: Data API enabled; `CREATE EXTENSION vector;`; a schema (e.g. `bedrock_integration`) and a table with columns for id (uuid), embedding (vector(n)), chunks (text), metadata (json/jsonb) and optional custom metadata; an HNSW index on the embedding (and a text index for hybrid search); a database user whose credentials are in Secrets Manager. Then map the columns in the KB configuration.

### 9. Cost model

| Option | Cost drivers |
|---|---|
| Provisioned Aurora | Instance hours (writer + readers), storage GB-month, I/O (Standard) or higher price with included I/O (I/O-Optimized), backups beyond free allowance |
| Aurora Serverless | ACU-hours (per second), storage, I/O; scaling to 0 ACUs when idle (where configured/supported) cuts idle compute |

### 10. Comparison: pgvector vs OpenSearch

| | Aurora pgvector | OpenSearch |
|---|---|---|
| Query language | SQL | JSON DSL |
| Joins/transactions | Yes | No |
| Keyword relevance | Basic (ts_rank) | Advanced BM25, analyzers |
| Scale-out for vectors | Vertical + replicas + partitioning | Horizontal sharding |
| Ops familiarity | High for DB teams | High for search teams |
| Best fit | App data + vectors together | Search-heavy, very large scale |

---

## PART C: Visual Learning

> Official diagrams are on the linked pages; diagrams here are Mermaid.

### Diagram 1: One database for app data and vectors

```mermaid
flowchart LR
    APP["FastAPI app"] -->|"SQL (asyncpg / psycopg)"| W["Aurora writer<br/>orders, users, docs, chunks(embedding)"]
    APP -->|"vector + filter queries"| R1["Aurora reader 1"]
    APP --> R2["Aurora reader 2"]
    W --> ST[("Aurora storage<br/>6 copies across 3 AZs")]
    R1 --> ST
    R2 --> ST
    ING["Ingestion Lambda"] -->|"embed with Titan, INSERT"| W
```

Official reference: [Using Aurora PostgreSQL as a Knowledge Base for Amazon Bedrock](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/AuroraPostgreSQL.VectorDB.html)

**Explanation:** writes go to the writer; vector searches can be served by readers sharing the same storage volume, so search load doesn't slow transactions.

### Diagram 2: Choosing an index

```mermaid
flowchart TD
    S{"How many vectors per query scope?"} -->|"< ~50k or small partitions"| N["No index: parallel sequential scan<br/>(100% recall)"]
    S -->|"Large and changing"| H["HNSW<br/>(m, ef_construction, hnsw.ef_search)"]
    S -->|"Large, mostly static, batch rebuilds"| I["IVFFlat<br/>(lists, ivfflat.probes)"]
    H --> F{"Selective filters?"}
    F -->|"yes"| IT["Iterative scans (pgvector 0.8.0),<br/>partial indexes or partitions"]
```

Official reference: [Running pgvector in production on Amazon Aurora PostgreSQL (AWS Database blog)](https://aws.amazon.com/blogs/database/running-pgvector-in-production-on-amazon-aurora-postgresql/)

**Explanation:** the right index depends on dataset size, change rate and filters; small scopes don't need an ANN index at all.

---

## PART D: AI Engineering Use Case

### Business problem

An online electronics retailer keeps 2 million products, inventory and prices in Aurora PostgreSQL. They want semantic product search ("budget laptop for video editing") that only returns **in-stock** items **within the user's price range**, plus a RAG assistant answering questions from product manuals, all consistent with live inventory.

### Services involved

Aurora PostgreSQL (Aurora Serverless) with pgvector 0.8.0, Titan Text Embeddings V2, Bedrock Converse, Lambda (embedding on product changes via a queue), RDS Proxy, Secrets Manager, ECS FastAPI service, CloudWatch / Performance Insights.

### Architecture

```mermaid
flowchart TB
    ADM["Catalogue updates"] --> W["Aurora writer: products(embedding halfvec(1024)), inventory, manual_chunks"]
    W -->|"outbox table → SQS"| L["Lambda: re-embed changed products"]
    L -->|"Titan Embeddings"| BR["Bedrock"]
    L --> W
    U["Shopper"] --> API["FastAPI on ECS"]
    API -->|"RDS Proxy"| RD["Aurora reader"]
    RD -->|"SQL: vector ORDER BY + JOIN inventory + price filter"| RES["Top products"]
    API -->|"manual chunks → Converse"| BR
```

### Flow

1. Product created/updated → transaction writes product row and an outbox event → Lambda embeds name + description + specs → updates the `embedding` column.
2. Search: API embeds the query, runs one SQL statement joining `products` with `inventory` (in stock) and price range, ordered by cosine distance, with iterative scans enabled.
3. Assistant: retrieves manual chunks for the chosen product (filter by `product_id`), calls Converse.

### Why this design

Inventory and price filters are live and transactional: no sync lag with a separate vector DB; SQL joins express business rules simply; readers isolate search load; `halfvec` halves memory.

### Failure handling

| Failure | Handling |
|---|---|
| Embedding Lambda fails | Outbox retries; DLQ; product still searchable by keyword |
| Filtered search returns too few results | Iterative scans; widen candidates; fallback to keyword |
| HNSW build slows writer | Build `CONCURRENTLY` off-peak; raise `maintenance_work_mem`; build on a clone and switch |
| Serverless resume delay | Minimum ACUs > 0 in production |

### Security and performance

IAM DB auth or Secrets Manager credentials via RDS Proxy; least-privilege DB roles (app read-only on readers); KMS encryption; Performance Insights to watch vector query load.

---

## PART E: Integration with AI Engineering Technologies

### SQL: schema, indexes, queries

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE doc_chunks (
    id         bigserial PRIMARY KEY,
    tenant_id  int        NOT NULL,
    doc_id     text       NOT NULL,
    content    text       NOT NULL,
    embedding  vector(1024) NOT NULL,
    content_tsv tsvector GENERATED ALWAYS AS (to_tsvector('english', content)) STORED,
    updated_at timestamptz DEFAULT now()
);

-- ANN index for cosine distance (operator <=>)
CREATE INDEX CONCURRENTLY doc_chunks_hnsw ON doc_chunks
    USING hnsw (embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64);
CREATE INDEX doc_chunks_tenant ON doc_chunks (tenant_id);
CREATE INDEX doc_chunks_tsv ON doc_chunks USING gin (content_tsv);

-- Query time settings
SET hnsw.ef_search = 100;
SET hnsw.iterative_scan = relaxed_order;   -- pgvector 0.8.0+: keep scanning until enough rows pass the filter

SELECT doc_id, content, 1 - (embedding <=> $1) AS cosine_similarity
FROM doc_chunks
WHERE tenant_id = $2
ORDER BY embedding <=> $1
LIMIT 5;
```

### SQL: hybrid search with Reciprocal Rank Fusion

```sql
WITH vec AS (
    SELECT id, row_number() OVER (ORDER BY embedding <=> $1) AS r
    FROM doc_chunks WHERE tenant_id = $2
    ORDER BY embedding <=> $1 LIMIT 40
), kw AS (
    SELECT id, row_number() OVER (ORDER BY ts_rank(content_tsv, q) DESC) AS r
    FROM doc_chunks, websearch_to_tsquery('english', $3) q
    WHERE tenant_id = $2 AND content_tsv @@ q
    ORDER BY ts_rank(content_tsv, q) DESC LIMIT 40
)
SELECT c.doc_id, c.content,
       COALESCE(1.0 / (60 + vec.r), 0) + COALESCE(1.0 / (60 + kw.r), 0) AS rrf_score
FROM doc_chunks c
LEFT JOIN vec ON vec.id = c.id
LEFT JOIN kw  ON kw.id  = c.id
WHERE vec.id IS NOT NULL OR kw.id IS NOT NULL
ORDER BY rrf_score DESC
LIMIT 5;
```

### Python (psycopg 3 + pgvector)

```python
# pip install "psycopg[binary]" pgvector boto3
import json
import boto3
import psycopg
from pgvector.psycopg import register_vector

rt = boto3.Session(profile_name="learn").client("bedrock-runtime", region_name="ap-south-1")

def embed(text: str) -> list[float]:
    r = rt.invoke_model(modelId="amazon.titan-embed-text-v2:0",
                        body=json.dumps({"inputText": text, "dimensions": 1024, "normalize": True}))
    return json.loads(r["body"].read())["embedding"]

def get_conn():
    # Credentials come from Secrets Manager (or an IAM auth token), never hard-coded.
    sm = boto3.Session(profile_name="learn").client("secretsmanager", region_name="ap-south-1")
    s = json.loads(sm.get_secret_value(SecretId="rag/aurora/app")["SecretString"])
    conn = psycopg.connect(host=s["host"], dbname="rag", user=s["username"], password=s["password"],
                           sslmode="require")
    register_vector(conn)
    return conn

import numpy as np

def search(conn, question: str, tenant: int, k: int = 5):
    q = np.array(embed(question))
    with conn.cursor() as cur:
        cur.execute("SET hnsw.iterative_scan = relaxed_order")
        cur.execute("""SELECT doc_id, content, 1 - (embedding <=> %s) AS sim
                       FROM doc_chunks WHERE tenant_id = %s
                       ORDER BY embedding <=> %s LIMIT %s""", (q, tenant, q, k))
        return cur.fetchall()
```

### FastAPI with a connection pool

```python
from contextlib import asynccontextmanager
from fastapi import FastAPI
from psycopg_pool import ConnectionPool

pool: ConnectionPool | None = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global pool
    pool = ConnectionPool(conninfo="<built from secret>", min_size=2, max_size=10,
                          configure=register_vector)
    yield
    pool.close()

app = FastAPI(lifespan=lifespan)

@app.get("/search")
def search_api(q: str, tenant: int):
    with pool.connection() as conn:
        return [{"doc": d, "text": t, "sim": float(s)} for d, t, s in search(conn, q, tenant)]
```

(In real code, `tenant` comes from the authenticated user, not a query parameter.)

### LangChain

```python
# pip install langchain-postgres
from langchain_aws import BedrockEmbeddings
from langchain_postgres import PGVector

emb = BedrockEmbeddings(model_id="amazon.titan-embed-text-v2:0", region_name="ap-south-1")
store = PGVector(embeddings=emb, collection_name="policies",
                 connection="postgresql+psycopg://user:pass@host:5432/rag", use_jsonb=True)
store.add_texts(["Leave policy: 24 days..."], metadatas=[{"tenant": 1}])
print(store.similarity_search("how many leave days", k=2, filter={"tenant": 1}))
```

### LangGraph and agents

Use Postgres both as the vector store and as LangGraph's checkpointer (`langgraph-checkpoint-postgres`) for conversation state, so one database holds memory, documents and app data.

### Docker for local development

```bash
docker run -d --name pgv -e POSTGRES_PASSWORD=dev -p 5432:5432 pgvector/pgvector:pg17
```

Develop locally, then point to Aurora via config.

---

## PART F: Practical Implementation

> **⚠️ BILLABLE:** Aurora bills instance hours or ACU-hours plus storage and I/O. Aurora Serverless can be configured to scale to **0 ACUs** when idle (check your engine version supports it), but storage is always billed. **For learning, use local Docker Postgres with pgvector first (free).** If you create Aurora, delete the cluster the same day and skip the final snapshot.

### 1. Prerequisites

Docker Desktop (local lab), Python packages `psycopg[binary]`, `pgvector`, `numpy`; for Aurora: a VPC with private subnets (Topic 6), Secrets Manager (Topic 8).

### 2. Local lab (free)

1. Run the Docker command above.
2. Connect with `psql` or VS Code SQL tools, run the schema SQL.
3. Embed 50 short paragraphs with Titan and insert them.
4. Compare: no index vs HNSW query plans (`EXPLAIN ANALYZE`), and results with `hnsw.ef_search` = 10 vs 200.

### 3. Console (Aurora, optional)

1. RDS → Create database → Aurora (PostgreSQL Compatible) → version supporting pgvector 0.8.0.
2. Template: Dev/Test; **Aurora Serverless**, min/max ACUs (min 0 for labs if supported); enable **RDS Data API** if you'll use the query editor or Bedrock KBs.
3. Credentials: managed in Secrets Manager.
4. Connectivity: your VPC, private subnets, security group allowing 5432 only from your app SG (or use the query editor via Data API).
5. Create → Query editor → `CREATE EXTENSION vector;` → create table and indexes.

### 4. CLI

```powershell
aws rds describe-db-clusters --profile learn --region ap-south-1 `
  --query "DBClusters[].[DBClusterIdentifier,EngineVersion,Status]" --output table
aws rds-data execute-statement --profile learn --region ap-south-1 `
  --resource-arn <cluster-arn> --secret-arn <secret-arn> --database rag `
  --sql "SELECT extversion FROM pg_extension WHERE extname='vector'"
```

### 5. Project structure

```
pgvector-lab/
├── docker-compose.yml      # local pgvector
├── sql/001_schema.sql      # tables, indexes (migrations)
├── db.py                   # pool, register_vector, secret loading
├── ingest.py               # chunk + embed + insert (batch with executemany)
├── search.py               # vector, keyword, hybrid RRF
└── eval_retrieval.py       # recall@5 comparison: vector vs hybrid
```

### 6. IAM and database permissions

- App role: `secretsmanager:GetSecretValue` on its secret (or `rds-db:connect` for IAM auth); `bedrock:InvokeModel` on the embedding model.
- Database: separate roles: `app_reader` (SELECT on chunks), `ingest_writer` (INSERT/UPDATE), owner for migrations.
- Data API users: `rds-data:ExecuteStatement` + secret access.

### 7. Network

Aurora in private subnets; security group inbound 5432 only from app/Lambda security groups; RDS Proxy for Lambda; no public access.

### 8. Security best practices

TLS required (`sslmode=require` or `verify-full`); KMS encryption at rest; rotate credentials; row-level security (RLS) policies for tenant isolation as an extra guard; audit with pgAudit/Database Activity Streams for regulated data.

### 9. Common errors

| Error | Cause | Fix |
|---|---|---|
| `type "vector" does not exist` | Extension not created in this database | `CREATE EXTENSION vector;` |
| `expected 1024 dimensions, not 1536` | Model/column mismatch | Match column dims to model |
| Index not used (`Seq Scan`) | Operator/opclass mismatch, or planner prefers seq scan for small tables | Use `<=>` with `vector_cosine_ops`; check `EXPLAIN` |
| Fewer rows than LIMIT with filters | ANN found neighbours from other tenants | Iterative scans, partial indexes, partitions |
| HNSW build very slow / out of memory | Low `maintenance_work_mem` | Increase it for the session; build concurrently off-peak |
| Too many connections from Lambda | No pooling | RDS Proxy or Data API |

### 10. Debugging

`EXPLAIN (ANALYZE, BUFFERS)` on vector queries; Performance Insights for top SQL and waits; `pg_stat_user_indexes` for index usage; compare recall of ANN vs exact (`SET enable_indexscan = off`) on a sample.

### 11. Cost

Start local; Aurora Serverless with low min ACUs for dev; readers only when needed; `halfvec`/quantisation to fit memory on smaller instances; I/O-Optimized if I/O is a large share of cost; delete unused clusters.

### 12. Cleanup

Delete the Aurora cluster (instances first, then cluster), skip/delete final snapshots, delete Secrets Manager secret (scheduled deletion), RDS Proxy, security groups; `docker rm -f pgv` locally.

### Development vs production

| Dev | Prod |
|---|---|
| Local Docker, no index | Aurora with HNSW, tuned params |
| One superuser | Least-privilege roles, IAM auth/RDS Proxy |
| Writer serves everything | Readers for search, writer for ingestion |
| Manual SQL | Migrations, monitoring, recall benchmarks |

---

## PART G: Interview Preparation

**Question 1: When would you choose pgvector on Aurora over a dedicated vector database?**

**Answer:**
When the data the vectors describe already lives in PostgreSQL and queries need relational logic: joins with inventory, permissions, tenants or prices, transactional consistency between metadata and embeddings, and the team's existing SQL and Postgres operations skills. It avoids running and syncing a second system and fits small-to-medium scale (up to tens of millions of vectors with good tuning). I'd choose OpenSearch for search-heavy workloads needing advanced keyword relevance, horizontal scale and very high query rates, or S3 Vectors for very large low-cost archives.

**Why:**
A common architecture trade-off question.

**Real-world example:**
A retailer's semantic product search that must only return in-stock products within price filters, done in one SQL query.

**Possible follow-up question:**
How do you stop vector queries from slowing down transactions?

**Follow-up answer:**
Route vector searches to Aurora read replicas (same storage, separate compute), use RDS Proxy for connection pooling, schedule index builds off-peak with `CREATE INDEX CONCURRENTLY`, and monitor with Performance Insights.

---

**Question 2: Explain HNSW vs IVFFlat in pgvector.**

**Answer:**
HNSW builds a multi-layer graph: queries descend from sparse upper layers to the dense bottom layer using a beam search sized by `hnsw.ef_search`. It gives high recall and low latency and accepts inserts without rebuilding, but builds are slower and use more memory (`m` and `ef_construction` control graph quality). IVFFlat clusters vectors with k-means into `lists`; queries search the nearest `probes` clusters. It builds faster with less memory, but recall degrades as data changes because centroids are fixed until rebuilt. HNSW is the default for production RAG; IVFFlat suits large, mostly static data with scheduled rebuilds; small tables may need no index.

**Why:**
Tests understanding of ANN internals and trade-offs.

**Real-world example:**
A team switched from IVFFlat to HNSW after recall dropped as 30% of documents changed monthly.

**Possible follow-up question:**
How do you tune recall vs latency at query time?

**Follow-up answer:**
Increase `hnsw.ef_search` (or `ivfflat.probes`) for better recall at higher latency, measured against exact search on a sample of queries to pick the smallest value meeting the recall target.

---

**Question 3: A filtered vector query returns only 3 results when you asked for 10. Why, and how do you fix it?**

**Answer:**
The ANN index returns the nearest candidates first, then PostgreSQL applies the `WHERE` filter. If most nearest neighbours belong to other tenants or categories, few rows survive. Fixes: pgvector 0.8.0 iterative index scans (`hnsw.iterative_scan = relaxed_order` or `strict_order`) that keep scanning until enough rows match, bounded by `hnsw.max_scan_tuples`; higher `ef_search`; partial indexes per large tenant or category; partitioning by tenant; or letting the planner use exact search on very selective filters via B-tree indexes.

**Why:**
A real production pitfall interviewers love.

**Real-world example:**
Multi-tenant RAG where small tenants got empty results until iterative scans were enabled.

**Possible follow-up question:**
What's the difference between `relaxed_order` and `strict_order`?

**Follow-up answer:**
`strict_order` guarantees results are exactly ordered by distance; `relaxed_order` may return slightly out-of-order results but is faster, and you can re-sort the final few rows in an outer query if needed.

---

**Question 4: How would you implement hybrid search in PostgreSQL?**

**Answer:**
Add a generated `tsvector` column with a GIN index for full-text search and a pgvector column with an HNSW index. Run two ranked subqueries in CTEs (vector distance ordering and `ts_rank` ordering), each limited to some candidates, and fuse them with Reciprocal Rank Fusion: sum `1 / (60 + rank)` from each list and order by the total. Optionally rerank the fused top results with a cross-encoder reranker before sending them to the LLM, and tune candidate counts with an evaluation set.

**Why:**
Shows practical SQL skills applied to RAG.

**Real-world example:**
Queries with model numbers like "XPS 9530" only worked well after adding the full-text leg.

**Possible follow-up question:**
Why RRF instead of adding scores?

**Follow-up answer:**
Cosine distances and `ts_rank` values are on different, query-dependent scales; RRF uses ranks only, so it's robust without normalisation tuning.

---

## PART H: Production Notes and Troubleshooting

### Production recommendations

- pgvector 0.8.0+ on a supported Aurora version; HNSW with tuned `ef_search`; iterative scans for filtered queries.
- Readers for search traffic; RDS Proxy; least-privilege DB roles; RLS for tenant safety.
- Migrations for schema/index changes; `CREATE INDEX CONCURRENTLY`.
- Memory-resident index sizing; `halfvec`/quantisation when needed; partition large multi-tenant tables.
- Monitor recall (vs exact on samples), p95 latency, buffer cache hit ratio.

### Security vulnerabilities

| Risk | Prevention |
|---|---|
| SQL injection in search endpoints | Parameterised queries only |
| Cross-tenant data access | Server-side tenant from auth + RLS policies |
| Leaked DB passwords | Secrets Manager rotation, IAM auth |
| Public database | Private subnets, SG rules, no public access |

### Performance and scalability

Index in memory; tune `m`/`ef_construction`/`ef_search`; batch inserts; vacuum regularly (HNSW churn); scale readers; partition by tenant/time.

### Common mistakes

Operator/opclass mismatch; forgetting `register_vector`; giant HNSW builds on the writer at peak; no connection pooling with Lambda; ignoring filtered-search recall.

### Troubleshooting

| Symptom | Check |
|---|---|
| Slow queries | `EXPLAIN`: index used? ef_search too high? index not in memory? |
| Recall low | ef_search, iterative scans, index type, embedding consistency |
| Writer CPU high | Index builds, ingestion bursts, search traffic not on readers |
| Connection errors | Pool size, RDS Proxy, max_connections |

### Fault tolerance

Aurora storage spans 3 AZs; add a reader in another AZ for fast failover; automated backups and PITR; Global Database for cross-Region DR (Topic 41).

---

## PART I: Quick Revision

**Important points**

1. pgvector adds `vector`/`halfvec`/`bit` types, distance operators and HNSW/IVFFlat indexes.
2. Aurora versions 17.4+/16.8+/15.12+/14.17+/13.20+ support pgvector 0.8.0 (iterative scans).
3. Operator must match index opclass (`<=>` ↔ `vector_cosine_ops`).
4. HNSW default; IVFFlat for static data; no index for small scopes.
5. Hybrid search: `tsvector` + vectors fused with RRF in SQL.
6. Readers, RDS Proxy, Secrets Manager/IAM auth, RLS for production.

**Key terminology:** pgvector, vector(n), halfvec, HNSW, IVFFlat, ef_search, probes, opclass, iterative scan, tsvector, RRF, Aurora Serverless, ACU, RDS Data API, RDS Proxy.

**Interview concepts:** pgvector vs dedicated vector DB, HNSW vs IVFFlat, filtered search recall, hybrid search in SQL.

**Real-world takeaway:** if your data is already in Postgres, pgvector lets you add semantic search with joins and transactions and no new system.

**Common mistakes:** opclass mismatch, missing extension, filter recall issues, no pooling.

**Production considerations:** readers, memory sizing, iterative scans, least privilege, monitoring.

**Next topic:** [Topic 19: Embeddings, Semantic Search, Hybrid Search and Reranking](19-retrieval-techniques.md)

---

### References

- [Using Aurora PostgreSQL as a Knowledge Base for Amazon Bedrock](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/AuroraPostgreSQL.VectorDB.html)
- [Running pgvector in production on Amazon Aurora PostgreSQL (AWS Database blog)](https://aws.amazon.com/blogs/database/running-pgvector-in-production-on-amazon-aurora-postgresql/)
- [Add runbooks and policies using RAG on Aurora PostgreSQL (AWS Database blog)](https://aws.amazon.com/blogs/database/add-your-organizations-runbooks-and-policies-using-retrieval-augmented-generation-rag-on-amazon-aurora-postgresql/)
- [The role of vector datastores in generative AI applications (AWS Database blog)](https://aws.amazon.com/blogs/database/the-role-of-vector-datastores-in-generative-ai-applications/)
