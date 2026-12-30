# 26: Docker and Amazon ECR

**[Topic 6: Containers on AWS](../README.md#topic-6-containers-on-aws)** · **Sub-topic 26 of 42** · [All topics](../README.md) · [Exercises for Topic 6](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [25: Production RAG Architecture](../topic_05_vector_databases_and_rag/25_production_rag_aws.md) · **Next:** [27: Amazon ECS and AWS Fargate](27_ecs_fargate.md)

---

## PART A: Topic Overview

### The problem: "it works on my machine"

You've built a FastAPI service that answers questions with RAG. On your Windows laptop it works perfectly. You send the code to a colleague who uses a Mac, and it crashes because they have Python 3.11 and you have 3.13. You copy it to a Linux server, and a PDF library fails because a system package is missing. You fix that, and then the server installs a newer version of `langchain-core` than the one you tested, and the answers stop working.

The code was never the problem. The problem is everything **around** the code: the Python version, the installed packages, the system libraries, the environment variables and the start command. Your laptop has one combination, and every other computer has a different one.

**Docker** solves this by packing your code together with everything around it. The result is called an **image**. An image is a file package that contains a small Linux system, Python 3.13, your exact package versions, your code and the command that starts it. When you run an image, you get a **container**: a running process that sees only what's in the image. The same image runs in the same way on your laptop, on a colleague's Mac and on AWS.

### Image and container: the difference

This pair of words confuses many beginners, so compare it with Python. An image is like a class: it's a definition and doesn't do anything by itself. A container is like an object created from that class: it's running, it has its own memory, and you can create many of them from one image. When you stop and delete a container, the image is still there. When 500 users arrive, AWS starts ten containers from the same image.

### How a container differs from a virtual machine

An EC2 instance ([sub-topic 5](../topic_02_storage_compute_network/05_amazon_ec2.md)) is a complete virtual computer with its own operating system. It takes a minute or more to start, and its disk is many gigabytes. A container uses the Linux kernel of the machine it runs on and brings only its own files. That's why it starts in seconds and why many containers can share one machine.

### What Amazon ECR is

Your image is now on your laptop. AWS can't start it from there. You need a place to store images where AWS can find them, similar to how GitHub stores code. That place is called a **registry**. The best-known public one is Docker Hub.

**Amazon Elastic Container Registry (ECR)** is the registry inside your AWS account. It's private by default, access is controlled with IAM, images are encrypted, and it can check your images for known security problems. ECS, EKS, Lambda, SageMaker and AgentCore Runtime can all start containers from ECR.

### Why this matters for an AI Engineer

AI applications have more complicated dependencies than most other software. A typical service has an LLM framework, a vector database client, a PDF parser, perhaps OCR and an embedding model, and some of these need system libraries. The packages also change very often. If you can't fix the exact versions, your application may behave differently each time you deploy it.

You'll build containers for:

- The chat or RAG API, running on ECS ([sub-topic 27](27_ecs_fargate.md))
- Workers that read a queue and process documents ([13: SQS, SNS and EventBridge](../topic_03_serverless_applications/13_messaging_events.md))
- Lambda functions with packages above 250 MB ([sub-topic 10](../topic_03_serverless_applications/10_lambda.md))
- Agents on AgentCore Runtime ([sub-topic 19](../topic_04_bedrock/19_bedrock_agents.md))
- Training and inference containers for SageMaker ([31: SageMaker training and inference](../topic_07_sagemaker/31_sagemaker_workloads.md))
- Your own open-source model with a server such as vLLM, on GPUs ([28: EKS](28_eks.md))

---

## PART B: Important Concepts, Explained One at a Time

### 1. The Dockerfile: instructions for building the image

You describe an image in a text file called `Dockerfile`. Here's the simplest useful one for a FastAPI application:

```dockerfile
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
```

Read it line by line:

- `FROM python:3.13-slim` starts with an existing image that already has a small Linux and Python 3.13. You never start from nothing.
- `WORKDIR /app` creates a folder and works inside it from now on.
- `COPY requirements.txt .` copies one file from your computer into the image.
- `RUN pip install ...` runs a command **while building**. The installed packages become part of the image.
- `COPY . .` copies the rest of your code.
- `CMD [...]` is the command that runs **when a container starts**. It doesn't run during the build.

The difference between `RUN` and `CMD` is important. `RUN` happens once on your machine when you build the image. `CMD` happens each time a container starts.

### 2. Why `--host 0.0.0.0` is there

This detail costs nearly every beginner an hour. By default, uvicorn listens on `127.0.0.1`, which means "only accept connections from this same computer". Inside a container, "this same computer" is the container itself. Requests from outside are refused, although the logs say the server is running. `0.0.0.0` means "accept connections from anywhere", and only then can your browser or a load balancer reach it.

### 3. Layers: why the order of lines matters

Docker saves the result of each line as a **layer**, and it reuses a layer if nothing has changed. If a line changes, that layer and **all layers after it** are built again.

Look at the Dockerfile again. It copies `requirements.txt` first, installs the packages, and copies the code last. If you change one line in your code, Docker reuses the installed packages and only repeats the last copy. That takes a second.

If you wrote `COPY . .` at the top, every change in your code would make Docker install all packages again. With AI libraries, that can take several minutes each time. The rule is: put what changes rarely at the top, and what changes often at the bottom.

Layers also help when you upload. If only the last layer changed, only that layer is sent to ECR.

### 4. Image size, and why AI images become huge

A small FastAPI image is around 200 MB. If you add `torch` with its default GPU support, the image can grow by several gigabytes, even if your service only calls Bedrock and never uses `torch`.

A large image starts more slowly, because AWS must download it before the container can run. When traffic suddenly rises, your users wait for that download. A large image also costs more to store and contains more software that could have security problems.

How to keep it small:

- Install only what you use. If the model runs in Bedrock, you need `boto3` and not `torch`.
- If you need `torch` without a GPU, install the CPU version, which is much smaller.
- Use the `slim` base image and not the full one.
- Use a **multi-stage build**, which is explained next.
- Don't put models of several gigabytes into the image. Load them from S3 when the container starts, or keep them on a shared disk.

### 5. Multi-stage builds: leave the tools behind

Some packages need a compiler while they're being installed, but not when they run. A multi-stage build uses two images. The first contains the build tools and installs everything. The second starts clean and copies only the finished result:

```dockerfile
FROM python:3.13-slim AS builder
RUN python -m venv /venv
COPY requirements.txt .
RUN /venv/bin/pip install --no-cache-dir -r requirements.txt

FROM python:3.13-slim
COPY --from=builder /venv /venv
WORKDIR /app
COPY app/ app/
ENV PATH="/venv/bin:$PATH"
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
```

If a package needs a compiler, you install it only in the `builder` stage. It never reaches the final image.

```mermaid
flowchart LR
    A["stage 1<br/>compilers, caches, tools<br/>2 GB"] -->|"copy only the result"| B["stage 2<br/>Python, libraries, your code<br/>300 MB"] --> E["ECR"]
    A -.-> X["thrown away"]
```

**How to read this diagram**

There are two boxes, two images. Only one of them is delivered.

1. **Stage 1** contains everything you need for building: compilers, caches, tools. It's large, about 2 GB. The libraries are installed here.
2. The arrow "copy only the result" takes over the finished libraries.
3. **Stage 2** begins with a clean, small Python. Only the libraries and your code are added. It's about 300 MB.
4. Only stage 2 goes to ECR. Stage 1 is thrown away after building (dotted arrow).

You gain two things from it. The container starts faster, because less has to be downloaded. And it's safer: a compiler that isn't in the image can't be used by an attacker.

In the Dockerfile, you recognise the pattern by two lines with `FROM`, and by `COPY --from=builder`.

### 6. `.dockerignore`: what must never go into an image

`COPY . .` copies everything in your folder, including things you forgot about: `.git`, your virtual environment, test data and, worst of all, your `.env` file with secrets. Anyone who can download the image can read these files. Deleting them in a later line doesn't help, because they still exist in the earlier layer.

A `.dockerignore` file lists what Docker should leave out:

```text
.git
.venv
__pycache__
.env
*.pem
data/
tests/
```

Create this file before you build your first image.

### 7. Secrets and settings: give them to the container, not to the image

An image should be the same for test and production. What's different is the configuration: table names, model IDs, the log level. You pass these as **environment variables** when the container starts.

Secrets such as database passwords come from Secrets Manager ([sub-topic 8](../topic_02_storage_compute_network/08_secrets_manager.md)) when the container starts. Access to AWS services comes from an IAM role. There should never be an access key in an image, in a Dockerfile or in an environment variable that you typed by hand.

### 8. Processor types: amd64 and arm64

Computers use different processor families. Most Windows laptops use **amd64** (also called x86_64). Newer Macs and AWS Graviton use **arm64**. An image built for one doesn't run on the other. The error message is short and famous: `exec format error`.

Decide which one your AWS service uses and build for exactly that:

```shell
docker build --platform linux/arm64 -t rag-api .
```

Graviton is usually cheaper for the same work, and nearly all Python packages support it. Building an arm64 image on an amd64 laptop works, but it's slow, because Docker must imitate the other processor. In a CI pipeline, you use a machine of the right type.

### 9. Tags and digests: which version is running?

An image has a name and a **tag**, such as `rag-api:1.4.2`. A tag is only a label, and it can be moved to a different image. The tag `latest` isn't special and doesn't mean "newest". It's what you get when you don't give a tag.

This becomes a problem in production. You deploy `rag-api:latest`. A week later someone pushes a new image with the same tag. At night, AWS replaces a container, downloads `latest`, and gets the new version. Now two versions run at the same time, and nobody deployed anything.

The solution is to give each image a unique tag, usually the Git commit, such as `rag-api:3f9c2ab`. Then you know exactly which code is running. In ECR, you can turn on **tag immutability**, which refuses a push if the tag already exists.

Every image also has a **digest**, a long value such as `sha256:9b2c...` that is calculated from the content. It can never point to anything else.

```text
Monday     rag-api:latest ---> sha256:9b2c
Next week  rag-api:latest ---> sha256:41fe          the same name, another image

sha256:9b2c  is always exactly the image from Monday
rag-api:3f9c2ab      always the same one too, if tag immutability is on
```

**How to read this diagram**

On the left is the name (tag), on the right the actual content (digest). The arrow says what the name points to.

1. **Monday:** `rag-api:latest` points to the image `9b2c`.
2. **Next week:** somebody has pushed a new image with the same name. Now `rag-api:latest` points to `41fe`. The name is the same, but the content is a different one.
3. If a container is replaced at night, it gets the new image, although nobody has deployed anything.

The two lines at the bottom show the solution. The **digest** is calculated from the content. It can never mean anything else. And a tag with the **Git commit** is just as reliable, if you've turned on tag immutability in ECR.

**Remember:** `latest` doesn't mean "the newest", but "somebody didn't write a tag". Never use it in production.

### 10. The parts of ECR

A **registry** belongs to your account and Region. Its address looks like `123456789012.dkr.ecr.ap-south-1.amazonaws.com`. Inside it, you create one **repository** for each application, for example `rag-api` and `ingest-worker`. A repository contains the different versions of one image.

To push or pull, Docker needs to log in. You don't create a password. The AWS CLI gives you a temporary one that's valid for 12 hours, based on your IAM permissions.

### 11. Scanning: finding known security problems

Your image contains hundreds of packages that you didn't write. When a security problem is found in one of them, it gets a public number called a **CVE**. ECR can compare your image with the list of known CVEs.

- **Basic scanning** checks the operating system packages, on push or when you ask.
- **Enhanced scanning** uses Amazon Inspector. It also checks Python packages, and it keeps checking after the push. An image that was fine in June can have a serious problem in July without any change on your side, so this matters.

For AI applications, enhanced scanning is worth its price, because most of your risk is in Python packages.

### 12. Lifecycle policies: cleaning up automatically

If each commit creates an image of 800 MB, and your team makes 20 commits a day, you collect about 16 GB per day. ECR charges for storage, so the cost slowly grows without anyone noticing.

A **lifecycle policy** deletes or archives old images automatically, for example "keep the newest 30" or "remove images without a tag after 7 days". Use the preview before you turn it on. Don't delete an image that's still running somewhere, because AWS needs it when it replaces a container.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: From your code to a running container

```mermaid
flowchart LR
    C["Your code<br/>Dockerfile<br/>requirements.txt"] -->|"docker build"| I["Image<br/>rag-api:3f9c2ab"]
    I -->|"docker push"| E["Amazon ECR"]
    E --> S["Scan for known<br/>security problems"]
    E -->|"pull"| F["ECS Fargate"]
    E -->|"pull"| L["Lambda"]
    E -->|"pull"| K["EKS / SageMaker / AgentCore"]
```

**How to read this diagram**

Follow your code from left to right.

1. In your folder are the code, the `Dockerfile` and the `requirements.txt`.
2. `docker build` turns them into an **image**. It gets a name with the Git commit, `rag-api:3f9c2ab`. So you know later exactly which code is in it.
3. `docker push` uploads it to Amazon **ECR**, the storage place for images.
4. There, it's scanned for known security problems.
5. The three arrows with "pull" show who fetches it: ECS Fargate, Lambda, or EKS and SageMaker.

All of them fetch the **same** image. You build once and use it everywhere. If you built it again for each environment, you'd be testing one thing and running another, because a library could've changed in the meantime.

Official reference: [Scan images for software vulnerabilities in Amazon ECR](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-scanning.html)

### Diagram 2: Layers, and what is built again after a code change

```mermaid
flowchart TB
    A["Layer 1: python:3.13-slim"] --> B["Layer 2: requirements.txt"]
    B --> C["Layer 3: installed packages"]
    C --> D["Layer 4: your code"]
    X["You change main.py"] -.->|"only this layer<br/>is built again"| D
    Y["You change requirements.txt"] -.->|"layers 2, 3 and 4<br/>are built again"| B
```

**How to read this diagram**

On the left are the layers of an image, stacked in the order of the lines in the Dockerfile. The dotted arrows show what a change does.

1. **You change `main.py`:** only layer 4 is built again. Docker takes the first three from the cache. That takes seconds.
2. **You change `requirements.txt`:** layer 2 is new, and so everything after it has to be built again too. The packages are installed again, and that takes minutes.

The rule behind it: a change makes everything that comes after it new.

So the order in the Dockerfile matters. Put what changes rarely at the top and what changes often at the bottom. If you copied your code **before** installing the packages, every small change in the code would install all the packages again.

---

## PART D: AI Engineering Use Case

### The business problem

Your team runs a document assistant with three parts: an API that answers questions, a worker that processes new PDFs, and a nightly evaluation. Today, all of it runs on one EC2 instance. To deploy, someone logs in, runs `git pull` and `pip install`, and restarts the service. Last month, a deployment installed a new version of a PDF library. Tables were read incorrectly for four days before anyone noticed. Nobody could say which version had been running before.

### What the team does

**One repository, three images?** The API needs a web server. The worker needs PDF and OCR libraries that take 900 MB. The evaluation needs a test framework. If all three share one image, the API would carry 900 MB of OCR software that it never uses and start slowly. So the team creates two images: a small one for the API and a larger one for the worker. The evaluation uses the API image with a different start command, because it must test exactly the code that answers users.

**Fixing all versions.** `requirements.txt` with lines such as `langchain-aws` isn't enough, because it installs whatever is newest today. The team uses a **lock file**, which lists the exact version of every package, including packages that other packages need. Now a build today and a build in three months give the same result.

**One image through all stages.** The pipeline builds the image once and tags it with the Git commit. The test environment runs this image. If the tests pass, production gets **the same image**, not a new build. What was tested is what runs.

**Going back.** Every deployment is recorded with its image tag. When a problem appears, they deploy the previous tag. It's still in ECR, and it takes minutes, not four days.

```mermaid
flowchart LR
    G["Git commit 3f9c2ab"] --> B["CI builds rag-api:3f9c2ab"]
    B --> E["ECR"]
    E --> T["Test environment<br/>+ evaluation set"]
    T -->|"passed"| P["Production<br/>same image"]
    P -->|"problem?"| R["Deploy the previous tag"]
```

**How to read this diagram**

Follow a commit from left to right.

1. A developer makes the commit `3f9c2ab`.
2. The CI builds an image from it and gives it the same name.
3. It goes to ECR and from there into the test environment. The evaluation set runs there.
4. **Passed:** exactly the same image goes into production. It isn't built again.
5. **A problem in production?** Then you deploy the previous tag. That image is still in ECR, so it only takes a minute.

The whole picture only works because each image has its own unchangeable name. With `latest`, you couldn't go back, because you wouldn't know which image was there before.

### What can go wrong

| Problem | How you notice | What helps |
|---|---|---|
| A base image tag gets new content | The build changes without a change in Git | Use the digest in `FROM`, and update it on purpose |
| A secret was copied into an image | A security scan, or worse, a stranger | Change the secret immediately. Deleting the image isn't enough |
| A serious CVE in a Python package | Enhanced scanning sends an event | Update the lock file, build, test, deploy |
| The lifecycle policy deleted a running version | New containers fail with `CannotPullContainerError` | Keep enough versions, and preview the rules |

---

## PART E: Integration with AI Engineering Technologies

### A production-ready image for a RAG API

The folder:

```text
rag-api/
├── Dockerfile
├── .dockerignore
├── requirements.txt      # exact versions
└── app/
    ├── __init__.py
    └── main.py
```

The application:

```python
# app/main.py
import os

import boto3
from fastapi import FastAPI, HTTPException
from botocore.exceptions import ClientError
from pydantic import BaseModel, Field

app = FastAPI()
bedrock = boto3.client("bedrock-runtime", region_name=os.environ.get("AWS_REGION", "ap-south-1"))
MODEL_ID = os.environ.get("MODEL_ID", "")


class Question(BaseModel):
    text: str = Field(min_length=1, max_length=2000)


@app.get("/health")
def health():
    # Only says "this container is alive". It doesn't call Bedrock on purpose, see sub-topic 29.
    return {"status": "ok", "version": os.environ.get("APP_VERSION", "dev")}


@app.post("/ask")
def ask(question: Question):
    try:
        response = bedrock.converse(
            modelId=MODEL_ID,
            messages=[{"role": "user", "content": [{"text": question.text}]}],
            inferenceConfig={"maxTokens": 500},
        )
    except ClientError as error:
        raise HTTPException(502, "The model could not answer") from error
    blocks = response["output"]["message"]["content"]
    return {"answer": "".join(b["text"] for b in blocks if "text" in b)}
```

**Read more:** [29: Load balancing and scaling](29_load_balancing_scaling.md)

The Dockerfile:

```dockerfile
FROM python:3.13-slim AS builder
RUN python -m venv /venv
COPY requirements.txt .
RUN /venv/bin/pip install --no-cache-dir -r requirements.txt

FROM python:3.13-slim
# Print logs immediately, and don't write .pyc files
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PATH="/venv/bin:$PATH"
# Run as a normal user, not as root
RUN useradd --create-home --uid 10001 appuser
WORKDIR /app
COPY --from=builder /venv /venv
COPY app/ app/
# The commit is given during the build, so /health can show it
ARG APP_VERSION=dev
ENV APP_VERSION=$APP_VERSION
USER appuser
EXPOSE 8080
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
```

Three details make this suitable for production:

- `PYTHONUNBUFFERED=1` sends each log line out immediately. Without it, the last lines before a crash can be lost, and they're the ones you need.
- `USER appuser` means the application doesn't run as root. If an attacker gets into your process, they can do less.
- `CMD` uses the form with square brackets. Your server then receives the stop signal directly and can finish running requests before it closes. This matters when a user is in the middle of a streamed answer.

`EXPOSE` is only documentation. It doesn't open a port.

### Local development with several containers

Your application may need a vector database while you develop. With **Docker Compose**, you describe both and start them together:

```yaml
# compose.yaml
services:
  api:
    build: .
    ports: ["8080:8080"]
    environment:
      MODEL_ID: ${MODEL_ID}
      AWS_REGION: ap-south-1
      AWS_PROFILE: learn
      DATABASE_URL: postgresql://postgres:localonly@db:5432/rag
    volumes:
      - ${USERPROFILE}/.aws:/home/appuser/.aws   # lets the container use your login, only on your laptop
    depends_on: [db]
  db:
    image: pgvector/pgvector:pg17
    environment: {POSTGRES_PASSWORD: localonly}
    ports: ["5432:5432"]
```

On Mac and Linux, write `${HOME}/.aws` instead of `${USERPROFILE}/.aws`. Your login from [0: Set up your AWS account](../topic_01_foundations_and_iam/00_set_up_aws.md) is in this folder, and boto3 in the container finds it there. For the login with `aws login`, the image also needs `boto3[crt]`.

Inside Compose, containers find each other by name. That's why the address of the database is `db` and not `localhost`. From inside the `api` container, `localhost` is the `api` container itself. On AWS, the managed database replaces `db`, and you only change `DATABASE_URL`.

### LangChain and LangGraph

Install the small packages, such as `langchain-core`, `langchain-aws` and `langgraph`, and not everything. These libraries change quickly, so exact versions in a lock file matter even more here. A LangGraph service in a container shouldn't keep conversation state in memory, because the next request may reach another container. Store it in DynamoDB or PostgreSQL ([sub-topic 12](../topic_03_serverless_applications/12_dynamodb.md)).

### Other AWS services that use your image

- **Lambda** needs an image that follows its rules. Start from `public.ecr.aws/lambda/python:3.13` ([sub-topic 10](../topic_03_serverless_applications/10_lambda.md)). A normal web image doesn't work there without the Lambda Web Adapter.
- **AgentCore Runtime** expects an arm64 image with certain endpoints. The AgentCore tools create the Dockerfile for you.
- **SageMaker** expects a server on port 8080 with `/ping` and `/invocations` ([31: SageMaker training and inference](../topic_07_sagemaker/31_sagemaker_workloads.md)).

---

## PART F: Practical Implementation

> **Cost:** ECR charges for stored gigabytes per month. One small image costs a few rupees at most. Basic scanning has no extra charge. Enhanced scanning is charged per image.

### Step 1: Build and run on your laptop

Install Docker Desktop and create the files from [Part E](#part-e-integration-with-ai-engineering-technologies). In `requirements.txt`, put `fastapi`, `uvicorn` and `boto3` with the exact versions that you've tested. `pip freeze` in a clean virtual environment shows you these versions.

```shell
docker build -t rag-api:dev .
docker run --rm -p 8080:8080 rag-api:dev
```

`-p 8080:8080` connects port 8080 of your laptop with port 8080 of the container. The first number is your laptop. Open `http://localhost:8080/health`. You'll see the status. `/ask` doesn't work yet, because the container has no AWS login, and that's correct.

### Step 2: See the layers with your own eyes

Change the text in `/health` and build again. Look at the output: most lines say `CACHED`. Now add an empty line to `requirements.txt` and build again. The packages are installed again. You've just seen Diagram 2.

Then look at the sizes:

```shell
docker images rag-api
docker history rag-api:dev
```

`docker history` shows how much each line added. When an image is too large, start here.

### Step 3: Create the ECR repository

```shell
aws ecr create-repository --repository-name rag-api --image-tag-mutability IMMUTABLE --image-scanning-configuration scanOnPush=true --profile learn
```

### Step 4: Log in, tag and push

You need the address of your registry and a tag several times, so save both in variables. This is the only part that looks different on Windows.

**Windows (PowerShell):**

```powershell
$REGISTRY = "YOUR_ACCOUNT_ID.dkr.ecr.ap-south-1.amazonaws.com"
$TAG = git rev-parse --short HEAD
```

**Mac and Linux:**

```bash
REGISTRY=YOUR_ACCOUNT_ID.dkr.ecr.ap-south-1.amazonaws.com
TAG=$(git rev-parse --short HEAD)
```

The commands themselves are the same everywhere:

```shell
aws ecr get-login-password --profile learn | docker login --username AWS --password-stdin $REGISTRY
docker build --platform linux/amd64 --build-arg APP_VERSION=$TAG -t "$REGISTRY/rag-api:$TAG" .
docker push "$REGISTRY/rag-api:$TAG"
```

The image name contains the address of the registry. That's how Docker knows where to send it. Push the same tag a second time after changing something: ECR refuses, because the tag is immutable. That's the protection you wanted.

### Step 5: Look at the scan result

```shell
aws ecr describe-image-scan-findings --repository-name rag-api --image-id imageTag=$TAG --query "imageScanFindings.findingSeverityCounts" --profile learn
```

Don't be shocked if there are findings. Most images have some. First ask whether a fix exists, and then whether your application uses that package at all. Often the solution is a newer base image and a new build.

### Step 6: Add a lifecycle policy

Create a file called `lifecycle.json` with two rules. The first one removes images without a tag after 7 days, and the second one keeps the newest 30 images:

```json
{
  "rules": [
    {
      "rulePriority": 1,
      "description": "Remove untagged images after 7 days",
      "selection": {"tagStatus": "untagged", "countType": "sinceImagePushed", "countUnit": "days", "countNumber": 7},
      "action": {"type": "expire"}
    },
    {
      "rulePriority": 2,
      "description": "Keep the newest 30 images",
      "selection": {"tagStatus": "any", "countType": "imageCountMoreThan", "countNumber": 30},
      "action": {"type": "expire"}
    }
  ]
}
```

Then give the rules to the repository:

```shell
aws ecr put-lifecycle-policy --repository-name rag-api --lifecycle-policy-text file://lifecycle.json --profile learn
```

### Step 7: Permissions

The pipeline that pushes images needs `ecr:GetAuthorizationToken` plus the upload actions on this one repository. A service that only runs the image needs to pull. For ECS, the AWS managed policy `AmazonECSTaskExecutionRolePolicy` covers this. To let another AWS account use your image, for example production, you add a **repository policy**.

### Step 8: Network setup

Containers in private subnets must reach ECR. Without a NAT gateway you need three endpoints: `ecr.api`, `ecr.dkr`, and a gateway endpoint for S3. The last one is often forgotten. ECR stores the layers in S3, so the login works and then the download fails.

### Step 9: Errors you will see and what they mean

| Error | What it means | What to do |
|---|---|---|
| `exec format error` | The image was built for another processor type | Build with the right `--platform` |
| `no basic auth credentials` or `denied: Your authorization token has expired` | You aren't logged in to ECR, or 12 hours have passed | Run the login command again, and check the Region |
| `name unknown: The repository ... does not exist` | The repository hasn't been created, or the Region is wrong | Create it first |
| `ImageTagAlreadyExistsException` | The tag exists and is immutable | Use a new tag |
| The browser shows nothing, but the logs look fine | The server listens on `127.0.0.1`, or `-p` is missing | Use `--host 0.0.0.0` and check the port mapping |
| `ModuleNotFoundError` only in the container | The package is installed on your laptop but isn't in `requirements.txt` | Add it. This is exactly the kind of problem Docker makes visible |
| `Killed` or exit code 137 | The container used more memory than allowed | Give it more memory, or load less at once |

### Step 10: Cleanup

```shell
aws ecr delete-repository --repository-name rag-api --force --profile learn
docker system prune
```

`--force` also deletes the images in the repository. `docker system prune` removes unused data on your laptop, and it asks before it does so. Keep the repository if you want to continue with [27: ECS and Fargate](27_ecs_fargate.md).

### Development versus production

| In development | In production |
|---|---|
| Built on your laptop | Built by a CI pipeline from a Git commit |
| Tag `dev` | Unique, immutable tag for each commit |
| Your AWS login is shared with the container | An IAM role for the container |
| Any base image | Approved base images that are updated regularly |
| Findings are ignored | A serious finding with an available fix stops the deployment |

---

## PART G: Interview Preparation

**Question 1: Why do you use Docker for AI applications?**

**Answer:**
AI applications depend on many packages that change quickly, and some need system libraries. Docker packs the code, the Python version, the exact package versions and the libraries into one image, so the same thing runs on my laptop, in the test environment and in production. It also makes deployments and rollbacks simple, because each version is one image with its own tag. And the same image format works for ECS, EKS, Lambda, SageMaker and AgentCore.

**Why:**
A basic question. Interviewers want a reason from practice and not a definition.

**Real-world example:**
A PDF library gets an update that reads tables differently. With a lock file and an image, production keeps the tested version until the team updates it on purpose.

**Possible follow-up question:**
What's the difference between an image and a container?

**Follow-up answer:**
An image is the fixed package. A container is a running process started from it. I can start many containers from one image, and changes inside one container don't change the image.

---

**Question 2: Your image is 6 GB and starts slowly. How do you make it smaller?**

**Answer:**
First I look at `docker history` to see which layers are large. In AI projects, it's often `torch` with GPU support, even though the service only calls a model API. I remove packages that aren't used, or install the CPU version. I use a slim base image and a multi-stage build, so compilers and caches stay out of the final image. I add a `.dockerignore`, because test data often gets in by mistake. If the image contains model files, I move them to S3 or a shared disk.

**Why:**
Large images slow down scaling and deployments, and this is a very common problem in AI teams.

**Real-world example:**
A service that only calls Bedrock has `sentence-transformers` in its requirements from an early experiment. That brings in `torch`. Removing one line removes several gigabytes.

**Possible follow-up question:**
Why does the order of commands in a Dockerfile matter?

**Follow-up answer:**
Docker reuses layers until the first one that changed. If I copy the requirements and install the packages before I copy the code, a code change doesn't cause a new installation. That turns a build of several minutes into a few seconds.

---

**Question 3: Why shouldn't you deploy the `latest` tag?**

**Answer:**
Because `latest` can point to a different image tomorrow. If a container restarts, it may start with a different version from the others, and I can't say which code is running. I tag images with the Git commit and turn on immutable tags in ECR. A rollback is then simply deploying the previous tag.

**Why:**
It shows whether you've thought about operating a system and not only about building it.

**Real-world example:**
Two of six containers are replaced at night and load a newer `latest`. A third of the users see different answers, and no deployment is recorded.

**Possible follow-up question:**
What's even more exact than a tag?

**Follow-up answer:**
The digest. It's calculated from the content of the image, so it always refers to exactly the same image.

---

**Question 4: How do you handle secrets and security in container images?**

**Answer:**
There are no secrets in the image, because everyone who can pull it can read every layer, even if a later layer deletes the file. AWS access comes from an IAM role, and other secrets come from Secrets Manager when the container starts. I use a `.dockerignore`, so `.env` files don't get in. The process runs as a normal user and not as root. In ECR, I use enhanced scanning, because it also finds problems in Python packages and keeps checking after the push. I build images again regularly, even without code changes, to get security updates in the base image.

**Why:**
Secrets in images are a common cause of real security incidents.

**Real-world example:**
A developer copies `.env` into an image and removes it two lines later. The file is still in the earlier layer, and anyone can extract it.

**Possible follow-up question:**
You find a leaked API key in an image that was pushed last month. What do you do first?

**Follow-up answer:**
I make the key invalid and create a new one, because I must assume that it was copied. After that I check the logs for misuse, delete the affected images, and add a check to the pipeline that searches for secrets.

---

## PART H: Production Notes and Troubleshooting

### What production teams do

They build images only in the pipeline, never on a laptop. They keep one well-tested base image for all Python services, so a security update is made in one place. They rebuild every week, even without code changes. They start each new image once in the pipeline and call `/health` before pushing it, which finds missing packages within seconds.

### Finding a problem in a container that won't start

1. Run the image on your laptop with the same environment variables. Most errors appear there too.
2. Read the first error in the log, not the last. Later errors are often consequences.
3. Start a shell in the image and look around: `docker run --rm -it --entrypoint sh rag-api:dev`. Are the files where you expect them? Does `python -c "import app.main"` work?
4. If it works locally but not on AWS, the cause is almost always one of four things: processor type, IAM permissions, a missing environment variable or the network.

### Models inside images

Many teams ask whether they should put an open-source model into the image. For a small model of a few hundred megabytes, it's fine and simple. For 15 GB, each deployment and each new container would have to download 15 GB, even if only one line of code changed. Keep the model separate, load it from S3 when the container starts, and give it its own version number.

### Cost

Storage is the only direct cost, and lifecycle policies keep it low. Pulling images within the same Region has no transfer charge. If you pull through a NAT gateway, you pay for each gigabyte that goes through it, and with large images and frequent scaling, this can be more than the storage. VPC endpoints for ECR and S3 avoid it.

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. Docker packs your code with everything around it, so it behaves the same everywhere. An image is the package, and a container is a running copy.
2. `RUN` happens while building, and `CMD` happens when a container starts.
3. Docker reuses layers until something changes. Install packages first and copy the code last.
4. A server in a container must listen on `0.0.0.0`.
5. Secrets never belong in an image, because every layer can be read.
6. Give each image a unique tag based on the commit, and don't deploy `latest`.
7. ECR stores your images privately, scans them, and can clean up old ones.
8. An image must match the processor type of the machine that runs it.

**What a real AI Engineer takes away:** build one image per commit, test it, and run exactly that image in production. This one habit removes a whole group of deployment problems.

---

### References

- [Scan images for software vulnerabilities in Amazon ECR](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-scanning.html)
- [Preventing image tags from being overwritten](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-tag-mutability.html)
- [Lifecycle policies in Amazon ECR](https://docs.aws.amazon.com/AmazonECR/latest/userguide/LifecyclePolicies.html)

---

**Practise:** [the exercises for Topic 6](exercises/tasks.md) cover all the sub-topics of Containers on AWS.

**Previous:** [25: Production RAG Architecture](../topic_05_vector_databases_and_rag/25_production_rag_aws.md) · **Next:** [27: Amazon ECS and AWS Fargate](27_ecs_fargate.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_06_containers_on_aws/26_docker_ecr.md)*
