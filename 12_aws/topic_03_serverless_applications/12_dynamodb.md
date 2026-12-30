# 12: Amazon DynamoDB

**[Topic 3: Serverless applications](../README.md#topic-3-serverless-applications)** · **Sub-topic 12 of 43** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [11: Amazon API Gateway](11_api_gateway.md) · **Next:** [13: Amazon SQS, SNS and EventBridge](13_messaging_events.md)

---

## PART A: Topic Overview

### Why an AI application needs a database that isn't a vector database

By now you have a RAG application with a model, a vector store and an API. Open a chat window on it and type "What is our leave policy?". It answers. Now type "And for contractors?". It has no idea what you mean.

That happens because **a language model remembers nothing between calls**. Each time you call Bedrock, the model sees only the text you send in that call. If you want it to understand "And for contractors?", your code must send the earlier question and answer again, together with the new question. So your code has to store them somewhere.

You can't store them in a Python variable. Your Lambda function may run in a different environment for each request ([10: Lambda](10_lambda.md)), so the variable would be empty the next time. You need storage outside your code that every copy of your function can reach, and that answers in a few milliseconds because the user is waiting.

Amazon DynamoDB is that storage. It's a managed database that keeps small pieces of data and returns them very quickly when you ask by key.

### What DynamoDB is, compared with the SQL you know

In a SQL database you define tables with fixed columns, and later you ask any question you like: join these three tables, group by month, filter on any column. The database works out how to find the answer. If the table is large and there's no suitable index, the answer is slow.

DynamoDB makes a different deal with you. You decide **in advance** which questions your application will ask, and you organise the data so that each question can be answered by going directly to one place. In return, the answer takes a few milliseconds whether the table holds a thousand rows or a billion.

There are no joins. There is no `GROUP BY`. A row is called an **item**, and two items in the same table can have different fields. You don't create a server, choose a disk size or manage connections. You create a table and start using it.

This suits AI applications because most of their questions are known in advance: "give me the last 20 messages of this conversation", "what is the status of this job", "how many tokens has this customer used today".

### What an AI Engineer stores in it

- **Chat history**: every user message and model answer, so the next call has the context.
- **Job status**: `PENDING`, `RUNNING`, `DONE` or `FAILED` for work that runs in the background ([11: API Gateway](11_api_gateway.md)).
- **Token usage and budgets**: how many tokens each customer used today, checked before each model call.
- **Document tracking**: which files were indexed, when, with which embedding model, and whether they failed.
- **Agent state**: which step an agent reached, so it can continue after a crash. LangGraph calls these checkpoints.
- **Answer cache**: a stored answer for a question that was already asked, so you don't pay for the same tokens twice.
- **Duplicate protection**: a record that says "event 123 was already processed", which makes retries safe.
- **Embeddings**: since August 2026, DynamoDB can also search vectors. [Part B](#part-b-important-concepts-explained-one-at-a-time) explains when that's a good choice.

### When to use something else

If your analysts want to ask new questions every day, use a SQL database or a data warehouse. If your data has many relationships and needs joins, use Aurora PostgreSQL ([sub-topic 23](../topic_05_vector_databases_and_rag/23_aurora_pgvector.md)). If you need to store large files, use S3 and keep only the file's location in DynamoDB, because one item can be at most 400 KB. If you need full-text search with ranking, use OpenSearch ([sub-topic 22](../topic_05_vector_databases_and_rag/22_opensearch_vector_engine.md)).

---

## PART B: Important Concepts, Explained One at a Time

### 1. The partition key: how DynamoDB finds data so quickly

DynamoDB doesn't keep your table on one machine. It splits the table into **partitions** and spreads them over many machines. When you save an item, DynamoDB takes the value of its **partition key**, runs it through a hash function, and the result says which partition holds the item. When you read, it does the same calculation and goes straight to the right partition. It never has to search the others.

This explains the most important rule: to read quickly, **you must know the partition key**. If you store jobs with `job_id` as the partition key, then "get job 8841" is instant. "Get all failed jobs" isn't, because `status` isn't the key and DynamoDB would have to read the whole table.

It also explains the most common performance problem. One partition can handle at most 3,000 read units and 1,000 write units per second. If you chose `date` as the partition key for usage records, everything written today would go to the same partition. It would become overloaded while the others do nothing. This is called a **hot partition**. Choose a key with many different values, such as a user ID, session ID or job ID.

### 2. The sort key: keeping related items together and in order

A chat session has many messages. You want them stored together and returned in order. For this, you add a second part to the key called the **sort key**.

All items with the same partition key are stored next to each other, ordered by the sort key. For chat history:

| pk (partition key) | sk (sort key) | role | text |
|---|---|---|---|
| `SESSION#a91` | `MSG#2026-12-22T09:15:02.120Z` | user | What is our leave policy? |
| `SESSION#a91` | `MSG#2026-12-22T09:15:06.480Z` | assistant | Employees get 24 days... |
| `SESSION#a91` | `MSG#2026-12-22T09:15:31.007Z` | user | And for contractors? |
| `SESSION#b07` | `MSG#2026-12-22T09:15:03.550Z` | user | Summarise this contract |

Now one request can say "give me the newest 20 items where `pk` is `SESSION#a91` and `sk` starts with `MSG#`". DynamoDB goes to one place and reads 20 neighbouring items. It's equally quick with ten sessions or ten million.

The sort key is ordered as text, which is why the timestamps use the ISO format with the year first. In that format, text order and time order are the same.

The prefixes `SESSION#` and `MSG#` aren't a DynamoDB feature. They're a naming habit that lets one table hold different kinds of items and makes the data readable when you look at it in the console.

```text
partition key     sort key
SESSION#a91       MSG#09:15:02      user         \
SESSION#a91       MSG#09:15:06      assistant     |  one Query fetches this block,
SESSION#a91       MSG#09:15:31      user         /   already in the right order
SESSION#b07       MSG#09:15:03      user             another session, isn't touched
```

**How to read this diagram**

On the left are the keys, on the right the messages. DynamoDB stores items with the same partition key next to each other and sorts them by the sort key.

1. The first three lines have the same partition key, `SESSION#a91`. So they form one block.
2. Within the block, they're in the order of their time, because the time is at the beginning of the sort key.
3. **One query** for `SESSION#a91` fetches the whole block, in the right order. Nothing has to be sorted.
4. The last line belongs to another session. It isn't read and not paid for, although its time lies in between.

That's exactly what a chatbot needs: "give me the last messages of this conversation". You read the block from the back and stop after 20.

**Remember:** the partition key says **which** block, the sort key says **in which order**.

### 3. Start from the questions, then design the table

In SQL you usually start with the things you store: users, sessions, messages. In DynamoDB you start with a list of questions your application will ask. These are called **access patterns**.

For a chat assistant the list could be:

1. Get the latest 20 messages of a session.
2. List a user's sessions, newest first.
3. Get the token usage of a customer for today.
4. Get the status of a job.

Then you find a key for each one:

| Question | pk | sk |
|---|---|---|
| Latest messages of a session | `SESSION#<session_id>` | `MSG#<time>` |
| A user's sessions, newest first | `USER#<user_id>` | `SESSION#<time>#<session_id>` |
| Today's usage of a customer | `TENANT#<tenant_id>` | `USAGE#2026-12-22` |
| Status of a job | `JOB#<job_id>` | `STATUS` |

Every question can now be answered by going directly to a known place. All four kinds of items can live in one table, which is called **single-table design**. You can also use a separate table for each kind, and for a beginner or a small team, separate tables are easier to understand. The thinking is the same: write the questions first.

### 4. GetItem, Query and Scan: three ways to read

**GetItem** returns one item when you know its full key. Use it for a job status.

**Query** returns several items that share a partition key, in sort key order. Use it for chat messages.

**Scan** reads the entire table and then throws away what doesn't match. On a table with 10 million items, it reads all 10 million, takes minutes, and you pay for every one of them, even if you get back only three. Using Scan in an API is almost always a design mistake. It means one of your questions has no suitable key.

A **filter expression** can confuse you here. It looks like a SQL `WHERE`, but it's applied after the items were read. You still pay for all the items that were read and then removed.

```text
GetItem     [ . . . X . . . . . . . . ]      one item, exact address
Query       [ . . . X X X X . . . . . ]      neighbours with the same partition key
Scan        [ X X X X X X X X X X X X ]      reads and pays for everything
```

**How to read this diagram**

Each line is the same table with twelve items. An `X` is an item that's being read. You pay for every `X`.

1. **GetItem:** you know the complete key. DynamoDB goes straight to this one item. One `X`.
2. **Query:** you know the partition key and get the neighbours that belong together, here four. You also pay for only four.
3. **Scan:** you don't know a key. DynamoDB reads the whole table from beginning to end.

The dangerous thing about Scan: with twelve items, you don't notice any difference. With ten million, it takes minutes and costs you ten million reads. And a filter doesn't help, because it's only applied **after** reading.

**Remember:** if you need a Scan in your application, the key doesn't fit the question. Change the key or add an index.

### 5. Secondary indexes: when you need to ask a second question

Your jobs table has `job_id` as its key. Now the support team wants to see all failed jobs. You can't change the key, but you can add a **global secondary index (GSI)**. That's a copy of the table, kept up to date by DynamoDB, with a different key. For example, use `status` as the partition key and `created_at` as the sort key. A Query on the index then returns failed jobs, newest first.

An index costs extra storage, and each write to the table also writes to the index. It's updated a moment after the table, so a brand-new item may not be in the index yet. If you had chosen `status` with only four possible values on a very busy table, the index could also get a hot partition, so think about the number of different values here too.

### 6. Strong and eventual consistency

DynamoDB keeps three copies of your data in different Availability Zones. By default, a read may come from a copy that is a fraction of a second behind. This is an **eventually consistent** read, and it costs half as much.

Usually nobody notices. In a chat application it can matter: you save the user's message and immediately read the history to build the prompt. The newest message could be missing. You have two solutions. You can ask for `ConsistentRead=True`, or you can add the new message to the list in your code without reading it back. The second is faster and cheaper. Note that a global secondary index supports only eventually consistent reads.

### 7. Conditional writes: preventing double work

Two copies of your Lambda function receive the same message at the same moment. Both check "was this already processed?". Both see "no". Both process it, and the customer gets two emails.

The problem is the gap between checking and writing. A **conditional write** closes that gap by doing both as one operation:

```python
table.put_item(
    Item={"pk": f"EVENT#{event_id}", "sk": "LOCK"},
    ConditionExpression="attribute_not_exists(pk)",   # only succeed if it isn't there yet
)
```

The first copy succeeds. The second gets a `ConditionalCheckFailedException` and knows it must stop. You'll use this for idempotency ([10: Lambda](10_lambda.md)), for making sure a job is taken by only one worker, and for budget checks.

```mermaid
sequenceDiagram
    participant A as worker A
    participant D as DynamoDB
    participant B as worker B
    A->>D: write job 7, only if it doesn't exist
    D-->>A: ok, do the work
    B->>D: write job 7, only if it doesn't exist
    D-->>B: ConditionalCheckFailed, skip it
```

**How to read this diagram**

Worker A is on the left and worker B on the right. Both have received the same message and want to begin with job 7.

1. Worker A writes "job 7" under the condition: only if it doesn't exist yet. It doesn't. So it's written, and A does the work.
2. Worker B tries exactly the same a moment later. Now the item exists. DynamoDB refuses with `ConditionalCheckFailed`.
3. For B, this isn't an error but a piece of information: somebody else is already doing it. So it skips the job.

Why not simply read first and then write? Because both could read "doesn't exist" at the same moment and then both write. Here, checking and writing are **one** step, and DynamoDB only lets one through.

**Remember:** in your code, you catch this exception and treat it as the normal case "already done".

### 8. Atomic counters: counting tokens correctly

You want to add 1,250 tokens to today's total. If your code reads the total, adds to it in Python and writes it back, two requests at the same time will overwrite each other, and one addition is lost. Instead, send the addition to DynamoDB and let it do the arithmetic:

```python
table.update_item(
    Key={"pk": "TENANT#acme", "sk": "USAGE#2026-12-22"},
    UpdateExpression="ADD total_tokens :t",
    ExpressionAttributeValues={":t": 1250},
)
```

If the item doesn't exist yet, DynamoDB creates it starting from zero. A hundred requests at the same moment all count correctly.

### 9. TTL: letting old data delete itself

Chat history shouldn't be kept forever. It costs money, and privacy rules often say you must delete it after a certain time. With **time to live (TTL)**, you store an expiry time in each item as a number of seconds since 1970, and tell DynamoDB which attribute holds it. DynamoDB then deletes expired items in the background at no write cost.

It isn't immediate. Deletion typically happens within a few days after the expiry time. If your application must never show expired items, also filter them out when reading. If the law requires deletion by an exact time, delete them yourself.

### 10. Streams: reacting to changes

**DynamoDB Streams** sends out a record each time an item is created, changed or deleted. A Lambda function can receive these records. For example, when a document's status changes to `DELETED`, a function removes its chunks from the vector store. The code that changed the status doesn't need to know about the vector store at all.

### 11. How you pay

In **on-demand mode**, you pay for each read and write, and nothing for an idle table except storage. AWS recommends it as the default, and it's right for new AI applications because you can't predict the traffic yet. In **provisioned mode**, you reserve a number of reads and writes per second and pay for them by the hour. It can be cheaper for steady, predictable traffic.

The size of an item affects the price. One read unit covers up to 4 KB and one write unit covers up to 1 KB. Saving a 10 KB model answer costs ten write units. That's still very little compared with the tokens that produced it, but it's a reason not to copy retrieved chunks into every message. Save the chunk IDs instead.

### 12. Vector search inside DynamoDB

In August 2026, AWS added vector search to DynamoDB. You store an embedding as a list of numbers in an item, create a **vector index** on that attribute, and call `SearchVectors` to get the most similar items. This removes one system from your architecture if your data is already in DynamoDB.

Here's what to know before you choose it:

- It works only on tables in on-demand mode.
- Vectors can have up to 4,096 dimensions, and a search returns at most 100 results.
- The index updates shortly after the item is written, so a new item isn't searchable at once.
- You can filter during the search on attributes you listed when creating the index.
- You can't change an index's settings later. You create a new index and switch to it.
- It finds similar meaning. It doesn't do keyword search with ranking, so it isn't a full replacement for hybrid search ([sub-topic 24](../topic_05_vector_databases_and_rag/24_retrieval_techniques.md)).

How would you decide? If you're giving an agent long-term memory, and each memory is an item with a user ID, a date and an embedding, DynamoDB is a natural fit, because you need the item and the vector together. If you're building document search where exact words, product codes and hybrid ranking matter, OpenSearch is still the stronger choice. If your documents are already in PostgreSQL, use pgvector.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: How a chat application uses DynamoDB for one question

```mermaid
sequenceDiagram
    participant U as User
    participant L as Lambda (chat code)
    participant D as DynamoDB
    participant B as Bedrock
    U->>L: "And for contractors?" (session a91)
    L->>D: Read today's token usage
    D-->>L: 41,200 of 100,000
    L->>D: Query newest 20 messages of session a91
    D-->>L: Earlier questions and answers
    L->>B: Converse with history + new question
    B-->>L: Answer and token counts
    L->>D: Save the question and the answer
    L->>D: Add the tokens to today's usage
    L-->>U: Answer
```

**How to read this diagram**

Time runs from top to bottom. This is what happens behind a single question in a chat.

1. The user asks, "And for contractors?" By itself, this makes no sense. The model needs what was said before.
2. The function first reads how many tokens the user has already used today: 41,200 of 100,000. There's still room.
3. It fetches the newest 20 messages of this session.
4. It sends the history **and** the new question to Bedrock. Now the model knows that it's about leave policy.
5. It saves the question and the answer, so that they're there next time.
6. It adds the used tokens to today's count.

Count the arrows: the model is called once and the database four times. Each database step takes only a few milliseconds, which the user won't notice next to a model call that takes seconds.

Official reference: [Querying tables in DynamoDB](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Query.html)

### Diagram 2: How the partition key decides where data lives

```mermaid
flowchart LR
    A["pk = SESSION#a91"] --> H["Hash function"]
    B["pk = SESSION#b07"] --> H
    C["pk = JOB#8841"] --> H
    H --> P1["Partition 1<br/>all messages of a91, in time order"]
    H --> P2["Partition 2<br/>job 8841"]
    H --> P3["Partition 3<br/>all messages of b07, in time order"]
```

**How to read this diagram**

On the left are three keys, on the right three partitions. A partition is a piece of storage with its own limited speed.

1. DynamoDB sends each partition key through a **hash function**. This is a calculation that makes a seemingly random number out of a text.
2. The number decides in which partition the item is stored.
3. All the items with the **same** key get the same number, so they're together: all the messages of session a91 are in partition 1.

Different keys spread over different partitions, and that's how DynamoDB handles more traffic. More sessions, more partitions, more speed.

**The mistake to avoid:** if every item had the same `pk`, such as `MESSAGES`, they'd all go to one partition, and the others would have nothing to do. This is called a **hot partition**, and you'd be throttled although the table as a whole has hardly any load. So choose something with many different values: the session, the user, the document.

Official reference: [Designing and using partition keys effectively](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-partition-key-design.html)

---

## PART D: AI Engineering Use Case

### The business problem

Your company offers a support assistant to 300 online shops. Each shop's customers chat with it. The product team has four requirements:

1. The assistant must remember the conversation, even if the customer closes the tab and returns an hour later.
2. Each shop has a daily token limit depending on its plan.
3. Conversations must be deleted after 30 days.
4. When a customer asks something the assistant already solved for them last month, it should remember that.

### The design

```mermaid
flowchart TB
    API["API Gateway"] --> CHAT["Lambda: chat"]
    CHAT -->|"1. budget check"| T["DynamoDB table: assistant"]
    CHAT -->|"2. last 20 messages"| T
    CHAT -->|"3. similar past cases of this customer"| V["DynamoDB table: memories<br/>with a vector index"]
    CHAT -->|"4. answer"| BR["Bedrock"]
    CHAT -->|"5. save messages and usage"| T
    T -->|"TTL removes items after 30 days"| X["Deleted"]
    SCH["Job that runs when a chat ends"] -->|"short summary + embedding"| V
```

**How to read this diagram**

The numbers show the order in which the chat function works.

1. **Budget check:** has this customer got any tokens left today? It's the first step because it's the cheapest. If not, you're finished without paying for a model.
2. **The last 20 messages** of this conversation, from the same table.
3. **Similar past cases:** here, a second table with a vector index is asked. It doesn't look for an exact key but for similar meaning.
4. **The answer** from Bedrock, with all of that in the prompt.
5. **Save** the messages and the usage.

Two arrows aren't numbered, because they run by themselves. **TTL** deletes chat messages after 30 days, without a program. And when a chat ends, a job writes a **short summary** with its embedding into the second table.

So there are two kinds of memory: the exact recent conversation, which disappears, and the short summaries, which remain.

### Building it, decision by decision

**Remembering the conversation.** Every message is one item with `pk = SESSION#<id>` and `sk = MSG#<time>`. Before each model call, the code reads the newest 20 messages. Why not all of them? A conversation with 300 messages would send all 300 to the model each time, so every new question would cost more than the one before, and the model would get distracted by old details.

**Why not one item with a growing list of messages?** It looks simpler, but it fails in three ways. An item can hold only 400 KB. Adding one line means paying to write the whole item again. And two messages arriving together can overwrite each other.

**The daily limit.** The code reads `TENANT#<shop>` / `USAGE#<date>` before the model call and refuses politely when the budget is used up. After the call it uses `ADD` to count the real tokens. A few requests that run at the same moment can go slightly over the limit. The team accepts that, because an exact limit would need reservations and slow everything down.

**Deleting after 30 days.** Each message has an `expires_at` attribute, and TTL does the rest. Nobody has to write or watch a cleanup job.

**Long-term memory.** When a conversation ends, a small job asks a cheap model for a two-sentence summary: "Customer's order arrived damaged. Refund was issued on 3 December." It stores the summary with its embedding. The vector index uses the customer ID as its partition key, so a search can only ever return memories of that one customer. This makes it cheaper, and it also keeps customers' data separate.

### What can go wrong

| Problem | What you'd notice | What to do |
|---|---|---|
| Very long pasted messages | `Item size has exceeded the maximum allowed size` | Limit the message length in the API, or store long text in S3 and keep the key |
| One huge shop | Throttling on that shop's usage item | Split the counter into several items and add them up when reading |
| The save fails after the answer was sent | The assistant forgets one exchange | Retry the write, log it, and raise an alarm if it happens often |
| Someone guesses a session ID | They could read another person's chat | Store the owner's user ID with the session and check it on every request |

---

## PART E: Integration with AI Engineering Technologies

### Chat history in Python, step by step

```python
# history.py
import time
import uuid
from datetime import datetime, timezone

import boto3
from boto3.dynamodb.conditions import Key

table = boto3.resource("dynamodb").Table("assistant-lab")
THIRTY_DAYS = 30 * 24 * 3600


def save_message(session_id: str, role: str, text: str) -> None:
    now = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
    table.put_item(
        Item={
            "pk": f"SESSION#{session_id}",
            # The random ending keeps two messages saved in the same millisecond apart.
            "sk": f"MSG#{now}#{uuid.uuid4().hex[:6]}",
            "role": role,
            "text": text,
            "expires_at": int(time.time()) + THIRTY_DAYS,   # TTL needs seconds, as a number
        }
    )


def load_history(session_id: str, limit: int = 20) -> list[dict]:
    response = table.query(
        KeyConditionExpression=Key("pk").eq(f"SESSION#{session_id}") & Key("sk").begins_with("MSG#"),
        ScanIndexForward=False,   # newest first, so Limit keeps the newest messages
        Limit=limit,
    )
    items = response["Items"][::-1]   # the model needs them oldest first

    # A conversation sent to the model must start with a user message.
    while items and items[0]["role"] != "user":
        items.pop(0)
    return [{"role": m["role"], "content": [{"text": m["text"]}]} for m in items]
```

`ScanIndexForward=False` is the detail most people miss. Without it, `Limit=20` returns the **first** 20 messages of the conversation. The assistant would then remember how the chat began and forget what was said a minute ago.

### The complete chat turn with Bedrock and a token budget

```python
# chat.py
import os
from datetime import datetime, timezone

import boto3

from history import load_history, save_message, table

bedrock = boto3.client("bedrock-runtime")
MODEL_ID = os.environ["MODEL_ID"]


class BudgetExceeded(Exception):
    pass


def usage_key(tenant_id: str) -> dict:
    today = datetime.now(timezone.utc).date().isoformat()
    return {"pk": f"TENANT#{tenant_id}", "sk": f"USAGE#{today}"}


def chat(tenant_id: str, session_id: str, question: str, daily_limit: int) -> str:
    # 1. Stop before spending money if today's budget is gone.
    used = table.get_item(Key=usage_key(tenant_id)).get("Item", {}).get("total_tokens", 0)
    if used >= daily_limit:
        raise BudgetExceeded(tenant_id)

    # 2. Build the conversation: stored history plus the new question.
    messages = load_history(session_id)
    messages.append({"role": "user", "content": [{"text": question}]})

    # 3. Call the model.
    response = bedrock.converse(
        modelId=MODEL_ID, messages=messages, inferenceConfig={"maxTokens": 500}
    )
    blocks = response["output"]["message"]["content"]
    answer = "".join(block["text"] for block in blocks if "text" in block)

    # 4. Save both messages only after success, so a failed call leaves no lonely question.
    save_message(session_id, "user", question)
    save_message(session_id, "assistant", answer)

    # 5. Count the real tokens. ADD is safe when many requests run at once.
    table.update_item(
        Key=usage_key(tenant_id),
        UpdateExpression="ADD total_tokens :t, request_count :one",
        ExpressionAttributeValues={":t": response["usage"]["totalTokens"], ":one": 1},
    )
    return answer
```

One Python detail will cause you an error sooner or later: the boto3 table resource returns numbers as `Decimal` and refuses `float`. Convert with `int()` before sending a number through `json.dumps`, and use `Decimal("0.85")` when you save a score.

### Searching vectors in DynamoDB

This creates a table for customer memories. The customer ID is the partition key of the index, so each search stays inside one customer's data. You need a recent boto3 version (1.43.64 or later).

```python
import json
import boto3

dynamodb = boto3.client("dynamodb")
bedrock = boto3.client("bedrock-runtime")


def embed(text: str) -> list[float]:
    response = bedrock.invoke_model(
        modelId="amazon.titan-embed-text-v2:0",
        body=json.dumps({"inputText": text, "dimensions": 1024, "normalize": True}),
    )
    return json.loads(response["body"].read())["embedding"]


def find_memories(customer_id: str, question: str) -> list[str]:
    result = dynamodb.search_vectors(
        TableName="memories",
        IndexName="by-meaning",
        SearchVector=[{"N": str(x)} for x in embed(question)],
        TopK=3,
        SearchConditionExpression="customer_id = :c",
        ExpressionAttributeValues={":c": {"S": customer_id}},
    )
    return [r["Item"]["summary"]["S"] for r in result["SearchResults"]]
```

The official tutorial in the references shows how to create the table and wait until the index is ready. Read the score carefully: with `COSINE` and `EUCLIDEAN`, a **lower** score means more similar. With `DOT_PRODUCT`, a **higher** score means more similar.

### FastAPI

boto3 is synchronous. In FastAPI, write endpoints that use it as normal `def` functions, not `async def`. FastAPI then runs them in a thread pool, and one slow database call doesn't block all other users. Create the table object once when the application starts, not inside each request.

### LangChain and LangGraph

LangGraph saves the state of a graph after each step through a **checkpointer**. During development you use the in-memory one, which loses everything when the process stops. In production you use a persistent one. The `langgraph-checkpoint-aws` package provides AWS-backed options, including DynamoDB. Agent state can be large, so check how the version you use handles items above 400 KB. Usually that means keeping large content in S3.

LangChain also has a DynamoDB chat history class in its community package. Many teams write their own 30 lines, as above, because they need their own keys, TTL and limits.

### Powertools idempotency

Powertools for AWS Lambda ([sub-topic 10](10_lambda.md)) uses a DynamoDB table to remember which events were already processed. You add a decorator to your function and it does the conditional writes from [Part B](#part-b-important-concepts-explained-one-at-a-time) for you. Prefer it to writing your own.

---

## PART F: Practical Implementation

> **Cost:** an on-demand table with a few hundred items costs practically nothing. There is no hourly charge.

### Step 1: Create the table in the console

1. Open **DynamoDB > Tables > Create table**.
2. Name it `assistant-lab`. Set the partition key to `pk` (String) and the sort key to `sk` (String).
3. Keep the default settings, which use on-demand mode.
4. After it's active, open **Additional settings > Time to Live**, turn it on and enter `expires_at`.

You define only the key attributes. `role`, `text` and all others can be added by your code whenever you like.

### Step 2: The same from the command line

```shell
aws dynamodb create-table --table-name assistant-lab --attribute-definitions "AttributeName=pk,AttributeType=S" "AttributeName=sk,AttributeType=S" --key-schema "AttributeName=pk,KeyType=HASH" "AttributeName=sk,KeyType=RANGE" --billing-mode PAY_PER_REQUEST --profile learn

aws dynamodb update-time-to-live --table-name assistant-lab --time-to-live-specification "Enabled=true,AttributeName=expires_at" --profile learn
```

`HASH` is the old name for the partition key and `RANGE` is the old name for the sort key. You'll still see them in the API.

### Step 3: Have a conversation that remembers

Save `history.py` and `chat.py` from [Part E](#part-e-integration-with-ai-engineering-technologies) in one folder, and run this:

```python
# try_chat.py
from chat import chat

SESSION = "lab-1"
print(chat("shop-a", SESSION, "My name is Asha and I sell handmade lamps.", daily_limit=20000))
print(chat("shop-a", SESSION, "What do I sell?", daily_limit=20000))
```

**Windows (PowerShell):**

```powershell
$env:AWS_PROFILE = "learn"
$env:MODEL_ID = "in.anthropic.claude-haiku-5-5"
python try_chat.py
```

**Mac and Linux:**

```bash
export AWS_PROFILE=learn
export MODEL_ID=in.anthropic.claude-haiku-5-5
python3 try_chat.py
```

The second answer should mention lamps. Now change `SESSION` to `"lab-2"` and run only the second question. The assistant doesn't know, because that session has no history. You've just seen that the memory is in your table and not in the model.

### Step 4: Look at your data

In the console, open **Explore table items** and choose **Query** with `pk = SESSION#lab-1`. You'll see your messages in time order. Then query `pk = TENANT#shop-a` and find the token count.

### Step 5: Permissions for the application

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": ["dynamodb:GetItem", "dynamodb:PutItem", "dynamodb:UpdateItem", "dynamodb:Query"],
    "Resource": "arn:aws:dynamodb:ap-south-1:<account-id>:table/assistant-lab"
  }]
}
```

Look at what's missing. There's no `Scan`, so nobody can read the whole table by accident. There's no `DeleteTable`. If you add an index later, you must also allow `.../table/assistant-lab/index/*`, which people often forget.

### Step 6: Network setup

The lab needs no VPC. If your code runs in private subnets, add a **gateway endpoint** for DynamoDB. It has no hourly charge, and it keeps this traffic away from the NAT gateway.

### Step 7: Errors you will see and what they mean

| Error | What it means | What to do |
|---|---|---|
| `ValidationException: The provided key element does not match the schema` | You gave only `pk`, or the names or types are wrong | Give both `pk` and `sk`, with exactly the names in the table |
| `Float types are not supported. Use Decimal types instead` | You saved a Python `float` | Use `Decimal(str(value))` |
| `Object of type Decimal is not JSON serializable` | You returned a DynamoDB number directly from your API | Convert it with `int()` or `float()` |
| `ConditionalCheckFailedException` | Your condition wasn't true | Often this is expected: someone else did the work first |
| `ThrottlingException` or `ProvisionedThroughputExceededException` | Too much traffic, often to one key | Retry with increasing waits and check your partition key |
| `Item size has exceeded the maximum allowed size` | The item is over 400 KB | Move the large text to S3 |
| `Attribute name is a reserved keyword` | You used a word like `status` or `name` in an expression | Use a placeholder: `#s` with `ExpressionAttributeNames={"#s": "status"}` |

### Step 8: Cleanup

Delete the `assistant-lab` table, and the `memories` table if you created it.

### Development versus production

| In development | In production |
|---|---|
| Table created by hand | Table defined in code, with deletion protection turned on |
| No backups | Point-in-time recovery, so you can return to any second in the backup window |
| AWS owned encryption key | A customer managed KMS key if your security rules ask for it |
| Your own admin permissions | A role with only the needed actions |
| You read items in the console | Alarms on throttling and errors |

---

## PART G: Interview Preparation

**Question 1: How would you store chat history for an LLM application in DynamoDB?**

**Answer:**
I'd store each message as its own item. The partition key is the session ID and the sort key is the timestamp, so all messages of a session are stored together in time order. To build the prompt, I query that session in reverse order with a limit, which gives me the newest messages, and then I turn them around so that the oldest comes first. I add a TTL attribute so old conversations are deleted automatically. I also store who owns the session and check it on every request. For long conversations, I keep a running summary and send that together with the most recent messages, so the token cost doesn't keep growing.

**Why:**
This is the most common DynamoDB design question for AI roles. It shows whether you understand keys, ordering and token cost.

**Real-world example:**
A support assistant reads the newest 20 messages before each call. The read takes a few milliseconds even though the table holds conversations from hundreds of shops.

**Possible follow-up question:**
Why not keep the whole conversation in one item?

**Follow-up answer:**
An item is limited to 400 KB, each new message means paying to rewrite the whole item, and two writes at the same time can overwrite each other. Separate items avoid all three problems.

---

**Question 2: What is a hot partition, and how do you avoid it?**

**Answer:**
DynamoDB spreads data over partitions based on the partition key. One partition can serve up to 3,000 read units and 1,000 write units per second. If too many requests use the same key value, that partition gets throttled even though the rest of the table is idle. I avoid it by choosing a key with many different values, such as a session or user ID, and not something like a date or status. If one item is naturally very busy, such as a global counter, I split it into several items, write to a random one, and add them up when reading.

**Why:**
Throttling on a table that seems to have plenty of capacity is confusing unless you know this.

**Real-world example:**
A team stores all token usage logs under today's date as the key. During a big launch, writes are throttled. Changing the key to tenant plus date solves it.

**Possible follow-up question:**
Doesn't on-demand mode solve this?

**Follow-up answer:**
No. On-demand mode removes capacity planning for the table, but the limit for a single partition still applies. DynamoDB can separate busy keys onto their own partitions over time, but one very busy key value still has a limit.

---

**Question 3: How do you make sure a message from a queue is processed only once?**

**Answer:**
I can't prevent the message from being delivered twice, so I make processing it twice harmless. Before doing the work, I write an item with the message's unique ID and the condition `attribute_not_exists`. If the write succeeds, this worker owns the job. If it fails with a conditional check error, another worker already has it. I also store a status and an expiry time, so if a worker crashes halfway, the job can be picked up again later. In Python Lambda functions, I use the Powertools idempotency utility, which does this with DynamoDB.

**Why:**
Retries and duplicates are normal in cloud systems, and the interviewer wants to see that you plan for them.

**Real-world example:**
A worker sends summary emails. Without the check, a retry sends the same email twice.

**Possible follow-up question:**
Why isn't it enough to read the item first and then write it?

**Follow-up answer:**
Two workers can both read before either one writes, and both would see that nothing is there. The conditional write does the check and the write as one operation, so only one of them can win.

---

**Question 4: DynamoDB now supports vector search. When would you use it instead of OpenSearch?**

**Answer:**
I'd use it when the data already lives in DynamoDB and I need similarity search on it, for example long-term memory for an agent. The item and its embedding stay together, there's no pipeline to copy data to a second system, and with the user ID as the index partition key, each search stays within one user. I'd stay with OpenSearch when I need keyword search together with vectors, detailed text analysis, or aggregations, which is common in document search. I'd also check the limits: on-demand tables only, 100 results per search, and index settings that can't be changed after creation.

**Why:**
It tests whether you follow new features and can still judge them on their merits.

**Real-world example:**
A support product keeps customer memories in DynamoDB vector search, while its help centre search stays on OpenSearch because people search for exact error codes.

**Possible follow-up question:**
You saved a new memory and searched for it immediately, but it wasn't found. Why?

**Follow-up answer:**
The vector index is updated asynchronously, so it's eventually consistent. The item appears a short time later. If the current conversation needs that fact straight away, I keep it in the session and don't depend on the search.

---

## PART H: Production Notes and Troubleshooting

### What production teams do

They write down the access patterns before creating the table, and keep that list next to the code. They turn on point-in-time recovery and deletion protection. They wrap all database calls in one module, such as `history.py`, so the key format is defined in one place. If three different files each build the string `SESSION#...`, sooner or later one of them will be slightly different, and data will seem to disappear.

### Privacy

Chat history often contains names, addresses and health or money problems. Decide how long you keep it and set the TTL from the first day. Be able to delete everything about one person when they ask. That's much easier if their data is stored under their own key. Remember that backups contain the data for longer. Don't write message text into your logs.

### Troubleshooting guide

| What you notice | Where to look first |
|---|---|
| The assistant forgets the newest messages | `ScanIndexForward` is missing, or you read before the write finished |
| Costs suddenly increase | Someone added a Scan, or items became much larger |
| Throttling while total traffic is low | A hot partition. CloudWatch Contributor Insights shows the busiest keys |
| Expired items still appear | TTL can take a few days. Add a filter when reading |
| Query returns fewer items than expected | One response holds at most 1 MB. Continue with `LastEvaluatedKey` |
| An item isn't in the index | The item doesn't have the index's key attribute, or the index is still catching up |

### Resilience

Data is copied across three Availability Zones automatically. If your application must continue when a whole Region has problems, **global tables** keep copies in several Regions. This costs more, so use it only when the business really needs it ([41: Infrastructure as code and DR](../topic_09_production_architecture/41_iac_ha_dr.md)).

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. A model remembers nothing between calls. Your application stores the conversation and sends it again each time.
2. The partition key decides where an item is stored, and you must know it to read quickly. The sort key keeps related items together and in order.
3. In DynamoDB you list the questions first and design the keys to answer them. If you need a Scan, a question has no suitable key.
4. Conditional writes let only one worker win. `ADD` counts correctly when many requests run at once.
5. TTL deletes old items for you, but not at an exact time.
6. An item can hold 400 KB. Large text goes to S3, and DynamoDB keeps the location.
7. Vector search in DynamoDB is a good fit when the item and its embedding belong together, such as agent memory. For search that also needs exact keywords, OpenSearch is stronger.

**What a real AI Engineer takes away:** DynamoDB is where an AI application keeps its memory, its budgets and the state of its work. Write down the questions first, and the table design follows from them.

---

### References

- [Best practices for partition keys](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-partition-key-design.html)
- [Querying tables in DynamoDB](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Query.html)
- [Using time to live (TTL)](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/TTL.html)
- [DynamoDB throughput capacity](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/capacity-mode.html)
- [Using vector indexes in DynamoDB](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/VectorSearch.html)
- [Build semantic search with native vector support in DynamoDB](https://aws.amazon.com/blogs/database/build-semantic-search-with-native-vector-support-in-amazon-dynamodb/)

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Serverless applications.

**Previous:** [11: Amazon API Gateway](11_api_gateway.md) · **Next:** [13: Amazon SQS, SNS and EventBridge](13_messaging_events.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_03_serverless_applications/12_dynamodb.md)*
