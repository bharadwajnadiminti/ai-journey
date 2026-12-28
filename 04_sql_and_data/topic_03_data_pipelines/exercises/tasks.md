# Exercises for Topic 3: Data pipelines

[All topics](../../README.md)

**Sub-topics:** [8: ETL pipelines](../08_etl_pipelines.md) · [9: Spark, Kafka and NoSQL](../09_spark_kafka_nosql.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | Clean and reject | [8](../08_etl_pipelines.md) | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | Load it, twice | [8](../08_etl_pipelines.md), [6](../../topic_02_postgres_for_applications/06_postgres_from_python.md) | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | Survive a crash | [8](../08_etl_pipelines.md), [5](../../topic_02_postgres_for_applications/05_transactions_and_locks.md) | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Is the data still good? | [8](../08_etl_pipelines.md) | [`ex4.py`](ex4.py) | to do |
| Bonus | Choose the tools | [9](../09_spark_kafka_nosql.md) | [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: Clean and reject

**File:** [`ex1.py`](ex1.py) · **Sub-topics:** [8](../08_etl_pipelines.md)

Write the cleaning step of a pipeline as a function that can be tested.

**The full task**

```text
1. clean(raw) -> Article    (a frozen dataclass: source_id, title, body, language, updated_at)
     - removes HTML tags and unnecessary spaces
     - turns &amp; and similar into normal characters
     - language: only "en", "de" or "hi", otherwise ValueError
     - updated_at with a time zone; if it's missing, assume UTC
     - fewer than 20 characters in the body: ValueError
2. transform(rows) -> (articles, rejected)
     rejected contains the id and a readable reason. No row may disappear without a trace.
3. Test it with pytest: at least 8 cases, among them missing fields and text that only consists of
   HTML.
4. At the end, print a summary: "7 rows: 4 good, 3 rejected".
```

**Hints**

- `html.unescape` from the standard library.
- `datetime.fromisoformat` reads all of these formats. Check `tzinfo` afterwards.

**Expected result**

- 7 rows: 4 good, 3 rejected (2, 3 and the one without an id). The article with the id 1 appears twice. Loading takes care of that in exercise 2.

---

## Exercise 2: Load it, twice

**File:** [`ex2.py`](ex2.py) · **Sub-topics:** [8](../08_etl_pipelines.md), [6](../../topic_02_postgres_for_applications/06_postgres_from_python.md)

Load the articles so that a second run changes nothing.

**The full task**

```text
1. Table articles: source_id as the key, title, body, content_hash, updated_at, embedded_at.
2. load(conn, articles) -> dict with inserted, updated, unchanged
     - an upsert that never replaces a newer version with an older one
     - embedded_at is set to NULL if and only if the CONTENT has changed (compare the hash)
3. Run the pipeline twice in a row. The second time, everything has to be unchanged.
4. Load the two versions of article 1 in the wrong order. The newer one has to win.
5. Remove article 6 from the source. Write sync_deleted(conn, current_ids), which removes it from
   the table, but refuses if more than 20 percent would be deleted at once.
   Why is this protection useful?
```

**Hints**

- `ON CONFLICT (source_id) DO UPDATE ... WHERE excluded.updated_at > articles.updated_at`
- `CASE WHEN articles.content_hash = excluded.content_hash THEN articles.embedded_at END`

**Expected result**

- The first run reports only new articles, and the second only unchanged ones.

---

## Exercise 3: Survive a crash

**File:** [`ex3.py`](ex3.py) · **Sub-topics:** [8](../08_etl_pipelines.md), [5](../../topic_02_postgres_for_applications/05_transactions_and_locks.md)

Process a large amount in portions, with a watermark and a restart.

**The full task**

```text
1. fake_api(since, page) returns 5,000 made-up articles in pages of 200, sorted by updated_at.
   With a probability of 5 percent, it raises a ConnectionError.
2. run_pipeline(conn):
     - reads the watermark, asks for changes since then with 10 minutes of overlap
     - loads each page in one transaction
     - repeats a failed page up to 3 times, with a growing pause
     - stores the watermark
3. When exactly may you store the watermark? Think of two possibilities, and give reasons for your
   choice in a comment.
4. Let the pipeline crash on purpose after page 9, and start it again. In the end, there have to be
   exactly 5,000 articles.
5. Two people start the pipeline at the same time. Make sure that only one of them works.
```

**Hints**

- `SELECT pg_try_advisory_lock(42)` returns true for exactly one of them.
- Because the pages are sorted by updated_at, the watermark could move forward after every page.

**Expected result**

- After the crash and the restart: 5,000 rows, no duplicates.

---

## Exercise 4: Is the data still good?

**File:** [`ex4.py`](ex4.py) · **Sub-topics:** [8](../08_etl_pipelines.md)

Write checks that stop a bad delivery before it goes live.

**The full task**

```text
1. checks(new_rows, history) -> list[str], where history contains the counts of the last 14 runs:
     - quantity: less than half or more than double the median
     - share of rejected rows over 5 percent
     - duplicate keys
     - share of empty titles over 1 percent
     - average length of the body has changed by more than 40 percent
2. publish(conn, rows) writes into a new table and only switches over if all checks pass. Until
   then, the application keeps reading the old one.
3. is_fresh(conn, max_age) for a monitoring system: true if the last SUCCESSFUL run isn't older.
4. Create three broken deliveries that are recognised by different checks.
5. Invent one broken delivery that passes all of your checks. What would find it?
```

**Hints**

- Switching over: inside one transaction, `ALTER TABLE articles RENAME TO articles_old` and `ALTER TABLE articles_new RENAME TO articles`.
- For number 5, think of the cookie notice in the notes.

**Expected result**

- After a broken delivery, the application still shows the old, good data.

---

## Bonus: Choose the tools

**File:** [`bonus.md`](bonus.md) · **Sub-topics:** [9](../09_spark_kafka_nosql.md)

Give reasons for an architecture, with numbers.

**The full task**

```text
For each case, choose the tools (PostgreSQL, Redis, S3, DuckDB, warehouse, Spark, queue, Kafka,
DynamoDB, ...). Calculate the amounts first. Write 5 to 8 sentences per case, and name ONE tool that
you deliberately leave out, with the reason.

  a. An internal assistant for 800 employees. 30,000 documents, 2,000 questions per day.
  b. Logs of an AI gateway: 400 calls per second, about 3 kB each. Finance wants the cost per team
     every day, and engineers want to search the last 7 days.
  c. 40 TB of web pages have to be cleaned and freed of duplicates once, as training data.
  d. A chat on AWS Lambda with strong fluctuations: 0 users at night, 5,000 at noon.
  e. Every rating of an answer interests three teams, and a fourth one is coming in autumn.
```

**Hints**

- 400 calls per second times 3 kB times 86,400 seconds: how much is that per day?

**Expected result**

- In at least three of the five cases, a simple solution is enough.
