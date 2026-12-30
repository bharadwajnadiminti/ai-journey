# 13: Amazon SQS, SNS and EventBridge

**[Topic 3: Serverless applications](../README.md#topic-3-serverless-applications)** · **Sub-topic 13 of 43** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [12: Amazon DynamoDB](12_dynamodb.md) · **Next:** [14: AWS Step Functions and AWS AppConfig](14_step_functions_appconfig.md)

---

## PART A: Topic Overview

### The problem these services solve

Imagine the first version of your document pipeline. The upload API receives a PDF, extracts the text, creates 200 embeddings, writes them to the vector store, asks a model for a summary, sends an email to the customer, and only then answers "Upload successful".

It works in your demo. In production, it breaks in several ways:

- The user waits 90 seconds, and the request hits the API timeout ([11: API Gateway](11_api_gateway.md)).
- Bedrock throttles at embedding number 140. Everything fails, and the user must upload the file again.
- The email service is down for five minutes. During that time no document can be indexed, even though email has nothing to do with indexing.
- A customer uploads 2,000 files at once. All 2,000 copies call Bedrock together, and most of them are rejected.

All these problems have the same cause: each step **waits for the next step directly**. If one step is slow or broken, everything before it is slow or broken too.

The solution is to put a message between the steps. The upload API writes a short note, "document 4512 was uploaded", and answers the user immediately. Other programs read that note and do their work at their own speed. If one of them is down, the note waits. This is called **asynchronous** or **event-driven** design, and it's how nearly all production AI pipelines are built.

AWS gives you three main services for passing these notes. Beginners mix them up because all three "send messages", but they do different jobs.

### The three services in plain words

**Amazon SQS (Simple Queue Service)** is a waiting line for work. One program puts messages in, and another takes them out and processes them. Each message is a piece of work that should be done **by one worker**. If the workers are busy, messages wait. If a worker crashes, the message comes back and another worker takes it.

*Use it when you think: "This work must be done, but not at this second."*

**Amazon SNS (Simple Notification Service)** sends one message to **many receivers at once**. You publish to a **topic**, and everything subscribed to that topic gets its own copy immediately. Receivers can be SQS queues, Lambda functions, web addresses, email or SMS.

*Use it when you think: "Several systems need to know about this now."*

**Amazon EventBridge** looks at the **content** of each event and decides where it goes. You describe what you're interested in, for example "PDF files uploaded to this bucket", and only matching events arrive. Many AWS services already send their events to it. It can also run things on a schedule.

*Use it when you think: "When something like this happens, these things should start."*

### How they work together in an AI application

You'll often use all three in one system:

1. A PDF arrives in S3, and S3 sends an event to **EventBridge**.
2. An EventBridge rule notices that it's a PDF in the `contracts/` folder and sends it to an **SQS** queue.
3. Workers take messages from the queue, a few at a time, and create the embeddings.
4. When a document fails repeatedly, a CloudWatch alarm publishes to an **SNS** topic, and the team gets an email.

---

## PART B: Important Concepts, Explained One at a Time

### 1. The life of one SQS message

Understanding this one story explains most SQS problems.

Your API puts a message in the queue: `{"document_id": "4512"}`. It now sits there safely, stored in several places. By default, it can wait up to 4 days, and you can set this to 14 days.

A worker asks the queue for messages and receives this one. The important part comes now: **SQS doesn't delete it**. It only hides it from other workers. The time it stays hidden is called the **visibility timeout**.

From here, one of two things happens:

- **The worker finishes.** It tells SQS to delete the message. The work is done.
- **The worker crashes or takes too long.** It never sends the delete request. When the visibility timeout ends, the message becomes visible again and another worker receives it.

That's why SQS is so reliable. No work is lost when a worker dies, because a message is deleted only after someone confirms that it's done. When Lambda reads the queue, Lambda deletes the messages for you if your function succeeds.

### 2. Choosing the visibility timeout

Suppose indexing a document takes 2 minutes and the visibility timeout is 30 seconds. After 30 seconds, SQS thinks the first worker has died and gives the message to a second worker. After 60 seconds, a third one gets it. You now pay for the same embeddings three times, and it looks as if your system is processing duplicates for no reason.

The timeout must be longer than the longest normal processing time. For Lambda, AWS recommends at least **six times the function's timeout**, which leaves room for retries when Lambda is throttled. A very long timeout has a price too: when a worker really crashes, the message stays hidden until the time is over. For work whose length varies a lot, a worker can extend the timeout while it's still busy. The maximum is 12 hours.

```text
the work takes 120 s

timeout 30 s     worker 1   |============ 120 s ============|
                 worker 2           |============ the same document =====...
                 worker 3                   |============ and again =====...

timeout long     worker 1   |============ 120 s ============| message deleted
enough                      |-------------- hidden ----------------- - - -
```

**How to read this diagram**

The lines are workers, and their length is time. A document takes 120 seconds.

1. **Timeout 30 s:** worker 1 begins. After 30 seconds, the queue thinks it has died and gives the message to worker 2, and after 60 seconds to worker 3. Nobody has died. Three workers are now doing the same thing, and you pay for the embeddings three times.
2. **Timeout long enough:** worker 1 begins, and the message stays hidden for the whole time. After 120 seconds, the worker is finished and deletes it. Nobody else has ever seen it.

The dashed end of the last line shows: if the worker finishes early, the rest of the time doesn't matter. The message has been deleted. The long timeout only has an effect if the worker really crashes. Then you wait longer until somebody else takes over.

**Remember:** choose the timeout by the longest normal processing time, not by the average.

### 3. Dead-letter queues: what to do with messages that never succeed

A customer uploads a damaged PDF. The worker fails to read it, the message returns, the next worker fails too, and this continues for days. Engineers call this a **poison message**. It wastes money, and it hides real problems in a flood of error logs.

A **dead-letter queue (DLQ)** solves it. It's a second, normal queue. You tell the first queue: "After 5 failed attempts, move the message there." The broken PDF leaves the pipeline, everything else continues, and you can look at the message later. When you've fixed the bug, SQS can move the messages back to the original queue. This is called a **redrive**.

A DLQ that nobody watches is useless. Always add an alarm that fires when it contains at least one message.

### 4. Standard and FIFO queues

A **standard queue** has almost no speed limit. In return, it makes two weaker promises. Messages usually arrive in order, but not always. Each message arrives **at least once**, so sometimes it arrives twice.

A **FIFO queue** (first in, first out) keeps the order and removes duplicates that are sent within 5 minutes. Order is kept inside a **message group**. If you use the document ID as the group ID, then "created", "updated" and "deleted" for document 4512 are processed in that order, while other documents are processed at the same time.

Use a standard queue by default and make your workers safe for duplicates ([12: DynamoDB](12_dynamodb.md)). Use FIFO when wrong order would cause wrong data. For example, if "delete" is processed before "update", a deleted document would come back into your search results.

### 5. Controlling the speed: how a queue protects your Bedrock quota

This is the biggest reason AI Engineers like queues. Suppose your account may make a limited number of embedding requests per minute, and 2,000 documents arrive at once.

Without a queue, 2,000 functions start and most calls fail. With a queue, you decide how many workers run at the same time. On the connection between SQS and Lambda, set **maximum concurrency** to, say, 10. Ten documents are processed at once and the other 1,990 wait. It takes longer, but everything succeeds, and nobody has to press retry.

Maximum concurrency is better for this than the reserved concurrency you saw in [10: Lambda](10_lambda.md). With reserved concurrency alone, Lambda may take a message from the queue and then find no free worker. The message goes back, but the attempt can count towards the DLQ limit. Good messages can end up in the DLQ without ever being processed. With maximum concurrency, Lambda doesn't take more than it can handle.

### 6. Fair queues: when one customer fills the queue

Customer A uploads 50,000 files on Monday morning. Customer B uploads one file a minute later and waits for hours behind all of A's files.

SQS has a feature for this called **fair queues**. When you send a message to a standard queue, add a `MessageGroupId` with the customer's ID. SQS notices when one customer uses most of the workers and then gives out other customers' messages first. Customer B's file is processed quickly, and A's files continue in the remaining capacity. You only change the sender. The workers stay the same.

### 7. SNS: one message, many copies

When a document has been indexed, three things should happen: the summary service writes a summary, the analytics service counts it, and the notification service tells the user. Your indexing code could call all three, but then it must know about all of them, and it changes each time a new one is added.

Instead, it publishes one message to an SNS topic called `document-indexed`. Each service has subscribed to that topic. Adding a fourth service needs no change to the indexing code.

SNS doesn't store messages for later. It delivers now and retries for a while, depending on the kind of receiver. For this reason, you normally subscribe an **SQS queue** for each service and not the service itself. If the summary service is down for an hour, its queue collects the messages and nothing is lost. This pattern is called **fan-out**, and it appears in many interviews.

### 8. EventBridge: sending events by their content

An EventBridge event is JSON with a common structure:

```json
{
  "source": "aws.s3",
  "detail-type": "Object Created",
  "detail": {
    "bucket": {"name": "contracts-in"},
    "object": {"key": "contracts/acme.pdf", "size": 482113}
  }
}
```

You write a pattern that describes the events you want:

```json
{
  "source": ["aws.s3"],
  "detail-type": ["Object Created"],
  "detail": {
    "bucket": {"name": ["contracts-in"]},
    "object": {"key": [{"wildcard": "contracts/*.pdf"}]}
  }
}
```

Only PDFs in the `contracts/` folder match. A `.png` file is ignored, no Lambda function starts, and you pay nothing for it. Without this filter, your function would start for each file and then have to decide for itself that there's nothing to do.

### 9. Event buses, and the new Custom Event Bus

Events travel on an **event bus**. Every AWS account has a **default bus**, where AWS services such as S3 send their events. For events from your own applications, you create your own bus.

There are now two kinds, and you'll see both names in the documentation:

- **Custom Event Bus - Classic** is the original kind. You write **rules**, and each rule has a pattern and up to a few targets. The default bus works this way too. Most tutorials and existing systems use it.
- **Custom Event Bus** is the newer kind, and AWS recommends starting with it for new applications. Here each consumer creates its own **subscriber** with a filter and one target. The bus also **keeps** the events for a time that you choose. A new consumer can therefore start from events of the past, a consumer can pause and continue later without losing anything, and events can be delivered in order.

Why would an AI Engineer care about replaying old events? Suppose you switch to a better embedding model. You can start a new subscriber from an earlier point in time, and it receives the "document uploaded" events from that period again, so your new index gets filled without a special script. This covers only the retention period you set. For documents older than that, you still list the bucket.

### 10. EventBridge Scheduler and Pipes

**EventBridge Scheduler** starts something at a certain time: "each night at 1 AM India time, run the evaluation", or once, "in 24 hours, remind this user". It supports time zones, so you don't have to convert to UTC yourself.

**EventBridge Pipes** connects one source to one target, for example a DynamoDB stream to a Step Functions workflow, with optional filtering in between. It replaces small Lambda functions whose only job is to pass data along.

### 11. Message size: send the address, not the document

A message in SQS can be up to **1 MiB**. For many years the limit was 256 KB, and many articles still say so. Even with the larger limit, don't put documents into messages. Put the text in S3 and send the location: `{"bucket": "...", "key": "..."}`. Messages stay small and cheap, and the worker always reads the current version of the file.

### 12. Which one do I choose?

| | SQS | SNS | EventBridge |
|---|---|---|---|
| Main job | Hold work until a worker is ready | Copy a message to many receivers | Send events to the right place by content |
| Who gets a message | One worker | All subscribers | Everyone whose pattern matches |
| Does it keep messages? | Yes, up to 14 days | No, it delivers with retries | The newer Custom Event Bus keeps them. Classic can archive them |
| Who controls the speed? | You, through the number of workers | The sender | The sender, so put a queue behind it for slow work |
| Typical AI use | Embedding and summary jobs | Alarms and fan-out to several queues | Reacting to S3 uploads, nightly evaluations |

If you're unsure, ask two questions. Does this work need to wait safely until someone is ready? Then you need SQS. Do several systems need to know about it? Then put SNS or EventBridge in front, and a queue behind it for each system.

```mermaid
flowchart TB
    A{"What do you need?"} -->|"work that somebody<br/>has to do once"| B["SQS"]
    A -->|"the same message<br/>for many receivers"| C["SNS"]
    A -->|"rules: who gets<br/>which event?"| D["EventBridge"]
    C -->|"often together"| B
    D -->|"often together"| B
```

**How to read this diagram**

Begin at the question at the top and take the arrow that describes your task.

1. **Work that somebody has to do once:** SQS. Example: embed this document. Ten workers may look into the queue, but each message goes to only one of them.
2. **The same message for many receivers:** SNS. Example: "document is ready". The search, the statistics and the notification all want to know.
3. **Rules, who gets which event:** EventBridge. Example: only PDFs from the folder `contracts/` go to the contract service.

Now look at the two arrows that lead back to SQS, "often together". SNS and EventBridge distribute messages, but they don't keep them for long. If a receiver is slow or broken, it might miss one. So you put a queue in front of each receiver. The distributor decides **who**, and the queue makes sure that it **arrives**.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: What happens to a message in SQS

```mermaid
stateDiagram-v2
    [*] --> Waiting: message is sent
    Waiting --> Hidden: a worker receives it
    Hidden --> Deleted: worker finishes and deletes it
    Hidden --> Waiting: worker crashes or is too slow
    Waiting --> DLQ: received 5 times without success
    Deleted --> [*]
    DLQ --> Waiting: redrive after the bug is fixed
```

**How to read this diagram**

These are the states of one message. The black dot at the top is the beginning.

1. **Waiting:** the message has been sent and is in the queue.
2. **Hidden:** a worker has received it. It isn't deleted, only invisible to the others.
3. **Deleted:** the worker is finished and has deleted it explicitly. That's the normal end.
4. **Back to Waiting:** the worker crashed or was too slow. The message becomes visible again, and somebody else takes it.
5. **DLQ:** after five attempts without success, it's put aside. Once you've repaired the bug, you send it back with a **redrive**.

The arrow from Hidden back to Waiting is what makes SQS reliable: no message is lost when a worker dies. But it has a price. The worker could've finished everything and crashed just before deleting. Then the work is done a second time. That's why your worker must be ready to see the same message twice.

Official reference: [Amazon SQS visibility timeout](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html)

### Diagram 2: Fan-out with one queue for each consumer

```mermaid
flowchart LR
    I["Indexing worker"] -->|"document-indexed"| T["SNS topic"]
    T --> Q1["SQS: summaries"] --> W1["Lambda: write a summary"]
    T --> Q2["SQS: analytics"] --> W2["Lambda: update counts"]
    T --> Q3["SQS: notifications"] --> W3["Lambda: tell the user"]
```

**How to read this diagram**

On the left, something happens once: a document has been indexed. On the right, three services want to know.

1. The indexing worker sends **one** message to the SNS topic. It doesn't know who's listening.
2. The topic copies the message into each of the three queues.
3. Behind each queue is its own function, which works at its own speed.

Cover the notification worker with your hand and imagine it's broken. Its queue grows, and the other two services don't notice anything. When it's repaired, it works through what has been waiting.

**And if you need a fourth service?** You add a queue and a function and connect them to the topic. The indexing worker isn't touched. Without the topic, you'd have to change its code for each new receiver.

Official reference: [Fanout Amazon SNS notifications to Amazon SQS queues](https://docs.aws.amazon.com/sns/latest/dg/sns-sqs-as-subscriber.html)

---

## PART D: AI Engineering Use Case

### The business problem

You work for a company that manages property documents: rental contracts, inspection reports and photos. About 3,000 files arrive per day from 40 property managers, mostly between 9 and 11 AM. For each document, the system must:

- make it searchable in the RAG assistant within 15 minutes,
- extract the key facts of rental contracts, such as rent, start date and notice period,
- check inspection reports for urgent problems such as a gas leak and alert a person immediately,
- run a quality check on the assistant each night.

### The design

```mermaid
flowchart TB
    S3["S3 bucket: property-docs"] --> DB["EventBridge default bus"]
    DB -->|"any PDF"| QI["SQS: index queue"]
    DB -->|"contracts/*.pdf"| QC["SQS: contract queue"]
    DB -->|"inspections/*.pdf"| QU["SQS: urgent-check queue"]
    QI --> WI["Lambda: chunk and embed<br/>max concurrency 10"]
    QC --> WC["Lambda: extract facts with Bedrock<br/>max concurrency 5"]
    QU --> WU["Lambda: classify urgency<br/>max concurrency 5"]
    WU -->|"urgent"| SNS["SNS topic: urgent-issues"]
    SNS --> P["SMS and email to the person on duty"]
    SCH["EventBridge Scheduler<br/>1 AM India time"] --> EV["Evaluation job"]
    QI --> D["Dead-letter queues"]
    QC --> D
    QU --> D
    D --> AL["CloudWatch alarm"] --> OPS["SNS topic: ai-team"]
```

**How to read this diagram**

Begin at the top with a new file, and follow the three arrows from EventBridge.

1. **"Any PDF":** each PDF goes into the index queue and becomes searchable.
2. **`contracts/*.pdf`:** contracts **also** go into the contract queue, where a model extracts the facts. So one contract starts two processes.
3. **`inspections/*.pdf`:** inspection reports also go into the urgent queue. If the model says "urgent", for example because of a gas leak, SNS sends an SMS to the person on duty.

Each worker has its own upper limit (10, 5 and 5), so that together they stay below the Bedrock quota, and a rush of ordinary documents doesn't slow down the urgent ones.

**At the bottom:** all three queues have a dead-letter queue, and it leads through an alarm to the team. **At the side:** the scheduler starts the evaluation at 1 AM. It has nothing to do with the files. It's only the time that triggers it.

### Following one file through the system

At 9:20, a manager uploads `inspections/flat-12.pdf`. S3 tells EventBridge. Two patterns match: "any PDF" and "inspection PDF". Each queue gets its own message. The file isn't copied, because both messages only contain its location.

The indexing queue has 1,400 messages at this time of day. The ten workers need a few minutes to get to this one, which is fine because the limit is 15 minutes.

The urgent-check queue is almost empty. A worker reads the report, asks a small, fast model "Is there an immediate danger to people?", and gets `urgent` with the reason "smell of gas in the kitchen". It publishes to the `urgent-issues` topic, and the person on duty gets an SMS about a minute after the upload.

This shows why there are **separate queues for work with different urgency**. If everything were in one queue, the gas leak would wait behind 1,400 ordinary documents.

### Why these decisions?

**Why EventBridge and not direct S3 notifications?** S3 can send events directly to one queue, and for a simple pipeline that's enough ([10: Lambda](10_lambda.md)). Here, the same file must go to different places depending on its folder, and more consumers will be added. With EventBridge, adding one doesn't touch the others.

**Why a maximum concurrency for each queue?** All three workers share the same Bedrock account limits. 10 + 5 + 5 keeps the total under the quota and guarantees that indexing can't take everything.

**Why does a person get the alert, and why isn't the report handled automatically?** The model can be wrong. A false alarm costs a phone call. A missed gas leak could cost a life. That's also why the prompt says "if you're not sure, answer urgent".

### What can go wrong

| Problem | What you'd notice | What the design does |
|---|---|---|
| Bedrock is throttled for 10 minutes | Queues grow | Messages come back and are retried. No files are lost |
| A scanned PDF with no text | The same message fails 5 times | It goes to the DLQ, and the alarm informs the team |
| The same event arrives twice | The file is processed twice | Chunk IDs are fixed, so the second run overwrites the first ([10: Lambda](10_lambda.md)) |
| A new version of the worker has a bug | The DLQ fills up quickly | Fix the bug, then redrive the DLQ. No customer has to upload again |

---

## PART E: Integration with AI Engineering Technologies

### Sending work to a queue from FastAPI

```python
# api.py
import json
import os
import uuid

import boto3
from fastapi import FastAPI, status
from pydantic import BaseModel

app = FastAPI()
sqs = boto3.client("sqs")
jobs = boto3.resource("dynamodb").Table(os.environ["JOBS_TABLE"])


class SummaryRequest(BaseModel):
    document_key: str


@app.post("/summaries", status_code=status.HTTP_202_ACCEPTED)
def create_summary(body: SummaryRequest):
    tenant_id = "tenant-from-token"      # in a real app, read it from the verified login token
    job_id = uuid.uuid4().hex

    # Save the job first, so a status request always finds something.
    jobs.put_item(Item={"pk": f"JOB#{job_id}", "sk": "STATUS", "tenant": tenant_id, "state": "PENDING"})

    sqs.send_message(
        QueueUrl=os.environ["SUMMARY_QUEUE_URL"],
        MessageBody=json.dumps({"job_id": job_id, "key": body.document_key}),
        MessageGroupId=tenant_id,        # turns on fair queues for a standard queue
    )
    return {"job_id": job_id}
```

There's a small gap here. If the program crashes after `put_item` and before `send_message`, the job stays `PENDING` forever. For important work, teams start the message from a DynamoDB stream, so the message is created whenever the item exists. For a summary, it's often enough to mark jobs as failed when they've been pending for more than an hour.

### Processing the queue with Lambda and Powertools

```python
# worker.py
import json
import os

import boto3
from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.batch import BatchProcessor, EventType, process_partial_response
from aws_lambda_powertools.utilities.data_classes.sqs_event import SQSRecord

logger = Logger(service="summary-worker")
processor = BatchProcessor(event_type=EventType.SQS)
bedrock = boto3.client("bedrock-runtime")
s3 = boto3.client("s3")
jobs = boto3.resource("dynamodb").Table(os.environ["JOBS_TABLE"])


def handle_record(record: SQSRecord) -> None:
    message = json.loads(record.body)
    key = {"pk": f"JOB#{message['job_id']}", "sk": "STATUS"}

    # A repeated message for a finished job is ignored, so we don't pay for tokens twice.
    if jobs.get_item(Key=key).get("Item", {}).get("state") == "DONE":
        return

    text = s3.get_object(Bucket=os.environ["DOCS_BUCKET"], Key=message["key"])["Body"].read().decode("utf-8")
    response = bedrock.converse(
        modelId=os.environ["MODEL_ID"],
        messages=[{"role": "user", "content": [{"text": f"Summarise in 5 sentences:\n\n{text}"}]}],
        inferenceConfig={"maxTokens": 400},
    )
    blocks = response["output"]["message"]["content"]
    summary = "".join(block["text"] for block in blocks if "text" in block)

    jobs.update_item(
        Key=key,
        UpdateExpression="SET #s = :done, summary = :summary",
        ExpressionAttributeNames={"#s": "state"},
        ExpressionAttributeValues={":done": "DONE", ":summary": summary},
    )


def handler(event, context):
    # Runs handle_record for each message and reports only the failed ones back to SQS.
    return process_partial_response(
        event=event, record_handler=handle_record, processor=processor, context=context
    )
```

If `handle_record` raises an error for one message, Powertools catches it and continues with the others. In the end it reports only the failed one. You write the code for one message and don't worry about the batch. Remember to turn on **Report batch item failures** in the trigger, otherwise this report is ignored.

### A worker in a Docker container

Some work doesn't suit Lambda, such as OCR with a large local model or jobs that take an hour. Then a container on ECS ([sub-topic 27](../topic_06_containers_on_aws/27_ecs_fargate.md)) reads the queue itself:

```python
import os
import boto3

sqs = boto3.client("sqs")
QUEUE_URL = os.environ["QUEUE_URL"]


def process(body: str) -> None:
    print("working on", body)     # your real work goes here


while True:
    # WaitTimeSeconds=20 is long polling: wait for messages and don't ask again and again.
    result = sqs.receive_message(QueueUrl=QUEUE_URL, MaxNumberOfMessages=5, WaitTimeSeconds=20)
    for message in result.get("Messages", []):
        try:
            process(message["Body"])
        except Exception as error:
            print("failed, SQS will deliver it again:", error)
            continue
        # Delete only after success. This line is what Lambda does for you.
        sqs.delete_message(QueueUrl=QUEUE_URL, ReceiptHandle=message["ReceiptHandle"])
```

### Publishing your own events

```python
import json
import boto3

events = boto3.client("events")


def document_indexed(document_id: str, chunks: int) -> None:
    result = events.put_events(Entries=[{
        "EventBusName": "ai-platform",
        "Source": "rag.indexer",
        "DetailType": "Document Indexed",
        "Detail": json.dumps({"document_id": document_id, "chunks": chunks}),
    }])
    # put_events doesn't raise an error if a single event was rejected, so always check.
    if result["FailedEntryCount"]:
        raise RuntimeError(result["Entries"])
```

### LangGraph and agents

An agent that runs for minutes should be started from a queue and not inside an HTTP request. The worker takes the message, continues the graph with its `thread_id`, and saves its state ([12: DynamoDB](12_dynamodb.md)). If the worker crashes, the message comes back and the next worker continues from the last saved step.

Be careful with an agent's **tools** in this setup. If the agent sent an email and then crashed, the retry could send it again. Tools that change something in the real world need the duplicate protection from [12: DynamoDB](12_dynamodb.md).

### When you don't need speed: Bedrock batch inference

If you have 50,000 documents to classify and the result is needed tomorrow, you may not need a queue at all. With Bedrock batch inference, you put all prompts in a file on S3, start one job, and collect the results later. It costs less than calling the model one by one for the models that support it. Queues are for work that arrives continuously. Batch is for a large pile that already exists.

---

## PART F: Practical Implementation

> **Cost:** SQS, SNS and EventBridge charge per message or event, and this lab uses a handful. Queues have no hourly cost.

### Step 1: Create the queue and its dead-letter queue

First create the dead-letter queue:

```shell
aws sqs create-queue --queue-name lab-dlq --profile learn
```

The main queue needs a few settings. Create a file called `queue.json` for them. `RedrivePolicy` says where a message goes after three failed attempts. It's text inside JSON, and that's why there's a `\` in front of its quotation marks.

```json
{
  "VisibilityTimeout": "60",
  "RedrivePolicy": "{\"deadLetterTargetArn\":\"arn:aws:sqs:ap-south-1:<account-id>:lab-dlq\",\"maxReceiveCount\":\"3\"}"
}
```

```shell
aws sqs create-queue --queue-name lab-queue --attributes file://queue.json --profile learn
```

The answer contains the `QueueUrl`. You'll need it in the next step.

### Step 2: Watch a message disappear and come back

This exercise teaches you more about SQS than any text. Run it slowly.

```shell
aws sqs send-message --queue-url YOUR_QUEUE_URL --message-body "document 4512" --profile learn
```

Receive it. You get the text and a receipt handle:

```shell
aws sqs receive-message --queue-url YOUR_QUEUE_URL --profile learn
```

Receive again right away. You get nothing, because the message is hidden:

```shell
aws sqs receive-message --queue-url YOUR_QUEUE_URL --profile learn
```

Wait a little more than 60 seconds, and then receive again. It's back:

```shell
aws sqs receive-message --queue-url YOUR_QUEUE_URL --profile learn
```

You received the message and never deleted it, so SQS assumed that you had crashed. Receive it a third time after another minute, wait again, and try once more. Now it's gone from the main queue. Look in `lab-dlq` and you'll find it there.

### Step 3: Connect S3 to the queue through EventBridge

1. In your bucket, open **Properties > Amazon EventBridge** and turn on notifications.
2. In **EventBridge > Rules**, create a rule on the **default** bus with the pattern from [Part B](#part-b-important-concepts-explained-one-at-a-time). Use your own bucket name.
3. Choose `lab-queue` as the target. The console adds the permission that allows EventBridge to write to the queue.
4. Upload one PDF to `contracts/` and one text file. Check that only the PDF produces a message.

If nothing arrives, use the pattern tester in the EventBridge console before changing anything else. Most problems are a small difference between the pattern and the real event.

### Step 4: Get an email when something fails

1. Create an SNS topic `ai-team-alerts`, subscribe your email address, and confirm it in the email you receive.
2. In CloudWatch, create an alarm on the metric `ApproximateNumberOfMessagesVisible` of `lab-dlq`, with the condition "greater than or equal to 1", and choose the topic as its action.
3. Send a message to the DLQ and wait for the email.

### Step 5: Permissions

The sender needs only `sqs:SendMessage` on this queue. The worker needs `sqs:ReceiveMessage`, `sqs:DeleteMessage` and `sqs:GetQueueAttributes`. When a **service** such as EventBridge or SNS writes to your queue, the permission goes in the **queue's own policy**, limited to that rule or topic:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": {"Service": "events.amazonaws.com"},
    "Action": "sqs:SendMessage",
    "Resource": "arn:aws:sqs:ap-south-1:<account-id>:lab-queue",
    "Condition": {"ArnEquals": {"aws:SourceArn": "arn:aws:events:ap-south-1:<account-id>:rule/pdf-uploaded"}}
  }]
}
```

### Step 6: Defining it in code

```yaml
Transform: AWS::Serverless-2016-10-31
Resources:
  SummaryDLQ:
    Type: AWS::SQS::Queue
    Properties: {MessageRetentionPeriod: 1209600}      # 14 days, so you have time to look
  SummaryQueue:
    Type: AWS::SQS::Queue
    Properties:
      VisibilityTimeout: 720                           # 6 x the function timeout
      RedrivePolicy: {deadLetterTargetArn: !GetAtt SummaryDLQ.Arn, maxReceiveCount: 5}
  SummaryWorker:
    Type: AWS::Serverless::Function
    Properties:
      Runtime: python3.13
      Handler: worker.handler
      CodeUri: src/
      Timeout: 120
      Events:
        Queue:
          Type: SQS
          Properties:
            Queue: !GetAtt SummaryQueue.Arn
            BatchSize: 5
            ScalingConfig: {MaximumConcurrency: 10}    # protects the Bedrock quota
            FunctionResponseTypes: [ReportBatchItemFailures]
  DlqAlarm:
    Type: AWS::CloudWatch::Alarm
    Properties:
      Namespace: AWS/SQS
      MetricName: ApproximateNumberOfMessagesVisible
      Dimensions: [{Name: QueueName, Value: !GetAtt SummaryDLQ.QueueName}]
      Statistic: Maximum
      Period: 60
      EvaluationPeriods: 1
      Threshold: 1
      ComparisonOperator: GreaterThanOrEqualToThreshold
