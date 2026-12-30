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
    WHERE content_tsv @@ query
    ORDER BY rank LIMIT 40
)
SELECT id, sum(1.0 / (60 + rank)) AS score
FROM (SELECT * FROM semantic UNION ALL SELECT * FROM keyword) both_lists
GROUP BY id ORDER BY score DESC LIMIT 10;
```

Read it from top to bottom: first the 40 best by meaning with their place, then up to 40 by words with their place. Then each place is turned into points, where a better place gives more points. Whoever appears in both lists collects points twice.

To keep the example short, the filter for the customer is missing here. In a real application, it belongs in **both** parts.

There's one trap that many people fall into. `websearch_to_tsquery` turns a question into a search in which **all** the words have to appear. For "leave policy 2026", that's right. But for a whole sentence such as "What does error E-4012 mean?", it finds nothing if the word "mean" isn't in the document. So for real questions, put "or" between the words: `error or E-4012 or mean`. PostgreSQL understands this "or", and `ts_rank` puts the texts with more matches further up. You'll see how to do this in [Part E](#part-e-integration-with-ai-engineering-technologies).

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

You can also set the lower limit to 0. Then the database pauses if no connection has been open for five minutes, and you pay only for storage. When the next request comes, it needs about 15 seconds to wake up, and 30 seconds or longer if it has slept for more than a day. That's perfect for learning and tests. In production, set the lower limit higher, also so that the index stays in the memory.

Creating a database has become much simpler, too. Since March 2026, there's the **express configuration**. You need only a name, and after some seconds, there's a finished cluster that you can reach over the internet with a token from IAM, without a VPC and without a password. If your prototype turns into a real product, you can move the same cluster into your VPC later. You'll use this in [Part F](#part-f-practical-implementation).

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

In this part, you build the search of a help centre that two companies use. The data is the same as in [22: OpenSearch](22_opensearch_vector_engine.md), so you can compare the two databases directly. The big difference: everything here is normal PostgreSQL, and you can run all of it on your own computer without paying anything.

One idea runs through all the files. The same code works with a PostgreSQL in Docker on your computer and with Aurora in the cloud. Only the address changes.

### schema.sql: two tables that belong together

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS documents (
    tenant_id   text NOT NULL,
    doc_id      text NOT NULL,
    title       text NOT NULL,
    updated     date NOT NULL,
    PRIMARY KEY (tenant_id, doc_id)
);

CREATE TABLE IF NOT EXISTS chunks (
    id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    tenant_id   text NOT NULL,
    doc_id      text NOT NULL,
    number      int NOT NULL,
    content     text NOT NULL,
    content_tsv tsvector GENERATED ALWAYS AS (to_tsvector('english', content)) STORED,
    model_id    text NOT NULL,
    embedding   vector(1024) NOT NULL,
    UNIQUE (tenant_id, doc_id, number),
    FOREIGN KEY (tenant_id, doc_id) REFERENCES documents ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS chunks_embedding ON chunks
    USING hnsw (embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64);
CREATE INDEX IF NOT EXISTS chunks_words ON chunks USING gin (content_tsv);
```

The table `documents` has one row for each document, with its title and its date. The table `chunks` has the sections with their vectors. Read the second table slowly, because every line in it prevents a certain mistake.

