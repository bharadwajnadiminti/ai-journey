# SQL and databases

**Subject 4 of 17** · [All subjects](../README.md)

The data of almost every application is in a database, and an AI feature reads and writes there too.

**Where to start:** if you've never written SQL, or only a little, begin with [0: SQL from zero](topic_01_sql_queries/00_sql_from_zero.md). It shows how to install PostgreSQL, and it leads from the first table to the first evaluation. If `SELECT`, `WHERE` and `GROUP BY` are familiar to you, start with [1: Joins, grouping and subqueries](topic_01_sql_queries/01_joins_and_grouping.md).

Topic 1 is about questions to the data. Topic 2 is about something else: how an application uses a database, with many users at the same time, and with code that has to work every time.

**What you need:** PostgreSQL 16 or newer. [The start page](topic_01_sql_queries/00_sql_from_zero.md#2-installing-postgresql) shows how to install it on Windows, Mac and Linux, and which free databases there are in the browser. With Docker, it's a single command, which comes in [Containers and images](../11_docker_and_cicd/topic_01_docker/01_docker_basics.md).

## Topics

| Topic | Sub-topics | Exercises |
|---|---|---|
| [1. SQL for analysis](#topic-1-sql-for-analysis) | 0 to 2 | [5 exercises](topic_01_sql_queries/exercises/tasks.md) |
| [2. PostgreSQL for applications](#topic-2-postgresql-for-applications) | 3 to 7 | [5 exercises](topic_02_postgres_for_applications/exercises/tasks.md) |
| [3. Data pipelines](#topic-3-data-pipelines) | 8 to 9 | [5 exercises](topic_03_data_pipelines/exercises/tasks.md) |

## Topic 1: SQL for analysis

| Sub-topic | What's inside | First round |
|---|---|---|
| [0. SQL from zero](topic_01_sql_queries/00_sql_from_zero.md) | What a table is, installing PostgreSQL, and the first queries: SELECT, WHERE, ORDER BY, counting, INSERT and UPDATE | core |
| [1. Joins, grouping and subqueries](topic_01_sql_queries/01_joins_and_grouping.md) | Join types, duplicated rows, HAVING, NULL, EXISTS | core |
| [2. CTEs and window functions](topic_01_sql_queries/02_ctes_and_window_functions.md) | Queries in steps, ranking, running totals, latest row per group, recursion | later |

**Exercises:** [tasks for SQL for analysis](topic_01_sql_queries/exercises/tasks.md)

## Topic 2: PostgreSQL for applications

| Sub-topic | What's inside | First round |
|---|---|---|
| [3. Tables, keys and constraints](topic_02_postgres_for_applications/03_tables_keys_constraints.md) | Data types, primary and foreign keys, normal forms, a schema for a chat application | core |
| [4. Indexes and query plans](topic_02_postgres_for_applications/04_indexes_and_query_plans.md) | B-tree, multi-column indexes, EXPLAIN ANALYZE, finding slow queries | later |
| [5. Transactions and locks](topic_02_postgres_for_applications/05_transactions_and_locks.md) | ACID, isolation levels, race conditions, locks, idempotent writes | later |
| [6. PostgreSQL from Python](topic_02_postgres_for_applications/06_postgres_from_python.md) | psycopg, parameters and SQL injection, connection pools, SQLAlchemy, migrations | core |
| [7. JSONB and pgvector](topic_02_postgres_for_applications/07_jsonb_and_pgvector.md) | Flexible fields, vector columns, similarity search with filters | core |

**Exercises:** [tasks for PostgreSQL for applications](topic_02_postgres_for_applications/exercises/tasks.md)

## Topic 3: Data pipelines

| Sub-topic | What's inside | First round |
|---|---|---|
| [8. ETL pipelines](topic_03_data_pipelines/08_etl_pipelines.md) | Extract, clean, load, incremental runs, upserts, data quality checks | later |
| [9. Spark, Kafka and NoSQL](topic_03_data_pipelines/09_spark_kafka_nosql.md) | What they are for, when PostgreSQL is enough, how to explain them | later |

**Exercises:** [tasks for Data pipelines](topic_03_data_pipelines/exercises/tasks.md)
