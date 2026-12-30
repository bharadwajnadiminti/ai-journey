# 27: Amazon ECS and AWS Fargate

**[Topic 6: Containers on AWS](../README.md#topic-6-containers-on-aws)** · **Sub-topic 27 of 42** · [All topics](../README.md) · [Exercises for Topic 6](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [26: Docker and Amazon ECR](26_docker_ecr.md) · **Next:** [28: Amazon EKS](28_eks.md)

---

## PART A: Topic Overview

### Where we are

In [26: Docker and ECR](26_docker_ecr.md), you packed your RAG API into an image and pushed it to ECR. The image is now stored safely on AWS, but it doesn't do anything there. Nobody can send it a question. Something has to start a container from it, keep it running, and connect it to your users.

You could rent a server with EC2, log in, install Docker and type `docker run`. That works for an afternoon. Then the problems begin:

- The container crashes at 2 AM. Who starts it again?
- Your company has 500 users instead of 20. Who starts more containers, and on which servers?
- You have a new version. How do you replace the old one without interrupting users who are reading an answer?
- The server itself breaks. Where do your containers go?

A program that takes care of all this is called a **container orchestrator**. You tell it what you want, for example "three copies of this image, always", and it makes sure that this stays true.

**Amazon ECS** (Elastic Container Service) is AWS's own orchestrator. **AWS Fargate** is a way of running the containers without having servers of your own.

### ECS and Fargate are two different things

Beginners often mix them up, so let's separate them clearly.

**ECS makes the decisions.** It knows how many containers should run, notices when one dies, starts a new one, and organises updates.

**Fargate provides the computing power.** Each container needs a processor and memory from somewhere. With Fargate, you say "1 processor and 2 GB", and AWS provides exactly this. You never see the server behind it. You don't choose it, update it or log in to it.

ECS can also use other sources of computing power, such as your own EC2 servers. You need this mainly if you want GPUs. For an API that calls Bedrock, "ECS with Fargate" is the usual choice, and that's what this topic is mostly about.

### Why not simply stay with Lambda?

In [10: Lambda](../topic_03_serverless_applications/10_lambda.md), you ran code on AWS without servers, too. Lambda is great, and for many tasks it's still the better choice. But think about what a chat API does. It opens a connection to the model and waits. The answer arrives word by word for 20 seconds. During this time, your program hardly calculates anything.

In a container with FastAPI, one process can hold a hundred such waiting connections at the same time. The container also runs permanently, so there's no cold start. Streaming works naturally, connections to a database stay open, and loaded libraries stay in memory.

The price is that a container costs money for as long as it runs, even at night when nobody asks anything. Lambda costs nothing then.

A rough guide: for short jobs that are triggered by an event and for little or very irregular traffic, use Lambda. For an API that's used all day, streams answers, or needs large libraries, use ECS.

### What this looks like in an AI Engineer's work

A typical AI product has several containers on ECS: the chat API, a worker that processes uploaded documents, perhaps an MCP server that offers tools to an agent, and an evaluation job that runs at night. They all come from images in ECR. When you change the code, a pipeline builds a new image and tells ECS to use it. In many companies, this is exactly the setup you'll find on your first day.

---

## PART B: Important Concepts, Explained One at a Time

### 1. The task definition: a description of what should run

Think back to the `docker run` command. You gave it an image, a port and environment variables. ECS needs the same information, and more. You write it down once in a JSON document, the **task definition**.

It answers these questions: Which image? How much processor and memory? Which port? Which environment variables? Which secrets? Where do the logs go? Which IAM roles?

A task definition doesn't run anything. It's a description, just as a Python class isn't an object yet.

Each time you change something, a new **revision** with a new number is created: `rag-api:1`, `rag-api:2` and so on. The old ones remain. This is very useful. If version 8 has a mistake, you tell ECS "use version 7 again", and you have exactly the old state, including the old settings.

### 2. The task: a running copy

If ECS starts something from the description, this is called a **task**. It's the running copy, like the object made from the class.

A task usually contains one container. It can also contain several that belong closely together. For example, your API could run next to a small helper container that sends measurements to a monitoring system. Containers in the same task share the network and can reach each other through `localhost`. They're started and stopped together.

Don't put your API and your document worker into the same task, though. They need to grow independently of each other. Two separate things need two separate task definitions.

### 3. The service: keeps things running

If you start a single task and it crashes, it's gone. For an API, you need something that watches over it. That's the **service**.

You tell the service: "I want three tasks from `rag-api:7`." From then on, it constantly compares what you want with what's there. If one crashes, only two are left, so it starts a new one. You don't have to do anything. Nobody has to get up at night.

The service also connects the tasks to a load balancer, spreads them over several Availability Zones, and organises updates.

Not everything needs a service. An evaluation job should run once and then finish. For this, you start a single task directly. When the program ends, the task ends, and it costs nothing more.

So: **a service for things that should always run, and a single task for things that should finish.**

### 4. The cluster: a name for a group

A **cluster** is where services and tasks belong. With Fargate, it's little more than a name, such as `ai-dev` or `ai-prod`. It has no servers and costs nothing by itself. People use separate clusters to keep development and production apart.

### 5. Choosing the size

With Fargate, you choose the processor and memory for each task from given combinations. One vCPU can be combined with 2 to 8 GB of memory, for example.

How much does your application need? That depends on what it does.

**An API that only calls Bedrock** mostly waits. Half a processor or one is often enough, with 1 or 2 GB of memory.

**A worker that reads PDFs** really calculates. Give it two or four processors and more memory, because a large PDF can take up several hundred megabytes.

Don't guess for long. Start small, look at the actual usage in CloudWatch while real requests are running, and adjust. If the processor is at 5 percent all day, you're paying for something you don't use. If the memory reaches 100 percent, the container is stopped abruptly.

Note that Fargate has no GPUs. If you want to run your own large model, you need EC2 with GPUs, ECS Managed Instances or SageMaker ([sub-topic 30](../topic_07_sagemaker/30_sagemaker_overview.md)).

### 6. Two IAM roles that everyone confuses

This is the most common stumbling block in ECS, and a very popular interview question. A task has **two** roles, for two different moments.

**The task execution role is for starting.** Before your code runs, ECS has to fetch the image from ECR, read secrets from Secrets Manager and create the log stream. ECS itself uses this role for that. Your code never sees it.

**The task role is for your code.** When your Python program calls Bedrock or reads from S3, boto3 uses this role.

You can work out from the error message which one is wrong. If the task doesn't start at all and says it can't fetch the image, it's the execution role. If it runs, but your log shows `AccessDeniedException` for Bedrock, it's the task role.

You don't have to configure anything in your code for this. ECS gives the container short-lived access data, and boto3 finds it automatically. You never store access keys in an image or in an environment variable.

### 7. The network of a task

With Fargate, each task gets its own private IP address in your VPC and its own security group. It behaves like a small separate computer.

In production, tasks are placed in **private subnets**. They can't be reached from the internet. Only the load balancer is public and passes requests on. The security group of the tasks allows incoming traffic only from the load balancer's security group. That way, nobody can go around it.

But the tasks have to reach things themselves: ECR for the image, CloudWatch for logs, Secrets Manager, Bedrock. From a private subnet, this needs either a NAT gateway or VPC endpoints ([sub-topic 6](../topic_02_storage_compute_network/06_amazon_vpc.md)). If both are missing, the task can't fetch its image, and you get an error with a timeout. This is one of the most frequent problems for beginners.

### 8. How the logs get out

A container has no permanent disk that you could look at later. When it's gone, everything in it is gone. So the logs must go out while it's running.

In the task definition, you set the log driver `awslogs`. Then everything that your program prints is sent to CloudWatch Logs. You don't need a log file. Simply write to the standard output with `logging` or `print`.

Create this log group and set a retention period, for example 30 days. By default, logs are kept forever, and you pay for that.

### 9. Secrets and settings

There are two fields in the task definition that look similar. The difference is important.

**`environment`** is for harmless settings: the model ID, the Region, the log level. Everyone who may read the task definition can see them.

**`secrets`** contains only a reference to Secrets Manager. ECS fetches the real value when the task starts and hands it over as an environment variable. In the task definition, you see only the address, never the password.

One detail surprises many people: the value is read **only when the task starts**. If you change the secret, running tasks keep the old value until you restart them.

### 10. How an update happens without interruption

You have three tasks with version 7 and want version 8. ECS does this step by step. It starts new tasks with version 8 next to the old ones. It waits until they're healthy and receive traffic from the load balancer. Only then does it take the old ones away. This is called a **rolling update**. At every moment, enough tasks are running.

What if version 8 crashes when it starts? Without protection, ECS would try again and again. For this, there's the **deployment circuit breaker**. After several failed attempts, it stops and goes back to the last version that worked. Always switch this on, together with the rollback option.

There are also more careful ways, which ECS has built in. With **blue/green**, the complete new version is started next to the old one, you can test it, and then the traffic is switched over. With **canary**, first only a small part of the users gets the new version, for example 5 percent. If everything's fine, the rest follow. This is interesting for AI applications, because a changed prompt doesn't crash. It just gives slightly worse answers, and you see this only with real questions.

```text
start        [ 7 ] [ 7 ] [ 7 ]
step 1       [ 7 ] [ 7 ] [ 7 ]   [ 8 ] [ 8 ] [ 8 ]      new ones start and are checked
step 2       [ 7 ] [ 7 ] [ 7 ]   [ 8 ] [ 8 ] [ 8 ]      healthy: they get requests
step 3                           [ 8 ] [ 8 ] [ 8 ]      the old ones finish their answers and stop

version 8 crashes at the start: the circuit breaker goes back, version 7 was never away
```

**How to read this diagram**

Each pair of square brackets is a container, and the number in it is the version.

1. **Start:** three containers with version 7 are running.
2. **Step 1:** ECS starts new ones with version 8 next to them. For a moment, there are six. The users are still talking to version 7.
3. **Step 2:** the new ones are healthy. The load balancer now sends requests to them too.
4. **Step 3:** the old ones get no new requests. They finish the answers that they've begun, and then they stop.

At no moment are there fewer than three. That's why nobody notices the update.

**The last line** is the bad case. If version 8 crashes at the start, it never becomes healthy and never gets requests. After several attempts, the circuit breaker gives up and goes back. Version 7 was running all the time. The only thing you notice is a message.

**Remember:** for a while, both versions run at the same time. So a new version must be able to cope with data that the old one has written.

### 11. Stopping politely

When ECS stops a task, for example during an update, it first sends a signal called `SIGTERM`. It means: "Please finish." Then it waits, by default 30 seconds. After that, the container is stopped by force.

What does this mean for you? If a user is in the middle of an answer that takes 40 seconds, the answer breaks off after 30. So set `stopTimeout` in the task definition higher. With Fargate, 120 seconds is the maximum. Uvicorn understands the signal: it accepts no new requests and finishes the running ones.

A worker needs something similar. When it receives the signal, it should finish the current document and not fetch a new message from the queue. If it can't finish in time, that's no disaster: the message becomes visible again in SQS, and another worker takes it ([sub-topic 13](../topic_03_serverless_applications/13_messaging_events.md)).

```mermaid
sequenceDiagram
    participant E as ECS
    participant C as container
    E->>C: SIGTERM
    C->>C: takes no new work, finishes the running answers
    C-->>E: ended
    Note over E,C: After 30 seconds (can be changed), SIGKILL cuts everything off
```

**How to read this diagram**

Time runs from top to bottom.

1. ECS wants to stop the container, for example during an update. It sends the signal **SIGTERM**. That means: "Please finish."
2. The container accepts no new work and finishes the running answers.
3. When it's finished, it ends by itself. That's the good case.

The note at the bottom is the bad case. If the container is still working after 30 seconds, ECS sends **SIGKILL**. This ends it immediately, in the middle of a sentence.

So compare two numbers: how long is your longest answer, and how long does ECS wait? If an answer can take 60 seconds, set `stopTimeout` to 90, for example. With Fargate, 120 is the maximum. A worker that processes a document should do the same: finish the current one and not fetch a new one.

### 12. Fargate Spot: cheaper, but it can be taken away

AWS sells unused capacity at a clear discount. This is called **Fargate Spot**. The catch is that AWS can take it back at any time, with two minutes' warning.

For your chat API, that's unpleasant. For workers that process documents from a queue, it's ideal. If one is interrupted, another continues later. A frequent mixture is to run the API on normal Fargate and the workers and nightly evaluations on Spot.

### 13. Express Mode: everything with one command

You've seen that a real setup consists of many parts: a task definition, a service, a load balancer, a certificate, security groups and scaling. For a first deployment, that's a lot.

**ECS Express Mode** shortens this. You provide an image and two roles. AWS creates all the rest with sensible defaults and gives you an HTTPS address. It uses Fargate, begins with one task of 1 vCPU and 2 GB, and scales automatically. There's no extra charge for Express Mode itself. You pay for the parts it creates.

It's the successor for people who earlier would have used **App Runner**. App Runner hasn't accepted new customers since 30 April 2026. You'll still find it in many tutorials, but don't start with it.

The nice thing is that the parts are normal AWS resources in your account. If your project grows, you can adjust them individually.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: From the description to running containers

```mermaid
flowchart TB
    TD["Task definition rag-api:7<br/>image, size, roles, logs"] --> SV["Service<br/>'I want 3 of these'"]
    subgraph C["Cluster ai-prod"]
        SV --> T1["Task<br/>zone A"]
        SV --> T2["Task<br/>zone B"]
        SV --> T3["Task<br/>zone C"]
    end
    ALB["Load balancer"] --> T1
    ALB --> T2
    ALB --> T3
```

**How to read this diagram**

Start at the top and go down.

1. **Task definition:** the description. Which image, how much memory, which roles, where the logs go. The `:7` is the version of the description.
2. **Service:** it says, "I want 3 of these." It constantly compares how many should be running with how many are really running.
3. **Tasks:** the three running copies. The service spreads them over three zones.
4. **Load balancer:** it distributes the users' requests to the three.

The relationship is like that between a class and its objects in Python: the task definition is written once, and the tasks are created from it.

**Try it in your head:** the task in zone B disappears. The service counts two, wants three, and starts a new one. Until then, the load balancer sends the traffic to the two others. You don't have to do anything.

Official reference: [Architect for AWS Fargate for Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html)

### Diagram 2: Which role is used when?

```mermaid
sequenceDiagram
    participant ECS
    participant X as ECR, Secrets Manager
    participant T as Your container
    participant B as Bedrock, S3
    Note over ECS,X: Task execution role
    ECS->>X: Fetch the image and the secrets
    X-->>ECS: Here they are
    ECS->>T: Start the container
    Note over T,B: Task role
    T->>B: converse(...)
    B-->>T: Answer
```

**How to read this diagram**

Time runs from top to bottom. The two notes, "Task execution role" and "Task role", divide the picture into two parts.

**The upper part, before your code exists:** ECS itself fetches the image from ECR and the secrets from Secrets Manager. For this, it uses the **task execution role**. Then it starts the container.

**The lower part, your code is running:** your program calls Bedrock or S3. For this, it uses the **task role**.

The line "Start the container" is the border. If you remember this border, you'll find permission errors in ECS in a minute:

- The container doesn't start, "can't pull image" or "can't fetch secret": look at the **execution role**.
- The container runs, but a call ends with `AccessDenied`: look at the **task role**.

Official reference: [Amazon ECS task IAM role](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-iam-roles.html)

---

## PART D: AI Engineering Use Case

### The business problem

A company that sells accounting software wants an assistant inside its product. Customers ask questions such as "How do I correct an invoice that I've already sent?" The answer should appear word by word. Customers can also upload documents, which are then searchable. During office hours, up to 300 people use it at the same time. At month-end, it's three times as many. New versions come several times a week, and nobody should notice them.

### The design

```mermaid
flowchart LR
    U["Customer"] --> ALB["Load balancer"]
    subgraph P["Private subnets"]
        ALB --> API["Service: chat API<br/>3 to 12 tasks"]
        W["Service: document worker<br/>0 to 20 tasks, Spot"]
    end
    U -->|"upload"| S3["S3"] --> Q["Queue"] --> W
    API --> BR["Bedrock"]
    W --> BR
    API --> DB[("Aurora with pgvector")]
    W --> DB
```

**How to read this diagram**

There are two services in the private subnets, and each has its own way.

**The chat (top):** the customer reaches the chat API through the load balancer. 3 to 12 tasks run there. At least 3, because somebody can ask at any time.

**The documents (bottom):** the customer uploads a file to S3. A message goes into the queue, and the document worker takes it. 0 to 20 tasks run there. If there's nothing to do, there are none, and it costs nothing. It uses Spot, because nobody is waiting, and an interrupted document is simply processed again.

Both use Bedrock and write to or read from the same Aurora database.

**Why two services instead of one?** If somebody uploads 1,000 documents, only the worker grows. The chat doesn't get slower. In one common service, a customer's question would be waiting behind 1,000 PDFs.

### Building it, decision by decision

**First: Lambda or ECS for the API?** The answers stream for up to 40 seconds, and hundreds of connections are open at the same time. In a container, one process handles many of them together, and a pool of database connections stays open. The API is used all day. So the team chooses ECS with Fargate.

**Second: one service or two?** The API and the worker use almost the same Python code, so at first they were in one container. The first large upload made the chat slow for everyone, because reading PDFs used the whole processor. So now there are two services from **the same image**, with different start commands. The API starts `uvicorn`, and the worker starts `python -m app.worker`. Each scales for itself.

**Third: how many tasks at least?** One would be enough at night. But if this one crashes or its zone fails, the assistant is gone. So there are at least three, one in each zone. The team accepts the cost, because the assistant is part of a product that customers pay for. The worker, on the other hand, may go down to zero when the queue is empty.

**Fourth: which size?** The team starts with 1 vCPU and 2 GB for the API and sends 100 simultaneous test questions to it. The processor stays at 30 percent and the memory at 900 MB. That fits. The worker gets 2 vCPU and 8 GB after a 400-page PDF had crashed it with 2 GB.

**Fifth: permissions.** The API's task role may call one model, read one table and read secrets. The worker's role may read from the upload bucket and create embeddings. Neither may do what the other one does. If someone finds a gap in the API, they still can't get at the bucket.

**Sixth: updates.** The team turns on the circuit breaker with rollback. Changes to the prompt are treated like code: first the test questions run in the pipeline, then the new version goes to 10 percent of the traffic for 15 minutes.

### One update from beginning to end

A developer improves the prompt and merges the change. The pipeline builds the image `rag-api:9f31c2a`, runs 200 test questions and pushes it to ECR. Then it registers a new task definition with this image and tells the service to use it. ECS starts new tasks. They take 25 seconds to become healthy. The load balancer sends them traffic. The old tasks get the stop signal and still have up to 120 seconds to finish the answers in progress. After six minutes, everything is on the new version. No customer has noticed anything.

### What can go wrong

**The new version doesn't start,** because someone forgot an environment variable. The new tasks crash. The old ones keep running, since ECS removes them only when new ones are healthy. After some attempts, the circuit breaker gives up and goes back. The team gets a message, and the customers notice nothing.

**The database rejects connections.** At month-end, there are 12 API tasks and 20 workers, each with a pool of 20 connections. That's 640, more than the database allows. The team reduces the pools and puts RDS Proxy in between ([23: Aurora and pgvector](../topic_05_vector_databases_and_rag/23_aurora_pgvector.md)). This is a typical mistake: scaling one part moves the problem to the next.

**Bedrock limits the requests.** More tasks don't help here. They make it worse, because even more requests arrive. The API needs waiting times between attempts, a limit per customer, and perhaps a higher quota ([15: Bedrock](../topic_04_bedrock/15_bedrock_architecture.md)).

---

## PART E: Integration with AI Engineering Technologies

### The task definition for the RAG API

```json
{
  "family": "rag-api",
  "requiresCompatibilities": ["FARGATE"],
  "networkMode": "awsvpc",
  "cpu": "1024",
  "memory": "2048",
  "runtimePlatform": {"cpuArchitecture": "X86_64", "operatingSystemFamily": "LINUX"},
  "executionRoleArn": "arn:aws:iam::<account-id>:role/rag-api-execution",
  "taskRoleArn": "arn:aws:iam::<account-id>:role/rag-api-task",
  "containerDefinitions": [
    {
      "name": "api",
      "image": "<account-id>.dkr.ecr.ap-south-1.amazonaws.com/rag-api:9f31c2a",
      "essential": true,
      "portMappings": [{"containerPort": 8080, "protocol": "tcp"}],
      "environment": [
        {"name": "MODEL_ID", "value": "in.anthropic.claude-haiku-5-5"},
        {"name": "AWS_REGION", "value": "ap-south-1"}
      ],
      "secrets": [
        {"name": "DATABASE_URL", "valueFrom": "arn:aws:secretsmanager:ap-south-1:<account-id>:secret:rag/database-url"}
      ],
      "stopTimeout": 120,
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/rag-api",
          "awslogs-region": "ap-south-1",
          "awslogs-stream-prefix": "api"
        }
      }
    }
  ]
}
```

Go through it with [Part B](#part-b-important-concepts-explained-one-at-a-time) open next to it. `cpu` is given in units, and 1024 units are one vCPU. `essential` means: if this container ends, the whole task ends, and the service starts a new one.

### FastAPI: streaming from a container

```python
import json
import os

import boto3
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

app = FastAPI()
# No access keys here. On ECS, boto3 finds the task role by itself.
bedrock = boto3.client("bedrock-runtime", region_name=os.environ.get("AWS_REGION", "ap-south-1"))


class Question(BaseModel):
    text: str


@app.post("/ask")
def ask(question: Question):
    def events():
        response = bedrock.converse_stream(
            modelId=os.environ["MODEL_ID"],
            messages=[{"role": "user", "content": [{"text": question.text}]}],
            inferenceConfig={"maxTokens": 600},
        )
        for event in response["stream"]:
            text = event.get("contentBlockDelta", {}).get("delta", {}).get("text")
            if text:
                yield f"data: {json.dumps({'text': text})}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(events(), media_type="text/event-stream")
```

This is a normal `def` function on purpose, because boto3 blocks while it waits. FastAPI runs such functions in a pool of threads, so other requests aren't held up. The pool has a limited size, 40 threads by default. If you expect hundreds of simultaneous streams per task, you either increase it or use an asynchronous client. If you write `async def` and then call boto3 in it, one waiting request blocks all the others. This is a real and frequent mistake.

### A worker that stops politely

```python
import signal

import boto3

QUEUE_URL = "https://sqs.ap-south-1.amazonaws.com/<account-id>/documents"
running = True


def stop(signum, frame):
    global running
    running = False          # finish the current document, then leave the loop


signal.signal(signal.SIGTERM, stop)
sqs = boto3.client("sqs", region_name="ap-south-1")

while running:
    reply = sqs.receive_message(QueueUrl=QUEUE_URL, MaxNumberOfMessages=1, WaitTimeSeconds=20)
    for message in reply.get("Messages", []):
        process_document(message["Body"])        # your code: read, divide, embed, store
        sqs.delete_message(QueueUrl=QUEUE_URL, ReceiptHandle=message["ReceiptHandle"])
```

The message is deleted only **after** the work. If the container dies in the middle, the message appears again, and someone else does it. That's why `process_document` must give the same result if it runs twice.

### Starting an evaluation job from Python

```python
import boto3

ecs = boto3.client("ecs", region_name="ap-south-1")

response = ecs.run_task(
    cluster="ai-dev",
    taskDefinition="rag-eval",
    launchType="FARGATE",
    networkConfiguration={"awsvpcConfiguration": {
        "subnets": ["subnet-aaa", "subnet-bbb"],
        "securityGroups": ["sg-eval"],
        "assignPublicIp": "DISABLED",
    }},
    overrides={"containerOverrides": [{
        "name": "eval",
        "environment": [{"name": "PROMPT_VERSION", "value": "v14"}],
    }]},
)
if response["failures"]:
    raise RuntimeError(response["failures"])
print(response["tasks"][0]["taskArn"])
```

With `overrides`, you change settings for this one run. That way, you can test five prompt versions at the same time with the same image. Always check `failures`: `run_task` doesn't raise an exception if a task couldn't be placed.

### LangChain, LangGraph and agents

Nothing changes in your LangChain or LangGraph code. It runs in the container as on your laptop. Only one rule is new: **don't keep anything important in the container.** The next question from the same user may reach a different task, and each task can disappear at any time. So the conversation belongs in DynamoDB, and the state of a LangGraph agent in a checkpointer with PostgreSQL or DynamoDB ([sub-topic 12](../topic_03_serverless_applications/12_dynamodb.md)).

If your main goal is to run agents, also look at Bedrock AgentCore Runtime ([sub-topic 19](../topic_04_bedrock/19_bedrock_agents.md)). It's built for agent sessions and separates users from each other. ECS is the general solution for all kinds of containers.

---

## PART F: Practical Implementation

> **This costs money per hour.** A load balancer and a running Fargate task are charged for as long as they exist, even if nobody uses them. Set up a budget alarm in AWS Budgets first, do the lab in one sitting, and carry out the cleanup step on the same day.

### Step 1: Prerequisites

You need the image from [26: Docker and ECR](26_docker_ecr.md) in ECR, the AWS CLI with your profile `learn` ([0: Set up your AWS account](../topic_01_foundations_and_iam/00_set_up_aws.md)), and access to a Bedrock model.

### Step 2: Create the execution role

Save this as `ecs-trust.json`. It says that ECS tasks may use the role:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": {"Service": "ecs-tasks.amazonaws.com"},
    "Action": "sts:AssumeRole"
  }]
}
```

```shell
aws iam create-role --role-name rag-api-execution --assume-role-policy-document file://ecs-trust.json --profile learn
aws iam attach-role-policy --role-name rag-api-execution --policy-arn arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy --profile learn
```

If your task reads secrets, this role additionally needs `secretsmanager:GetSecretValue` for exactly these secrets. The managed policy doesn't include it.

### Step 3: Create the task role

The same trust document, but different permissions. Save this as `task-permissions.json`:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
    "Resource": [
      "arn:aws:bedrock:ap-south-1:<account-id>:inference-profile/in.anthropic.claude-haiku-5-5",
      "arn:aws:bedrock:*::foundation-model/anthropic.claude-haiku-5-5"
    ]
  }]
}
```

