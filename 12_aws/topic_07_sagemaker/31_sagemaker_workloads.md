# 31: Training Jobs, Processing Jobs, Model Deployment and Inference

**[Topic 7: Amazon SageMaker AI](../README.md#topic-7-amazon-sagemaker-ai)** · **Sub-topic 31 of 42** · [All topics](../README.md) · [Exercises for Topic 7](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [30: Amazon SageMaker AI and SageMaker Studio](30_sagemaker_overview.md) · **Next:** [32: Model Monitoring and SageMaker Pipelines](32_sagemaker_operations.md)

---

## PART A: Topic Overview

### From the notebook into the real world

In [30: SageMaker AI](30_sagemaker_overview.md), you trained a small classifier in a notebook. It recognises whether a message is about a delivery, a refund or an invoice. That's nice, but nobody else can use it. If you close the notebook, it's gone.

In this topic, you bring it into the real world, in three steps:

1. A **processing job** prepares the data.
2. A **training job** trains the model and stores it.
3. An **endpoint** makes it available to your application.

You'll see that all three follow the same principle. You say which container, which data and which machine. SageMaker AI does the rest.

### The word "inference"

You'll come across this word everywhere, so let's clarify it right away. **Training** means that a model learns from examples. **Inference** means that the finished model is used, that is, it gets a new input and gives an answer. Each call to Bedrock is inference.

The two have completely different requirements. Training happens rarely, takes a long time and needs a lot of computing power at once. Inference happens constantly, has to be quick and must always be reachable. That's why there are separate tools for them.

### The most important decision in this topic

There are **four ways** of making a model available. If you choose the wrong one, you pay too much or your users wait too long. In an interview, you'll very probably be asked about it. Here they are in short:

- **Real-time:** a machine is always running and answers immediately.
- **Serverless:** a machine starts only when a request comes, and it disappears again.
- **Asynchronous:** requests go into a queue, and the result is later in S3.
- **Batch transform:** a job processes a large amount of data at once and then ends.

[Part B](#part-b-important-concepts-explained-one-at-a-time) explains how you find the right one with three questions.

### Why this matters to you as an AI Engineer

Even if you never train a model, you'll need the second half of this topic. An open reranker, an embedding model for a special language, a small model that recognises personal data: all of these can be downloaded, but they have to run somewhere. After this topic, you'll be able to turn a downloaded model into an address that your application calls.

---

## PART B: Important Concepts, Explained One at a Time

### 1. The processing job: any script on a rented machine

You have 5 million old messages in S3 and want to clean them. Your laptop would need all night for this. With a **processing job**, you say: "Take a machine with 16 processors, run my script `prepare.py` on it, and switch it off afterwards."

What happens in detail?

1. SageMaker AI starts the machine and loads your container.
2. It copies the input data from S3 into a folder in the container.
3. It runs your script. The script simply reads files from one folder and writes files into another.
4. It copies the result folder to S3.
5. It switches off the machine.

The beautiful thing is that your script doesn't need to know anything about AWS. It reads from `/opt/ml/processing/raw` and writes to `/opt/ml/processing/train`. You can test it on your laptop with ordinary folders.

Typical tasks for an AI Engineer are creating embeddings for a million documents, dividing documents for RAG or evaluating 1,000 test questions.

### 2. The training job: learning on a rented machine

A training job works almost the same way. The differences are in the details, and they're made for training:

The data comes in **channels**, for example one named `train`. In the container, it's then under `/opt/ml/input/data/train`.

Your script must store the finished model in the folder **`/opt/ml/model`**. This is the most important rule. Everything in this folder is packed at the end as `model.tar.gz` and uploaded to S3. If your script stores the model somewhere else, it's lost, and you've trained for nothing.

Settings, such as the number of training rounds, are passed on from outside. That way, you can start the same script with different values.

### 3. Your script, your container or a ready-made algorithm?

There are three ways of training, and they differ in how much you bring yourself:

**Ready-made algorithm.** AWS provides finished procedures, for example XGBoost for tables. You supply only the data and the settings.

**Your script in a prepared container.** You write `train.py`, and AWS provides a container with PyTorch or scikit-learn. This is the most common way. When you change the script, no new image has to be built.

**Your own container.** You control everything. That's the way if you need special packages or if training and use should have exactly the same versions.

### 4. Which machine?

Machine types begin with `ml.`, for example `ml.m5.xlarge`. The letter after it tells you what it's good for:

- **m** and **t**: normal machines for ordinary work.
- **c**: many processors for heavy calculations.
- **r**: a lot of memory.
- **g** and **p**: with NVIDIA GPUs. **g** is suitable for smaller models and for inference, and **p** for large training.
- **trn** and **inf**: with AWS's own chips, Trainium and Inferentia. They're often cheaper, but the model has to be prepared for them.

For classic models with tables or short texts, no GPU is needed. Always start small. If the training is finished after 10 minutes, a larger machine is a waste.

### 5. Spot: training for a fraction of the price

Training can wait. That makes it ideal for **Spot machines**, that is, unused capacity at a large discount. According to AWS, up to 90 percent can be saved.

The machine can be taken away at any time. SageMaker AI then waits for a new one and starts your job again. So that it doesn't begin from the start, your script regularly stores an intermediate state in the folder `/opt/ml/checkpoints`. This is called a **checkpoint**. SageMaker AI copies this folder to S3 and brings it back when restarting. When it starts, your script must check whether there's an intermediate state and continue from there.

For training of 20 minutes, you can leave this out. For training of 20 hours, it's indispensable, even without Spot.

```mermaid
flowchart LR
    A["training"] -->|"every 10 minutes"| S[("checkpoint in S3")]
    A --> X["machine is taken away"]
    X --> N["new machine"]
    S -->|"continue there"| N
```

**How to read this diagram**

Your training runs on a cheap Spot machine. AWS may take it away at any time.

1. While it's training, your script writes a **checkpoint** to S3 every 10 minutes. That's the state of the model at this moment.
2. AWS needs the machine and takes it away.
3. SageMaker AI waits for a new one and starts your job again.
4. The script looks into the checkpoint folder first, finds the last state, and continues there.

So you've lost at most 10 minutes. Without checkpoints, a training of 20 hours that's interrupted after 19 would begin again from the start.

**Two things you have to do yourself:** write the checkpoint into `/opt/ml/checkpoints`, and look at the start whether there's one there. SageMaker only copies the folder. The second one is often forgotten.

### 6. Finding good settings automatically

A training has settings that you choose beforehand, for example how quickly the model learns. They're called **hyperparameters**. Which values are best? Nobody knows this in advance.

With **automatic model tuning**, you give a range and a goal: "Learning rate between 0.0001 and 0.1, and please find the best F1 value." SageMaker AI starts several training jobs, learns from the results and tries out promising values. Set an upper limit for the number of jobs. Each one costs money.

### 7. What a model needs in order to be used

In SageMaker AI, "a model" isn't just a file. It consists of three things: the **model file** in S3, the **container** that can work with it, and the **role** with which it runs.

The container must follow simple rules so that SageMaker AI can use it. It starts a web server on **port 8080** and answers two addresses:

- `GET /ping`: "Are you ready?" A 200 means yes.
- `POST /invocations`: Here comes the actual request.

SageMaker AI unpacks the model file beforehand into the folder `/opt/ml/model`. That's all. You can write such a server with FastAPI in 30 lines, and you'll do so in [Part E](#part-e-integration-with-ai-engineering-technologies).

### 8. Way 1: the real-time endpoint

One or more machines run permanently, with the model already loaded in memory. An answer comes within milliseconds.

It allows requests of up to 25 MB and up to 60 seconds of processing time. If the model sends its answer in pieces, up to 8 minutes are possible.

You pay for each hour in which the machines are running, day and night. This is worthwhile if there's constant traffic and users are waiting. It can grow with the load, as you know from [29: Load balancing and scaling](../topic_06_containers_on_aws/29_load_balancing_scaling.md).

### 9. Way 2: the serverless endpoint

No machine is running at first. When a request comes, one is started, it answers and disappears after a while. You pay only for the calculating time.

The first request after a break takes longer, often several seconds or even more, because the container has to start and the model has to be loaded. You know this **cold start** from Lambda.

There are two important limits: **no GPUs**, and at most 6 GB of memory. So it's good for small models and irregular traffic, but not for language models. Requests may be up to 4 MB in size and take up to 60 seconds.

For the lab in this topic, it's ideal, because it costs almost nothing.

### 10. Way 3: the asynchronous endpoint

The request goes into a queue. You immediately get the answer "accepted", and the result is stored in S3 later. If you wish, you get a message through SNS when it's ready.

It allows up to 1 GB per request and up to one hour of processing time, and GPUs are possible too. And it can go down to **zero machines** if the queue is empty.

This is suitable for large things for which nobody is sitting in front of the screen: transcribing an hour of audio, analysing a 300-page contract or evaluating a video.

### 11. Way 4: batch transform

Here, there's no endpoint at all. You give a folder in S3 with a million records. SageMaker AI starts machines, runs everything through the model, writes the results to S3 and switches off.

It's the right thing if all the data is already there: "Calculate the risk of cancellation for all customers every night." You pay only for the running time.

### 12. How to choose: three questions

Ask these questions in this order:

**1. Is all the data already there?** Yes: **batch transform**.

**2. If not: is somebody waiting for the answer?** No, or it takes longer than a minute: **asynchronous**.

**3. If yes: is there constant traffic, or do you need a GPU?** Yes: **real-time**. If there's little traffic and the model is small: **serverless**.

| | Real-time | Serverless | Asynchronous | Batch transform |
|---|---|---|---|---|
| Largest request | 25 MB | 4 MB | 1 GB | Datasets of many GB |
| Longest processing | 60 s, 8 min in pieces | 60 s | 1 hour | Days |
| GPU | Yes | No | Yes | Yes |
| Costs without traffic | Yes | No | No, if it goes down to 0 | No |
| Waiting at the first request | None | Cold start | Minutes, if at 0 | Not relevant |

Limits change over the years. Check them in the documentation before you plan with them.

### 13. Several models on one endpoint

You've trained a separate small model for each of your 200 customers. 200 endpoints would be far too expensive, because most of them would be idle.

With **inference components**, you put several models on the same machines. For each, you say how much processor, memory or GPU it needs and how many copies should run. Each can grow and shrink separately, even to zero. If all of them go to zero, the endpoint can even switch off its machines completely.

Nothing in life is free: if the endpoint is at zero, requests fail during the first minutes until a machine is running. Your application has to cope with this, for example with a queue or a backup model.

### 14. A new version without risk

You have a better model. How do you get it into production without endangering anything?

With **blue/green**, SageMaker AI starts the new version next to the old one. You decide how the traffic is moved: everything at once, or first a small part (**canary**), or step by step. At the same time, alarms are watched. If the errors increase, it goes back automatically.

With a **shadow test**, the new model gets a copy of the real requests, but its answers are only recorded. The user always receives the answer of the old one. So you see how it behaves with real data, without any risk.

```text
shadow       100% -> old (answers)       a copy -> new (nobody sees it, you compare)
canary        90% -> old                    10% -> new
finished                                  100% -> new
alarm        100% -> old, automatically back
```

**How to read this diagram**

Each line shows how the requests are divided between the old and the new model.

1. **Shadow:** all the users get the answer of the old one. The new one receives a copy of the requests, but its answers are only recorded. You compare them in peace. No risk at all.
2. **Canary:** now 10% of the users really get the answer of the new one. You watch the errors and the response time.
3. **Finished:** everything looks good, and all the users get the new one.
4. **Alarm:** if the errors rise during the canary, it goes back to the old one automatically.

The difference between the first two: shadow shows you whether the new model **works technically** and answers differently. Canary shows you how **real users** react to it. With important models, you do both one after the other.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: What happens in a training job

```mermaid
sequenceDiagram
    participant Y as You
    participant S as SageMaker AI
    participant M as Machine with your container
    participant B as S3
    Y->>S: Start: script, data, machine type
    S->>M: Start the machine, load the image
    B->>M: Data to /opt/ml/input/data/train
    M->>M: python train.py
    M->>M: Model to /opt/ml/model
    M->>B: model.tar.gz
    S->>M: Switch off
    Note over Y,S: You pay only for this time
```

**How to read this diagram**

Time runs from top to bottom.

1. You start the job and say: this script, these data, this type of machine.
2. SageMaker AI starts the machine and loads the container image.
3. The data are copied from S3 to the folder `/opt/ml/input/data/train`.
4. Your `train.py` runs. It reads normal files and knows nothing about S3.
5. It writes the finished model to `/opt/ml/model`.
6. SageMaker packs this folder as `model.tar.gz` and copies it to S3.
7. The machine is switched off.

The two arrows with S3 are the whole connection with the outside world. Everything in between is an ordinary Python script that reads and writes files. That's why you can test it on your laptop first.

You only pay for the time in which the machine is running. A processing job looks the same, only with different folders.

Official reference: [Train a Model with Amazon SageMaker](https://docs.aws.amazon.com/sagemaker/latest/dg/how-it-works-training.html)

### Diagram 2: Which way of deployment?

```mermaid
flowchart TD
    A{"Is all the data<br/>already there?"} -->|"yes"| BT["Batch transform"]
    A -->|"no, requests come one by one"| B{"Is someone waiting,<br/>and is it finished within 60 s?"}
    B -->|"no"| AS["Asynchronous endpoint"]
    B -->|"yes"| C{"Constant traffic<br/>or GPU needed?"}
    C -->|"yes"| RT["Real-time endpoint"]
    C -->|"no"| SL["Serverless endpoint"]
```

**How to read this diagram**

Go from top to bottom, and stop at the first box that fits.

1. **Is all the data already there?** For example, 100,000 invoices that have to be processed tonight. Then **batch transform**: the machine starts, does everything, and disappears.
2. **Is somebody waiting, and is it finished within 60 seconds?** If not, for example with a long video, **asynchronous endpoint**. The request goes into a queue, and the result into S3.
3. **Constant traffic, or do you need a GPU?** Then **real-time endpoint**. It's always running and answers immediately, but it also costs money when nobody asks.
4. **Otherwise**, so with little and irregular traffic: **serverless endpoint**. You only pay per request. In return, the first request after a pause takes longer.

If you can draw this diagram in an interview and give an example for each of the four ends, you've answered the question completely.

Official reference: [Inference options in Amazon SageMaker AI](https://docs.aws.amazon.com/sagemaker/latest/dg/deploy-model-options.html)

---

## PART D: AI Engineering Use Case

### The business problem

A bank in India has a document assistant like the one in [25: Production RAG](../topic_05_vector_databases_and_rag/25_production_rag_aws.md). The search finds the right passage among the first 30 but often not among the first five. A reranker would help. Bedrock doesn't offer one in Mumbai, and the documents must stay in India. So the team wants to run an open reranking model itself.

In addition, every night, 80,000 new documents have to be examined for personal data.

### The design

```mermaid
flowchart LR
    API["Assistant on ECS"] -->|"question + 30 passages"| EP["Real-time endpoint<br/>reranker, small GPU"]
    EP -->|"order"| API
    S3[("New documents<br/>in S3")] -->|"every night"| BT["Batch transform<br/>recognise personal data"]
    BT --> OUT[("Results in S3")]
    REG["Model registry"] --> EP
    REG --> BT
```

**How to read this diagram**

Two models work here, and each has the form that suits it.

**Above, somebody is waiting:** the assistant sends a question and 30 passages to the reranker. It returns the right order within milliseconds. This happens with each question, all day long. That's why it's a **real-time endpoint** with a small GPU.

**Below, nobody is waiting:** at night, new documents are checked for personal data. A **batch transform** starts, works through everything, writes the results to S3, and switches itself off. You only pay for this one hour.

**The model registry** has an arrow to both. Both models come from there, with a version number. If one of them causes problems, you know which version was used and can go back.

If you ran the lower model as an endpoint too, you'd pay for it for 24 hours, although it only works for one.

### Building it, decision by decision

**First: which way for the reranker?** Someone is waiting for the answer, and the time limit is 300 milliseconds. So real-time. Would serverless be cheaper? Yes, but it offers no GPU, and a cold start of ten seconds is out of the question here.

**Second: with or without a GPU?** The team measures it instead of guessing. On a machine without a GPU, 30 passages take 1.8 seconds. On a small GPU machine, it's 90 milliseconds. So a GPU. Then they try 20 passages instead of 30. The quality is almost the same, and it takes only 65 milliseconds.

**Third: how many machines?** One would easily manage the load. But if it fails, there's no reranker. So two, in two zones. At night, one is enough, controlled by a schedule.

**Fourth: which way for the nightly examination?** All the data is there, and nobody is waiting. So batch transform. An endpoint for this would run for 24 hours and work for only one.

**Fifth: where does the model come from?** The team downloads a certain version from Hugging Face once, checks the licence and stores the files in its own S3 bucket. The container **has no internet access**. If it loaded the model from the internet at each start, a change there could break production, or the page might not be reachable at that very moment.

**Sixth: what if the endpoint fails?** The assistant waits 400 milliseconds at most. After that, it simply uses the order from the first search. The answers become slightly worse, but the assistant works.

### What can go wrong

**The new model version is slower.** The team notices this in the shadow test: the time rises from 65 to 210 milliseconds. It doesn't go into production.

**During the nightly job, some documents fail,** because they're empty or too large. The job continues and records the errors. In the morning, someone sees 43 failed files out of 80,000 instead of a job that stopped after two hours.

**The endpoint isn't ready after an update.** The container has to load 2 GB, and the time limit for the first health check is too short. The old version continues to run until the new one is healthy. The team increases the limit.

---

## PART E: Integration with AI Engineering Technologies

### The training script

```python
# src/train.py
import json
import os

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

# SageMaker sets these variables. The second value is for testing on your laptop.
data_dir = os.environ.get("SM_CHANNEL_TRAIN", "data/train")
model_dir = os.environ.get("SM_MODEL_DIR", "model")

data = pd.read_csv(os.path.join(data_dir, "train.csv"))
model = make_pipeline(TfidfVectorizer(ngram_range=(1, 2)), LogisticRegression(max_iter=1000))
model.fit(data["text"], data["label"])

os.makedirs(model_dir, exist_ok=True)
joblib.dump(model, os.path.join(model_dir, "model.joblib"))
print(json.dumps({"rows": len(data), "labels": sorted(data["label"].unique())}))
```

Everything that's specific to SageMaker is in two lines. That's why you can test the script on your laptop with `python src/train.py`. Always do this first. A typing mistake that you find locally costs one second. In a job, it costs five minutes, because the machine has to start first.

### Starting the training job with the SageMaker SDK, version 3

```python
from sagemaker.train import ModelTrainer
from sagemaker.train.configs import Compute, InputData, SourceCode, StoppingCondition

trainer = ModelTrainer(
    training_image="<account-id>.dkr.ecr.ap-south-1.amazonaws.com/ticket-training:1",
    role="arn:aws:iam::<account-id>:role/ticket-training",
    source_code=SourceCode(source_dir="src", command="python train.py"),
    compute=Compute(instance_type="ml.m5.xlarge", instance_count=1),
    stopping_condition=StoppingCondition(max_runtime_in_seconds=1800),
    base_job_name="ticket-classifier",
)
trainer.train(input_data_config=[InputData(channel_name="train", data_source="s3://<bucket>/tickets/train/")])
```

`source_dir` is copied into the container at the start. The image contains only Python and the packages. `max_runtime_in_seconds` is your protection against jobs that never end. Always set it.

### The model server with FastAPI

```python
# serve/main.py
import os

import joblib
from fastapi import FastAPI, Response
from pydantic import BaseModel, Field

app = FastAPI()
model = joblib.load(os.path.join(os.environ.get("MODEL_DIR", "/opt/ml/model"), "model.joblib"))


class Message(BaseModel):
    text: str = Field(min_length=1, max_length=5000)


@app.get("/ping")
def ping():
    return Response(status_code=200)      # the model is loaded, otherwise we wouldn't be here


@app.post("/invocations")
def invocations(message: Message):
    probabilities = model.predict_proba([message.text])[0]
    best = probabilities.argmax()
    return {"label": str(model.classes_[best]), "score": round(float(probabilities[best]), 3)}
```

The model is loaded **once**, when the server starts, and not with each request. This is the same rule as with the boto3 client in Lambda.

### The Dockerfile for the server

```dockerfile
FROM python:3.13-slim
RUN pip install --no-cache-dir fastapi uvicorn joblib scikit-learn==<same-version-as-in-training>
COPY serve/ /app/
WORKDIR /app
RUN printf '#!/bin/sh\nexec uvicorn main:app --host 0.0.0.0 --port 8080\n' > /start.sh && chmod +x /start.sh
ENTRYPOINT ["/start.sh"]
```

There are two traps in here:

- **The scikit-learn version** has to be the same as during training. Otherwise, the file may not load, or it may give different results.
- **The start script** looks unnecessary, but it has a reason. SageMaker AI starts your container with the additional word `serve`. If you used `CMD ["uvicorn", ...]`, this word would replace your command, and nothing would start. If you used `ENTRYPOINT ["uvicorn", ...]`, the word would be appended, and Uvicorn would complain about it. The small script simply ignores it.

### Calling a reranker from a RAG system

```python
import json

import boto3
from botocore.config import Config

runtime = boto3.client(
    "sagemaker-runtime", region_name="ap-south-1",
    config=Config(read_timeout=1, connect_timeout=1, retries={"max_attempts": 1}),
)


def rerank(question: str, passages: list[str], top_n: int = 5) -> list[str]:
    try:
        response = runtime.invoke_endpoint(
            EndpointName="reranker", ContentType="application/json",
            Body=json.dumps({"query": question, "texts": passages}),
        )
        scores = json.loads(response["Body"].read())["scores"]
    except Exception as error:
        print("reranker not available, keeping the first order:", error)
        return passages[:top_n]
    order = sorted(range(len(passages)), key=lambda i: scores[i], reverse=True)
    return [passages[i] for i in order[:top_n]]
```

The short time limits are chosen on purpose. A step that only makes things better must never stop everything.

### LangChain and LangGraph

In LangGraph, `rerank` is a normal function that you call in the node for searching. If you run an entire **language model** on an endpoint, choose a container with a model server such as vLLM or DJL. LangChain can also call SageMaker endpoints, through the class `SagemakerEndpoint` in the package `langchain-aws`. You then have to say yourself how input and output are converted, because the format depends on the container.

---

## PART F: Practical Implementation

> **Cost:** the training job in this lab runs for a few minutes and costs a few cents. The **serverless** endpoint costs nothing without requests. Don't create a real-time endpoint for practising unless you delete it immediately afterwards.

### Step 1: Prerequisites

Docker, the AWS CLI with the profile `learn`, `pip install "sagemaker>=3"`, an S3 bucket and the files from [Part E](#part-e-integration-with-ai-engineering-technologies). Tell the SDK which profile and which Region it should use:

**Windows (PowerShell):**

```powershell
$env:AWS_PROFILE = "learn"
$env:AWS_DEFAULT_REGION = "ap-south-1"
```

**Mac and Linux:**

```bash
export AWS_PROFILE=learn
export AWS_DEFAULT_REGION=ap-south-1
```

### Step 2: Create the data

Create `data/train/train.csv` with the columns `text` and `label` and at least 30 lines for three labels. You can have an LLM write examples for you. For a real project, use real data.

```shell
python src/train.py
aws s3 cp data/train/ s3://YOUR_BUCKET/tickets/train/ --recursive --profile learn
```

The first command tests the script on your laptop. Continue only when `model/model.joblib` has been created.

### Step 3: Build the images

You need two: one for training, with `pandas`, `scikit-learn` and `joblib`, and the one for the server. Push both to ECR, as in [sub-topic 26](../topic_06_containers_on_aws/26_docker_ecr.md). Note that serverless endpoints need an image without a manifest list. If you get an error about the format, build with `--provenance=false`.

### Step 4: The role

Create the role `ticket-training`. The trusted service is `sagemaker.amazonaws.com`. It needs these rights:

- Reading and writing in your bucket under `tickets/`
- Loading images from ECR (`ecr:GetAuthorizationToken`, `ecr:BatchGetImage`, `ecr:GetDownloadUrlForLayer`)
- Writing logs and metrics to CloudWatch

You yourself need `iam:PassRole` for exactly this role.

### Step 5: Train

Run the code from [Part E](#part-e-integration-with-ai-engineering-technologies). In the console, under **Training jobs**, you can watch the phases: starting, downloading, training, uploading. Afterwards, look at two values: **training time** and **billable time**.

Then look in S3. There's your `model.tar.gz`.

### Step 6: Deploy as a serverless endpoint

```python
import boto3

sm = boto3.client("sagemaker")
NAME = "ticket-classifier"

sm.create_model(
    ModelName=NAME,
    ExecutionRoleArn="arn:aws:iam::<account-id>:role/ticket-training",
    PrimaryContainer={
        "Image": "<account-id>.dkr.ecr.ap-south-1.amazonaws.com/ticket-serving:1",
        "ModelDataUrl": "s3://<bucket>/<path-from-step-5>/model.tar.gz",
    },
)
sm.create_endpoint_config(
    EndpointConfigName=NAME,
    ProductionVariants=[{
        "VariantName": "main", "ModelName": NAME,
        "ServerlessConfig": {"MemorySizeInMB": 2048, "MaxConcurrency": 5},
    }],
)
sm.create_endpoint(EndpointName=NAME, EndpointConfigName=NAME)
sm.get_waiter("endpoint_in_service").wait(EndpointName=NAME)
print("ready")
```

Three things are created one after another: the **model** (what?), the **configuration** (on what?) and the **endpoint** (the address). This separation has a purpose. For a new version, you create a new model and a new configuration, and then change the endpoint with `update_endpoint`. The address stays the same, and your application notices nothing.

For a real-time endpoint, you replace `ServerlessConfig` by `"InstanceType": "ml.m5.large", "InitialInstanceCount": 1`.

### Step 7: Test it

Use the function `classify` from [30: SageMaker AI](30_sagemaker_overview.md). Measure the time of the first and the second request. The difference is the cold start.

```shell
aws sagemaker-runtime invoke-endpoint --endpoint-name ticket-classifier --content-type application/json --cli-binary-format raw-in-base64-out --body file://request.json answer.json --profile learn
cat answer.json
```

In `request.json`, there's `{"text": "my parcel is late"}`.

### Step 8: Network setup

Jobs and endpoints can run in your VPC. This is necessary if they need to reach a private database, or if company rules require it. You also need an S3 endpoint then, otherwise the job can't load its data. With **network isolation**, you can completely forbid a container any network access. SageMaker AI still brings the data in and out. For models from outside, this is a very good protection.

### Step 9: Errors you will see and what they mean

| Error | What it means | What to do |
|---|---|---|
| `AlgorithmError: ... exit code: 1` | Your script failed | Read the CloudWatch log under `/aws/sagemaker/TrainingJobs` |
| The job is "Completed", but there's no model | The script didn't store it in `/opt/ml/model` | Use `SM_MODEL_DIR` |
| `CapacityError` | No machine of this type is free | Another type, another time, or managed Spot with a waiting time |
| `The primary container ... did not pass the ping health check` | The server doesn't start or doesn't listen on 8080 | Run the image locally, and look at `/aws/sagemaker/Endpoints/...` |
| `ModelError ... status 500` | Your code failed for this input | Look at the log of the endpoint |
| `ModelError ... timed out` | More than 60 seconds | Make it faster, or choose asynchronous |
| `ValidationException: Endpoint ... not found` | Still being created, or the wrong Region | Check the status |
| Different results from those in the notebook | Different package versions, or texts prepared differently | Use the same versions and the same preparation |

### Testing locally before deploying

```shell
docker run --rm -p 8080:8080 -v "${PWD}/model:/opt/ml/model" ticket-serving:1
```

Then open `http://localhost:8080/docs` and try `/invocations`. If it works here, it works on SageMaker AI in nine out of ten cases.

### Step 10: Cleanup

```shell
aws sagemaker delete-endpoint --endpoint-name ticket-classifier --profile learn
aws sagemaker delete-endpoint-config --endpoint-config-name ticket-classifier --profile learn
aws sagemaker delete-model --model-name ticket-classifier --profile learn
```

Only the endpoint costs money. But if you delete the other two as well, you keep an overview. Also delete the images and data that you no longer need.

### Development versus production

| In development | In production |
|---|---|
| Serverless or local | The way that fits the traffic and the waiting time |
| One machine | At least two, so that they're in different zones |
| Started by hand | By a pipeline, only with approved versions |
| Change everything at once | Canary with alarms and automatic return |
| Broad role | Separate roles for training and use |

---

## PART G: Interview Preparation

**Question 1: Which ways are there of deploying a model on SageMaker AI, and how do you choose?**

**Answer:**
There are four. If all the data is already there, I take batch transform. If requests come one by one but nobody is waiting, or if they take longer than a minute, I take an asynchronous endpoint. If someone is waiting and there's constant traffic or a GPU is needed, I take a real-time endpoint. For small models with irregular traffic, I take serverless, because it costs nothing without requests. Its disadvantages are cold starts and no GPUs.

**Why:**
It's the most frequently asked question about SageMaker. The interviewer wants to hear a sequence of decisions and not just a list.

**Real-world example:**
A reranker in a chat: real-time. Transcribing long recordings: asynchronous. Scores for all customers at night: batch transform. An internal tool with 50 requests a day: serverless.

**Possible follow-up question:**
What happens with an asynchronous endpoint at zero machines when a request arrives?

**Follow-up answer:**
The request waits in the queue while a machine is started. This takes some minutes, but nothing is lost. With a real-time endpoint that has gone down to zero, on the other hand, requests fail at first.

---

**Question 2: What's the difference between a processing job and a training job?**

**Answer:**
Both start a container on a machine for a limited time, copy data from S3 and store the result there. A processing job is general and runs any script, for example for cleaning data or for evaluation. A training job has additional abilities: it stores everything in `/opt/ml/model` as a model file, supports checkpoints with Spot, can distribute the training over several machines and works together with automatic tuning.

**Why:**
It tests whether you've understood the basic principle and don't just know the names.

**Real-world example:**
To create embeddings for three million documents, I use a processing job, because nothing is learned. For fine-tuning the embedding model, I use a training job.

**Possible follow-up question:**
How do you protect a long training job on Spot machines from losing its progress?

**Follow-up answer:**
I regularly store checkpoints in the folder that SageMaker AI copies to S3. When starting, my script looks for the last one and continues from there. I also test the restart deliberately once.

---

**Question 3: How do you put a new model version into production safely?**

**Answer:**
First, I compare it with the old one on fixed test data. Then I like to use a shadow test: it receives real requests, but only its answers are recorded. After that, I update the endpoint with blue/green and canary, for example with 10 percent of the traffic at first. CloudWatch alarms for errors and response time are connected to it. If one goes off, SageMaker AI automatically goes back.

**Why:**
A model can be technically healthy and still give worse answers. The answer should show that you know both kinds of problems.

**Real-world example:**
In the shadow test, a new reranker had better hits but took three times as long. Without the test, only the users would have noticed.

**Possible follow-up question:**
Does the alarm also recognise that the answers have become worse in content?

**Follow-up answer:**
No, not by itself. For this, I need my own measured value, for example the proportion of unsure predictions or a random sample that people check.

---

**Question 4: Your endpoint fails the health check. How do you proceed?**

**Answer:**
First, I read the log of the endpoint in CloudWatch. Usually, the server hasn't started, for example because of a missing package or a wrong path to the model. Then I start the same image locally, with the model folder at `/opt/ml/model`, and call `/ping`. I check whether it listens on port 8080 and on `0.0.0.0`. If a large model takes a long time to load, I increase the time limit for the start.

**Why:**
It's the most frequent problem in deployment. Testing locally saves hours.

**Real-world example:**
An image worked when called without arguments. SageMaker AI starts it with the word `serve`, and the start command couldn't handle it.

**Possible follow-up question:**
Why is the version of scikit-learn so important?

**Follow-up answer:**
A stored model contains internal structures of the library. With another version, loading may fail, or, worse, it may work and calculate slightly differently. So I use the same fixed versions in both images.

---

**Question 5: You have 200 small models, one for each customer. How do you deploy them economically?**

**Answer:**
Not with 200 endpoints, as most would be idle. I'd put them together on one endpoint with inference components, give each the resources it needs, and let the rarely used ones go down to zero. For small models with the same framework, a multi-model endpoint is also possible. It loads models from S3 when they're needed. And I'd ask whether one common model with the customer as an additional input wouldn't be better.

**Why:**
The question connects architecture and cost. The last thought in particular leaves a good impression.

**Real-world example:**
A provider of accounting software had a separate model for each customer. A common one with information about the industry was equally good and far easier to maintain.

**Possible follow-up question:**
What's the disadvantage of sharing?

**Follow-up answer:**
The first request to a model that isn't loaded takes longer, and a customer with a lot of traffic can slow down others. For important customers, I'd keep a minimum number of copies.

---

## PART H: Production Notes and Troubleshooting

### What to do in real projects

- Set a maximum running time for **every** job.
- Test scripts and containers locally first.
- Store the exact data version with each training. An S3 folder named with the date is enough.
- Use the same code for preparing the data in training and in production. If you copy it, the two versions drift apart sooner or later.
- Use tags for team, project and owner.
- Set alarms for `Invocation5XXErrors`, `ModelLatency` and unused endpoints.

### Two times that you mustn't mix up

SageMaker AI measures two values. **`ModelLatency`** is the time your container needs. **`OverheadLatency`** is the time that SageMaker AI needs around it. If the first is high, you have to make your model or your code faster. If the second is high, it's often due to cold starts or large requests.

### Making a slow endpoint faster

Try these in this order, because the first ones cost the least:

1. Is the model really loaded only once?
2. Can the input be shorter? 20 passages instead of 30, 300 words instead of 500.
3. Can several inputs be calculated together? GPUs are made for that.
4. Is there a smaller or compressed version of the model?
5. Only then: a larger machine.

### When something doesn't work

| What you notice | What to check |
|---|---|
| Training is good, real results are bad | Test data mixed with training data, or prepared differently |
| The job spends most of its time downloading | Many small files. Combine them, or use another input mode |
| The GPU is only 10 percent busy | Loading the data is the bottleneck. More processes for it, or a smaller GPU |
| Costs although no job is running | A forgotten endpoint |
| The first request of the day is slow | Cold start. Provisioned concurrency or real-time |
| After the update, the old answers still come | The endpoint is still being updated, or it uses the old configuration |
| Sudden errors with much traffic | Too few machines, or `MaxConcurrency` too low |

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. A job starts a machine, copies data in, runs a script, copies the result out and switches the machine off.
2. A training script must store its model in `/opt/ml/model`. Otherwise, it's lost.
3. Checkpoints make training on cheap Spot machines possible.
4. A model container listens on port 8080 and answers `/ping` and `/invocations`.
5. The four ways of deployment are real-time, serverless, asynchronous and batch transform. Three questions lead to the right one.
6. Model, configuration and endpoint are separate, so that you can change the model without changing the address.
7. A new version first proves itself in a shadow test or with a small part of the traffic.

**What a real AI Engineer takes away:** you can turn any open model into an address for your application: a container, a file in S3 and an endpoint. Choose the kind of endpoint by asking who's waiting and how constant the traffic is. And always plan what happens if it doesn't answer.

---

### References

- [Inference options in Amazon SageMaker AI](https://docs.aws.amazon.com/sagemaker/latest/dg/deploy-model-options.html)
- [Train a Model with Amazon SageMaker](https://docs.aws.amazon.com/sagemaker/latest/dg/how-it-works-training.html)
- [Data transformation workloads with SageMaker Processing](https://docs.aws.amazon.com/sagemaker/latest/dg/processing-job.html)
- [Managed Spot Training in Amazon SageMaker AI](https://docs.aws.amazon.com/sagemaker/latest/dg/model-managed-spot-training.html)
- [Deploy models with Serverless Inference](https://docs.aws.amazon.com/sagemaker/latest/dg/serverless-endpoints.html)
- [Scale an endpoint to zero instances](https://docs.aws.amazon.com/sagemaker/latest/dg/endpoint-auto-scaling-zero-instances.html)
- [Deployment guardrails for updating models in production](https://docs.aws.amazon.com/sagemaker/latest/dg/deployment-guardrails.html)
- [Script mode in SageMaker Python SDK v3 (AWS blog)](https://aws.amazon.com/blogs/machine-learning/bring-your-own-model-with-amazon-sagemaker-ai-script-mode-in-sdk-v3/)

---

**Practise:** [the exercises for Topic 7](exercises/tasks.md) cover all the sub-topics of Amazon SageMaker AI.

**Previous:** [30: Amazon SageMaker AI and SageMaker Studio](30_sagemaker_overview.md) · **Next:** [32: Model Monitoring and SageMaker Pipelines](32_sagemaker_operations.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_07_sagemaker/31_sagemaker_workloads.md)*
