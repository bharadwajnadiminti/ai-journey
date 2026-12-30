# 10: AWS Lambda

**[Topic 3: Serverless applications](../README.md#topic-3-serverless-applications)** · **Sub-topic 10 of 43** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [9: AWS KMS](../topic_02_storage_compute_network/09_aws_kms.md) · **Next:** [11: Amazon API Gateway](11_api_gateway.md)

---

## PART A: Topic Overview

### What Lambda is, explained from scratch

When you write a Python script on your laptop, you run it yourself: you open a terminal, type `python app.py`, and it runs until it finishes. If you want that script to run on a server so other people or other systems can use it, normally you would need a machine that is always switched on: an EC2 instance ([sub-topic 5](../topic_02_storage_compute_network/05_amazon_ec2.md)). You would install Python on it, copy your code, keep it patched, watch its CPU, and pay for it every hour, even at 3 AM when nobody is using it.

AWS Lambda removes all of that. You give AWS only your function (for example, a Python function called `handler`) and tell it **when** to run. AWS keeps your code stored, and the moment something happens that you care about, it starts a small, isolated environment, runs your function, and then stops. You pay only for the milliseconds your code actually ran and for the number of times it ran. If nothing happens all night, you pay nothing for the night.

That "something happens" is called an **event**. An event is just a piece of JSON that describes what happened. Some real examples you will meet as an AI Engineer:

- A user uploads a PDF to an S3 bucket. S3 sends an event that says "bucket `contracts-in`, file `acme-msa.pdf` was created". Lambda runs your code, which reads the PDF, splits it into chunks, creates embeddings with Bedrock Titan and stores them in your vector database.
- A frontend sends an HTTP request `POST /ask` with a question. API Gateway ([sub-topic 11](11_api_gateway.md)) turns that request into an event and Lambda runs your RAG code to answer it.
- A message lands in an SQS queue ([sub-topic 13](13_messaging_events.md)) saying "re-embed document 4512". Lambda picks it up and processes it.
- A schedule fires every night at 1 AM. Lambda runs your evaluation script against your RAG system and writes the scores to S3.
- An AI agent decides to call the tool `get_order_status`. That tool is a Lambda function behind AgentCore Gateway ([sub-topic 19](../topic_04_bedrock/19_bedrock_agents.md)), and it runs only when the agent calls it.

So the simplest definition is: **Lambda runs your code in response to events, scales automatically, and charges only while your code is running.**

### Why an AI Engineer uses Lambda so much

Most AI applications are not one big program. They are many small steps glued together: a document arrives, it gets parsed, chunked, embedded and indexed; a question arrives, it gets rewritten, retrieved, reranked and answered; a nightly job evaluates quality. Each step is small, runs for seconds, and happens at unpredictable times. Running a dedicated server for each step wastes money and effort. Lambda is the natural way to run these small steps on AWS.

In a typical AI team on AWS, you will write Lambda functions for:

- **Document ingestion**: triggered by S3 uploads, often through an SQS queue so bursts are smoothed out.
- **Embedding workers**: read batches of chunks, call Titan Embeddings, write vectors to OpenSearch or pgvector.
- **Small APIs**: a lightweight `/ask` endpoint for an internal tool, or a webhook for a Slack bot.
- **Agent tools**: each tool an agent can call (look up a customer, create a ticket) is usually one small Lambda function with tightly limited permissions.
- **Workflow steps**: Step Functions ([sub-topic 14](14_step_functions_appconfig.md)) calls Lambda functions for each step of a longer pipeline.
- **Scheduled jobs**: nightly re-indexing, evaluation runs, cost reports, cleaning up old data.

### What problem it solves for you

Without Lambda you would have to decide how many servers to run. Too few, and your ingestion pipeline falls behind on the day a customer uploads 5,000 contracts. Too many, and you pay for idle machines. With Lambda, if 500 files arrive at once, AWS can run hundreds of copies of your function in parallel, and when the files are done, the copies disappear. You also don't patch operating systems or Python versions on servers; AWS handles that for its managed runtimes.

Lambda also comes pre-connected to most AWS services. You don't write code that keeps checking S3 for new files or loops forever reading from SQS. You configure a **trigger**, and Lambda receives the events for you, including retries when something fails.

### Where Lambda stops being the right tool

Lambda has limits you must design around. A single invocation can run for at most **30 minutes**. This limit was 15 minutes for many years, so older tutorials and interview answers still say 15. A function can have at most 10,240 MB of memory, and CPU power grows with the memory you choose. A normal (buffered) request or response can be at most 6 MB. Standard Lambda has no GPUs, so you don't run your own large models inside it; you call Bedrock or a SageMaker endpoint from it.

There is also an important cost detail for AI work. When your function calls an LLM and waits 20 seconds for the answer, you are billed for those 20 seconds of memory even though your code is just waiting. For a few thousand requests that is nothing. For millions of chat requests a day, a container service like ECS Fargate ([sub-topic 27](../topic_06_containers_on_aws/27_ecs_fargate.md)) may be cheaper and simpler.

A practical rule many AI teams follow:

| Kind of work | Where it usually runs |
|---|---|
| Short, event-driven steps (ingestion, embedding, tools, webhooks, scheduled jobs) | Lambda |
| A chat API with long streaming responses and steady traffic all day | ECS Fargate |
| Multi-step processes with waiting, retries and human approval | Step Functions, or Lambda durable functions |
| Running your own model on GPUs | SageMaker endpoints, or ECS/EKS on GPU instances |

### Recent changes you should know about

AWS has added several capabilities recently, and the official docs now describe them alongside classic Lambda:

- **Durable functions** (launched December 2025): you write a multi-step workflow as normal Python code using "steps" and "waits". Lambda saves progress after each step, can pause for up to a year without charging for compute while it waits (for example, waiting for a human to approve an AI-generated refund), and resumes after failures. It supports Python 3.13/3.14 and Node.js 22/24, and Region coverage is expanding.
- **Lambda Managed Instances**: Lambda functions that run on EC2 capacity in your account, which AWS manages for you. One environment can handle many requests at once, asynchronous and queue-driven invocations can run up to 90 minutes, and GPU-backed functions are possible. You pay EC2-style prices and can use Savings Plans.
- **Response streaming**: a function can send its response in pieces as it is produced (up to 200 MB). This is how you show LLM tokens to a user as they are generated. Natively it is supported on the Node.js runtimes; for Python you use the Lambda Web Adapter or a custom runtime (explained in [Part E](#part-e-integration-with-ai-engineering-technologies)).
- **Web Functions and MicroVMs**: newer Lambda variants. Web Functions run web apps and API backends as serverless HTTP servers. The classic event-driven model this topic teaches is now called **Event Functions** in the documentation. You don't need the new variants to start, but you should recognise the names.

---

## PART B: Important Concepts, Explained One at a Time

### 1. The function, the handler and the event

A Lambda function is your code plus its settings. In Python, the code has a **handler**, a normal function that Lambda calls with two arguments:

```python
def handler(event, context):
    # event: a Python dict built from the JSON that describes what happened
    # context: information about this run (request ID, time remaining, memory limit)
    return {"status": "ok"}
```

You tell Lambda where the handler is as `file_name.function_name`, for example `app.handler`. The shape of `event` depends on what triggered the function. An S3 upload event contains the bucket name and object key. An API Gateway event contains the HTTP method, path, headers and body. An SQS event contains a list of messages. A large part of writing Lambda functions is knowing which event shape you will receive. The console has sample test events for each source, and AWS SAM can generate them for you (`sam local generate-event s3 put`).

### 2. What actually happens when your function runs: init, invoke and cold starts

When an event arrives and no copy of your function is ready, Lambda creates a new **execution environment**: a tiny, isolated virtual machine with your chosen runtime (for example Python 3.13). It downloads your code and runs everything at the top level of your file, outside the handler. This setup stage is called the **init phase**. Then it calls your handler with the event (the **invoke phase**).

After the handler returns, Lambda does not throw the environment away immediately. If another event arrives soon, it reuses the same environment and skips the init phase entirely. That is why experienced engineers put expensive setup at the top level of the file:

```python
import boto3

# Runs once per environment (during init), then reused by every invocation in that environment.
bedrock = boto3.client("bedrock-runtime")

def handler(event, context):
    # Runs on every invocation. Uses the already-created client.
    ...
```

A **cold start** is the extra delay when Lambda must create a new environment and run init. For a small Python function it might be a few hundred milliseconds. If your file imports heavy libraries (large ML packages, a full LangChain install), init can take several seconds. A user waiting for a chatbot answer will notice that.

You reduce cold starts by keeping dependencies small, importing heavy modules only where they're needed, and giving the function more memory (which also gives it more CPU, so init runs faster). You can also turn on **SnapStart**: Lambda saves a snapshot of the initialised environment and restores it instead of re-running init. Or you can pay for **provisioned concurrency**: Lambda keeps a number of environments initialised and waiting at all times, so there are no cold starts, but you are billed for them every hour.

### 3. The three ways a function gets invoked

How a function is invoked decides who waits for the result and who handles failures. This matters a lot when you design ingestion pipelines.

**Synchronous invocation.** The caller sends the event and waits for the answer. API Gateway calling your `/ask` function works this way: the user's HTTP request stays open until your function returns. If your function fails, the caller gets an error and decides whether to retry.

**Asynchronous invocation.** The caller hands the event to Lambda and immediately gets "accepted" back, without waiting. S3 event notifications and EventBridge work this way. Lambda puts the event in its own internal queue and runs your function. If your function throws an error, Lambda retries it (twice by default). If it still fails, Lambda can send the failed event to an **on-failure destination** (for example an SQS queue or SNS topic) so you can inspect it later instead of losing it.

**Event source mapping (polling).** For SQS queues, Kinesis streams, DynamoDB Streams and Kafka, Lambda itself polls the source, collects a batch of records and invokes your function with the batch. This is the pattern you will use most for AI ingestion: S3 sends events into an SQS queue, and Lambda reads the queue in batches of, say, 5 messages. The queue holds work during bursts, and Lambda processes it at a speed you control.

```mermaid
flowchart LR
    subgraph S["synchronous"]
        A["API Gateway"] <-->|"waits for the answer"| F1["function"]
    end
    subgraph Y["asynchronous"]
        B["S3 event"] -->|"accepted, doesn't wait"| Q1["internal queue"] --> F2["function"]
    end
    subgraph P["polling"]
        Q2["SQS queue"] -->|"Lambda fetches batches"| F3["function"]
    end
```

**How to read this diagram**

There are three boxes, one for each way of starting a function. Look at who's waiting.

1. **Synchronous:** the arrow has two heads. API Gateway calls the function and **waits** for the answer. If an error occurs, the caller gets it and has to decide whether to try again.
2. **Asynchronous:** S3 reports an event and doesn't wait. Lambda puts it into its own internal queue and starts the function from there. If the function fails, Lambda repeats it twice by itself.
3. **Polling:** nobody calls the function. Lambda itself looks into your SQS queue and fetches messages in batches. If the function fails, the messages become visible again in the queue.

**Why this matters:** the question "what happens if my function fails?" has three different answers. So for each function, you should first know which of the three boxes it's in.

### 4. Concurrency: how Lambda scales, and how you stop it scaling too much

**Concurrency** is the number of copies of your function running at the same moment. If 300 messages arrive and each takes 2 seconds, Lambda may run many environments in parallel to keep up. By default an AWS account can run 1,000 concurrent executions per Region (new accounts can start lower), and you can request more.

For AI work, unlimited scaling is often a problem rather than a benefit. Bedrock has quotas: an embedding model allows a certain number of requests per minute. If 800 copies of your embedding function start at once, Bedrock will reject many of them with `ThrottlingException`. You protect downstream services with **reserved concurrency**. Setting reserved concurrency to 20 means "this function never runs more than 20 copies at once", and it also guarantees those 20 are always available to it. With an SQS queue in front, extra work simply waits in the queue until a copy is free.

```text
800 messages in the queue, the embedding model can take about 20 at the same time

no limit               800 copies  ->  Bedrock  ->  ThrottlingException, retries, chaos
reserved: 20            20 copies  ->  Bedrock  ->  works steadily, the rest waits in the queue
```

**How to read this diagram**

The starting point is the same in both lines: 800 documents are waiting in the queue, and the embedding model can process about 20 at the same time.

1. **Without a limit:** Lambda is eager and starts more and more copies, up to 800. All of them call Bedrock at once. Bedrock refuses most of them with a `ThrottlingException`. The functions try again, and that makes it worse.
2. **With a reserved concurrency of 20:** Lambda starts at most 20 copies. Bedrock can manage that. The other 780 messages simply wait in the queue until it's their turn.

It sounds strange, but with fewer copies, you're finished sooner, because no work is wasted on errors.

**Remember:** the limit isn't there to protect Lambda. It protects whatever comes **behind** it.

### 5. Retries, and why your code must be idempotent

AWS services deliver events **at least once**. In rare cases your function receives the same event twice, and retries after failures definitely re-run your code. If your function inserts a row or charges a customer every time it runs, a duplicate run causes duplicate rows or double charges.

Code is **idempotent** when running it twice with the same input has the same effect as running it once. In an ingestion pipeline you achieve this by giving every chunk a fixed ID like `doc-4512#chunk-7` and using "upsert" (insert or replace) in your vector store. Running the function again simply overwrites the same chunks. For actions like sending emails, you store a record of "already processed event X" (for example in DynamoDB) and skip duplicates. The Powertools library ([Part E](#part-e-integration-with-ai-engineering-technologies)) has a ready-made idempotency helper.

For SQS batches there's one more detail. If your function processes 5 messages and only message 3 fails, by default Lambda treats the whole batch as failed. All 5 messages return to the queue, so 4 successful messages run again. You avoid this with **partial batch responses**: your function returns the IDs of only the failed messages, and only those are retried. After a message fails several times (you choose how many), SQS moves it to a **dead-letter queue (DLQ)**. That way it stops blocking the pipeline and someone can investigate it.

### 6. Limits you will actually hit

These are the numbers that shape real designs:

| Limit | Value | How it affects AI work |
|---|---|---|
| Maximum run time | 30 minutes (15 in older material); Managed Instances allow 90 minutes for async and queue-driven invocations | Very large documents or long batch jobs must be split into pieces or moved to Step Functions or containers |
| Memory | 128 MB to 10,240 MB; CPU grows with memory (about 1 vCPU at 1,769 MB) | Parsing big PDFs needs more memory; more memory can make functions faster and sometimes cheaper |
| `/tmp` disk space | 512 MB to 10,240 MB | You can download a large file to `/tmp` to process it, but it disappears when the environment ends |
| Request/response size (buffered) | 6 MB each way | Never send whole documents in the request; pass an S3 key and let the function read from S3 |
| Streamed response | Up to 200 MB | Lets you stream LLM output to the user |
| Async event size | 1 MB | Pass references (S3 keys, IDs), not content |
| Deployment package | 50 MB zipped upload, 250 MB unzipped including layers; container images up to 10 GB | Large AI libraries usually need a container image |
| Default concurrency | 1,000 per Region (can be raised) | Use reserved concurrency to protect Bedrock quotas |

### 7. Permissions: the execution role and the resource policy

Every Lambda function runs with an **execution role**, an IAM role ([sub-topic 2](../topic_01_foundations_and_iam/02_iam_fundamentals.md)) that defines what the code is allowed to do. If your function reads from S3 and calls Bedrock, the role must allow `s3:GetObject` on that bucket and `bedrock:InvokeModel` on that specific model. If something is missing, your code gets `AccessDeniedException`. The role should allow only what this one function needs. An agent tool that looks up orders should be able to read the orders table and nothing else. Then, even if the agent is tricked by a prompt injection, the damage is limited.

There is a second, separate permission: **who is allowed to invoke the function**. That is controlled by the function's resource-based policy. When you add an S3 or API Gateway trigger in the console, AWS adds the right statement for you. When you build with infrastructure as code, you declare it yourself.

Secrets such as database passwords or third-party API keys should never be written into code or plain environment variables. Store them in Secrets Manager ([sub-topic 8](../topic_02_storage_compute_network/08_secrets_manager.md)) and read them at init time, ideally with caching so you don't call Secrets Manager on every invocation.

### 8. Networking: when your function needs a VPC

By default your function runs in an AWS-managed network and can reach public AWS APIs such as Bedrock, S3 and DynamoDB over the internet using its role. If your function must reach something private inside your VPC, such as an Aurora database or an OpenSearch domain in private subnets, you attach the function to your VPC subnets and security groups.

Once a function is inside private subnets, it can no longer reach the internet or public AWS endpoints unless you add either a NAT gateway (which costs money every hour plus per GB) or **VPC endpoints** for the services it calls (Bedrock runtime, S3, Secrets Manager, SQS). For AI pipelines, VPC endpoints are the usual choice because they keep traffic private and avoid NAT charges.

### 9. How Lambda pricing works in practice

You pay for:

1. The number of requests.
2. Compute time, measured in GB-seconds: memory size in GB multiplied by how long the function ran.
3. Extra `/tmp` storage above 512 MB, and provisioned concurrency if you configure it.

There is a monthly free tier, so learning labs usually cost nothing. Functions on **arm64 (Graviton)** processors are cheaper per GB-second than x86, and they work for almost all Python code.

Here is how this plays out in an AI pipeline. Embedding 10,000 chunks with a 512 MB function that takes 300 ms per chunk costs very little in Lambda; the Bedrock embedding calls are the bigger cost. But take a 1 GB chat function that waits 25 seconds for every LLM answer and gets called 2 million times a month: it pays for 50 million GB-seconds of mostly waiting. That is the point to consider streaming, lower memory for functions that mostly wait, or moving the chat API to containers.

### 10. Lambda compared with the other places you can run code

| | Lambda | ECS Fargate ([sub-topic 27](../topic_06_containers_on_aws/27_ecs_fargate.md)) | EC2 ([sub-topic 5](../topic_02_storage_compute_network/05_amazon_ec2.md)) |
|---|---|---|---|
| What you deploy | A function | A container | A whole server |
| Scaling | Automatic, per event | You configure service autoscaling | You configure Auto Scaling groups |
| Maximum run time | 30 minutes per invocation | No limit | No limit |
| Cost when idle | Nothing (unless provisioned concurrency) | Running tasks are billed | Running instances are billed |
| GPUs | Not on standard Lambda (Managed Instances can) | Not on Fargate (use ECS on EC2) | Yes |
| Typical AI use | Ingestion steps, tools, webhooks, scheduled jobs | Chat APIs with streaming, long-running workers | Self-hosted models, special hardware |

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: What happens inside one invocation

```mermaid
sequenceDiagram
    participant E as Event source (S3, SQS, API Gateway)
    participant L as Lambda service
    participant ENV as Execution environment
    E->>L: Event arrives
    alt No ready environment (cold start)
        L->>ENV: Create isolated environment and download code
        ENV->>ENV: INIT: run top-level code (imports, boto3 clients)
    end
    L->>ENV: INVOKE: handler(event, context)
    ENV-->>L: Return value or error
    L-->>E: Result (sync) or retry / failure destination (async)
    Note over ENV: Environment stays ready for the next event, then is shut down when idle
```

**How to read this diagram**

Time runs from top to bottom. The columns are the event source, the Lambda service, and the environment in which your code runs.

1. An event arrives, for example a request from API Gateway.
2. **The box "alt"** means: this part only happens in one case, here when no environment is ready. Then Lambda has to create one and download your code.
3. **INIT:** the code outside the handler runs, so the imports and `boto3.client(...)`. This is the **cold start**, and it takes some hundred milliseconds or longer.
4. **INVOKE:** now `handler(event, context)` runs. If an environment was already there, everything begins here, and the box above is skipped.
5. The result goes back.
6. The environment stays ready for the next event for some time. Then it's removed.

The first event pays for the init. Every later one that finds the environment ready goes straight to your handler. That's why you create boto3 clients at the top of the file: once, and not again with every request.

Official reference: [Understanding the Lambda execution environment lifecycle](https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtime-environment.html)

### Diagram 2: The ingestion pattern you will build most often

```mermaid
flowchart LR
    S3["S3 bucket: user uploads a PDF"] -->|"S3 event notification"| Q["SQS queue (holds the work)"]
    Q -->|"Lambda polls in batches of 5"| L["Lambda: parse, chunk, embed"]
    L -->|"InvokeModel"| BR["Bedrock Titan Embeddings"]
    L -->|"upsert vectors"| VS["Vector store (OpenSearch / pgvector)"]
    Q -->|"after 5 failed attempts"| DLQ["Dead-letter queue + CloudWatch alarm"]
```

**How to read this diagram**

Follow one PDF from left to right.

1. A user uploads a PDF to S3. S3 sends a message to the **SQS queue**. It never calls Lambda directly in this design.
2. Lambda fetches the messages in batches of 5 and starts your function with them.
3. The function reads the PDF, divides it into chunks, and gets a vector for each chunk from Bedrock.
4. It writes the vectors into the vector store. "Upsert" means: insert, or overwrite if it's already there. So nothing is stored twice when a message comes a second time.
5. **The arrow at the bottom:** if a message has failed 5 times, it goes to the dead-letter queue, and an alarm tells you.

What's the queue for? It takes in the rush. If 1,000 files arrive in one minute, they wait there, and Lambda works them off at a controlled speed, so that your Bedrock limit isn't exceeded. And nothing is lost if something fails for a moment.

Official reference: [Using Lambda with Amazon SQS](https://docs.aws.amazon.com/lambda/latest/dg/with-sqs.html)

---

## PART D: AI Engineering Use Case

### The business problem

You are an AI Engineer at a legal-tech startup. Customers upload contracts (PDFs). Within a few minutes of upload, each contract must be searchable in the company's RAG assistant and have a short summary in the dashboard. Uploads come in bursts: at month-end one customer may upload 500 contracts in an hour, while nights are almost silent. The team is three engineers, and nobody wants to manage servers.

### How you would design it with Lambda

```mermaid
flowchart TB
    U["Customer's browser"] -->|"1. asks API for an upload URL"| API["Lambda: create pre-signed URL"]
    U -->|"2. uploads PDF directly"| S3["S3: uploads/ (encrypted with KMS)"]
    S3 -->|"3. event"| Q["SQS: ingest-queue"]
    Q -->|"4. batches"| W["Lambda: ingest worker (reserved concurrency 20)"]
    W --> TX["Textract (only for scanned PDFs)"]
    W --> EMB["Bedrock Titan Embeddings"]
    W --> VS["Vector store"]
    W --> DDB["DynamoDB: document status = INDEXED"]
    W -->|"5. sends message"| Q2["SQS: summary-queue"]
    Q2 --> SUM["Lambda: summariser (Bedrock Converse)"]
    SUM --> DDB
    Q --> DLQ["Dead-letter queue + alarm"]
```

**How to read this diagram**

The numbers show the order. The picture has two halves, connected by queues.

**Upload (1 and 2):** the browser asks a small Lambda function for an upload link and then sends the PDF directly to S3.

**Processing (3 and 4):** S3 reports the file to the `ingest-queue`. The worker takes batches from it. The four arrows going out of the worker are its tasks: Textract if the PDF is only a scan, Bedrock for the embeddings, the vector store for the result, and DynamoDB for the note "INDEXED". So the user interface can show when the document is ready.

**The summary (5):** the worker doesn't write it itself. It puts a message into a second queue, and another function does it. Why separate? A summary takes longer and may fail. If it does, the document can be searched nevertheless, and only the summary is repeated.

**On the left at the bottom** is the dead-letter queue for files that keep failing.

### Walking through it step by step

1. **Upload without going through Lambda.** The browser asks a small Lambda behind API Gateway for a **pre-signed URL**, a temporary S3 link that allows uploading one specific file. The browser uploads the PDF straight to S3. This avoids the 6 MB request limit and doesn't waste Lambda time passing file bytes through.
2. **S3 announces the new file.** S3 sends an "object created" event into the SQS ingest queue.
3. **The ingest worker processes batches.** Lambda polls the queue and invokes the worker with up to 5 messages. For each file, the worker reads the PDF from S3, extracts text (using Textract if the PDF is a scan), splits it into chunks, calls Titan Embeddings, and upserts the vectors with IDs like `doc-4512#chunk-7`. It then marks the document as `INDEXED` in DynamoDB.
4. **Throttling is controlled.** Reserved concurrency of 20 means at most 20 workers run at once, which keeps embedding calls under the Bedrock quota. During the month-end burst, extra messages simply wait in the queue for a few minutes.
5. **Summaries are a separate step.** Summarising calls an LLM and takes longer, so it gets its own queue and function. If summarisation is slow or failing, indexing still finishes and search still works.
6. **Failures are visible.** A corrupt PDF fails repeatedly, lands in the dead-letter queue and triggers a CloudWatch alarm. The document is marked `FAILED` so the dashboard can tell the customer.

### Why this design works

The workload is bursty, so paying per run is far cheaper than keeping servers on. The queue protects both the pipeline and Bedrock. Splitting indexing and summarising keeps a failure in one from blocking the other. Every step is idempotent, so retries are safe.

### What can go wrong and how the design handles it

| Problem | What happens | How you handle it |
|---|---|---|
| Bedrock throttles embedding calls | The worker gets `ThrottlingException` | boto3 adaptive retries; the message returns to the queue if retries run out; lower reserved concurrency if it keeps happening |
| A 900-page contract takes too long | The function would approach the 30-minute limit | Split by page ranges with Step Functions, or use Textract's asynchronous API and continue when it finishes |
| The same S3 event arrives twice | The same file is processed twice | Fixed chunk IDs and upserts make the second run harmless |
| One bad file in a batch | Without care, all 5 messages would retry | Partial batch responses retry only the bad one |

### Security choices

Each function has its own role. The ingest worker can read `uploads/`, call Textract and the Titan model, and write to the vector store and the status table, nothing more. Data is encrypted with KMS in S3, SQS and DynamoDB. If the vector store is private, the worker runs in private subnets with VPC endpoints for Bedrock, S3 and SQS instead of a NAT gateway.

---

## PART E: Integration with AI Engineering Technologies

### A real ingestion worker in Python (SQS, S3 and Bedrock)

Read the comments. They explain why each part is written the way it is.

```python
# app.py
import json
import os
from urllib.parse import unquote_plus

import boto3

# Created once per execution environment and reused, so warm invocations are fast.
bedrock = boto3.client("bedrock-runtime")
s3 = boto3.client("s3")
EMBED_MODEL_ID = os.environ.get("EMBED_MODEL_ID", "amazon.titan-embed-text-v2:0")


def embed(text: str) -> list[float]:
    """Turn one chunk of text into a 1,024-number vector using Titan Embeddings V2."""
    response = bedrock.invoke_model(
        modelId=EMBED_MODEL_ID,
        body=json.dumps({"inputText": text, "dimensions": 1024, "normalize": True}),
    )
    return json.loads(response["body"].read())["embedding"]


def chunk_text(text: str, size: int = 350, overlap: int = 40) -> list[str]:
    """Split text into overlapping word windows. Real projects use structure-aware splitting (Loading and chunking documents)."""
    words = text.split()
    step = size - overlap
    return [" ".join(words[i:i + size]) for i in range(0, max(len(words) - overlap, 1), step)]


def process_message(message: dict) -> None:
    # The SQS message body contains the original S3 event as JSON.
    s3_event = json.loads(message["body"])
    for record in s3_event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        key = unquote_plus(record["s3"]["object"]["key"])   # S3 events encode spaces and symbols in file names
        text = s3.get_object(Bucket=bucket, Key=key)["Body"].read().decode("utf-8", "ignore")

        for number, chunk in enumerate(chunk_text(text)):
            vector = embed(chunk)
            chunk_id = f"{key}#chunk-{number}"   # same file -> same IDs, so re-running is safe
            # upsert_into_vector_store(chunk_id, chunk, vector)  # OpenSearch or pgvector
            print(json.dumps({"chunk_id": chunk_id, "dims": len(vector)}))


def handler(event, context):
    failed = []
    for message in event["Records"]:
        try:
            process_message(message)
        except Exception as error:
            # Log the problem and report only this message as failed.
            print(json.dumps({"messageId": message["messageId"], "error": str(error)}))
            failed.append({"itemIdentifier": message["messageId"]})
    # Lambda retries only the messages listed here (needs ReportBatchItemFailures turned on).
    return {"batchItemFailures": failed}
```

**Read more:** [17: Embeddings](../topic_04_bedrock/17_bedrock_embeddings.md) · [22: OpenSearch](../topic_05_vector_databases_and_rag/22_opensearch_vector_engine.md) · [23: Aurora and pgvector](../topic_05_vector_databases_and_rag/23_aurora_pgvector.md)

### Streaming LLM answers to users

Users expect chatbot answers to appear word by word. Lambda can stream a response of up to 200 MB through a **function URL**, or through the **API Gateway proxy integration** with streaming turned on. The Lambda documentation states that native streaming is supported on the Node.js runtimes. For Python, you have two practical routes:

1. Run a FastAPI app inside Lambda using the **Lambda Web Adapter** (an AWS-maintained extension that forwards HTTP requests to a normal web server inside your function), and configure the function URL in `RESPONSE_STREAM` mode.
2. Run the chat API on ECS Fargate instead ([sub-topic 27](../topic_06_containers_on_aws/27_ecs_fargate.md)), which is often simpler for long, steady streaming traffic.

Remember that a streamed response keeps running, and billing, even if the user closes the browser tab, so keep timeouts reasonable.

### Running FastAPI on Lambda for small APIs

For a small internal API (an admin endpoint, a webhook), you can run FastAPI inside Lambda with the Mangum adapter, which converts API Gateway events into normal web requests:

```python
# pip install fastapi mangum
from fastapi import FastAPI
from mangum import Mangum

app = FastAPI()

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/reindex/{doc_id}")
def reindex(doc_id: str):
    # Put a message on the ingest queue instead of doing heavy work inside the request.
    return {"queued": doc_id}

handler = Mangum(app)   # Lambda calls this
```

Notice the pattern in `/reindex`: the API only queues the work and returns immediately, and the heavy work runs in the queue worker. That keeps API responses fast and well under any timeout.

### Powertools for AWS Lambda: what production teams add

Powertools is an AWS open-source library that most production Python Lambda code uses. With very little code, it gives you structured JSON logs (searchable in CloudWatch), custom metrics, X-Ray tracing, safe batch processing and idempotency:

```python
from aws_lambda_powertools import Logger, Metrics, Tracer
from aws_lambda_powertools.metrics import MetricUnit

logger = Logger(service="rag-ingest")
tracer = Tracer(service="rag-ingest")
metrics = Metrics(namespace="RagIngest", service="rag-ingest")

@logger.inject_lambda_context          # adds request ID, function name and cold start flag to every log line
@tracer.capture_lambda_handler         # sends a trace to X-Ray so you can see where time is spent
@metrics.log_metrics                   # publishes the metrics below to CloudWatch
def handler(event, context):
    metrics.add_metric(name="MessagesReceived", unit=MetricUnit.Count, value=len(event["Records"]))
    logger.info("Batch received", extra={"batch_size": len(event["Records"])})
    return {"batchItemFailures": []}
```

### LangChain, LangGraph and agents

You can use LangChain inside Lambda for short chains, for example a function that retrieves from a Knowledge Base and calls `ChatBedrockConverse`. Keep dependencies small (`langchain-core` and `langchain-aws` rather than the full `langchain` package) or package the function as a container image. Long-running agents with many steps belong in AgentCore Runtime ([sub-topic 19](../topic_04_bedrock/19_bedrock_agents.md)) or on ECS, not in a single Lambda invocation.

Lambda's most common role in agent systems is as a **tool**. Each tool the agent can call (look up an order, create a ticket, check a policy) is a small function with a tight role. AgentCore Gateway exposes those functions to the agent as MCP tools.

### Packaging large dependencies with a container image

When dependencies exceed the 250 MB limit, package the function as a container image (up to 10 GB) using the AWS base image:

```dockerfile
FROM public.ecr.aws/lambda/python:3.13
COPY requirements.txt .
RUN pip install -r requirements.txt --target "${LAMBDA_TASK_ROOT}"
COPY app.py ${LAMBDA_TASK_ROOT}
CMD ["app.handler"]
```

You push this image to Amazon ECR ([sub-topic 26](../topic_06_containers_on_aws/26_docker_ecr.md)) and create the function from it.

---

## PART F: Practical Implementation

> **Cost:** the Lambda and SQS free tiers cover this lab, so the only real cost is a few Bedrock embedding calls (a fraction of a rupee). **Don't turn on provisioned concurrency for practice**; it is billed every hour.

### Step 1: Prerequisites

You need the profile `learn` from [0: Set up your AWS account](../topic_01_foundations_and_iam/00_set_up_aws.md), an S3 bucket ([sub-topic 4](../topic_02_storage_compute_network/04_amazon_s3.md)) and access to Titan Text Embeddings V2 in your Region.

### Step 2: Create the function in the console

1. Open **Lambda > Create function > Author from scratch**.
2. Name it `rag-ingest-lab`, choose runtime **Python 3.13** and architecture **arm64**. Let the console create a new execution role.
3. Paste the worker code from [Part E](#part-e-integration-with-ai-engineering-technologies) into `lambda_function.py` and set the handler to `lambda_function.handler`. Click **Deploy**.
4. Under **Configuration > General configuration**, set memory to 512 MB and timeout to 60 seconds. The default timeout is only 3 seconds, which is too short for any Bedrock call.
5. Under **Configuration > Environment variables**, add `EMBED_MODEL_ID = amazon.titan-embed-text-v2:0`.
6. Under **Configuration > Permissions**, open the role. Attach the AWS managed policy `AWSLambdaSQSQueueExecutionRole`, which lets Lambda read and delete messages from your queue. Then add an inline policy allowing `s3:GetObject` on `arn:aws:s3:::<your-bucket>/uploads/*` and `bedrock:InvokeModel` on `arn:aws:bedrock:ap-south-1::foundation-model/amazon.titan-embed-text-v2:0`.

### Step 3: Create the queues and connect everything

1. In **SQS**, create a standard queue `rag-ingest-dlq`. Then create a standard queue `rag-ingest-queue` with visibility timeout 360 seconds (six times the function timeout) and a redrive policy that sends messages to `rag-ingest-dlq` after 5 receives.
2. Edit the queue's access policy so your S3 bucket is allowed to send messages to it.
3. In your **S3 bucket > Properties > Event notifications**, create a notification for "All object create events" with prefix `uploads/` and destination `rag-ingest-queue`.
4. Back in Lambda, choose **Add trigger > SQS > rag-ingest-queue**, set batch size 5, and tick **Report batch item failures**. Set **Maximum concurrency** on the trigger (for example 5) so you can see the throttling protection in action.
5. Upload a `.txt` file to `uploads/` and open **Monitor > View CloudWatch logs** to see the chunk IDs printed.

### Step 4: The same steps from the command line

List your functions:

```shell
aws lambda list-functions --query "Functions[].FunctionName" --profile learn
```

Start the function with a saved test event. For this, create a file called `event.json`. It looks like a message from SQS that contains a message from S3. Write the name of your bucket and of a file that you've uploaded:

```json
{
  "Records": [{
    "messageId": "test-1",
    "body": "{\"Records\": [{\"s3\": {\"bucket\": {\"name\": \"YOUR_BUCKET\"}, \"object\": {\"key\": \"uploads/test.txt\"}}}]}"
  }]
}
```

The answer is written into the file `out.json`. If the list `batchItemFailures` in it is empty, everything worked:

```shell
aws lambda invoke --function-name rag-ingest-lab --payload file://event.json --cli-binary-format raw-in-base64-out out.json --profile learn
```

Watch the logs live. `Ctrl + C` stops it:

```shell
aws logs tail /aws/lambda/rag-ingest-lab --follow --profile learn
```

### Step 5: How a real team structures this (AWS SAM)

Teams don't click through the console for production. They describe the function, queue and permissions in a template and deploy it the same way every time:

```
rag-ingest/
├── template.yaml          # function, queues, permissions, trigger
├── src/app.py
├── src/requirements.txt
├── events/sqs_s3.json     # sample event for local testing
└── tests/test_app.py      # unit tests for chunking and message handling
```

```yaml
# template.yaml (main part)
Transform: AWS::Serverless-2016-10-31
Resources:
  IngestFunction:
    Type: AWS::Serverless::Function
    Properties:
      Runtime: python3.13
      Architectures: [arm64]
      Handler: app.handler
      CodeUri: src/
      MemorySize: 512
      Timeout: 60
      ReservedConcurrentExecutions: 10          # protects the Bedrock quota
      Environment:
        Variables:
          EMBED_MODEL_ID: amazon.titan-embed-text-v2:0
      Policies:
        - S3ReadPolicy: {BucketName: !Ref DocsBucket}
        - Statement:
            - Effect: Allow
              Action: bedrock:InvokeModel
              Resource: !Sub arn:aws:bedrock:${AWS::Region}::foundation-model/amazon.titan-embed-text-v2:0
      Events:
        FromQueue:
          Type: SQS
          Properties:
            Queue: !GetAtt IngestQueue.Arn
            BatchSize: 5
            FunctionResponseTypes: [ReportBatchItemFailures]
```

`sam build` packages the code, `sam deploy --guided` creates everything, `sam local invoke -e events/sqs_s3.json` runs the function on your laptop in Docker, and `sam delete` removes it all.

### Step 6: Network setup

For this lab the function needs no VPC. If you later connect it to a private Aurora database, attach it to private subnets and add VPC endpoints for Bedrock runtime, S3 (gateway endpoint), SQS and Secrets Manager.

### Step 7: Security checklist

- One role per function, with only the actions and resources it needs.
- Secrets in Secrets Manager, read once at init.
- Function URLs protected with IAM auth, or placed behind API Gateway with an authoriser.
- Validate incoming events (for example with Pydantic) before using them. Never `eval` input.
- Keep runtimes current; AWS announces end-of-support dates for old Python versions.

### Step 8: Errors you will see and what they mean

| Error message | What it means | Fix |
|---|---|---|
| `Task timed out after 3.00 seconds` | You kept the default 3-second timeout | Raise the timeout (60 s for this lab) |
| `AccessDeniedException ... bedrock:InvokeModel` | The execution role lacks permission | Add the exact action on the exact model ARN |
| `Runtime.ImportModuleError: No module named ...` | A dependency wasn't packaged, or was built for the wrong CPU type | Package dependencies for the function's architecture (arm64 vs x86_64) |
| The same messages are processed again and again | Visibility timeout shorter than processing time, or no partial batch responses | Set visibility timeout to 6× the function timeout; return `batchItemFailures` |
| `TooManyRequestsException` | Concurrency limit reached | Put a queue in front, set reserved concurrency, or request a quota increase |
| `Request must be smaller than 6291456 bytes` | Payload over 6 MB | Send an S3 key, not the file content |

### Step 9: How to debug

Every invocation writes a `REPORT` line to CloudWatch Logs with duration, billed duration, memory used and, for cold starts, `Init Duration`. Read that line first. Use structured logs to find a specific document by ID, X-Ray traces to see which call was slow (S3, Textract or Bedrock), and `sam local invoke` to reproduce problems on your laptop.

### Step 10: Keeping cost under control

Choose arm64. Find the best memory size with the open-source AWS Lambda Power Tuning tool (sometimes more memory finishes so much faster that it costs less). Process SQS messages in batches. Never use `time.sleep()` inside Lambda to wait for something; use Step Functions or durable functions for waiting.

### Step 11: Cleanup

Delete the Lambda function, its log group (`/aws/lambda/rag-ingest-lab`), both SQS queues, the S3 event notification and the IAM role the console created. With SAM, `sam delete` does all of it.

### Development versus production

| In development | In production |
|---|---|
| Editing code in the console | Templates (SAM, CDK or Terraform) deployed by CI/CD, with versions and aliases for safe rollouts |
| The default 3-second timeout | Timeout and memory measured and tuned |
| `print()` statements | Powertools structured logs, metrics and traces |
| Unlimited concurrency | Reserved concurrency that matches downstream quotas |
| Failures disappear | Dead-letter queues, failure destinations and alarms |

---

## PART G: Interview Preparation

**Question 1: What is a cold start in AWS Lambda, and how do you reduce it?**

**Answer:**
A cold start happens when Lambda has no ready execution environment for a new event, so it has to create one: start an isolated micro-VM, download the code, start the runtime and run all the top-level initialisation code (imports, client creation) before the handler can run. That adds anywhere from a few hundred milliseconds to several seconds, especially with large packages or heavy imports. To reduce it, I keep the deployment package small and import heavy libraries only where needed. I create clients like boto3 once outside the handler so warm invocations reuse them, and give the function more memory, which also gives it more CPU so init finishes faster. I use SnapStart where it's supported. For latency-critical endpoints I use provisioned concurrency, and for steady high-traffic chat APIs I'd consider running on ECS Fargate, which has no cold starts.

**Why:**
This is the most common Lambda question because cold starts directly affect user-facing latency.

**Real-world example:**
A RAG API that imported a large ML library at the top of the file took 6 seconds on cold starts. Removing the unused library and creating the Bedrock client at init brought cold starts under 1 second.

**Possible follow-up question:**
What is the difference between reserved concurrency and provisioned concurrency?

**Follow-up answer:**
Reserved concurrency sets aside a number of concurrent executions for one function and also caps it at that number. It costs nothing extra and is mainly used to protect downstream systems. Provisioned concurrency keeps a number of environments initialised and waiting so there are no cold starts, and it is billed for as long as it's configured.

---

**Question 2: How do you build a reliable document-processing pipeline with S3, SQS and Lambda?**

**Answer:**
S3 sends object-created events into an SQS queue instead of invoking Lambda directly, so bursts are buffered. Lambda reads the queue through an event source mapping in batches. I set the queue's visibility timeout to at least six times the function timeout and turn on partial batch responses so only failed messages are retried. Messages that fail a few times go to a dead-letter queue, with an alarm on its depth. The processing code is idempotent, using fixed chunk IDs and upserts, because messages can be delivered more than once. I cap concurrency with reserved concurrency or the mapping's maximum concurrency so embedding calls stay within Bedrock quotas. I also record each document's status in DynamoDB so the UI can show progress and failures.

**Why:**
Almost every RAG system needs an ingestion pipeline, and this is the standard AWS pattern.

**Real-world example:**
A contract platform handling 500 uploads in an hour kept 20 workers running and let the queue absorb the rest, with no throttling errors.

**Possible follow-up question:**
What happens if one message in a batch of 10 fails and you don't use partial batch responses?

**Follow-up answer:**
Lambda treats the entire batch as failed, so all 10 messages become visible again and the 9 successful ones are processed a second time. That wastes money and causes duplicates unless the code is idempotent.

---

**Question 3: When would you not use Lambda for an AI workload?**

**Answer:**
When a single piece of work can exceed the 30-minute limit, such as very long document processing or training jobs. When I need GPUs to run my own model. When I have a chat service with long streaming responses and steady traffic all day, because I'd pay for Lambda time spent waiting on the LLM. When dependencies are huge and cold starts hurt. Or when traffic is so constant that per-millisecond billing costs more than containers. In those cases I'd use ECS Fargate for long-running APIs, SageMaker or ECS/EKS with GPUs for self-hosted models, and Step Functions or Lambda durable functions for long multi-step workflows. Lambda Managed Instances is another option when I want the Lambda programming model on EC2 capacity, including GPUs and longer asynchronous run times.

**Why:**
Interviewers want to see judgement about trade-offs, not just enthusiasm for serverless.

**Real-world example:**
A chat backend where each request waited 15 to 30 seconds for an LLM can be moved from Lambda to Fargate. One Fargate task can hold many waiting requests at the same time, while standard Lambda uses, and bills, one environment per waiting request.

**Possible follow-up question:**
What are Lambda durable functions?

**Follow-up answer:**
A Lambda feature launched in December 2025 that lets you write multi-step workflows as ordinary code with steps and waits. Lambda saves progress after each step and can pause for up to a year without compute charges, for example while waiting for a human approval. If something fails, it resumes from the last saved step.

---

**Question 4: How do you secure a Lambda function that calls Bedrock and reads from a private database?**

**Answer:**
The execution role allows only what the function needs: `bedrock:InvokeModel` on the specific model ARNs, `secretsmanager:GetSecretValue` on one secret (or IAM database authentication through RDS Proxy), and nothing else. Credentials live in Secrets Manager and are read and cached at init time, never in code or plain environment variables. Because the database is private, the function runs in private subnets with a security group the database accepts. It reaches Bedrock and Secrets Manager through VPC endpoints rather than a NAT gateway. Only specific callers can invoke it, through the resource policy or API Gateway with an authoriser. I also validate input, enable code signing for deployments, keep the runtime current, and avoid logging sensitive data.

**Why:**
It checks that you apply least privilege and network isolation to AI components, not just to traditional apps.

**Real-world example:**
An agent tool for order lookups could only call `dynamodb:GetItem` on one table and could only be invoked by the AgentCore Gateway role. Even a successful prompt injection couldn't do anything beyond reading orders.

**Possible follow-up question:**
Why prefer VPC endpoints over a NAT gateway for these calls?

**Follow-up answer:**
Endpoints keep traffic on the AWS network and can be locked down with endpoint policies. They also avoid the NAT gateway's hourly charge and per-GB processing fees, which can be large for data-heavy AI pipelines.

---

## PART H: Production Notes and Troubleshooting

### How production teams run Lambda

Production Lambda code is deployed from templates through CI/CD, never edited in the console. Each deployment publishes a new **version**, and an **alias** (for example `live`) points to the version receiving traffic. Tools like CodeDeploy can shift traffic gradually (10% first, then 100%) and roll back automatically if error alarms fire. Every function has Powertools logging and metrics, alarms on errors, throttles and dead-letter queue depth, and concurrency limits chosen to match the quotas of what it calls.

### Security problems seen in real systems

| Problem | How it happens | Prevention |
|---|---|---|
| Over-powered roles | Copying `AdministratorAccess` or `bedrock:*` to "make it work" | Least-privilege policies; IAM Access Analyzer to find unused permissions |
| Publicly callable function URLs | Function URL created with auth type `NONE` | IAM auth, or API Gateway with an authoriser in front |
| Leaked secrets | Keys pasted into environment variables or code | Secrets Manager with caching |
| Malicious input | Trusting event content | Validate with Pydantic; never execute input |
| Old runtimes | Ignoring end-of-support notices | Track runtime end-of-support dates |

### Performance habits

Create clients at init, reuse database connections, process messages in batches, and stream long responses. Avoid having one Lambda synchronously call another Lambda and wait, because you pay for both while one waits. Use queues or Step Functions between steps instead.

### Mistakes beginners make

Keeping the 3-second timeout. Setting the SQS visibility timeout shorter than the processing time. Writing non-idempotent code. Chaining Lambdas synchronously. Packaging huge libraries. Being surprised by NAT gateway bills after putting functions in a VPC.

### Troubleshooting guide

| Symptom | Where to look |
|---|---|
| Some requests are slow, others fast | Cold starts: look for `Init Duration` in the `REPORT` log lines |
| `TooManyRequestsException` | Account or reserved concurrency limits |
| Duplicate records | Retries plus non-idempotent code; visibility timeout |
| Out-of-memory errors | Memory setting; large files loaded fully into memory instead of streamed from S3 |
| Messages piling up in the queue | Concurrency too low, function too slow, or downstream throttling |

### Reliability and cost

Lambda runs across multiple Availability Zones automatically. Your job is to handle retries, idempotency and failure destinations. On cost, the biggest wins are arm64, right-sized memory, batching, and not paying for functions that sit waiting on slow calls.

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. Lambda runs your function when an event happens and charges only for the time it runs. An event is JSON describing what happened, such as an S3 upload, an HTTP request or an SQS message.
2. The first event for a new environment pays the init cost (a cold start). Warm invocations reuse the environment, so clients and connections belong at the top of your file.
3. Synchronous callers wait for your result. Asynchronous events are retried by Lambda and can go to a failure destination. Queues and streams are polled by Lambda in batches.
4. For AI pipelines, put SQS between S3 and Lambda, cap concurrency to protect Bedrock quotas, return partial batch failures, use a dead-letter queue, and make the code idempotent.
5. The limits that shape designs: 30 minutes per invocation (15 in older material), 10 GB memory, 6 MB buffered payloads, 200 MB streamed responses, and no GPUs on standard Lambda.
6. Use Lambda for short, event-driven steps and tools. Use containers for long streaming chat APIs with steady traffic, and GPU services for self-hosted models.
7. Each function gets its own least-privilege role. Secrets come from Secrets Manager. Private resources are reached through VPC endpoints.

**What a real AI Engineer takes away:** Lambda is the glue that connects S3, queues, Bedrock and vector stores into ingestion pipelines and agent tools. Keep each function small, idempotent and tightly permissioned, and don't make it sit waiting on long LLM calls at large scale.

---

### References

- [Understanding the Lambda execution environment lifecycle](https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtime-environment.html)
- [Using Lambda with Amazon SQS](https://docs.aws.amazon.com/lambda/latest/dg/with-sqs.html)
- [Lambda quotas](https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html)
- [Response streaming for Lambda functions](https://docs.aws.amazon.com/lambda/latest/dg/configuration-response-streaming.html)
- [Lambda durable functions announcement (December 2025)](https://aws.amazon.com/about-aws/whats-new/2025/12/lambda-durable-multi-step-applications-ai-workflows/)
- [AWS Lambda pricing](https://aws.amazon.com/lambda/pricing/)

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Serverless applications.

**Previous:** [9: AWS KMS](../topic_02_storage_compute_network/09_aws_kms.md) · **Next:** [11: Amazon API Gateway](11_api_gateway.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_03_serverless_applications/10_lambda.md)*