```shell
aws iam create-role --role-name rag-api-task --assume-role-policy-document file://ecs-trust.json --profile learn
aws iam put-role-policy --role-name rag-api-task --policy-name bedrock-access --policy-document file://task-permissions.json --profile learn
```

There are two lines under `Resource`, because the model ID with the prefix `in.` is an inference profile. The role needs the profile **and** the model in all the Regions behind it. The star stands for these Regions ([15: Bedrock](../topic_04_bedrock/15_bedrock_architecture.md)).

### Step 4: Create the infrastructure role for Express Mode

Express Mode builds a load balancer and other things for you. For that, it needs its own role. Create it with the trusted service `ecs.amazonaws.com` (not `ecs-tasks`), the name `ecsInfrastructureRoleForExpressServices` and the managed policy `AmazonECSInfrastructureRoleforExpressGatewayServices`. In the console, Express Mode can create this role for you, which is the easiest way.

### Step 5: Deploy with Express Mode

Save this as `container.json`:

```json
{
  "image": "<account-id>.dkr.ecr.ap-south-1.amazonaws.com/rag-api:<tag>",
  "containerPort": 8080,
  "environment": [{"name": "MODEL_ID", "value": "in.anthropic.claude-haiku-5-5"}]
}
```

```shell
aws ecs create-express-gateway-service --service-name rag-api --primary-container file://container.json --execution-role-arn arn:aws:iam::YOUR_ACCOUNT_ID:role/rag-api-execution --infrastructure-role-arn arn:aws:iam::YOUR_ACCOUNT_ID:role/ecsInfrastructureRoleForExpressServices --task-role-arn arn:aws:iam::YOUR_ACCOUNT_ID:role/rag-api-task --health-check-path /health --profile learn
```