```

The role for the function and the alarm action are left out to keep the example short.

### Step 7: Network setup

The lab needs no VPC. Workers in private subnets reach SQS, SNS and EventBridge through interface VPC endpoints, or through a NAT gateway.

### Step 8: Errors you will see and what they mean

| What you notice | What it means | What to do |
|---|---|---|
| The same message is processed again and again | The visibility timeout is too short, or your code never deletes it | Increase the timeout, and check that success leads to a delete |
| `AccessDenied` when an event should reach the queue | The queue policy doesn't allow the service | Add the statement from Step 5 |
| An encrypted queue receives nothing from SNS or EventBridge | The KMS key policy doesn't allow that service | Allow the service to use the key |
| The rule matches, but the target doesn't run | Missing permission or a failing target | Check the rule's `FailedInvocations` metric and add a DLQ to the target |
| `ReceiptHandleIsInvalid` or an expired handle | You tried to delete too late, and the message was already given out again | Increase the visibility timeout |
| Email alerts don't arrive | The SNS subscription wasn't confirmed | Click the link in the confirmation email |

### Step 9: Cleanup

Delete the EventBridge rule, both queues, the SNS topic and the alarm. Turn off EventBridge notifications on the bucket.

### Development versus production

| In development | In production |
|---|---|
| One queue for everything | Separate queues by type of work and urgency |
| You look at the queue by hand | Alarms on DLQ content and on the age of the oldest message |
| Default 30-second visibility timeout | Timeout based on measured processing time |
| Unlimited workers | Maximum concurrency based on model quotas |
| Failed messages are ignored | A written procedure for looking at the DLQ and redriving |

---

## PART G: Interview Preparation

**Question 1: What is the difference between SQS, SNS and EventBridge?**

**Answer:**
SQS is a queue: it stores work until a worker takes it, and each message is meant to be processed by one worker. SNS is publish and subscribe: it immediately sends a copy of each message to all subscribers and doesn't keep it for later. EventBridge is an event router: it looks at the content of an event and sends it to the targets whose pattern matches, and it receives events from many AWS services without extra code. In practice I combine them. EventBridge or SNS distributes the event, and each consumer has its own SQS queue, so it can work at its own speed and nothing is lost if it's down.

**Why:**
This is a standard question. A good answer explains the job of each service and how they're used together.

**Real-world example:**
A PDF upload goes through EventBridge to two queues. One worker creates embeddings, and another extracts contract facts. An alarm uses SNS to email the team.

**Possible follow-up question:**
Why not let EventBridge call the Lambda function directly?

**Follow-up answer:**
For quick and small work that's fine. For slow AI work, I want a queue in between, because it holds the messages during a burst and lets me limit how many run at once. Without that, 2,000 uploads would start up to 2,000 functions and hit the Bedrock quota.

---

**Question 2: 10,000 documents arrive at once and Bedrock starts throttling. How do you design for that?**

**Answer:**
I put an SQS queue in front of the workers and set maximum concurrency on the trigger, based on the model quota and the average time per document. The extra documents wait in the queue. Inside the worker I use retries with increasing waits and some randomness, so workers don't all retry at the same moment. If a document still fails, the message returns to the queue, and after several attempts it goes to a dead-letter queue with an alarm. I'd watch the age of the oldest message to see whether we finish in time. If we don't, I'd ask for a higher quota or use batch inference for work that isn't urgent.

**Why:**
Model quotas are the main bottleneck of real AI pipelines.

**Real-world example:**
If one worker processes a document in 6 seconds, it handles 10 per minute. Ten workers handle 100 per minute, so 10,000 documents take about 100 minutes. This simple calculation tells you whether the design meets the business requirement.

**Possible follow-up question:**
Why maximum concurrency on the trigger and not reserved concurrency on the function?

**Follow-up answer:**
With only reserved concurrency, Lambda can take messages from the queue and then have no free capacity to process them. They go back, but the failed attempt can count towards the dead-letter limit. Maximum concurrency stops Lambda from taking more messages than it can handle.

---

**Question 3: Messages are being processed twice. What are the possible causes, and what do you do?**

**Answer:**
The most common cause is a visibility timeout that's shorter than the processing time, so SQS gives the message to a second worker while the first is still busy. Another cause is a batch where one message failed and the whole batch was retried, because partial batch responses weren't turned on. And a standard queue can sometimes deliver a message twice even if everything is configured correctly. I'd fix the timeout and the batch reporting. In any case, I'd make the worker idempotent, for example with fixed chunk IDs and a conditional write in DynamoDB, because duplicates can never be ruled out completely.

**Why:**
It checks whether you can find the cause and also whether you accept that duplicates are normal.

**Real-world example:**
A worker is changed to use a slower, better model. Processing time grows from 20 to 50 seconds, but the visibility timeout stays at 30. The Bedrock bill doubles with no change in traffic.

**Possible follow-up question:**
Does a FIFO queue solve it?

**Follow-up answer:**
It removes duplicates sent by the producer within 5 minutes and keeps the order inside a group. But if a worker does the work and crashes before deleting the message, the message is still delivered again. So the worker must be idempotent with FIFO as well.

---

**Question 4: One large customer is blocking all the others in your processing queue. What would you do?**

**Answer:**
First, I'd turn on SQS fair queues by sending the customer ID as the message group ID on the standard queue. SQS then prefers messages from the other customers when one of them is using most of the workers. If the difference is part of the product, for example paid and free plans, I'd use separate queues with their own concurrency limits. I'd also measure the waiting time for each customer, because an average hides the problem.

**Why:**
Many AI products are shared by several customers, and this problem appears as soon as one of them is much bigger than the rest.

**Real-world example:**
A customer imports its archive of 50,000 files. With fair queues, other customers' single uploads are still processed quickly.

**Possible follow-up question:**
Do fair queues limit how much the large customer can use?

**Follow-up answer:**
No. When nobody else has messages waiting, the large customer can use all workers. That's good, because capacity isn't wasted. If I need a real limit on usage or cost, I add a budget for each customer in the application.

---

## PART H: Production Notes and Troubleshooting

### The numbers to watch

**Age of the oldest message** is the best single number for a queue. The number of messages alone doesn't tell you much: 5,000 messages may be fine if they're finished in two minutes. An oldest message that has waited for 40 minutes, when you promised 15, is a problem.

**Messages in the dead-letter queue** should be zero. **Failed invocations** of EventBridge rules should also be zero.

### What to do when the DLQ has messages

1. Read two or three of them. Is it one broken file, or is everything failing?
2. Find the matching error in the logs with the message ID.
3. Fix the cause. If it's a broken file, mark the document as failed and tell the user.
4. Redrive the messages at a limited speed, and watch the queue while you do it.

Don't redrive first and hope for the best. The same messages will fail again and come back.

### Mistakes seen in real systems

| Mistake | What it leads to |
|---|---|
| A Lambda function writes into the same bucket that triggers it | An endless loop that costs real money. Use a different bucket or a strict folder pattern |
| Whole documents inside messages | Size limits, and old versions being processed |
| Personal data in messages and logs | Data that's hard to find and delete later. Send IDs |
| One queue for fast and slow work | Urgent work waits behind slow work |
| Event names and fields change without notice | Consumers break silently. Add a version field and only add new fields |

### Cost

The messages themselves are cheap. What costs money is the work they start. A retry loop around an LLM call pays for the tokens every time, so a low number of attempts, such as 3 to 5, and a DLQ also protect your budget.

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. If each step waits for the next one directly, one slow or broken step breaks everything. A message between the steps solves this.
2. SQS stores work for one worker, SNS sends copies to many receivers, and EventBridge sends events to the right place depending on their content.
3. SQS hides a message while someone works on it and deletes it only after success. If the worker crashes, the message returns.
4. The visibility timeout must be longer than the work takes. A dead-letter queue collects what never succeeds, and it needs an alarm.
5. Maximum concurrency turns a sudden rush of documents into a steady flow that fits your Bedrock quota.
6. A message can arrive twice. Workers must be written so that this does no harm.
7. Send the location of a document, not the document.

**What a real AI Engineer takes away:** put a queue in front of everything that's slow, limited or likely to fail. In AI applications, that's nearly every model call that a user isn't waiting for.

---

### References

- [Amazon SQS visibility timeout](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html)
- [Amazon SQS fair queues](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-fair-queues.html)
- [SQS maximum message size of 1 MiB](https://aws.amazon.com/about-aws/whats-new/2025/08/amazon-sqs-max-payload-size-1mib/)
- [Scaling of SQS triggers in Lambda](https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-scaling.html)
- [Fan-out from SNS to SQS](https://docs.aws.amazon.com/sns/latest/dg/sns-sqs-as-subscriber.html)
- [What is Amazon EventBridge?](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-what-is.html)
- [EventBridge Custom Event Bus](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-custom-bus.html)
- [S3 events in EventBridge](https://docs.aws.amazon.com/AmazonS3/latest/userguide/EventBridge.html)
- [EventBridge Scheduler](https://docs.aws.amazon.com/scheduler/latest/UserGuide/what-is-scheduler.html)

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Serverless applications.

**Previous:** [12: Amazon DynamoDB](12_dynamodb.md) · **Next:** [14: AWS Step Functions and AWS AppConfig](14_step_functions_appconfig.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_03_serverless_applications/13_messaging_events.md)*
