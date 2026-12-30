# 7: JSONB and pgvector

**[Topic 2: PostgreSQL for applications](../README.md#topic-2-postgresql-for-applications)** · **Sub-topic 7 of 9** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [6: PostgreSQL from Python](06_postgres_from_python.md) · **Next:** [8: ETL pipelines](../topic_03_data_pipelines/08_etl_pipelines.md)

---

## Overview

PostgreSQL can do two things that not everyone knows about. It stores flexible data as JSON and can search in it, and with the extension **pgvector**, it finds texts with a similar meaning. Many AI applications therefore need no second database.

**After this sub-topic you can**

- store JSON in a column, query it and index it
- decide when a normal column is better
- store embeddings and search for similar ones
- combine the search with filters
- say what you have to pay attention to with approximate indexes

**Why an AI Engineer needs it:** documents from different sources have different properties. And a RAG system needs vectors, texts, permissions and dates together. If all of it is in the same database, one query with a normal `WHERE` is enough.

## 1. JSONB

`jsonb` stores JSON in a prepared form that can be searched quickly. (There's also the type `json`, which only stores the text. You practically never need it.)

```sql
CREATE TABLE docs (id int PRIMARY KEY, meta jsonb NOT NULL);

INSERT INTO docs VALUES
  (1, '{"type": "pdf", "pages": 12, "tags": ["hr", "leave"], "author": {"name": "Asha"}}'),
  (2, '{"type": "html", "tags": ["it"]}'),
  (3, '{"type": "pdf", "pages": 3, "tags": ["it", "vpn"]}');

SELECT id,
       meta->>'type'             AS type,
       meta->'author'->>'name'   AS author,
       (meta->>'pages')::int     AS pages
FROM docs
ORDER BY id;
```

```text
 id | type | author | pages
----+------+--------+-------
  1 | pdf  | Asha   |    12
  2 | html |        |
  3 | pdf  |        |     3
```

- `->` returns JSON, so that you can go deeper.
- `->>` returns text. For numbers, you have to convert it: `::int`.
- A missing key gives `NULL` and no error.

The operator `@>` asks: "does the left side contain the right side?"

```sql
SELECT id FROM docs WHERE meta @> '{"type": "pdf", "tags": ["it"]}';     -- 3
```

With a GIN index, this is fast even with millions of rows:

```sql
CREATE INDEX docs_meta ON docs USING gin (meta jsonb_path_ops);
```

You can unfold a list into rows, for example to count the tags:

```sql
SELECT tag, count(*)
FROM docs, jsonb_array_elements_text(meta->'tags') AS tag
GROUP BY tag
ORDER BY count(*) DESC, tag;
```

```text
  tag  | count
-------+-------
 it    |     2
 hr    |     1
 leave |     1
 vpn   |     1
```

## 2. Column or JSON?

It's tempting to put everything into `jsonb`, because then you never need a migration. But you give up a lot: no `NOT NULL`, no foreign key, no check of the type. If somebody writes `"page"` instead of `"pages"`, nobody notices.

| Normal column | `jsonb` |
|---|---|
| Every row has it | Only some rows have it |
| You filter or sort by it often | You mostly display it |
| It has to be right (customer, permission, date) | It's additional information |
| Examples: `tenant_id`, `department`, `created_at` | Examples: number of pages, original settings, raw answer of a model |

A permission **never** belongs in a flexible field. If the key is missing because of a spelling mistake, the document is suddenly visible to everyone, or to nobody.

## 3. pgvector: the idea

An embedding turns a text into a list of numbers. Texts with a similar meaning get similar numbers. [Embeddings](../../07_rag/topic_01_retrieval_basics/02_embeddings.md) explains how that works. Here it's about storing and searching.

```sql
CREATE EXTENSION vector;

CREATE TABLE chunks (
    id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    department text NOT NULL,
    body       text NOT NULL,
    embedding  vector(3) NOT NULL        -- 3 only in this example; real ones have 256 to 3072
);

INSERT INTO chunks (department, body, embedding) VALUES
  ('hr', 'Employees get 24 days of leave.',               '[0.9, 0.1, 0.0]'),
  ('hr', 'Sick leave needs a certificate after 3 days.',  '[0.7, 0.3, 0.1]'),
  ('it', 'Reset your password in the portal.',            '[0.0, 0.2, 0.9]'),
  ('it', 'The VPN needs the new client.',                 '[0.1, 0.1, 0.8]');
```

The extension isn't part of every PostgreSQL. Most cloud providers have it installed, and for your own computer, there's a ready-made Docker image (`pgvector/pgvector`).

The question "How many days of vacation do I have?" becomes a vector too, here `[0.8, 0.2, 0.0]`. Then you sort by the distance:

```sql
SELECT body, round((1 - (embedding <=> '[0.8, 0.2, 0.0]'))::numeric, 3) AS similarity
FROM chunks
ORDER BY embedding <=> '[0.8, 0.2, 0.0]'
LIMIT 3;
```

```text
                     body                     | similarity
----------------------------------------------+------------
 Employees get 24 days of leave.              |      0.991
 Sick leave needs a certificate after 3 days. |      0.979
 The VPN needs the new client.                |      0.149
```

`<=>` is the **cosine distance**: 0 means the same direction, so the most similar comes first. `1 - distance` gives the similarity, which is easier to read.

| Operator | Meaning | When |
|---|---|---|
| `<=>` | Cosine distance | The usual choice for texts |
| `<->` | Straight-line distance (L2) | Some image models |
| `<#>` | Negative inner product | Vectors of length 1; a bit faster |

Use the distance that the documentation of your embedding model recommends.

Look at the third row. "VPN" has nothing to do with leave and is still in the result. A vector search always returns something, even if nothing fits. That's why you need a lower limit for the similarity, or a second check ([Hybrid search and reranking](../../07_rag/topic_02_better_retrieval/05_hybrid_search_reranking.md)).

## 4. Filters: the real advantage

A user from IT may only see documents of their department. That's a normal condition:

```sql
SELECT body
FROM chunks
WHERE department = 'it'
ORDER BY embedding <=> '[0.8, 0.2, 0.0]'
LIMIT 3;
```

Nothing from HR can appear here, however similar it is. You can join with the table of permissions, filter by date, and delete a document together with its chunks in one transaction. With a separate vector database, you'd have to keep two systems in step for this.

## 5. Indexes for vectors

Without an index, the database compares the question with every row. This is exact, and with up to some tens of thousands of rows, it's fast enough. After that, you need an approximate index:

```sql
CREATE INDEX chunks_embedding ON chunks
USING hnsw (embedding vector_cosine_ops);
```

**HNSW** builds a network in which every vector knows some of its neighbours. The search jumps from neighbour to neighbour, always closer to the goal. It sees only a small part of the data and sometimes misses a hit. The share of the real best hits that it finds is called **recall**.

```mermaid
flowchart LR
    Q["Question"] --> E["Entry point"]
    E --> A["closer"] --> B["even closer"] --> C["the best neighbours"]
```

**How to read this diagram**

You're looking for the vectors that are most similar to your question, without comparing all of them. This picture shows how an HNSW index does it.

1. **It begins at a fixed entry point,** some vector or other.
2. **This one knows its neighbours.** The search looks at which of them is closer to the question, and goes there.
3. **From there, it goes on again,** a little closer each time.
4. **When no neighbour is closer any more,** the best ones have been found.

So with a million vectors, only a few hundred or thousand are compared. The price for this: the search can take a wrong turn and miss a good result. That's why it's called an **approximate** search.

The settings in the table below decide how thoroughly it looks: more neighbours mean better results, but also more time.

| Setting | Effect |
|---|---|
| `m` (default 16) | Neighbours per vector. More: better hits, more memory |
| `ef_construction` (default 64) | Effort when building |
| `hnsw.ef_search` (default 40) | Effort when searching. More: better hits, slower |

The operator class has to fit the operator in the query. An index with `vector_cosine_ops` only helps with `<=>`. If you use `<->` by mistake, the database reads everything, without any warning.

**The trap with filters.** The index first finds the 40 most similar rows and only then checks the condition. If your department makes up only one percent of the data, maybe not a single one of the 40 is left, and the user gets "nothing found", although suitable passages exist. Since version 0.8, pgvector can continue searching until there are enough:

```sql
SET hnsw.iterative_scan = strict_order;
```

Other ways are partial indexes per large customer, or dividing the table into partitions.

A normal `vector` column can only be indexed up to 2,000 dimensions. For larger ones, there's `halfvec`, which stores every number with 2 bytes instead of 4, and works up to 4,000 dimensions. The loss of quality is usually tiny, and the index is half as big.

## 6. Searching for words too

Vector search is weak at exact terms such as error codes, names and part numbers. PostgreSQL also has a normal full text search:

```sql
SELECT id, body
FROM chunks
WHERE to_tsvector('english', body) @@ websearch_to_tsquery('english', 'VPN client');
```

`to_tsvector` reduces words to their basic form, so that "clients" also finds "client". With a GIN index, this is fast. Combining both kinds of search is called **hybrid search**, and it's usually better than either alone. [Hybrid search and reranking](../../07_rag/topic_02_better_retrieval/05_hybrid_search_reranking.md) is about exactly that.

## 7. How much space does it need?

A vector with 1,024 dimensions has 4 bytes per number, so about 4 kB. For a million chunks:

```python
def vector_size_gb(rows: int, dimensions: int, bytes_per_number: int = 4) -> float:
    return rows * dimensions * bytes_per_number / 1024**3

print(round(vector_size_gb(1_000_000, 1024), 1))                      # 3.8
print(round(vector_size_gb(1_000_000, 1024, bytes_per_number=2), 1))  # 1.9
```

The index comes on top and is about as large again. For the search to be fast, it should fit into the memory of the database. So plan with 8 GB of memory for a million vectors of this size, or save with `halfvec` or fewer dimensions.

## How an AI Engineer uses this

You're building an assistant for 30 departments with 200,000 chunks. A colleague suggests a separate vector database. You compare:

- The documents, users and permissions are already in PostgreSQL.
- 200,000 vectors with 1,024 dimensions need less than 1 GB.
- Every search has to filter by permissions. In PostgreSQL, that's a join.
- When a document is deleted, its chunks have to disappear at once. With `ON DELETE CASCADE`, this happens in the same transaction.
- One system less to operate, to back up and to secure.

So you begin with pgvector. You put the search behind an interface of your own, so that it can be replaced later. A separate vector database becomes interesting with many millions of vectors, very many searches per second, or special functions. [Vector databases](../../07_rag/topic_01_retrieval_basics/04_vector_databases.md) compares them.

## Common mistakes

- Everything in `jsonb`, including permissions.
- The operator in the query doesn't fit the index.
- Filtering after the search in Python: load 10 hits, throw away 9, and one remains.
- Mixing vectors from two different models in one column. Their numbers can't be compared. Store the name of the model next to them.
- Expecting that the search will return nothing if nothing fits.
- Building an index before loading millions of rows. It's faster the other way round.

## Interview questions with answers

**Question 1: When is pgvector enough, and when do you need a separate vector database?**

**Answer:** pgvector is enough if there are up to a few million vectors, the business data is in PostgreSQL anyway, and filters and permissions are important. The big advantage is one query and one transaction for everything. I'd consider a separate database with tens of millions of vectors or more, with a very high load, or if the vector search would slow down the rest of the database.

**Why it matters:** The interviewer wants to see whether you introduce new systems for a reason or because they're popular.

**Real example:** An internal knowledge assistant with 300,000 passages ran on pgvector with answers in under 20 milliseconds. The model needed two seconds. The database was never the bottleneck.

**Follow-up:** How do you keep the decision open? **Answer:** I put the search behind an interface with a few methods, and I keep the original texts, so that everything can be embedded again somewhere else.

---

**Question 2: Your vector search with a filter returns too few hits. Why?**

**Answer:** An approximate index first looks for the nearest neighbours and applies the filter afterwards. If only few rows fit the filter, most of the candidates are dropped. I can raise `ef_search`, turn on the iterative scan, create a partial index for the frequent filters, or do without the approximate index if the filter leaves only a few thousand rows.

**Why it matters:** This mistake is invisible in a demo, because there are hardly any filters there. In production, it hits exactly the small customers.

**Real example:** A customer with 200 of 2 million documents often got "nothing found". With the iterative scan, the problem was solved.

**Follow-up:** How would you have noticed it earlier? **Answer:** With an evaluation per customer. I compare the hits of the index with an exact search and calculate the recall, separately for large and small customers.

### More questions, short answers

1. **What's the difference between `->` and `->>`?** The first returns JSON, the second text.
2. **What does `<=>` calculate?** The cosine distance, where small means similar.
3. **What's recall with an approximate index?** The share of the real nearest neighbours that it finds.
4. **What does `halfvec` save?** Half of the space, because each number has 2 bytes.

## Quick revision

| Task | Tool |
|---|---|
| Text from JSON | `meta->>'type'` |
| Contains | `meta @> '{"type": "pdf"}'`, with a GIN index |
| Unfold a list | `jsonb_array_elements_text` |
| Most similar rows | `ORDER BY embedding <=> $1 LIMIT 5` |
| Fast search | `USING hnsw (embedding vector_cosine_ops)` |
| Better hits | Raise `hnsw.ef_search` |
| Filter leaves too few | `hnsw.iterative_scan` |
| Exact words | `to_tsvector` and `websearch_to_tsquery` |

## Quick self-check

1. Why doesn't `department` belong in `jsonb` if permissions depend on it?
2. You create the index with `vector_cosine_ops` and search with `<->`. What happens?
3. Is a similarity of 0.149 a hit?

<details>
<summary>Answers</summary>

1. The database can't guarantee there that it's present and correct. One spelling mistake, and the filter doesn't work.
2. The index isn't used, and the query reads the whole table.
3. Probably not. The search always returns the nearest rows, even if none of them fits. You need a limit, which you determine with test questions.

</details>

## Resources

- [PostgreSQL: JSON types](https://www.postgresql.org/docs/current/datatype-json.html): operators and indexes
- [pgvector](https://github.com/pgvector/pgvector): everything about types, indexes and settings
- [PostgreSQL: full text search](https://www.postgresql.org/docs/current/textsearch.html): from the introduction to ranking

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of PostgreSQL for applications.

**Previous:** [6: PostgreSQL from Python](06_postgres_from_python.md) · **Next:** [8: ETL pipelines](../topic_03_data_pipelines/08_etl_pipelines.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2004_sql_and_data/topic_02_postgres_for_applications/07_jsonb_and_pgvector.md)*
