# 23: Aurora PostgreSQL and pgvector

**[Topic 5: Vector databases and RAG on AWS](../README.md#topic-5-vector-databases-and-rag-on-aws)** · **Sub-topic 23 of 42** · [All topics](../README.md) · [Exercises for Topic 5](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [22: Amazon OpenSearch and Vector Engine](22_opensearch_vector_engine.md) · **Next:** [24: Embeddings, Semantic Search, Hybrid Search and Reranking](24_retrieval_techniques.md)

---

## PART A: Topic Overview

### What this is about

This sub-topic uses SQL: `SELECT`, `JOIN` and `WHERE`. If these words are new to you, read [SQL from zero](../../04_sql_and_data/topic_01_sql_queries/00_sql_from_zero.md) first. Here's the good news: you can use exactly this knowledge to build a RAG system.

**PostgreSQL** is one of the most widely used databases in the world. Many companies store their customers, orders and products in it. **pgvector** is an extension for it, a kind of add-on. After installing it, PostgreSQL has a new column type: `vector`. And you can sort by similarity:

```sql
SELECT title, content
FROM documents
ORDER BY embedding <=> '[0.021, -0.043, 0.008]'
LIMIT 5;
```

The strange sign `<=>` means "how different are these two vectors in their direction?" So the query says: "Give me the five texts that are most similar to this question." That's a complete vector search in five lines of SQL.

**Amazon Aurora PostgreSQL** is PostgreSQL that AWS runs for you. AWS keeps six copies of your data in three Availability Zones, makes backups and replaces a failed server by itself.

### Why not simply use a special vector database?

Imagine an online shop. A customer searches for "a cheap laptop for video editing". The search for meaning finds suitable products. But the shop should show only those that are **in stock** and cost **less than 60,000 rupees**. Price and stock change by the minute and are in PostgreSQL.

With a separate vector database, you have two systems. You'd have to copy the price and stock there with each change. If the copy is late, the customer sees a product that was sold out an hour ago.

With pgvector, everything is in one place. You write a normal `JOIN`:

```sql
SELECT p.name, p.price
FROM products p
JOIN inventory i ON i.product_id = p.id
WHERE i.quantity > 0 AND p.price < 60000
ORDER BY p.embedding <=> %(question_vector)s
LIMIT 10;
```

The result is always up to date. This is the main reason for pgvector: **your vectors live next to your business data.**

There are other advantages. Your team already knows PostgreSQL. Backups, permissions and monitoring already exist. There's one system less that can fail.

### Where the limits are

pgvector works very well with up to several million vectors. With tens of millions, you need experience to keep it fast. With hundreds of millions and very many queries, a specialised system is usually better.

The word search in PostgreSQL is all right but not as good as in OpenSearch. And there's something else: the search for vectors needs a lot of memory and computing power. If it runs on the same server as your orders, both can get in each other's way. There are solutions for this ([Part B, section 9](#9-aurora-writing-and-reading-separately)).

A simple rule: **if your data is already in PostgreSQL, start with pgvector.** Change only when you've measured that it isn't enough.

---

## PART B: Important Concepts, Explained One at a Time

### 1. Setting it up: three commands

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE chunks (
    id         bigserial PRIMARY KEY,
    tenant_id  text NOT NULL,
    doc_id     text NOT NULL,
    content    text NOT NULL,
    embedding  vector(1024)
);

CREATE INDEX ON chunks USING hnsw (embedding vector_cosine_ops);
```

The first line switches on the extension. You do it once per database. The second creates a normal table with a column for vectors. `1024` must match your embedding model. The third makes the search fast.

You could leave out the third line, and everything would still work. PostgreSQL would then compare the question with every row. With 10,000 rows, that's fast enough, and the result is even exact.

### 2. The signs for comparing

pgvector has several operators. You need three of them:

- `<=>` compares the direction. This is **cosine distance**. For texts, it's almost always the right choice.
- `<->` measures the straight distance between two points.
- `<#>` is the negative dot product. With normalised vectors, it gives the same order as `<=>` and is slightly faster.

Pay attention to one thing: these are **distances**, not similarities. **Small is good.** That's why you sort in ascending order, which is the default for `ORDER BY`. If you want to show a similarity, calculate `1 - (embedding <=> question)`.

### 3. The mistake that makes everything slow

When creating the index, you wrote `vector_cosine_ops`. That means: "This index is for the comparison by direction," that is, for `<=>`.

If you use `<->` in your query, the index doesn't fit. PostgreSQL then **doesn't use it** and reads the entire table. You don't get an error message. It's just slow.

How do you notice this? Write `EXPLAIN` in front of your query. If you see `Index Scan using ...hnsw`, everything is fine. If you see `Seq Scan`, the index isn't used. This little command is the most important tool in this topic.

There's a second common reason: the index is used only for `ORDER BY ... LIMIT`. Without a `LIMIT`, PostgreSQL has to sort everything anyway.

### 4. Two kinds of indexes

**HNSW** is the same procedure as in OpenSearch: similar vectors are connected with each other, and the search jumps from neighbour to neighbour. It's fast, accurate and copes well with new data. It takes long to build and needs a lot of memory. It's the default choice.

**IVFFlat** sorts the vectors into groups. When searching, only the most similar groups are looked at. It's built faster and needs less memory. But the groups are determined from the data that's there when building. If much is added later, the groups no longer fit, and the results get worse. Then it has to be built again. So create it only when the table is already filled.

**No index** is also a good choice if you have few rows or if each query looks at only a small part, for example the 5,000 chunks of a single customer.

You can adjust how thoroughly the search looks:

```sql
SET hnsw.ef_search = 100;
```

The default is 40. A higher value finds more and takes longer. Note that with the default of 40, an HNSW search can't return more than 40 results. If you need 100 candidates for a reranker, increase it.

### 5. The filter problem, again

You know this from [22: OpenSearch](22_opensearch_vector_engine.md). You search with `WHERE tenant_id = 'acme' LIMIT 10`. The index finds the 40 most similar vectors among all customers. Perhaps only three of them belong to acme. So you get three results instead of ten.

Since version 0.8.0, pgvector has a solution for this, called **iterative scan**:

```sql
SET hnsw.iterative_scan = relaxed_order;
```

This means: "If there aren't enough after filtering, continue searching." Aurora has this version in its newer releases (17.4, 16.8, 15.12, 14.17, 13.20 and higher).

There are two more ways. For a large customer, you can create an **own index only for their rows** (a partial index). Or you divide the table by customer (**partitioning**), so that each query touches only a small part. For a small customer, a normal index on `tenant_id` is often enough: PostgreSQL first gets their 2,000 rows and compares them exactly.

### 6. Combining words and meaning in SQL

PostgreSQL has had a word search for a long time. You add a column that contains the text broken down into words, with its own index. You then write two queries, one for words and one for meaning, and combine the lists by rank (RRF from [22: OpenSearch](22_opensearch_vector_engine.md)):

```sql
WITH semantic AS (
    SELECT id, row_number() OVER (ORDER BY embedding <=> %(vec)s) AS rank
    FROM chunks ORDER BY embedding <=> %(vec)s LIMIT 40
), keyword AS (
    SELECT id, row_number() OVER (ORDER BY ts_rank(content_tsv, query) DESC) AS rank
    FROM chunks, websearch_to_tsquery('english', %(text)s) query
    WHERE content_tsv @@ query LIMIT 40
)
SELECT id, sum(1.0 / (60 + rank)) AS score
FROM (SELECT * FROM semantic UNION ALL SELECT * FROM keyword) both_lists
GROUP BY id ORDER BY score DESC LIMIT 10;
```

Read it from top to bottom: first the 40 best by meaning with their place, then up to 40 by words with their place. Then each place is turned into points, where a better place gives more points. Whoever appears in both lists collects points twice.

### 7. Consistency: everything or nothing

A document is updated. The old chunks must go, and the new ones must come in. If your program crashes in between, the document is half gone.

PostgreSQL has **transactions** for this:

```sql
BEGIN;
DELETE FROM chunks WHERE doc_id = 'leave-policy';
INSERT INTO chunks (tenant_id, doc_id, content, embedding) VALUES (...);
COMMIT;
```

Until `COMMIT`, everyone sees the old state, and after it the new one. There's nothing in between. Most special vector databases can't do this. It's one of the quiet but great advantages of PostgreSQL.

### 8. How much memory do I need?

The HNSW index should fit into the memory. Otherwise, PostgreSQL has to read from the disk with each jump, and a search of 10 milliseconds takes several hundred.

A calculation: one million chunks with 1,024 dimensions are about 4 GB of numbers. With the network, it's more. For five million, you should therefore plan for well over 20 GB.

If it gets too large, there's `halfvec`. It stores each number with half the precision and needs half the space. The results are nearly always just as good. For larger collections, this is a sensible first step.

### 9. Aurora: writing and reading separately

An Aurora database has one server that writes (**writer**), and up to 15 that only read (**readers**). All use the same storage.

That's how you solve the problem from [Part A](#part-a-topic-overview). Your orders run on the writer. The vector search runs on a reader. If many people search, the orders don't get slower. In your code, these are simply two different addresses.

```mermaid
flowchart LR
    W["new documents"] -->|"writer endpoint"| A["writer"]
    Q["searches"] -->|"reader endpoint"| B["reader 1"]
    Q --> C["reader 2"]
    A --> S[("shared storage<br/>in three zones")]
    B --> S
    C --> S
```

**How to read this diagram**

Look at the arrows from the left: they decide which server gets the work.

1. **New documents** go to the writer. There's only one.
2. **Searches** go to the readers. There can be up to 15 of them.
3. All of them have an arrow to the **same storage** at the bottom. The readers don't have their own copy. That's why a new document can be found there after a few milliseconds.

In your code, these are two addresses: the writer endpoint and the reader endpoint. You only have to choose the right one for each query.

What's the use of it? A vector search needs a lot of processor time. If it runs on a reader, your orders on the writer don't get slower. And if more people search, you add another reader.

**Remember:** if you want to read something directly after writing it, ask the writer. The reader may be a moment behind.

### 10. Aurora Serverless: paying for what you use

Instead of choosing a fixed server size, you can let the size grow and shrink with the load. This is measured in **ACUs**. One ACU has about 2 GB of memory. You set a lower and an upper limit. (Until April 2026, this was called "Aurora Serverless v2". You'll still see the old name in many texts.)

You can also set the lower limit to 0. Then the database pauses if nobody uses it, and you pay only for storage. When the next request comes, it needs some seconds to wake up. That's perfect for learning and tests. In production, choose a higher lower limit, also so that the index stays in the memory.

### 11. Connections: the problem with Lambda

Each connection to PostgreSQL takes up memory on the server, and the number is limited. If 500 Lambda functions start at the same time and each opens its own connection, the database rejects new ones.

**RDS Proxy** stands in between. It keeps a small number of connections open and shares them among many callers. Alternatively, there's the **Data API**, with which you send SQL over HTTPS without having a permanent connection. Bedrock Knowledge Bases uses exactly this.

```mermaid
flowchart LR
    L["500 Lambda copies"] -->|"500 connections"| P["RDS Proxy<br/>shares them out"]
    P -->|"50 connections"| D[("Aurora")]
    L -.->|"directly: too many<br/>connections"| D
```

**How to read this diagram**

On the left are 500 copies of a Lambda function, on the right the database. The numbers on the arrows are what matters.

1. **The dotted arrow:** each copy opens its own connection. That's 500 at once. Each one takes up memory in the database, and from a certain number on, it refuses new ones.
2. **The way through RDS Proxy:** the functions connect to the proxy instead. It keeps only about 50 connections to the database open and lends them out: as soon as one function has finished its query, the next one gets the same connection.

This works because a function only needs the connection for a few milliseconds, and doesn't use it for the rest of the time.

**Remember:** you need this with Lambda, because it can suddenly start hundreds of copies. With a few containers that run all the time, a normal connection pool in your code is enough.

### 12. Protection within the database: row-level security

You already know the rule: never forget the filter by customer. PostgreSQL offers an additional safety net. With **row-level security**, you store the rule in the database itself: "Each connection sees only the rows of its customer." Even if a programmer forgets the `WHERE`, no other rows appear.

One detail matters: the owner of a table and administrators normally get around this rule. So your application must connect as a normal user with few rights.

### 13. Using it with a Knowledge Base

If you don't want to write the pipeline yourself, Bedrock Knowledge Bases can use your Aurora database as storage ([sub-topic 18](../topic_04_bedrock/18_bedrock_knowledge_bases.md)). You prepare a table with columns for the ID, vector, text and metadata, and store a database user in Secrets Manager. The Knowledge Base does the rest. The advantage: you can also query the same table with SQL.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: One database for everything

```mermaid
flowchart LR
    APP["Your application"] -->|"orders, changes"| W["Writer"]
    APP -->|"search"| R["Reader"]
    ING["Lambda: creates embeddings"] --> W
    W --> ST[("Common storage<br/>6 copies in 3 zones")]
    R --> ST
```

**How to read this diagram**

Your application is on the left, and the common storage is on the right.

1. **Orders and changes** go to the writer.
2. **Searches** go to the reader.
3. **The function that creates embeddings** also writes, so it goes to the writer too.
4. Writer and reader use the same storage, with six copies in three zones. If a zone fails, nothing is lost.

The advantage of this picture is what's **not** there: a second database for the vectors. The product, its price, its stock and its vector are in the same row. So one query can ask, "similar to this, in stock, and under 2,000 rupees". And if a product is deleted, its vector is gone too. Nothing has to be kept in step.

Both see the same data, with a delay of usually only milliseconds.

Official reference: [Using Aurora PostgreSQL as a Knowledge Base for Amazon Bedrock](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/AuroraPostgreSQL.VectorDB.html)

### Diagram 2: Which index do I need?

```mermaid
flowchart TD
    S{"How many rows does<br/>one query look at?"} -->|"up to about 50,000"| N["No vector index<br/>exact and simple"]
    S -->|"more, and data changes"| H["HNSW"]
    S -->|"more, but data hardly changes"| I["IVFFlat"]
    H --> F{"With a filter such<br/>as tenant_id?"}
    F -->|"yes"| IT["Switch on the iterative scan,<br/>or divide the table"]
    F -->|"no"| OK["Done"]
```

**How to read this diagram**

Begin at the top. The first question isn't how large the table is, but how many rows **one query** has to look at.

1. **Up to about 50,000:** you don't need a vector index. PostgreSQL compares all of them, and this only takes milliseconds. The result is even exact.
2. **More, and the data change often:** HNSW.
3. **More, but the data hardly change:** IVFFlat. It's built faster and needs less memory.

Under HNSW, there's another question: do you use a filter such as `tenant_id`? Then switch on the iterative scan. Otherwise, it may find ten neighbours, the filter throws away nine, and only one remains.

**Example:** ten million rows from 2,000 customers. That sounds as if you need an index. But each query only looks at one customer, so 5,000 rows. With a normal index on `tenant_id`, you're finished, and no vector index is needed at all.

Official reference: [Running pgvector in production on Amazon Aurora PostgreSQL (AWS Database blog)](https://aws.amazon.com/blogs/database/running-pgvector-in-production-on-amazon-aurora-postgresql/)

---

## PART D: AI Engineering Use Case

### The business problem

An online shop for electronics has two million products in Aurora PostgreSQL. Customers should be able to search in normal language: "cheap laptop for video editing". The shop should show only products that are in stock and fit the price. In addition, an assistant should answer questions from the operating instructions.

### The design

```mermaid
flowchart TB
    ADM["New or changed product"] --> W["Aurora writer"]
    W -->|"what has changed?"| Q["Queue"] --> L["Lambda"]
    L -->|"text"| T["Titan"]
    T -->|"vector"| L
    L -->|"saves the vector"| W
    U["Customer searches"] --> API["FastAPI"]
    API -->|"one SQL query:<br/>similar + in stock + price"| R["Aurora reader"]
```

**How to read this diagram**

There are two ways: a product is changed (left), and a customer searches (bottom).

**A product is changed:**

1. The change is written into Aurora.
2. A message goes into the queue: "product 815 has changed".
3. The function fetches the text, gets the vector from Titan, and saves it in the same row.

Why not calculate the vector immediately when saving? Because then the employee would have to wait for Titan, and if Titan had a problem, they couldn't save the product.

**A customer searches:** FastAPI sends **one** SQL query to the reader: similar, in stock, and with the right price. All three conditions in one step.

**Remember:** there's a short time in which a new product already exists but doesn't have a vector yet. Your search has to cope with that, for example with `WHERE embedding IS NOT NULL`.

### Building it, decision by decision

**First: a separate vector database or pgvector?** Two million vectors are no problem for pgvector. Price and stock are in the same database and change constantly. The decision is clear.

**Second: what do you turn into a vector?** The product name alone is too little: "ProBook X15 G4" says nothing about video editing. So the team combines the name, category, description and the most important technical data into one text. And because the descriptions often contain only numbers, a small LLM writes two sentences for each product: "Suitable for video editing and 3D because of the dedicated graphics card with 8 GB." This improves the search more than any setting of the index.

**Third: how does the vector stay up to date?** When a description changes, the vector has to be calculated again. The application writes the change and, in the same transaction, an entry in a small table: "Product 4711 has changed." A Lambda function works through this list. In this way, no change can be lost. This pattern is called **outbox**. If only the price changes, nothing has to be calculated, because the price isn't in the vector.

**Fourth: how does the query look?** It's the one from [Part A](#part-a-topic-overview): sort by similarity, `JOIN` with the stock, limit by price. The team switches on the iterative scan. Without it, a search for "laptop under 25,000" returned only two results, because the most similar ones were all more expensive.

**Fifth: what about "cheap"?** The word "cheap" is a meaning that a vector captures only vaguely. A small model reads the question and turns it into a filter: `max_price: 40000`. The rest, "laptop for video editing", is searched by meaning. This division, **hard facts into the `WHERE`, soft wishes into the vector**, is the most important idea in this design.

### What can go wrong

**The index is built during the day, and the shop becomes slow.** Building needs a lot of computing power, and without the addition `CONCURRENTLY`, the table can't be changed during it. So it's built at night with `CREATE INDEX CONCURRENTLY`.

**After a year, the search is slower.** The index no longer fits into the memory. The team changes to `halfvec` and has room again.

**The Lambda function fails for a day.** New products don't have a vector yet. They don't appear in the search for meaning, but do in the word search. An alarm reports when the list of open changes gets too long.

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

> **BILLABLE:** Aurora bills instance hours or ACU-hours plus storage and I/O. Aurora Serverless can be configured to scale to **0 ACUs** when idle (check your engine version supports it), but storage is always billed. **For learning, use local Docker Postgres with pgvector first (free).** If you create Aurora, delete the cluster the same day and skip the final snapshot.

### 1. Prerequisites

Docker Desktop (local lab), Python packages `psycopg[binary]`, `pgvector`, `numpy`; for Aurora: a VPC with private subnets ([sub-topic 6](../topic_02_storage_compute_network/06_amazon_vpc.md)), Secrets Manager ([sub-topic 8](../topic_02_storage_compute_network/08_secrets_manager.md)).

### 2. Local lab (free)

1. Run the Docker command above.
2. Connect with `psql` or VS Code SQL tools, run the schema SQL.
3. Embed 50 short paragraphs with Titan and insert them.
4. Compare: no index vs HNSW query plans (`EXPLAIN ANALYZE`), and results with `hnsw.ef_search` = 10 vs 200.

### 3. Console (Aurora, optional)

1. Open **RDS > Create database**, and choose Aurora (PostgreSQL Compatible) in a version that supports pgvector 0.8.0.
2. Template: Dev/Test; **Aurora Serverless**, min/max ACUs (min 0 for labs if supported); enable **RDS Data API** if you'll use the query editor or Bedrock KBs.
3. Credentials: managed in Secrets Manager.
4. Connectivity: your VPC, private subnets, security group allowing 5432 only from your app SG (or use the query editor via Data API).
5. Create the database. Then open the **Query editor**, run `CREATE EXTENSION vector;`, and create the table and the indexes.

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

### What to do in real projects

- Always use placeholders for values in SQL, and never put user input directly into the text. Otherwise, you open the door to **SQL injection**.
- Send searches to a reader.
- Use a database user that may only do what the application needs.
- Put the database in a private subnet without a public address.
- Store the login in Secrets Manager, or use IAM authentication.
- Build large indexes with `CONCURRENTLY` and at night.
- Fill the table first, then create the index. This is much faster than the other way round.

### Finding out why a query is slow

1. Write `EXPLAIN ANALYZE` in front of it.
2. Do you see `Seq Scan`? The index isn't being used. Check the operator, `LIMIT` and whether the index exists at all.
3. Do you see the index, but it's still slow? It probably doesn't fit into the memory. Look at the size with `pg_relation_size`, and compare it with the memory of the server.
4. Is it only slow at times? Look at what else is running on the server at that moment.

### When something doesn't work

| What you notice | What to check |
|---|---|
| `type "vector" does not exist` | `CREATE EXTENSION vector` is missing in this database |
| `expected 1024 dimensions, not 512` | The column and the model don't match |
| Fewer results than `LIMIT` | Filter with HNSW. Switch on the iterative scan, or increase `ef_search` |
| Results are strange or random | Sorted in the wrong direction, or different models |
| `too many connections` | Use RDS Proxy or fewer simultaneous Lambda functions |
| Timeout when connecting | Security group on port 5432, or a wrong subnet |
| The first request takes many seconds | Aurora Serverless is waking up from 0 |
| Building the index takes hours | Increase `maintenance_work_mem`, use a larger server for a short time |

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. pgvector adds a column type for vectors to PostgreSQL. You search with `ORDER BY ... <=> ... LIMIT`.
2. The great advantage is that vectors, prices, stock and permissions are in one database, and you can combine them with `JOIN` and `WHERE`.
3. The operator in the query must match the index. `EXPLAIN` shows you whether the index is used.
4. HNSW is the default. With few rows per query, you need no vector index at all.
5. With filters, too few results may come back. The iterative scan solves this.
6. The index should fit into the memory. `halfvec` halves the size.
7. Hard facts belong in the `WHERE`, and the meaning in the vector.

**What a real AI Engineer takes away:** first look at where the data already is. If it's in PostgreSQL, you can build a very good search with a single additional column. You don't need a new system for that.

---

### References

- [Using Aurora PostgreSQL as a Knowledge Base for Amazon Bedrock](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/AuroraPostgreSQL.VectorDB.html)
- [Running pgvector in production on Amazon Aurora PostgreSQL (AWS Database blog)](https://aws.amazon.com/blogs/database/running-pgvector-in-production-on-amazon-aurora-postgresql/)
- [Add runbooks and policies using RAG on Aurora PostgreSQL (AWS Database blog)](https://aws.amazon.com/blogs/database/add-your-organizations-runbooks-and-policies-using-retrieval-augmented-generation-rag-on-amazon-aurora-postgresql/)
- [The role of vector datastores in generative AI applications (AWS Database blog)](https://aws.amazon.com/blogs/database/the-role-of-vector-datastores-in-generative-ai-applications/)

---

**Practise:** [the exercises for Topic 5](exercises/tasks.md) cover all the sub-topics of Vector databases and RAG on AWS.

**Previous:** [22: Amazon OpenSearch and Vector Engine](22_opensearch_vector_engine.md) · **Next:** [24: Embeddings, Semantic Search, Hybrid Search and Reranking](24_retrieval_techniques.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_05_vector_databases_and_rag/23_aurora_pgvector.md)*
