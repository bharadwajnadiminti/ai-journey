# 3: Databases at scale

**[Topic 1: Building blocks](../README.md#topic-1-building-blocks)** · **Sub-topic 3 of 11** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [2: Scaling and load balancing](02_scaling_and_load_balancing.md) · **Next:** [4: Caching strategies](04_caching_strategies.md)

---

## Overview

Servers are easy to multiply. Databases aren't, because they remember something. In this sub-topic, you learn the steps from one PostgreSQL to a distributed system, what you give up at each step, and why most applications never need the last step.

**After this sub-topic you can**

- decide between relational and other databases, with reasons
- explain replication and its delay
- explain sharding and choose a good key
- explain CAP and consistency with an example
- estimate when one database is no longer enough

**Why an AI Engineer needs it:** chat histories, traces, vectors and usage data grow quickly. And "SQL or NoSQL?" is asked in every design interview.

## 1. Which kind?

| Kind | Strong in | Example | In AI systems |
|---|---|---|---|
| Relational | Relations, transactions, any query | PostgreSQL | Users, documents, rights, jobs |
| Key-value | Extremely quick by key | Redis, DynamoDB | Sessions, limits, cache |
| Document | Flexible structure per entry | MongoDB | Different kinds of content |
| Column store | Evaluating billions of rows | ClickHouse, BigQuery | Traces, usage, analyses |
| Search | Text, filters, ranking | OpenSearch | Hybrid search |
| Vector | Similarity | Qdrant, pgvector | RAG |

**Begin with PostgreSQL.** It can do relations, JSON, full-text search and vectors ([JSONB and pgvector](../../04_sql_and_data/topic_02_postgres_for_applications/07_jsonb_and_pgvector.md)), and copes with hundreds of GB. Each additional database means: a backup, monitoring, access rights, and the question of what applies when the two contradict each other.

A reason for something else is a **number** or an **access pattern**, not a fashion: "50,000 write operations per second, always by user ID" is a reason for DynamoDB. "It's more scalable" isn't.

## 2. The ladder

```mermaid
flowchart TD
    A["1. Indexes and better queries"] --> B["2. Bigger server"]
    B --> C["3. Cache in front"]
    C --> D["4. Read replicas"]
    D --> E["5. Move out large, simple data<br/>traces, files, vectors"]
    E --> F["6. Partition tables"]
    F --> G["7. Sharding"]
```

**How to read this diagram**

Your database is getting too slow. Go down the ladder one step at a time, and stop as soon as it's fast enough.

1. **Indexes and better queries:** costs nothing and often makes it 100 times faster.
2. **A bigger server:** a click and a higher bill.
3. **A cache in front.**
4. **Read replicas:** copies for reading.
5. **Move out large, simple data,** such as traces.
6. **Partition tables.**
7. **Sharding:** several databases, each with a part of the data.

In an interview, many people jump straight to number 7, because it sounds impressive. But it makes everything more difficult: queries across all the customers, transactions, backups. If you name the ladder and say why you stop at a certain step, that's the better answer.

Each step costs more than the previous one. Most products stop at 4. Step 1 is described in [Indexes and query plans](../../04_sql_and_data/topic_02_postgres_for_applications/04_indexes_and_query_plans.md).

```python
def growth(chats_per_day, messages, bytes_per_message, days=365):
    rows = chats_per_day * messages
    return round(rows / 86_400, 1), round(rows * days / 1e6), round(rows * days * bytes_per_message / 1e9)

for chats in (1_000, 100_000, 5_000_000):
    per_second, millions, gb = growth(chats, 8, 2_000)
    print(f"{chats:9,} chats a day: {per_second:6} writes/s, {millions:6,} million rows and {gb:7,} GB a year")
```

```text
    1,000 chats a day:    0.1 writes/s,      3 million rows and       6 GB a year
  100,000 chats a day:    9.3 writes/s,    292 million rows and     584 GB a year
5,000,000 chats a day:  463.0 writes/s, 14,600 million rows and  29,200 GB a year
```

100,000 chats a day: 9 write operations per second. One server doesn't even notice that. 600 GB a year is more the issue: old chats have to be moved out.

## 3. Replication

One server writes (**primary**), copies follow (**replicas**). This gives you two things: protection against failure, and more reading power.

```mermaid
flowchart LR
    A["API"] -->|"writes"| P[("Primary")]
    P -->|"log, a few ms later"| R1[("Replica 1")]
    P -->|"log"| R2[("Replica 2")]
    A -->|"reads"| R1
    A -->|"reads"| R2
```

**How to read this diagram**

There's one database for writing and two copies for reading. Follow the arrows from the API.

1. **Everything that's written goes to the primary.** There's only one, so there are no contradictions.
2. **The primary sends its log to the replicas,** and they carry out the same changes a few milliseconds later.
3. **Everything that's read is divided** among the replicas.

So you can only scale reading in this way. If your problem is a lot of **writing**, it doesn't help.

There's a typical mistake: the user saves something, the page loads again, and the change isn't there. They wrote to the primary, but read from a replica that's 50 milliseconds behind. So read from the primary right after writing.

- **Asynchronous** (usual): the primary doesn't wait. Fast, but replicas lag behind, and if it fails, the last moments can be lost.
- **Synchronous**: a write operation only counts when a replica has it. Safe, but slower.

The classic problem is **reading your own writes**:

```python
import random

class Cluster:
    def __init__(self, lag): self.primary, self.log, self.lag = {}, [], lag
    def write(self, key, value, now):
        self.primary[key] = value; self.log.append((now, key, value))
        return now                                                                    # position in the log
    def read_replica(self, key, now):
        return next((v for t, k, v in reversed(self.log) if k == key and t + self.lag <= now), None)

rng, stale, fixed = random.Random(0), 0, 0
c = Cluster(lag=0.2)
for i in range(1000):
    now = i * 10.0
    c.write("title", i, now)
    later = now + rng.expovariate(2.0)                         # the user loads the page again, on average after half a second
    stale += c.read_replica("title", later) != i
    value = c.primary["title"] if later - now < 1.0 else c.read_replica("title", later)      # 1 second long from the primary
    fixed += value != i
print(f"old value seen: {stale / 10:.1f}% | with the rule 'after writing, read from the primary for 1 s': {fixed / 10:.1f}%")
```

```text
old value seen: 32.4% | with the rule 'after writing, read from the primary for 1 s': 0.0%
```

"I've saved it, and it's gone!" The user reloads and it's there. This is one of the most annoying mistakes, because it never occurs in development. Solutions: read from the primary for a short time after writing, or read your own data always there.

A replica is **not a backup**. A `DELETE` without `WHERE` is on all replicas 5 milliseconds later. You also need backups with a point in time, and you have to have practised restoring them.

## 4. Partitioning

A table with 2 billion rows is divided **within the same database**, for example one part per month:

```sql
CREATE TABLE messages (id bigint, tenant_id int, created_at timestamptz, body text) PARTITION BY RANGE (created_at);
CREATE TABLE messages_2025_12 PARTITION OF messages FOR VALUES FROM ('2025-12-01') TO ('2026-01-01');
CREATE TABLE messages_2026_12 PARTITION OF messages FOR VALUES FROM ('2026-12-01') TO ('2027-01-01');
DROP TABLE messages_2025_12;          -- deleting a month takes milliseconds instead of hours
```

Queries with a time limit only look into the suitable part. It's a cheap step with a great effect for everything that's sorted by time: messages, traces, logs.

```text
table messages, one database
  [ 2026_10 ][ 2026_11 ][ 2026_12 ]

"messages since 5 December"      only looks into [ 2026_12 ]
"delete everything from October" throws away     [ 2026_10 ] as a whole
```

**How to read this diagram**

The table with the messages is divided into months, but it still lies in one single database. For your program, it's still one table.

1. **"Messages since 5 December":** the database knows that they can only be in December. It doesn't even look at the other months.
2. **"Delete everything from October":** the whole part is thrown away. That takes a moment. In a normal table, millions of rows would have to be deleted one by one, and that can take hours.

It only helps if your queries contain the month. If you search for "all messages of Asha" without a date, every single part is searched, and that's even slower than before.

So choose the division by what your queries nearly always contain, and by what you delete at some point.

## 5. Sharding

If one server is no longer enough for **writing**, the data are distributed across several. The question is by which key.

```python
import hashlib
from collections import Counter

rng = random.Random(1)
tenants = [f"t{i}" for i in range(500)]
weights = [1 / (i + 1) for i in range(500)]                                           # a few large customers, many small ones
rows = [(rng.choices(tenants, weights)[0], f"c{rng.randrange(200_000)}") for _ in range(50_000)]
def shard(text, n=8): return int(hashlib.md5(text.encode()).hexdigest(), 16) % n

for name, key in (("by customer company", lambda r: r[0]), ("by conversation", lambda r: r[1]), ("company + conversation", lambda r: r[0] + r[1])):
    counts = Counter(shard(key(r)) for r in rows)
    print(f"{name:23} fullest shard {max(counts.values()) / (len(rows) / 8):.2f} times the average")
print("all rows of one company are on", len({shard(r[1]) for r in rows if r[0] == "t0"}), "shards when distributed by conversation")
```

```text
by customer company     fullest shard 2.16 times the average
by conversation         fullest shard 1.03 times the average
company + conversation  fullest shard 1.01 times the average
all rows of one company are on 8 shards when distributed by conversation
```

There's the dilemma:

- **By company**: everything belonging to a company is together, so queries and transactions are easy. But a large customer makes one shard hot.
- **By conversation**: evenly distributed. But "all conversations of this company" has to ask all 8 shards.

The key should fit the **most frequent query**. Often: by company, and the very largest customers get their own shard.

**Adding a shard** is also a problem. With `hash % 8`, nearly everything has to move at 9:

```python
import bisect

keys = [f"c{i}" for i in range(20_000)]
def ring(nodes, points=100):
    r = sorted((int(hashlib.md5(f"{n}-{p}".encode()).hexdigest(), 16), n) for n in range(nodes) for p in range(points))
    hashes = [h for h, _ in r]
    return lambda k: r[bisect.bisect(hashes, int(hashlib.md5(k.encode()).hexdigest(), 16)) % len(r)][1]

print("modulo  8 -> 9:", f"{sum(shard(k, 8) != shard(k, 9) for k in keys) / len(keys):.0%} have to move")
before, after = ring(8), ring(9)
print("ring    8 -> 9:", f"{sum(before(k) != after(k) for k in keys) / len(keys):.0%} have to move")
```

```text
modulo  8 -> 9: 89% have to move
ring    8 -> 9: 12% have to move
```

**Consistent hashing**: servers and keys lie on a ring, and each key belongs to the next server. A new one only takes over its share. This is what DynamoDB, Cassandra and many caches do.

The price of sharding: joins across shards, transactions across shards, unique numbers, moving, backups. That's why it's the last step. And that's why one takes ready-made solutions (Citus, Aurora Limitless, DynamoDB), if it's really necessary.

```mermaid
flowchart TB
    subgraph A["key: company"]
        K1["large company"] --> S1["shard 1: overloaded"]
        K2["ten small ones"] --> S2["shard 2: bored"]
    end
    subgraph B["key: conversation"]
        L1["every company"] --> T1["shard 1: half full"]
        L1 --> T2["shard 2: half full"]
        Q["all conversations of one company?"] -.->|"ask every shard"| T1
        Q -.-> T2
    end
```

**How to read this diagram**

The data are divided among two databases. The key decides who goes where. The two boxes compare two keys.

1. **Upper box, by company:** a single large company fills up shard 1. The ten small ones on shard 2 hardly cause any work. So you've got two databases, and still one of them is overloaded.
2. **Lower box, by conversation:** the conversations of each company are spread evenly. Both are half full.
3. **The dotted arrows are the price:** if you want to see all the conversations of one company, you have to ask every shard and put the results together.

There's no key without a disadvantage. So ask which query is the most frequent. This one should only have to go to a single shard.

Think about it carefully, because changing the key later means moving all the data.

## 6. CAP and consistency

Two data centres, and the connection between them breaks. A user writes in A, another reads in B. There are only two possibilities:

- **Consistent**: B refuses to answer, because it might be out of date.
- **Available**: B answers, possibly with the old value.

That's **CAP**: with a **P**artition of the network, you have to choose between **C**onsistency and **A**vailability. Without a break, you can have both, but even then, there's a choice between speed and consistency.

The right choice depends on the data, not on the whole system:

| Data | What matters | Why |
|---|---|---|
| Account balance, stock | Consistency | Paying twice is worse than an error message |
| Rights | Consistency | A withdrawn right has to apply |
| Chat history | One's own writes visible | Everything else may lag |
| Likes, statistics | Availability | Nobody notices 3 seconds |
| Search index | Eventually | A new document may appear after a minute |

**Eventual consistency**: if nobody writes any more, all copies will be the same at some point. Ask how long "at some point" is, and whether anybody notices.

```mermaid
flowchart LR
    U1["Asha writes<br/>new value"] --> A[("data centre A<br/>new")]
    A -. "connection broken" .- B[("data centre B<br/>old")]
    U2["Ben reads"] --> B
    B -->|"consistent"| X["no answer:<br/>might be out of date"]
    B -->|"available"| Y["the old value"]
```

**How to read this diagram**

There are two data centres, and the connection between them is broken. Asha has just written a new value in A. Ben reads in B.

B only knows the old value, and it knows that the connection is broken. Now it has to decide:

1. **Consistent:** it gives no answer, because it might be out of date. Ben sees an error.
2. **Available:** it gives the old value. Ben gets an answer, but a wrong one.

There's no third way. That's the whole CAP theorem: **when** the connection is broken, you have to choose.

What's right depends on the data. With an account balance, an error is better than a wrong number. With the number of likes, the old value is better than an error. You can also decide this separately for each type of data.

## 7. Several databases without contradictions

RAG systems usually have two: documents in PostgreSQL and vectors in a vector database. If the second write operation fails, they contradict each other.

The **outbox** pattern: in one transaction, write the data **and** a row "to do: update the index". A worker processes these rows, as often as necessary:

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("CREATE TABLE documents(id INTEGER PRIMARY KEY, text); CREATE TABLE outbox(id INTEGER PRIMARY KEY, document_id, done DEFAULT 0);")
vectors, attempts = {}, 0

def save(text):
    with db:                                                       # both or neither
        i = db.execute("INSERT INTO documents(text) VALUES (?)", (text,)).lastrowid
        db.execute("INSERT INTO outbox(document_id) VALUES (?)", (i,))

def worker():
    global attempts
    for row, doc in db.execute("SELECT id, document_id FROM outbox WHERE done = 0").fetchall():
        attempts += 1
        if attempts in (2, 3): continue                            # the vector database isn't reachable
        vectors[doc] = "vector of " + db.execute("SELECT text FROM documents WHERE id = ?", (doc,)).fetchone()[0]     # repeatable
        with db: db.execute("UPDATE outbox SET done = 1 WHERE id = ?", (row,))

for text in ("a", "b", "c"): save(text)
worker(); print("after the first run :", sorted(vectors))
worker(); print("after the second run:", sorted(vectors))
```

```text
after the first run : [1]
after the second run: [1, 2, 3]
```

PostgreSQL is the **truth**, the vector database is derived from it and can be rebuilt at any time. For each piece of information, clarify which system decides.

```mermaid
flowchart LR
    S["save a document"] --> T
    subgraph T["one transaction in PostgreSQL"]
        D["document"]
        O["outbox: update the index"]
    end
    O --> W["worker, repeats<br/>until it works"] --> V[("vector database")]
```

**How to read this diagram**

You save a document in PostgreSQL, and the vector database should know about it as well. If your program crashes in between, one has it, and the other doesn't.

1. **In one single transaction,** two things are written: the document itself, and a note in the table `outbox`: "update the index". Either both are there or neither.
2. **A worker reads the notes** and writes to the vector database.
3. **If that fails, it repeats it** until it works. The note is only ticked off after that.

So nothing can be forgotten. The index is a few seconds behind, but it always catches up.

Because of the repetition, the same thing can arrive twice. So write in such a way that this does no harm, with a fixed ID that overwrites the old entry.

## How an AI Engineer uses this

Your assistant stores every trace in PostgreSQL: prompt, answer, chunks, times. After five months, 1.4 TB, and the ordinary pages are slow, because the backup and the cleaning up of the database hardly keep up.

A colleague suggests sharding. You look first at what takes up the space: 1.3 TB are `traces.payload`, large JSON texts. They're written once, hardly ever read, and never changed. Users, documents and conversations are 60 GB.

The solution isn't sharding but **moving out** (step 5):

1. New traces: the payload compressed into S3, the numbers (duration, costs, release) into ClickHouse for evaluations.
2. In PostgreSQL, only the ID and the address remain.
3. The old ones are moved in the background, month by month.
4. Partitions per month, and after 90 days they're deleted automatically. The data protection officer is pleased too.

PostgreSQL is back to 60 GB on half as large a server. The evaluation "costs per function per day" takes 0.3 seconds instead of 4 minutes.

## Common mistakes

- NoSQL "because of scaling" with 10 write operations per second.
- Forgetting the delay of the replicas.
- Taking a replica for a backup.
- Sharding before indexes, cache and moving out have been tried.
- A key that makes one shard hot.
- Writing to two databases without an outbox.

## Interview questions with answers

**Question 1: SQL or NoSQL?**

**Answer:** I decide by access patterns. Relational is my starting point: relations, transactions, any query, and PostgreSQL manages thousands of operations per second and hundreds of GB. A key-value or document database fits if the access is always by the same key, the write load is very high, or if the structure differs greatly. In return, I give up joins and flexible queries, and have to know the queries in advance. For evaluating billions of rows, a column store. Often it's a combination, with one system that holds the truth.

**Why it matters:** They want to hear reasons from the requirements. "NoSQL is faster" is a warning sign.

**Real example:** Users, rights and documents in PostgreSQL, limits and sessions in Redis, traces in ClickHouse.

**Follow-up:** Does PostgreSQL scale for writing? **Answer:** Vertically very far, tens of thousands of operations per second with batches. Beyond that, partitioning, moving out, and only then sharding.

---

**Question 2: Explain sharding, and how you choose the key.**

**Answer:** The data are distributed over several databases, each one holds a part. The key determines which. A good key distributes evenly, is contained in the most frequent queries so that only one shard has to be asked, and never changes. For a B2B product, mostly the customer company, with special treatment for very large ones. For a chat with end customers, the user ID. With consistent hashing, only a small part has to move when a shard is added. The disadvantages are joins and transactions across shards, so I first use up all the other steps.

**Why it matters:** The classic. The trade-off between even distribution and queries within one shard is the core.

**Real example:** With distribution by date, all writes landed on the shard of today. The other eleven were bored.

**Follow-up:** What do you do with a hot shard? **Answer:** Move the large customer to their own shard, or add a second part to the key, for example company plus a number from 0 to 9.

### More questions, short answers

1. **What does CAP say?** If the network breaks, one has to choose between consistency and availability.
2. **What's replication lag?** The time until a change has arrived at the replica.
3. **What's the outbox pattern?** Data and the follow-up task in one transaction, a worker carries out the task.
4. **Partitioning or sharding?** Partitioning divides within one database, sharding across several.

## Quick revision

```text
index -> bigger -> cache -> replicas -> move out -> partition -> shard
```

- PostgreSQL first, others with a reason.
- Read your own writes from the primary.
- A replica isn't a backup.
- Shard key: even, in the query, unchanging.
- One system holds the truth, the others follow by outbox.

## Quick self-check

1. A user changes their name, and still sees the old one after reloading. What's the cause?
2. You shard chat messages by date. What happens?
3. Where do you accept eventual consistency: when withdrawing a right or when updating the search index?

<details>
<summary>Answers</summary>

1. The page reads from a replica that lags behind.
2. All new messages go to the same shard: today's. It's overloaded.
3. For the search index. A withdrawn right has to apply immediately.

</details>

## Resources

- [Designing Data-Intensive Applications](https://dataintensive.net/): **the** book on this subject
- [PostgreSQL: table partitioning](https://www.postgresql.org/docs/current/ddl-partitioning.html): all the rules
- [Jepsen: consistency models](https://jepsen.io/consistency): exact terms with a map

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Building blocks.

**Previous:** [2: Scaling and load balancing](02_scaling_and_load_balancing.md) · **Next:** [4: Caching strategies](04_caching_strategies.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2015_system_design/topic_01_building_blocks/03_databases_at_scale.md)*
