# 1: Joins, grouping and subqueries

**[Topic 1: SQL for analysis](../README.md#topic-1-sql-for-analysis)** · **Sub-topic 1 of 9** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [0: SQL from zero](00_sql_from_zero.md) · **Next:** [2: CTEs and window functions](02_ctes_and_window_functions.md)

---

## Overview

In a real application, the data is spread over several tables: the users in one, their conversations in another, and the calls to the model in a third one. This sub-topic is about putting them together again, with joins, grouping and subqueries. It expects that you can read a simple query with `SELECT`, `WHERE` and `GROUP BY`. If not, begin with [0: SQL from zero](00_sql_from_zero.md). The focus is on the places where a query runs without an error and still gives a wrong number.

**After this sub-topic you can**

- choose the right join, and predict how many rows come out
- recognise and avoid duplicated rows after a join
- filter before and after grouping
- handle `NULL` correctly
- find rows that have no counterpart

**Why an AI Engineer needs it:** what does each customer cost us? Which users have stopped asking? Which answers were rated badly? All of this is in the database of the application. If you calculate the cost per customer wrongly, somebody will set a price based on it.

## 1. The example

We use three tables of a support assistant throughout this subject. Create them in your practice database `bot` and run every query yourself:

```sql
CREATE TABLE users (id int PRIMARY KEY, name text, department text);
CREATE TABLE conversations (id int PRIMARY KEY, user_id int, started_at timestamptz);
CREATE TABLE llm_calls (
    id int PRIMARY KEY, conversation_id int, model text,
    input_tokens int, output_tokens int, cost_usd numeric(10,5),
    duration_ms int, called_at timestamptz
);

INSERT INTO users VALUES (1,'Asha','Support'), (2,'Ben','Support'), (3,'Chen','HR'), (4,'Dana',NULL);
INSERT INTO conversations VALUES
    (10,1,'2026-05-04 09:00+00'), (11,1,'2026-05-04 11:00+00'),
    (12,2,'2026-05-04 09:30+00'), (13,3,'2026-05-05 08:00+00');
INSERT INTO llm_calls VALUES
    (100,10,'large',1200,300,0.01050,2400,'2026-05-04 09:00+00'),
    (101,10,'large',1600,250,0.01175,2100,'2026-05-04 09:02+00'),
    (102,11,'small', 900,200,0.00105, 700,'2026-05-04 11:00+00'),
    (103,12,'small',1100,150,0.00100, 650,'2026-05-04 09:30+00'),
    (104,12,'large',2000,400,0.01600,3900,'2026-05-04 09:34+00'),
    (105,13,'small', 800,100,0.00070, 500,'2026-05-05 08:00+00');
```

```mermaid
erDiagram
    users ||--o{ conversations : "has"
    conversations ||--o{ llm_calls : "contains"
```

**How to read this diagram**

Each box is a table. The signs at the ends of the lines show how many rows can belong together: `||` means exactly one, and the "crow's foot" means none or many.

1. **`users` to `conversations`:** one user has no, one or several conversations. Each conversation belongs to exactly one user.
2. **`conversations` to `llm_calls`:** one conversation contains no, one or several calls to a model. Each call belongs to exactly one conversation.

So if you want to know what Asha has cost, you have to go through both lines: from her to her conversations, and from there to the calls.

The words "none" and "many" are exactly where the two typical mistakes come from. Dana has never asked anything and has no department. This one row is responsible for half of the examples below. And because of "many", rows can be doubled in a join.

## 2. Joins

An **inner join** returns only rows that have a partner on both sides:

```sql
SELECT u.name, c.id AS conversation
FROM users u
JOIN conversations c ON c.user_id = u.id
ORDER BY u.name, c.id;
```

```text
 name | conversation
------+--------------
 Asha |           10
 Asha |           11
 Ben  |           12
 Chen |           13
```

Asha appears twice because she has two conversations. Dana is missing. With a **left join**, all rows of the left table stay, and `NULL` is filled in where there's no partner:

```sql
SELECT u.name, c.id AS conversation
FROM users u
LEFT JOIN conversations c ON c.user_id = u.id
ORDER BY u.name, c.id;
```

```text
 name | conversation
------+--------------
 Asha |           10
 Asha |           11
 Ben  |           12
 Chen |           13
 Dana |
```

| Join | What stays | Typical question |
|---|---|---|
| `JOIN` (inner) | Only pairs | What did active users cost? |
| `LEFT JOIN` | All from the left, with `NULL` where nothing fits | Which users exist, including inactive ones? |
| `RIGHT JOIN` | All from the right | Rare; swap the tables and use `LEFT JOIN` |
| `FULL JOIN` | All from both sides | What's missing in one of two systems? |
| `CROSS JOIN` | Every row with every row | Every model with every test question |

The last row is more useful than it looks. For an evaluation of 3 models with 200 questions, `CROSS JOIN` creates the 600 combinations that have to be run.

**Which rows stay?**

```text
users      conversations        INNER JOIN         LEFT JOIN

asha  ---- 2 conversations      2 rows             2 rows
ben   ---- 1                    1 row              1 row
chen  ---- 1                    1 row              1 row
dana       none                 missing            1 row, with NULL next to it
```

**How to read this diagram**

On the left are the four users with their conversations. On the right is how many rows each of the two joins gives you.

1. **Asha has two conversations,** so she appears twice in both. A join makes one row for each pair that fits.
2. **Ben and Chen** have one each, so one row.
3. **Dana has none.** This is where the two joins differ. With `INNER JOIN`, she's missing completely. With `LEFT JOIN`, she stays, with `NULL` in the columns of the conversation.

So the `INNER JOIN` has 4 rows, and the `LEFT JOIN` has 5.

Which one is right? Ask yourself: do I also want to see those who have nothing? If the question is "how many conversations does each user have?", Dana should appear with a 0. With an `INNER JOIN`, your boss would think that there are only three users.

## 3. The most expensive mistake: duplicated rows

How many conversations does each user have? For some other column, you also need the calls, so you join all three tables:

```sql
SELECT u.name,
       count(c.id)          AS wrong,
       count(DISTINCT c.id) AS right
FROM users u
JOIN conversations c ON c.user_id = u.id
JOIN llm_calls l     ON l.conversation_id = c.id
GROUP BY u.name
ORDER BY u.name;
```

```text
 name | wrong | right
------+-------+-------
 Asha |     3 |     2
 Ben  |     2 |     1
 Chen |     1 |     1
```

Every join to a table with several matching rows **multiplies** the rows. Conversation 10 has two calls, so it appears twice after the join, and `count(c.id)` counts it twice. With `sum`, the same thing makes amounts too high. Nobody gets an error message.

```mermaid
flowchart LR
    A["conversation 10"] --> B["call 100"]
    A --> C["call 101"]
    B --> D["row 1: conversation 10"]
    C --> E["row 2: conversation 10"]
```

**How to read this diagram**

Conversation 10 has two calls to a model, 100 and 101. Look at what the join makes of it.

1. **Before the join,** conversation 10 is one single row.
2. **It fits two calls.** So the join creates two rows.
3. **Now conversation 10 is there twice.** If you count the conversations with `count(*)`, you get 2 instead of 1. If you add up a number that belongs to the conversation, it's counted twice.

The query runs without an error, and the number looks believable. It's only too high. That's why this is the most expensive mistake: it ends up in a report, and nobody notices.

**A quick test:** compare `count(*)` before and after the join. If it's larger afterwards although you expected one row per conversation, you've found the problem.

Ask yourself before every join: **how many rows on the other side can belong to one row here?** If the answer is "several", you have three options: `count(DISTINCT ...)`, group in a separate step first and then join (see [2: CTEs and window functions](02_ctes_and_window_functions.md)), or use `EXISTS` if you only need to know whether something is there.

A quick check: count the rows before and after the join. If there are more and you didn't expect it, you've found the cause.

## 4. Grouping

```sql
SELECT model,
       count(*)                 AS calls,
       sum(cost_usd)            AS cost,
       round(avg(duration_ms))  AS avg_ms
FROM llm_calls
GROUP BY model
ORDER BY cost DESC;
```

```text
 model | calls |  cost   | avg_ms
-------+-------+---------+--------
 large |     3 | 0.03825 |   2800
 small |     3 | 0.00275 |    617
```

Half of the calls go to the small model, but it causes only 7 percent of the cost. A table like this is often the beginning of a decision about which questions the small model can answer.

`WHERE` filters rows **before** grouping, and `HAVING` filters groups **afterwards**:

```sql
SELECT u.name, sum(l.cost_usd) AS cost
FROM users u
JOIN conversations c ON c.user_id = u.id
JOIN llm_calls l     ON l.conversation_id = c.id
WHERE l.model = 'large'              -- before: only these calls are added up
GROUP BY u.name
HAVING sum(l.cost_usd) > 0.02        -- afterwards: only these sums are shown
ORDER BY cost DESC;
```

```text
 name |  cost
------+---------
 Asha | 0.02225
```

The database works through a query in a different order from the one you write it in. This order explains many error messages:

```text
FROM and JOIN  ->  WHERE  ->  GROUP BY  ->  HAVING  ->  SELECT  ->  ORDER BY  ->  LIMIT
```

**How to read this diagram**

This is the order in which the database works through your query. It isn't the order in which you write it. `SELECT` stands at the top in your query, but it only comes fifth here.

1. **`FROM` and `JOIN`:** get the rows.
2. **`WHERE`:** throw away single rows.
3. **`GROUP BY`:** form groups.
4. **`HAVING`:** throw away whole groups.
5. **`SELECT`:** calculate the columns and give them their names.
6. **`ORDER BY` and `LIMIT`:** sort and cut off.

If you get an error such as "column cost doesn't exist", although you've written `sum(...) AS cost`, look at this line. Everything to the left of `SELECT` doesn't know the name yet.

That's why you can't use a name from `SELECT` in `WHERE`: at that point, it doesn't exist yet.

With `FILTER`, you count several things in one go:

```sql
SELECT u.department,
       count(*) FILTER (WHERE l.model = 'large') AS large_calls,
       count(*) FILTER (WHERE l.model = 'small') AS small_calls,
       round(100.0 * count(*) FILTER (WHERE l.model = 'large') / count(*)) AS large_percent
FROM users u
JOIN conversations c ON c.user_id = u.id
JOIN llm_calls l     ON l.conversation_id = c.id
GROUP BY u.department
ORDER BY u.department;
```

```text
 department | large_calls | small_calls | large_percent
------------+-------------+-------------+---------------
 HR         |           0 |           1 |             0
 Support    |           3 |           2 |            60
```

Notice the `100.0`. In PostgreSQL, dividing two whole numbers gives a whole number: `3 / 5` is `0`. With `100.0`, the calculation uses decimals.

**In which order does the database work?** Not in the order in which you write it:

```mermaid
flowchart LR
    A["FROM, JOIN<br/>get the rows"] --> B["WHERE<br/>filter rows"] --> C["GROUP BY<br/>form groups"] --> D["HAVING<br/>filter groups"] --> E["SELECT<br/>calculate columns"] --> F["ORDER BY<br/>sort"] --> G["LIMIT<br/>cut off"]
```

**How to read this diagram**

This is the same order with a short description of each step. Follow a question through it: "Which users cost more than 1 dollar in March?"

1. **`FROM`, `JOIN`:** users, conversations and calls are put together.
2. **`WHERE`:** only the rows from March are kept.
3. **`GROUP BY`:** one group is formed for each user.
4. **`HAVING`:** groups with a sum of 1 dollar or less are thrown away.
5. **`SELECT`:** the name and the sum are calculated.
6. **`ORDER BY`:** the most expensive one first.
7. **`LIMIT`:** only the first ten.

This explains two things: `WHERE` can't use a `sum`, because the groups don't exist yet, and it doesn't know the new names from `SELECT` either. So "March" belongs in `WHERE`, and "more than 1 dollar" in `HAVING`.

## 5. NULL means "unknown"

`NULL` isn't zero and isn't an empty text. It means that we don't know the value. Every comparison with something unknown is unknown as well, and `WHERE` only lets through what's certainly true.

```sql
SELECT count(*) AS everyone, count(department) AS with_department FROM users;
```

```text
 everyone | with_department
----------+-----------------
        4 |               3
```

`count(*)` counts rows, and `count(column)` counts only rows in which this column has a value. `avg` also leaves out `NULL`. If a missing rating should count as 0, you have to say so: `avg(coalesce(rating, 0))`.

Who isn't in HR?

```sql
SELECT name FROM users WHERE department <> 'HR' ORDER BY name;                 -- Asha, Ben
SELECT name FROM users WHERE department IS DISTINCT FROM 'HR' ORDER BY name;   -- Asha, Ben, Dana
```

Dana is missing in the first query. The department is unknown, so the database can't say that it isn't HR. `IS DISTINCT FROM` treats `NULL` like a normal value.

## 6. Which rows have no counterpart?

Which users have never started a conversation? The most reliable way is `NOT EXISTS`:

```sql
SELECT name
FROM users u
WHERE NOT EXISTS (SELECT 1 FROM conversations c WHERE c.user_id = u.id);
```

```text
 name
------
 Dana
```

For each user, the database looks whether at least one conversation exists. It can stop at the first one it finds.

Avoid `NOT IN` with a subquery. If just one `user_id` in `conversations` is `NULL`, for example because of an anonymous visitor, `NOT IN` returns **no rows at all**. The reason is the same as in section 5: "is 4 not in (1, 2, unknown)?" can't be answered with certainty.

## 7. Subqueries

A subquery is a query inside a query. Which calls were more expensive than the average?

```sql
SELECT id, cost_usd
FROM llm_calls
WHERE cost_usd > (SELECT avg(cost_usd) FROM llm_calls)
ORDER BY id;
```

```text
 id  | cost_usd
-----+----------
 100 |  0.01050
 101 |  0.01175
 104 |  0.01600
```

As soon as there's a subquery inside a subquery, it becomes hard to read. Then use a CTE, which is the subject of [2: CTEs and window functions](02_ctes_and_window_functions.md).

## 8. A condition in the wrong place

You want all users, and next to them their conversations from before 5 May:

```sql
SELECT u.name, c.id
FROM users u
LEFT JOIN conversations c ON c.user_id = u.id
WHERE c.started_at < '2026-05-05'
ORDER BY 1, 2;
```

This returns only Asha (twice) and Ben. Chen and Dana are gone, although it's a `LEFT JOIN`. The join did keep them, with `NULL` in `started_at`. But then `WHERE` threw them out, because `NULL < '2026-05-05'` isn't true. The condition has to go into the join:

```sql
SELECT u.name, c.id
FROM users u
LEFT JOIN conversations c ON c.user_id = u.id
                         AND c.started_at < '2026-05-05'
ORDER BY 1, 2;
```

```text
 name | id
------+----
 Asha | 10
 Asha | 11
 Ben  | 12
 Chen |
 Dana |
```

Remember: a condition on the **right** table of a left join belongs in `ON`. If it's in `WHERE`, the left join becomes an inner join.

## How an AI Engineer uses this

Finance asks: "What does the assistant cost per department and month, and which departments don't use it at all?" The query needs nearly everything from this sub-topic:

```sql
SELECT coalesce(u.department, 'unknown')            AS department,
       date_trunc('month', l.called_at)::date       AS month,
       count(DISTINCT u.id) FILTER (WHERE l.id IS NOT NULL) AS active_users,
       coalesce(sum(l.cost_usd), 0)                 AS cost
FROM users u
LEFT JOIN conversations c ON c.user_id = u.id
LEFT JOIN llm_calls l     ON l.conversation_id = c.id
GROUP BY 1, 2
ORDER BY cost DESC;
```

```text
 department |   month    | active_users |  cost
------------+------------+--------------+---------
 Support    | 2026-05-01 |            2 | 0.04030
 HR         | 2026-05-01 |            1 | 0.00070
 unknown    |            |            0 |       0
```

- `LEFT JOIN`, so that departments without use appear as well.
- `count(DISTINCT u.id)`, because each user appears once per call.
- `coalesce`, so that nothing is empty in the report.

Before you send the number, check it against a simple one: `SELECT sum(cost_usd) FROM llm_calls`. Both have to give 0.04100. If they don't, a join has lost rows or multiplied them.

## Common mistakes

- `sum` and `count` after a join, without thinking about duplicated rows.
- A condition on the right table of a left join in `WHERE`.
- `= NULL` instead of `IS NULL`. The first is never true.
- `NOT IN` with a subquery that can contain `NULL`.
- Dividing whole numbers and being surprised by 0.
- `SELECT *` in the code of an application. If somebody adds a column with 5 MB of text, every request becomes slow.

## Interview questions with answers

**Question 1: What's the difference between `WHERE` and `HAVING`?**

**Answer:** `WHERE` filters single rows before grouping, and `HAVING` filters whole groups afterwards. A condition on a normal column belongs in `WHERE`, because then fewer rows have to be grouped. A condition on a sum or a count is only possible in `HAVING`, because this value doesn't exist earlier.

**Why it matters:** The question tests whether you know the order in which a query is worked through.

**Real example:** "Customers that spent more than 100 dollars on the large model": the model goes in `WHERE`, and the 100 dollars go in `HAVING`.

**Follow-up:** Would `HAVING model = 'large'` work as well? **Answer:** Only if `model` is in the `GROUP BY`. The result would be the same, but the database would first group everything and then throw most of it away.

---

**Question 2: The sum in your report is twice as high as in the source. What do you check?**

**Answer:** First whether a join has multiplied the rows. I count the rows before and after each join. Then I look for the table in which several rows belong to one key. As a solution, I group this table first so that it has one row per key, and only then join it.

**Why it matters:** It's the most frequent mistake in reports, and it doesn't cause an error.

**Real example:** The cost per conversation was joined with the ratings. Users could rate several times, so conversations with three ratings counted three times.

**Follow-up:** Why is `SELECT DISTINCT` not a good solution? **Answer:** It removes rows that look the same. Two different calls with the same cost would then be counted only once. It hides the symptom, and creates a new mistake.

### More questions, short answers

1. **How do you find rows without a counterpart?** `NOT EXISTS`, or `LEFT JOIN` with `WHERE right.id IS NULL`.
2. **What does `count(column)` count?** The rows in which the column isn't `NULL`.
3. **When is a `CROSS JOIN` useful?** To create all combinations, for example models and test questions, or users and days.
4. **What does `coalesce` do?** It returns the first value that isn't `NULL`.

## Quick revision

| Goal | Tool |
|---|---|
| Only pairs | `JOIN` |
| Keep all from the left | `LEFT JOIN`, conditions on the right table in `ON` |
| Filter rows, filter groups | `WHERE`, `HAVING` |
| Several counts at once | `count(*) FILTER (WHERE ...)` |
| No counterpart | `NOT EXISTS` |
| Compare with `NULL` | `IS NULL`, `IS DISTINCT FROM` |
| Avoid counting twice | group first, then join |

## Quick self-check

1. Users has 100 rows, conversations 300. How many rows does an inner join on `user_id` give if every conversation has a valid user?
2. Why does `WHERE rating <> 5` leave out answers without a rating?
3. What's the first check when a sum is too high?

<details>
<summary>Answers</summary>

1. 300, one per conversation.
2. The rating is `NULL`, and `NULL <> 5` is unknown and not true.
3. The number of rows before and after each join.

</details>

## Resources

- [PostgreSQL: joins between tables](https://www.postgresql.org/docs/current/tutorial-join.html): the official introduction
- [PostgreSQL Exercises](https://pgexercises.com/): practise in the browser, with solutions
- [Use The Index, Luke](https://use-the-index-luke.com/): SQL and performance, for developers

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of SQL for analysis.

**Previous:** [0: SQL from zero](00_sql_from_zero.md) · **Next:** [2: CTEs and window functions](02_ctes_and_window_functions.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2004_sql_and_data/topic_01_sql_queries/01_joins_and_grouping.md)*