- **`content_tsv`** is a column that PostgreSQL fills by itself. `to_tsvector` breaks the text down into words and reduces them to their basic form, so that "uploaded" and "uploading" become the same word. `GENERATED ALWAYS` means that nobody can forget it: if the text changes, the words change too.
- **`embedding vector(1024)`** has to fit your embedding model. If you try to store a vector with 512 numbers, the database refuses it. That's good, because otherwise you'd only notice the mistake much later, through strange search results.
- **`model_id`** says which model created the vector. When you change to another model one day, you can see which rows are still old.
- **`UNIQUE (tenant_id, doc_id, number)`** makes sure that the same section can't be stored twice. It also creates a normal index that begins with `tenant_id`, so you don't need a separate one for finding the rows of a customer.
- **`FOREIGN KEY` with `ON DELETE CASCADE`** connects each section with its document. If a document is deleted, all its sections disappear at the same moment, with their words and their vectors. And because the connection consists of two columns, a section can never belong to a different company than its document.
- **The last two indexes** are the ones from [Part B](#4-two-kinds-of-indexes): HNSW for the meaning, and GIN for the words. The two numbers `m` and `ef_construction` are the default values. They're written down here so that everybody can see them.

### db.py: one place for all connections

```python
"""db.py: the connections to PostgreSQL, on your computer or on Aurora"""
import os

import boto3
import certifi
from pgvector.psycopg import register_vector
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

REGION = "ap-south-1"
HOST = os.environ.get("DB_HOST", "localhost")
USER = os.environ.get("DB_USER", "postgres")


def settings() -> dict:
    base = {"host": HOST, "user": USER, "dbname": "postgres", "connect_timeout": 60}
    if HOST == "localhost":
        return base | {"port": 5433, "password": "local-only"}
    token = boto3.client("rds", region_name=REGION).generate_db_auth_token(
        DBHostname=HOST, Port=5432, DBUsername=USER
    )
    return base | {"port": 5432, "password": token, "sslmode": "verify-full", "sslrootcert": certifi.where()}


pool = ConnectionPool(
    kwargs=lambda: settings() | {"row_factory": dict_row},
    configure=register_vector,
    min_size=0, max_size=5, max_idle=300, timeout=60, open=False,
)
```

`settings` decides where you connect to. Without the environment variable `DB_HOST`, it's the database on your own computer, with a password that protects nothing important. With `DB_HOST`, it's Aurora, and then there's no password at all. boto3 creates a **token** from your AWS credentials, and the token is used in place of a password. It's valid for 15 minutes. Nobody can find it in your code, and there's nothing that you'd have to change every few months.

`verify-full` means that the connection is encrypted with TLS and that your program also checks whether it's really talking to AWS. For this check, it needs a list of trustworthy certificates, and the package `certifi` brings one along. In many examples, you'll see `sslmode=require` instead. That encrypts too, but it doesn't check who's at the other end.

Opening a connection takes time, so a **pool** keeps the connections open and lends them out. You know the idea from [PostgreSQL from Python](../../04_sql_and_data/topic_02_postgres_for_applications/06_postgres_from_python.md). The settings matter here:

- **`kwargs`** gets a function and not finished values. The pool calls it each time it opens a new connection, so each new connection gets a fresh token. If you calculated the token once at the start, your API would run well for 15 minutes, and then every new connection would fail.
- **`configure=register_vector`** teaches each new connection the type `vector`.
- **`max_size=5`** is the upper limit. If five requests are using the database, the sixth one waits until a connection is free. The database never sees more than five connections from this program.
- **`min_size=0`** and **`max_idle=300`** mean: if nobody searches for five minutes, the last connection is closed as well. Aurora only pauses when no connection is open. With `min_size=1`, your forgotten program would keep the database awake for the whole weekend, and you'd pay for it.
- **`timeout=60`** gives a paused database enough time to wake up.

### run_sql.py: run a file with SQL

```python
"""run_sql.py: runs a file with SQL and prints the results"""
import sys
from pathlib import Path

import psycopg

from db import settings

with psycopg.connect(**settings()) as conn:
    cursor = conn.execute(Path(sys.argv[1]).read_text(encoding="utf-8"))
    for result in cursor.results():
        if result.description:
            for row in result:
                print(*row)
            print()
print(f"{sys.argv[1]} is finished.")
```

You could also type SQL into a program such as `psql` or DBeaver. This small helper has two advantages: it works in the same way for both databases, and the SQL stays in a file that you can put into Git. The complete file runs in one transaction. If the last command fails, the first ones are taken back too.

It opens its own connection instead of using the pool. There's a reason: the pool wants to teach each connection the type `vector`, but before `schema.sql` has run for the first time, this type doesn't exist yet.

### ingest.py: a document is stored completely or not at all

```python
"""ingest.py: stores each document completely or not at all"""
import json

import boto3
import numpy as np

from db import REGION, pool

MODEL_ID = "amazon.titan-embed-text-v2:0"
bedrock = boto3.client("bedrock-runtime", region_name=REGION)


def embed(text: str) -> np.ndarray:
    body = json.dumps({"inputText": text, "dimensions": 1024, "normalize": True})
    response = bedrock.invoke_model(modelId=MODEL_ID, body=body)
    return np.array(json.loads(response["body"].read())["embedding"], dtype=np.float32)


def store(document: dict) -> None:
    key = (document["tenant_id"], document["doc_id"])
    rows = [
        (*key, number, text, MODEL_ID, embed(text))
        for number, text in enumerate(document["chunks"], start=1)
    ]
    with pool.connection() as conn, conn.cursor() as cursor:
        cursor.execute("DELETE FROM documents WHERE tenant_id = %s AND doc_id = %s", key)
        cursor.execute(
            "INSERT INTO documents (tenant_id, doc_id, title, updated) VALUES (%s, %s, %s, %s)",
            (*key, document["title"], document["updated"]),
        )
        cursor.executemany(
            "INSERT INTO chunks (tenant_id, doc_id, number, content, model_id, embedding)"
            " VALUES (%s, %s, %s, %s, %s, %s)",
            rows,
        )


if __name__ == "__main__":
    with open("documents.jsonl", encoding="utf-8") as file:
        documents = [json.loads(line) for line in file if line.strip()]
    with pool:
        for document in documents:
            store(document)
    print(f"{len(documents)} documents stored")
```

`embed` is the function that you know from [17: Embeddings](../topic_04_bedrock/17_bedrock_embeddings.md). It returns a NumPy array, because the package `pgvector` understands that. With a normal Python list, a search would fail with the message `operator does not exist: vector <=> double precision[]`.

`store` is the interesting part. Look at the order:

1. **First, all vectors are calculated.** This takes the most time, because Bedrock is asked once for each section.
2. **Only then does the transaction begin.** `with pool.connection()` starts it, and at the end of the block, everything is confirmed together. If something fails in between, everything is taken back.
3. **The old version is deleted,** and thanks to `ON DELETE CASCADE`, its sections go with it. Then the new version is stored.

Somebody who's searching at this moment sees either the complete old document or the complete new one. This is [Part B, section 7](#7-consistency-everything-or-nothing) in practice. The usual mistake is to call Bedrock inside the transaction. Then the rows stay locked for as long as the network needs, and with a large document, other programs have to wait for minutes.

`executemany` sends many rows together, which is fast enough for some thousands of sections. For millions of rows, there's the command `COPY`, which is many times faster. In that case, create the index afterwards.

### search.py: words, meaning, and both in one query

```python
"""search.py: the only place in the application that searches"""
import re

from db import pool
from ingest import embed

WORDS = """
    SELECT id, row_number() OVER (ORDER BY ts_rank(content_tsv, query) DESC, id) AS place
    FROM chunks, websearch_to_tsquery('english', %(words)s) AS query
    WHERE tenant_id = %(tenant_id)s AND content_tsv @@ query
    ORDER BY place LIMIT 40
"""
MEANING = """
    SELECT id, row_number() OVER (ORDER BY embedding <=> %(vector)s) AS place
    FROM chunks
    WHERE tenant_id = %(tenant_id)s
    ORDER BY embedding <=> %(vector)s LIMIT 40
"""


def run(lists: str, values: dict, k: int) -> list[dict]:
    if not values["tenant_id"]:
        raise ValueError("A search without a tenant isn't allowed.")
    query = f"""
        WITH points AS (
            SELECT id, sum(1.0 / (60 + place)) AS score FROM ({lists}) AS found GROUP BY id
        )
        SELECT round(score, 4)::float AS score, content AS text, doc_id, title, updated
        FROM points JOIN chunks USING (id) JOIN documents USING (tenant_id, doc_id)
        ORDER BY points.score DESC, id LIMIT %(k)s
    """
    with pool.connection() as conn:
        conn.execute("SET LOCAL hnsw.iterative_scan = strict_order")
        return conn.execute(query, values | {"k": k}).fetchall()


def any_word(question: str) -> str:
    return " or ".join(re.findall(r"\w[\w-]*", question))


def word_search(question: str, tenant_id: str, k: int = 5) -> list[dict]:
    return run(WORDS, {"words": any_word(question), "tenant_id": tenant_id}, k)


def vector_search(question: str, tenant_id: str, k: int = 5) -> list[dict]:
    return run(MEANING, {"vector": embed(question), "tenant_id": tenant_id}, k)


def hybrid_search(question: str, tenant_id: str, k: int = 5) -> list[dict]:
    values = {"words": any_word(question), "vector": embed(question), "tenant_id": tenant_id}
    return run(f"({WORDS}) UNION ALL ({MEANING})", values, k)
```

`WORDS` and `MEANING` are two small queries. Each of them returns the same two columns: the number of a section and its place in the list. `run` turns these places into points, adds the points of both lists, and fetches the text and the title for the best ones. This is RRF, as you saw it in [Part B, section 6](#6-combining-words-and-meaning-in-sql). (In other texts, you'll find a version with two `LEFT JOIN`s and `COALESCE`. It does the same.) And because all of it happens in one query, there's only one way to the database and back.

Some lines need an explanation:

- **`any_word`** puts "or" between the words of the question. This is important. Without it, PostgreSQL only finds texts that contain **all** the words. The question "What does E-4012 mean?" would find nothing, because the word "mean" isn't in the document about E-4012. OpenSearch works the other way round and is satisfied with one matching word, so many people don't expect this. Small words such as "what" and "does" are ignored by PostgreSQL.
- **`ts_rank`** gives a better place to texts in which more of the words appear. It doesn't know which words are rare. For BM25 in OpenSearch, an error code that appears in only one document counts much more than "file". This is the reason why the search for words is a little weaker here.
- **`SET LOCAL hnsw.iterative_scan = strict_order`** switches on the iterative scan from [Part B, section 5](#5-the-filter-problem-again). `LOCAL` means: only until the end of this transaction. This matters with a pool, because the next user of the same connection shouldn't get your settings.
- **`%(vector)s`** and the other placeholders keep the values separate from the SQL text. The `f"..."` only puts the two fixed queries from this file together. Never put a question or a customer into the SQL text in this way, because that would be an open door for SQL injection.
- **`tenant_id` is in both queries,** and `run` refuses to work without it. As in OpenSearch, there's no function that searches without a customer.

### compare.py: see the difference yourself

```python
"""compare.py: what does each kind of search put in first place?"""
from db import pool
from search import hybrid_search, vector_search, word_search

QUESTIONS = [
    "What does E-4012 mean?",
    "Why can't I send my film?",
    "I get E-4012 when I send my film",
]
SEARCHES = {"words": word_search, "meaning": vector_search, "both": hybrid_search}

with pool:
    for question in QUESTIONS:
        print(f"\n{question}")
        for name, search in SEARCHES.items():
            hits = search(question, "acme", k=1)
            print(f"  {name:8}", hits[0]["text"] if hits else "(nothing found)")
```

`with pool:` opens the pool at the beginning and closes all connections at the end. Every program that uses the pool needs this once.

### api.py: searching and deleting for signed-in users

```python
"""api.py: searching and deleting for the users of one company"""
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field

from db import pool
from search import hybrid_search


@asynccontextmanager
async def lifespan(app: FastAPI):
    with pool:
        yield


app = FastAPI(lifespan=lifespan)


class Question(BaseModel):
    text: str = Field(min_length=1, max_length=1000)


def current_tenant() -> str:
    # In production, the token of the login is checked here, and the company is read from it.
    return "acme"


Tenant = Annotated[str, Depends(current_tenant)]


@app.post("/search")
def search(question: Question, tenant_id: Tenant) -> list[dict]:
    return hybrid_search(question.text, tenant_id)


@app.delete("/documents/{doc_id}", status_code=204)
def delete_document(doc_id: str, tenant_id: Tenant) -> None:
    with pool.connection() as conn:
        result = conn.execute(
            "DELETE FROM documents WHERE tenant_id = %s AND doc_id = %s", (tenant_id, doc_id)
        )
    if result.rowcount == 0:
        raise HTTPException(404, "This document doesn't exist.")
```

`lifespan` opens the pool when the application starts, and closes it when it stops. All requests share it. If you opened a new connection for each request, every request would take a good deal longer, and with many users, the database would run out of connections.

The endpoint for deleting shows the great strength of this design. One short command removes the document, its sections, its words and its vectors. The next search can't find it any more. With a separate vector database, you'd have to delete in two systems, and if the second one fails, your assistant quotes a document that officially no longer exists.

If somebody tries to delete a document of another company, they get `404` and not `403`. In this way, they don't even find out that it exists.

An endpoint `/ask`, which lets a model write the answer, is in the `api.py` of [22: OpenSearch](22_opensearch_vector_engine.md). You can take it over without a change, because `hybrid_search` has the same name here and returns the same fields. That's the use of having the search in one file: the rest of the application doesn't notice which database is behind it.

### LangChain: use a table that already exists

```python
"""langchain_search.py: LangChain searches in a table that already exists"""
from langchain_aws import BedrockEmbeddings
from langchain_postgres import PGEngine, PGVectorStore

engine = PGEngine.from_connection_string("postgresql+asyncpg://postgres:local-only@localhost:5433/postgres")
store = PGVectorStore.create_sync(
    engine=engine,
    embedding_service=BedrockEmbeddings(model_id="amazon.titan-embed-text-v2:0", region_name="ap-south-1"),
    table_name="chunks",
    id_column="id",
    metadata_columns=["tenant_id", "doc_id"],
)
for document in store.similarity_search("Why can't I send my film?", k=2, filter={"tenant_id": "acme"}):
    print(document.metadata["doc_id"], document.page_content)
```

`PGVectorStore` is the class that LangChain recommends for PostgreSQL. In older tutorials, you'll find `PGVector`, which creates its own tables and puts all metadata into one JSON column. The new class can work with **your** table: you only tell it the names of the columns. If your columns are called `content` and `embedding`, as they are here, it even finds these two by itself.

Be careful with `filter`. If you forget it, there's no error, and the search returns the sections of all companies. For an application with several customers, it's safer to wrap your own `hybrid_search` in a retriever, as in the class `TenantRetriever` in [22: OpenSearch](22_opensearch_vector_engine.md). It works here without a change. Your own search also has a second advantage: it fetches a fresh token for each new connection to Aurora, while a fixed address with a password can't do that.

### LangGraph: the chat history in the same database

```python
"""chat_memory.py: a graph that keeps its history in PostgreSQL"""
import psycopg
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph import START, MessagesState, StateGraph
from psycopg.rows import dict_row

from db import settings


def answer(state: MessagesState) -> dict:
    # In a real program, the search and the model are called here.
    return {"messages": [("ai", f"There are {len(state['messages'])} messages so far.")]}


builder = StateGraph(MessagesState)
builder.add_node("answer", answer)
builder.add_edge(START, "answer")

with psycopg.connect(**settings(), autocommit=True, row_factory=dict_row) as conn:
    saver = PostgresSaver(conn)
    saver.setup()
    graph = builder.compile(checkpointer=saver)
    config = {"configurable": {"thread_id": "acme:chat-1"}}
    result = graph.invoke({"messages": [("user", "Hello")]}, config)
    print(result["messages"][-1].content)
```

LangGraph saves the state of a conversation after each step ([LangGraph basics](../../09_agents_and_mcp/topic_02_langgraph_and_multi_agent/05_langgraph_basics.md)). `PostgresSaver` puts it into your database, and `saver.setup()` creates the tables that it needs. Run the program twice: the first time, it counts one message, and the second time, three. So it remembers the first run, although the program had ended in between.

This means that one database holds your documents, your vectors and your conversations. There's one backup, one set of permissions, and one place in which you delete the data of a user who asks for it.

### Bedrock Knowledge Bases and the Data API

A Knowledge Base ([sub-topic 18](../topic_04_bedrock/18_bedrock_knowledge_bases.md)) can use an Aurora database as its storage. It doesn't open a normal connection for this but uses the **Data API**: SQL is sent as a signed HTTPS request, and the login comes from a secret in [8: Secrets Manager](../topic_02_storage_compute_network/08_secrets_manager.md). The query editor in the RDS console works in the same way. You can also try it yourself, if the Data API is switched on for your cluster and there's a secret with a database user:

```shell
aws rds-data execute-statement --resource-arn YOUR_CLUSTER_ARN --secret-arn YOUR_SECRET_ARN --database postgres --sql "SELECT extversion FROM pg_extension WHERE extname = 'vector'" --profile learn
```

The answer is the version of pgvector. Whoever uses the Data API needs two permissions: `rds-data:ExecuteStatement` for the cluster, and `secretsmanager:GetSecretValue` for the secret. For your own application, a normal connection is faster. The Data API is useful for small scripts and for Lambda functions that only rarely need the database.

### Where this code runs

- **In a container** ([27: ECS and Fargate](../topic_06_containers_on_aws/27_ecs_fargate.md)), each copy of your API has its own pool. Ten copies with `max_size=5` can open 50 connections. Calculate this before you raise a number.
- **In Lambda** ([10: AWS Lambda](../topic_03_serverless_applications/10_lambda.md)), each running copy of the function needs only one connection, but there can be hundreds of copies. Put RDS Proxy in between, as in [Part B, section 11](#11-connections-the-problem-with-lambda).
- **In production, you have two pools:** one with the address of the writer for `ingest.py`, and one with the address of the readers for `search.py`.

---

## PART F: Practical Implementation

> **Cost:** Steps 1 to 7 run on your own computer and cost practically nothing. Only the embeddings are calculated by Bedrock, and for these few sentences, that's far less than one rupee. **Steps 8 to 10 use Aurora, and that costs money:** [AWS's own example](https://aws.amazon.com/rds/aurora/pricing/) uses 0.12 US dollars for one ACU and one hour in the USA. With the upper limit of 2 ACUs that you set below, expect less than 50 rupees an hour. After five minutes without a connection, the database pauses, and only the storage costs something. On the Free plan of AWS, this is paid from your credits, and [only the simple way of creating a cluster](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-free-tier.html) that's shown here is allowed, with up to 4 ACUs and 1 GB. Delete the cluster on the same day.

You'll start PostgreSQL with pgvector on your computer, load the documents of two companies, compare three kinds of search, and look at how the database really carries out a query. After that, you can let the same programs run on Aurora, watch the database pause, and create users with few rights.

### Step 1: What you need

- Docker Desktop ([Containers and images](../../11_docker_and_cicd/topic_01_docker/01_docker_basics.md))
- the profile `learn` from [Set up your AWS account](../topic_01_foundations_and_iam/00_set_up_aws.md), with access to Titan Text Embeddings V2
- the Python packages: `python -m pip install "psycopg[binary]" psycopg_pool pgvector numpy certifi "boto3[crt]" fastapi uvicorn pytest`
- for the two sections about LangChain and LangGraph also: `python -m pip install langchain-postgres langchain-aws langgraph langgraph-checkpoint-postgres`
- a folder with the files from Part E and four more that you create below:

```text
pgvector-lab/
├── schema.sql
├── db.py
├── run_sql.py
├── ingest.py
├── search.py
├── compare.py
├── api.py
├── langchain_search.py
├── chat_memory.py
├── documents.jsonl      step 3
├── plan_test.sql        step 5
├── test_search.py       step 6
└── roles.sql            step 10
```

### Step 2: Start PostgreSQL on your computer

```shell
docker run -d --name pgv -e POSTGRES_PASSWORD=local-only -p 127.0.0.1:5433:5432 pgvector/pgvector:pg17
```

The image `pgvector/pgvector` is a normal PostgreSQL 17 in which the extension is already installed. Two details in this command are worth knowing:

- **`5433:5432`** connects the port 5433 of your computer with the port 5432 in the container. 5432 is the usual port of PostgreSQL, and perhaps you already have one running there.
- **`127.0.0.1:`** in front of it makes sure that only your own computer can reach the database. Without it, anybody in the same Wi-Fi could try the password.

Check that it's running. The first start takes some seconds:

```shell
docker exec pgv psql -U postgres -c "SELECT version()"
```

### Step 3: Create the tables and load the documents

Create a file called `documents.jsonl`:

```json
{"tenant_id": "acme", "doc_id": "upload-guide", "title": "Uploading files", "updated": "2026-11-02", "chunks": ["Error E-4012 appears when a file is larger than 100 MB. Compress it or divide it into parts.", "Error E-4015 appears when the upload takes longer than five minutes. Check your internet connection."]}
{"tenant_id": "acme", "doc_id": "video-guide", "title": "Uploading videos", "updated": "2026-10-14", "chunks": ["Videos can only be uploaded in the formats MP4 and MOV. Convert other formats first."]}
{"tenant_id": "acme", "doc_id": "account", "title": "Your account", "updated": "2026-09-30", "chunks": ["To get a new API key, open the settings and choose Security."]}
{"tenant_id": "globex", "doc_id": "upload-guide", "title": "Uploading files", "updated": "2026-11-20", "chunks": ["At Globex, error E-4012 already appears with files larger than 25 MB."]}
{"tenant_id": "globex", "doc_id": "contract", "title": "Contract", "updated": "2026-08-01", "chunks": ["Globex pays 18 percent less because of its contract over three years."]}
```

Tell your terminal which AWS profile the programs should use, because `ingest.py` asks Bedrock for the vectors.

**Windows (PowerShell):**

```powershell
$env:AWS_PROFILE = "learn"
```

**Mac and Linux:**

```bash
export AWS_PROFILE=learn
```

Then create the tables, load the documents, and look at what's in the table:

```shell
python run_sql.py schema.sql
python ingest.py
docker exec pgv psql -U postgres -c "SELECT tenant_id, doc_id, number, left(content, 40) AS content, vector_dims(embedding) AS dims FROM chunks ORDER BY id"
```

You should see six rows with 1024 dimensions each. Run `python ingest.py` a second time and look again. There are still six rows, because each document replaced its old version.

### Step 4: Compare the three searches

```shell
python compare.py
```

This is what you should see, and why:

- **"What does E-4012 mean?"** The search for words finds the section about E-4012 with certainty. The search for meaning may find it too, or it may take the one about E-4015, because both sentences are nearly the same for it.
- **"Why can't I send my film?"** The search for words finds nothing at all. In the documents, it says "upload" and "video", not "send" and "film". The search for meaning finds the section about videos or the one about large files.
- **"I get E-4012 when I send my film"** contains both. The combined search should put the section about E-4012 first.

Now try out what happens without `any_word`. Replace `any_word(question)` with `question` in the function `word_search`, and run it again. The search for words now finds nothing for all three questions, not even for the one about E-4012. Change it back afterwards.

### Step 5: Look at how the database works

With six rows, every query is fast. To see what an index does, you need more. This file creates 20,000 artificial vectors that belong to 100 companies, so each company has 200. Then it asks PostgreSQL five times how it carries out a query. Create it as `plan_test.sql`:

```sql
DROP TABLE IF EXISTS plan_test;
CREATE TABLE plan_test AS
SELECT n AS id, n % 100 AS tenant,
       ARRAY(SELECT random() - 0.5 FROM generate_series(1, 8) WHERE n > 0)::vector(8) AS embedding
FROM generate_series(1, 20000) AS n;
CREATE INDEX plan_test_hnsw ON plan_test USING hnsw (embedding vector_cosine_ops);
ANALYZE plan_test;

-- 1. The operator fits the index
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT id FROM plan_test
ORDER BY embedding <=> '[1, 2, 3, 4, 5, 6, 7, 8]' LIMIT 10;

-- 2. The operator doesn't fit the index
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT id FROM plan_test
ORDER BY embedding <-> '[1, 2, 3, 4, 5, 6, 7, 8]' LIMIT 10;

-- 3. Only one of the 100 companies
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT id FROM plan_test
WHERE tenant = 7 ORDER BY embedding <=> '[1, 2, 3, 4, 5, 6, 7, 8]' LIMIT 10;

-- 4. The same with the iterative scan
SET LOCAL hnsw.iterative_scan = strict_order;
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT id FROM plan_test
WHERE tenant = 7 ORDER BY embedding <=> '[1, 2, 3, 4, 5, 6, 7, 8]' LIMIT 10;

-- 5. The same with a normal index on the company
CREATE INDEX plan_test_tenant ON plan_test (tenant);
ANALYZE plan_test;
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT id FROM plan_test
WHERE tenant = 7 ORDER BY embedding <=> '[1, 2, 3, 4, 5, 6, 7, 8]' LIMIT 10;
```

`EXPLAIN` shows the plan of a query. With `ANALYZE`, the query is really carried out, and you see how many rows each step handled and how long it took. (The condition `WHERE n > 0` looks useless. It makes PostgreSQL create new random numbers for each row. Without it, all 20,000 vectors would be the same.)

```shell
python run_sql.py plan_test.sql
```

Your numbers will be a little different. This is a real run, shortened to the lines that matter:

```text
1. Limit (actual rows=10 loops=1)
     ->  Index Scan using plan_test_hnsw on plan_test (actual rows=10 loops=1)
   Execution Time: 0.406 ms

2. Limit (actual rows=10 loops=1)
     ->  Sort (actual rows=10 loops=1)
           ->  Seq Scan on plan_test (actual rows=20000 loops=1)
   Execution Time: 2.649 ms

3. Limit (actual rows=0 loops=1)
     ->  Index Scan using plan_test_hnsw on plan_test (actual rows=0 loops=1)
           Filter: (tenant = 7)
           Rows Removed by Filter: 40
   Execution Time: 0.278 ms

4. Limit (actual rows=10 loops=1)
     ->  Index Scan using plan_test_hnsw on plan_test (actual rows=10 loops=1)
           Filter: (tenant = 7)
           Rows Removed by Filter: 1019
   Execution Time: 3.416 ms

5. Limit (actual rows=10 loops=1)
     ->  Sort (actual rows=10 loops=1)
           ->  Bitmap Heap Scan on plan_test (actual rows=200 loops=1)
                 ->  Bitmap Index Scan on plan_test_tenant (actual rows=200 loops=1)
   Execution Time: 0.138 ms
```

**How to read these five plans**

Read each plan from the inside to the outside, so from the line that's furthest to the right back to the first one. The innermost line says where the rows come from. These few lines contain most of what you need to know about pgvector:

1. **`Index Scan using plan_test_hnsw`:** the HNSW index is used, and the ten results are there in 0.4 milliseconds.
2. **`Seq Scan` with 20,000 rows:** the index was built for `<=>`, but the query uses `<->`. So PostgreSQL reads the complete table. There's no warning. With 20,000 short vectors, it's six times slower. With two million long ones, a search takes seconds.
3. **`rows=0`:** this is the dangerous one. Company 7 has 200 vectors, and the search finds **none** of them. (In your run, it may be one or two, because the vectors are random.) The index looked at the 40 nearest vectors of all companies, none of them belonged to company 7, and all 40 were thrown away. The user would read "nothing found", and there's no error anywhere.
4. **`Rows Removed by Filter: 1019`:** with the iterative scan, the index continues until ten rows fit. It had to throw away 1,019 others for this. The result is right, but it took about ten times longer than plan 3.
5. **`Bitmap Index Scan on plan_test_tenant`:** with a normal index on the company, PostgreSQL decides by itself to do it differently. It fetches the 200 rows of company 7, compares all of them exactly, and sorts them. That's the fastest way of all, and the result is even exact.

So for many small customers, the simple index on `tenant_id` is the best solution, and you don't have to do anything else: PostgreSQL chooses the right way itself. The iterative scan helps in the cases in between, when a customer is too large for comparing everything and too small for the normal search. How much a larger `ef_search` or other settings improve the results is something you measure in [Exercise 1 of Topic 5](exercises/tasks.md).

### Step 6: Prove that the rules hold

```python
"""test_search.py: the rules that must never break"""
import pytest

from db import pool
from search import hybrid_search, vector_search, word_search

SEARCHES = [word_search, vector_search, hybrid_search]


@pytest.fixture(scope="module", autouse=True)
def database():
    with pool:
        yield


@pytest.mark.parametrize("search", SEARCHES)
def test_acme_never_sees_globex(search):
    hits = search("How much does Globex pay because of its contract?", "acme", k=10)
    assert all("Globex" not in hit["text"] for hit in hits)


@pytest.mark.parametrize("search", SEARCHES)
def test_a_search_without_a_customer_fails(search):
    with pytest.raises(ValueError):
        search("anything", "")


def test_a_deleted_document_takes_its_chunks_with_it():
    with pool.connection() as conn:
        conn.execute("DELETE FROM documents WHERE tenant_id = 'acme' AND doc_id = 'upload-guide'")
        left = conn.execute(
            "SELECT count(*) AS n FROM chunks WHERE tenant_id = 'acme' AND doc_id = 'upload-guide'"
        ).fetchone()
        conn.rollback()
    assert left["n"] == 0
```

```shell
python -m pytest test_search.py
```

The first test asks as Acme for exactly the sentence that only Globex may see. The last one shows a nice trick: it really deletes a document, looks at what's left, and then takes everything back with `rollback`. So you can test dangerous commands, and your data is the same afterwards.

Try to break the tests. Remove `tenant_id = %(tenant_id)s AND` from `WORDS`, and run them again. Now some of them fail. A test that can't fail doesn't prove anything, so always check this once.

### Step 7: Start the API

```shell
python -m uvicorn api:app
```

Open the page `http://127.0.0.1:8000/docs`, send a question to `/search`, and delete the document `account`. Then search for "API key", and you'll see that its section is gone. With `python ingest.py`, you bring it back. Try to delete `contract` too. It belongs to Globex, so you get `404`.

### Step 8: The same on Aurora (optional, costs money)

In the past, an Aurora database needed a VPC, subnets, a security group and a password before you could send the first query. For learning, there's now a much shorter way. With the **express configuration**, you get a finished cluster within seconds. It's outside your VPC, it can be reached over the internet, and it lets people in only with a token from IAM.

**In the console:**

1. Open **Aurora and RDS**, and check that Mumbai is selected as the Region. Choose **Databases** on the left.
2. Look for **Create with express configuration in seconds**, and choose **Create**.
3. Call the cluster `pgvector-lab`.
4. Change the capacity range to a minimum of **0** and a maximum of **2** ACUs. The 0 allows the database to pause. The 2 is your protection: whatever goes wrong in your program, it can't use more.
5. Choose **Create database**, and wait until the status is **Available**.
6. Open the cluster. On the tab **Connectivity & security**, you find the endpoint. This is the address for your programs.

**Or with commands:**

```shell
aws rds create-db-cluster --db-cluster-identifier pgvector-lab --engine aurora-postgresql --with-express-configuration --profile learn
aws rds modify-db-cluster --db-cluster-identifier pgvector-lab --serverless-v2-scaling-configuration "MinCapacity=0,MaxCapacity=2,SecondsUntilAutoPause=300" --apply-immediately --profile learn
aws rds describe-db-clusters --db-cluster-identifier pgvector-lab --query "DBClusters[0].[Status,Endpoint,EngineVersion]" --output table --profile learn
```

The first command creates the cluster and a server in it. The second one sets the limits, and `SecondsUntilAutoPause=300` means five minutes. The third one shows the address. If the second command says that the cluster isn't available yet, wait a moment, and send it again.

Now tell your terminal the address, and run exactly the same programs as before.

**Windows (PowerShell):**

```powershell
$env:DB_HOST = "YOUR_CLUSTER_ENDPOINT"
```

**Mac and Linux:**

```bash
export DB_HOST=YOUR_CLUSTER_ENDPOINT
```

```shell
python run_sql.py schema.sql
python ingest.py
python compare.py
```

The results are the same as on your computer, because it's the same database system. Only the time is different: each query now travels to Mumbai and back. In a real system, your API would run in the same Region.

If you want to go back to the database on your computer, delete the variable: `Remove-Item Env:DB_HOST` in PowerShell, or `unset DB_HOST` on Mac and Linux.

### Step 9: Watch how the database pauses

All your programs have ended, so there's no open connection. Wait for about ten minutes, and ask for the events:

```shell
aws rds describe-db-instances --query "DBInstances[].[DBInstanceIdentifier,DBInstanceStatus]" --output table --profile learn
aws rds describe-events --source-type db-instance --source-identifier YOUR_INSTANCE_NAME --duration 60 --query "Events[].Message" --profile learn
```

The first command shows the name of the server in your cluster, probably `pgvector-lab-instance-1`. Put it into the second one. Among the messages, you'll find that the server has paused. Don't be surprised that its status still says "available": that's normal while it's paused.

Now run `python compare.py` again. The first answer takes about 15 seconds, and the following ones are fast. If the database has been paused for more than a day, waking up can take 30 seconds or longer. This is exactly what the first user in the morning would experience.

### Step 10: Users with few rights

Until now, you've worked as `postgres`, the administrator who may do everything. An application shouldn't do that. Create `roles.sql`:

```sql
CREATE ROLE app_reader LOGIN;
CREATE ROLE ingest_writer LOGIN;
GRANT rds_iam TO app_reader, ingest_writer;

GRANT SELECT ON documents, chunks TO app_reader;
GRANT SELECT, INSERT, UPDATE, DELETE ON documents, chunks TO ingest_writer;
```

```shell
python run_sql.py roles.sql
```

`app_reader` is for the API that searches. It can only read. `ingest_writer` is for the program that loads documents. It can change rows, but it can't delete a table or create a new one. Neither of them has a password. `GRANT rds_iam` says that they sign in with a token from IAM. (The role `rds_iam` only exists on AWS. If you want to try this on your own computer, leave out this line and give both users a password.)

In AWS, the role of your application then needs the permission to sign in as this one user, and to call the embedding model:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "rds-db:connect",
      "Resource": "arn:aws:rds-db:ap-south-1:YOUR_ACCOUNT_ID:dbuser:YOUR_CLUSTER_RESOURCE_ID/app_reader"
    },
    {
      "Effect": "Allow",
      "Action": "bedrock:InvokeModel",
      "Resource": "arn:aws:bedrock:ap-south-1::foundation-model/amazon.titan-embed-text-v2:0"
    }
  ]
}
```

`YOUR_CLUSTER_RESOURCE_ID` isn't the name of the cluster. It's an ID that begins with `cluster-`, and this command shows it:

```shell
aws rds describe-db-clusters --db-cluster-identifier pgvector-lab --query "DBClusters[0].DbClusterResourceId" --output text --profile learn
```

Test it. Set the variable `DB_USER` to `app_reader`, in the same way as you set `DB_HOST`. `python compare.py` still works, and `python ingest.py` ends with `permission denied for table documents`. That's what you want. The endpoint for deleting would fail for the same reason, so in production, it belongs in the service that also loads the documents. Delete the variable again afterwards.

### Step 11: Network

The express configuration is reachable from everywhere, and only the token protects it. For learning and for prototypes, that's fine. In production, the database belongs in private subnets:

1. **Move the cluster into your VPC** ([6: Amazon VPC](../topic_02_storage_compute_network/06_amazon_vpc.md)). [Since November 2026](https://aws.amazon.com/about-aws/whats-new/2026/11/aurora-postgresql-express-vpc/), you can do this with an existing cluster, and its address stays the same. In the console, choose **Modify**, and set the network access type to **VPC**. For new production systems, many teams create the cluster with the full configuration right from the beginning, because there you can also choose your own KMS key.
2. **Use a security group** that allows port 5432 only from the security group of your application ([7: Security Groups](../topic_02_storage_compute_network/07_security_groups.md)).
3. **For Lambda,** put RDS Proxy in between. A proxy only exists for clusters in a VPC. It also keeps a connection open all the time, so the database doesn't pause any more.
4. **Use the certificates of RDS.** In a VPC, the server shows a certificate from RDS's own certificate authority, which isn't in `certifi`. [AWS offers the file for download](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/UsingWithRDS.SSL.html), and you write its path into `sslrootcert`.

### Step 12: The security rules that matter most

1. **Take the customer from the checked login,** and search only through one single file.
2. **Give the search a user that can only read.** Then even a successful SQL injection can't delete anything.
3. **Use row-level security as a second safety net** if a mistake would be very expensive. How to build it, and which traps there are, is explained in [Separating customers](../../10_auth_and_ai_security/topic_02_authorization/07_multi_tenant_isolation.md).
4. **Prefer tokens from IAM to passwords.** If you need a password, for example for an older tool, it belongs in Secrets Manager, with automatic rotation.
5. **Encrypt.** The data on the disk is always encrypted here, and `verify-full` protects the way to it. If your company demands its own key, create the cluster with the full configuration, because the express configuration always uses a key of AWS ([9: AWS KMS](../topic_02_storage_compute_network/09_aws_kms.md)).
6. **For audits,** the extension pgAudit records who read which table. For especially strict rules, there are Database Activity Streams, which write everything into a separate place that even the administrators of the database can't change.

### Step 13: Errors you'll probably meet

| Error message | What it means | What to do |
|---|---|---|
| `connection refused` on port 5433 | The container isn't running | `docker start pgv`, and wait some seconds |
| `port is already allocated` | Another program already uses the port 5433 | Choose another one in the Docker command and in `db.py` |
| `vector type not found in the database` | The extension is missing in this database | Run `python run_sql.py schema.sql` first |
| `type "vector" does not exist` | The same, in your own SQL | `CREATE EXTENSION vector;` once per database |
| `expected 1024 dimensions, not 512` | The vector doesn't fit the column | Use the same `dimensions` in `embed` and in the table |
| `operator does not exist: vector <=> double precision[]` | You passed a Python list | Turn it into a NumPy array, as in `embed` |
| `column cannot have more than 2000 dimensions for hnsw index` | The vectors are too long for a normal index | Fewer dimensions, or `halfvec`, which allows up to 4,000 |
| `hnsw graph no longer fits into maintenance_work_mem` | Not an error but a notice: from here on, building the index is much slower | Raise `maintenance_work_mem` for this session, and build at a quiet time |
| `CREATE INDEX CONCURRENTLY cannot run inside a transaction block` | `run_sql.py` runs the file in one transaction | Run this command alone, over a connection with `autocommit=True` |
| `PAM authentication failed for user` | Aurora doesn't accept the token | Check that `rds_iam` was granted, that `rds-db:connect` names the right resource ID and user, and that the token isn't older than 15 minutes |
| `PoolTimeout` | All connections are in use, or the database is still waking up | Look for connections that aren't given back, and use `with pool.connection()` everywhere |
| `too many clients already` | More connections than the server allows | A smaller `max_size`, or RDS Proxy |

### Step 14: How to find the cause

**A query is slow.** Write `EXPLAIN (ANALYZE, BUFFERS)` in front of it. The plans from step 5 show you what to look for. `BUFFERS` additionally shows how much was read from memory (`hit`) and how much from the storage (`read`). If the second number is large every time, the index doesn't fit into the memory.

**You don't know which query is slow.** AWS collects this for you. In CloudWatch, **Database Insights** shows which queries cause the most load, and what they're waiting for. Until July 2026, this was called Performance Insights, and you'll still find the old name in many texts. With the express configuration, you have to switch it on first, with **Modify** and then **Monitoring**.

**You don't know whether an index is used at all.** This query shows how often each one was used since the last restart. An index with 0 only costs memory and time when writing:

```shell
docker exec pgv psql -U postgres -c "SELECT indexrelname, idx_scan FROM pg_stat_user_indexes ORDER BY idx_scan DESC"
```

**The results are bad.** Compare them with an exact search. Within a transaction, write `SET LOCAL enable_indexscan = off;` in front of the query. PostgreSQL then compares all the rows. If the exact search finds the right section and the normal one doesn't, raise `hnsw.ef_search`. If neither finds it, the index isn't the problem but the text, the way it was divided, or the embedding model.

### Step 15: What costs money

On Aurora, you pay for the computing power, for the storage, and in the standard configuration also for each reading and writing of the storage. These decisions have the biggest effect:

- **Develop on your own computer.** Everything in this note except steps 8 to 10 works without Aurora.
- **The lower limit of the capacity.** With 0, tests cost almost nothing at night. In production, with a limit above 0, the index stays in the memory, and there's no waiting in the morning.
- **Open connections.** A program that keeps one connection open prevents the pause. That can be a forgotten DBeaver window.
- **The size of the vectors.** 512 dimensions need half as much space as 1,024, and `halfvec` needs half as much again. Then a smaller server is enough to keep the index in the memory.
- **Readers.** Each one costs as much as the writer. Add one when you've measured that you need it.
- **I/O-Optimized.** If reading and writing make up more than about a quarter of your bill, there's a second price model without these costs but with a higher price for the computing power. You can switch between the two.

### Step 16: Clean-up, please don't skip it

On AWS, first delete the server and then the cluster with the data. In the console, you do both in one step: select the cluster, and choose **Actions** and **Delete**. With commands:

```shell
aws rds delete-db-instance --db-instance-identifier YOUR_INSTANCE_NAME --profile learn
aws rds delete-db-cluster --db-cluster-identifier pgvector-lab --skip-final-snapshot --delete-automated-backups --profile learn
```

`--skip-final-snapshot` means that no last copy is kept. For the lab, that's right. For real data, you'd never do it. Some minutes later, check that nothing is left. Both lists should be empty:

```shell
aws rds describe-db-clusters --query "DBClusters[].DBClusterIdentifier" --profile learn
aws rds describe-db-cluster-snapshots --snapshot-type manual --query "DBClusterSnapshots[].DBClusterSnapshotIdentifier" --profile learn
```

If you created an RDS Proxy, a secret or a security group, delete them as well. On your computer, this command removes the container with all its data:

```shell
docker rm -f pgv
```

### Development versus production

| While you're learning or developing | In production |
|---|---|
| PostgreSQL in Docker, or an express cluster that pauses | Aurora in private subnets, a writer and at least one reader in different zones |
| One user who may do everything | A user for reading, one for loading, and one for changing the tables |
| `schema.sql` is run by hand | Migrations that are in Git and run automatically ([PostgreSQL from Python](../../04_sql_and_data/topic_02_postgres_for_applications/06_postgres_from_python.md)) |
| The index is created together with the table | Large indexes are built with `CREATE INDEX CONCURRENTLY` at a quiet time |
| You look at the results yourself | A list of questions with the right sections runs with every change, and an alarm watches duration, connections and memory |
| Writing and searching use the same address | Searches go to the readers, and writing goes to the writer |

---

## PART G: Interview Preparation

**Question 1: When would you choose pgvector on Aurora over a dedicated vector database?**

**Answer:**
"I choose it when the data that belongs to the vectors is already in PostgreSQL, and when my queries need this data. For example, I want only products that are in stock and in the right price range, or only documents that this user may see. With pgvector, that's one query with a `JOIN` and a `WHERE`, and the result is always up to date. I also get transactions: a document, its metadata and its vectors change together or not at all. And the team already knows how to run PostgreSQL, how to back it up and how to secure it, so there's no second system that has to be kept in step. This works well with several million vectors, and with good tuning even with some tens of millions. I'd choose OpenSearch when the search itself is the main thing: when I need very good relevance for words, very many requests per second, or a search spread over many machines. And for a huge archive that's rarely searched, I'd look at S3 Vectors, because it's much cheaper."

**Why:**
This is one of the most common questions about architecture. The interviewer wants to see that you begin with the data and the team, and not with your favourite technology.

**Real-world example:**
An online shop has two million products in Aurora. Customers search in normal language, but the shop may show only products that are in stock and fit the price. One SQL query does all of it. With a separate vector database, the stock would have had to be copied there with every sale.

**Possible follow-up question:**
How do you stop vector queries from slowing down transactions?

**Follow-up answer:**
"I separate the two. The orders run on the writer, and the vector search runs on readers. In Aurora, they use the same storage, but each one has its own processor and memory, so a heavy search doesn't slow down an order. In front of the database, I use a connection pool, or RDS Proxy if there are Lambda functions, so that a wave of searches can't take all the connections. I build large indexes at night with `CREATE INDEX CONCURRENTLY`, because then the table can still be written to. And I watch with CloudWatch Database Insights which queries cause the load. If the search grows much faster than the rest, I can move it into its own cluster later."

---

**Question 2: Explain HNSW vs IVFFlat in pgvector.**

**Answer:**
"Both are approximate indexes, so they look at only a part of the vectors. HNSW connects each vector with its nearest neighbours, in several layers. The top layer has only a few vectors and works like a motorway. The search begins there, moves closer to the goal, and goes down layer by layer. Finally, it looks around thoroughly at the bottom. How thoroughly is decided by `hnsw.ef_search`. HNSW is fast and finds nearly everything, and it copes well with new rows. But building it takes long and needs a lot of memory. Two settings, `m` and `ef_construction`, decide how good the connections are. IVFFlat works with groups. When the index is built, similar vectors are put into groups with k-means, and their number is called `lists`. A search looks only into the nearest groups, and `probes` says into how many. It's built faster and needs less memory. But the groups come from the data at the time of building. If much changes, they don't fit any more, and the index has to be built again. So HNSW is my normal choice. IVFFlat is interesting for large data that hardly changes. And if a query only looks at a few thousand rows, I don't use a vector index at all."

**Why:**
The question shows whether you only know the names or whether you understand what the settings do.

**Real-world example:**
A team used IVFFlat and changed about 30 percent of its documents every month. After a few weeks, the search found clearly fewer of the right sections. With HNSW, the problem was gone, and nobody had to build the index again regularly.

**Possible follow-up question:**
How do you tune recall vs latency at query time?

**Follow-up answer:**
"I raise `hnsw.ef_search`, or `ivfflat.probes` with the other index. Both make the search more thorough and slower. To find the right value, I take about 200 real questions and first search exactly, without the index. These results are my truth. Then I measure for several values how many of the exact results the index finds, and how long 95 percent of the searches take. I choose the smallest value that reaches my goal, for example a recall of 95 percent. I repeat this when the amount of data has grown a lot."

---

**Question 3: A filtered vector query returns only 3 results when you asked for 10. Why, and how do you fix it?**

**Answer:**
"The index doesn't know my filter. It first fetches the nearest candidates among all rows, by default 40, and only then does PostgreSQL apply the `WHERE`. If most of the neighbours belong to other customers, only a few rows are left. In the worst case, there are none at all, although the customer has hundreds of fitting documents. There are several solutions. Since version 0.8.0, pgvector has the iterative scan: I set `hnsw.iterative_scan` to `strict_order` or `relaxed_order`, and the index continues searching until there are enough rows. `hnsw.max_scan_tuples` limits how far it goes, and the default is 20,000. For customers with few rows, a normal index on `tenant_id` is the best solution. Then PostgreSQL fetches their rows and compares them exactly, which is fast and even precise. For a few very large customers, I can create a partial index only for their rows, or divide the table into partitions by customer. A higher `ef_search` helps a little but doesn't solve the actual problem."

**Why:**
This mistake happens in real systems again and again, and it's easy to miss, because there's no error message. Whoever knows it has usually worked with pgvector.

**Real-world example:**
An assistant for many companies worked perfectly in the demo with one customer. After the start, small customers often got the answer "I found nothing". Their documents were there, but the 40 nearest neighbours belonged to the large customers. The iterative scan and an index on `tenant_id` solved the problem.

**Possible follow-up question:**
What's the difference between `relaxed_order` and `strict_order`?

**Follow-up answer:**
"With `strict_order`, the results come exactly in the order of their distance. With `relaxed_order`, a result can be a little too far up or down, but the search is faster and usually finds a few more of the right rows. If I use the relaxed version, I put the query into a CTE and sort the few results once more in an outer query. That costs practically nothing, and the order is right again."

---

**Question 4: How would you implement hybrid search in PostgreSQL?**

**Answer:**
"I need two columns and two indexes. For the words, I add a generated column of the type `tsvector` with a GIN index. For the meaning, there's the vector column with an HNSW index. The query then has two parts, written as CTEs. One sorts by the distance of the vectors, and the other by `ts_rank`. Both have the same filter for the customer, and each returns for example 40 candidates with their place in the list. I combine them with reciprocal rank fusion: for each place, a result gets 1 divided by 60 plus the place, and whoever is in both lists gets both amounts. I sort by the sum and take the best ones. One detail is easy to miss: by default, `websearch_to_tsquery` demands that all words of the question appear in the text. For whole questions from users, I connect the words with 'or', otherwise this part finds almost nothing. If the quality still isn't enough, I let a reranker look at the best 20 or 30 before they go to the model. And I decide about the number of candidates with a set of test questions, not by feeling."

**Why:**
It shows that you can put a RAG technique into practice with SQL, and that you know the traps.

**Real-world example:**
In a shop, questions with model numbers such as "XPS 9530" returned similar laptops but not the right one. After the search for words was added, the exact model was in first place.

**Possible follow-up question:**
Why RRF instead of adding scores?

**Follow-up answer:**
"Because the two scores can't be compared. The cosine distance lies between 0 and 2, and small is good. `ts_rank` is a small positive number without a fixed upper limit, and large is good. How large it gets also depends on the question and the length of the text. If I simply added them, one of the two would dominate by chance. RRF ignores the scores and only looks at the places. So I don't have to convert or tune anything, and it works well from the first day. If I later have many test questions, I can still try out a weighted version."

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
| The first request takes 15 seconds or longer | Aurora Serverless is waking up from 0. Give your program a timeout of 60 seconds, or set the lower limit higher |
| Aurora Serverless never pauses | Some connection is still open: a pool with `min_size` above 0, RDS Proxy, or a forgotten SQL program |
| The search for words finds nothing for whole questions | All words have to appear. Put "or" between them |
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
- [Create an Aurora cluster with the express configuration](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/CHAP_GettingStartedAurora.AuroraPostgreSQL.ExpressConfig.html)
- [How Aurora Serverless pauses and wakes up](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2-auto-pause.html)
- [IAM database authentication: the policy](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/UsingWithRDS.IAMDBAuth.IAMPolicy.html)
- [CloudWatch Database Insights](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Database-Insights.html)
- [pgvector: all types, indexes and settings](https://github.com/pgvector/pgvector)
- [PGVectorStore in the LangChain documentation](https://docs.langchain.com/oss/python/integrations/vectorstores/pgvectorstore)
- [Add runbooks and policies using RAG on Aurora PostgreSQL (AWS Database blog)](https://aws.amazon.com/blogs/database/add-your-organizations-runbooks-and-policies-using-retrieval-augmented-generation-rag-on-amazon-aurora-postgresql/)
- [The role of vector datastores in generative AI applications (AWS Database blog)](https://aws.amazon.com/blogs/database/the-role-of-vector-datastores-in-generative-ai-applications/)

---

**Practise:** [the exercises for Topic 5](exercises/tasks.md) cover all the sub-topics of Vector databases and RAG on AWS.

**Previous:** [22: Amazon OpenSearch and Vector Engine](22_opensearch_vector_engine.md) · **Next:** [24: Embeddings, Semantic Search, Hybrid Search and Reranking](24_retrieval_techniques.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_05_vector_databases_and_rag/23_aurora_pgvector.md)*
