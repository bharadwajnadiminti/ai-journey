# 4: Indexes and query plans

**[Topic 2: PostgreSQL for applications](../README.md#topic-2-postgresql-for-applications)** · **Sub-topic 4 of 9** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [3: Tables, keys and constraints](03_tables_keys_constraints.md) · **Next:** [5: Transactions and locks](05_transactions_and_locks.md)

---

## Overview

An index lets the database find rows without reading the whole table. With the right one, a query that took a second takes less than a millisecond. In this sub-topic, you'll learn how that works, and how to see what the database is really doing.

**After this sub-topic you can**

- explain what a B-tree index is
- read the output of `EXPLAIN ANALYZE`
- choose the order of the columns in an index
- say why an index isn't used
- find the slow queries of an application

**Why an AI Engineer needs it:** before every answer, your application loads the conversation so far, checks the permissions and searches for passages. If each of these steps takes 300 milliseconds longer than necessary, the user waits a second before the model has even started.

## 1. The problem: reading everything

Imagine a table with a million messages. You need the 20 newest of user 4711. Without an index, the database has to look at every single row. This is called a **sequential scan**.

So that you can try everything in this sub-topic yourself, create such a table in a new, empty database:

```sql
CREATE DATABASE speed;
\c speed

CREATE TABLE messages (
    id              bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    conversation_id uuid NOT NULL,
    user_id         int NOT NULL,
    role            text NOT NULL,
    content         text NOT NULL,
    status          text NOT NULL,
    created_at      timestamptz NOT NULL
);

INSERT INTO messages (conversation_id, user_id, role, content, status, created_at)
SELECT gen_random_uuid(),
       1 + floor(random() * 30000),
       CASE WHEN n % 2 = 0 THEN 'assistant' ELSE 'user' END,
       'message number ' || n,
       CASE WHEN random() < 0.01 THEN 'failed' ELSE 'ok' END,
       '2026-01-01'::timestamptz + random() * interval '180 days'
FROM generate_series(1, 1000000) AS n;

VACUUM ANALYZE messages;
```

`generate_series` produces the numbers from 1 to a million, and for each number, the `SELECT` makes up a row with random values: one of 30,000 users, and a point in time in the first half of the year. One message in a hundred has failed. `VACUUM ANALYZE` tidies up the table and counts what's in it, so that the database can plan well. Because of the random values, your numbers will be a little different from the ones here.

`EXPLAIN ANALYZE` runs a query and shows what happened:

```sql
EXPLAIN ANALYZE
SELECT * FROM messages
WHERE user_id = 4711
ORDER BY created_at DESC
LIMIT 20;
```

```text
Limit  (actual time=22.248..25.735 rows=20 loops=1)
  ->  Gather Merge  (actual time=22.247..25.731 rows=20 loops=1)
        Workers Launched: 2
        ->  Sort  (actual time=19.442..19.444 rows=11 loops=3)
              Sort Key: created_at DESC
              ->  Parallel Seq Scan on messages  (actual time=0.717..19.375 rows=12 loops=3)
                    Filter: (user_id = 4711)
                    Rows Removed by Filter: 333321
Execution Time: 25.755 ms
```

Read it from the inside to the outside, so from the bottom to the top:

1. `Seq Scan`: the table is read completely, by three processes at the same time.
2. `Rows Removed by Filter: 333321`: each of the three threw away a third of a million rows, in order to find 12.
3. `Sort`: what was found is sorted by time.
4. `Limit`: the first 20 are returned.

25 milliseconds don't sound bad. But three processor cores were busy with it, and the time grows with the table. With 100 users at the same time, they're all waiting for each other.

## 2. The solution: an index

```sql
CREATE INDEX messages_user_time ON messages (user_id, created_at DESC);
```

The same query again:

```text
Limit  (actual time=0.037..0.062 rows=20 loops=1)
  ->  Index Scan using messages_user_time on messages  (actual time=0.036..0.059 rows=20 loops=1)
        Index Cond: (user_id = 4711)
Execution Time: 0.077 ms
```

From 25 milliseconds to 0.08. The sorting has disappeared as well, because the index already contains the rows in the right order.

An index is a second, sorted structure next to the table. The standard type is the **B-tree**:

```mermaid
flowchart TD
    R["1 ... 10,000 ... 20,000"] --> A["1 ... 2,500 ... 5,000"]
    R --> B["10,001 ... 12,500 ..."]
    A --> L1["... 4709 | 4710"]
    A --> L2["4711 | 4711 | 4712 ..."]
    L2 --> T["Row in the table"]
```

**How to read this diagram**

You're looking for all messages of user 4711. At the top is the start of the index, and at the bottom are the rows of the table.

1. **At the top are only a few numbers** as signposts: 1, 10,000, 20,000. 4711 lies between 1 and 10,000, so you go to the left.
2. **One level lower,** it gets more precise: 4711 lies between 2,500 and 5,000. Again, you take the branch that fits.
3. **At the bottom are all the values in order.** There are the entries for 4711, directly next to each other.
4. **Each entry points to its row in the table.** From there, the database gets the rest of the data.

At every level, most of the data is ruled out without looking at it. With a million rows, three or four steps are enough, because every node has hundreds of branches in reality.

That's binary search with many more than two directions ([Binary search](../../17_dsa/topic_02_pointers_windows_stacks/06_binary_search.md)).

## 3. The order of the columns

An index on `(user_id, created_at)` is sorted like a list of contacts by surname and then by first name. Everyone with the same surname is next to each other. If you only know the first name, the order doesn't help you.

| Query | Does the index `(user_id, created_at)` help? |
|---|---|
| `WHERE user_id = 7` | Yes |
| `WHERE user_id = 7 AND created_at > ...` | Yes, very well |
| `WHERE user_id = 7 ORDER BY created_at` | Yes, also for sorting |
| `WHERE created_at > ...` | Hardly, because the first column is missing |

The rule of thumb: **first the columns that are compared with `=`, then the one with a range or the sorting.**

In our test, the query with only `created_at` read the whole table in spite of the index, and took 38 milliseconds. PostgreSQL 18 and newer can sometimes skip over the first column if it has only a few different values. Don't rely on it.

```text
index on (user_id, created_at)

user_id   created_at
1         02 May
1         05 May
2         01 May      <- WHERE user_id = 2                      one block, found at once
2         03 May      <- WHERE user_id = 2 AND created_at > ... one part of the block
2         06 May
3         01 May      <- WHERE created_at = 01 May              spread over the whole index: no help
```

**How to read this diagram**

This is what an index on two columns looks like. It's sorted by `user_id`, and only within the same user by `created_at`. It works like a phone book: first by surname, then by first name.

1. **`WHERE user_id = 2`:** the three rows of user 2 are next to each other. They're found at once.
2. **`WHERE user_id = 2 AND created_at > ...`:** within this block, the dates are sorted as well. So the database can also take only a part of the block.
3. **`WHERE created_at = 01 May`:** the matching rows are spread over the whole index. In the phone book, that would be a search for a first name only. The sorting doesn't help.

**Remember:** put the column that you always filter by with `=` first, and the one for a range or for sorting second. The order isn't a matter of taste.

## 4. Why an index isn't used

**A calculation on the column.** Create an index on the time. It contains `created_at` and not `created_at::date`:

```sql
CREATE INDEX messages_time ON messages (created_at);

SELECT count(*) FROM messages WHERE created_at::date = '2026-04-26';        -- Seq Scan

SELECT count(*) FROM messages
WHERE created_at >= '2026-04-26' AND created_at < '2026-04-27';             -- Index Only Scan
```

Both return the same rows. The second leaves the column alone and calculates on the other side. The same is true of `lower(email) = '...'`. For this, you can create an index on the expression: `CREATE INDEX ON users (lower(email))`.

**Too many hits.** If a condition fits 60 percent of the rows, reading everything is faster than jumping back and forth between the index and the table. The database estimates this and decides by itself. A `Seq Scan` isn't always a mistake.

**The beginning is missing.** `LIKE 'inv%'` can use an index (depending on the language settings, only with `text_pattern_ops`), but `LIKE '%inv%'` can't. For searching inside texts, there are other kinds of indexes:

| Kind | For |
|---|---|
| B-tree | `=`, `<`, `>`, `BETWEEN`, sorting. The default |
| GIN | Full text search, `jsonb`, arrays, similar spelling with `pg_trgm` |
| HNSW | Similar vectors ([7: JSONB and pgvector](07_jsonb_and_pgvector.md)) |
| BRIN | Very large tables sorted by time; tiny, but less precise |

**Old statistics.** The database estimates with the help of statistics about the content. After a big import, they no longer fit. `ANALYZE messages;` renews them. Normally, this happens automatically after a while.

## 5. What an index costs

An index is no free gift:

- Every `INSERT` and `UPDATE` also has to update the indexes. A table with ten indexes is noticeably slower when writing.
- It needs space. In our test with a million rows, the index over two columns took 30 MB.

If you only ever search for a small part, a **partial index** is enough:

```sql
CREATE INDEX messages_failed ON messages (created_at) WHERE status = 'failed';
```

One percent of the messages has failed, and the index has 240 kB instead of 21 MB. It's ideal for work queues: "give me the next job that's waiting".

On a table in use, create indexes with `CREATE INDEX CONCURRENTLY`. It takes longer, but others can keep writing in the meantime. Without this word, all writing to the table stands still until the index is ready.

## 6. Reading a plan

A few things to look at, in this order:

1. **Which step takes the most time?** `actual time=start..end` gives the time in milliseconds, including everything below. Multiply it by `loops`.
2. **Do the estimate and reality agree?** `rows=5` (estimated) and `rows=80000` (actual) means that the database chose the wrong plan because it was mistaken. `ANALYZE` often helps.
3. **How many rows are thrown away?** A large number at `Rows Removed by Filter` means that a better index would help.
4. **A `Nested Loop` with many `loops`?** With 5 rows, it's perfect. With 100,000, a `Hash Join` would be better.

`EXPLAIN` alone shows only the plan. `EXPLAIN ANALYZE` really **runs** the query. For an `UPDATE` or `DELETE`, put it into a transaction and take it back:

```sql
BEGIN;
EXPLAIN ANALYZE DELETE FROM messages WHERE created_at < '2026-01-15';
ROLLBACK;
```

`EXPLAIN (ANALYZE, BUFFERS)` also shows how many pages came from memory (`hit`) and from the disk (`read`).

## 7. Finding the slow queries

Don't guess. The extension `pg_stat_statements` counts for every query how often it runs and how long it takes. At many cloud providers, it's already switched on. On your own computer, you switch it on once: run `ALTER SYSTEM SET shared_preload_libraries = 'pg_stat_statements';`, restart PostgreSQL, and then run `CREATE EXTENSION pg_stat_statements;`. After that, you can ask it:

```sql
SELECT calls,
       round(mean_exec_time::numeric, 1)  AS avg_ms,
       round(total_exec_time::numeric)    AS total_ms,
       left(query, 60)                    AS query
FROM pg_stat_statements
ORDER BY total_exec_time DESC
LIMIT 5;
```

Sort by the **total time**. A query that takes 4 milliseconds and runs two million times a day puts more load on the database than a report that takes 10 seconds once a night.

A special case of this is the **N+1 problem**. The application loads 50 conversations, and then runs another query for each one to get its last message. These are 51 queries, each of them fast, and together they're slow. The solution is one query with a join, or with the pattern from [the newest row per group](../topic_01_sql_queries/02_ctes_and_window_functions.md#4-the-newest-row-per-group).

## How an AI Engineer uses this

"Since last week, it takes two seconds until the answer begins." The trace shows that the model starts quickly. The time is lost before that, when the history is loaded:

```sql
EXPLAIN ANALYZE
SELECT role, content FROM messages
WHERE conversation_id = '0197f3c2-9a41-7c3e-8d2f-1b6c5e4a3f20'
ORDER BY id;
```

The plan shows a `Seq Scan` on `messages` with 12 million removed rows. The table has a foreign key on `conversations`, and the team believed that this included an index. It doesn't. One line solves the problem:

```sql
CREATE INDEX CONCURRENTLY messages_by_conversation ON messages (conversation_id, id);
```

After that, it takes 0.1 milliseconds. Nobody had to touch the model, the prompt or the server. At the beginning, with 1,000 messages, the problem existed too, but it wasn't noticeable. That's typical, and it's why you should test with realistic amounts of data.

## Common mistakes

- An index on every single column, just in case. This slows down writing, and most of them are never used.
- Forgetting the index on foreign keys.
- Putting the columns in the wrong order.
- Calculating with the column in `WHERE`.
- Testing with 100 rows. Then the database always reads everything, because that's fastest.
- `CREATE INDEX` without `CONCURRENTLY` during the day, on a large table in production.

## Interview questions with answers

**Question 1: A query is slow. How do you proceed?**

**Answer:** I run `EXPLAIN ANALYZE` and look for the step that takes the most time. If a lot of rows are read and thrown away, an index is probably missing, or it can't be used because there's a calculation on the column. If the estimate is far from reality, I renew the statistics. Then I check whether the query needs to load that much at all. After every change, I measure again.

**Why it matters:** A good answer begins with measuring. "I'd add an index" without looking at the plan is guessing.

**Real example:** A dashboard loaded all calls of the year in order to show the last seven days. The filter was applied in Python. The index was fine, the query was wrong.

**Follow-up:** The index is there, and the database still reads the whole table. Why? **Answer:** The condition may fit too many rows, there may be a function on the column, the types may differ, the first column of the index may be missing in the condition, or the statistics may be out of date.

---

**Question 2: You have an index on `(tenant_id, created_at)`. Which queries does it help?**

**Answer:** Those with a condition on `tenant_id`, alone or together with a period or sorting by `created_at`. For a condition only on `created_at`, it hardly helps, because the entries are sorted by tenant first.

**Why it matters:** In applications with several customers, almost every query contains the tenant. If it's the first column, all of them benefit.

**Real example:** `WHERE tenant_id = 7 ORDER BY created_at DESC LIMIT 50` for the start page can be answered completely from the index, without sorting.

**Follow-up:** Do you then still need an index on `tenant_id` alone? **Answer:** Usually not. The index with two columns covers this as well.

### More questions, short answers

1. **What's a B-tree?** A flat, sorted tree with many branches per node, in which a value is found in a few steps.
2. **What does an index cost?** Space, and time for every write.
3. **What's a partial index?** One that only contains rows that meet a condition.
4. **What's the N+1 problem?** One query for a list, and then one more for every element.

## Quick revision

| Situation | What to do |
|---|---|
| Slow query | `EXPLAIN ANALYZE`, find the slowest step |
| Many rows removed | Index on the columns in `WHERE` |
| `=` and a range | Index: first the `=` columns, then the range |
| Function on the column | Rewrite the condition, or an index on the expression |
| Only a small part is of interest | Partial index |
| Foreign key | Create the index yourself |
| Which queries put load on the database? | `pg_stat_statements`, by total time |

## Quick self-check

1. Which index do you create for `WHERE status = 'waiting' ORDER BY created_at LIMIT 10`, if only 0.1 percent of the rows are waiting?
2. Why does `WHERE created_at::date = '2026-05-04'` not use the index on `created_at`? How do you write it better?
3. The plan shows a `Seq Scan` on a table with 40 rows. Is an index missing?

<details>
<summary>Answers</summary>

1. A partial one: `CREATE INDEX ON jobs (created_at) WHERE status = 'waiting'`.
2. The index contains the times and not the dates calculated from them. Better: `created_at >= '2026-05-04' AND created_at < '2026-05-05'`.
3. No. For 40 rows, reading everything is the fastest way.

</details>

## Resources

- [Use The Index, Luke](https://use-the-index-luke.com/): the best introduction to indexes for developers
- [PostgreSQL: using EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html): how to read plans
- [explain.dalibo.com](https://explain.dalibo.com/): shows a plan as a picture

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of PostgreSQL for applications.

**Previous:** [3: Tables, keys and constraints](03_tables_keys_constraints.md) · **Next:** [5: Transactions and locks](05_transactions_and_locks.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2004_sql_and_data/topic_02_postgres_for_applications/04_indexes_and_query_plans.md)*
