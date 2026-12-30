# 29: Application Load Balancer and Auto Scaling

**[Topic 6: Containers on AWS](../README.md#topic-6-containers-on-aws)** · **Sub-topic 29 of 42** · [All topics](../README.md) · [Exercises for Topic 6](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [28: Amazon EKS](28_eks.md) · **Next:** [30: Amazon SageMaker AI and SageMaker Studio](../topic_07_sagemaker/30_sagemaker_overview.md)

---

## PART A: Topic Overview

### Two questions that belong together

In [27: ECS and Fargate](27_ecs_fargate.md) and [28: EKS](28_eks.md), you started several copies of your RAG API. This raises two questions:

1. A user sends a request. **Which** of the copies should answer it?
2. **How many** copies do you need right now?

The first question is answered by a **load balancer**. The second one is answered by **auto scaling**. One distributes the work, and the other makes sure that enough workers are there. In practice, you always set them up together.

### What a load balancer does

Your three containers have three different private IP addresses, and these change with each update. You can't give them to your users. You need **one** fixed address.

This address belongs to the load balancer. All requests arrive there. It picks one of the containers, passes the request on, and sends the answer back to the user. The user doesn't notice that there are several containers.

It also constantly checks which containers are healthy. If one stops responding, it gets no more requests. This is what makes your application reliable: a container can die, and the users don't notice.

On AWS, the most important one for web applications is the **Application Load Balancer**, or **ALB**. It understands HTTP. So it can look into a request and decide by the address: "`/chat` goes to the chat service, and `/admin` goes to a different one."

### What auto scaling does

An internal assistant is used by 5 people at 6 AM, by 300 at 10 AM, and by nobody at night. If you always run enough containers for 300, you pay for a lot of unused computing power. If you run only enough for 5, everyone waits at 10 AM.

Auto scaling changes the number automatically. You say: "At least 2, at most 12, and adjust it so that each one handles about 30 requests at a time." AWS measures and does the rest.

### Why AI applications are different

Here, many people make mistakes, because the advice in general tutorials was written for ordinary websites.

An ordinary website answers in 50 milliseconds, and each request needs about the same effort. The processor load shows well how busy a container is.

Your chat API needs 5 to 40 seconds for an answer. During most of this time, it's **waiting** for the model. The processor is almost idle. A container can have 200 open requests and still show only 10 percent processor load. If you scale by processor load, as in most tutorials, **nothing happens**, although your users have long been waiting.

In addition, requests are very different. "Hello" takes one second, and "Summarise these 40 pages" takes a minute. If you simply distribute them in turn, one container may get all the difficult ones.

And finally, there's a limit that you can't remove with more containers: the number of requests and tokens that Bedrock allows you per minute.

This topic shows you how to deal with these three special features.

---

## PART B: Important Concepts, Explained One at a Time

### 1. The parts of a load balancer

An ALB consists of three parts, and a request passes through them in this order:

**The listener** waits at a port, normally 443 for HTTPS. It accepts the connection.

**The rules** decide where the request goes. "If the path begins with `/api`, then to group A." They're checked in the order of their numbers. If none fits, the default rule applies.

**The target group** is a list of targets, for example your three containers, together with the information on how to check whether they're healthy.

With ECS and Fargate, you don't maintain this list by hand. The service enters each new task and removes the old ones. The target group must have the type `ip`, because each Fargate task has its own IP address and there's no server you could name.

### 2. HTTPS ends at the load balancer

Your users should connect with encryption. For this, you need a certificate. **AWS Certificate Manager (ACM)** issues it free of charge for use with an ALB and renews it automatically.

The load balancer decrypts the request and passes it on to your container within your VPC. So your Python code doesn't have to deal with certificates. Some companies also require encryption on the second part of the way. This is possible too, but then you need a certificate in the container as well.

Add a second listener on port 80 that does only one thing: send everyone on to HTTPS.

### 3. Health checks: who gets requests?

The load balancer regularly calls an address in each container, for example `/health`. If it answers with status 200, everything is fine. After several failed attempts, the target gets no more requests.

The default is one check every 30 seconds, and two failures in a row make a target unhealthy. So up to a minute can pass before a broken container is recognised. You can shorten the interval, for example to 10 seconds.

**What should `/health` check?** Many think: as much as possible. That's a dangerous mistake. Suppose `/health` also calls Bedrock, and Bedrock is unavailable for a minute. Then **all** your containers report "unhealthy" at the same time. ECS begins to replace them all. A small external disruption has become a complete failure.

So `/health` only answers the question "Is this process alive and able to accept requests?" You monitor the state of Bedrock and the database separately, with metrics and alarms ([33: CloudWatch, CloudTrail and X-Ray](../topic_08_monitoring_and_security/33_observability_aws.md)).

By the way, if **all** targets are unhealthy, the ALB sends requests to all of them anyway. This is called "fail open". The idea is that a small chance is better than none.

### 4. Which container gets the next request?

An ALB offers several ways of distributing:

**Round robin**, the default: in turn. First container 1, then 2, then 3, then 1 again. This is good if all requests need about the same effort.

**Least outstanding requests:** the next request goes to the container with the fewest open requests. For LLM applications, this is almost always better. If container 1 is working on five long summaries, it gets nothing new for now, and the quick question goes to container 2.

Changing it is one setting in the target group. It's one of the cheapest improvements for a chat API, and hardly anyone thinks of it.

There's also **weighted random**, which can automatically send less to targets with noticeable errors.

### 5. Timeouts: why streams break off

The ALB has an **idle timeout**. If no data flows through a connection for 60 seconds, it's closed. That's the default.

"Idle" is the important word. A stream that sends a word every now and then may take ten minutes without being cut off. The problem comes from silence: your agent calls three tools and thinks for 70 seconds before the first word appears. The user gets status 504.

There are two solutions, and it's best to use both. First, increase the timeout, for example to 300 seconds. Second, send a sign of life every 15 seconds while the agent is working. In server-sent events, that's a line beginning with a colon, such as `: working`. The browser ignores it, but the connection stays open. It's even better to send something useful, such as "Searching the documents...".

There's a second, less well-known trap. Your own server also has a timeout for connections that are kept open. If it's **shorter** than that of the ALB, the ALB sometimes sends a request on a connection that your server is just closing. The result is a rare 502 that nobody can explain. In Uvicorn, this value is only 5 seconds by default. So set `--timeout-keep-alive` higher than the idle timeout of the ALB.

### 6. Taking containers away without breaking answers

If a container is to be removed, the ALB sends it no **new** requests. Running ones may finish. How long it waits for this is called the **deregistration delay**, by default 300 seconds.

This value and the stop timeout of the container ([27: ECS and Fargate](27_ecs_fargate.md)) belong together. ECS first deregisters the task from the load balancer and then sends the stop signal. If your answers take 60 seconds at most, a deregistration delay of 90 to 120 seconds is suitable. If you leave it at 300, updates take longer than necessary, but nothing breaks.

```mermaid
flowchart LR
    A["container should go"] --> B["draining: no new<br/>requests"] --> C["running answers<br/>are finished"] --> D["container stops"]
    B -->|"waiting time is over,<br/>stream still running"| X["cut off: choose<br/>the time long enough"]
```

**How to read this diagram**

A container is to be removed, for example because there's less going on. Follow the upper way first.

1. The load balancer puts it into the state **draining**. From now on, it gets no new requests.
2. The answers that are already running may finish.
3. Only then does the container stop. No user has noticed anything.

**The arrow downwards** is the bad case: the waiting time (deregistration delay) is over, but an answer is still being streamed. Then it's cut off in the middle.

So you need two numbers that fit your longest answer: the waiting time of the load balancer, and the stop timeout of the container. If your answers take 60 seconds at most, 90 to 120 seconds is suitable.

**And why not simply choose a very long time?** Because then every update takes that long too. The default of 300 seconds is often too much.

### 7. Sticky sessions: always to the same container?

An ALB can make sure that a user always reaches the same container. This is called **sticky sessions**. Some use it because their application keeps the conversation in memory.

This is a patch, not a solution. If the container is replaced, the conversation is gone. And the load is distributed badly, because users stay with "their" container even when others are free. Store the conversation in DynamoDB. Then every container can answer every request, and you don't need sticky sessions.

### 8. ALB or something else?

**API Gateway** ([sub-topic 11](../topic_03_serverless_applications/11_api_gateway.md)) also accepts HTTP requests. It offers much for APIs: limits per customer, API keys and checking requests. You pay per request. But it has limits on duration. It's a good choice in front of Lambda and for APIs that you offer to others.

**An ALB** has a fixed price per hour plus usage. It's good for containers with constant traffic and long streams.

**A Network Load Balancer (NLB)** works one level lower. It doesn't understand HTTP but passes on connections very quickly. You need it for special protocols or if you need fixed IP addresses.

For a chat API on ECS, the ALB is the normal choice.

### 9. Auto scaling: minimum, maximum and desired

There are three numbers for each service:

- **Minimum:** never fewer. In production, at least 2, so that one failure doesn't stop everything.
- **Maximum:** never more. This is your protection against surprising bills, and it protects your database.
- **Desired:** how many there should be now. Auto scaling changes this value between the two others.

Think about the maximum carefully. It isn't only about money. Ask: "If all 40 containers are running, can the database handle the connections? And does my Bedrock quota allow so many requests?" If not, the maximum is too high.

### 10. Target tracking: the thermostat

The simplest and best way for most cases is called **target tracking**. It works like a thermostat. You set a target value for a measured value, and AWS adjusts the number.

Example: "30 requests per container." There are 3 containers and 180 requests. That's 60 for each, twice the target. So the number is doubled to 6.

You don't have to say **when** and by **how much**. AWS creates the necessary alarms itself.

It's cautious in one direction: it scales out quickly and scales in slowly. That makes sense. Having too many for a few minutes costs a little money. Having too few costs you users.

### 11. The right measured value: the most important decision

Which value shows that **your** application is busy?

**Processor load** fits when calculation is being done: reading PDFs, creating embeddings with your own model, image processing. It doesn't fit an API that waits for Bedrock.

**Requests per container** (`ALBRequestCountPerTarget`) is offered ready-made. It counts how many requests **arrive** per minute. That's good if they all take about the same time. If the answers suddenly take twice as long, the number of arriving requests stays the same, although twice as many are open at the same time.

**Open requests per container** is the best value for LLM APIs. It shows how many answers are being created at this moment. You have to measure it yourself and send it to CloudWatch, which is only a few lines ([Part E](#part-e-integration-with-ai-engineering-technologies)).

**Queue length per worker** is the right value for workers. There's an example in the next section.

A good question for finding the value is: "What gets full first when too many users come?" That's what you measure.

```text
LLM API: 200 users are waiting for the model

CPU                     #                       5 percent     "everything's fine", nothing happens
open requests per task  ####################    100 of 20     add containers now
```

**How to read this diagram**

Both lines show the same moment: 200 users are waiting for an answer from the model. The length of the bar shows how busy the container **seems** to be.

1. **CPU:** 5 percent. Your container isn't calculating anything. It has sent the requests to Bedrock and is waiting. For the automatic scaling, everything looks fine, so it does nothing. Meanwhile, the users wait longer and longer.
2. **Open requests per task:** 100, although 20 would be the target. Here, you see immediately that five times as many containers are needed.

The load is the same in both. Only the measured value is different.

**Remember:** ask yourself what your container spends its time on. If it calculates (reading PDFs), measure the CPU. If it waits (calling an LLM), measure the open requests. A worker with a queue measures the length of the queue.

### 12. Scaling workers by the queue

Your worker processes documents from a queue. Processing one takes 30 seconds on average. You've promised that each document is ready after five minutes at the latest.

A worker manages 10 documents in five minutes. So at most 10 documents may be waiting **for each worker**. That's your target value: 10.

Now 200 documents are waiting, and 4 workers are running. That's 50 for each, five times too many. So the number goes up to 20 workers.

This calculation is called **backlog per task**, and it's a popular interview question. Remember the formula: acceptable waiting time divided by the processing time of one item.

One difficulty: with 0 workers, you'd be dividing by zero. If you want to go down to zero, you need an additional rule that starts the first worker as soon as anything is in the queue.

### 13. Other kinds of scaling

**Scheduled:** "Every weekday at 8:45, at least 8 containers." If you know that everyone arrives at 9, don't wait for the measured value to rise.

**Predictive:** AWS learns from the past weeks and starts containers before the load arrives. This is suitable for regular patterns.

**In steps:** you define yourself what happens at which value. This is more work and only necessary in special cases.

Combining them is sensible: a schedule for what you know, and target tracking for the rest.

### 14. Scaling takes time

From the rise in load to the finished container, several things have to happen: the value is measured, the alarm waits for a few minutes, a container is started, the image is loaded, the application starts, and the health check passes. For a small API, that's **two to five minutes** in total. With a model of your own on a GPU, it can be ten or more.

So auto scaling doesn't help against a sudden rush within seconds. Against that, only three things help: a reserve that's always running, starting beforehand according to a schedule, or a queue that catches the rush.

This is why small images matter ([26: Docker and ECR](26_docker_ecr.md)) and why the target value shouldn't be at the limit. If a container can handle 50 requests, choose 30 as the target. The rest is your reserve until new containers are ready.

### 15. The limit that you can't scale away

You have 40 containers, everything is green, and users still see errors. The reason is a `ThrottlingException` from Bedrock. Your quota for tokens per minute is used up.

More containers now make it **worse**. They all send more requests, get rejected, try again and create even more load.

What helps here is different: waiting a little longer after each failed attempt (with a random part), a limit per user, a smaller model for simple questions, prompt caching, cross-Region inference or a higher quota ([15: Bedrock](../topic_04_bedrock/15_bedrock_architecture.md)).

The general lesson is that a system is only as strong as its narrowest part. Before you raise the maximum, ask where that part is.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: The way of a request through the load balancer

```mermaid
flowchart LR
    U["User"] -->|"HTTPS"| L["Listener<br/>port 443"]
    L --> R{"Rules"}
    R -->|"/admin/*"| TG2["Target group: admin"]
    R -->|"everything else"| TG1["Target group: chat"]
    TG1 --> A["Task 1<br/>healthy, 12 open"]
    TG1 --> B["Task 2<br/>healthy, 3 open"]
    TG1 -.->|"gets nothing"| C["Task 3<br/>unhealthy"]
```

**How to read this diagram**

Follow the request from the left.

1. The user calls the address with HTTPS. The **listener** on port 443 receives it.
2. The **rules** look at the path. `/admin/...` goes to one group, everything else to the group "chat".
3. In the group, there are three tasks. The load balancer chooses one of them.
4. **Task 3** has a dotted arrow: it's unhealthy and gets nothing until its health check works again.

Now look at the numbers in the boxes. Task 1 has 12 open requests, task 2 only 3. With "least outstanding requests", the next request goes to **task 2**. With "round robin", it's simply taken in turn, so it could just as well be task 1.

For LLM applications, the first is better, because one answer takes 2 seconds and another 40. Taking turns would be fair with the number but not with the work.

Official reference: [What is an Application Load Balancer?](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html)

### Diagram 2: How the number of containers follows the load

```mermaid
sequenceDiagram
    participant A as Your API
    participant CW as CloudWatch
    participant AS as Auto scaling
    participant E as ECS
    A->>CW: Every minute: open requests per task = 60
    CW->>AS: Target is 30. That's too high
    AS->>E: Desired number from 3 to 6
    E->>E: Start 3 tasks, load the image, health check
    Note over E: Two to five minutes in total
    A->>CW: Now 30 per task
    Note over AS: Later: load drops, tasks are removed slowly
```

**How to read this diagram**

Time runs from top to bottom.

1. Every minute, your API reports: 60 open requests per task.
2. CloudWatch compares this with the target, 30. That's twice as much.
3. Auto scaling calculates: twice as much load, so twice as many tasks. It changes the desired number from 3 to 6.
4. ECS sees that three are missing and starts them.
5. Now there are 30 per task again.
6. Later, when less is going on, tasks are removed, but slowly, so that it doesn't go up and down all the time.

Two things are important here. Auto scaling never starts a container itself. It only changes a **number**, and ECS does the rest. And pay attention to the note in the middle: it takes two to five minutes. For this time, the three old containers have to carry the load alone. So choose the target so that they have some room left.

Official reference: [Use a target metric to scale Amazon ECS services](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-autoscaling-targettracking.html)

---

## PART D: AI Engineering Use Case

### The business problem

An online learning platform offers a study assistant. On normal days, 200 students use it at the same time. In the week before exams, it's 2,000, mostly in the evening from 7 to 11 PM. Answers stream for 10 to 40 seconds. Students can also upload scripts, which are processed in the background. In the last exam week, the assistant was unusable for two evenings. The team wants to know why, and to prevent it.

### Looking for the cause

At first, everyone assumes that there were too few containers. But the measured values tell a different story:

- The processor load of the containers never went above 15 percent. The team had scaled by processor load with a target of 60 percent. So **no additional container was ever started**. All 2,000 students shared three containers.
- One of the three had three times as many open requests as the others, because the distribution was in turn.
- From 8 PM, Bedrock rejected a third of the requests. The application tried again immediately, up to five times.

There were three causes at once, and none would have been found by guessing.

### The design

```mermaid
flowchart TB
    U["Students"] --> ALB["ALB<br/>least outstanding requests<br/>idle timeout 300 s"]
    ALB --> API["Chat API<br/>4 to 40 tasks<br/>by open requests"]
    API -->|"with a limit"| BR["Bedrock"]
    U -->|"upload"| S3 --> Q["Queue"] --> W["Worker<br/>0 to 20 tasks<br/>by queue length"]
    W -->|"with its own limit"| BR
```

**How to read this diagram**

Two parts scale here, and each by its own measured value.

**The chat (left):** students ask questions through the load balancer. It's set to "least outstanding requests", and the idle timeout is 300 seconds, so that long answers don't break off. The chat API has 4 to 40 tasks, and the number follows the **open requests**.

**The documents (right):** students upload scripts. They wait in a queue, and the worker has 0 to 20 tasks. The number follows the **length of the queue**.

Now look at the two arrows to Bedrock. Both have a limit, and each has its **own**. Why? Both share one quota. If the worker suddenly processes 20 documents at the same time, it could use up everything, and the chat would get errors. With its own limit, a part always remains for the students who are waiting.

### Building it, decision by decision

**First: the right value.** The team lets each container count how many answers it's creating at the moment and send this number to CloudWatch every minute. A load test shows that one container manages 80 simultaneous streams before it becomes slower. The target is set to 50. The difference is the reserve while new containers are starting.

**Second: the limits.** 2,000 students divided by 50 is 40 containers. That's the maximum. The minimum is 4. The team calculates whether the database can cope with 40 containers with 10 connections each. It can, but only with RDS Proxy.

**Third: getting ahead of the rush.** On exam evenings, the load doesn't rise slowly but within ten minutes. Auto scaling alone would be too slow. So the minimum is raised to 20 by schedule at 6:45 PM and lowered again at 11:30 PM.

**Fourth: the Bedrock limit.** The team calculates: 2,000 students, each asking one question every two minutes, with 3,000 tokens per question. That's 3 million tokens per minute. The quota was far below that. The team applies for a higher one **four weeks in advance**, uses prompt caching for the unchanged part and lets a smaller model answer simple questions. After a rejection, the application waits 1, 2, 4 seconds, plus a random share, and gives up after three attempts with a friendly message.

**Fifth: separating the important from the unimportant.** Scripts can wait, but chats can't. The workers get their own upper limit for Bedrock requests, so they never use up the quota of the chat. In the evening, the maximum number of workers is reduced.

**Sixth: testing before it matters.** Two weeks before the exams, the team simulates 2,000 students. For this, it uses a fake model that only waits and sends words, so that the test doesn't cost thousands of dollars. After that, there's a small test with the real model.

### The next exam week

At 6:45 PM, 20 containers are running. At 8:30 PM, there are 34. The time until the first word stays below two seconds. Bedrock rejects 0.4 percent of the requests, and the second attempt succeeds. At midnight, only 4 containers are left. The assistant costs more on such an evening than on a normal one, but far less than if 40 containers were running all year.

### What can go wrong

**A new version contains a mistake, and each request hangs.** The number of open requests rises, and auto scaling starts container after container, up to the maximum. All of them hang. This shows why there must be a maximum and an alarm when it's reached.

**In a zone, there's a disruption.** The load balancer distributes to the two others. As the target value contains a reserve, they can cope until new containers have started.

---

## PART E: Integration with AI Engineering Technologies

### Counting open requests in FastAPI

```python
import asyncio
import os
from contextlib import asynccontextmanager

import boto3
from fastapi import FastAPI, Request

cloudwatch = boto3.client("cloudwatch", region_name=os.environ.get("AWS_REGION", "ap-south-1"))
open_requests = 0
peak = 0


async def report_forever():
    global peak
    while True:
        await asyncio.sleep(60)
        value, peak = peak, open_requests
        try:
            await asyncio.to_thread(
                cloudwatch.put_metric_data,
                Namespace="StudyAssistant",
                MetricData=[{
                    "MetricName": "OpenRequestsPerTask",
                    "Dimensions": [{"Name": "Service", "Value": "chat-api"}],
                    "Value": value,
                    "Unit": "Count",
                }],
            )
        except Exception as error:      # measuring must never stop the API
            print("could not send metric:", error)


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(report_forever())
    yield
    task.cancel()


app = FastAPI(lifespan=lifespan)


class CountOpenRequests:
    """Counts until the last byte of a stream has been sent."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        global open_requests, peak
        if scope["type"] != "http" or scope["path"] == "/health":
            return await self.app(scope, receive, send)
        open_requests += 1
        peak = max(peak, open_requests)
        try:
            await self.app(scope, receive, send)
        finally:
            open_requests -= 1


app.add_middleware(CountOpenRequests)
```

Each container sends its own highest value of the last minute. CloudWatch calculates the average over all containers. That's exactly "open requests per task".

Why isn't the shorter `@app.middleware("http")` used here? With it, the code after `call_next` runs as soon as the answer **begins**. For a stream, it would count too early and always show nearly zero. This version counts until the end of the stream.

If you run several Uvicorn processes in one container, each counts for itself. Then the average is per process and not per container. The simplest way is one process per container and more containers instead.

### Sending signs of life while an agent is working

```python
import asyncio
import json


async def with_heartbeat(source, seconds: float = 15):
    """Passes on all events and sends a comment line when nothing happens for a while."""
    iterator = source.__aiter__()
    pending = asyncio.ensure_future(iterator.__anext__())
    try:
        while True:
            done, _ = await asyncio.wait({pending}, timeout=seconds)
            if not done:
                yield ": still working\n\n"       # the browser ignores this line
                continue
            try:
                event = pending.result()
            except StopAsyncIteration:
                break
            yield f"data: {json.dumps(event)}\n\n"
            pending = asyncio.ensure_future(iterator.__anext__())
    finally:
        pending.cancel()
```

You put this around the stream of a LangGraph agent, for example `with_heartbeat(events_of(graph))`, where `events_of` is your own function that turns the events of the graph into simple dictionaries. The connection then stays open, even if a tool needs 90 seconds.

### Protecting Bedrock within a container

```python
import asyncio

bedrock_slots = asyncio.Semaphore(50)       # at most 50 model calls at a time per container


async def call_model(messages):
    async with bedrock_slots:
        return await asyncio.to_thread(converse_once, messages)     # your boto3 function
```

If more requests arrive, they wait here instead of overloading Bedrock. With 40 containers and 50 places, that's up to 2,000 simultaneous calls. This number must fit your quota. Note that `asyncio.to_thread` uses a limited pool of threads. If it's smaller than 50, that's the real limit, so set the size of the pool deliberately.

### boto3 with sensible retries

```python
import boto3
from botocore.config import Config

bedrock = boto3.client(
    "bedrock-runtime",
    region_name="ap-south-1",
    config=Config(retries={"mode": "adaptive", "max_attempts": 4}, read_timeout=120, connect_timeout=5),
)
```

The mode `adaptive` slows down by itself if requests are rejected. Don't build a second loop with repetitions around it. Four attempts inside and five outside become twenty.

### Starting Uvicorn in the Dockerfile

```dockerfile
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080", "--timeout-keep-alive", "310"]
```

310 seconds is slightly more than the idle timeout of 300 seconds that you set on the load balancer.

---

## PART F: Practical Implementation

> **This costs money per hour.** An ALB costs from about 17 US dollars per month even without traffic, and each Fargate task is charged separately. Carry out this lab together with the one from [27: ECS and Fargate](27_ecs_fargate.md), and delete everything on the same day.

### Step 1: Prerequisites

The service from [27: ECS and Fargate](27_ecs_fargate.md) is running. Express Mode has already created a load balancer, a target group and scaling for you. So you can look at a working example and change it.

Here's something you should notice right away: by default, Express Mode scales between 1 and 20 tasks **by processor load, with a target of 60 percent**. You know from [Part B, section 11](#11-the-right-measured-value-the-most-important-decision) why this doesn't fit an API that waits for Bedrock. In Express Mode, you can choose the number of requests per target instead. For your own measured value, you set up the scaling yourself, as in Step 5.

### Step 2: Find your target group

```shell
aws elbv2 describe-target-groups --query "TargetGroups[].[TargetGroupName,TargetGroupArn,HealthCheckPath]" --output table --profile learn
aws elbv2 describe-target-health --target-group-arn YOUR_TARGET_GROUP_ARN --profile learn
```

The second command shows the state of each target and the reason if it isn't healthy. It's the most important command in this topic. Express Mode uses more than one target group for its canary deployments, so don't be surprised if one of them is empty.

### Step 3: Improve the distribution

```shell
aws elbv2 modify-target-group-attributes --target-group-arn YOUR_TARGET_GROUP_ARN --attributes "Key=load_balancing.algorithm.type,Value=least_outstanding_requests" "Key=deregistration_delay.timeout_seconds,Value=120" --profile learn
```

### Step 4: Increase the idle timeout

```shell
aws elbv2 modify-load-balancer-attributes --load-balancer-arn YOUR_LOAD_BALANCER_ARN --attributes "Key=idle_timeout.timeout_seconds,Value=300" --profile learn
```

### Step 5: Set up scaling for your own service

For a service that you created without Express Mode, first define the limits:

```shell
aws application-autoscaling register-scalable-target --service-namespace ecs --scalable-dimension ecs:service:DesiredCount --resource-id service/ai-dev/chat-api --min-capacity 2 --max-capacity 6 --profile learn
```

Then save the target value as `scaling.json`:

```json
{
  "TargetValue": 50,
  "ScaleOutCooldown": 60,
  "ScaleInCooldown": 300,
  "CustomizedMetricSpecification": {
    "MetricName": "OpenRequestsPerTask",
    "Namespace": "StudyAssistant",
    "Dimensions": [{"Name": "Service", "Value": "chat-api"}],
    "Statistic": "Average"
  }
}
```

```shell
aws application-autoscaling put-scaling-policy --policy-name open-requests --policy-type TargetTrackingScaling --service-namespace ecs --scalable-dimension ecs:service:DesiredCount --resource-id service/ai-dev/chat-api --target-tracking-scaling-policy-configuration file://scaling.json --profile learn
```

After adding, it waits one minute before adding more. After removing, it waits five. That's the "fast up, slowly down" from [Part B](#part-b-important-concepts-explained-one-at-a-time).

### Step 6: Add a schedule

```shell
aws application-autoscaling put-scheduled-action --service-namespace ecs --scalable-dimension ecs:service:DesiredCount --resource-id service/ai-dev/chat-api --scheduled-action-name evening --schedule "cron(45 18 ? * MON-FRI *)" --timezone "Asia/Kolkata" --scalable-target-action "MinCapacity=4,MaxCapacity=6" --profile learn
```

Always create the second action as well, which lowers the values again. Otherwise, the high minimum stays.

### Step 7: Scale workers by the queue, with boto3

```python
import boto3

scaling = boto3.Session(profile_name="learn", region_name="ap-south-1").client("application-autoscaling")

scaling.put_scaling_policy(
    PolicyName="backlog-per-worker",
    PolicyType="TargetTrackingScaling",
    ServiceNamespace="ecs",
    ScalableDimension="ecs:service:DesiredCount",
    ResourceId="service/ai-dev/doc-worker",
    TargetTrackingScalingPolicyConfiguration={
        "TargetValue": 10,
        "CustomizedMetricSpecification": {"Metrics": [
            {"Id": "waiting", "ReturnData": False, "MetricStat": {"Stat": "Sum", "Metric": {
                "Namespace": "AWS/SQS", "MetricName": "ApproximateNumberOfMessagesVisible",
                "Dimensions": [{"Name": "QueueName", "Value": "documents"}]}}},
            {"Id": "workers", "ReturnData": False, "MetricStat": {"Stat": "Average", "Metric": {
                "Namespace": "ECS/ContainerInsights", "MetricName": "RunningTaskCount",
                "Dimensions": [{"Name": "ClusterName", "Value": "ai-dev"},
                               {"Name": "ServiceName", "Value": "doc-worker"}]}}},
            {"Id": "backlog", "ReturnData": True, "Expression": "waiting / workers",
             "Label": "Documents waiting per worker"},
        ]},
    },
)
```

For this, Container Insights must be switched on in the cluster, because `RunningTaskCount` comes from there. The worker service must also have been registered as in Step 5, with a minimum of 1.

### Step 8: Create load and watch

Install a small tool such as `hey` or `k6`, or write a Python script with `httpx`. Begin with 20 simultaneous requests to a test address that only waits and doesn't call a model. Watch in the console how the metric rises, and after some minutes the number of tasks. Write down how long it takes from the first request until the new task is healthy. This number is worth more than any estimate.

### Step 9: IAM and network

- The task role needs `cloudwatch:PutMetricData` to send your own metric.
- The load balancer is in **public** subnets in at least two zones, and the tasks are in private ones.
- The security group of the load balancer allows port 443 from the internet. The security group of the tasks allows port 8080 **only from the security group of the load balancer** ([sub-topic 7](../topic_02_storage_compute_network/07_security_groups.md)).

### Step 10: Errors you will see and what they mean

| Error | Who reports it and why | What to do |
|---|---|---|
| `502 Bad Gateway` | The container closed the connection or sent nonsense | Has it crashed? Is the keep-alive time of the server too short? |
| `503 Service Unavailable` | The target group contains no targets | Are any tasks running? Is the service connected to the right group? |
| `504 Gateway Timeout` | The container didn't answer in time | Increase the idle timeout, send signs of life, and look for what's slow |
| Health check with `Target.Timeout` | The load balancer can't reach the container | Security group, port, or the server listens on `127.0.0.1` |
| Health check with `Target.ResponseCodeMismatch` | The answer isn't 200 | Wrong path, or `/health` requires a login |
| `ThrottlingException` | Bedrock, not the load balancer | Wait and repeat, limits, quota |

### Step 11: Cleanup

Delete the service first and then the load balancer and target groups. With Express Mode, the delete command from [27: ECS and Fargate](27_ecs_fargate.md) does this. Also remove the scaling settings of your own services:

```shell
aws application-autoscaling deregister-scalable-target --service-namespace ecs --scalable-dimension ecs:service:DesiredCount --resource-id service/ai-dev/chat-api --profile learn
```

### Development versus production

| In development | In production |
|---|---|
| One container, no scaling | At least two in different zones |
| Default settings | Values from a load test |
| HTTP is fine for a short time | HTTPS only, with a certificate from ACM |
| No firewall | AWS WAF in front of the ALB ([sub-topic 34](../topic_08_monitoring_and_security/34_security_hardening.md)) |
| No logs of the load balancer | Access logs in S3 |

---

## PART G: Interview Preparation

**Question 1: What does an Application Load Balancer do, and why do you need it?**

**Answer:**
It gives my application one fixed address, distributes the requests among several containers and sends nothing to unhealthy ones. As it understands HTTP, it can also route by path or host name, and it takes care of HTTPS. I need it as soon as more than one copy is running. Without it, users would have to know the changing addresses of the containers.

**Why:**
The basics. A good answer mentions reliability and not only distribution.

**Real-world example:**
A container crashes at 11 PM. The load balancer notices this and sends requests only to the two others. ECS starts a replacement. No user has noticed anything.

**Possible follow-up question:**
What's the difference from API Gateway?

**Follow-up answer:**
API Gateway offers more for managing APIs, such as limits per customer and API keys, and it's charged per request. An ALB is charged by the hour and usage and is better for constant traffic to containers with long streams.

---

**Question 2: Your chat API is slow, but the processor load is only 10 percent. Auto scaling does nothing. Why?**

**Answer:**
Because the containers are mostly waiting for the model, and waiting needs hardly any processor. So the processor load is the wrong value. I'd measure the number of open requests per container and scale by that. I'd find out the target value with a load test and leave a reserve. I'd also check whether Bedrock is rejecting requests, because in that case, more containers wouldn't help.

**Why:**
This is a typical mistake in LLM applications. The question separates people with practical experience from those who know only general tutorials.

**Real-world example:**
A team had set the target at 60 percent processor load. With 2,000 users, the load was at 15 percent, and the number of containers stayed at three.

**Possible follow-up question:**
Why not use the number of arriving requests per container?

**Follow-up answer:**
That works if all the answers take about the same time. If they take longer, for example because the model is slower, the number arriving stays the same, but more are open at once. The number of open requests shows this immediately.

---

**Question 3: How do you scale workers that process documents from an SQS queue?**

**Answer:**
By the number of waiting messages per worker. I determine the target value by dividing the acceptable waiting time by the processing time of one document. With five minutes and 30 seconds per document, that's 10. If 200 are waiting and 4 workers are running, the number is increased to 20. I set a maximum, so the workers don't overload the database or use up the model quota.

**Why:**
It tests whether you can derive a value instead of guessing one.

**Real-world example:**
In the evening, someone uploads 5,000 old contracts. The workers go up to the maximum and work through them during the night. The chat isn't affected, because it has its own service and its own limit.

**Possible follow-up question:**
Why isn't the total length of the queue enough?

**Follow-up answer:**
Because 200 messages are a lot for 2 workers and few for 50. Only the relation shows whether the number of workers fits.

---

**Question 4: Users report that long answers break off. What do you look at?**

**Answer:**
First, at when it happens. If it's always after 60 seconds of silence, it's the idle timeout of the load balancer. I increase it and send signs of life while the agent is working. If it happens during deployments, the stop timeout or the deregistration delay is too short. If it happens rarely and without a pattern with status 502, the keep-alive time of my server may be shorter than that of the load balancer. I also check whether the container was stopped because of too little memory.

**Why:**
Streaming has several timeouts in a row. The answer shows whether you know the whole way.

**Real-world example:**
An agent thought for 70 seconds before it wrote the first word. In the test with short questions, everything had worked.

**Possible follow-up question:**
Can a stream take longer than the idle timeout?

**Follow-up answer:**
Yes, as long as data keeps flowing. The timer starts again with each piece of data. Only silence leads to the end of the connection.

---

**Question 5: What should a health check test, and what not?**

**Answer:**
It should test whether the process is alive and can accept requests. It shouldn't call external services such as Bedrock. Otherwise, a short disruption there would make all containers unhealthy at the same time, and they'd all be replaced, although nothing is wrong with them. I monitor external services with separate metrics and alarms.

**Why:**
A well-meant mistake that has caused many real failures.

**Real-world example:**
The database is slow for 40 seconds. `/health` asks it each time and fails. ECS stops all containers, and the 40 seconds become 10 minutes.

**Possible follow-up question:**
What if a container needs two minutes to load a model?

**Follow-up answer:**
I set a health check grace period in the ECS service, so failures aren't counted during this time. In Kubernetes, I use a startup probe.

---

## PART H: Production Notes and Troubleshooting

### What to do in real projects

- Before the first large launch, carry out a load test, with a fake model at first.
- Choose the target value so that a reserve of 30 to 40 percent remains.
- Set an alarm for "the maximum number has been reached". Then you find out before your users do.
- Write down all the limits in one place: containers, database connections, Bedrock quota.
- Apply for quota increases weeks before you need them.
- Protect the load balancer against accidental deletion.

### A simple calculation for planning

You can answer the question "How many containers do I need?" with one formula:

> **Open requests at the same time = new requests per second × duration of a request in seconds**

With 20 new questions per second and 15 seconds per answer, 300 are open at the same time. If a container copes with 50, you need 6. With a reserve for one failed zone, you take 9.

This connection is called **Little's law**. In system design interviews, it makes a very good impression, because you calculate instead of guessing. It also shows something important: if the answers take twice as long, you need twice as many containers, although no more users have come.

### Recognising where the time goes

The load balancer provides metrics that lead you to the right place:

| What you see | What it means |
|---|---|
| `TargetResponseTime` rises | The containers or something behind them have become slower |
| `HTTPCode_Target_5XX_Count` rises | Your application reports errors. Read its logs |
| `HTTPCode_ELB_5XX_Count` rises, but the target count doesn't | The load balancer can't reach the containers, or the connection breaks off |
| `UnHealthyHostCount` above 0 | At least one container fails the health check |
| Everything normal, but users complain | Look at the time until the first word. The load balancer doesn't measure it for you ([35: LLM observability](../topic_08_monitoring_and_security/35_llm_observability_aws.md)) |

### When something doesn't work

| What you notice | What to check |
|---|---|
| The number of containers rises and falls all the time | Target value too low, waiting time for scale-in too short |
| Scaling comes too late | Schedule, larger reserve, smaller images |
| New containers are started, but nothing gets better | The narrowest part is elsewhere: database, Bedrock, connections |
| One container is overloaded and others are idle | Least outstanding requests, sticky sessions switched on by mistake |
| It never scales in | One of several policies still sees load. The number falls only if **all** agree |
| No scaling at all | Does the metric arrive? Are the dimensions spelled exactly the same? Without data, nothing happens |

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. The load balancer gives your application a fixed address and sends requests only to healthy containers.
2. For LLM requests, "least outstanding requests" distributes better than "in turn".
3. The idle timeout ends silent connections. Signs of life keep them open.
4. A health check tests only its own process, never Bedrock.
5. An LLM API waits more than it calculates. So scale by open requests and not by processor load.
6. Workers are scaled by the waiting messages per worker.
7. Scaling takes minutes. For a rush, you need a reserve or a schedule.
8. More containers don't help if Bedrock or the database is the limit.

**What a real AI Engineer takes away:** always ask what gets full first. Measure exactly that, scale by it, and know the limit behind it. And calculate the number of open requests with "arrivals times duration" before you choose any numbers.

---

### References

- [What is an Application Load Balancer?](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html)
- [Health checks for Application Load Balancer target groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)
- [Edit target group attributes for your Application Load Balancer](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html)
- [Use a target metric to scale Amazon ECS services](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-autoscaling-targettracking.html)
- [Scale Amazon ECS services based on an Amazon SQS queue](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-autoscaling-queue.html)
- [What is Application Auto Scaling?](https://docs.aws.amazon.com/autoscaling/application/userguide/what-is-application-auto-scaling.html)

---

**Practise:** [the exercises for Topic 6](exercises/tasks.md) cover all the sub-topics of Containers on AWS.

**Previous:** [28: Amazon EKS](28_eks.md) · **Next:** [30: Amazon SageMaker AI and SageMaker Studio](../topic_07_sagemaker/30_sagemaker_overview.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_06_containers_on_aws/29_load_balancing_scaling.md)*
