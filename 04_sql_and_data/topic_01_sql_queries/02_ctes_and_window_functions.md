# 2: CTEs and window functions

**[Topic 1: SQL for analysis](../README.md#topic-1-sql-for-analysis)** · **Sub-topic 2 of 9** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [1: Joins, grouping and subqueries](01_joins_and_grouping.md) · **Next:** [3: Tables, keys and constraints](../topic_02_postgres_for_applications/03_tables_keys_constraints.md)

---

## Overview

Two tools turn difficult questions into readable queries. A **CTE** gives a name to an intermediate result, so that you can work in steps. A **window function** calculates over several rows without combining them into one.

**After this sub-topic you can**

- divide a query into named steps
- explain how a window function differs from `GROUP BY`
- number rows, rank them and find the newest row per group
- calculate running totals and gaps between rows
- go through a tree with a recursive query

**Why an AI Engineer needs it:** "the last message of every conversation", "the best three passages per document" and "the cost so far today" are questions that every AI application asks its database. They're also favourites in SQL interviews.

The examples use the tables from [1: Joins, grouping and subqueries](01_joins_and_grouping.md).

## 1. CTEs: a query in steps

Which share of the cost does each user cause? You need the cost per user first, then the total, and then both together. With `WITH`, you write it exactly like that:

```sql
WITH per_user AS (
    SELECT c.user_id, sum(l.cost_usd) AS cost
    FROM conversations c
    JOIN llm_calls l ON l.conversation_id = c.id
    GROUP BY c.user_id
),
total AS (
    SELECT sum(cost) AS cost FROM per_user
)
SELECT u.name, p.cost, round(100 * p.cost / t.cost, 1) AS percent
FROM per_user p
JOIN users u ON u.id = p.user_id
CROSS JOIN total t
ORDER BY p.cost DESC;
```

```text
 name |  cost   | percent
------+---------+---------
 Asha | 0.02330 |    56.8
 Ben  | 0.01700 |    41.5
 Chen | 0.00070 |     1.7
```

`per_user` and `total` exist only for this one query. They're like variables in Python: you calculate something, give it a name, and continue with it.

This has a practical advantage when you search for mistakes. If the result is wrong, replace the last part with `SELECT * FROM per_user` and look at the intermediate result. In a nested subquery, you can't do that.

`per_user` also solves the problem of duplicated rows. It has exactly one row per user, so the join with `users` can't multiply anything.

```mermaid
flowchart LR
    T["table of calls"] --> A["per_user<br/>cost of each user"]
    A --> B["total<br/>sum of all"]
    A --> C["result<br/>share = per_user / total"]
    B --> C
```

**How to read this diagram**

You want to know what share of the total cost each user has. Each box is a small intermediate result with a name.

1. **The table of calls** has one row for each call to a model.
2. **`per_user`** adds up the cost for each user. Now there's one row per user.
3. **`total`** adds up `per_user`. That's one single number.
4. **`result`** needs both: the cost of the user divided by the total. That's why two arrows lead into it.

In SQL, each box is a part after `WITH`, and you write them in the same order as in the picture. You can test each step on its own by writing `SELECT * FROM per_user` at the end. In a nested query without names, you'd have to read it from the inside outwards, and testing a single step would be a nuisance.

## 2. Window functions: keep the rows

`GROUP BY` turns many rows into one. Often you want to keep the rows **and** see a value for the group next to them. `OVER` does that:

```sql
SELECT id, conversation_id AS conv, model, cost_usd,
       sum(cost_usd) OVER (PARTITION BY conversation_id) AS conv_cost
FROM llm_calls
ORDER BY id;
```

```text
 id  | conv | model | cost_usd | conv_cost
-----+------+-------+----------+-----------
 100 |   10 | large |  0.01050 |   0.02225
 101 |   10 | large |  0.01175 |   0.02225
 102 |   11 | small |  0.00105 |   0.00105
 103 |   12 | small |  0.00100 |   0.01700
 104 |   12 | large |  0.01600 |   0.01700
 105 |   13 | small |  0.00070 |   0.00070
```

All six rows are still there. For each row, the database looks at a **window** of other rows, here all with the same `conversation_id`, and calculates the sum over them.

```mermaid
flowchart LR
    subgraph G["GROUP BY"]
        A1["2 rows"] --> B1["1 row with the sum"]
    end
    subgraph W["OVER (PARTITION BY ...)"]
        A2["2 rows"] --> B2["2 rows, each with the sum"]
    end
```

**How to read this diagram**

Both boxes begin with the same two rows. Compare how many come out.

1. **`GROUP BY`:** the two rows become **one** row with the sum. The single rows are gone.
2. **`OVER (PARTITION BY ...)`:** both rows are kept, and the sum is written next to each of them as an additional column.

When do you need the second one? Whenever you want to compare a single row with its group. For example: which calls cost more than twice as much as the average of this user? For that, you need the single call **and** the average in the same row. With `GROUP BY` alone, the single call would no longer be there.

Inside `OVER`, there are two parts:

- `PARTITION BY`: which rows belong together? Without it, all rows form one window.
- `ORDER BY`: in which order? It's needed as soon as the position matters.

If you know Pandas: `PARTITION BY` corresponds to `groupby(...).transform("sum")`.

## 3. Numbering and ranking

The slowest calls per model:

```sql
SELECT model, id, duration_ms,
       row_number() OVER (PARTITION BY model ORDER BY duration_ms DESC) AS position
FROM llm_calls
ORDER BY model, position;
```

```text
 model | id  | duration_ms | position
-------+-----+-------------+----------
 large | 104 |        3900 |        1
 large | 100 |        2400 |        2
 large | 101 |        2100 |        3
 small | 102 |         700 |        1
 small | 103 |         650 |        2
 small | 105 |         500 |        3
```

There are three functions for this. They differ only when values are equal. For the values 90, 80, 80, 70 they give:

| Function | Result | Meaning |
|---|---|---|
| `row_number()` | 1, 2, 3, 4 | Every row has its own number |
| `rank()` | 1, 2, 2, 4 | Same value, same place, then a gap |
| `dense_rank()` | 1, 2, 2, 3 | Same value, same place, no gap |

If somebody asks for "the second highest value", `dense_rank` is usually meant. With `row_number`, equal values would count as different places, and which of them comes first would be a matter of chance.

## 4. The newest row per group

This is the most useful pattern in this whole sub-topic. You want the last call of every conversation:

```sql
WITH numbered AS (
    SELECT *,
           row_number() OVER (
               PARTITION BY conversation_id
               ORDER BY called_at DESC, id DESC
           ) AS position
    FROM llm_calls
)
SELECT conversation_id, id, model
FROM numbered
WHERE position = 1
ORDER BY conversation_id;
```

```text
 conversation_id | id  | model
-----------------+-----+-------
              10 | 101 | large
              11 | 102 | small
              12 | 104 | large
              13 | 105 | small
```

You have to go through a CTE, because window functions are only calculated after `WHERE`. So you can't write `WHERE row_number() OVER (...) = 1`.

The second value in `ORDER BY`, the `id`, looks unnecessary, but it isn't. If two calls have the same time, the result would otherwise be different from run to run.

With `position <= 3`, you get the last three. This is how you load the last messages of a chat for the prompt, or the best three passages per document, so that one long document doesn't push out all the others.

PostgreSQL has a short form for exactly one row per group:

```sql
SELECT DISTINCT ON (conversation_id) conversation_id, id, model
FROM llm_calls
ORDER BY conversation_id, called_at DESC, id DESC;
```

```text
partition by conversation, newest first        keep n = 1

conversation 1   10:05   n = 1                 conversation 1   10:05
conversation 1   10:02   n = 2
conversation 2   11:30   n = 1                 conversation 2   11:30
conversation 2   11:10   n = 2
conversation 2   11:00   n = 3
```

**How to read this diagram**

You want the newest message of each conversation. On the left is the intermediate step, and on the right the result.

1. **Divide by conversation:** conversation 1 has two rows, and conversation 2 has three.
2. **Sort inside each group,** newest first. In conversation 2, 11:30 is at the top.
3. **Number them:** `row_number()` gives each row an `n`. In every group, it starts again at 1.
4. **Keep only `n = 1`.** That's the newest row of each group.

The filter has to stand in an outer query or after a CTE, because `n` doesn't exist yet when `WHERE` runs. That's the point at which most people get stuck.

If you change it to `n <= 3`, you get the three newest of each conversation. This question comes up in nearly every SQL interview, often as "the latest order of every customer".

## 5. Running totals, and looking at the previous row

With `ORDER BY` in the window, `sum` becomes a running total, from the first row to the current one. `lag` gets a value from the row before:

```sql
SELECT id, called_at::time(0) AS time, cost_usd,
       sum(cost_usd) OVER (ORDER BY called_at, id)              AS so_far,
       called_at - lag(called_at) OVER (ORDER BY called_at, id) AS gap
FROM llm_calls
WHERE called_at < '2026-05-05'
ORDER BY called_at, id;
```

```text
 id  |   time   | cost_usd | so_far  |   gap
-----+----------+----------+---------+----------
 100 | 09:00:00 |  0.01050 | 0.01050 |
 101 | 09:02:00 |  0.01175 | 0.02225 | 00:02:00
 103 | 09:30:00 |  0.00100 | 0.02325 | 00:28:00
 104 | 09:34:00 |  0.01600 | 0.03925 | 00:04:00
 102 | 11:00:00 |  0.00105 | 0.04030 | 01:26:00
```

`so_far` answers the question "when did we go over today's budget?". `gap` is the first step towards dividing a stream of events into sessions: if the gap is more than 30 minutes, a new session begins. `lead` is the counterpart and looks at the next row.

A **moving average** smooths out fluctuations. For this, you say how far the window reaches:

```sql
WITH per_day AS (
    SELECT called_at::date AS day, sum(cost_usd) AS cost
    FROM llm_calls
    GROUP BY called_at::date
)
SELECT day, cost,
       round(avg(cost) OVER (ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 5) AS moving_average
FROM per_day
ORDER BY day;
```

```text
    day     |  cost   | moving_average
------------+---------+----------------
 2026-05-04 | 0.04030 |        0.04030
 2026-05-05 | 0.00070 |        0.02050
```

`6 PRECEDING AND CURRENT ROW` means the six rows before and the current one, so seven in total. There are only two days in our data, so the second value is the average of these two.

This takes seven rows, not seven days. If a day without use is missing in the table, the window reaches too far back. So create the days first, as in the next section.

## 6. Days without data

A chart of the cost per day should also contain days on which nobody asked anything. These don't exist in the table. `generate_series` creates them:

```sql
SELECT d::date AS day, coalesce(sum(l.cost_usd), 0) AS cost
FROM generate_series('2026-05-03'::date, '2026-05-06', '1 day') AS d
LEFT JOIN llm_calls l ON l.called_at::date = d::date
GROUP BY d
ORDER BY d;
```

```text
    day     |  cost
------------+---------
 2026-05-03 |       0
 2026-05-04 | 0.04030
 2026-05-05 | 0.00070
 2026-05-06 |       0
```

## 7. Percentiles

Averages hide the slow cases ([Metrics and the statistics you need](../../08_evals_and_observability/topic_01_measuring_quality/03_metrics_and_statistics.md)). PostgreSQL calculates percentiles directly:

```sql
SELECT model,
       percentile_cont(0.5)  WITHIN GROUP (ORDER BY duration_ms) AS p50,
       percentile_cont(0.95) WITHIN GROUP (ORDER BY duration_ms) AS p95
FROM llm_calls
GROUP BY model;
```

```text
 model | p50  | p95
-------+------+------
 large | 2400 | 3750
 small |  650 |  695
```

Read `p95` as: 95 percent of the calls were at most this slow.

## 8. Recursive queries: trees

Documents are often in folders, and folders in folders. In a table, this looks like this: each folder has the number of the folder above it in the column `parent_id`, and the topmost one has nothing there.

```sql
CREATE TABLE folders (id int PRIMARY KEY, parent_id int, name text);
INSERT INTO folders VALUES (1, NULL, 'company'), (2, 1, 'hr'), (3, 2, 'policies'), (4, 1, 'it');
```

How deep it goes isn't known in advance. A recursive CTE follows such a chain, step by step:

```sql
WITH RECURSIVE tree AS (
    SELECT id, name AS path, 1 AS depth           -- start: the topmost folder
    FROM folders
    WHERE parent_id IS NULL

    UNION ALL

    SELECT f.id, t.path || '/' || f.name, t.depth + 1    -- step: the children of what we have
    FROM folders f
    JOIN tree t ON f.parent_id = t.id
)
SELECT * FROM tree ORDER BY path;
```

```text
 id |        path         | depth
----+---------------------+-------
  1 | company             |     1
  2 | company/hr          |     2
  3 | company/hr/policies |     3
  4 | company/it          |     2
```

The first part delivers the starting rows. The second part runs again and again, each time with the rows from the last round, until nothing new is added. You need this, for example, when a right to a folder should also apply to everything below it. If the data can contain a circle, add `WHERE t.depth < 20`, so that the query ends in any case.

## How an AI Engineer uses this

A chat application has to send the conversation so far to the model, but only as much as fits into the budget of 3,000 tokens. The newest messages are the most important ones. Here's a small conversation to try it with. The numbers of tokens are made up, so that a few messages are enough:

```sql
CREATE TABLE messages (id int PRIMARY KEY, conversation_id int, role text, content text, tokens int);
INSERT INTO messages VALUES
    (1, 42, 'user',      'How many days of leave do I get?',  900),
    (2, 42, 'assistant', 'You get 24 days.',                 1100),
    (3, 42, 'user',      'Can I carry some over?',           1200),
    (4, 42, 'assistant', 'Yes, up to five.',                  800),
    (5, 42, 'user',      'Until when?',                       700);
```

And this is the query:

```sql
WITH newest_first AS (
    SELECT id, role, content, tokens,
           sum(tokens) OVER (ORDER BY id DESC) AS tokens_so_far
    FROM messages
    WHERE conversation_id = 42
)
SELECT role, content
FROM newest_first
WHERE tokens_so_far <= 3000
ORDER BY id;
```

```text
   role    |        content
-----------+------------------------
 user      | Can I carry some over?
 assistant | Yes, up to five.
 user      | Until when?
```

The running total goes backwards, from the newest message to the oldest. As soon as it's over 3,000, the remaining ones are left out. At the end, `ORDER BY id` puts them back into the right order for the prompt. In Python, you'd have to load the whole conversation to do this. In the database, only the rows that are needed travel over the network.

## Common mistakes

- Using a window function in `WHERE`. It has to be calculated in a CTE first.
- `ORDER BY` without a second, unique value. With equal times, the result is random.
- Confusing `rank` and `row_number` when values can be equal.
- Thinking that `ROWS BETWEEN 6 PRECEDING` means seven days. It means seven rows.
- Dividing a simple query into ten CTEs. They should make it easier to read, not longer.

## Interview questions with answers

**Question 1: Find the newest entry per customer. How do you do it?**

**Answer:** I number the rows per customer with `row_number()`, ordered by time from new to old, and keep only the number 1. In PostgreSQL, `DISTINCT ON` is a short form. If the table is large, I add an index on customer and time, so that the database doesn't have to sort everything.

**Why it matters:** This pattern appears in nearly every SQL interview. The usual attempt with `GROUP BY customer` and `max(time)` gives the time, but not the other columns of the row.

**Real example:** The last status of every document in an import: waiting, running, finished or failed.

**Follow-up:** What happens with two entries at exactly the same time? **Answer:** With `row_number`, exactly one stays, but which one is random unless the order is unique. So I add the ID as a second value.

---

**Question 2: What's the difference between `GROUP BY` and a window function?**

**Answer:** `GROUP BY` combines the rows of a group into one. A window function keeps every row and writes the result next to it. If I want to compare each call with the average of its model, I need the window, because I need both the single value and the group value.

**Why it matters:** Whoever knows only `GROUP BY` has to join the grouped result back to the table, which is longer and slower.

**Real example:** "Which calls took more than twice as long as the average of their model?"

**Follow-up:** Can both be used in one query? **Answer:** Yes. The window function is then calculated over the grouped rows, for example `rank() OVER (ORDER BY sum(cost) DESC)`.

### More questions, short answers

1. **What's a CTE?** An intermediate result with a name, valid for one query.
2. **What does `lag` do?** It gets a value from the previous row in the window.
3. **`rank` or `dense_rank` for the second highest value?** `dense_rank`, because it leaves no gap when values are equal.
4. **What do you use `generate_series` for?** For days or numbers that don't exist in the data.

## Quick revision

| Question | Pattern |
|---|---|
| Steps with names | `WITH name AS (...)` |
| Group value next to every row | `sum(x) OVER (PARTITION BY g)` |
| Newest per group | `row_number() OVER (PARTITION BY g ORDER BY t DESC, id DESC)`, then `= 1` |
| Running total | `sum(x) OVER (ORDER BY t, id)` |
| Difference from the previous row | `x - lag(x) OVER (ORDER BY t)` |
| Percentile | `percentile_cont(0.95) WITHIN GROUP (ORDER BY x)` |
| Tree | `WITH RECURSIVE` |

## Quick self-check

1. Why can't you write `WHERE rank() OVER (...) <= 3`?
2. Values 10, 10, 9. What do `rank` and `dense_rank` give for the 9?
3. You want each call as a percentage of the total cost of its conversation. Which tool do you use?

<details>
<summary>Answers</summary>

1. Window functions are calculated after `WHERE`. The result has to come from a CTE or a subquery first.
2. `rank` gives 3, and `dense_rank` gives 2.
3. A window function: `cost_usd / sum(cost_usd) OVER (PARTITION BY conversation_id)`.

</details>

## Resources

- [PostgreSQL: window functions](https://www.postgresql.org/docs/current/tutorial-window.html): short tutorial
- [PostgreSQL: WITH queries](https://www.postgresql.org/docs/current/queries-with.html): CTEs, also recursive ones
- [PostgreSQL Exercises: aggregates](https://pgexercises.com/questions/aggregates/): tasks with window functions

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of SQL for analysis.

**Previous:** [1: Joins, grouping and subqueries](01_joins_and_grouping.md) · **Next:** [3: Tables, keys and constraints](../topic_02_postgres_for_applications/03_tables_keys_constraints.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2004_sql_and_data/topic_01_sql_queries/02_ctes_and_window_functions.md)*
