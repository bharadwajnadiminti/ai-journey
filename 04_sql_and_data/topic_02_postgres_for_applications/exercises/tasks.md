# Exercises for Topic 2: PostgreSQL for applications

[All topics](../../README.md)

**Sub-topics:** [3: Tables, keys and constraints](../03_tables_keys_constraints.md) · [4: Indexes and query plans](../04_indexes_and_query_plans.md) · [5: Transactions and locks](../05_transactions_and_locks.md) · [6: PostgreSQL from Python](../06_postgres_from_python.md) · [7: JSONB and pgvector](../07_jsonb_and_pgvector.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | Tables for a document assistant | [3](../03_tables_keys_constraints.md) | [`ex1.sql`](ex1.sql) | to do |
| Exercise 2 | Make a slow query fast | [4](../04_indexes_and_query_plans.md) | [`ex2.sql`](ex2.sql) | to do |
| Exercise 3 | A budget that holds | [5](../05_transactions_and_locks.md), [6](../06_postgres_from_python.md) | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Search with permissions | [7](../07_jsonb_and_pgvector.md), [6](../06_postgres_from_python.md) | [`ex4.py`](ex4.py) | to do |
| Bonus | Text to SQL, but safe | [6](../06_postgres_from_python.md), [5](../05_transactions_and_locks.md) | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: Tables for a document assistant

**File:** [`ex1.sql`](ex1.sql) · **Sub-topics:** [3](../03_tables_keys_constraints.md)

Design the tables of a RAG application, and prove that the database refuses wrong data.

**The full task**

```text
The application: employees upload documents. Each document has several versions. Each version is
cut into chunks. Employees ask questions, and each answer uses several chunks. An answer can be
rated once by the person who asked.

1. First draw the tables as a Mermaid diagram in a comment.
2. Write the CREATE TABLE commands: keys, foreign keys with a sensible ON DELETE, NOT NULL,
   UNIQUE and CHECK.
3. For each answer, store everything you'd need to create it again.
4. Insert a small example: 1 document, 2 versions, 3 chunks, 1 question, 1 answer, 1 rating.
5. Write FIVE commands that the database has to refuse, each because of a different rule. Copy
   the error message below each one.
6. Delete the user who asked. What disappears, and what stays? Is that what you wanted?
```

**Hints**

- "Used several chunks" is many to many. This needs a table in between.
- An old version of a document may still be the source of an old answer. What does this mean for ON DELETE?

**Expected result**

- Five different error messages, for example for a foreign key, UNIQUE, CHECK, NOT NULL and the wrong type.

---

## Exercise 2: Make a slow query fast

**File:** [`ex2.sql`](ex2.sql) · **Sub-topics:** [4](../04_indexes_and_query_plans.md)

Measure, create an index, and measure again.

**The full task**

```text
1. Create a table events with 2 million rows (the command is below).
2. Measure these three queries with EXPLAIN (ANALYZE, BUFFERS), and write down the time, the kind
   of scan and the number of rows removed:
     a. the 50 newest events of user 1234
     b. all events with the status 'failed' of the last 24 hours before 2026-06-01
     c. the number of events on 15 May 2026, written with  created_at::date = '2026-05-15'
3. Improve all three. You may create AT MOST TWO indexes, and you may rewrite c.
4. Measure again, and make a table: before, after, factor.
5. How large are your indexes? By how much do 10,000 new rows take longer to insert with them?
6. For query a, create an index with the columns the other way round. What does the plan say?
```

**Hints**

- A partial index is ideal for b.
- `pg_size_pretty(pg_relation_size('index_name'))`
- In psql, `\timing on` shows the time of every command.

**Expected result**

- Queries a and b take less than a millisecond afterwards, or a few of them the first time.

---

## Exercise 3: A budget that holds

**File:** [`ex3.py`](ex3.py) · **Sub-topics:** [5](../05_transactions_and_locks.md), [6](../06_postgres_from_python.md)

Build a token budget that can't be exceeded, even with 50 requests at the same moment.

**The full task**

```text
1. Table budgets(user_id, used, token_limit) with a CHECK.
2. spend_naive(pool, user_id, tokens) -> bool
     reads the value, checks it in Python and writes it back.
3. spend(pool, user_id, tokens) -> bool
     does it with a single UPDATE ... WHERE ... RETURNING.
4. Start 50 threads at the same time that each spend 30 tokens, with a limit of 1000.
     - Run it with spend_naive, without the CHECK. What's in the table, and how many threads were
       told "yes"?
     - Run it with spend.
5. Add reserve(...) and settle(...): before the call, the maximum is reserved, and afterwards the
   difference is given back.
6. Simulate a crash between reserve and settle. How do you find the reservation that was left
   behind? Describe or build a solution.
```

**Hints**

- `ThreadPoolExecutor(max_workers=50)` and a `ConnectionPool` with `max_size=20`.
- In `spend_naive`, a `time.sleep(0.01)` between reading and writing makes the problem visible.

**Expected result**

- With `spend`, exactly 33 threads succeed, and used is 990.
- With `spend_naive`, more threads get "yes" than the limit allows.

---

## Exercise 4: Search with permissions

**File:** [`ex4.py`](ex4.py) · **Sub-topics:** [7](../07_jsonb_and_pgvector.md), [6](../06_postgres_from_python.md)

Store chunks with embeddings and search only in what the user may see.

**The full task**

```text
You need PostgreSQL with the extension pgvector (for example the Docker image
pgvector/pgvector:pg17, or a free database at Neon or Supabase).

1. Table chunks: id, department, body, meta jsonb, embedding vector(256).
2. fake_embed(text) -> list[float]
     No model needed: a vector with 256 numbers in which every word raises one position
     (hash of the word modulo 256). Bring it to length 1. Use hashlib, not hash().
3. Insert at least 30 short passages from 3 departments.
4. search(conn, question, departments, limit=5, min_similarity=0.2) -> list[dict]
     - filters by the allowed departments IN SQL
     - returns body, department, similarity
     - returns nothing if everything is below the limit
5. Show that a user from 'it' never gets a passage from 'hr', whatever they ask.
6. Create an HNSW index and look with EXPLAIN at whether it's used. With 30 rows, it probably
   isn't. Why?
7. Add 20,000 generated rows and compare the hits with and without the index. Calculate the
   recall: how many of the exact top 5 does the index find?
```

**Hints**

- psycopg accepts the vector as text: `"[" + ",".join(map(str, v)) + "]"`, with `%s::vector` in the query. The package `pgvector` makes it more comfortable.
- `SET enable_indexscan = off;` switches off the index for the comparison.
- `hash()` gives different values in every run of Python.

**Expected result**

- The filter is in the SQL command, and not in Python after the search.

---

## Bonus: Text to SQL, but safe

**File:** [`bonus.py`](bonus.py) · **Sub-topics:** [6](../06_postgres_from_python.md), [5](../05_transactions_and_locks.md)

Run queries that a model has written, without being able to do any damage.

**The full task**

```text
Use the tables from Topic 1 (setup.sql).

1. Create the schema reporting with two views: costs_per_day and calls_per_department. No names of
   users in them!
2. Create the user assistant, who may ONLY read these views: no other tables, no writing, a time
   limit of 3 seconds.
3. run_model_sql(sql) -> dict
     - connects as assistant
     - returns at most 100 rows, plus a flag that says whether there were more
     - turns every database error into a short, understandable message for the model
4. Test it with these "answers from a model":
     SELECT * FROM reporting.costs_per_day ORDER BY day DESC LIMIT 7
     SELECT * FROM users
     DROP TABLE users
     SELECT pg_sleep(60)
     SELECT 1; DELETE FROM users
     SELECT * FROM reporting.cost_per_day          (typing mistake)
5. Which of these cases would you NOT have caught with a check such as sql.startswith("SELECT")?

If you have access to a model, let it create the queries from questions: give it the
descriptions of the two views, and send errors back once so that it can correct them.
```

**Hints**

- `ALTER ROLE assistant SET statement_timeout = '3s';`
- Get 101 rows with `fetchmany(101)`. If there are 101, there's more.
- The rights of the database are your protection. Everything else is only for a better message.

**Expected result**

- Only the first query returns rows. All the others give a message, and the tables are unchanged.
