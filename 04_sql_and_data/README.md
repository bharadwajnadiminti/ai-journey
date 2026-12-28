# SQL and databases

**Subject 4 of 17** · [All subjects](../README.md)

Builds on experience with SQL and adds what applications need.

You already write SQL for analysis. Topic 1 refreshes this quickly and goes a little further. The new part is Topic 2: how an application uses a database, with many users at the same time, and with code that has to work every time.

**What you need:** PostgreSQL 16 or newer. The easiest ways are the [installer for Windows](https://www.postgresql.org/download/windows/), which includes the tool pgAdmin and the command `psql`, or a free database at a provider such as Neon or Supabase. With Docker, it's a single command, which comes in [Containers and images](../11_docker_and_cicd/topic_01_docker/01_docker_basics.md).

## Topics

| Topic | Sub-topics | Exercises |
|---|---|---|
| [1. SQL for analysis](#topic-1-sql-for-analysis) | 1 to 2 | [5 exercises](topic_01_sql_queries/exercises/tasks.md) |
| [2. PostgreSQL for applications](#topic-2-postgresql-for-applications) | 3 to 7 | [5 exercises](topic_02_postgres_for_applications/exercises/tasks.md) |
| [3. Data pipelines](#topic-3-data-pipelines) | 8 to 9 | [5 exercises](topic_03_data_pipelines/exercises/tasks.md) |

## Topic 1: SQL for analysis

| Sub-topic | What's inside |
|---|---|
| [1. Joins, grouping and subqueries](topic_01_sql_queries/01_joins_and_grouping.md) | Join types, duplicated rows, HAVING, NULL, EXISTS |
| [2. CTEs and window functions](topic_01_sql_queries/02_ctes_and_window_functions.md) | Queries in steps, ranking, running totals, latest row per group, recursion |

**Exercises:** [tasks for SQL for analysis](topic_01_sql_queries/exercises/tasks.md)

## Topic 2: PostgreSQL for applications

| Sub-topic | What's inside |
|---|---|
| [3. Tables, keys and constraints](topic_02_postgres_for_applications/03_tables_keys_constraints.md) | Data types, primary and foreign keys, normal forms, a schema for a chat application |
| [4. Indexes and query plans](topic_02_postgres_for_applications/04_indexes_and_query_plans.md) | B-tree, multi-column indexes, EXPLAIN ANALYZE, finding slow queries |
| [5. Transactions and locks](topic_02_postgres_for_applications/05_transactions_and_locks.md) | ACID, isolation levels, race conditions, locks, idempotent writes |
| [6. PostgreSQL from Python](topic_02_postgres_for_applications/06_postgres_from_python.md) | psycopg, parameters and SQL injection, connection pools, SQLAlchemy, migrations |
| [7. JSONB and pgvector](topic_02_postgres_for_applications/07_jsonb_and_pgvector.md) | Flexible fields, vector columns, similarity search with filters |

**Exercises:** [tasks for PostgreSQL for applications](topic_02_postgres_for_applications/exercises/tasks.md)

## Topic 3: Data pipelines

| Sub-topic | What's inside |
|---|---|
| [8. ETL pipelines](topic_03_data_pipelines/08_etl_pipelines.md) | Extract, clean, load, incremental runs, upserts, data quality checks |
| [9. Spark, Kafka and NoSQL](topic_03_data_pipelines/09_spark_kafka_nosql.md) | What they are for, when PostgreSQL is enough, how to explain them |

**Exercises:** [tasks for Data pipelines](topic_03_data_pipelines/exercises/tasks.md)
