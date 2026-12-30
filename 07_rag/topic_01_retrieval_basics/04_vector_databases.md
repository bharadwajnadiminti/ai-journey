# 4: Vector databases

**[Topic 1: Search with meaning](../README.md#topic-1-search-with-meaning)** · **Sub-topic 4 of 11** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [3: Loading and chunking documents](03_chunking.md) · **Next:** [5: Hybrid search and reranking](../topic_02_better_retrieval/05_hybrid_search_reranking.md)

---

## Overview

A vector database stores vectors together with text and metadata, and quickly finds the most similar ones. With a few thousand chunks, you don't need one. With millions, with filters and with constant changes, you do. This sub-topic shows how the fast search works, what the settings mean, and how to choose from the many products.

**After this sub-topic you can**

- distinguish exact and approximate search
- explain the idea of HNSW, and use its two most important settings
- combine search with filters without losing results
- use pgvector and Qdrant from Python
- choose a database by requirements

**Why an AI Engineer needs it:** the choice of the database is rarely what decides the quality, but nearly always what decides the operation: cost, backups, rights, speed under load.

## 1. Exact search

The simplest search compares the question with every vector. That's exact, and faster than many people think: with 100,000 vectors, it takes a few milliseconds ([code in 2](02_embeddings.md#3-searching)). With 10 million, it takes a second or more, for each question.

So the first question is always: how many do you have? Up to about 100,000, NumPy or an exact search in the database you already have is completely enough.

## 2. Approximate search

**Approximate nearest neighbour** search (ANN) looks at only a fraction of the vectors and finds the right ones **nearly** always. The most widespread method is **HNSW**. The idea: every vector is connected with a few neighbours, like people in a network. You start somewhere, look at the neighbours, go to the one closest to the target, and continue until none is closer. Several levels help: at the top, there are only a few points with long jumps, and at the bottom, there are all of them with short connections. First roughly to the right area, then exactly.

```mermaid
flowchart TD
    subgraph L2["Upper level: few points, long jumps"]
        A1(("start")) --> B1(("x"))
    end
    subgraph L1["Middle level"]
        B2(("x")) --> C2(("y"))
    end
    subgraph L0["Lowest level: all points, short steps"]
        C3(("y")) --> D3(("z")) --> E3(("target"))
    end
    B1 --> B2
    C2 --> C3
```

**How to read this diagram**

You're looking for the point "target" among a million others. The three boxes are three levels of the same index (HNSW).

1. **At the top** there are only a few points, far apart. The search makes long jumps and quickly gets to roughly the right area.
2. **In the middle** there are more points. It takes up where it left off, at x, and moves on to y.
3. **At the bottom are all the points.** The last steps from y through z to the target are short and precise.

It's like a journey: first the motorway, then the main road, then the small street. Nobody looks at every single house on the way.

That's why a few hundred comparisons are enough. The price is that the best point is occasionally missed, because the search took the wrong exit at the top.

Let's build the lowest level ourselves, and see that it works with a fraction of the comparisons:

```python
import heapq
import numpy as np

rng = np.random.default_rng(3)
centres = rng.normal(size=(40, 32))
points = centres[rng.integers(0, 40, 4_000)] + rng.normal(scale=0.6, size=(4_000, 32))
points /= np.linalg.norm(points, axis=1, keepdims=True)

def build_graph(points: np.ndarray, near: int = 12, far: int = 4) -> list[list[int]]:
    similar = points @ points.T
    closest = np.argpartition(-similar, near + 1, axis=1)[:, :near + 1]
    return [sorted(set(row.tolist()) - {i} | set(rng.integers(0, len(points), far).tolist())) for i, row in enumerate(closest)]

def graph_search(query, graph, k: int, ef: int) -> tuple[list[int], int]:
    start = 0
    score = float(points[start] @ query)
    seen, compared = {start}, 1
    to_visit, best = [(-score, start)], [(score, start)]
    while to_visit:
        negative, node = heapq.heappop(to_visit)
        if len(best) == ef and -negative < best[0][0]:
            break                                             # nothing closer in sight
        for n in graph[node]:
            if n not in seen:
                seen.add(n); compared += 1
                s = float(points[n] @ query)
                if len(best) < ef or s > best[0][0]:
                    heapq.heappush(to_visit, (-s, n)); heapq.heappush(best, (s, n))
                    if len(best) > ef:
                        heapq.heappop(best)
    return [n for _, n in sorted(best, reverse=True)[:k]], compared

graph = build_graph(points)
queries = points[rng.integers(0, 4_000, 50)] + rng.normal(scale=0.03, size=(50, 32))
for ef in (10, 40, 160):
    found, work = 0, 0
    for q in queries:
        exact = set(np.argsort(-(points @ q))[:10].tolist())
        ids, compared = graph_search(q, graph, 10, ef)
        found += len(exact & set(ids)); work += compared
    print(f"ef={ef:<4} recall {found / 500:.0%}, compared {work / 50 / 4_000:.0%} of the points")
```

```text
ef=10   recall 72%, compared 4% of the points
ef=40   recall 98%, compared 9% of the points
ef=160  recall 99%, compared 23% of the points
```

What you see: with a higher `ef`, more of the right ones are found, and more has to be compared. **That's the central trade-off of every vector database: recall against speed.**

The settings that you'll meet everywhere:

| Setting | Meaning | Higher means |
|---|---|---|
| `m` | Connections per point | Better recall, more memory |
| `ef_construction` | Care when building | Better index, slower building |
| `ef` / `ef_search` | Care when searching | Better recall, slower search |

Start with the defaults, and only raise `ef_search` if you've measured that right results are missing. Compare with an exact search for this: which of the real top 10 does the index find? 95 percent and more is usual.

**IVF** is the second well-known method. It divides the points into groups, and searches only in the nearest ones. It needs less memory and is built faster, but it's more sensitive when the data changes.

## 3. Filters

"Only documents of the department HR, in English, that the user may see." Nearly every real search has filters, and here lies a trap:

- **Filtering afterwards**: fetch the 10 most similar ones, and throw out those that don't fit. If only 1 percent fits, probably nothing's left, although there are fitting ones.
- **Filtering beforehand or during the search**: only fitting ones are considered. That's right, but more difficult for the database.

```python
def filter_after(scores, allowed, k):
    top = np.argsort(-scores)[:k]
    return [int(i) for i in top if allowed[i]]

def filter_before(scores, allowed, k):
    return [int(i) for i in np.argsort(-np.where(allowed, scores, -np.inf))[:k]]

scores = points @ queries[0]
allowed = rng.random(4_000) < 0.01                 # 1 percent is allowed
print(len(filter_after(scores, allowed, 10)), "against", len(filter_before(scores, allowed, 10)))     # 0 against 10
```

Good databases do the second. Test it: search with a very strict filter, and count the results. With pgvector, you need `hnsw.iterative_scan` for this (from version 0.8 on), or it can also return too few.

```text
Asked for: the 3 most similar documents that Asha may see

filter afterwards     10 most similar  ->  9 are forbidden  ->  only 1 is left
filter beforehand     only permitted ones  ->  3 most similar  ->  3
```

**How to read this diagram**

Asha wants the 3 most similar documents, but she's only allowed to see some of them. It matters **when** the filter is applied.

1. **Afterwards:** the 10 most similar ones are searched for. 9 of them are forbidden and are removed. Only 1 is left, although there might be plenty of permitted ones on place 11 and below. The user sees one result and thinks that there's nothing else.
2. **Beforehand:** only the permitted documents are searched. From these, the 3 most similar ones are taken. She gets 3 good results.

The first version doesn't cause an error. It only gives worse results, and only for users with few rights. You'd never notice it with your own admin account. So also test with a user who's allowed to see very little.

## 4. pgvector: in the PostgreSQL you already have

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE chunks (
    id          text PRIMARY KEY,
    document_id text NOT NULL,
    department  text NOT NULL,
    body        text NOT NULL,
    embedding   vector(1024) NOT NULL
);
CREATE INDEX ON chunks USING hnsw (embedding vector_cosine_ops);
CREATE INDEX ON chunks (document_id);

SET hnsw.iterative_scan = 'strict_order';

SELECT id, body, 1 - (embedding <=> $1) AS similarity
FROM chunks
WHERE department = 'hr'
ORDER BY embedding <=> $1
LIMIT 5;
```

`<=>` is the cosine **distance**, so 0 is identical. The operator has to fit the index: `vector_cosine_ops` and `<=>`. If they don't fit, everything still works, only without the index and slowly. With `EXPLAIN`, you see whether it's used ([Indexes and query plans](../../04_sql_and_data/topic_02_postgres_for_applications/04_indexes_and_query_plans.md)).

The great advantage: text, vectors, users and rights are in **one** database, with transactions, backups and joins. If a document is deleted, its chunks disappear in the same transaction. For most projects with up to a few million chunks, that's the best start.

## 5. Qdrant: a specialist

```python
from qdrant_client import QdrantClient, models

db = QdrantClient(":memory:")                      # in real life: QdrantClient(url="http://localhost:6333")
db.create_collection("chunks", vectors_config=models.VectorParams(size=3, distance=models.Distance.COSINE))
db.upsert("chunks", points=[
    models.PointStruct(id=1, vector=[0.9, 0.1, 0.0], payload={"department": "hr", "text": "24 days of leave"}),
    models.PointStruct(id=2, vector=[0.8, 0.2, 0.1], payload={"department": "it", "text": "Leave the VPN on"}),
    models.PointStruct(id=3, vector=[0.1, 0.1, 0.9], payload={"department": "hr", "text": "Expenses in 30 days"}),
])
only_hr = models.Filter(must=[models.FieldCondition(key="department", match=models.MatchValue(value="hr"))])
for point in db.query_points("chunks", query=[1.0, 0.1, 0.0], query_filter=only_hr, limit=2).points:
    print(point.id, round(point.score, 2), point.payload["text"])
# 1 1.0 24 days of leave
# 3 0.12 Expenses in 30 days
```

The mode `:memory:` is great for tests and exercises, without a server.

Specialists bring filters during the search, hybrid search, compressed vectors and distribution over several servers. In return, you have a second system: with its own backup, its own access rights, and the task of keeping both in the same state.

## 6. Choosing one

| Product | Character |
|---|---|
| **pgvector** | An extension of PostgreSQL. Simple operation, everything in one place |
| **Qdrant**, **Weaviate**, **Milvus** | Open specialists, to run yourself or as a service |
| **Pinecone** | Only as a service, very little operation |
| **OpenSearch**, **Elasticsearch** | Strong full-text search plus vectors ([Amazon OpenSearch and Vector Engine](../../12_aws/topic_05_vector_databases_and_rag/22_opensearch_vector_engine.md)) |
| **Chroma**, **LanceDB**, **FAISS** | Embedded in your program, good for experiments. FAISS is a library, not a database |
| **S3 Vectors** and similar | Very cheap for large quantities that are rarely searched |

The questions that decide, in this order:

1. **What do you already run?** If PostgreSQL is there, begin with pgvector.
2. **How many vectors, how many queries per second?** Below a few million, nearly everything works.
3. **Do you need a strong full-text search?** For product numbers and technical terms: OpenSearch, or a specialist with hybrid search.
4. **How complicated are the filters and rights?** Joins with rights are easiest in PostgreSQL.
5. **Who operates it, and what does it cost per month?**

Benchmarks of the makers always show their own product in first place. If in doubt, load your own data into two of them.

## 7. In operation

- **Changes.** With each new version of a document: delete the old chunks, insert the new ones, all at once. In a specialist: insert the new ones with a version number, switch over, delete the old ones.
- **Rebuilding.** You must be able to create the index again from the sources at any time. It's a cache, not the truth.
- **Memory.** HNSW wants to be in memory. If it doesn't fit, the search suddenly gets ten times slower. Calculate beforehand ([the formula in 2](02_embeddings.md#5-dimensions-and-memory)).
- **Compare counts.** Every night: the number of documents in the source against that in the index.
- **Measure recall** after changes to the settings.

## How an AI Engineer uses this

A team has built a chatbot with a specialised vector database: 30,000 chunks, 200 questions a day, 300 dollars a month. The rights are in PostgreSQL. Every night, a script copies them over. In the morning, somebody who left the company yesterday can still find documents until 2 a.m.

You suggest moving to pgvector:

- 30,000 vectors are nothing. Even an exact search takes 20 milliseconds.
- The rights are checked with a join, always current.
- One system less, one script less, 300 dollars less.

The migration takes two days. If the company has 20 million chunks one day, it'll be worth thinking about it again. "We'll take the simple thing until it's no longer enough" is a decision that shows experience.

## Common mistakes

- Beginning a project with a comparison of ten vector databases.
- Filtering after the search.
- Index and operator don't fit together.
- Never measuring the recall of the approximate search.
- Using the vector database as the only place where data is stored.
- Building the index first, and then loading millions of rows. The other way round is much faster.

## Interview questions with answers

**Question 1: How does HNSW work, and which trade-off does it make?**

**Answer:** It's a graph with several levels. Every vector is linked to near neighbours. The search starts at the top with few points and long jumps, always goes to the neighbour closest to the question, and becomes more exact level by level. So it only looks at a fraction of the points. In return, it isn't guaranteed that the real nearest one is found. With `ef_search`, I set how much is looked at: more recall, or more speed. In addition, it needs a lot of memory.

**Why it matters:** It's in nearly every product. Whoever knows the principle can use the settings properly.

**Real example:** After growing to 5 million chunks, users found fewer and fewer documents. With the default for `ef_search`, the recall had fallen to 82 percent. With a higher value, it was 97, for 4 milliseconds more.

**Follow-up:** How do you measure this? **Answer:** For a few hundred questions, I calculate the exact top 10 without the index, and compare how many of them the index finds.

---

**Question 2: pgvector or a specialised vector database?**

**Answer:** If PostgreSQL is already there and there are up to a few million vectors, pgvector. I have one system, transactions, joins for rights, and existing backups. I change to a specialist if I need very many vectors or queries, a strong hybrid search, or compression, and if there's somebody to operate it. In both cases, I encapsulate the search behind a small interface, so that a change stays possible.

**Why it matters:** The interviewer wants to hear a decision with reasons, not a favourite product.

**Real example:** In a project with 200 million vectors, the memory for pgvector alone would have cost more than a specialist with compression.

**Follow-up:** What about the consistency between two systems? **Answer:** That's the price. I need a reliable way of transferring changes, for example the outbox pattern, and a nightly comparison.

### More questions, short answers

1. **What does ANN mean?** Approximate nearest neighbour: fast, but not guaranteed to be exact.
2. **From how many vectors on do you need an index?** Roughly from 100,000. Below that, exact search is fine.
3. **What's the danger of filtering afterwards?** With strict filters, too few or no results are left.
4. **What does FAISS lack to be a database?** Storage, filters, simultaneous changes, access rights.

## Quick revision

- Exact up to about 100,000, then approximate (HNSW).
- `ef_search`: recall against speed. Measure it against the exact search.
- Filter beforehand, never afterwards.
- pgvector if PostgreSQL is there; a specialist for a concrete reason.
- The index can be rebuilt at any time. The truth is in the source.

## Quick self-check

1. A strict filter returns only 2 instead of 10 results, although there are hundreds that fit. What do you suspect?
2. You have 40,000 chunks. Do you need HNSW?
3. In pgvector, the index is built with `vector_l2_ops`, and you search with `<=>`. What happens?

<details>
<summary>Answers</summary>

1. The filter is applied after the approximate search. Switch on filtering during the search or iterative scanning.
2. Not necessarily. Exact search takes a few milliseconds and has 100 percent recall.
3. The index isn't used, because it was built for a different distance. The results are right, but the search is slow.

</details>

## Resources

- [pgvector](https://github.com/pgvector/pgvector): short, complete instructions
- [Qdrant documentation](https://qdrant.tech/documentation/): concepts explained well
- [Pinecone: HNSW explained](https://www.pinecone.io/learn/series/faiss/hnsw/): with pictures

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Search with meaning.

**Previous:** [3: Loading and chunking documents](03_chunking.md) · **Next:** [5: Hybrid search and reranking](../topic_02_better_retrieval/05_hybrid_search_reranking.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2007_rag/topic_01_retrieval_basics/04_vector_databases.md)*
