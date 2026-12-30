# 6: PostgreSQL from Python

**[Topic 2: PostgreSQL for applications](../README.md#topic-2-postgresql-for-applications)** · **Sub-topic 6 of 9** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [5: Transactions and locks](05_transactions_and_locks.md) · **Next:** [7: JSONB and pgvector](07_jsonb_and_pgvector.md)

---

## Overview

Now you connect the database with Python. There are two common ways: write SQL yourself with **psycopg**, or work with classes and **SQLAlchemy**. You should know both, and above all know how not to open the door to attackers.

**After this sub-topic you can**

- run queries from Python with parameters
- explain and prevent SQL injection
- use a connection pool, and say how large it should be
- read and write simple SQLAlchemy models
- change the structure of a database with migrations

**Why an AI Engineer needs it:** nearly every AI service stores something. And with text-to-SQL, it's even a language model that writes the queries. Then you need to know exactly what may be allowed.

## 1. The first query

```shell
uv add "psycopg[binary,pool]"
```

```python
import psycopg
from psycopg.rows import dict_row

URL = "postgresql://postgres@localhost:5432/bot"     # in real life: from the environment

with psycopg.connect(URL, row_factory=dict_row) as conn:
    row = conn.execute(
        "INSERT INTO messages (conversation_id, role, content) "
        "VALUES (%s, %s, %s) RETURNING id",
        (10, "user", "How many days of leave?"),
    ).fetchone()
    print(row)                                       # {'id': 1}
```

The parts:

- The address contains the user, the computer, the port and the name of the database. The password belongs in the environment ([Environments, uv and logging](../../01_python_basics/topic_05_environments_and_debugging/18_environments_uv_logging.md)).
- `row_factory=dict_row` returns every row as a dict. Without it, you'd get a tuple.
- `%s` is a placeholder. The values come separately, as a second argument.
- The `with` block is a transaction. If it ends normally, there's a `COMMIT`. If there's an error, there's a `ROLLBACK`.

Several rows, and a list as a parameter:

```python
with psycopg.connect(URL, row_factory=dict_row) as conn:
    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO messages (conversation_id, role, content) VALUES (%s, %s, %s)",
            [(10, "assistant", "24 days."), (10, "user", "And sick leave?")],
        )

    history = conn.execute(
        "SELECT role, content FROM messages WHERE conversation_id = %s ORDER BY id", (10,)
    ).fetchall()
    print(history)
    # [{'role': 'user', 'content': 'How many days of leave?'},
    #  {'role': 'assistant', 'content': '24 days.'}, {'role': 'user', 'content': 'And sick leave?'}]

    some = conn.execute("SELECT id FROM messages WHERE id = ANY(%s)", ([1, 3],)).fetchall()
```

Two small traps: a single parameter needs a comma, `(10,)`, because `(10)` is just a number. And for lists, use `= ANY(%s)` instead of `IN (%s)`.

For very large amounts of data (from about ten thousand rows), `COPY` is many times faster than `INSERT`. psycopg offers it with `cur.copy(...)`.

## 2. SQL injection

What happens if you build the query with an f-string?

```python
question = "x' OR '1'='1"                    # typed in by a user

bad = conn.execute(f"SELECT * FROM messages WHERE content = '{question}'").fetchall()
good = conn.execute("SELECT * FROM messages WHERE content = %s", (question,)).fetchall()
print(len(bad), len(good))                   # 3 0
```

The first query returns **all** messages, including those of other users. The input has become part of the command:

```sql
SELECT * FROM messages WHERE content = 'x' OR '1'='1'
```

In the second one, the command and the value travel separately. The database treats the value purely as text, whatever it contains. This isn't a matter of forbidden characters. It's a fundamental separation.

The rule: **never put a value into SQL with an f-string, `+` or `.format()`.** Not even if it "surely" comes from your own system.

Names of tables and columns can't be parameters. If a user may choose the sorting, use a fixed list:

```python
ALLOWED = {"newest": "created_at DESC", "oldest": "created_at", "expensive": "cost_usd DESC"}

def order_clause(choice: str) -> str:
    if choice not in ALLOWED:
        raise ValueError(f"unknown order: {choice}")
    return ALLOWED[choice]

print(order_clause("newest"))        # created_at DESC
```

What comes from the user is only the key of the dict. The text for the SQL command comes from you.

```mermaid
flowchart TB
    I["input: ' OR true --"] --> A["f-string:<br/>input becomes part of the command"]
    I --> B["parameter %s:<br/>command and value travel separately"]
    A --> C["database runs it<br/>all rows of all users"]
    B --> D["database looks for this exact text<br/>no rows"]
```

**How to read this diagram**

A user enters a text that's really an attack: `' OR true --`. There are two ways it can go.

1. **Left way, f-string:** the input is inserted into the SQL text. The quote at the beginning closes your string, and after that comes `OR true`. So the condition is now always true. The `--` turns the rest into a comment. The database can't know that this part comes from outside, and it returns all rows of all users.
2. **Right way, parameter `%s`:** the command and the value are sent separately. The database first understands the command, and only then does it insert the value, as pure text. It looks for a user whose name is literally `' OR true --`, and finds nobody.

**Remember:** never build SQL with an f-string if any part of it comes from outside. That's also true for SQL that a model has written.

## 3. Connection pools

Opening a connection takes several milliseconds, and every connection uses memory in the database. If every request opened its own, a server with many users would collapse. A **pool** keeps some connections open and lends them out:

```python
from psycopg_pool import ConnectionPool

pool = ConnectionPool(URL, min_size=2, max_size=10, open=True)

def load_history(conversation_id: int) -> list:
    with pool.connection() as conn:                      # borrow
        return conn.execute(
            "SELECT role, content FROM messages WHERE conversation_id = %s ORDER BY id",
            (conversation_id,),
        ).fetchall()                                     # returned at the end of the block
```

How large should it be? Count over all processes: 4 servers with 4 processes each and `max_size=10` can open 160 connections. PostgreSQL allows 100 by default. So the eleventh server might be the one that brings down the whole application. If you need more, a program such as **PgBouncer** goes in between and shares few real connections among many clients. This is essential with AWS Lambda, where hundreds of copies can start at the same time.

If all connections are lent out, the next request waits. If you see `PoolTimeout`, somebody is usually holding on to a connection for too long, for example during a call to a model ([why that's a problem](05_transactions_and_locks.md#7-no-call-to-a-model-inside-a-transaction)). A bigger pool only hides this.

```mermaid
flowchart LR
    R["200 requests"] --> P["pool with 10<br/>open connections"]
    P -->|"borrow"| D[("PostgreSQL")]
    D -->|"give back"| P
    P -.->|"all in use: wait a moment"| R
```

**How to read this diagram**

On the left are 200 requests, in the middle is the pool, and on the right is the database.

1. **The pool holds 10 connections open** all the time. Opening one takes noticeable time, so this isn't done for each request.
2. **A request borrows a connection,** runs its query in a few milliseconds and gives it back. After that, the next one gets it. So 10 connections are enough for many more requests.
3. **The dotted arrow:** if all 10 are in use, the next request waits for a moment.

Without a pool, 200 requests would open 200 connections. PostgreSQL allows about 100 by default, and the rest would get an error.

**The typical mistake in AI applications:** somebody borrows a connection and then calls the model, which takes 15 seconds. During this time, the connection is blocked. After 10 such requests, everything stands still, although the database has nothing to do.

## 4. SQLAlchemy: classes instead of SQL

**SQLAlchemy** is an **ORM**: a tool that connects classes with tables. You describe the table as a class and work with objects:

```python
from datetime import datetime
from sqlalchemy import ForeignKey, create_engine, func, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship, selectinload

class Base(DeclarativeBase):
    pass

class Conversation(Base):
    __tablename__ = "conversations"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str | None]                                   # may be NULL
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    messages: Mapped[list["Message"]] = relationship(
        back_populates="conversation", order_by="Message.id", cascade="all, delete-orphan"
    )

class Message(Base):
    __tablename__ = "messages"
    id: Mapped[int] = mapped_column(primary_key=True)
    conversation_id: Mapped[int] = mapped_column(
        ForeignKey("conversations.id", ondelete="CASCADE"), index=True
    )
    role: Mapped[str]
    content: Mapped[str]
    conversation: Mapped[Conversation] = relationship(back_populates="messages")

engine = create_engine("postgresql+psycopg://postgres@localhost:5432/bot")
```

Storing and reading:

```python
with Session(engine) as session:
    chat = Conversation(title="Leave", messages=[
        Message(role="user", content="How many days?"),
        Message(role="assistant", content="24."),
    ])
    session.add(chat)
    session.commit()

    query = (
        select(Conversation)
        .where(Conversation.title.ilike("%lea%"))
        .options(selectinload(Conversation.messages))
    )
    for conversation in session.scalars(query):
        print(conversation.title, [m.content for m in conversation.messages])
        # Leave ['How many days?', '24.']
```

You set no foreign key by hand here. SQLAlchemy knows the relationship and fills in `conversation_id`. The values are passed as parameters, so injection isn't possible.

`selectinload` is important. Without it, SQLAlchemy only loads the messages when you access `conversation.messages`, with one more query for each conversation. That's the N+1 problem from [finding slow queries](04_indexes_and_query_plans.md#7-finding-the-slow-queries). Switch on `create_engine(..., echo=True)` while you develop. It prints every query, and you see at once when there are too many.

| | SQL with psycopg | SQLAlchemy |
|---|---|---|
| Simple storing and loading | More typing | Short |
| Reports, window functions, vector search | Clear and direct | Possible, but often harder to read |
| You see what the database does | Always | Only with `echo` or experience |
| Changes in the structure | By hand | With Alembic, partly automatic |

Many teams mix them: the ORM for everyday things, and SQL through `session.execute(text("..."), {...})` for the difficult queries.

## 5. Migrations

The structure of the database changes with the program. Today you need the column `prompt_version`. On your laptop, you could simply type `ALTER TABLE`. But then production, the test system and your colleagues don't have it.

A **migration** is a small file that contains one change, and it's in Git. The tool **Alembic** remembers in the database which ones have already been carried out.

```shell
uv add alembic
uv run alembic init migrations
uv run alembic revision --autogenerate -m "add prompt version"
uv run alembic upgrade head
```

```python
def upgrade() -> None:
    op.add_column("messages", sa.Column("prompt_version", sa.String(), nullable=True))

def downgrade() -> None:
    op.drop_column("messages", "prompt_version")
```

`--autogenerate` compares your classes with the database and writes a suggestion. **Always read it.** If you rename a column, Alembic sees "one deleted, one added", and the data would be gone.

During a release, the old and the new version of your program run at the same time for a short while. So change the structure in small steps that both can live with:

1. Add the new column, with `NULL` allowed.
2. Release the program that writes both the old and the new column.
3. Fill in the old rows, in small portions.
4. Release the program that only uses the new column.
5. Delete the old column.

This takes several releases, but nobody notices anything. If you did everything in one step, the old version would crash in the meantime.

```mermaid
flowchart LR
    A["change the class"] --> B["create a migration<br/>and read it"] --> C["test database"] --> D["commit together<br/>with the code"] --> E["production:<br/>same file, same steps"]
```

**How to read this diagram**

You need a new column. Read from left to right how it gets safely into production.

1. **Change the class** in your Python code.
2. **Create a migration and read it.** A tool such as Alembic compares the class with the database and writes a file with the steps. It can be wrong: if you rename a column, it sometimes suggests deleting the old one and creating a new one. Then all the data would be gone.
3. **Try it on a test database.**
4. **Commit it together with the code,** because the two belong together.
5. **Production:** the same file is run there, with the same steps.

The point is the word "same" at the end. Nobody types an `ALTER TABLE` into the production database by hand. Otherwise, nobody knows after half a year why the two databases look different.

## 6. When a model writes SQL

In a text-to-SQL feature, a model turns "Which customers had the most complaints in May?" into a query. Parameters don't help here, because the whole command comes from outside. So the protection has to be in the database:

- A **database user of its own** that may only read, and only certain tables or views:

```sql
CREATE ROLE assistant LOGIN PASSWORD '...';
GRANT USAGE ON SCHEMA reporting TO assistant;
GRANT SELECT ON ALL TABLES IN SCHEMA reporting TO assistant;
ALTER ROLE assistant SET statement_timeout = '5s';
ALTER ROLE assistant SET default_transaction_read_only = on;
```

- A time limit, as in the fourth line, because a model can also write a query that joins everything with everything.
- A `LIMIT` that your program adds.
- Row-level security if every user may only see their own rows ([Separating customers](../../10_auth_and_ai_security/topic_02_authorization/07_multi_tenant_isolation.md)).

"The prompt says that it should only write SELECT" isn't a protection. It's a wish. The rights in the database are the protection.

## How an AI Engineer uses this

In a project, it's worth keeping all queries in one place. The rest of the program doesn't know that there's a PostgreSQL behind it:

```python
from dataclasses import dataclass
from typing import Protocol

@dataclass(frozen=True)
class StoredMessage:
    role: str
    content: str

class MessageStore(Protocol):
    def add(self, conversation_id: int, message: StoredMessage) -> None: ...
    def history(self, conversation_id: int, limit: int) -> list[StoredMessage]: ...

class InMemoryStore:
    """Used in tests. The real one runs SQL and has the same two methods."""
    def __init__(self):
        self._data: dict[int, list[StoredMessage]] = {}

    def add(self, conversation_id, message):
        self._data.setdefault(conversation_id, []).append(message)

    def history(self, conversation_id, limit):
        return self._data.get(conversation_id, [])[-limit:]

store = InMemoryStore()
store.add(10, StoredMessage("user", "How many days of leave?"))
store.add(10, StoredMessage("assistant", "24 days."))
print(store.history(10, limit=1))     # [StoredMessage(role='assistant', content='24 days.')]
```

This has two benefits. Most tests run without a database and are fast. And if a query is too slow, you know exactly where to look. For the queries themselves, you still need a few tests against a real PostgreSQL, because an in-memory replacement can't tell you whether your SQL is right.

## Common mistakes

- Building SQL with f-strings.
- Opening a new connection for every request.
- Holding a connection while waiting for a model.
- Loading everything with `SELECT *` and filtering in Python.
- Changing the structure in production by hand.
- Accessing relationships in a loop without `selectinload`.

## Interview questions with answers

**Question 1: What's SQL injection, and how do you prevent it?**

**Answer:** Input from outside becomes part of the SQL command and changes its meaning, for example so that it returns all rows. I prevent it with parameters: the command and the values are sent separately, so a value can never become a command. For names of columns that can't be a parameter, I use a fixed list of allowed values. In addition, the database user of the application has only the rights that it needs.

**Why it matters:** The mistake has been known for more than twenty years and still appears in new code, often through a quick f-string.

**Real example:** A search field in an internal tool was built with an f-string, "because only employees use it". Through it, everyone could read the salary table.

**Follow-up:** What's different when an LLM writes the query? **Answer:** Then the whole command is untrusted. Parameters aren't enough. I use a user with read-only rights on selected views, a time limit, a limit on rows, and row-level security.

---

**Question 2: Your application reports "too many connections". What do you do?**

**Answer:** I look at who is holding the connections, with `pg_stat_activity`. If many are in the state "idle in transaction", the program doesn't end its transactions, or it does something slow in between, such as a call to a model. I repair this first. Then I check the calculation: servers times processes times pool size. If that's necessary, I put PgBouncer in between.

**Why it matters:** The obvious reaction is to raise the limit. This needs more memory, and it hides the real cause.

**Real example:** After the introduction of streaming, each connection was held for the duration of the answer, on average 12 seconds. The solution was to give it back before the call and take a new one afterwards.

**Follow-up:** Why is this particularly noticeable with Lambda? **Answer:** Every running copy has its own connection. With 500 copies at the same time, there are 500 connections. For this, there's RDS Proxy or PgBouncer.

### More questions, short answers

1. **What's an ORM?** A tool that connects classes with tables and creates the SQL.
2. **What's a migration?** A change to the structure as a file in Git, with an order.
3. **What does `selectinload` prevent?** One query per object, the N+1 problem.
4. **Why `(10,)` and not `(10)`?** Only the comma makes it a tuple.

## Quick revision

- Values always as parameters: `execute("... WHERE id = %s", (value,))`.
- Names of columns only from a fixed list.
- One pool per process. Calculate the total over all processes.
- Borrow connections briefly, and never during a call to a model.
- ORM for everyday things, SQL for the difficult ones.
- Structure only with migrations, in small steps that fit with the old version.
- SQL from a model: read-only user, time limit, selected views.

## Quick self-check

1. What's wrong with `conn.execute(f"SELECT * FROM users WHERE name = '{name}'")`?
2. 3 servers with 8 processes each and a pool of 5: how many connections can be open?
3. You rename a column. Why is a single migration risky?

<details>
<summary>Answers</summary>

1. `name` can change the command. Right: `conn.execute("SELECT * FROM users WHERE name = %s", (name,))`.
2. 120. That's more than the 100 that PostgreSQL allows by default.
3. During the release, the old version of the program is still running and looks for the old name.

</details>

## Resources

- [psycopg documentation](https://www.psycopg.org/psycopg3/docs/): connections, parameters, pool
- [SQLAlchemy tutorial](https://docs.sqlalchemy.org/en/20/tutorial/): the official introduction
- [Alembic tutorial](https://alembic.sqlalchemy.org/en/latest/tutorial.html): the first migration
- [OWASP: SQL injection prevention](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html): with examples in many languages

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of PostgreSQL for applications.

**Previous:** [5: Transactions and locks](05_transactions_and_locks.md) · **Next:** [7: JSONB and pgvector](07_jsonb_and_pgvector.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2004_sql_and_data/topic_02_postgres_for_applications/06_postgres_from_python.md)*
