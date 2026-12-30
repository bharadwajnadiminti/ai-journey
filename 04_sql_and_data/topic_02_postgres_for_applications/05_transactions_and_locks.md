# 5: Transactions and locks

**[Topic 2: PostgreSQL for applications](../README.md#topic-2-postgresql-for-applications)** · **Sub-topic 5 of 9** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [4: Indexes and query plans](04_indexes_and_query_plans.md) · **Next:** [6: PostgreSQL from Python](06_postgres_from_python.md)

---

## Overview

A transaction turns several steps into one: either all of them happen, or none of them does. Locks make sure that people who change the same data at the same time don't get in each other's way.

**After this sub-topic you can**

- explain what a transaction guarantees
- recognise a race condition and prevent it
- say what isolation levels are for
- build operations that may safely run twice
- keep transactions short, especially around calls to a model

**Why an AI Engineer needs it:** agents don't only answer. They order, refund and book. The same request may arrive twice because a network connection broke. Token budgets are changed by many requests at the same time. Without these tools, amounts are paid twice, and limits are exceeded without anybody noticing.

## 1. All or nothing

If you want to try the examples of this sub-topic, create these small tables in your database `bot` first:

```sql
CREATE TABLE orders  (id int PRIMARY KEY, open_amount numeric(10,2) CHECK (open_amount >= 0));
CREATE TABLE refunds (order_id int REFERENCES orders (id), amount numeric(10,2));
CREATE TABLE budgets (user_id int PRIMARY KEY, used int, token_limit int, CHECK (used <= token_limit));
CREATE TABLE prompts (id int PRIMARY KEY, content text, version int);
CREATE TABLE jobs    (id int PRIMARY KEY, document_id int, status text,
                      created_at timestamptz DEFAULT now(), started_at timestamptz);

INSERT INTO orders  VALUES (4711, 100);
INSERT INTO budgets VALUES (1, 900, 1000);
INSERT INTO prompts VALUES (3, 'Answer politely.', 7);
INSERT INTO jobs (id, document_id, status) VALUES (1, 10, 'waiting'), (2, 11, 'waiting');
```

An agent gives a customer a refund. Two things have to happen: the refund is entered, and the open amount becomes smaller. If the program crashes in between, the books are wrong.

```sql
BEGIN;
INSERT INTO refunds (order_id, amount) VALUES (4711, 20);
UPDATE orders SET open_amount = open_amount - 20 WHERE id = 4711;
COMMIT;
```

Until `COMMIT`, nobody else sees anything of this. If something goes wrong, `ROLLBACK` takes everything back. If the connection breaks, the database does this by itself.

The guarantees are usually summed up as **ACID**:

| Letter | Meaning | In our example |
|---|---|---|
| Atomicity | All or nothing | No refund without a change in the open amount |
| Consistency | The rules hold afterwards | `CHECK (open_amount >= 0)` is still true |
| Isolation | Transactions running at the same time don't disturb each other | Nobody sees the state in the middle |
| Durability | What's been confirmed stays | Even after a power failure |

## 2. The lost update

User 1 has a budget of 1,000 tokens and has used 900. Two requests arrive at the same moment. Both read the value, add their own usage in Python, and write the result:

```mermaid
sequenceDiagram
    participant A as Request A (60 tokens)
    participant DB as Database
    participant B as Request B (80 tokens)
    A->>DB: read used
    DB-->>A: 900
    B->>DB: read used
    DB-->>B: 900
    A->>DB: write 960
    B->>DB: write 980
    Note over DB: 980 instead of 1,040
```

**How to read this diagram**

Two requests of the same user run at the same moment, A on the left and B on the right. In the middle is the database with the number of tokens used. Time runs from top to bottom.

1. **A reads:** 900.
2. **B reads:** also 900, because A hasn't written anything yet.
3. **A calculates 900 + 60 and writes 960.**
4. **B calculates 900 + 80 and writes 980.** It overwrites the 960.

It should be 1,040. The 60 tokens of A are lost. Neither request did anything wrong on its own. This is called a **race condition**: the result depends on who's faster. In a test with one user, it never happens. In production, it happens every day.

The gap is between reading and writing. All the solutions in the next section close it.

## 3. Three ways to prevent it

**Way 1: let the database calculate.** Read, check and write in a single command:

```sql
UPDATE budgets
SET used = used + 80
WHERE user_id = 1
  AND used + 80 <= token_limit
RETURNING used;
```

While the row is being changed, it's locked, and the second request waits for a moment. After that, it calculates with the new value. We tried it: the request with 60 tokens gets `960` back. The one with 80 tokens would go over the limit and gets **no row** back. So the program knows that the budget is used up. Prefer this way whenever the calculation can be written in SQL.

**Way 2: lock the row** if more complicated steps lie in between:

```sql
BEGIN;
SELECT * FROM budgets WHERE user_id = 1 FOR UPDATE;    -- others now wait for this row
-- check several rules in Python
UPDATE budgets SET used = 960 WHERE user_id = 1;
COMMIT;                                                -- the lock is released
```

This is called **pessimistic** locking, because you expect a collision.

**Way 3: a version number.** You remember which version you read, and only write if it's still the same:

```sql
UPDATE prompts
SET content = '...', version = version + 1
WHERE id = 3 AND version = 7;
```

If the command reports 0 changed rows, somebody was faster. Then load it again, and show the user the difference. This is called **optimistic** locking. It's suitable when a person thinks for minutes between reading and writing, because you can't lock a row for that long.

As a last protection, a rule in the table helps: `CHECK (used <= token_limit)`. Whatever a program does wrong, this can't be broken:

```text
CheckViolation: new row for relation "budgets" violates check constraint "budgets_check"
```

## 4. Isolation levels

How much does a transaction see of the others? This can be set:

| Level | What you see | Typical use |
|---|---|---|
| `READ COMMITTED` (default) | Each command sees what's been confirmed up to that moment | Almost everything |
| `REPEATABLE READ` | The whole transaction sees the state from its beginning | Reports from several queries that have to fit together |
| `SERIALIZABLE` | As if all transactions ran one after the other | Complicated rules over several rows |

With the two stricter levels, the database may stop a transaction instead of returning something wrong:

```text
SerializationFailure: could not serialize access due to concurrent update
```

This isn't a bug. It means "please try again". So whoever uses these levels needs a loop that repeats the **whole** transaction.

In PostgreSQL, readers don't block writers, and writers don't block readers. The database keeps several versions of a row for a while and shows everybody the right one. This is called **MVCC**. Old versions are cleaned up later by `VACUUM`, which usually runs automatically.

## 5. Deadlocks

Transaction A locks row 1 and wants row 2. Transaction B has locked row 2 and wants row 1. Both would wait for ever. PostgreSQL notices this after about a second and stops one of them with the message `deadlock detected`.

The solution is simple: **always lock in the same order**, for example by ascending ID. Then there can't be a circle.

```mermaid
flowchart LR
    A["transaction A<br/>holds row 1"] -->|"waits for row 2"| B["transaction B<br/>holds row 2"]
    B -->|"waits for row 1"| A
```

**How to read this diagram**

There are two transactions, and each one holds something that the other needs.

1. **Transaction A** has locked row 1 and now wants row 2.
2. **Transaction B** has locked row 2 and now wants row 1.
3. **Both wait,** and neither lets go of what it has. Without help, this would go on for ever.

PostgreSQL notices this after about a second and cancels one of the two with an error. Your code should then repeat the whole transaction.

The arrows form a circle, so nobody can go on. If everybody locks the rows in the same order, for example by ID, no circle can arise. Then B would also want row 1 first, would wait there without holding anything, and A could finish.

## 6. Idempotency: safe even when it runs twice

An agent calls the tool "refund". The answer takes too long, and the program tries again. But the first call had worked. The customer gets the money twice.

An operation is **idempotent** if running it again changes nothing any more. For this, every request gets its own key, and the table allows each key only once:

```sql
CREATE TABLE tool_calls (
    request_id text PRIMARY KEY,
    amount     numeric NOT NULL
);

INSERT INTO tool_calls (request_id, amount)
VALUES ('r-1', 20)
ON CONFLICT (request_id) DO NOTHING
RETURNING request_id;
```

The first time, `r-1` comes back, and the program carries out the refund in the same transaction. The second time, no row comes back, so it was already done, and the program returns the stored result.

The key has to be created **before** the first attempt and stay the same for all repetitions. If a new one were created every time, it wouldn't help.

```mermaid
sequenceDiagram
    participant A as agent
    participant S as refund service
    A->>S: refund, key abc
    S->>S: carries it out, stores abc
    S--xA: the answer gets lost
    A->>S: refund, key abc (again)
    S->>S: abc is already there
    S-->>A: the stored result, no second payment
```

**How to read this diagram**

An agent wants to refund money. Time runs from top to bottom.

1. **The agent sends the request with a key, `abc`.** It has thought up this key itself, and it stands for exactly this one refund.
2. **The service carries it out** and stores `abc` together with the result.
3. **The answer gets lost** on the way, for example because of a network fault. That's the arrow with the cross.
4. **The agent doesn't know whether it worked,** so it asks again, with the **same** key.
5. **The service sees that `abc` is already there.** It doesn't pay again, but returns the stored result.

Without the key, the customer would have received the money twice. The agent did the right thing when it tried again, because from its point of view, the first attempt had failed.

**Important:** create the key once per task and not once per attempt.

## 7. No call to a model inside a transaction

This is the most common mistake in AI applications:

```python
with db.transaction():
    history = load_history(conversation_id)
    reply = model.generate(history)          # takes 15 seconds!
    save_message(conversation_id, reply)
```

During these 15 seconds, the transaction keeps a connection and possibly locks. A database allows perhaps 100 connections. With 100 users at the same time, everything stands still, although the database has nothing to do.

It's better to do it in three parts:

```mermaid
flowchart LR
    A["Transaction 1<br/>store the question, load the history<br/>a few ms"] --> B["Call to the model<br/>without the database<br/>15 s"]
    B --> C["Transaction 2<br/>store the answer and the cost<br/>a few ms"]
```

**How to read this diagram**

Read it from left to right. There are two short transactions, and the long part lies in between.

1. **Transaction 1:** store the question and load the history. That takes a few milliseconds, and then the connection is free again.
2. **The call to the model:** 15 seconds. During this time, nothing is held in the database.
3. **Transaction 2:** store the answer and the cost. Again a few milliseconds.

If everything was in one transaction, a connection and perhaps some locks would be held for 15 seconds. With a pool of 10 connections, the eleventh user would already have to wait.

This means that in between, there's a question without an answer in the database. That's not a problem but honest: give the message a status such as `running`, `finished` or `failed`. If the program crashes, you can see what was left open.

## 8. The database as a queue

For background jobs, several workers should each get a different job. This pattern makes PostgreSQL a simple and reliable queue:

```sql
UPDATE jobs
SET status = 'running', started_at = now()
WHERE id = (
    SELECT id FROM jobs
    WHERE status = 'waiting'
    ORDER BY created_at
    LIMIT 1
    FOR UPDATE SKIP LOCKED
)
RETURNING id, document_id;
```

`SKIP LOCKED` means "if somebody else is already working on a row, take the next one". This works well up to some hundreds of jobs per second. After that, a real queue makes sense ([Background jobs and queues](../../05_fastapi/topic_03_ai_api_patterns/09_background_jobs_and_queues.md)).

```text
jobs                 worker A             worker B
1  waiting           takes 1, locked
2  waiting                                1 is locked: skip it, take 2
3  waiting           done with 1, takes 3

Without SKIP LOCKED, worker B would stand and wait for job 1.
```

**How to read this diagram**

On the left is a table with jobs, and next to it are two workers that both want something to do.

1. **Worker A takes job 1** and locks this row.
2. **Worker B also looks for a job.** Job 1 is locked. Because of `SKIP LOCKED`, it doesn't wait but skips it and takes job 2.
3. **Worker A is finished with job 1** and takes job 3.

So no job is done twice, and nobody stands around. If a worker crashes, its transaction ends, the lock disappears, and the job is free again for somebody else.

The last line shows what would happen without `SKIP LOCKED`: B would wait for job 1, and only find out afterwards that it's already done. Two workers would then be no faster than one.

## How an AI Engineer uses this

Every customer of your product has a monthly budget of tokens. Before the call, you don't know exactly how many tokens the answer will need. So you proceed in two steps, as with a deposit for a rental car:

1. **Reserve** before the call: the input tokens plus the maximum output. This uses way 1 from section 3. If no row comes back, the request is refused before it costs anything.
2. **Settle** after the call: the difference between reserved and really used is given back.

```sql
-- after the call: 2,000 were reserved, 1,350 were used
UPDATE budgets SET used = used - 2000 + 1350 WHERE user_id = 1;
```

If the call fails, the whole reservation is given back. If the program crashes in between, the reservation stays. A small job that runs every hour finds reservations that are older than ten minutes and releases them. With this, the budget can't be exceeded, even with 50 requests at the same moment.

## Common mistakes

- Reading a value, calculating in Python, writing it back.
- Calling a model or another service inside a transaction.
- Repeating an operation after a timeout without a key that prevents doing it twice.
- Forgetting `COMMIT` when testing by hand. The lock stays, and the application hangs.
- Catching an error inside a transaction and simply continuing. After an error, PostgreSQL accepts no more commands until `ROLLBACK`.

## Interview questions with answers

**Question 1: What's a race condition? Give an example and a solution.**

**Answer:** Two processes work on the same data at the same time, and the result depends on the order. Example: two requests read the budget 900, both add their own usage, and the second one overwrites the first. As a solution, I let the database calculate and check in one command: `UPDATE ... SET used = used + n WHERE used + n <= token_limit`. If more has to happen in between, I lock the row with `FOR UPDATE`.

**Why it matters:** Such mistakes don't show up in tests and are hard to find in production. So you have to think of them while designing.

**Real example:** A free plan with 10 images per day could be exceeded by sending 50 requests at once. All of them read "0 used".

**Follow-up:** Does a lock in Python help, such as `threading.Lock`? **Answer:** Only within a single process. In production, there are several processes on several servers. They only have the database, or Redis, in common.

---

**Question 2: How do you make sure that an agent doesn't pay out a refund twice?**

**Answer:** Every planned action gets a fixed key before it's carried out. The table of actions has a unique constraint on it. The action and the entry happen in the same transaction. If the same key arrives again, the stored result is returned. If an external payment service is involved, I pass the key on to it, because good services support this too.

**Why it matters:** Networks fail, and repetitions are normal. The question separates demos from systems that can be trusted with money.

**Real example:** After a timeout, an agent decided by itself to try the tool again. Thanks to the key, the second attempt had no effect.

**Follow-up:** What if the model creates a new call with slightly different values? **Answer:** Then a technical key isn't enough. I add a rule from the business side: at most one refund per order without the approval of a person.

### More questions, short answers

1. **What does ACID stand for?** Atomicity, consistency, isolation, durability.
2. **What does `FOR UPDATE SKIP LOCKED` do?** It locks rows and skips those that somebody else has already locked. Ideal for queues.
3. **How do you prevent deadlocks?** Always lock in the same order, and keep transactions short.
4. **Which isolation level is the default in PostgreSQL?** `READ COMMITTED`.

## Quick revision

| Problem | Solution |
|---|---|
| Several steps belong together | `BEGIN` ... `COMMIT` |
| Counters and budgets | Calculate in the `UPDATE`, condition in `WHERE`, `RETURNING` |
| Complicated check in between | `SELECT ... FOR UPDATE` |
| People editing at the same time | Version number |
| The request could arrive twice | Unique key with `ON CONFLICT DO NOTHING` |
| Several workers, one queue | `FOR UPDATE SKIP LOCKED` |
| Call to a model | Never inside a transaction |

## Quick self-check

1. Why is `used = 960`, calculated in Python, dangerous, and `used = used + 60` in SQL not?
2. An `UPDATE` with the condition `used + 80 <= token_limit` returns no row. What do you know?
3. Why shouldn't a transaction last 15 seconds?

<details>
<summary>Answers</summary>

1. In Python, you calculate with a value that may already be out of date. In SQL, the database uses the current value and locks the row while doing so.
2. The budget isn't sufficient (or the user doesn't exist).
3. It keeps a connection and locks. With many users, there are no free connections left, and others have to wait.

</details>

## Resources

- [PostgreSQL: transactions](https://www.postgresql.org/docs/current/tutorial-transactions.html): short introduction
- [PostgreSQL: transaction isolation](https://www.postgresql.org/docs/current/transaction-iso.html): the levels in detail
- [Stripe: idempotent requests](https://docs.stripe.com/api/idempotent_requests): how a payment service solves it

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of PostgreSQL for applications.

**Previous:** [4: Indexes and query plans](04_indexes_and_query_plans.md) · **Next:** [6: PostgreSQL from Python](06_postgres_from_python.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2004_sql_and_data/topic_02_postgres_for_applications/05_transactions_and_locks.md)*
