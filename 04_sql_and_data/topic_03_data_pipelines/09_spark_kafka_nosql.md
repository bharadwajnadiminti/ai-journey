# 9: Spark, Kafka and NoSQL

**[Topic 3: Data pipelines](../README.md#topic-3-data-pipelines)** · **Sub-topic 9 of 9** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [8: ETL pipelines](08_etl_pipelines.md) · **Next:** [HTTP methods and status codes (APIs with FastAPI)](../../05_fastapi/topic_01_http_and_rest/01_http_methods_and_status_codes.md)

---

## Overview

Spark, Kafka, MongoDB, Snowflake: these names appear in many job advertisements. You don't have to master all of them. But you should know which problem each one solves, when you'd need it, and when PostgreSQL is enough. That's what this sub-topic is about.

**After this sub-topic you can**

- explain what Spark is for, and from what amount of data it makes sense
- describe Kafka and distinguish it from a normal queue
- classify the kinds of NoSQL databases
- tell a data warehouse from an application database
- give reasons for a choice in an interview

**Why an AI Engineer needs it:** in larger companies, your data comes from these systems. You have to be able to talk to data engineers, and to say in a design interview why you do **not** need a tool.

## 1. The most important question first: how much data is it?

| Amount | What's usually enough |
|---|---|
| Up to some 10 GB | Pandas, or better Polars or DuckDB, on one computer |
| Up to about 1 TB in an application | PostgreSQL with good indexes and partitions |
| Hundreds of GB for analysis | A data warehouse such as BigQuery, Snowflake or Redshift |
| Many TB, complicated processing | Spark |
| Many thousands of events per second, several receivers | Kafka |

Most AI projects in companies are in the first two rows. All the text of a company with 10,000 employees often fits on one laptop. A common mistake in interviews is to answer every question with the largest tool.

**DuckDB** is worth a closer look. It's a database without a server that runs inside your Python program and queries files directly with SQL:

```sql
SELECT model, count(*) AS calls, sum(cost_usd) AS cost
FROM 'logs/2026-05-*.parquet'
GROUP BY model;
```

For analysing logs and evaluation results, it's often the simplest solution.

## 2. Row or column storage

An application database such as PostgreSQL stores complete rows next to each other. That's ideal for "give me conversation 4711". A **data warehouse** stores columns next to each other. That's ideal for "average duration over 500 million rows", because only this one column has to be read.

```text
Rows:     [1, asha, 0.0105, 2400] [2, ben, 0.0010, 650] ...
Columns:  [1, 2, ...]  [asha, ben, ...]  [0.0105, 0.0010, ...]  [2400, 650, ...]
```

**How to read this diagram**

The same table is stored on the disk in two different ways.

1. **By row:** everything about call 1 is next to each other, then everything about call 2. If you want to show a single call completely, that's one short read.
2. **By column:** first all the IDs, then all the names, then all the costs. If you want the sum of the costs, only the third block is read, and the rest is skipped.

With 100 million rows and 50 columns, the second way reads only a fiftieth of the data for such a sum. Similar values also lie next to each other, so they can be compressed better.

That's why there are two kinds of databases. PostgreSQL stores by row and is right for your application. A warehouse such as BigQuery, and files in the Parquet format, store by column and are right for analyses.

| | Application database (OLTP) | Data warehouse (OLAP) |
|---|---|---|
| Typical query | One customer, one order | Totals over years |
| Writing | Many small changes | Large portions |
| Examples | PostgreSQL, MySQL | Snowflake, BigQuery, Redshift, ClickHouse |

The file format **Parquet** also stores columns, compressed. For logs and datasets, it's much smaller and faster than CSV, and it keeps the types.

Don't run heavy reports on the database of your application. One query over a whole year can make the chat slow for everybody. Copy the data into a warehouse, or use a read replica.

## 3. Spark

Spark divides large amounts of data over many computers. Each one processes its part, and at the end, the results are combined.

```mermaid
flowchart LR
    F["5 TB of files<br/>in S3"] --> D["Driver<br/>plans the work"]
    D --> W1["Worker 1<br/>part 1"]
    D --> W2["Worker 2<br/>part 2"]
    D --> W3["Worker 3<br/>part 3"]
    W1 --> R["Result"]
    W2 --> R
    W3 --> R
```

**How to read this diagram**

On the left are 5 TB of files, far too much for one computer. Follow the arrows to the right.

1. **The driver** is the computer on which your program runs. It doesn't calculate itself. It plans which files each worker gets.
2. **The workers** calculate at the same time. Each one only reads its own part. With ten times as many workers, it takes about a tenth of the time.
3. **The result** is put together from the partial results.

It gets slow when the workers have to exchange data with each other, for example with `groupBy`: all the rows of a user have to get to the same worker. This is called a **shuffle**, and it's the first thing to look for when a job takes too long.

**And be careful with `collect()`:** it brings all the data to the driver, which isn't made for that.

The code looks similar to Pandas:

```python
from pyspark.sql import functions as F

calls = spark.read.parquet("s3://logs/llm_calls/")
(
    calls.filter(F.col("status") == "ok")
    .groupBy("model")
    .agg(F.count("*").alias("calls"), F.sum("cost_usd").alias("cost"))
    .write.parquet("s3://reports/cost_per_model/")
)
```

Two ideas are asked about in interviews:

- **Lazy evaluation.** `filter` and `groupBy` don't calculate anything yet. Spark only makes a plan. The work begins with an action such as `write` or `count`. This lets it optimise everything as a whole, for example by reading only the columns that are needed.
- **Shuffle.** For `groupBy` and `join`, all rows with the same key have to get to the same computer. The data travels through the network, and that's nearly always the slowest part. If one key is much more frequent than the others, one worker has much more to do than the rest. This is called **skew**.

In AI projects, Spark is used to clean huge collections of text, for example training data, or to embed hundreds of millions of documents. Databricks offers it as a service.

## 4. Kafka

With a normal queue, a message is delivered to **one** receiver and then deleted. Kafka is more like a **log**: events are appended at the end and stay there, for days or for ever. Every receiver remembers for itself how far it has read.

```mermaid
flowchart LR
    P["Application<br/>'answer created'"] --> K["Topic: answers<br/>1 | 2 | 3 | 4 | 5 | 6"]
    K -->|"has read up to 6"| A["Billing"]
    K -->|"has read up to 5"| B["Quality check<br/>with an LLM judge"]
    K -->|"has read up to 2"| C["Warehouse"]
```

**How to read this diagram**

In the middle is a topic. That's a list to which something is only ever added at the end. The numbers are the messages.

1. **The application on the left** writes "answer created" and doesn't care who reads it.
2. **Billing** is up to date and has read as far as 6.
3. **The quality check** calls a model each time, so it's a bit slower and is at 5.
4. **The warehouse** is only at 2. Perhaps it's only loaded once an hour.

Each reader remembers its own position. Reading doesn't delete anything. So the slow one doesn't hold up the fast one, and a new reader can start from the beginning.

With a direct call, it would be different: the application would have to wait for all three, and if the warehouse was down, the user wouldn't get an answer.

This has three consequences:

- Several teams use the same event independently of each other. The application doesn't have to know them.
- A new receiver can start at the beginning and process everything that's already there.
- After a mistake, you go back and process it again.

A topic is divided into **partitions**, so that several receivers can work side by side. The order is only guaranteed within one partition. So everything that must stay in order (all events of one conversation, for example) gets the same key and ends up in the same partition.

| | Queue (SQS, RabbitMQ) | Log (Kafka, Kinesis) |
|---|---|---|
| After reading | Gone | Stays |
| Receivers per message | One | As many as you like |
| Suitable for | Jobs: "embed this document" | Events: "this has happened" |
| Effort | Low | High |

For the background jobs of an AI application, a queue is nearly always enough. Kafka makes sense if many systems need the same stream, or if there are very many events.

## 5. NoSQL

"NoSQL" is a collective term for very different databases:

| Kind | Examples | Data | Good for |
|---|---|---|---|
| Key and value | Redis, DynamoDB | One value per key | Sessions, caches, limits, chat histories |
| Documents | MongoDB, Firestore | JSON documents | Content whose structure varies |
| Wide columns | Cassandra, ScyllaDB | Very many rows, divided over many computers | Time series, very many writes |
| Graphs | Neo4j | Nodes and connections | Networks, "who knows whom", GraphRAG |
| Search | OpenSearch, Elasticsearch | Texts with an index | Full text search, logs |
| Vectors | Qdrant, Pinecone, Weaviate | Embeddings | Similarity search |

What they have in common: they give up something that PostgreSQL offers, such as joins, transactions over several tables or fixed rules. In return, they're better at one thing, or can be spread over many computers more easily.

There's one important difference in the way of thinking. In SQL, you design the tables according to the **things**, and later you can ask any question. In DynamoDB or Cassandra, you design according to the **queries**. You have to know in advance how the data will be read. An additional question later can mean a new table. [Amazon DynamoDB](../../12_aws/topic_03_serverless_applications/12_dynamodb.md) shows this with an example.

And a common misunderstanding: "NoSQL has no schema." It does have one. It's just that it's in the code of all the programs that read the data, instead of in the database.

## 6. How to decide

1. Start with PostgreSQL. It can do relations, JSON, full text and vectors, and nearly everybody knows it.
2. Add Redis if you need a cache, limits or short-lived data ([Caching with Redis](../../05_fastapi/topic_03_ai_api_patterns/10_redis_caching.md)).
3. Add object storage (S3) for files.
4. Add something else only when you can name a measured problem that these three don't solve.

Every additional system has to be operated, backed up, secured, updated and understood. Data that's in two systems can contradict itself. This price is rarely mentioned in the advertising.

## How an AI Engineer uses this

In a system design interview, you're asked: "Our assistant has 2 million users. Every answer should be billed, checked for quality and analysed. What does the flow of data look like?"

A good answer begins with numbers. 2 million users with 5 answers per day are 10 million events per day, or about 120 per second, with peaks of perhaps 500. That's a lot, but not enormous.

- The application writes messages to **PostgreSQL**, divided by month.
- For every answer, it sends the event "answer created". Three teams want to use it: billing, quality and analysis. That speaks for a **log** such as Kafka or Kinesis. If there were only one receiver, a queue would be enough.
- The quality check takes a sample of 1 percent and has an LLM rate it. Checking everything would cost too much.
- Every hour, the events are stored as **Parquet** in S3 and queried from there with a **warehouse** (Athena or Redshift, for example).
- **Spark** isn't needed. 10 million rows per day can be processed by a warehouse without any trouble.

The last sentence is the most important one. You've shown that you know Spark, and that you know when to leave it out.

## Common mistakes

- Choosing a tool because a big company uses it. They have a thousand times more data.
- Reports on the production database.
- Kafka for a queue with one receiver.
- A document database, because "the structure isn't clear yet". `jsonb` in PostgreSQL solves this as well, without a second system.
- Treating Spark like Pandas and collecting the whole result on one computer with `.collect()`.

## Interview questions with answers

**Question 1: What's the difference between Kafka and a queue such as SQS?**

**Answer:** A queue distributes jobs. Each message goes to one receiver and is then deleted. Kafka is a log in which events stay. Any number of receivers read it independently, and can also go back. For jobs, I take a queue. For events that several systems need, I take a log.

**Why it matters:** Both are described as "messaging", and people who mix them up build too much or too little.

**Real example:** Embedding documents is a job: a queue. "User has rated an answer" interests analysis, alerts and training data: a log.

**Follow-up:** How do you guarantee the order in Kafka? **Answer:** Only within a partition. I use the conversation ID as the key, so that all events of one conversation are in the same partition.

---

**Question 2: When would you choose NoSQL instead of PostgreSQL?**

**Answer:** If I have a specific reason. DynamoDB, if I know the queries exactly, need very stable response times and don't want to operate a server. Redis for short-lived data. A graph database if the questions go over many connections. "Flexible data" alone isn't a reason, because `jsonb` can do that too.

**Why it matters:** The question checks whether you can weigh things up. There's no right answer without the requirements.

**Real example:** A chat application on AWS Lambda stored its history in DynamoDB, because it was always read by conversation ID, and hundreds of Lambda copies would have needed too many connections to PostgreSQL.

**Follow-up:** What did the team give up for it? **Answer:** Simple reports. "Which users wrote the most messages last month?" isn't a normal query there. For this, they copied the data to S3 every night.

### More questions, short answers

1. **What's a shuffle in Spark?** Data is redistributed between the computers so that the same keys end up together. Usually the slowest step.
2. **Why is a warehouse fast at totals?** It stores columns next to each other and reads only those it needs.
3. **What's Parquet?** A compressed file format that stores columns, with types.
4. **What's skew?** One key has far more data than the others, and one worker becomes the bottleneck.

## Quick revision

- Start with PostgreSQL, Redis and S3. Anything else needs a measured reason.
- Spark: many TB, divided over many computers.
- Kafka: a log for events with several receivers.
- Queue: jobs with one receiver each.
- Warehouse: totals over very many rows.
- NoSQL: designed for known queries, and you give something up for it.

## Quick self-check

1. You have 20 GB of log files and want to know the cost per day. What do you use?
2. Two teams want to process the same events, one of them only from next month on, but including the old ones. Queue or log?
3. Why does "NoSQL needs no schema" lead to problems?

<details>
<summary>Answers</summary>

1. DuckDB or Polars on one computer, or a warehouse if one is there anyway. Not Spark.
2. A log. The events stay and can be read from the beginning by each team.
3. Every program that reads the data has assumptions about its structure. If nobody checks them, the mistakes appear when reading, far away from their cause.

</details>

## Resources

- [DuckDB documentation](https://duckdb.org/docs/): querying files with SQL
- [Apache Spark: quick start](https://spark.apache.org/docs/latest/quick-start.html): the first steps
- [Apache Kafka: introduction](https://kafka.apache.org/intro): the idea of the log, well explained

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Data pipelines.

**Previous:** [8: ETL pipelines](08_etl_pipelines.md) · **Next:** [HTTP methods and status codes (APIs with FastAPI)](../../05_fastapi/topic_01_http_and_rest/01_http_methods_and_status_codes.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2004_sql_and_data/topic_03_data_pipelines/09_spark_kafka_nosql.md)*
