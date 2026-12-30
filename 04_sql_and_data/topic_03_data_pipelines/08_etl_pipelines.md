# 8: ETL pipelines

**[Topic 3: Data pipelines](../README.md#topic-3-data-pipelines)** · **Sub-topic 8 of 9** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [7: JSONB and pgvector](../topic_02_postgres_for_applications/07_jsonb_and_pgvector.md) · **Next:** [9: Spark, Kafka and NoSQL](09_spark_kafka_nosql.md)

---

## Overview

ETL stands for extract, transform, load: get data from a source, clean it, and write it where it's needed. Many people do this by hand at first: download a file, tidy it up, load it. A pipeline does the same thing automatically every night, without anybody watching. That's exactly what makes it difficult.

**After this sub-topic you can**

- divide a pipeline into clear steps
- load only what's new or changed
- write a pipeline so that it may run twice
- check data before it gets into the system
- plan what happens when a step fails

**Why an AI Engineer needs it:** before a RAG system can answer, documents have to be collected, cleaned, cut up and embedded. That's an ETL pipeline. And bad data here means bad answers there, however good the model is.

## 1. The parts

```mermaid
flowchart LR
    S["Sources<br/>API, files, database"] --> E["Extract<br/>raw data, unchanged"]
    E --> R["Raw storage"]
    R --> T["Transform<br/>clean, check, convert"]
    T --> L["Load<br/>upsert into the target"]
    T --> Q["Rejected rows<br/>with the reason"]
    L --> C["Check<br/>numbers, freshness"]
```

**How to read this diagram**

Follow the data from left to right.

1. **Sources:** an API, files or another database.
2. **Extract:** get the data and don't change anything.
3. **Raw storage:** keep it exactly as it came. If you find a mistake in the cleaning later, you can start again from here without asking the source.
4. **Transform:** clean, check and convert. There are **two** exits here. Good rows go on, and bad rows are put aside together with the reason. They're neither lost nor do they stop the whole run.
5. **Load:** upsert means "insert, or update if it's already there". So nothing is doubled if the run is repeated.
6. **Check:** are there about as many rows as yesterday? Is the newest one from today?

People like to leave out the last box. But a pipeline that loads zero rows every night doesn't report an error. Only a check notices it.

**Extract:** get the data and store it first exactly as it came. If you find a mistake in the cleaning step later, you can repeat it without asking the source again. Often the old state no longer exists there.

**Transform:** bring everything into one form, throw out what's unusable, and add information.

**Load:** write it into the target in such a way that a second run does no harm.

Today, data is often loaded first and then transformed inside the database, with SQL. This is called **ELT**. A common tool for it is **dbt**. The ideas are the same, only the order is different.

## 2. A small example

Support articles come from an API. The cleaning step is a function that knows nothing about networks or databases, so it's easy to test:

```python
import re
from dataclasses import dataclass
from datetime import datetime

@dataclass(frozen=True)
class Article:
    source_id: str
    title: str
    body: str
    updated_at: datetime

def clean_article(raw: dict) -> Article:
    body = re.sub(r"<[^>]+>", " ", raw["body"])         # remove HTML tags
    body = re.sub(r"\s+", " ", body).strip()
    if len(body) < 20:
        raise ValueError("body is too short")
    return Article(
        source_id=str(raw["id"]),
        title=raw["title"].strip(),
        body=body,
        updated_at=datetime.fromisoformat(raw["updated_at"]),
    )

raw_articles = [
    {"id": 1, "title": " Leave policy ", "body": "<p>Employees get <b>24 days</b> of paid leave.</p>",
     "updated_at": "2026-05-03T10:00:00+00:00"},
    {"id": 2, "title": "Test", "body": "<p>x</p>", "updated_at": "2026-05-03T10:00:00+00:00"},
    {"id": 3, "title": "VPN", "updated_at": "2026-05-04T08:00:00+00:00"},
]

def transform(rows: list[dict]) -> tuple[list[Article], list[dict]]:
    good, rejected = [], []
    for row in rows:
        try:
            good.append(clean_article(row))
        except (KeyError, ValueError) as error:
            rejected.append({"id": row.get("id"), "reason": f"{type(error).__name__}: {error}"})
    return good, rejected

good, rejected = transform(raw_articles)
print(good[0].title, "|", good[0].body)
print(rejected)
```

```text
Leave policy | Employees get 24 days of paid leave.
[{'id': 2, 'reason': 'ValueError: body is too short'}, {'id': 3, 'reason': "KeyError: 'body'"}]
```

One bad row doesn't stop the whole run. But it also doesn't disappear silently. It's stored with the reason. Otherwise, somebody will ask in a month why the VPN article never appears in the assistant.

## 3. Loading so that it may run twice

A pipeline is going to be interrupted at some point: the network fails, the server restarts. Then it has to be able to run again. If it simply used `INSERT`, every article would be there twice. An **upsert** inserts new rows and updates existing ones:

```sql
INSERT INTO articles (source_id, title, body, updated_at)
VALUES (%s, %s, %s, %s)
ON CONFLICT (source_id) DO UPDATE
SET title      = excluded.title,
    body       = excluded.body,
    updated_at = excluded.updated_at
WHERE excluded.updated_at > articles.updated_at;
```

`excluded` is the row that was supposed to be inserted. The last condition prevents an old version from overwriting a newer one, for example when somebody imports an old file again. In a test with three rows, one was updated, one was new, and the outdated one was ignored.

This is the property from [idempotency](../topic_02_postgres_for_applications/05_transactions_and_locks.md#6-idempotency-safe-even-when-it-runs-twice): running it once or five times leads to the same state.

## 4. Only what's new

Loading all 200,000 articles every night takes hours. Usually, only a hundred have changed. So the pipeline remembers how far it got, the **watermark**:

```python
from datetime import timedelta, timezone

def next_window(last_success: datetime, now: datetime,
                overlap: timedelta = timedelta(minutes=10)) -> tuple[datetime, datetime]:
    """Ask for changes since the last run, a bit earlier to be on the safe side."""
    return last_success - overlap, now

last = datetime(2026, 5, 4, 2, 0, tzinfo=timezone.utc)
now = datetime(2026, 5, 5, 2, 0, tzinfo=timezone.utc)
start, end = next_window(last, now)
print(start.isoformat(), "->", end.isoformat())
# 2026-05-04T01:50:00+00:00 -> 2026-05-05T02:00:00+00:00
```

Three details decide whether nothing is lost:

- **Overlap.** Clocks aren't exactly the same, and some rows become visible with a delay. So ask for a few minutes more. Thanks to the upsert, rows that arrive twice do no harm.
- **Store the watermark at the end**, and only if everything has worked. In the best case, in the same transaction as the data.
- **Deleted rows.** A query for "changed since yesterday" doesn't show what has disappeared. Compare all the IDs regularly, or have deletions reported to you. In a RAG system, this is especially important, because otherwise the assistant quotes documents that no longer exist.

If a document hasn't changed, you don't have to embed it again. Store a hash of the content and compare it:

```python
import hashlib

def fingerprint(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]

print(fingerprint("Employees get 24 days."))
print(fingerprint("Employees get 24 days.") == fingerprint("Employees get 25 days."))   # False
```

Often `updated_at` changes although only a view counter went up. With the hash, you notice this and save the cost of the embedding.

## 5. Checking the data

A pipeline that runs without an error can still deliver nonsense. The source changes a field name, and suddenly all titles are empty. So check the result before it goes live:

```python
def check_batch(articles: list[Article], rejected: int, usual_count: int) -> list[str]:
    problems = []
    total = len(articles) + rejected
    if total < usual_count * 0.5:
        problems.append(f"only {total} rows, usually about {usual_count}")
    if total and rejected / total > 0.05:
        problems.append(f"{rejected / total:.0%} rejected")
    if len({a.source_id for a in articles}) != len(articles):
        problems.append("duplicate source_id")
    return problems

print(check_batch(good, rejected=len(rejected), usual_count=100))
# ['only 3 rows, usually about 100', '67% rejected']
```

| Check | Question |
|---|---|
| Quantity | Are there about as many as usual? |
| Completeness | How many values are missing? |
| Uniqueness | Is something there twice? |
| Validity | Do dates and numbers lie in a sensible range? |
| Freshness | When was the last successful run? |

The last one is the most important and is often forgotten. A pipeline that hasn't started for three days reports no error. So don't only let it report failures. Also check from outside whether the data is up to date.

If a check fails, the pipeline should stop **before** replacing the good old data. An assistant with yesterday's documents is better than one with none.

## 6. Scheduling and dependencies

| Tool | Suitable for |
|---|---|
| `cron`, GitHub Actions with a schedule | One or two simple jobs |
| AWS EventBridge with Lambda or ECS | Jobs in the cloud |
| Airflow, Dagster, Prefect | Many steps that depend on each other, repeating single steps, an overview for the team |

The last group describes a pipeline as a **DAG**, a graph of steps without a circle. If step 4 of 6 fails, only this one and the following ones are repeated.

Don't start with Airflow for a single nightly job. It's a system of its own that somebody has to look after.

With large amounts, work in portions. Load 500 articles, process them, store them, note the progress, get the next 500. Then memory stays small, and after a crash, you don't start from zero. Generators are ideal for this ([Iterators and generators](../../03_professional_python/topic_01_advanced_python/01_iterators_and_generators.md)).

## How an AI Engineer uses this

The nightly update of a RAG system consists of these steps:

1. Get all articles that have changed since the last run.
2. Clean them, and store rejected ones with the reason.
3. Compare the hash. Skip unchanged content.
4. Cut the rest into chunks and embed them, in portions of 100, with a retry if the provider refuses.
5. Per document, in **one** transaction: delete the old chunks and insert the new ones. This way, the search never sees half a document.
6. Remove documents that have disappeared from the source.
7. Check: number of documents, share of rejected ones, and ten test questions whose answer is known.
8. Store the watermark and write a summary to the log: "84 changed, 61 embedded, 3 rejected, 2 deleted, 4 min, $0.02".

The ten test questions in step 7 are worth the effort. They find mistakes that no count can see, for example that a new version of the website puts the cookie notice at the beginning of every article.

## Common mistakes

- No raw data stored. After a mistake in the cleaning step, everything has to be fetched again.
- `except: continue` without a note. Rows disappear, and nobody knows.
- `INSERT` instead of an upsert.
- Setting the watermark at the beginning. If the run fails, the gap is never filled.
- Forgetting deleted data.
- Only a message on failure, but none if the job doesn't start at all.

## Interview questions with answers

**Question 1: How do you design a pipeline that keeps the documents of a RAG system up to date?**

**Answer:** It runs regularly and only gets changes since the last successful run, with a small overlap. The raw data is stored, then cleaned, and unusable documents are put aside with a reason. A hash shows whether the content really changed, and only then is it embedded again. For each document, the old chunks are replaced by the new ones in one transaction. Deleted documents are removed. At the end, checks run on quantity, freshness and a few known questions.

**Why it matters:** Many RAG systems work well in the demo and get worse after three months, because the documents are out of date.

**Real example:** An assistant kept quoting an old travel policy. The new one had been uploaded, but the old file had never been removed from the index.

**Follow-up:** What do you do when you change the embedding model? **Answer:** Everything has to be embedded again. I build a second index next to the old one, compare both with the evaluation, and then switch over. The old one stays for a few days as a way back.

---

**Question 2: What does it mean that a pipeline is idempotent, and how do you achieve it?**

**Answer:** Running it several times leads to the same result as running it once. I achieve it with fixed keys from the source and an upsert, by replacing whole portions in one transaction, and by storing the progress only after success. Then the answer to almost any failure is "just run it again".

**Why it matters:** Failures are normal. The question is whether somebody has to clean up by hand at three in the morning.

**Real example:** An import was interrupted halfway and started again. Because it used simple inserts, half of the invoices were in the report twice.

**Follow-up:** How do you deal with a step that can't be repeated, such as sending an email? **Answer:** I write down in the database what's to be sent, with a unique key, and send it in a separate step that marks each entry as done. If I pass the key on to the mail service, it can also recognise duplicates.

### More questions, short answers

1. **ETL or ELT?** With ELT, raw data is loaded first and transformed inside the database.
2. **What's a watermark?** The point up to which the data has been processed successfully.
3. **What's an upsert?** Insert, or update if the key already exists.
4. **What's a DAG?** Steps with dependencies and without a circle.

## Quick revision

- Keep raw data, clean it in functions without side effects, load with an upsert.
- Reject bad rows with a reason, never silently.
- Watermark with overlap, stored at the end.
- Use a hash to skip what hasn't changed.
- Think about deleted data.
- Check quantity, completeness and freshness before the data goes live.

## Quick self-check

1. Your pipeline crashes after half of the rows. What has to be true so that you can simply start it again?
2. Why isn't it enough to be informed about errors?
3. `updated_at` has changed, but the hash hasn't. What do you do?

<details>
<summary>Answers</summary>

1. Loading uses an upsert (or replaces whole portions), and the watermark hasn't been moved yet.
2. If the job doesn't start at all, there's no error. You also have to check when it last succeeded.
3. Update the date, but don't embed the text again.

</details>

## Resources

- [PostgreSQL: INSERT ... ON CONFLICT](https://www.postgresql.org/docs/current/sql-insert.html): all details about upserts
- [dbt documentation](https://docs.getdbt.com/): transforming inside the database, with tests
- [Dagster documentation](https://docs.dagster.io/): a modern tool for pipelines

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Data pipelines.

**Previous:** [7: JSONB and pgvector](../topic_02_postgres_for_applications/07_jsonb_and_pgvector.md) · **Next:** [9: Spark, Kafka and NoSQL](09_spark_kafka_nosql.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2004_sql_and_data/topic_03_data_pipelines/08_etl_pipelines.md)*
