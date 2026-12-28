# Exercises for Topic 5: Vector databases and RAG on AWS

[All topics](../../README.md)

**Sub-topics:** [22: Amazon OpenSearch and Vector Engine](../22_opensearch_vector_engine.md) · [23: Aurora PostgreSQL and pgvector](../23_aurora_pgvector.md) · [24: Embeddings, Semantic Search, Hybrid Search and Reranking](../24_retrieval_techniques.md) · [25: Production RAG Architecture](../25_production_rag_aws.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | The right index | [22](../22_opensearch_vector_engine.md), [23](../23_aurora_pgvector.md) | [`ex1.py`](ex1.py), [`ex1.md`](ex1.md) | to do |
| Exercise 2 | Hybrid search on OpenSearch | [22](../22_opensearch_vector_engine.md), [24](../24_retrieval_techniques.md) | [`ex2.py`](ex2.py), [`ex2.md`](ex2.md) | to do |
| Exercise 3 | Vectors beside business data | [23](../23_aurora_pgvector.md), [24](../24_retrieval_techniques.md) | [`schema.sql`](schema.sql), [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py) | to do |
| Exercise 4 | Keeping the index fresh | [25](../25_production_rag_aws.md) | [`pipeline.py`](pipeline.py), [`test_pipeline.py`](test_pipeline.py), [`ex4.md`](ex4.md) | to do |
| Bonus | A design with a budget | [25](../25_production_rag_aws.md), [22](../22_opensearch_vector_engine.md), [23](../23_aurora_pgvector.md) | [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: The right index

**File:** [`ex1.py`](ex1.py), [`ex1.md`](ex1.md) · **Sub-topics:** [22](../22_opensearch_vector_engine.md), [23](../23_aurora_pgvector.md)

Compare two vector stores with your own data, before anyone asks you for an opinion.

**The full task**

```text
1. Run OpenSearch and PostgreSQL with pgvector locally in containers. 100,000 vectors with 256 dimensions.
2. Compute the exact neighbours for 200 questions. That's your truth.
3. HNSW in both. Change m, ef_construction and ef_search. Measure recall@10 and p95 for each combination.
4. With a filter that only matches 1% of the rows: what happens to recall and duration?
5. Duration for loading, size on disk, memory.
6. In ex1.md: a diagram of recall against duration, and the costs per month of both on AWS for this amount.
```

**Hints**

- Artificial vectors from a few hundred clusters behave more realistically than evenly distributed random ones.
- Look at the query plan: is the index really used?

**Expected result**

- A curve for each store, and an explanation for the filter case.

---

## Exercise 2: Hybrid search on OpenSearch

**File:** [`ex2.py`](ex2.py), [`ex2.md`](ex2.md) · **Sub-topics:** [22](../22_opensearch_vector_engine.md), [24](../24_retrieval_techniques.md)

Combine keyword and vector search, and measure each step.

**The full task**

```text
1. 1,000 sections from real documents with product numbers and abbreviations. 60 questions, a third of them exact terms.
2. Measure: BM25 only, vectors only, both with RRF, both plus a reranker.
3. Per kind of question: who wins where?
4. Filter by department and date before the search, not afterwards. Prove the difference.
5. Duration and costs per question for each version.
6. In ex2.md: which version do you take, and which one if an answer may only take 300 ms?
```

**Hints**

- For Bedrock rerankers, check whether they exist in your Region. Otherwise, take a small local one.

**Expected result**

- The combination beats both individual ones, and you know how much the reranker adds.

---

## Exercise 3: Vectors beside business data

**File:** [`schema.sql`](schema.sql), [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py) · **Sub-topics:** [23](../23_aurora_pgvector.md), [24](../24_retrieval_techniques.md)

Use PostgreSQL for what a pure vector database can't do.

**The full task**

```text
1. Tables: products with price and stock, reviews with embeddings, customers with orders.
2. "Quiet headphones under 100 euros, in stock, with good reviews about noise": one SQL query.
3. Row-level security per customer, also for the vector search.
4. Changing the embedding model without an interruption: a second column, filled in the background, switch, go back.
5. 100,000 rows: read the query plan, find the right index, compare before and after.
6. Tests for rights, for switching and for an empty result.
```

**Hints**

- With filters, `hnsw.iterative_scan` is worth a look.

**Expected result**

- One query instead of three calls, under 50 ms.

---

## Exercise 4: Keeping the index fresh

**File:** [`pipeline.py`](pipeline.py), [`test_pipeline.py`](test_pipeline.py), [`ex4.md`](ex4.md) · **Sub-topics:** [25](../25_production_rag_aws.md)

Build the ingestion of a RAG system for real operation.

**The full task**

```text
1. Sources: a folder that plays the part of S3. Events for new, changed and deleted.
2. Only recompute what's changed. Deleted ones disappear from the search within a minute.
3. Permissions come along and also change without the text changing.
4. A broken document doesn't stop the others. It lands in a list with the reason.
5. A comparison every night: source against index. It finds and repairs 5 differences that you build in.
6. Metrics: age of the oldest unprocessed change, failures, costs per 1,000 documents.
```

**Hints**

- A hash of the text and a hash of the permissions, separately.

**Expected result**

- After 500 random changes, the source and index are the same, and you can prove it.

---

## Bonus: A design with a budget

**File:** [`bonus.md`](bonus.md) · **Sub-topics:** [25](../25_production_rag_aws.md), [22](../22_opensearch_vector_engine.md), [23](../23_aurora_pgvector.md)

Design the RAG system of a company with 50,000 documents for three budgets.

**The full task**

```text
1. 2,000 users, 8,000 questions a day, 200 changes a day, answers under 4 seconds, three departments with secrets.
2. Three designs: 200, 1,500 and 8,000 dollars a month. Architecture, services, what's left out.
3. A calculation per design: ingestion, storage, search, model, network, monitoring.
4. What breaks first if the use grows tenfold?
5. Which 5 questions do you ask before you begin?
```

**Hints**

- The model is often the largest item. Calculate it first.

**Expected result**

- Three pages, one per design, with a calculation that somebody else can follow.
