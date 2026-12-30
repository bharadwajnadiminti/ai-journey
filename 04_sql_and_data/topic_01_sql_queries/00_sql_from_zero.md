# 0: SQL from zero

**[Topic 1: SQL for analysis](../README.md#topic-1-sql-for-analysis)** · **Before you start** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [Python interview preparation (Professional Python)](../../03_professional_python/topic_05_python_project_and_interviews/18_interview_prep.md) · **Next:** [1: Joins, grouping and subqueries](01_joins_and_grouping.md)

---

## Overview

SQL is the language in which you talk to a database. You write down what you want to know, for example "all answers with a bad rating from this week", and the database finds the rows for you. You don't tell it how to search. That's the difference from Python, where you write each step yourself.

This page is for you if you've never written SQL, or only a little. It begins with an empty database and ends with questions that you could ask in a real project. If you already write queries with `WHERE` and `GROUP BY`, go straight to [1: Joins, grouping and subqueries](01_joins_and_grouping.md).

**After this sub-topic you can**

- explain what a database does better than a CSV file
- install PostgreSQL and create your first table
- read exactly the rows and columns that you need
- sort, count and calculate averages, also separately for each group
- change and delete rows without destroying the rest by mistake

**Why an AI Engineer needs it:** everything that an assistant does ends up in a database: the questions, the answers, the ratings, the costs. When somebody asks "is the new model better than the old one?", the answer is in there. And later, when you build an agent that answers questions about data, the agent writes SQL too. You can only check it if you can read it yourself.

## 1. What a database is

Think of a support assistant that answers 5,000 questions a day. For each answer, you want to keep the question, the model, the time it took, the cost and the rating of the user. You could write that into a CSV file. It works for one day on your laptop. Then the problems begin:

- **Several programs write at the same time.** Three servers answer questions, and all three want to add a line to the same file in the same second. Lines get lost.
- **Searching becomes slow.** To find one answer, a program has to read the whole file from the beginning.
- **Nobody checks the content.** One day, there's the word "unknown" in the column for the cost, and your calculation breaks.

A **database** is a program that takes over exactly these jobs. It runs all the time, it takes care of the files itself, and all other programs talk to it. It lets many programs read and write at once, finds one row among millions in a few milliseconds, and refuses values that don't fit. We use **PostgreSQL**, because it's free, used by very many companies, and can also store embeddings later ([7: JSONB and pgvector](../topic_02_postgres_for_applications/07_jsonb_and_pgvector.md)).

Inside the database are **tables**. A table has columns with a name and a type, and rows with the data:

```text
table: answers

 id | question                        | model | seconds | cost_usd | rating
----+---------------------------------+-------+---------+----------+--------
  1 | How many days of leave do I get | small |    1.20 |  0.00100 |      5     <- one row:
  2 | How do I reset my password      | small |    0.90 |  0.00080 |      4        one answer
  3 | Can I carry over leave          | large |    3.40 |  0.01200 |      5
                                         ^
                                         one column: the model of every answer
```

**How to read this diagram**

This is a small part of the table that you'll create in a moment.

1. **The first line** is the name of the table: `answers`. A database usually contains many tables, one for each kind of thing.
2. **The line with the names** shows the columns. Each column has a fixed type. In `seconds`, there can only be numbers.
3. **Each line below** is a row, and a row is one single answer of the assistant. When the assistant answers another question, a row is added.
4. **`id`** is a number that exists only once. With it, you can always say exactly which row you mean, even if two people ask the same question.

The most frequent mistake at the beginning is to use the columns like in a spreadsheet, and to add a new column for each new day or each new model. In a database, new data always becomes new **rows**. The columns stay the same.

## 2. Installing PostgreSQL

**Windows:** download the [installer](https://www.postgresql.org/download/windows/) and start it. It asks you for a password for the user `postgres`. Remember it, because you need it at every start. At the end, you'll find two programs in the start menu: **SQL Shell (psql)**, a terminal for SQL, and **pgAdmin**, a program with windows and buttons. Open SQL Shell. It asks for the server, the database, the port and the user name. Press Enter four times to accept what's suggested, and then type your password. While you type it, nothing appears on the screen. That's normal.

**Mac:** the easiest way is [Postgres.app](https://postgresapp.com/). Move it into your applications, open it and click on **Initialize**. A double click on the database opens the terminal for SQL.

**Linux (Ubuntu and Debian):**

```bash
sudo apt install postgresql
sudo -u postgres psql
```

The second line starts `psql` as the user `postgres`, who may do everything in a new installation.

If you don't want to install anything, a free database at an online provider works too, for example at [Neon](https://neon.com/) or [Supabase](https://supabase.com/). Both have an SQL editor in the browser. If you already know Docker, it's a single command ([Containers and images](../../11_docker_and_cicd/topic_01_docker/01_docker_basics.md)).

In all cases, you end up in **psql**. This is where you type SQL and see the answers. Create a database for the exercises of this subject and change to it:

```text
CREATE DATABASE bot;
\c bot
```

Commands with a backslash belong to `psql` itself and aren't SQL. These five are enough for a long time:

| Command | What it does |
|---|---|
| `\c bot` | Changes to the database `bot` |
| `\dt` | Lists all tables |
| `\d answers` | Shows the columns of one table |
| `\i setup.sql` | Runs a file with SQL |
| `\q` | Ends `psql` |

For `\i`, write the path of the file with forward slashes, on Windows too, for example `\i 'C:/ai-journey/setup.sql'`.

An SQL command ends with a **semicolon**. If you press Enter without one, `psql` waits for more, and the beginning of the line changes from `bot=#` to `bot-#`. Many beginners think at this point that the program is stuck. Type `;` and press Enter.

## 3. Creating a table

```sql
CREATE TABLE answers (
    id        int PRIMARY KEY,
    question  text NOT NULL,
    model     text NOT NULL,
    seconds   numeric(6,2) NOT NULL,
    cost_usd  numeric(10,5) NOT NULL,
    rating    int
);
```

Read it like a form. In each line, there's first the name of the column, then its type, and then a rule if there is one:

- **`int`** is a whole number, and **`text`** is a text of any length.
- **`numeric(6,2)`** is a number with 6 digits in total, 2 of them after the decimal point. For money, always take `numeric`. The other type for decimal numbers, `float`, makes tiny rounding mistakes, and they add up.
- **`PRIMARY KEY`** means that each row has its own `id`, and that no `id` may appear twice.
- **`NOT NULL`** means that this column must always have a value.
- **`rating`** has no rule. Most users never give a rating, so this column may stay empty.

Now fill the table with eight answers:

```sql
INSERT INTO answers (id, question, model, seconds, cost_usd, rating) VALUES
    (1, 'How many days of leave do I get', 'small', 1.20, 0.00100, 5),
    (2, 'How do I reset my password',      'small', 0.90, 0.00080, 4),
    (3, 'Can I carry over leave',          'large', 3.40, 0.01200, 5),
    (4, 'Who approves travel costs',       'large', 2.90, 0.01100, NULL),
    (5, 'Where is the VPN guide',          'small', 1.10, 0.00090, 2),
    (6, 'How do I report sick leave',      'small', 1.40, 0.00110, NULL),
    (7, 'What does the travel policy say', 'large', 4.80, 0.01600, 1),
    (8, 'How do I change my password',     'small', 1.00, 0.00080, 5);
```

Texts are in **single** quotation marks. Double ones mean something else in SQL, namely the name of a column. `NULL` means "there's no value here". It isn't 0, and it isn't an empty text. Two users simply haven't given a rating.

Try once what happens if you break a rule. Insert the `id` 1 a second time:

```sql
INSERT INTO answers VALUES (1, 'Test', 'small', 1.0, 0.001, NULL);
```

```text
ERROR:  duplicate key value violates unique constraint "answers_pkey"
DETAIL:  Key (id)=(1) already exists.
```

The database refuses the row and says exactly why. In a CSV file, you'd now have two rows with the number 1, and nobody would notice.

## 4. Reading: SELECT

A query says **which columns** you want, and **from which table**:

```sql
SELECT question, model FROM answers;
```

```text
            question             | model
---------------------------------+-------
 How many days of leave do I get | small
 How do I reset my password      | small
 Can I carry over leave          | large
 Who approves travel costs       | large
 Where is the VPN guide          | small
 How do I report sick leave      | small
 What does the travel policy say | large
 How do I change my password     | small
```

With a star, you get all columns:

```sql
SELECT * FROM answers WHERE id = 3;
```

```text
 id |        question        | model | seconds | cost_usd | rating
----+------------------------+-------+---------+----------+--------
  3 | Can I carry over leave | large |    3.40 |  0.01200 |      5
```

The star is practical for looking around. In a program, write down the names of the columns that you need. If somebody adds a column later, your program still gets the same as before, and it doesn't load data that nobody uses.

SQL doesn't care about capital letters in its own words. `select` works like `SELECT`. Most people write the words of SQL in capitals and the names of tables and columns in small letters, because the query is then easier to read.

## 5. Only certain rows: WHERE

`WHERE` contains a condition. Only rows for which it's true are in the result:

```sql
SELECT id, question, seconds
FROM answers
WHERE model = 'large' AND seconds > 3;
```

```text
 id |            question             | seconds
----+---------------------------------+---------
  3 | Can I carry over leave          |    3.40
  7 | What does the travel policy say |    4.80
```

Note that "equal" is a single `=`, and not `==` as in Python. These are the conditions that you need most often:

| Condition | Meaning |
|---|---|
| `model = 'small'` | Exactly this value |
| `model <> 'small'` | Anything but this value |
| `seconds >= 2` | At least 2 |
| `seconds BETWEEN 1 AND 2` | From 1 to 2, both included |
| `model IN ('small', 'medium')` | One of several values |
| `question ILIKE '%password%'` | Contains this word, in capitals or small letters. `%` stands for any text |
| `rating IS NULL` | There's no value |
| `rating IS NOT NULL` | There's a value |

You connect several conditions with `AND` and `OR`. As soon as both appear in one query, use brackets, so that you and the database mean the same thing:

```sql
SELECT id, question, rating
FROM answers
WHERE question ILIKE '%password%' AND (rating IS NULL OR rating < 5);
```

```text
 id |          question          | rating
----+----------------------------+--------
  2 | How do I reset my password |      4
```

**The trap with NULL.** `NULL` means "unknown". Is an unknown value the same as another one? SQL answers "I don't know", and a row with this answer isn't shown. So `rating = NULL` never finds anything, even though two rows have no rating:

```sql
SELECT count(*) FROM answers WHERE rating = NULL;
```

```text
 count
-------
     0
```

```sql
SELECT count(*) FROM answers WHERE rating IS NULL;
```

```text
 count
-------
     2
```

## 6. Sorting and limiting: ORDER BY and LIMIT

Without `ORDER BY`, the rows come in any order. It often looks sorted, but that's a coincidence, and it can be different tomorrow. If the order matters, say it:

```sql
SELECT question, seconds
FROM answers
ORDER BY seconds DESC
LIMIT 3;
```

```text
            question             | seconds
---------------------------------+---------
 What does the travel policy say |    4.80
 Can I carry over leave          |    3.40
 Who approves travel costs       |    2.90
```

`DESC` means from large to small. Without it, or with `ASC`, it goes from small to large. `LIMIT 3` stops after three rows. Together, they answer all questions of the kind "which are the three slowest?".

In a large table, always write a `LIMIT` when you're only having a look. A table with 50 million rows otherwise fills your terminal for a long time.

## 7. Calculating

You can calculate with columns, and give the result a name with `AS`:

```sql
SELECT question, cost_usd * 1000 AS cost_per_1000_questions
FROM answers
WHERE model = 'large';
```

```text
            question             | cost_per_1000_questions
---------------------------------+-------------------------
 Can I carry over leave          |                12.00000
 Who approves travel costs       |                11.00000
 What does the travel policy say |                16.00000
```

So far, each row in the table gave one row in the result. **Aggregate functions** do something else: they make one value out of many rows:

```sql
SELECT count(*)              AS answers,
       count(rating)         AS rated,
       round(avg(rating), 2) AS average_rating,
       max(seconds)          AS slowest,
       sum(cost_usd)         AS total_cost
FROM answers;
```

```text
 answers | rated | average_rating | slowest | total_cost
---------+-------+----------------+---------+------------
       8 |     6 |           3.67 |    4.80 |    0.04360
```

Look at the first two numbers. `count(*)` counts rows, and there are 8. `count(rating)` counts only the rows in which there's a rating, and that's 6. The average ignores `NULL` as well. It's the average of the 6 people who gave a rating, and not of all 8. When you report such a number, always say how many ratings it's based on.

## 8. One result per group: GROUP BY

The question of every AI project is "which model is better?". For this, you want the average **for each model**, and not for the whole table:

```sql
SELECT model,
       count(*)               AS answers,
       round(avg(rating), 2)  AS average_rating,
       round(avg(seconds), 2) AS average_seconds,
       sum(cost_usd)          AS cost
FROM answers
GROUP BY model
ORDER BY model;
```

```text
 model | answers | average_rating | average_seconds |  cost
-------+---------+----------------+-----------------+---------
 large |       3 |           3.00 |            3.70 | 0.03900
 small |       5 |           4.00 |            1.12 | 0.00460
```

`GROUP BY model` puts all rows with the same model into one group. Then the functions are calculated for each group separately, and each group becomes one row. The large model isn't rated better here, but it's three times as slow and costs more. With 3 answers per group, that doesn't prove anything yet. But this is exactly the query with which you'd find out with 3,000 answers.

One rule belongs to this: every column after `SELECT` must either be in the `GROUP BY` or be inside a function. If you also wrote `question`, the database would have to show one question for a group with five different ones. It can't decide, so it refuses:

```sql
SELECT model, question, count(*) FROM answers GROUP BY model;
```

```text
ERROR:  column "answers.question" must appear in the GROUP BY clause or be used in an aggregate function
LINE 1: SELECT model, question, count(*) FROM answers GROUP BY model...
                      ^
```

If you want to filter groups instead of rows, for example "only models with more than 4 answers", you need `HAVING`. It's explained in [1](01_joins_and_grouping.md#4-grouping).

## 9. In which order the database works

You write `SELECT` first, but the database begins somewhere else:

```mermaid
flowchart LR
    F["FROM<br/>take the table:<br/>8 rows"] --> W["WHERE<br/>only rated ones:<br/>6 rows"]
    W --> G["GROUP BY<br/>one group per model:<br/>2 groups"]
    G --> S["SELECT<br/>calculate the averages:<br/>2 rows"]
    S --> O["ORDER BY<br/>sort"]
    O --> L["LIMIT<br/>keep the first one"]
```

**How to read this diagram**

It belongs to this query, which looks for the model with the better average:

```sql
SELECT model, round(avg(rating), 2) AS average_rating
FROM answers
WHERE rating IS NOT NULL
GROUP BY model
ORDER BY average_rating DESC
LIMIT 1;
```

```text
 model | average_rating
-------+----------------
 small |           4.00
```

1. **`FROM`:** the database takes the table `answers`, with all 8 rows.
2. **`WHERE`:** it throws away the rows without a rating. 6 are left.
3. **`GROUP BY`:** it puts these rows into two groups, `small` and `large`.
4. **`SELECT`:** only now does it calculate the average for each group and give it the name `average_rating`.
5. **`ORDER BY`:** it sorts the two rows. It already knows the new name, because that was given one step before.
6. **`LIMIT`:** it keeps the first row.

This explains an error that everybody makes once. `WHERE average_rating > 3` doesn't work, because the average doesn't exist yet when `WHERE` is worked through. If an error message says that a column doesn't exist although you can see it in your query, think of this order.

## 10. Changing and deleting

`UPDATE` changes existing rows, and `DELETE` removes them. In both, `WHERE` says which ones:

```sql
UPDATE answers SET rating = 3 WHERE id = 4;
```

```text
UPDATE 1
```

```sql
DELETE FROM answers WHERE id = 8;
```

```text
DELETE 1
```

The database answers with the number of rows. `UPDATE 1` means that exactly one row was changed. Always read this number.

**What happens if you forget `WHERE`?** Then the command applies to the whole table. `DELETE FROM answers;` deletes all answers, without asking. This has happened in many companies, on a production database, on an ordinary Tuesday. Two habits protect you:

1. **First look, then change.** Write the condition as a `SELECT` first, and check the rows. Then replace `SELECT ... FROM` with `DELETE FROM`, and leave the `WHERE` as it is.
2. **Work with a safety net.** After `BEGIN`, all changes are only provisional. With `ROLLBACK`, you take everything back, and with `COMMIT`, you keep it:

```sql
BEGIN;
DELETE FROM answers;
SELECT count(*) FROM answers;
ROLLBACK;
SELECT count(*) FROM answers;
```

```text
 count
-------
     0

 count
-------
     7
```

In the middle, the table was empty. After `ROLLBACK`, all 7 rows are back. This is called a **transaction**, and [5: Transactions and locks](../topic_02_postgres_for_applications/05_transactions_and_locks.md) shows what else you can do with it.

## 11. Reading error messages

PostgreSQL tells you quite exactly what's wrong. These messages appear most often:

| Message | What it means | What to do |
|---|---|---|
| `syntax error at or near "FROM"` | Something is missing or too much just **before** this place, often a comma | Look at the word before the one that's named |
| `column "small" does not exist` | You wrote a text in double quotation marks or without any | `'small'` in single ones |
| `relation "answer" does not exist` | There's no table with this name | Check the spelling with `\dt`, and whether you're in the right database |
| `duplicate key value violates unique constraint` | This `id` already exists | Take a new one, or use `UPDATE` |
| `null value in column "model" ... violates not-null constraint` | A value is missing that must be there | Give a value for this column |
| `column "answers.question" must appear in the GROUP BY clause` | See section 8 | Take the column out, or put it into the `GROUP BY` |

## How an AI Engineer uses this

On Monday morning, the support team says: "The assistant has been bad since the weekend." You open the database and ask two questions, one after the other:

```sql
SELECT count(*) AS answers, count(rating) AS rated, round(avg(rating), 2) AS average_rating
FROM answers;

SELECT id, question, model, rating
FROM answers
WHERE rating <= 2
ORDER BY rating;
```

```text
 answers | rated | average_rating
---------+-------+----------------
       7 |     6 |           3.33

 id |            question             | model | rating
----+---------------------------------+-------+--------
  7 | What does the travel policy say | large |      1
  5 | Where is the VPN guide          | small |      2
```

First you check whether it's true at all, and how many ratings the statement is based on. Then you read the worst answers one by one. Here you see that one of them is about the VPN and the other one about the travel policy. Both are documents that were moved on Friday. So it's not the model, but the search doesn't find the documents any more.

It took two queries and three minutes. Without the table, you'd have changed the prompt, because somebody had a feeling.

## Common mistakes

- Forgetting the semicolon, and waiting for an answer that never comes.
- Putting texts in double quotation marks. `"small"` is the name of a column, and `'small'` is a text.
- Writing `= NULL` instead of `IS NULL`. There's no error message, only a wrong result.
- `UPDATE` or `DELETE` without `WHERE`.
- Relying on the order of the rows without an `ORDER BY`.
- Loading the whole table into Python and counting there. The database does that much faster, and only the result travels through the network.

## Interview questions with answers

**Question 1: Why do you store the data of an application in a database and not in files?**

**Answer:** Because several programs work with it at the same time. A database makes sure that no change gets lost, finds single rows quickly with an index, and refuses values that break a rule. With transactions, several changes either all happen or none of them. With files, I'd have to build all of this myself. For a one-time analysis on my laptop, a file is perfectly fine.

**Why it matters:** the question checks whether you can name the reasons, or whether you use a database only because everybody does.

**Follow-up:** When would you still take files? **Answer:** For large things that don't change, such as PDFs, images or trained models. They're kept in a file storage such as S3, and the database contains the path to them.

---

**Question 2: What's the difference between `count(*)` and `count(rating)`?**

**Answer:** `count(*)` counts all rows. `count(rating)` counts only the rows in which `rating` has a value. If 8 answers were given and 6 were rated, I get 8 and 6. The average also ignores the empty ones. That's why I always report how many ratings an average is based on.

**Why it matters:** many wrong reports come from exactly this place.

**Real example:** a team reports an average rating of 4.6. Only 2 percent of the users gave a rating at all. The number is right, but it says little about the other 98 percent.

---

**Question 3: In what order is a query worked through?**

**Answer:** `FROM`, `WHERE`, `GROUP BY`, `HAVING`, `SELECT`, `ORDER BY`, `LIMIT`. That's why I can't use a name from `SELECT` in the `WHERE`, but I can use it in the `ORDER BY`. And that's why `WHERE` filters rows, and `HAVING` filters finished groups.

### More questions, short answers

1. **What's a primary key?** A column, or several, whose value exists only once and identifies a row.
2. **What does `NULL` mean?** That a value is missing or unknown. It's neither 0 nor an empty text.
3. **What does `LIMIT` without `ORDER BY` give you?** Any rows. Which ones they are isn't defined.

## Quick revision

| You want to | You write |
|---|---|
| Read certain columns | `SELECT question, model FROM answers` |
| Filter rows | `WHERE model = 'large'` |
| Search in a text | `WHERE question ILIKE '%leave%'` |
| Find empty values | `WHERE rating IS NULL` |
| Sort and take the first ones | `ORDER BY seconds DESC LIMIT 3` |
| Count, and calculate an average | `SELECT count(*), avg(rating)` |
| One result per group | `GROUP BY model` |
| Add a row | `INSERT INTO answers (...) VALUES (...)` |
| Change a row | `UPDATE answers SET rating = 3 WHERE id = 4` |
| Delete a row | `DELETE FROM answers WHERE id = 8` |

## Quick self-check

1. You want the five most expensive answers of the small model. What does the query look like?
2. `SELECT * FROM answers WHERE model = "small"` gives an error. Why?
3. Why does `WHERE rating <> 5` not show the answers without a rating?

<details>
<summary>Answers</summary>

1. `SELECT * FROM answers WHERE model = 'small' ORDER BY cost_usd DESC LIMIT 5;`
2. Because of the double quotation marks. PostgreSQL looks for a column with the name `small`. Texts need single ones.
3. `NULL` means "unknown", so SQL can't say whether the value is different from 5. Rows for which the answer is "unknown" aren't shown. If you want them too, add `OR rating IS NULL`.

</details>

## Resources

- [PostgreSQL tutorial](https://www.postgresql.org/docs/current/tutorial.html): the official introduction, short and well written
- [SQLBolt](https://sqlbolt.com/): small exercises in the browser, without installing anything
- [Select Star SQL](https://selectstarsql.com/): an interactive book with a real data set

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of SQL for analysis.

**Previous:** [Python interview preparation (Professional Python)](../../03_professional_python/topic_05_python_project_and_interviews/18_interview_prep.md) · **Next:** [1: Joins, grouping and subqueries](01_joins_and_grouping.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2004_sql_and_data/topic_01_sql_queries/00_sql_from_zero.md)*
