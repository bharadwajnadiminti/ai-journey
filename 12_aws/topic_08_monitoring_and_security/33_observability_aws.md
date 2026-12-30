# 33: Amazon CloudWatch, AWS CloudTrail and AWS X-Ray

**[Topic 8: Monitoring, security and cost](../README.md#topic-8-monitoring-security-and-cost)** · **Sub-topic 33 of 43** · [All topics](../README.md) · [Exercises for Topic 8](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [32: Model Monitoring and SageMaker Pipelines](../topic_07_sagemaker/32_sagemaker_operations.md) · **Next:** [34: IAM Security Best Practices, KMS Encryption and AWS WAF](34_security_hardening.md)

---

## PART A: Topic Overview

### "The assistant is slow today"

You have built an assistant that answers questions about the employee handbook. It runs in containers on ECS, searches in a vector database and calls a model on Bedrock. On Tuesday at 11:20, a colleague writes: "The assistant is slow today. Sometimes it doesn't answer at all."

What do you do now?

On your laptop, you would run the program again, add a few `print` lines and look at the output. In production, this doesn't work. Three containers are running, and you don't know which one answered. The request is already over. You can't repeat it, because you don't know what the colleague typed. And between the browser and the answer there are six different systems, each of which could be the slow one.

So you need systems that wrote down what was happening **while** it was happening. That's what this topic is about. The general word for it is **observability**: being able to tell from the outside what's going on inside a running system.

### Three services, three different questions

AWS has three services for this, and beginners often mix them up. The easiest way to keep them apart is by the question they answer.

**Amazon CloudWatch answers: "How is my system doing, and what did it say?"** It collects numbers, such as how many requests arrived and how long they took. It collects the text your program writes. And it sends you a message when a number gets too high.

**AWS X-Ray answers: "Where did this one request spend its time?"** It follows a single request through all the systems and shows how many milliseconds each step took.

**AWS CloudTrail answers: "Who did what in this AWS account?"** It writes down which person or program called which AWS function and when. For example: "The role `deploy-role` changed the security group at 11:14."

Now look at the message from your colleague again. CloudWatch tells you that answers have been taking 9 seconds instead of 3 since 11:15. X-Ray tells you that the search in the database is responsible for 6 of these seconds. CloudTrail tells you that somebody changed the database at 11:14. With all three, you have the answer within a few minutes. With none of them, you're guessing.

### Why this matters even more for AI applications

A normal web application either works or shows an error. An AI application has a third state: it works, but slowly, expensively or badly. A model can answer with status 200 and still need 20 seconds. A changed prompt can double your costs without a single error. You only see such things if you measure them.

This topic covers the basics that every application needs. [35: LLM observability](35_llm_observability_aws.md) builds on it and looks at what is special about LLMs: prompts, answers, tokens and quality.

---

## PART B: Important Concepts, Explained One at a Time

### 1. Logs: what your program writes down

A **log** is a line of text that your program writes when something happens. "Question received." "Search finished, 5 results." "Model call failed."

In a container or a Lambda function, you don't write logs into a file. The container can disappear at any time, and the file would disappear with it. Instead, you simply print to the normal output. AWS picks up everything that's printed there and sends it to CloudWatch Logs. For Lambda, this happens automatically. For ECS, you switch it on in the task definition with the `awslogs` driver, as in [27: ECS and Fargate](../topic_06_containers_on_aws/27_ecs_fargate.md).

In CloudWatch, the lines are sorted into two levels. A **log group** belongs to an application, for example `/ecs/handbook-api`. Inside it are **log streams**, usually one for each container. When you search, you almost always search the whole group, because you don't know which container handled the request.

One setting is easy to forget. By default, CloudWatch keeps logs **forever**, and you pay for storing them. So set a retention period for each log group, such as 30 days. After that, old lines are deleted automatically.

### 2. Why logs should be JSON and not sentences

Look at this line:

```text
User question answered in 4312 ms with 1840 tokens, status ok
```

A person can read it easily. But now you want to know: "How long did answers take on average yesterday?" For that, a program has to find the number 4312 in the middle of a sentence. If somebody changes the wording next week, the search stops working.

Now look at the same information as JSON:

```json
{"message": "question answered", "duration_ms": 4312, "tokens": 1840, "status": "ok"}
```

Now each value has a name. CloudWatch recognises JSON on its own and makes every field searchable. You can ask for all lines with `duration_ms > 5000`, or calculate the average, without any extra work. This way of writing is called **structured logging**, and it's the single most useful habit in this whole topic.

### 3. The request ID: the thread that connects everything

Imagine 50 people ask something at the same moment. Their log lines arrive mixed up: "search started", "search started", "model called", "search finished", "error". Which error belongs to which question?

The solution is simple. When a request arrives, you create a random ID and write it into **every** line that belongs to this request. If something goes wrong, you search for this ID and get the complete story of one request, in the right order.

You also return the ID to the user in the response, for example as a header or as a small text under the error message. Then a colleague can write: "I had an error, the ID is 7f35f92b." You need ten seconds to find it, and not an hour.

### 4. Metrics: numbers over time

A **metric** is a number that's measured again and again. The number of requests per minute, the memory used, the length of answers. Logs tell you about **one** event. Metrics tell you about the **trend**.

You might ask why you need metrics if everything is in the logs. The reason is speed and cost. To draw a curve for the last 30 days from logs, CloudWatch has to read millions of lines. A metric already stores the summarised number for each minute. It's quick to read, so it's suitable for charts and alarms.

You get many metrics without doing anything. ECS reports processor and memory use, the load balancer reports response times and errors, and Bedrock reports calls, tokens and latency. What AWS doesn't know is what happens **inside** your application, for example how often the search found nothing. You have to send these numbers yourself. They're called **custom metrics**.

### 5. Dimensions, and the mistake that gets expensive

A metric can have labels, so that you can look at parts of it separately. For example, `ModelLatency` with the label `Environment = prod`. In CloudWatch, such a label is called a **dimension**.

There's one rule here that saves you real money: **every combination of dimension values is billed as its own metric.** With the dimension `Environment` and the values `dev` and `prod`, you have two metrics. That's fine. With the dimension `UserId` and 20,000 users, you have 20,000 metrics. In many regions, a custom metric costs around 0.30 dollars a month for the first 10,000 and 0.10 after that. So this one line of code would cost about 4,000 dollars a month.

So only use things with a few fixed values as dimensions: the environment, the service, the model. Everything with many different values, such as user IDs, request IDs or questions, belongs in the logs.

There's now also a second way to send metrics to CloudWatch, using the open standard OpenTelemetry. Here, you pay for the amount of data and not for the number of combinations. That's interesting for larger systems. For your first projects, the classic metrics with few dimensions are enough.

### 6. Averages lie, percentiles don't

Suppose ten people ask something. Nine get an answer after 2 seconds, one after 30 seconds. The average is 4.8 seconds. This number describes nobody. Nine people were quicker, and one had a terrible experience that has disappeared in the average.

That's why you use **percentiles** for response times. The value **p95** says: "95 percent of requests were at least this fast." If p95 is 12 seconds, then one in twenty users waits longer than 12 seconds. The value **p50**, the middle one, tells you what a typical user experiences.

For AI applications, always look at both. LLM answers vary a lot in length, so there's often a large gap between p50 and p95. If only p95 is rising, some particular requests are slow, such as very long documents. If p50 is rising as well, everything is slower.

```text
ten answers, sorted

2 s  2 s  2 s  2 s  2 s  2 s  2 s  2 s  2 s  30 s
                    ^                        ^
                    p50 = 2 s                the terrible experience

average 4.8 s: nobody waited this long
```

**How to read this diagram**

Ten people have asked something. The numbers are their waiting times, sorted from short to long.

1. **p50** is the value in the middle. Half of them were at least this fast. Here: 2 seconds. That's what a typical user experiences.
2. **At the end** is the one with 30 seconds. They probably think your application is broken.
3. **The average** is 4.8 seconds. Look for a person in the line who waited 4.8 seconds. There isn't one. The average mixes nine good experiences with one terrible one, and the result describes nobody.

That's why you look at two values: p50 for the normal case, and **p95** or p99 for the bad ones. If only p95 rises, there's a problem with certain requests, for example very long documents. If both rise, everything has become slower.

### 7. Alarms: CloudWatch watches so that you don't have to

Nobody looks at a chart all day. An **alarm** checks a metric every minute and does something when a limit is exceeded. Usually, it sends a message to an SNS topic, which then sends an email or a message to the team chat.

An alarm has three states. **OK** means that everything is within the limits. **ALARM** means that the limit has been exceeded. **INSUFFICIENT_DATA** means that there aren't enough measured values.

Two settings decide whether an alarm is helpful or annoying:

**How often the limit must be exceeded.** A single slow minute isn't a problem. So you say: "3 of the last 5 minutes must be too high." This filters out short peaks.

**What missing data means.** If your application only sends an error metric when an error happens, there's no value at all in good times. For this alarm, missing data is good, so you choose `notBreaching`. But an alarm on "the application is alive" should do the opposite. There, silence is the worst possible sign, so you choose `breaching`.

You can also combine several alarms into one, a **composite alarm**. If the database fails, then errors, latency and timeouts all sound at once. With a composite alarm, you get one message and not five.

### 8. Traces and spans: the way of a single request

Your metrics say that answers take 9 seconds. But what takes 9 seconds? Creating the embedding? The search? The model?

A **trace** records the complete way of one request. It consists of **spans**. A span is one piece of work with a start, an end and a name. Spans can contain other spans:

```text
POST /ask                       9.1 s
├── create embedding            0.2 s
├── search in database          6.3 s   <- here's the problem
├── build the prompt            0.01 s
└── call the model              2.5 s
```

One look, and you know where to search. Without a trace, many people would have blamed the model first, because "LLMs are slow". That would have been wrong here.

A trace also works across several services. If your API calls another service, it sends the **trace ID** along in a header. The second service adds its spans to the same trace. So you see one connected picture, even if five services were involved.

### 9. X-Ray today: the service stays, the old library goes

There's an important change here that many tutorials don't mention yet. X-Ray consists of two parts. There's the **service** in AWS that stores and shows traces. And there used to be a special **X-Ray SDK**, a library for your code, plus a small helper program called the X-Ray daemon.

The service continues normally. But the X-Ray SDK and the daemon have been in **maintenance mode since 25 February 2026**. They now only receive security fixes. AWS recommends **OpenTelemetry** for all new projects.

OpenTelemetry is an open standard for traces, metrics and logs that isn't tied to AWS. It has one big advantage: you add it to your code once and can send the data anywhere, to X-Ray, Datadog, Grafana or Langfuse. If you change the tool, your code stays the same.

AWS offers its own tested package of it, the **AWS Distro for OpenTelemetry**, or **ADOT** for short. For Python, you install one package and start your program with `opentelemetry-instrument` in front of it. After that, FastAPI requests, database calls and AWS calls are recorded automatically, without changing your code.

So if you see `from aws_xray_sdk.core import xray_recorder` in a tutorial, you know that it shows the old way.

### 10. Transaction Search and sampling

Storing traces costs money. That's why people traditionally only stored a small part, such as 5 percent. This is called **sampling**. It's enough to see general patterns. But if a user complains about one particular request, the chance is 95 percent that exactly this trace is missing.

CloudWatch now has a feature called **Transaction Search**. When you switch it on, all spans are stored as structured logs in the log group `aws/spans`, and you can search through all of them. By default, 1 percent of them is also indexed at no extra charge as classic X-Ray trace summaries. You pay for the amount of data, as with logs.

A simple rule: for a small application, record everything. For a large one with millions of requests, calculate the costs first and then record a part of them. Note that ADOT records 100 percent if you send directly to AWS and don't set anything else.

### 11. CloudTrail: the diary of your AWS account

Almost everything in AWS happens through an API call. When you click in the console, an API call runs in the background. The same goes for the CLI, boto3 and Terraform. CloudTrail records these calls: who, what, when, from which IP address, and whether it was allowed.

It distinguishes between two kinds:

**Management events** are changes and queries concerning your resources: creating a bucket, changing a role, deleting a database. They're always recorded. You can look at the last 90 days free of charge under **Event history**.

**Data events** are accesses to the contents: reading a file from S3 or running a Lambda function. There can be millions of them, so they're switched off by default and cost money.

If you want to keep events for longer than 90 days, you create a **trail**. It writes everything into an S3 bucket. The first copy of the management events is free. You only pay for the storage.

For Bedrock, it's good to know that `Converse` and `InvokeModel` calls appear as management events. So without any setup, you can see **which role** called **which model** and when. What you **don't** see is the text of the question or the answer. There's a separate function for this, model invocation logging, which is covered in [35: LLM observability](35_llm_observability_aws.md). Calls to agents and Knowledge Bases, on the other hand, are data events that you first have to switch on.

One more change: **CloudTrail Lake**, the built-in database for searching events, has been closed to new customers since 31 May 2026. AWS recommends CloudWatch instead. The normal CloudTrail with event history and trails isn't affected.

### 12. Which tool for which question?

| Your question | Where you look |
|---|---|
| Is the application healthy right now? | CloudWatch dashboard and alarms |
| What exactly happened with request 7f35f92b? | CloudWatch Logs, search for the ID |
| Why do answers take 9 seconds? | Trace in X-Ray or Transaction Search |
| How many tokens did we use today? | CloudWatch metrics from Bedrock |
| Who deleted the bucket? | CloudTrail |
| Which role called this expensive model? | CloudTrail |
| Since when has the error rate been rising? | CloudWatch metrics |

```mermaid
flowchart TB
    A{"Your question"} -->|"is something wrong?"| B["metrics and alarms"]
    A -->|"where in the request?"| C["traces"]
    A -->|"what exactly happened?"| D["logs"]
    A -->|"who changed something<br/>in the account?"| E["CloudTrail"]
```

**How to read this diagram**

There are four tools, and each answers a different kind of question. Begin with your question.

1. **Is something wrong?** Metrics and alarms. They're numbers over time, and they report by themselves.
2. **Where in the request is the problem?** Traces. They show the steps of a single request with their durations.
3. **What exactly happened?** Logs. They have the details: the error message, the ID, the values.
4. **Who changed something in the account?** CloudTrail. It records the calls to AWS itself, for example who deleted a bucket.

In practice, you use them in this order: the alarm wakes you, the trace shows the step, the log shows the reason, and if nothing was changed in your code, CloudTrail shows who changed a setting.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: Where the information goes

```mermaid
flowchart LR
    U[User] --> ALB[Load balancer]
    ALB --> API[FastAPI on ECS]
    API --> DB[(Vector database)]
    API --> BR[Amazon Bedrock]

    API -- "JSON log lines" --> CWL[CloudWatch Logs]
    CWL -- "numbers inside the lines" --> CWM[CloudWatch Metrics]
    ALB -- "automatic" --> CWM
    BR -- "automatic" --> CWM
    API -- "spans" --> XR[X-Ray / Transaction Search]
    CWM --> AL[Alarm]
    AL --> SNS[SNS] --> T[Team chat or email]

    P[People and deployments] -- "AWS API calls" --> CT[CloudTrail]
    CT --> S3[(S3 for long-term storage)]
```

**How to read this diagram**

Look at the top row first: user, load balancer, FastAPI, and from there to the vector database and Bedrock. That's the way of a question. Everything below it is what's written down in the process.

1. **JSON log lines** go from your application to CloudWatch Logs. From the numbers in them, metrics are created.
2. **The load balancer and Bedrock** report their numbers to CloudWatch Metrics automatically. You don't have to do anything.
3. **Spans** go to X-Ray. They become the trace.
4. If a metric exceeds its limit, the **alarm** sends a message to the team through SNS.
5. **CloudTrail** stands apart at the bottom. It isn't watching your users but the people and programs that change something in AWS.

Your application itself only has to do two things: print JSON lines and send spans. The rest is already there or is set up once.

Official reference: [What is Amazon CloudWatch?](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html)

### Diagram 2: One request with its trace

```mermaid
sequenceDiagram
    participant U as User
    participant A as FastAPI
    participant D as Database
    participant B as Bedrock
    participant X as X-Ray

    U->>A: Question
    Note over A: Creates request ID and starts the trace
    A->>D: Search for passages
    D-->>A: 5 passages after 6.3 s
    A->>B: Prompt with passages
    B-->>A: Answer after 2.5 s
    A-->>U: Answer plus request ID
    A-)X: All spans, in the background
```

**How to read this diagram**

Time runs from top to bottom. This is one single request.

1. The question arrives. FastAPI creates a **request ID** and starts the trace.
2. It searches in the database. The passages come back after 6.3 seconds.
3. It sends the prompt to Bedrock. The answer comes after 2.5 seconds.
4. The user gets the answer together with the request ID. If they complain later, they can tell you this number, and you find exactly this request.
5. The last arrow has a different shape: the spans are sent **in the background**. The user doesn't wait for monitoring.

Each pair of arrows, there and back, becomes a span with its duration. So you see at once: the database took 6.3 of the 8.8 seconds. Without the trace, you'd probably have suspected the model.

Official reference: [Migrating from X-Ray instrumentation to OpenTelemetry instrumentation](https://docs.aws.amazon.com/xray/latest/devguide/xray-sdk-migration.html)

---

## PART D: AI Engineering Use Case

### The business problem

An insurance company runs an assistant that helps its employees with questions about contracts. 600 people use it. In the past, the team only noticed problems when somebody complained. They want to know about a problem **before** the first message arrives, and find the cause within 15 minutes.

### The design

```mermaid
flowchart TD
    M[Measured values] --> Q{Limit exceeded<br/>3 of 5 minutes?}
    Q -- No --> OK[Nothing happens]
    Q -- Yes --> N[Message with a link<br/>to dashboard and guide]
    N --> D[Dashboard:<br/>since when, what is affected?]
    D --> L[Logs Insights:<br/>which requests?]
    L --> T[Trace:<br/>which step is slow?]
    T --> C[CloudTrail:<br/>did somebody change something?]
    C --> F[Fix or go back]
```

**How to read this diagram**

This is what happens at night when something goes wrong. Read it from top to bottom.

1. **The question at the top:** is the limit exceeded in 3 of 5 minutes? One single bad minute doesn't wake anybody. That prevents false alarms.
2. The person on duty gets a message, with a link to the dashboard and to a guide. At 3 AM, nobody wants to search for them.
3. **Dashboard:** since when, and what's affected?
4. **Logs Insights:** which requests exactly?
5. **Trace:** which step is slow in one of them?
6. **CloudTrail:** did somebody change something at that time?
7. Now you know the cause and can repair it or go back.

With each step, the view gets narrower: from the whole system to a group of requests, to one request, to one step. If you jump straight to the logs, you're searching among millions of lines without knowing for what.

### Building it, decision by decision

**Decision 1: What do we measure?** The team started with a list of 30 values. Then they asked one question about each: "What would we do if this value changed?" If nobody had an answer, the value was removed. Six were left: number of questions, proportion of errors, p50 and p95 of the response time, tokens per day and how often the search found nothing.

**Decision 2: What triggers an alarm?** Only things that users notice. High processor load isn't an alarm, because it doesn't tell you whether anybody is suffering. A slow answer is an alarm. The team chose three: more than 5 percent errors, p95 over 15 seconds, and no questions at all during office hours. The last one is easy to forget. If the login page is broken, no errors arrive. There's just silence.

**Decision 3: What is written into the logs?** Request ID, duration, tokens, number of passages found and the reason the model stopped. The question itself is **not** written into the normal log, because contract questions contain names and policy numbers. Only its length is recorded. If you do need the texts, they go to a separate place with strict access rights. [35: LLM observability](35_llm_observability_aws.md) shows how.

**Decision 4: How long do we keep things?** Application logs for 30 days, because problems are normally investigated within days. CloudTrail events for 7 years, because this company's auditors require it. These are written to a bucket in a **separate AWS account** in which nobody from the project team can delete anything.

### A real incident

At 11:20, the alarm for p95 sounds. Here's what the engineer on duty does.

**Minute 1, dashboard.** The curve has been rising since 11:15. There are no errors. The Bedrock latency is unchanged. So the model isn't to blame.

**Minute 3, logs.** A query for the ten slowest requests shows that they come from different users. So it isn't one particular document.

**Minute 5, trace.** In each slow request, the span "search in database" takes over 6 seconds. Normal is 0.2.

**Minute 8, CloudTrail.** At 11:14, the role `deploy-role` called `ModifyDBCluster`. Somebody reduced the maximum capacity of the database to save money.

**Minute 11.** The change is reversed. At 11:35, the curve is back to normal.

Notice the order: from the general to the particular. Dashboard, then logs, then trace, then changes. Beginners often start with the logs and read for an hour without knowing what they're looking for.

### What can go wrong

- **Too many alarms.** After two weeks with 20 messages a day, everybody has muted the channel. A few good alarms are worth more than many.
- **Personal data in logs.** Logs are read by many people and copied to other systems. A question written there can't easily be removed again.
- **An alarm that nobody has tested.** The email address had a typing error. Trigger each alarm once on purpose after setting it up.
- **Logs that cost more than the application.** One team printed the complete prompt with 8,000 words at every step. The logs cost more than the model.

---

## PART E: Integration with AI Engineering Technologies

### A small file for logs and metrics

You need only one small Python file to have structured logs, request IDs and your own metrics. No extra library is needed. Read through it once, and then I'll explain the unusual parts.

```python
# observability.py
import contextvars
import json
import logging
import sys
import time
from datetime import datetime, timezone

request_id_var = contextvars.ContextVar("request_id", default="-")
SERVICE = "handbook-api"


class JsonFormatter(logging.Formatter):
    """Turns every log message into one line of JSON."""

    def format(self, record):
        entry = {
            "time": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "service": SERVICE,
            "request_id": request_id_var.get(),
            "message": record.getMessage(),
        }
        entry.update(getattr(record, "fields", {}))
        if record.exc_info:
            entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(entry, ensure_ascii=False)


def setup_logging():
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(logging.INFO)


def log(message, **fields):
    logging.getLogger("app").info(message, extra={"fields": fields})


def emit_metrics(metrics, dimensions, **details):
    """Writes one log line that CloudWatch also turns into metrics."""
    entry = {
        "_aws": {
            "Timestamp": int(time.time() * 1000),
            "CloudWatchMetrics": [{
                "Namespace": "HandbookApi",
                "Dimensions": [list(dimensions)],
                "Metrics": [{"Name": name, "Unit": unit}
                            for name, (value, unit) in metrics.items()],
            }],
        },
        "request_id": request_id_var.get(),
        **dimensions,
        **{name: value for name, (value, unit) in metrics.items()},
        **details,
    }
    print(json.dumps(entry), flush=True)
```

**What's a `ContextVar`?** Your API handles many requests at the same time. If the request ID were a normal global variable, request B would overwrite the ID of request A. A `ContextVar` is a variable with its own value for each request. So `log()` always finds the right ID, and you don't have to pass it through every function.

**What does `emit_metrics` do?** It prints a JSON line with a special block called `_aws`. When CloudWatch Logs receives such a line, it reads the block and creates metrics from it. This is called the **embedded metric format**. The beauty of it is that you print one line and get two things: a metric for charts and a log line with all the details. And your program doesn't have to wait for a call to the CloudWatch API.

Look at the last two lines of the entry. `dimensions` contains only `Service`, so it stays cheap. `details` and the request ID are in the same line but aren't dimensions. So you can search for them without paying for extra metrics.

### FastAPI with request ID and measured values

```python
# app.py
import logging
import os
import time
import uuid

import boto3
from botocore.exceptions import ClientError
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel

from observability import emit_metrics, log, request_id_var, setup_logging

setup_logging()
app = FastAPI()
bedrock = boto3.client("bedrock-runtime")
MODEL_ID = os.environ["MODEL_ID"]


@app.middleware("http")
async def add_request_id(request: Request, call_next):
    request_id = str(uuid.uuid4())
    token = request_id_var.set(request_id)
    start = time.perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        response.headers["x-request-id"] = request_id
        return response
    finally:
        log("request finished", path=request.url.path, status=status,
            duration_ms=round((time.perf_counter() - start) * 1000))
        request_id_var.reset(token)


class Question(BaseModel):
    text: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask")
def ask(question: Question):
    log("question received", length=len(question.text))
    start = time.perf_counter()
    try:
        response = bedrock.converse(
            modelId=MODEL_ID,
            messages=[{"role": "user", "content": [{"text": question.text}]}],
            inferenceConfig={"maxTokens": 500},
        )
    except ClientError as error:
        code = error.response["Error"]["Code"]
        logging.getLogger("app").exception("model call failed")
        emit_metrics({"ModelErrors": (1, "Count")}, {"Service": "handbook-api"}, error_code=code)
        raise HTTPException(503, "The assistant is busy. Please try again.") from error

    usage = response["usage"]
    emit_metrics(
        {
            "ModelLatency": (round((time.perf_counter() - start) * 1000), "Milliseconds"),
            "InputTokens": (usage["inputTokens"], "Count"),
            "OutputTokens": (usage["outputTokens"], "Count"),
        },
        {"Service": "handbook-api"},
        stop_reason=response["stopReason"],
    )
    blocks = response["output"]["message"]["content"]
    return {"answer": "".join(block["text"] for block in blocks if "text" in block)}
```

**The middleware** is a function that runs around every request. It creates the ID, passes the request on and writes one line at the end with the duration. The `finally` makes sure that this line is also written if something crashes.

**The error case** is just as important. `logging.exception` writes the complete error with all its details into the log, for you. The user only gets a friendly sentence and the status 503. Never send the internal error text to the user. It can contain the names of your systems.

Here's what this program prints when a question arrives (shortened):

```text
{"level": "INFO", "request_id": "7f35f92b-...", "message": "question received", "length": 42}
{"_aws": {"...": "..."}, "request_id": "7f35f92b-...", "Service": "handbook-api", "ModelLatency": 2514, "InputTokens": 1840, "OutputTokens": 212, "stop_reason": "end_turn"}
{"level": "INFO", "request_id": "7f35f92b-...", "message": "request finished", "path": "/ask", "status": 200, "duration_ms": 2533}
```

Three lines, one ID, the complete story.

### Traces without changing the code

Install the AWS package for OpenTelemetry:

```shell
pip install aws-opentelemetry-distro
opentelemetry-bootstrap -a install
```

The second command looks at which libraries you've installed, such as FastAPI, and adds the matching extensions. Then change the start command in the Dockerfile:

```dockerfile
ENV OTEL_PYTHON_DISTRO=aws_distro \
    OTEL_PYTHON_CONFIGURATOR=aws_configurator \
    OTEL_METRICS_EXPORTER=none \
    OTEL_LOGS_EXPORTER=none \
    OTEL_TRACES_EXPORTER=otlp \
    OTEL_EXPORTER_OTLP_TRACES_PROTOCOL=http/protobuf \
    OTEL_EXPORTER_OTLP_TRACES_ENDPOINT=https://xray.ap-south-1.amazonaws.com/v1/traces \
    OTEL_RESOURCE_ATTRIBUTES=service.name=handbook-api,deployment.environment=prod

CMD ["opentelemetry-instrument", "uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080"]
```

The first two lines say that the AWS version of OpenTelemetry should be used. The logs are switched off here because you're already printing them yourself. The spans go directly to X-Ray. No additional container is needed for this.

You now see each request and each AWS call as a span, automatically.

### Adding your own spans

Automatic recording knows nothing about your logic. It sees a call to Bedrock, but it doesn't know whether that was the search or the answer. So you add spans for the steps that matter to you:

```python
from opentelemetry import trace

tracer = trace.get_tracer("handbook-api")


def answer(question: str) -> str:
    with tracer.start_as_current_span("retrieve") as span:
        passages = search(question)
        span.set_attribute("passages.count", len(passages))
        span.set_attribute("passages.best_score", passages[0].score if passages else 0.0)

    with tracer.start_as_current_span("generate") as span:
        result = call_model(question, passages)
        span.set_attribute("tokens.output", result.output_tokens)

    return result.text
```

`search` and `call_model` stand for your own two functions. The first one finds the passages, and the second one asks the model. The only new thing here is the `with` line around each of them.

An **attribute** is a label on a span. Later, you can search for "all requests in which `passages.count` was 0". In contrast to metrics, many different values are no problem here.

### LangChain and LangGraph

Both work with OpenTelemetry as well. In a LangGraph application, each node is a natural span: "plan", "search", "answer". This is especially helpful for agents, because you can see which steps an agent took and how often it went in circles. [35: LLM observability](35_llm_observability_aws.md) shows this in detail.

### Lambda

With Lambda, you have less to set up. Logs arrive automatically. You switch on tracing with one setting, `TracingConfig: Active`. For structured logs and metrics, there's a good library from AWS called **Powertools for AWS Lambda**. It does the same as the small file above, with less code of your own.

---

## PART F: Practical Implementation

> **Cost warning:** Small tests fit within the monthly free tier of CloudWatch: 10 custom metrics and alarms, 5 GB of logs and 3 dashboards. In large systems, the logs are usually the most expensive part, because you pay for every gigabyte that arrives. The prices differ by region. Set a retention period for every log group.

### Step 1: Create the log group with a retention period

```shell
aws logs create-log-group --log-group-name /ecs/handbook-api --profile learn
aws logs put-retention-policy --log-group-name /ecs/handbook-api --retention-in-days 30 --profile learn
```

### Step 2: Permissions for the application

Your container has two roles, as you know from [27: ECS and Fargate](../topic_06_containers_on_aws/27_ecs_fargate.md). The **execution role** starts the container and writes the logs. The **task role** belongs to your code. For traces, the task role needs one more permission. AWS has a ready-made policy for this:

```shell
aws iam attach-role-policy --role-name handbook-api-task-role --policy-arn arn:aws:iam::aws:policy/AWSXrayWriteOnlyPolicy --profile learn
```

It only allows writing traces and not reading them. Your application has no reason to read them.

### Step 3: Switch on Transaction Search

This is a setting for the whole account and region. The easiest way is the console: **CloudWatch > Application Signals > Transaction Search > Enable**. The console then also sets up the necessary permission for X-Ray to write into CloudWatch Logs.

Afterwards, check with the CLI:

```shell
aws xray get-trace-segment-destination --profile learn
```

The answer should contain `"Destination": "CloudWatchLogs"` and `"Status": "ACTIVE"`. It can take about ten minutes before you see the first spans.

### Step 4: Ask questions about your logs

Open **CloudWatch > Logs Insights** and select your log group. These four queries cover most situations.

The complete story of one request:

```text
fields @timestamp, level, message, duration_ms, status
| filter request_id = "7f35f92b-904a-4c0f-8ac6-531ece1bef65"
| sort @timestamp asc
```

The slowest requests:

```text
filter message = "request finished"
| sort duration_ms desc
| limit 10
| display request_id, path, status, duration_ms
```

Response times in steps of five minutes:

```text
filter message = "request finished" and path = "/ask"
| stats count(*) as questions,
        pct(duration_ms, 50) as p50,
        pct(duration_ms, 95) as p95
  by bin(5m)
```

Tokens per hour:

```text
filter ispresent(InputTokens)
| stats sum(InputTokens) as input, sum(OutputTokens) as output by bin(1h)
```

You read such a query from top to bottom, like a chain. The first line selects, the next one calculates, and the last one sorts or displays. If you know Pandas or SQL, this will feel familiar. You pay for the amount of data searched, so always choose the shortest possible period.

### Step 5: Create an alarm

First the channel for messages. You have to confirm the subscription by clicking on the link in the email. Otherwise, nothing arrives.

```shell
aws sns create-topic --name handbook-alerts --profile learn
aws sns subscribe --topic-arn YOUR_TOPIC_ARN --protocol email --notification-endpoint you@example.com --profile learn
```

The first command answers with the ARN of the topic. Write it instead of `YOUR_TOPIC_ARN`, here and in the next commands.

Then an alarm for slow answers:

```shell
aws cloudwatch put-metric-alarm --alarm-name handbook-slow-answers --alarm-description "p95 above 15 s. Guide: https://wiki.example.com/handbook-slow" --namespace HandbookApi --metric-name ModelLatency --dimensions "Name=Service,Value=handbook-api" --extended-statistic p95 --period 60 --evaluation-periods 5 --datapoints-to-alarm 3 --threshold 15000 --comparison-operator GreaterThanThreshold --treat-missing-data notBreaching --alarm-actions YOUR_TOPIC_ARN --profile learn
```

In words: "Calculate the p95 every minute. If it's above 15,000 milliseconds in 3 of the last 5 minutes, send a message. If nobody asks anything, that's fine."

Test whether the message really arrives:

```shell
aws cloudwatch set-alarm-state --alarm-name handbook-slow-answers --state-value ALARM --state-reason "Test of the notification" --profile learn
```

CloudWatch corrects the state itself at the next check.

### Step 6: Use the Bedrock metrics

Bedrock already reports the most important values in the namespace `AWS/Bedrock`. This is how you get the tokens of the last 24 hours with Python:

```python
from datetime import datetime, timedelta, timezone

import boto3

cloudwatch = boto3.client("cloudwatch")
end = datetime.now(timezone.utc)

result = cloudwatch.get_metric_statistics(
    Namespace="AWS/Bedrock",
    MetricName="OutputTokenCount",
    Dimensions=[{"Name": "ModelId", "Value": "in.anthropic.claude-haiku-5-5"}],
    StartTime=end - timedelta(hours=24),
    EndTime=end,
    Period=3600,
    Statistics=["Sum"],
)

for point in sorted(result["Datapoints"], key=lambda p: p["Timestamp"]):
    print(point["Timestamp"].strftime("%H:%M"), int(point["Sum"]))
```

Other useful metrics are `InvocationLatency`, `TimeToFirstToken` for streaming, `InvocationThrottles` for refused calls and `InputTokenCount`. A small surprise: refused calls aren't counted in `Invocations`. So an alarm on `InvocationThrottles` is worthwhile, because otherwise you simply see fewer calls.

### Step 7: Find out who changed something

```shell
aws cloudtrail lookup-events --lookup-attributes "AttributeKey=EventName,AttributeValue=ModifyDBCluster" --max-results 5 --query "Events[].{Time:EventTime,Who:Username,What:EventName}" --output table --profile learn
```

This works in every account without preparation. New events don't appear immediately but usually after some minutes. For production, you should also create a trail that covers all regions and writes into a protected bucket.

### Step 8: Network setup

If your containers run in private subnets without internet access, they also need a way to the monitoring services. Without it, the application works but reports nothing, which is a nasty surprise. Create interface VPC endpoints for `logs`, `monitoring` and `xray`, as you did for other services in [6: Amazon VPC](../topic_02_storage_compute_network/06_amazon_vpc.md). Each endpoint costs a small amount per hour and availability zone.

### Step 9: Errors you will see and what they mean

| Error | What it means | What to do |
|---|---|---|
| No logs in the log group | The execution role isn't allowed to write, or the log driver is missing | Check `logs:CreateLogStream` and `logs:PutLogEvents` and the `logConfiguration` |
| Logs arrive late or only at the end | Python collects the output before printing it | Set `PYTHONUNBUFFERED=1` in the Dockerfile |
| The metric line is in the log, but there's no metric | The `_aws` block is faulty, often a timestamp in seconds | The timestamp must be in milliseconds, and each name must exist as a field |
| Alarm stays at INSUFFICIENT_DATA | Name, dimension or region doesn't match exactly | Compare with the metric in the console, including upper and lower case |
| Traces are missing, no error message | The role has no permission or the network has no way out | `AWSXrayWriteOnlyPolicy`, VPC endpoint for `xray` |
| `AccessDeniedException` with `lookup-events` | You aren't allowed to read CloudTrail | Ask for `cloudtrail:LookupEvents` |
| No email despite the alarm | The subscription hasn't been confirmed | Look in the spam folder and click on the link |

### Step 10: Cleanup

```shell
aws cloudwatch delete-alarms --alarm-names handbook-slow-answers --profile learn
aws sns delete-topic --topic-arn YOUR_TOPIC_ARN --profile learn
aws logs delete-log-group --log-group-name /ecs/handbook-api --profile learn
```

You can't delete metrics yourself. They disappear on their own when no new values arrive, and after 15 months at the latest. Custom metrics are only billed for the hours in which you send values.

### Development versus production

| | Development | Production |
|---|---|---|
| Log level | DEBUG is fine | INFO, and DEBUG only for a short time when searching for errors |
| Keep logs | 7 days | 30 to 90 days, longer in S3 |
| Traces | Record everything | Record everything if you can afford it, otherwise a part of it |
| Alarms | None or only costs | A few, each with a guide |
| CloudTrail | Event history is enough | Trail for all regions, in a separate account |
| Personal data in logs | Use invented test data | Never, or in a protected place |

---

## PART G: Interview Preparation

**Question 1: What's the difference between CloudWatch, CloudTrail and X-Ray?**

**Answer:**
CloudWatch tells me how my application is doing. It collects logs and metrics and triggers alarms. X-Ray shows the way of a single request through all services and where the time was spent. CloudTrail records who called which AWS function, so it's about changes and security. In an incident, I use them together: CloudWatch shows that something is wrong and since when, X-Ray shows where, and CloudTrail shows whether somebody changed something.

**Why:**
This is one of the most frequent AWS questions. A good answer doesn't only list definitions but shows how the three work together.

**Real-world example:**
An assistant became slow at 11:15. The metric showed the time, the trace showed the database, and CloudTrail showed a change to the database at 11:14.

**Possible follow-up question:**
Can you see the prompts sent to Bedrock in CloudTrail?

**Follow-up answer:**
No. CloudTrail shows which role called which model and when, but not the text. For prompts and answers, I switch on model invocation logging in Bedrock, which writes to CloudWatch Logs or S3. As it can contain personal data, access has to be strictly limited.

---

**Question 2: Users say that your RAG application is slow. How do you proceed?**

**Answer:**
I go from the general to the particular. First, I look at the dashboard: since when, how many are affected, is only p95 rising or p50 as well? Then I use Logs Insights to find the slowest requests and look for something they have in common. Then I open the trace of one of them and see which step takes the time: embedding, search, reranking or the model. Finally, I check in CloudTrail and in the deployment history what was changed shortly before. Only then do I change something.

**Why:**
The interviewer wants to see a method. "I'd use a quicker model" is guessing.

**Real-world example:**
A team replaced the model with a smaller one because of slow answers. It didn't help. The trace showed later that the reranker received 200 passages instead of 20.

**Possible follow-up question:**
What if the trace shows that the model is slow?

**Follow-up answer:**
I check the number of output tokens, because long answers simply take longer. I compare `TimeToFirstToken` with the total latency. If the first token arrives late, the prompt is very long, or the service is overloaded. If only the total is long, the answer is long. Then shorter answers, prompt caching, streaming or a different service tier help.

---

**Question 3: Why do you use percentiles and not the average for response times?**

**Answer:**
The average hides the bad cases. If nine requests take 2 seconds and one takes 30 seconds, the average is 4.8 seconds, which nobody has experienced. The p95 tells me what the slowest 5 percent experience at least. I look at p50 for the typical user and p95 or p99 for the bad cases. With LLMs, that's especially important, because the length of the answers varies greatly.

**Why:**
It's a small question, but it shows whether you've really worked with measured values.

**Real-world example:**
A dashboard showed an average of 3 seconds, and everybody was satisfied. The p99 was 45 seconds. This affected exactly the customers with the largest contracts.

**Possible follow-up question:**
Can you calculate the average of the p95 values of three containers?

**Follow-up answer:**
No, the result would be wrong. Percentiles can't be averaged. I have to calculate the percentile from all the individual values together. If I send the values of all containers to the same metric, CloudWatch does this for me.

---

**Question 4: How do you design good alarms?**

**Answer:**
I trigger alarms for things users notice: errors, slow answers, or no requests at all. I don't trigger them for causes like high processor load. The limit has to be exceeded several times, such as 3 of 5 minutes, so that short peaks don't matter. I set deliberately what missing data means. Each alarm contains a link to a guide with the first steps, and each has been tested once. If an alarm sounds and nobody has to do anything, I change or delete it.

**Why:**
Too many alarms are the most common reason why real problems are overlooked.

**Real-world example:**
A team had 40 alarms and ignored the channel. After reducing them to 6, they noticed a failure after 4 minutes. Before that, it had taken two hours.

**Possible follow-up question:**
What's a composite alarm for?

**Follow-up answer:**
It combines several alarms with a rule, such as "errors are high AND it's not a planned maintenance". If one cause triggers five alarms, I get one message. The individual alarms remain visible for the investigation.

---

**Question 5: How would you add tracing to a new Python application on AWS?**

**Answer:**
With OpenTelemetry, using the AWS Distro for OpenTelemetry. I install the package and start the application with `opentelemetry-instrument`. FastAPI and boto3 calls are then recorded automatically. For my own steps, such as "retrieve" and "generate", I add spans with attributes like the number of passages. I send the spans to the X-Ray endpoint. I wouldn't use the old X-Ray SDK any more, because it's been in maintenance mode since February 2026.

**Why:**
The last sentence shows that your knowledge is current. OpenTelemetry also keeps you independent of one provider.

**Real-world example:**
A company moved from X-Ray to a different monitoring product. The services with OpenTelemetry needed one changed setting. The services with the old SDK had to be rewritten.

**Possible follow-up question:**
How do you connect logs and traces?

**Follow-up answer:**
I write the current trace ID into each log line. Then I can jump from a log line to the trace and back. With OpenTelemetry, I can read the ID from the current span.

---

## PART H: Production Notes and Troubleshooting

### What to do in real projects

- Write JSON logs and a request ID from the **first** day. Adding them later means touching every file.
- Set a retention period for every log group. Check once a month whether there are new groups without one.
- Build one dashboard per application that fits on one screen. At the top: what users notice. Below: possible causes.
- Give every alarm an owner and a guide.
- Never log passwords, tokens or keys. Check this in code reviews.
- Create a CloudTrail trail for all regions, including those you don't use. Attackers like to use regions in which nobody is looking.
- Mark deployments in your dashboard. The first question in every incident is "What changed?"

### How to keep the cost of logs down

Logs become expensive because of what you write, not because of how long you keep it. The arrival costs far more than the storage. So the retention period helps only a little. What helps a lot is writing less:

- Don't log health checks. A load balancer calls `/health` every few seconds, day and night, on every container.
- Write one rich line at the end and not ten small ones on the way.
- Don't write complete documents or prompts into the application log.
- For logs that you rarely search, there's a cheaper log class with fewer functions.

### When something doesn't work

| What you notice | What to check |
|---|---|
| The CloudWatch bill suddenly doubles | A new log group with DEBUG, or a dimension with many values |
| Two services appear as separate traces | The trace ID isn't being passed on. Is the HTTP library supported by OpenTelemetry? |
| The alarm keeps switching between OK and ALARM | Limit too close to the normal value, or period too short |
| Metrics are correct, but the dashboard is empty | Wrong region selected in the console |
| A request has log lines without a request ID | The code runs in a separate thread that doesn't inherit the `ContextVar` |
| An event is missing in CloudTrail | It's a data event, or it was recorded in another region. IAM events are in `us-east-1` |
| Everything looks healthy, but users complain | You're measuring only the server. Look at the network, the browser and the quality of the answers |

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. CloudWatch shows how the system is doing, X-Ray shows where a request spends its time, and CloudTrail shows who changed something.
2. Write logs as JSON, with a request ID in every line. Then you can find and calculate things instead of reading.
3. Metrics are numbers over time for charts and alarms. Never use values like user IDs as dimensions, because each combination costs money.
4. Look at p50 and p95 and not at the average.
5. An alarm should report something users notice, only after repeated violations, and with a guide.
6. A trace consists of spans. Use OpenTelemetry with ADOT, because the old X-Ray SDK is in maintenance mode.
7. CloudTrail shows Bedrock calls but not the texts. CloudTrail Lake is closed to new customers.

**What a real AI Engineer takes away:** you can't repair what you can't see. Half an hour for JSON logs, a request ID and three alarms at the start of a project saves you whole nights later. And in an incident, the order counts: dashboard, logs, trace, changes.

---

### References

- [What is Amazon CloudWatch?](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html)
- [CloudWatch Logs Insights query syntax](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CWL_QuerySyntax.html)
- [Embedded metric format specification](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Embedded_Metric_Format_Specification.html)
- [Composite alarms](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarm-combining.html)
- [Sending telemetry with the ADOT SDK](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-OTLP-UsingADOT.html)
- [Enable Transaction Search](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Enable-TransactionSearch.html)
- [X-Ray SDK migration to OpenTelemetry](https://docs.aws.amazon.com/xray/latest/devguide/xray-sdk-migration.html)
- [What is AWS CloudTrail?](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html)
- [CloudTrail Lake availability change](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-lake-service-availability-change.html)
- [Amazon Bedrock runtime metrics](https://docs.aws.amazon.com/bedrock/latest/userguide/monitoring-runtime-metrics.html)
- [Amazon CloudWatch pricing](https://aws.amazon.com/cloudwatch/pricing/)

---

**Practise:** [the exercises for Topic 8](exercises/tasks.md) cover all the sub-topics of Monitoring, security and cost.

**Previous:** [32: Model Monitoring and SageMaker Pipelines](../topic_07_sagemaker/32_sagemaker_operations.md) · **Next:** [34: IAM Security Best Practices, KMS Encryption and AWS WAF](34_security_hardening.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_08_monitoring_and_security/33_observability_aws.md)*
