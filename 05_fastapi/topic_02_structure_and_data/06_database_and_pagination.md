# 6: Database and pagination

**[Topic 2: Structure, data and tests](../README.md#topic-2-structure-data-and-tests)** · **Sub-topic 6 of 11** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [5: Dependencies and project structure](05_dependencies_and_structure.md) · **Next:** [7: Testing APIs](07_testing_apis.md)

---

## Overview

Now the API gets a memory. You connect it with a database, build the usual operations for creating, reading, changing and deleting, and return long lists in pages.

**After this sub-topic you can**

- provide a database session per request
- write the four basic operations so that they're safe
- explain why page numbers become slow and wrong with large lists
- implement paging with a cursor
- make sure that users only see their own data

**Why an AI Engineer needs it:** histories of conversations, documents and evaluation runs are all long lists that keep growing. New messages arrive while somebody is scrolling. That's exactly where simple paging fails.

The examples use SQLAlchemy ([PostgreSQL from Python](../../04_sql_and_data/topic_02_postgres_for_applications/06_postgres_from_python.md)) with SQLite in memory, so that you can run them without a server. With PostgreSQL, only the address changes.

## 1. Tables and session

```python
from datetime import datetime, timedelta, timezone
from sqlalchemy import create_engine, select, tuple_
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker
from sqlalchemy.pool import StaticPool

class Base(DeclarativeBase):
    pass

class Conversation(Base):
    __tablename__ = "conversations"
    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(index=True)
    title: Mapped[str]
    created_at: Mapped[datetime]

engine = create_engine("sqlite://", poolclass=StaticPool,
                       connect_args={"check_same_thread": False})
Base.metadata.create_all(engine)
SessionLocal = sessionmaker(engine)
```

Every request gets its own session. It's provided by a dependency with `yield`:

```python
from typing import Annotated
from fastapi import Depends, FastAPI, Header, HTTPException, Query, Response
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI()

def get_db():
    with SessionLocal() as session:
        yield session

def current_user_id(x_user: Annotated[int, Header()]) -> int:
    return x_user                 # only for this example; a real login follows later

Db = Annotated[Session, Depends(get_db)]
UserId = Annotated[int, Depends(current_user_id)]
```

A real login is the subject of [Login and roles in FastAPI](../../10_auth_and_ai_security/topic_02_authorization/08_fastapi_auth_project.md). For now, the header `X-User` plays that role.

## 2. Create and read

```python
class ConversationIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)

class ConversationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    created_at: datetime

@app.post("/conversations", status_code=201)
def create(data: ConversationIn, db: Db, user_id: UserId) -> ConversationOut:
    conversation = Conversation(owner_id=user_id, title=data.title,
                                created_at=datetime.now(timezone.utc))
    db.add(conversation)
    db.commit()
    return conversation

def load_own(db: Session, user_id: int, conversation_id: int) -> Conversation:
    conversation = db.scalar(
        select(Conversation).where(Conversation.id == conversation_id,
                                   Conversation.owner_id == user_id)
    )
    if conversation is None:
        raise HTTPException(404, "Conversation not found")
    return conversation

@app.get("/conversations/{conversation_id}")
def read(conversation_id: int, db: Db, user_id: UserId) -> ConversationOut:
    return load_own(db, user_id, conversation_id)
```

The most important line is `Conversation.owner_id == user_id`. Without it, anybody could read other people's conversations by trying out numbers. This gap is number 1 in the OWASP list for APIs ([API security and OWASP](../../10_auth_and_ai_security/topic_03_api_and_ai_security/09_api_security.md)). It arises so easily because everything works in the test: you're testing with your own data.

That's why there's **one** function, `load_own`, which every endpoint uses. If each endpoint had its own query, one of them would forget the condition sooner or later.

```python
from fastapi.testclient import TestClient

client = TestClient(app)
asha, ben = {"X-User": "1"}, {"X-User": "2"}
made = client.post("/conversations", json={"title": "Leave"}, headers=asha).json()
print(made["id"], made["title"])                                                       # 1 Leave
print(client.get("/conversations/1", headers=asha).status_code)                        # 200
print(client.get("/conversations/1", headers=ben).status_code)                         # 404
```

Ben gets 404 and not 403, so Ben doesn't even learn that the conversation exists.

```mermaid
flowchart TB
    A["GET /conversations/42<br/>from user ben"] --> B["search: id = 42<br/>AND owner = ben"] --> C{"found?"}
    C -->|"yes"| D["200 with the conversation"]
    C -->|"no: doesn't exist,<br/>or belongs to somebody else"| E["404 in both cases<br/>reveals nothing"]
```

**How to read this diagram**

Ben asks for conversation 42, but it belongs to Asha. Read from top to bottom what happens.

1. **The search contains two conditions:** the ID must be 42 **and** the owner must be Ben. The second one comes from the login and not from the request.
2. **Found:** he gets the conversation.
3. **Not found:** he gets a 404. This can have two reasons: the conversation doesn't exist, or it belongs to somebody else.

Why the same answer in both cases? If you sent a 403 "not allowed" for the second one, Ben would learn that number 42 exists. By trying out all the numbers, he could find out how many conversations there are.

**The most common security hole in APIs** is to search only by ID and forget the owner. Then Ben changes the number in the address and reads other people's chats.

## 3. Change and delete

```python
class ConversationPatch(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)

@app.patch("/conversations/{conversation_id}")
def update(conversation_id: int, data: ConversationPatch, db: Db, user_id: UserId) -> ConversationOut:
    conversation = load_own(db, user_id, conversation_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(conversation, field, value)
    db.commit()
    return conversation

@app.delete("/conversations/{conversation_id}", status_code=204)
def delete(conversation_id: int, db: Db, user_id: UserId):
    db.delete(load_own(db, user_id, conversation_id))
    db.commit()

print(client.patch("/conversations/1", json={"title": "Annual leave"}, headers=asha).json()["title"])
# Annual leave
print(client.delete("/conversations/1", headers=ben).status_code)      # 404
print(client.delete("/conversations/1", headers=asha).status_code)     # 204
```

These four operations are often called **CRUD**: create, read, update, delete.

## 4. Pages with offset

The simplest kind of paging skips rows:

```python
@app.get("/v1/conversations")
def list_with_offset(db: Db, user_id: UserId, limit: Annotated[int, Query(ge=1, le=100)] = 20,
                     offset: Annotated[int, Query(ge=0)] = 0):
    rows = db.scalars(select(Conversation).where(Conversation.owner_id == user_id)
                      .order_by(Conversation.created_at.desc(), Conversation.id.desc())
                      .limit(limit).offset(offset)).all()
    return {"items": [ConversationOut.model_validate(r) for r in rows]}
```

It has two weaknesses:

**It gets slower with every page.** For `OFFSET 100000`, the database has to read 100,000 rows and throw them away.

**It gives wrong results when something changes.** You see entries 1 to 20. While you're reading, a new one arrives at the top. All others move down by one. The next page begins with entry 21, which is now the one that was number 20 before. You see it twice. If something was deleted instead, you miss one entry completely.

For an admin page with a few hundred entries, that's acceptable. For chat histories or for exporting data, it isn't.

**What goes wrong when something new arrives between two pages:**

```text
page 1 (offset 0):    [ E  D  C ]  B  A

a new entry F arrives

page 2 (offset 3):    F  E  D  [ C  B  A ]        C appears for the second time
```

**How to read this diagram**

The list is sorted from new to old. E is the newest entry, and A the oldest. In the square brackets is what the user sees.

1. **Page 1:** `offset 0` means "skip nothing, take three". That's E, D and C.
2. **While the user is reading, a new entry F arrives.** It goes to the front, and everything else moves one place to the right.
3. **Page 2:** `offset 3` means "skip three". F, E and D are skipped now. The page begins with C, which the user has seen already.

If an entry had been deleted instead, one would have been skipped, and nobody would have noticed.

Offset has a second disadvantage: for page 1,000, the database has to read and throw away all the previous rows. So it gets slower with every page.

## 5. Pages with a cursor

A cursor doesn't say "skip 20". It says "**continue after this entry**":

```python
import base64
import json

def encode_cursor(row: Conversation) -> str:
    data = json.dumps([row.created_at.isoformat(), row.id])
    return base64.urlsafe_b64encode(data.encode()).decode()

def decode_cursor(cursor: str) -> tuple[datetime, int]:
    try:
        created_at, row_id = json.loads(base64.urlsafe_b64decode(cursor))
        return datetime.fromisoformat(created_at), int(row_id)
    except (ValueError, TypeError) as error:
        raise HTTPException(400, "Invalid cursor") from error

@app.get("/v2/conversations")
def list_with_cursor(db: Db, user_id: UserId, limit: Annotated[int, Query(ge=1, le=100)] = 20,
                     cursor: str | None = None):
    query = (select(Conversation).where(Conversation.owner_id == user_id)
             .order_by(Conversation.created_at.desc(), Conversation.id.desc())
             .limit(limit + 1))                                    # one more than needed
    if cursor:
        query = query.where(tuple_(Conversation.created_at, Conversation.id) < decode_cursor(cursor))
    rows = db.scalars(query).all()
    page, more = rows[:limit], len(rows) > limit
    return {"items": [ConversationOut.model_validate(r) for r in page],
            "next_cursor": encode_cursor(page[-1]) if more else None}
```

What happens here:

- We sort by time **and** ID. Two entries can have the same time. Only with the ID is the order unique.
- `(created_at, id) < (x, y)` compares both together, like words in a dictionary: first the time, and with the same time, the ID.
- We get one row more than needed. If it's there, there's another page. This saves an additional `count(*)`.
- The cursor is packed with Base64. That's no protection, only a sign: "don't take this apart, just send it back". So you can change its content later.

Let's check whether it survives a new entry in the middle:

```python
start = datetime(2026, 5, 4, 9, 0)
with SessionLocal() as db:
    db.add_all(Conversation(owner_id=1, title=f"chat {n}", created_at=start + timedelta(minutes=n))
               for n in range(1, 6))
    db.commit()

def titles(answer):
    return [item["title"] for item in answer["items"]]

old1 = client.get("/v1/conversations?limit=2", headers=asha).json()
new1 = client.get("/v2/conversations?limit=2", headers=asha).json()
print(titles(old1), titles(new1))                     # ['chat 5', 'chat 4'] ['chat 5', 'chat 4']

client.post("/conversations", json={"title": "brand new"}, headers=asha)     # somebody writes

old2 = client.get("/v1/conversations?limit=2&offset=2", headers=asha).json()
new2 = client.get(f"/v2/conversations?limit=2&cursor={new1['next_cursor']}", headers=asha).json()
print(titles(old2))                                   # ['chat 4', 'chat 3']   chat 4 again!
print(titles(new2))                                   # ['chat 3', 'chat 2']   right
```

With an index on `(owner_id, created_at DESC, id DESC)`, page 5,000 is just as fast as page 1, because the database jumps directly to the right place ([Indexes and query plans](../../04_sql_and_data/topic_02_postgres_for_applications/04_indexes_and_query_plans.md)).

| | Offset | Cursor |
|---|---|---|
| Jump to page 17 | Yes | No, only forward (or backward) |
| Fast at the end of a long list | No | Yes |
| Right when the data changes | No | Yes |
| Suitable for | Small admin lists | Histories, feeds, exports |

```text
page 1:               [ E  D  C ]  B  A           cursor = "after C"

a new entry F arrives

page 2 (after C):     F  E  D  C  [ B  A ]        nothing twice, nothing missing
```

**How to read this diagram**

This is the same situation, but this time the application remembers a place instead of a number.

1. **Page 1:** E, D and C. Along with it, the user gets a cursor that means "after C".
2. **F arrives again** and goes to the front.
3. **Page 2:** the database looks for everything that comes after C. That's B and A. It doesn't matter how many new entries have been added at the front.

So nothing appears twice, and nothing is missing. It's also equally fast for every page, because the index leads directly to the place.

The price: you can't jump to page 7, because you don't know its cursor. For a chat history or an endless list, nobody needs this. For a table with page numbers in an admin area, offset is fine.

## 6. How many are there altogether?

Many designs contain "1 to 20 of 48,211". The `count(*)` for this can take longer than the query itself. Ask whether anybody needs the exact number. Often "there's more" is enough, or an estimate, or a number that's updated every hour.

## How an AI Engineer uses this

For a chat, two different lists are needed from the same table:

- **For the display:** the last 30 messages, and older ones when scrolling up. That's paging with a cursor.
- **For the prompt:** as many of the newest messages as fit into the token budget. That's a running total ([CTEs and window functions](../../04_sql_and_data/topic_01_sql_queries/02_ctes_and_window_functions.md)).

These are two endpoints or two functions, and not one with ten parameters. If they were mixed, the model would suddenly see less, because a designer wanted to load only 10 messages instead of 30.

## Common mistakes

- Forgetting the condition on the owner in a single endpoint.
- Lists without a maximum.
- A cursor only with the time. Entries with the same time are then lost or appear twice.
- A `commit` in the middle of a function that does several things that belong together.
- Returning the object from the database without a response model.
- Loading everything and cutting it up in Python: `rows[offset:offset + limit]`.

## Interview questions with answers

**Question 1: Offset or cursor: what's the difference?**

**Answer:** Offset skips a number of rows. It's simple and allows jumping to any page, but it gets slower the further back you go, and it shows entries twice or not at all when something changes. A cursor remembers the last entry seen and continues from there. With a suitable index, it's always fast and it's right even when something new is added. In return, you can only go to the next page.

**Why it matters:** Nearly every API has lists. The question shows whether you've worked with real amounts of data.

**Real example:** An export with offset over 2 million rows took longer and longer, and at the end some rows were missing. With a cursor, it ran evenly and completely.

**Follow-up:** Why does the cursor need two values? **Answer:** The time alone isn't unique. If the page ends between two entries with the same time, "everything before this time" would skip the second one.

---

**Question 2: How do you make sure that users only see their own data?**

**Answer:** The owner comes from the login, and every query contains it as a condition. For this, I use a common function for loading, so that it can't be forgotten. For every endpoint, there's a test in which a second user tries to get access and has to get 404. As a second layer, row-level security in the database is suitable.

**Why it matters:** This kind of mistake is the most frequent one in APIs, and no scanner finds it reliably, because technically everything works.

**Real example:** In an application, the invoice at `/invoices/1001` could be opened by any logged-in customer, just by changing the number.

**Follow-up:** Isn't a random UUID enough protection? **Answer:** No. It makes guessing harder, but IDs get around: in logs, in shared links, in screenshots. The check of the rights is always necessary.

### More questions, short answers

1. **What's CRUD?** Create, read, update, delete.
2. **Why `limit + 1`?** To find out whether there's another page, without counting.
3. **Why one session per request?** Sessions remember objects and transactions. Shared ones would mix requests.
4. **Why pack the cursor with Base64?** So that nobody relies on its content. It isn't encryption.

## Quick revision

- Session through a dependency with `yield`.
- One function that loads only the user's own things, and gives 404 otherwise.
- `PATCH` with `exclude_unset=True`.
- Offset for small lists, a cursor for everything that grows.
- Cursor = all values you sort by, including the ID.
- Get `limit + 1` rows.

## Quick self-check

1. Why does Ben get 404 and not 403?
2. You sort by `score` and use only `score` in the cursor. What goes wrong?
3. When is offset good enough?

<details>
<summary>Answers</summary>

1. 403 would tell Ben that the conversation exists.
2. Several entries can have the same score. At the border between two pages, entries are lost. The ID has to be included.
3. For small lists that seldom change and in which you want to jump to a page.

</details>

## Resources

- [FastAPI: SQL databases](https://fastapi.tiangolo.com/tutorial/sql-databases/): with SQLModel, which is built on SQLAlchemy
- [Use The Index, Luke: no offset](https://use-the-index-luke.com/no-offset): why skipping is slow
- [Slack: evolving API pagination](https://slack.engineering/evolving-api-pagination-at-slack/): why a large company changed to cursors

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Structure, data and tests.

**Previous:** [5: Dependencies and project structure](05_dependencies_and_structure.md) · **Next:** [7: Testing APIs](07_testing_apis.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2005_fastapi/topic_02_structure_and_data/06_database_and_pagination.md)*
