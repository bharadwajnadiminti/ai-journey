# 30: Amazon SageMaker AI and SageMaker Studio

**[Topic 7: Amazon SageMaker AI](../README.md#topic-7-amazon-sagemaker-ai)** · **Sub-topic 30 of 42** · [All topics](../README.md) · [Exercises for Topic 7](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [29: Application Load Balancer and Auto Scaling](../topic_06_containers_on_aws/29_load_balancing_scaling.md) · **Next:** [31: Training Jobs, Processing Jobs, Model Deployment and Inference](31_sagemaker_workloads.md)

---

## PART A: Topic Overview

### Two different ways to work with models

Up to now, you've used models that someone else trained. You call Bedrock, send a text and get an answer. You don't know on which machine the model runs, and you can't change it much. For most AI applications, that's exactly right.

But sometimes it isn't enough. Here are three situations from real projects:

**A small model of your own is better.** Your support system receives 200,000 tickets a day. Each has to be sorted into one of 12 categories. You could ask an LLM each time. But a small classification model, trained with your old tickets, does it in 10 milliseconds and for a fraction of the cost. For this, somebody has to train it.

**You need a model that Bedrock doesn't have in your Region.** In [24: Hybrid search and reranking](../topic_05_vector_databases_and_rag/24_retrieval_techniques.md), you saw that no reranker is available in Mumbai. An open one exists on Hugging Face. But it has to run somewhere, on a machine that you control.

**You already have data scientists.** They build models that predict which customers will cancel or which payments are fraudulent. These models have nothing to do with LLMs, and they need a place where they can be trained and used.

**Amazon SageMaker AI** is the AWS service for all of this. It provides tools for the whole life of a model: looking at the data, preparing it, training a model, storing it, making it available and watching it.

### What SageMaker AI really does for you

You could do all this on an EC2 server with a GPU. Many people start this way. Then this happens: you rent an expensive machine, install drivers, train for four hours and forget to switch it off over the weekend. And three months later, nobody knows with which data the model was trained.

SageMaker AI takes over the unpleasant part. You say: "Take this script, this data and a machine with one GPU." It starts the machine, copies the data, runs your script, stores the result in S3 and **switches the machine off again**. You pay only for the time in which it was running. And it's recorded which data, which code and which settings were used.

That's the core idea of SageMaker AI: **jobs with a beginning and an end instead of servers that you look after.**

### The confusion about the names

The names have changed, and it's worth knowing this before you read any documentation.

What was simply called "Amazon SageMaker" until December 2024 is now **Amazon SageMaker AI**. This is the service for training and running models, and this topic is about it.

The short name **Amazon SageMaker** now stands for a larger platform that combines data, analytics and AI. It includes SageMaker AI, but also data warehouses, data catalogues and Bedrock. Its interface is called **SageMaker Unified Studio**.

And then there's **SageMaker Studio**, the interface of SageMaker AI. The names are confusingly similar. Remember it like this: *Studio* is the workplace for people who build models. *Unified Studio* is the workplace for a whole company with data engineers, analysts and model builders.

In commands and in code, everything is still called `sagemaker`.

### Do you need this as an AI Engineer?

Honestly: less often than Bedrock. Many AI Engineers never train a model from the beginning. But you should be able to do three things. You should recognise when an own model is worthwhile. You should be able to bring an open model from Hugging Face to an address that your application can call. And you should be able to talk with data scientists who work with it every day. In many job descriptions, SageMaker is listed right next to Bedrock.

---

## PART B: Important Concepts, Explained One at a Time

### 1. The way from data to a working model

Nearly every machine learning project has the same steps. If you know them, all the parts of SageMaker AI fall into place:

1. **Collect the data** and put it in S3.
2. **Look at the data** in a notebook. What's in it? What's missing?
3. **Prepare the data:** clean it, divide it into training and test data.
4. **Train the model.**
5. **Evaluate it** with data it has never seen.
6. **Register it:** store it with a version and all the details.
7. **Make it available,** so applications can use it.
8. **Watch it:** is it still good after three months?
9. And then it starts again from the beginning.

SageMaker AI has a tool for each step. You don't have to use all of them. Many teams use only one or two, for example only step 7.

### 2. The domain and user profiles

Before anyone can work in SageMaker Studio, somebody sets up a **domain**. That's the shared area for a team or company. Here you decide which network is used, who's allowed to log in and which machines may be used.

Within it, each person gets a **user profile**. It's linked to an IAM role. So Priya can access the customer data, and the working student can't.

If you try it out alone, there's a quick setup that does all this with sensible default values.

### 3. SageMaker Studio: the workplace in the browser

**SageMaker Studio** is a website on which you find everything together: your notebooks, training jobs, models and endpoints.

You can choose how you want to work. **JupyterLab** is the notebook environment that many people use for data analysis. **Code Editor** looks and behaves like VS Code. You can also connect the VS Code on your own laptop with a machine in Studio. Then you write in your familiar environment, but the code runs on a large machine at AWS.

Each of these runs in a **space**. A space is a small workplace with its own machine and its own storage. You can stop it, and your files are still there the next day.

And that's the most important tip for beginners: **stop your space when you've finished.** Closing the browser tab isn't enough. The machine continues to run and costs money. There's a setting that switches off unused spaces automatically. Turn it on first.

### 4. The execution role: with which rights does the code run?

If you train on your laptop, the code runs with your rights. In SageMaker AI, it runs on a machine at AWS. This machine needs an IAM role, the **execution role**. With it, the job can read data from S3, write results and send logs.

You know this principle from Lambda and ECS. It's the same here. SageMaker AI is the trusted service, and the role gets only the rights it needs.

In tutorials, you often see the policy `AmazonSageMakerFullAccess`. It's convenient for learning. In production, it's far too broad, because the role would have access to much more than a single project needs.

There's another typical stumbling block: the person who starts a job needs the right `iam:PassRole`. This means "I may hand this role over to SageMaker." If it's missing, you get an access error, although you're an administrator for SageMaker.

### 5. Everything runs in containers

SageMaker AI starts a container for every job and every model. That's why Docker came first ([sub-topic 26](../topic_06_containers_on_aws/26_docker_ecr.md)).

You don't have to build an image each time. AWS offers ready-made ones for PyTorch, Hugging Face, scikit-learn and others, the **Deep Learning Containers**. You just bring your script, and it's put into the container when it starts. For many projects, that's enough.

You build your own image if you need special packages or if you want the training and your application to use exactly the same versions.

### 6. Three kinds of work

You can sort almost everything in SageMaker AI into three groups. The next topic explains them in detail, but you need the overview now:

**A processing job** runs any script on a machine and ends. It's used for preparing data, for evaluation and for creating a million embeddings.

**A training job** does the same but has special abilities for training: it stores the finished model, continues after an interruption and can distribute the work over several machines.

**An endpoint** runs permanently and answers requests. Your application calls it, as it calls Bedrock.

For the first two, you pay for the running time. For the endpoint, you pay **for as long as it exists**, unless you choose a type that can go down to zero. A forgotten endpoint with a GPU is the classic way to an unpleasant bill.

### 7. JumpStart: ready-made open models

You don't have to begin with an empty page. **JumpStart** is a collection of open models that you can deploy with a few clicks or lines of code: language models, embedding models, image recognition and more. Many can also be adapted with your own data.

How does this differ from Bedrock? With **Bedrock**, the model is already running somewhere, and you pay per token. With **JumpStart**, it's started on **your** machine, and you pay for the machine per hour, whether anyone uses it or not.

This gives you more control: you know exactly which version is running, and you can change it. But you also take on more responsibility. Always read the licence of the model, too. Not every "open" model may be used commercially.

### 8. MLflow: remembering what you've tried

When training a model, you try many things: 50 variants with different settings. After two weeks, someone asks: "Which was the best, and what did we do differently there?" If you wrote it in a notebook, you're in trouble.

**MLflow** is a widely used open-source tool that records exactly this. For each attempt, it stores the settings, the results and the finished model. You can then compare them side by side. SageMaker AI offers it as a managed service.

What's interesting for you as an AI Engineer is that MLflow can also record **LLM applications**: which prompt, which found passages, which answer and how long each step took. You'll meet this again in [35: LLM observability](../topic_08_monitoring_and_security/35_llm_observability_aws.md).

### 9. The model registry: from file to version

After training, there's a file in S3 called `model.tar.gz`. Which one is currently used in production? `model_final.tar.gz` or `model_final_v2_really.tar.gz`?

The **model registry** brings order to this. Each finished model is entered as a new version in a group, together with its results, its origin and a status: waiting, approved or rejected. Only approved versions go into production. If a new one causes problems, you know immediately which one was there before.

It's the same idea as ECR for images. [32: SageMaker monitoring and pipelines](32_sagemaker_operations.md) shows how it works in an automated process.

### 10. Canvas: without code

**SageMaker Canvas** is for people who don't program. They upload a table, choose a column that's to be predicted, and get a model. As an AI Engineer, you'll rarely use it yourself. But it's good to know that it exists if a business department asks for a quick forecast.

### 11. HyperPod: for very large training

If a company trains its own foundation model, hundreds of GPUs work together for weeks. Statistically, one of them fails again and again. **SageMaker HyperPod** provides such clusters, recognises broken machines, replaces them and continues the training. You only have to know what it's for. Hardly any company needs it.

### 12. What's no longer offered to new customers

In many courses and older interview guides, you'll read about two tools that AWS **no longer offers to new customers**: **SageMaker Model Monitor**, which watched models in production, and **SageMaker Clarify**, which examined fairness and explained decisions. Existing customers can still use them, but there are no new functions.

You should know what the names mean, because older projects use them. For new projects, AWS recommends a combination of open-source tools, MLflow and CloudWatch, and for language models the evaluations and guardrails in Bedrock. [32: SageMaker monitoring and pipelines](32_sagemaker_operations.md) explains how to do this.

### 13. Bedrock or SageMaker AI?

This is probably the most frequent interview question on this topic. These questions help you with the decision:

| Question | Points to Bedrock | Points to SageMaker AI |
|---|---|---|
| What do you need? | Text, chat, embeddings, agents | An own model, for example for classification or forecasts |
| Is a suitable model in Bedrock? | Yes | No, or not in your Region |
| How much traffic? | Little or irregular | Constant and high, so that a machine is well used |
| Who looks after it? | A small team without ML experience | A team that wants to look after models |
| How much control? | Little is enough | You need a certain version, your own weights or special settings |

Often, the answer is **both**. A chat assistant uses Bedrock for the answers and calls a small classification model on SageMaker AI to recognise what it's about.

```mermaid
flowchart TB
    A{"Is there a finished model<br/>that solves it?"} -->|"yes, for text or images"| B["Bedrock"]
    A -->|"no: own data in tables,<br/>own training"| C["SageMaker AI"]
    B -->|"not offered there,<br/>or full control needed"| C
```

**How to read this diagram**

Begin at the question at the top.

1. **Is there a finished model that solves it?** For texts and images, the answer is nearly always yes. Then take **Bedrock**. You call an API and pay per token.
2. **No, because it's about your own tables**, for example "which customer will cancel?" No finished model knows your customers. You have to train one yourself, and that's what **SageMaker AI** is for.
3. **The arrow from Bedrock to SageMaker:** sometimes, you begin with Bedrock and notice that the model you want isn't offered there, or that you need full control over it. Then you run it yourself on SageMaker.

In a real system, you often use both. SageMaker predicts which customer will cancel, and a model in Bedrock writes the friendly e-mail to them.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: The life of a model and the tools for it

```mermaid
flowchart LR
    S3[("Data in S3")] --> N["Look at it:<br/>Studio notebook"]
    N --> P["Prepare:<br/>processing job"]
    P --> T["Train:<br/>training job"]
    T --> E["Evaluate:<br/>processing job"]
    E --> R["Store the version:<br/>model registry"]
    R --> D["Make it available:<br/>endpoint"]
    D --> M["Watch it"]
    M -->|"has become worse"| P
```

**How to read this diagram**

Follow the life of a model from left to right. Under each step is the tool for it.

1. The **data** are in S3.
2. You **look at** them in a notebook: what's missing, what looks strange?
3. You **prepare** them with a processing job.
4. You **train** with a training job.
5. You **evaluate** the model with data that it has never seen.
6. You **store the version** in the model registry, with its results.
7. You make it **available** as an endpoint that your application can call.
8. You **watch** it.

The arrow at the end that goes back is the most important one. A model isn't finished when it's deployed. The world changes, and the model gets worse. Then you begin again with new data, at "prepare".

Official reference: [What is Amazon SageMaker AI?](https://docs.aws.amazon.com/sagemaker/latest/dg/whatis.html)

### Diagram 2: Who works where?

```mermaid
flowchart TB
    P["Data scientist"] --> ST["SageMaker Studio<br/>in the browser"]
    ST --> SP["Own space with a small machine<br/>writing and trying out"]
    SP -->|"start a job"| J["Large machine, only for the job<br/>switched off afterwards"]
    J --> S3[("Result in S3")]
    S3 --> EP["Endpoint"]
    APP["Your application<br/>FastAPI on ECS"] -->|"request"| EP
```

**How to read this diagram**

There are two people or programs on the left: the data scientist at the top, and your application at the bottom.

1. The data scientist opens **Studio** in the browser and gets their own space with a **small** machine. They write and try things out there.
2. When something large has to be calculated, they start a **job**. It runs on a large machine that only exists for this job and is switched off afterwards.
3. The result goes to S3, and an **endpoint** is created from it.
4. **Your application** sends requests to the endpoint.

The small machine for writing and the large one for calculating are separate, and this saves a lot of money. You write for hours on a cheap machine, and the expensive one only runs for 20 minutes.

Your application at the bottom has nothing to do with Studio. It only knows the endpoint.

Official reference: [Amazon SageMaker Studio](https://docs.aws.amazon.com/sagemaker/latest/dg/studio-updated.html)

---

## PART D: AI Engineering Use Case

### The business problem

An online shop receives 200,000 customer messages a day. Each one is to be assigned to one of 12 departments: delivery, refund, invoice and so on. At the moment, an LLM in Bedrock does this. It works well, but it costs several thousand dollars a month, and each assignment takes about a second. Management asks whether it can be done more cheaply.

### Is an own model worthwhile here?

Before the team builds anything, it checks four points. You can use this list for any similar question:

**Is the task narrow and always the same?** Yes. A message goes in, and one of 12 labels comes out. Nobody needs free text here.

**Are there examples?** Yes, and that's the decisive advantage. The company has two years of messages, and for each it's known which department finally solved the case.

**Is there enough traffic?** 200,000 a day is constant and a lot. A machine would be well used.

**Is there someone who will look after it?** The company has two data scientists. That's enough for one small model.

Four times yes. If one of the answers were no, the team would stay with the LLM, perhaps with a smaller one.

### The design

```mermaid
flowchart TB
    DB[("Old tickets")] --> S3[("S3")]
    S3 --> ST["Studio: look at the data"]
    ST --> TR["Training job"]
    TR --> REG["Model registry"]
    REG --> EP["Endpoint"]
    MSG["New message"] --> API["API"] --> EP
    EP -->|"sure"| DEP["Department"]
    EP -->|"unsure"| LLM["Bedrock decides"] --> DEP
```

**How to read this diagram**

The left side is the training, the right side is the daily work.

**The training:** old tickets with the right department are exported to S3. Somebody looks at them in Studio, a training job makes a model out of them, the registry stores it, and the endpoint offers it.

**The daily work:**

1. A new message arrives at the API.
2. The API asks the endpoint: which department?
3. **The model is sure:** the message goes directly to the department. This takes milliseconds and costs almost nothing.
4. **The model is unsure:** Bedrock takes a look. The large model understands difficult cases better but costs more.

Perhaps 90 percent go the cheap way and 10 percent the expensive one. That's a pattern that you can use again and again: small and quick for the normal case, large and thorough for the rest.

### Building it, step by step

**First: look at the data.** A data scientist opens a notebook in Studio with a small machine. She notices that 8 percent of the old labels are wrong, because tickets were passed on several times. She takes the department that **solved** the ticket, not the first one. This step alone improves the result more than any later adjustment.

**Second: a simple start.** She doesn't begin with a complicated model but with a very simple one from scikit-learn, on the notebook machine. It assigns 84 percent correctly. The LLM manages 91. Now the team knows what it has to beat.

**Third: a better model.** She takes a small, multilingual language model from Hugging Face and adapts it to the 12 departments. This needs a GPU. So she starts a training job, which runs for 35 minutes and then switches off the machine by itself. The result: 93 percent, better than the LLM. That's not surprising, since it has learned from exactly this company's messages.

**Fourth: combining both.** The model also returns how sure it is. If the value is above 0.8, the message goes directly to the department. This applies to 90 percent. The remaining 10 percent go to the LLM, which handles unusual cases better. Together, they reach 95 percent.

**Fifth: the bill.** The endpoint runs on two normal machines without a GPU and costs a few hundred dollars a month. In addition, there's the LLM for the tenth. Together, that's less than a quarter of the previous costs. And an answer takes 30 milliseconds.

### What can go wrong

**A new product is launched,** and customers write about topics that the model has never seen. The number of unsure cases rises from 10 to 25 percent. That's the signal to train again with new examples. [32: SageMaker monitoring and pipelines](32_sagemaker_operations.md) shows how to make this automatic.

**The data scientist forgets her space with a GPU over the holidays.** After ten days, there's a bill of several hundred dollars. Since then, automatic switching off is mandatory for everyone, and GPUs are allowed only in jobs.

**The two data scientists leave the company.** Nobody knows how the model was built. If the code is in Git and the data, settings and versions in the registry, the successors can continue. If not, they begin again.

---

## PART E: Integration with AI Engineering Technologies

### Which Python package for what?

There are two, and beginners are often confused:

**`boto3`** knows the basic commands: start a job, create an endpoint, send a request. It's what your **application** uses.

**`sagemaker`**, the SageMaker Python SDK, is a more convenient layer on top for people who **build** models. Be careful with the version: in version 3, much was renamed. The old classes such as `Estimator` and `HuggingFaceModel` were replaced by `ModelTrainer` for training and `ModelBuilder` for deploying. Most tutorials on the internet still show version 2. If `from sagemaker.pytorch import PyTorch` doesn't work, that's the reason.

### Calling an endpoint with boto3

```python
import json

import boto3

runtime = boto3.client("sagemaker-runtime", region_name="ap-south-1")


def classify(text: str) -> dict:
    response = runtime.invoke_endpoint(
        EndpointName="ticket-classifier",
        ContentType="application/json",
        Body=json.dumps({"text": text}),
    )
    return json.loads(response["Body"].read())


print(classify("My parcel still hasn't arrived"))
# For example: {"label": "delivery", "score": 0.97}
```

The format of the input and output isn't prescribed. It depends on what the container behind it expects. That's a big difference from the Converse API, which is the same for all models.

### Own model first, LLM as a backup

```python
import boto3

bedrock = boto3.client("bedrock-runtime", region_name="ap-south-1")
LABELS = ["delivery", "refund", "invoice", "other"]


def ask_llm(text: str) -> str:
    response = bedrock.converse(
        modelId="in.anthropic.claude-haiku-5-5",
        system=[{"text": f"Classify the message. Answer with exactly one word from: {', '.join(LABELS)}."}],
        messages=[{"role": "user", "content": [{"text": text}]}],
        inferenceConfig={"maxTokens": 1000},      # one word, but the model may think first
    )
    blocks = response["output"]["message"]["content"]
    answer = "".join(block["text"] for block in blocks if "text" in block).strip().lower()
    return answer if answer in LABELS else "other"


def route(text: str, limit: float = 0.8) -> dict:
    try:
        result = classify(text)
        if result["score"] >= limit:
            return {"label": result["label"], "by": "own model"}
    except Exception as error:
        print("endpoint failed, using the LLM:", error)
    return {"label": ask_llm(text), "by": "llm"}
```

This small function shows a pattern that you can use often: something cheap and quick for the normal case and something expensive and clever for the difficult one. As a bonus, the LLM takes over if the endpoint fails.

### A model as a tool in LangChain or LangGraph

```python
from langchain_core.tools import tool


@tool
def find_department(message: str) -> str:
    """Finds the department that's responsible for a customer message."""
    return route(message)["label"]
```

An agent can now use your own model as a tool. It doesn't know that SageMaker AI is behind it.

### FastAPI and Docker

Your FastAPI service on ECS calls the endpoint with `classify`, as shown above. Its task role needs the right `sagemaker:InvokeEndpoint` for exactly this endpoint. The other direction is also interesting: you can put FastAPI **into** the container that runs on SageMaker AI as the model server. You'll do that in [31: SageMaker training and inference](31_sagemaker_workloads.md).

---

## PART F: Practical Implementation

> **This costs money per hour.** A small notebook machine costs a few cents per hour, and a GPU machine from about one dollar. Notebooks and endpoints run until you stop them. Set up a budget alarm first, and don't use a GPU in this lab.

### Step 1: Prerequisites

An AWS account with the profile `learn` ([0: Set up your AWS account](../topic_01_foundations_and_iam/00_set_up_aws.md)), the Region `ap-south-1` and permission to create SageMaker resources and IAM roles.

### Step 2: Create a domain

1. Open **Amazon SageMaker AI** in the console. Make sure you don't choose the platform "Amazon SageMaker" with Unified Studio.
2. Choose **Domains**, then **Create domain**, and then the quick setup for one user.
3. It takes a few minutes. A user profile and an execution role are created for you.

### Step 3: Switch on automatic shutdown

Open the settings of the domain and look for the settings for **idle shutdown** for JupyterLab and Code Editor. Set it to 60 minutes. Do this **before** you start anything.

### Step 4: Start JupyterLab

1. Open Studio from your user profile.
2. Choose **JupyterLab**, then **Create JupyterLab space**. Give it a name and choose the smallest machine, for example `ml.t3.medium`.
3. Click **Run space** and then **Open JupyterLab**.

### Step 5: Your first look around

Enter this in a notebook:

```python
import boto3

print(boto3.client("sts").get_caller_identity()["Arn"])

sm = boto3.client("sagemaker")
print("training jobs:", [j["TrainingJobName"] for j in sm.list_training_jobs(MaxResults=5)["TrainingJobSummaries"]])
print("endpoints:", [e["EndpointName"] for e in sm.list_endpoints()["Endpoints"]])
```

The first line shows the execution role and not your own user. This proves what [Part B, section 4](#4-the-execution-role-with-which-rights-does-the-code-run) says: the code runs with the rights of the role.

### Step 6: Train a small model in the notebook

```python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

texts = ["where is my parcel", "parcel not delivered yet", "delivery is late",
         "I want my money back", "please refund my order", "refund not received",
         "the invoice is wrong", "send me the invoice again", "invoice has a wrong address"]
labels = ["delivery"] * 3 + ["refund"] * 3 + ["invoice"] * 3

model = make_pipeline(TfidfVectorizer(), LogisticRegression())
model.fit(texts, labels)

question = "my parcel is late"
print(model.predict([question])[0], model.predict_proba([question]).max().round(2))
```

This is a complete classifier in a few lines. `TfidfVectorizer` turns the texts into numbers according to which words occur in them, and `LogisticRegression` learns which words point to which department. In [31: SageMaker training and inference](31_sagemaker_workloads.md), you'll take exactly this model out of the notebook, train it in a job and make it available as an endpoint.

### Step 7: The same view from the command line

```shell
aws sagemaker list-domains --profile learn
aws sagemaker list-apps --query "Apps[?Status=='InService'].[UserProfileName,SpaceName,AppType,AppName]" --output table --profile learn
aws sagemaker list-endpoints --profile learn
```

The second command shows everything that's running at the moment and costing money. Remember it, and run it before you finish work.

### Step 8: IAM

Your application needs only this one right:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": "sagemaker:InvokeEndpoint",
    "Resource": "arn:aws:sagemaker:ap-south-1:<account-id>:endpoint/ticket-classifier"
  }]
}
```

It can use the model but not change or delete it, and it can't start any expensive machines.

### Step 9: Network setup

By default, notebooks can reach the internet. In companies, this is often forbidden, because people work there with real customer data. The domain is then set to "VPC only", and all traffic goes through your VPC. You then need endpoints for S3, SageMaker AI and other services, as in [6: Amazon VPC](../topic_02_storage_compute_network/06_amazon_vpc.md). If `pip install` suddenly stops working, that's the reason. Such companies provide the packages through an internal address, such as AWS CodeArtifact.

### Step 10: Errors you will see and what they mean

| Error | What it means | What to do |
|---|---|---|
| `ResourceLimitExceeded` | Your account has a quota of 0 or too little for this machine type | Request an increase under Service Quotas. For GPUs, plan some days |
| `AccessDeniedException ... iam:PassRole` | You may not hand over the execution role | Add the right for exactly this role |
| `AccessDenied` for S3 in the notebook | The **execution role** can't access the bucket | Extend the role, not your user |
| `ModuleNotFoundError: sagemaker.pytorch` | Code for SDK version 2 with version 3 installed | Use the new classes, or install `sagemaker<3` for old projects |
| The space doesn't start | No capacity or quota for this machine type | Try another type |
| `Could not find endpoint` | Name or Region is wrong, or it was deleted | Check with `list-endpoints` |

### Step 11: Cleanup

1. Stop the space in Studio: **Stop space**.
2. If you don't need it any more, delete the space, the user profile and the domain, in this order.
3. Check the storage. Each domain creates a shared file system (Amazon EFS), and it costs a little even without use.
4. Run the commands from Step 7 again. The lists should be empty.

### Development versus production

| In development | In production |
|---|---|
| Training in the notebook | Training jobs that a pipeline starts ([32: SageMaker monitoring and pipelines](32_sagemaker_operations.md)) |
| Data as a file in the space | Data in S3 with versions |
| Broad managed policy | An own role with few rights for each project |
| Internet access | VPC only |
| "It's in my notebook" | Code in Git, models in the registry |

---

## PART G: Interview Preparation

**Question 1: When do you use Bedrock and when SageMaker AI?**

**Answer:**
I use Bedrock when I need a foundation model through an API and don't want to look after any machines. I pay per token. I use SageMaker AI when I train my own model, need an open model that Bedrock doesn't offer in my Region, or need full control over version and machine. There, I pay for the machine per hour, so it's worthwhile mainly with constant traffic. Many systems use both: Bedrock for text and a small own model for classification or reranking.

**Why:**
This is the standard question. A good answer names criteria and the different kinds of cost.

**Real-world example:**
A shop first sorts tickets with an LLM. When there are 200,000 a day and enough examples, it trains a small model. The costs fall to a quarter, and unclear cases still go to the LLM.

**Possible follow-up question:**
You can also import your own model into Bedrock. When would you do that?

**Follow-up answer:**
If I've adapted a model with a supported architecture and want to use it through the Bedrock API without managing endpoints. If the architecture isn't supported or if I need special settings, SageMaker AI remains the way.

---

**Question 2: What's the advantage of a training job compared with training in a notebook?**

**Answer:**
The machine runs only as long as the training. I can write on a small, cheap one and use a large one for just 30 minutes. The job is also repeatable, because the code, data, settings and image are recorded. It continues if I close my laptop, and a pipeline can start it automatically. In a notebook, cells are run in any order, and later nobody can say exactly how the model came about.

**Why:**
The question tests whether you know the difference between trying out and reliable work.

**Real-world example:**
A model performed well in a notebook. Nobody could repeat the result, because one cell had been run twice. In the job, there's only one order.

**Possible follow-up question:**
Are notebooks bad then?

**Follow-up answer:**
No. They're ideal for looking at data and trying out ideas. As soon as something is to be repeated, the code belongs in a script and in Git.

---

**Question 3: Someone suggests training an own LLM for the company. What do you say?**

**Answer:**
First, I ask what problem it's supposed to solve. If the model lacks knowledge about the company, RAG is usually the right answer, because the knowledge can then be kept up to date. If it's about style or format, first a better prompt and then fine-tuning. Training one from the beginning costs a great deal and needs an experienced team, so it makes sense only in very rare cases. For narrow tasks such as classification, a small own model can make a lot of sense.

**Why:**
Interviewers like to see whether you can stop an expensive idea in a friendly way and with reasons.

**Real-world example:**
A company wanted its own model "so that it knows our products". A RAG system with the product database was finished after four weeks and is up to date every day.

**Possible follow-up question:**
How do you recognise that fine-tuning is worthwhile?

**Follow-up answer:**
If the mistakes always have the same form, a better prompt no longer helps, and I have several hundred good examples. Before that, I define how I'll measure the improvement.

---

**Question 4: How do you prevent high SageMaker costs?**

**Answer:**
The most expensive things are those that keep running: endpoints and notebook machines. I switch on automatic shutdown for spaces, allow GPUs only in jobs and delete test endpoints automatically, for example with a scheduled Lambda function. For training, I use managed Spot with checkpoints. For endpoints with little traffic, I choose types that can go down to zero. Everything gets tags for team and project, and there's a budget alarm.

**Why:**
Costs with SageMaker are a frequent problem, and the answer shows whether you know where they arise.

**Real-world example:**
A test endpoint with a GPU ran unnoticed for three months. Nobody had called it even once after the first day.

**Possible follow-up question:**
How do you find unused endpoints?

**Follow-up answer:**
CloudWatch counts the number of calls for each endpoint. If the metric `Invocations` has been at zero for a week, I ask the owner given in the tag and then delete it.

---

## PART H: Production Notes and Troubleshooting

### What to do in real projects

- Begin with the simplest thing that works, and write down its result. Without this comparison, you don't know whether the complicated model is worth it.
- Separate accounts or at least roles for development and production.
- Limit through IAM which machine types may be started. There's a condition for this, `sagemaker:InstanceTypes`.
- Encrypt data and models with KMS if they contain sensitive information ([sub-topic 9](../topic_02_storage_compute_network/09_aws_kms.md)).
- Use "VPC only" as soon as real customer data is involved.
- Note the licence and the exact version of each open model.

### Models from the internet are code

This is a danger that many underestimate. Some model files are stored in the Python format **pickle**. When such a file is loaded, it can run any code. If you download a model from an unknown source and load it, you may be starting a foreign program with the rights of your execution role.

So take models only from well-known sources and prefer the format **safetensors**, which contains only numbers. Be careful with the option `trust_remote_code=True`. It means exactly what it says. And give the job no internet access if it doesn't need any.

### Planning quotas

For many GPU types, new accounts have a quota of zero. If you want to train on Friday and notice this on Thursday evening, you lose days. Look at the quotas at the beginning of a project. Note that there are separate values for training, endpoints and notebooks.

### When something doesn't work

| What you notice | What to check |
|---|---|
| High costs without any visible work | Running spaces and endpoints, in **all** Regions |
| Studio doesn't open | Is a pop-up blocker active? Is the user profile finished? With VPC only: are endpoints missing? |
| Files are gone after restarting | They were outside the home folder of the space |
| Good in the notebook, bad in production | Are the texts prepared in exactly the same way in both? |
| A tutorial doesn't work | Is it for SDK version 2 or for Studio Classic? |
| `pip install` hangs | No internet access in the VPC |

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. SageMaker AI accompanies a model through its whole life: preparing data, training, storing, making available and watching.
2. Its core idea is jobs that start a machine, do something and switch it off again.
3. You write in Studio on a small machine and calculate in jobs on a large one.
4. The code runs with the rights of the execution role, not with yours.
5. With Bedrock, you pay per token. With SageMaker AI, you pay for machines.
6. For narrow tasks with many examples and constant traffic, a small own model is often better and cheaper than an LLM.
7. Model Monitor and Clarify are no longer open to new customers.

**What a real AI Engineer takes away:** begin with Bedrock. Change to an own model on SageMaker AI if the task is narrow, you have examples and the numbers prove it. And always switch off what you aren't using.

---

### References

- [What is Amazon SageMaker AI?](https://docs.aws.amazon.com/sagemaker/latest/dg/whatis.html)
- [Amazon SageMaker Studio](https://docs.aws.amazon.com/sagemaker/latest/dg/studio-updated.html)
- [SageMaker JumpStart pretrained models](https://docs.aws.amazon.com/sagemaker/latest/dg/studio-jumpstart.html)
- [Managed MLflow on Amazon SageMaker AI](https://docs.aws.amazon.com/sagemaker/latest/dg/mlflow.html)
- [Amazon SageMaker Model Monitor availability change](https://docs.aws.amazon.com/sagemaker/latest/dg/model-monitor-availability-change.html)
- [Clarify availability change](https://docs.aws.amazon.com/sagemaker/latest/dg/clarify-availability-change.html)

---

**Practise:** [the exercises for Topic 7](exercises/tasks.md) cover all the sub-topics of Amazon SageMaker AI.

**Previous:** [29: Application Load Balancer and Auto Scaling](../topic_06_containers_on_aws/29_load_balancing_scaling.md) · **Next:** [31: Training Jobs, Processing Jobs, Model Deployment and Inference](31_sagemaker_workloads.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_07_sagemaker/30_sagemaker_overview.md)*