The command is long, but it only repeats what you've just created: the description of the container, the three roles and the path for the health check.

Two values are often forgotten. The default port is 80, but your application listens on 8080. And the health check uses a default path that your application doesn't have, so set it to `/health`. If either is wrong, the service never becomes healthy.

After a few minutes, you'll find the HTTPS address in the answer or in the console. Open it with `/health` at the end.

**Remember that the address is public.** Anyone who knows it can ask questions, and you pay for the model. Delete the service after trying it out, or protect it with a login ([40: Login, permissions and CI/CD](../topic_09_production_architecture/40_auth_cicd_aws.md)).

### Step 6: Look at what was created

Open the ECS console and look for the cluster `default`, the service, the task definition and the running task. Then open EC2, Load Balancers. Everything from [Part B](#part-b-important-concepts-explained-one-at-a-time) is there. This is the best exercise in this topic: find each of the parts and say aloud what it's for.

### Step 7: Read the logs

```shell
aws logs describe-log-groups --log-group-name-prefix /aws/ecs/ --query "logGroups[].logGroupName" --profile learn
aws logs tail YOUR_LOG_GROUP --follow --profile learn
```

Send a question and watch the lines appear.

### Step 8: See the service repair itself

In the console, stop the running task by hand. Watch the list. After a short time, a new one appears without your doing anything. You've just seen the main purpose of a service.

### Step 9: Checking with boto3

```python
import boto3

session = boto3.Session(profile_name="learn", region_name="ap-south-1")
ecs = session.client("ecs")

service = ecs.describe_services(cluster="default", services=["rag-api"])["services"][0]
print("wanted:", service["desiredCount"], "running:", service["runningCount"])
for event in service["events"][:5]:
    print(event["createdAt"], event["message"])
```

The `events` are the diary of the service. If something doesn't work, look here first.

### Step 10: Errors you will see and what they mean

| Error | What it means | What to do |
|---|---|---|
| `CannotPullContainerError` with a timeout | The task can't reach ECR | NAT gateway or VPC endpoints are missing, or the security group blocks port 443 outwards |
| `CannotPullContainerError` with "not found" | Image or tag doesn't exist | Check the name, tag and Region |
| `exec format error` in the log | Wrong processor type | Build with `--platform linux/amd64`, or set the architecture in the task definition |
| `ResourceInitializationError: unable to pull secrets` | The secret couldn't be read | The execution role lacks the permission, or there's no network path |
| `AccessDeniedException` for Bedrock in the log | Your code isn't allowed to do this | Extend the **task role** |
| Tasks start and are stopped again and again | The health check fails | Compare the port and path, and look at the log |
| Exit code 137 | Too little memory, or stopped by force | Increase the memory, or check the stop time |

### Step 11: Cost

You pay for the vCPU and memory of each task per second, with a minimum of one minute. As a rough order of magnitude, one task with 1 vCPU and 2 GB that runs all month costs around 35 to 45 US dollars, and a load balancer costs from about 17 US dollars. Look up current prices for your Region in the AWS Pricing Calculator. In addition, there are logs and, for private subnets, the NAT gateway. The model is charged separately and is often the largest item.

### Step 12: Cleanup

The first command shows you the ARN of the service. Copy it into the second one:

```shell
aws ecs describe-services --cluster default --services rag-api --query "services[0].serviceArn" --output text --profile learn
aws ecs delete-express-gateway-service --service-arn YOUR_SERVICE_ARN --profile learn
```

Then check in the EC2 console that the load balancer is really gone. Delete the log group and the roles if you don't need them any more.

### Development versus production

| In development | In production |
|---|---|
| Express Mode with the default values | Your own configuration as code ([41: Infrastructure as code and DR](../topic_09_production_architecture/41_iac_ha_dr.md)) |
| One task | At least two, better three, in different zones |
| Public address, for a short time | Login, firewall and private subnets |
| Spot for everything | Spot only for work that can be interrupted |
| Update by hand | Pipeline with tests, circuit breaker and rollback |

---

## PART G: Interview Preparation

**Question 1: What's the difference between a task definition, a task and a service in ECS?**

**Answer:**
The task definition is the description: which image, how much processor and memory, which roles and settings. It has revisions, so I can go back to an earlier one. A task is a running copy of it. A service makes sure that a certain number of tasks always runs. It replaces crashed ones, connects them to the load balancer and carries out updates. For something that should finish, such as an evaluation job, I start a single task without a service.

**Why:**
These are the basic terms. If you mix them up, everything after that becomes difficult.

**Real-world example:**
A chat API runs as a service with three tasks. The nightly evaluation uses the same image but is started as a single task at 2 AM and ends after 20 minutes.

**Possible follow-up question:**
What happens if a task in the service crashes?

**Follow-up answer:**
The service sees that fewer tasks are running than desired and starts a new one. The load balancer stops sending requests to the old one. If it keeps crashing, I look at the reason for the stop and at the logs.

---

**Question 2: Explain the difference between the task execution role and the task role.**

**Answer:**
ECS uses the execution role before my code runs: to fetch the image from ECR, read secrets and write logs. My application uses the task role when it calls other services, for example Bedrock or S3. If the task doesn't start, I look at the execution role. If it runs but my code gets an access error, I look at the task role.

**Why:**
This is the most frequent permission problem with ECS, and the answer shows whether you've really worked with it.

**Real-world example:**
Someone gives the execution role access to Bedrock and wonders why the application still gets `AccessDeniedException`. The permission was correct but on the wrong role.

**Possible follow-up question:**
How does boto3 in the container get the access data?

**Follow-up answer:**
ECS provides a local address inside the task from which short-lived credentials can be fetched. boto3 finds it through an environment variable and renews the credentials automatically. So there are no access keys in the code or the image.

---

**Question 3: When would you choose ECS with Fargate for an LLM application, and when Lambda?**

**Answer:**
I choose Fargate when the API is used steadily, streams answers and should serve many waiting connections per process. I also choose it for large libraries or long-lived database connections. I choose Lambda for short jobs that are triggered by events, such as a new file in S3, and when there's little or very irregular traffic, because then I pay nothing when nothing happens. In many systems, I use both.

**Why:**
There's no answer that's always right. The interviewer wants to see that you decide based on traffic, duration and cost.

**Real-world example:**
A chat API with 300 simultaneous users runs on Fargate. The function that puts a message in the queue after each upload is a Lambda function.

**Possible follow-up question:**
And if you want to run your own model with a GPU?

**Follow-up answer:**
Then neither fits, because Lambda and Fargate don't have GPUs. I'd look at SageMaker endpoints first, and otherwise at ECS with GPU instances or EKS.

---

**Question 4: How do you deploy a new version without interrupting users, especially with streamed answers?**

**Answer:**
I use a rolling update with at least two tasks. ECS starts new tasks, waits for successful health checks, and only then removes old ones. I switch on the circuit breaker with rollback, so a broken version is taken back automatically. For streams, I set the stop timeout and the deregistration delay of the load balancer longer than the longest answer, so running answers can finish. For changes to prompts, I'd also use a canary, because such errors don't show up as crashes.

**Why:**
The question tests whether you know the difference between "it's deployed" and "nobody noticed".

**Real-world example:**
A team had broken answers with every deployment. The stop timeout was at the default of 30 seconds, but long answers took 50. With 120 seconds, the problem was gone.

**Possible follow-up question:**
How long can the stop timeout be with Fargate?

**Follow-up answer:**
120 seconds at most. If work takes longer, I don't do it in the API. I put it in a queue, so it can be repeated after an interruption.

---

**Question 5: Your ECS service keeps starting and stopping tasks. How do you find the cause?**

**Answer:**
First, I read the events of the service and the reason why the last task stopped. If the image couldn't be fetched, it's about the network, the tag or the execution role. If the container started and ended by itself, I read its log, because usually a setting is missing or an import fails. If the container runs but is stopped by the load balancer, the health check is the problem: wrong port, wrong path, or the application needs longer to start than the check allows. Exit code 137 points to too little memory.

**Why:**
It shows a systematic approach instead of guessing.

**Real-world example:**
An application loads a 600 MB model at startup and needs 70 seconds. The health check gives up after 60. A longer grace period in the service solves it.

**Possible follow-up question:**
How can you look into a running container?

**Follow-up answer:**
With ECS Exec, I can open a shell in the running container without SSH or open ports. In production, access should be limited and recorded.

---

## PART H: Production Notes and Troubleshooting

### What to do in real projects

- Run at least two tasks in different zones for everything that users depend on.
- Switch on the deployment circuit breaker with rollback. Without it, a broken version can keep trying for hours.
- Use one task role per service, with only the permissions it needs.
- Set a retention period for every log group.
- Set a **health check grace period** if your application needs long to start. During this time, failed checks are ignored.
- Use the exact image version based on the commit in the task definition.
- Leave the file system read-only if possible, and don't run as root.

### Looking into a running container

Sometimes, the logs aren't enough. With **ECS Exec**, you open a shell in the running container:

```shell
aws ecs execute-command --cluster ai-dev --task YOUR_TASK_ID --container api --interactive --command "/bin/sh" --profile learn
```

For this, it must be switched on for the service, the task role needs some permissions for Systems Manager, and the Session Manager plugin must be installed on your laptop. Then you can check whether an environment variable is set or whether an address can be reached. Don't repair anything there. The change is gone with the next task. Fix it in the image or in the task definition.

### Finding out why a task doesn't start

1. Open the stopped task and read the **stopped reason**. It's often already the answer.
2. Did the image arrive? If not, check the network, name and execution role.
3. Did the container start? Read its log, from the top.
4. Does it run for a while and then get stopped? It's the health check.
5. Start the same image with the same settings on your laptop. If it fails there as well, it isn't about AWS.

### When something doesn't work

| What you notice | What to check |
|---|---|
| A new version was deployed, but the old one still answers | Does the service really use the new revision? Has the circuit breaker gone back? |
| Answers break off during updates | Stop timeout and deregistration delay |
| A changed secret has no effect | Tasks read it only when they start. Force a new deployment |
| The API is slow, but the processor is almost idle | Too few threads, `async def` with boto3, or waiting for the model or database |
| High costs for data transfer | Large images and Bedrock traffic going through the NAT gateway. Use VPC endpoints |
| Users lose their conversation | The state is stored in the memory of a task |
| No logs at all | Log group missing, or no permission in the execution role |

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. ECS decides what should run. Fargate provides the computing power, without servers that you have to look after.
2. The task definition is the description, the task is the running copy, and the service makes sure that enough of them are always there.
3. The execution role is for starting, and the task role is for your code.
4. Tasks can disappear at any time. That's why conversations and files don't belong in the container.
5. In an update, new tasks are started first and old ones removed later. The circuit breaker goes back if the new version doesn't work.
6. Long streams need a longer stop time.
7. Express Mode builds a complete, reachable service from an image and two roles.

**What a real AI Engineer takes away:** for most LLM applications, ECS with Fargate is a good middle way. You get containers that run permanently and stream well, without looking after servers or learning Kubernetes. Begin with it, and change only if you have a clear reason.

---

### References

- [Architect for AWS Fargate for Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html)
- [Amazon ECS Express Mode](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/express-service-overview.html)
- [Amazon ECS task IAM role](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-iam-roles.html)
- [How the deployment circuit breaker detects failures](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-circuit-breaker.html)
- [Monitor Amazon ECS containers with ECS Exec](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs-exec.html)

---

**Practise:** [the exercises for Topic 6](exercises/tasks.md) cover all the sub-topics of Containers on AWS.

**Previous:** [26: Docker and Amazon ECR](26_docker_ecr.md) · **Next:** [28: Amazon EKS](28_eks.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_06_containers_on_aws/27_ecs_fargate.md)*
