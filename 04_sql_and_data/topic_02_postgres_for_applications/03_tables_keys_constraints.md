# 3: Tables, keys and constraints

**[Topic 2: PostgreSQL for applications](../README.md#topic-2-postgresql-for-applications)** · **Sub-topic 3 of 9** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [2: CTEs and window functions](../topic_01_sql_queries/02_ctes_and_window_functions.md) · **Next:** [4: Indexes and query plans](04_indexes_and_query_plans.md)

---

## Overview

So far, you've worked with tables that somebody else designed. As an engineer, you design them yourself. Whatever you decide here stays for years, because moving data is much more work than changing code.

**After this sub-topic you can**

- choose suitable data types
- connect tables with primary and foreign keys
- let the database refuse wrong data
- explain normal forms with an example, and say when to depart from them
- design the tables for a chat application with an LLM

**Why an AI Engineer needs it:** an assistant stores users, conversations, messages, documents, feedback and costs. If the design is clean, you can answer questions about quality and cost later. If it isn't, exactly the information you need for an evaluation will be missing.

## 1. From the idea to the tables

Begin with the things that the application talks about, and ask two questions about each pair: how many B can belong to one A, and how many A to one B?

- A user has **many** conversations, and a conversation belongs to **one** user. The table `conversations` gets a column `user_id`.
- A conversation has **many** messages. `messages` gets `conversation_id`.
- An answer uses **many** passages, and a passage is used in **many** answers. That's many to many, and it needs a table of its own in between.

```mermaid
erDiagram
    users ||--o{ conversations : starts
    conversations ||--o{ messages : contains
    messages ||--o{ message_sources : uses
    chunks ||--o{ message_sources : "is used in"
    documents ||--o{ chunks : "is cut into"
    messages ||--o| feedback : receives
```

**How to read this diagram**

These are the tables of a chat application with a document search. Read each line like a sentence, from left to right.

1. **A user starts** no, one or many conversations.
2. **A conversation contains** many messages.
3. **A document is cut into** many chunks.
4. **A message uses** several chunks as sources, and a chunk is used in many messages. That's "many to many". A table can't do this directly, so there's `message_sources` in between. Each row there is one pair: this message used this chunk.
5. **A message receives** no feedback or one.

The table in the middle is the most valuable one for you. With it, you can answer questions such as "Which documents led to answers with bad feedback?". If you don't store this connection from the beginning, you can't find it out later.

## 2. Primary keys

Every table needs a column that identifies a row without doubt. There are two usual ways. If you want to type along, begin with a new, empty database, because some of these names already exist in `bot`:

```sql
CREATE DATABASE design;
\c design

CREATE TABLE documents (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title text NOT NULL
);

CREATE TABLE conversations (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id bigint NOT NULL
);
```

| | Running number (`bigint`) | UUID |
|---|---|---|
| Example | `4711` | `0197f3c2-9a41-7c3e-...` |
| Size | 8 bytes | 16 bytes |
| Can be guessed | Yes, 4712 is probably the next one | Practically not |
| Can be created outside the database | No | Yes |

If an ID appears in an address, such as `/conversations/4712`, running numbers invite people to try out the neighbouring ones. A UUID makes this harder. But it doesn't replace the check whether this user may see the conversation ([Roles, attributes and scopes](../../10_auth_and_ai_security/topic_02_authorization/06_rbac_abac_scopes.md)).

Random UUIDs are spread all over the index, which makes inserting slower in very large tables. Version 7 begins with the time and avoids this. PostgreSQL 18 and newer create it with `uuidv7()`.

Don't use anything as a key that can change, such as an email address. People change their address, and then you'd have to change it in ten tables.

## 3. Foreign keys

A foreign key says: this value must exist in another table.

```sql
CREATE TABLE messages (
    id              bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    conversation_id uuid NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role            text NOT NULL,
    content         text NOT NULL,
    created_at      timestamptz NOT NULL DEFAULT now()
);
```

If the program tries to store a message for a conversation that doesn't exist, the database refuses. Without the foreign key, there'd be a message without an owner, and you'd notice months later in a report.

`ON DELETE` says what happens when the conversation is deleted:

| Rule | Effect | Suitable for |
|---|---|---|
| `RESTRICT` or nothing | Deleting is refused as long as there are messages | Data that must not disappear by accident |
| `CASCADE` | The messages are deleted too | Parts that make no sense alone |
| `SET NULL` | The column becomes empty | Costs that should stay in the statistics |

If a user demands that their data be deleted, these rules decide whether really everything goes. Think about it when you create the table.

One thing PostgreSQL does **not** do: it doesn't create an index for the column with the foreign key. Without one, the whole table `messages` is searched for every deleted conversation. [4: Indexes and query plans](04_indexes_and_query_plans.md) shows how to add it.

```text
conversations                       messages
id   user                           id   conversation_id
1    asha      <------------------  11   1        fine
2    ben       <------------------  12   2        fine
                     refused  <---  13   99       conversation 99 doesn't exist
```

**How to read this diagram**

On the left are the conversations, and on the right the messages. Each message says in `conversation_id` which conversation it belongs to. The arrows check whether this conversation exists.

1. **Message 11 points to conversation 1.** It exists, so the database accepts it.
2. **Message 12 points to conversation 2.** Also fine.
3. **Message 13 points to conversation 99.** It doesn't exist, so the database refuses the row with an error.

Without the foreign key, message 13 would simply be stored. Nobody would notice until, months later, a report shows more messages than there should be.

It also works in the other direction: you can't delete conversation 1 as long as message 11 points to it, unless you've said with `ON DELETE CASCADE` that the messages should be deleted as well.

## 4. Data types that prevent mistakes

| Data | Type | Why not something else |
|---|---|---|
| Text | `text` | `varchar(255)` isn't faster in PostgreSQL. Use a `CHECK` if there's a real limit |
| Money, model costs | `numeric(12,6)` | `float` can't store many decimal numbers exactly, and over millions of rows the errors add up |
| Points in time | `timestamptz` | `timestamp` without a time zone can't be interpreted when servers and users are in different countries |
| Yes or no | `boolean` | Not `'Y'`/`'N'`, or somebody writes `'y'` |
| Flexible data | `jsonb` | See [7: JSONB and pgvector](07_jsonb_and_pgvector.md) |
| Embeddings | `vector(1024)` | Needs the extension pgvector |

`timestamptz` always stores UTC, and converts on display. This saves you nearly all trouble with time zones ([Dates and time zones](../../03_professional_python/topic_02_standard_library/07_dates_and_time_zones.md)).

## 5. Rules in the database

You can check in Python whether a rating is between 1 and 5. But there's also the import script, the admin who changes something by hand, and the second service that somebody builds next year. Rules in the database apply to all of them.

```sql
CREATE TABLE feedback (
    message_id bigint PRIMARY KEY REFERENCES messages(id) ON DELETE CASCADE,
    rating     smallint NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment    text CHECK (char_length(comment) <= 2000),
    created_at timestamptz NOT NULL DEFAULT now()
);

DROP TABLE documents;                  -- the simple one from section 2
CREATE TABLE documents (
    id       bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source   text NOT NULL,
    version  int  NOT NULL,
    status   text NOT NULL DEFAULT 'waiting'
             CHECK (status IN ('waiting', 'indexed', 'failed')),
    UNIQUE (source, version)
);
```

- `NOT NULL`: the value must be there. Make this your default. Allow `NULL` only if "unknown" has a meaning.
- `UNIQUE`: no value twice. Over two columns, it means that the **combination** must be unique.
- `CHECK`: any condition on the row.
- In `feedback`, `message_id` is both primary and foreign key. So each message can have at most one rating.

You should still check in the application as well. There you can write a friendly message, while the database only reports an error. The two complement each other.

## 6. Normal forms, without theory

"Normalising" means that **every fact is stored in exactly one place**. Look at this table:

```text
message_id | user_email       | department | model | price_per_1m
1          | asha@example.com | Support    | large | 5.00
2          | asha@example.com | Support    | small | 0.50
3          | asha@example.com | HR         | large | 5.00
```

In which department does Asha work? Rows 1 and 3 contradict each other. The department was stored with every message, and when Asha moved, only new rows were changed. This can't happen if the department is stored once, in `users`.

The three normal forms can be remembered like this:

1. **One value per field.** Not `tags = "hr,leave,2026"`, but a table with one row per tag (or an array or `jsonb`, if you know why).
2. **Everything depends on the whole key.** If the key is `(message_id, chunk_id)`, the title of the document doesn't belong here, because it depends only on the chunk.
3. **Nothing depends on another normal column.** The price depends on the model and not on the message, so it belongs in a table of models.

And now the exception, which is important for AI applications. In the table of calls, you **should** store the cost at the time of the call, although it could be calculated from the tokens and the price. Prices change. If you calculated it later, old bills would suddenly be different. This isn't a duplicate. It's a different fact: "what did this call cost **then**?"

Storing something twice on purpose for speed is called **denormalising**. Only do it when you've measured that you need it, because from then on, you're responsible for keeping both places the same.

```mermaid
flowchart LR
    subgraph A["before: the department stands in every row"]
        X["asha, HR, question 1<br/>ben, IT, question 2<br/>asha, Finance, question 3"]
    end
    subgraph B["after: every fact once"]
        U["users<br/>asha: HR<br/>ben: IT"] --- Q["questions<br/>1: asha<br/>2: ben<br/>3: asha"]
    end
    A --> B
```

**How to read this diagram**

Both boxes contain the same information. Pay attention to how often the department appears.

1. **Before:** it stands in every row. Asha is in HR in question 1 and in Finance in question 3. Which one is right? Nobody can tell from the table.
2. **After:** there are two tables. In `users`, there's exactly one row for Asha with one department. The questions only contain who asked.

If Asha moves, you change **one** row, and all the questions automatically have the new department, because they only point to her.

A contradiction isn't possible any more, because the fact is only stored in one place. That's the whole idea behind the normal forms.

**One exception:** if you need to know which department she was in **at that time**, for example for a bill, then store it with the question on purpose.

## 7. The tables for a chat application

Here's everything together. The first line deletes the small tables from the sections above:

```sql
DROP TABLE IF EXISTS feedback, messages, conversations;

CREATE TABLE users (
    id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email      text NOT NULL UNIQUE,
    department text,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE conversations (
    id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id    bigint NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title      text,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE messages (
    id              bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    conversation_id uuid NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role            text NOT NULL CHECK (role IN ('user', 'assistant', 'tool')),
    content         text NOT NULL,
    created_at      timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX messages_by_conversation ON messages (conversation_id, id);

CREATE TABLE llm_calls (
    id             bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    message_id     bigint REFERENCES messages(id) ON DELETE SET NULL,
    model          text NOT NULL,
    prompt_version text NOT NULL,
    input_tokens   int  NOT NULL CHECK (input_tokens >= 0),
    output_tokens  int  NOT NULL CHECK (output_tokens >= 0),
    cost_usd       numeric(12,6) NOT NULL,
    duration_ms    int  NOT NULL,
    status         text NOT NULL CHECK (status IN ('ok', 'error', 'cancelled')),
    created_at     timestamptz NOT NULL DEFAULT now()
);
```

Go through the decisions:

- `llm_calls` is separate from `messages`, because one answer can need several calls: one to rewrite the question, one for the answer, and one more after an error.
- `prompt_version` is there from the beginning. Without it, you can't find out later which prompt an answer came from.
- `status` includes `cancelled`, because cancelled answers also cost money.
- If a conversation is deleted, its messages go too. The costs stay, but without the reference (`SET NULL`), so that the monthly total is still right.

## How an AI Engineer uses this

Three months after the launch, the product team asks: "Which documents lead to bad answers?" With the tables above, you know the bad answers (`feedback`), but not the passages they were based on. This information existed when the answer was created, and nobody stored it.

So the table that connects answers and passages belongs in the first version:

```sql
CREATE TABLE message_sources (
    message_id bigint NOT NULL REFERENCES messages(id) ON DELETE CASCADE,
    chunk_id   bigint NOT NULL,
    position   smallint NOT NULL,
    score      real NOT NULL,
    PRIMARY KEY (message_id, chunk_id)
);
```

Now the question is a normal query with two joins. Generally, for every answer, store what you'd need to **create it again**: the question, the version of the prompt, the model, the passages and the settings. [Tracing and monitoring](../../08_evals_and_observability/topic_03_evals_in_production/08_tracing_and_monitoring.md) continues from here.

## Common mistakes

- Storing money as `float`, and time without a time zone.
- Leaving out foreign keys "because the application takes care of it".
- A column `data` of the type `jsonb` that contains everything. Then the database can't check anything any more.
- Several values in one text field, separated by commas.
- Really deleting everything at once, without thinking about which data must be kept. Or the other way round: only setting a flag `deleted = true`, although the user has a right to deletion.

## Interview questions with answers

**Question 1: Design the tables for a chatbot. What do you pay attention to?**

**Answer:** I start with users, conversations and messages, connected by foreign keys. I store calls to models separately, because one answer can need several of them, with tokens, cost, duration, model and prompt version. For RAG, I store which passages were used, and for quality, the feedback. The most frequent query is "load the messages of a conversation in order", so I create an index on conversation and ID.

**Why it matters:** The question shows whether you think about operation and evaluation or only about displaying the chat.

**Real example:** Because the prompt version was stored, a team could show that the bad ratings of one week all belonged to version 12.

**Follow-up:** Where would you store the raw answers of the provider? **Answer:** In object storage or in a `jsonb` column with a limited lifetime. They're large, may contain personal data, and are only needed to search for errors.

---

**Question 2: When do you depart from normalisation?**

**Answer:** In two cases. First, when a value has to be frozen at a point in time, such as the price of a call or the address on an invoice. That's a separate fact. Second, for speed, when measurements show that a frequent query is too slow and an index doesn't help. Then I store, for example, the number of messages directly in the conversation, and make sure that both are changed in the same transaction.

**Why it matters:** "Always normalise" and "joins are slow" are both wrong as a rule. The reason is what counts.

**Real example:** The list of conversations showed the last message of each one. With 200 conversations per page, this was slow. A column `last_message_at` in `conversations` solved it.

**Follow-up:** What's the danger? **Answer:** That the two places drift apart. So there has to be exactly one function that changes both, and a check from time to time that compares them.

### More questions, short answers

1. **What does a foreign key guarantee?** That the row it refers to exists.
2. **Why `numeric` for money?** It calculates exactly in the decimal system.
3. **Why `timestamptz`?** It's a clear point in time, no matter where the server is.
4. **How do you represent many to many?** With a table in between that has two foreign keys.

## Quick revision

- For every pair of things: how many of one belong to one of the other?
- Keys never change. Use a number inside, and a UUID where it's visible outside.
- `NOT NULL`, `UNIQUE`, `CHECK` and foreign keys protect the data from every program.
- Every fact in one place. Values at a point in time are facts of their own.
- For every AI answer: prompt version, model, passages, tokens, cost, status.

## Quick self-check

1. Why does the price of a call belong in the call, although it's also in the list of prices?
2. What happens to the messages with `ON DELETE CASCADE` when the conversation is deleted?
3. A document can have several tags, and a tag belongs to several documents. Which tables do you need?

<details>
<summary>Answers</summary>

1. Because prices change. The call has to say what it cost at that time.
2. They're deleted as well.
3. `documents`, `tags` and `document_tags` with the two foreign keys as a common primary key.

</details>

## Resources

- [PostgreSQL: constraints](https://www.postgresql.org/docs/current/ddl-constraints.html): all kinds with examples
- [PostgreSQL: data types](https://www.postgresql.org/docs/current/datatype.html): the complete list
- [Don't Do This](https://wiki.postgresql.org/wiki/Don%27t_Do_This): typical mistakes, collected by the community

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of PostgreSQL for applications.

**Previous:** [2: CTEs and window functions](../topic_01_sql_queries/02_ctes_and_window_functions.md) · **Next:** [4: Indexes and query plans](04_indexes_and_query_plans.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2004_sql_and_data/topic_02_postgres_for_applications/03_tables_keys_constraints.md)*
