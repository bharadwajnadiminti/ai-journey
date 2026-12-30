# 2: IAM: Users, Roles, Policies and Permissions

**[Topic 1: Foundations and access](../README.md#topic-1-foundations-and-access)** · **Sub-topic 2 of 42** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md)

**Previous:** [1: AWS Global Infrastructure: Regions, Availability Zones and Edge Locations](01_global_infrastructure.md) · **Next:** [3: Identity-Based vs Resource-Based Policies](03_iam_policy_types.md)

---

## PART A: Topic Overview

### What IAM is, explained from scratch

You've written a small Python script that sends a question to an LLM in Amazon Bedrock and prints the answer. You run it on your laptop. Between your laptop and the model, something has to answer two questions: **who is sending this request**, and **is that person or program allowed to do it?**

The service that answers these questions is **AWS Identity and Access Management**, or **IAM**. It checks every request that reaches AWS. It doesn't matter whether you click a button in the AWS website, type a command in your terminal, or run Python code. Each of these becomes a request to AWS, and IAM looks at each one before anything happens. If IAM says no, the request stops there, and you get an error called `AccessDenied`.

The two questions have names that you'll hear in every interview:

- **Authentication** means proving who you are. You do it when you type a password and a code from your phone. Your Python code does it by adding a signature to each request.
- **Authorisation** means deciding what you're allowed to do. You may be successfully logged in and still not be allowed to delete a database.

Beginners often mix them up when something fails. If your login has expired, that's an authentication problem, and you need to log in again. If you get `AccessDenied`, AWS knows exactly who you are, and you don't have the permission. Logging in again won't help.

### Why an AI Engineer needs this on the first day

Think about a RAG application on AWS. It isn't one program. It's several programs that call AWS services:

- A Lambda function reads PDF files from an S3 bucket.
- The same function calls Bedrock to turn the text into embeddings.
- It writes the embeddings into a vector database.
- An API running in a container calls Bedrock to generate answers.
- An agent calls tools that read customer data from a database.

Each of these actions is a request, and IAM must allow each one. This is why the most common error in your first weeks on AWS will be `AccessDeniedException`. You'll write correct code, and it won't work, because the program isn't allowed to do what you asked.

There's an opposite mistake, and it's more dangerous. To make the error go away, many people give the program permission to do **everything**. The application works, and nobody notices the problem. Now imagine that this program is an AI agent, and a user writes a message that tricks the model into calling the wrong tool. If the agent can only read one table, little can happen. If it has full access, it could delete your data.

This leads to the idea that you'll use for the rest of this course: give each program only the permissions it needs for its job. This is called **least privilege**.

### What it was like without it

Suppose a team of five shares one login for their AWS account, and the access key is written in the Python code. Several things go wrong sooner or later:

- Someone uploads the code to a public GitHub repository. Automated programs find AWS keys there within minutes. A stranger starts expensive servers on the team's account.
- A production database is deleted. The log shows only the shared login, so nobody knows who did it.
- One person leaves the company. The password must be changed for everyone, and all programs that use the key stop working.

IAM solves these problems. Each person gets their own identity. Programs get temporary access without a stored key. Each action is recorded with the name of the person or program that did it.

### Which kind of identity for which situation

You'll see four ways of giving access, and the right one depends on **who** needs it:

**You and your colleagues** sign in through **IAM Identity Center**. It gives you one login page, and after signing in you get access that expires after some hours. You've used this if you've ever typed `aws sso login`.

**Your code running on AWS**, for example in Lambda or a container, uses an **IAM role**. This is the most important idea in this topic, and [Part B](#part-b-important-concepts-explained-one-at-a-time) explains it slowly.

**Code running outside AWS**, for example a GitHub Actions pipeline, can also use a role, by proving its identity with a token from GitHub.

**The customers of your application** aren't IAM's business at all. If 10,000 people log in to your chatbot, you don't create 10,000 IAM users. You use Amazon Cognito or a similar login service. IAM is for the people and programs that build and run the system, not for those who use the product.

### What it costs and where its limits are

IAM is free. It works for your whole account, in all Regions at once. Its main difficulty is that permissions are written in JSON. A small mistake, such as a missing `/*`, leads to an error that takes an hour to find. By the end of this topic, you'll know the usual mistakes.

---

## PART B: Important Concepts, Explained One at a Time

### 1. The root user: the login you should almost never use

When you create an AWS account, you do it with an email address and a password. That login is the **root user**. It can do everything, including closing the account, and no permission rule inside the account can limit it.

Because it's so powerful, you protect it and then leave it alone. Turn on multi-factor authentication (MFA), don't create any access keys for it, and use it only for the few tasks that require it, such as changing the account's email. For daily work, you use a separate identity.

### 2. IAM users: a permanent identity

An **IAM user** is an identity that you create inside the account. It can have a password for the website and an **access key** for code. An access key consists of two pieces of text, an ID and a secret. Any program that has both can act as that user.

The problem is the word **permanent**. The key works today, next month and next year, until someone deletes it. If it's copied into a notebook, a Docker image or a chat message, it still works there. Nearly all stories about surprise AWS bills begin with a leaked access key.

For this reason, you'll rarely create IAM users today. You need to understand them because older companies still have many, and because interviewers ask about them.

A **group** is a list of users. If you give a permission to the group `data-scientists`, all its members have it. That's easier than changing ten users one by one.

### 3. IAM roles: access without a permanent key

A **role** is also an identity with permissions, but nobody owns it, and it has no password and no permanent key. Someone who's trusted can **take on** the role for a limited time. AWS calls this **assuming a role**.

Here is what happens when your Lambda function uses a role:

1. You create a role called `rag-lambda-role` and give it permission to read one S3 bucket and call one model.
2. You connect it to your Lambda function.
3. When the function starts, the Lambda service asks AWS: "I'd like to use this role." The service that answers is called **STS** (Security Token Service).
4. STS returns temporary credentials: an ID, a secret and a session token. They stop working after some time.
5. Your Python code calls `boto3.client("s3")`. boto3 finds these temporary credentials by itself and uses them.

Look at what you **didn't** do. You didn't create a key, copy it, store it or hide it. There's nothing in your code that could leak. Before the credentials expire, AWS replaces them, and your code doesn't notice.

That's why the rule in professional teams is: **people use Identity Center, programs use roles, and an IAM user with an access key needs a good reason.**

### 4. The two sides of a role

A role has two different documents, and confusing them causes many errors.

The **trust policy** answers: "Who may use this role?" For a Lambda function, it says that the Lambda service may:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": { "Service": "lambda.amazonaws.com" },
      "Action": "sts:AssumeRole"
    }
  ]
}
```

The **permissions policy** answers: "What may the role do once someone is using it?"

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ReadRagDocuments",
      "Effect": "Allow",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::acme-rag-docs/*"
    },
    {
      "Sid": "CallOneModel",
      "Effect": "Allow",
      "Action": "bedrock:InvokeModel",
      "Resource": "arn:aws:bedrock:ap-south-1::foundation-model/amazon.titan-embed-text-v2:0"
    }
  ]
}
```

If the trust policy is wrong, your function can't start using the role at all. If the permissions policy is wrong, the function starts, and a particular call fails. When you see an error, this tells you which document to open.

```mermaid
flowchart LR
    T["trust policy<br/>WHO may use the role?<br/>lambda.amazonaws.com"] --> R["role"]
    R --> P["permission policy<br/>WHAT may it do?<br/>read one bucket, call one model"]
```

**How to read this diagram**

Read it from left to right. The role is in the middle, and it has one question on each side.

1. **Left, the trust policy: who may use this role?** Here it's `lambda.amazonaws.com`, so the Lambda service may put it on. An EC2 server or a person can't.
2. **Right, the permission policy: what may somebody do who's wearing it?** Here: read one bucket and call one model. Nothing else.

Think of the usual mistakes, because they fit the two sides:

- The function can't even be started with the role: look on the **left**.
- The function runs, but a call ends with `AccessDenied`: look on the **right**.

### 5. How to read a policy

A **policy** is a JSON document with rules. Read the second example above aloud as sentences:

"**Allow** the action **read an object from S3**, on **every object in the bucket acme-rag-docs**. **Allow** the action **call a model**, on **this one Titan embedding model**."

Every rule has the same parts:

- `Effect` is either `Allow` or `Deny`.
- `Action` is the operation, written as service, colon, operation: `s3:GetObject`. A star means "all", so `s3:*` is everything you can do in S3.
- `Resource` says on which thing. AWS gives each thing a unique address called an **ARN** (Amazon Resource Name).
- `Condition` is optional and adds an extra requirement, for example "only if the request comes from our office network" or "only in the Mumbai Region".
- `Sid` is only a label for humans.
- `Version` is always `"2012-10-17"`. It isn't the date of your policy. It's the version of the policy language, and you copy it as it is.

### 6. The `/*` that everyone forgets

These two addresses look almost the same and mean different things:

- `arn:aws:s3:::acme-rag-docs` is the **bucket itself**.
- `arn:aws:s3:::acme-rag-docs/*` is **the files inside the bucket**.

Listing the files is an action on the bucket. Reading a file is an action on the file. If your code lists files successfully and then fails to read one, you most likely wrote the first address for both. You need one rule with `s3:ListBucket` on the bucket, and another with `s3:GetObject` on `bucket/*`.

### 7. How IAM decides: three rules

When a request arrives, IAM collects all policies that apply and decides with three rules:

1. **The starting answer is no.** If no policy mentions an action, it's forbidden.
2. **An Allow changes the answer to yes.**
3. **A Deny always wins.** If ten policies allow something and one denies it, it's denied.

The third rule is what makes company-wide safety possible. The security team can write "deny everything outside the India Regions" once. After that, no developer can go around it by giving themselves more permissions.

Remember the difference between "not allowed" and "denied". If a permission is simply missing, you add it. If there's an explicit Deny somewhere, adding another Allow does nothing. You have to find the Deny, and it's often in a place you can't change yourself ([3: IAM policy types](03_iam_policy_types.md)).

```mermaid
flowchart LR
    A["request"] --> B{"is there<br/>a Deny?"}
    B -->|"yes"| N["no, final"]
    B -->|"no"| C{"is there<br/>an Allow?"}
    C -->|"yes"| Y["yes"]
    C -->|"no"| N2["no<br/>add a permission"]
```

**How to read this diagram**

The diamonds are questions that IAM asks in exactly this order, for every single request.

1. **Is there a Deny anywhere?** If yes, it's over immediately. No Allow can change that, however many there are.
2. **Is there an Allow?** If yes, the request goes through.
3. **Neither of them?** Then the answer is also no. In AWS, everything that nobody has allowed is forbidden.

**Example:** your role has an Allow for `s3:GetObject`, and a company-wide rule has a Deny for everything outside Mumbai. You read a bucket in Virginia. IAM finds the Deny at the first question and stops. The Allow isn't looked at any more.

**Remember:** "no" at the bottom is repaired by adding a permission. "No" at the top isn't. There, you have to find the Deny.

### 8. How your Python code finds its credentials

You write the same line everywhere:

```python
bedrock = boto3.client("bedrock-runtime")
```

On your laptop it uses your login. In Lambda it uses the role. How? boto3 looks in several places in a fixed order and takes the first credentials it finds: values written directly in the code, then environment variables, then the files in your `.aws` folder with your SSO login, and finally the special address where containers and servers get their role's credentials.

This explains a strange problem. Suppose you once set `AWS_ACCESS_KEY_ID` as an environment variable on your laptop and forgot about it. You log in with SSO, but boto3 still uses the old key, because environment variables come first. When you're not sure who you are, ask AWS:

```powershell
aws sts get-caller-identity --profile learn
```

This command always works and tells you which identity you're using. Make it your first step whenever a permission problem confuses you.

### 9. Where the role is attached for each service

The idea is the same for all services that run code. Only the place where you set it differs:

- **Lambda** has an **execution role**.
- **EC2** has an **instance profile**, which is a small wrapper around a role.
- **SageMaker** has an execution role for each job, notebook or endpoint.
- **ECS**, the container service, has **two** roles. The **task role** is for your code, for example to call Bedrock. The **task execution role** is for ECS itself, to download your image and write logs. If your container starts but can't call Bedrock, the permission is missing in the task role. If the container doesn't start because the image can't be downloaded, look at the execution role.
- **Kubernetes (EKS)** connects a role to a pod.

### 10. Ready-made policies and your own

AWS offers hundreds of ready-made policies, such as `AmazonS3ReadOnlyAccess`. They're called **AWS managed policies**. They're useful for learning, but they're broad: this one allows reading **every** bucket in your account, including the one with salary data.

For real applications, you write your own. A **customer managed policy** is one that you create and can attach to several roles. An **inline policy** is written directly into one role and disappears with it.

### 11. One permission that deserves attention: `iam:PassRole`

When you create a Lambda function and choose its role, you're handing a role to a service. That requires the permission `iam:PassRole`.

Why does this matter? Suppose a developer isn't an administrator but may create Lambda functions and pass **any** role. They could create a function with an administrator role, run any code in it, and so become an administrator. That's called **privilege escalation**. The solution is to allow `iam:PassRole` only for specific roles.

### 12. Changes need a few seconds

IAM is copied to many places around the world. After you change a permission, it can take a few seconds until it works everywhere. If your script creates a role and uses it immediately, the first try may fail and the second may work. Your code isn't wrong. Wait for a moment and try again.

### 13. Permissions based on tags

Suppose your company has five AI teams, and each has its own S3 buckets, functions and vector stores. You could write a policy for each team that lists its resources. Every new bucket would then mean changing a policy.

There's another way. In AWS, you can put labels on things, called **tags**, for example `team = search`. Roles can have tags too. One policy can then say: "You may use a resource if its `team` tag is the same as yours."

```json
"Condition": {
  "StringEquals": { "aws:ResourceTag/team": "${aws:PrincipalTag/team}" }
}
```

Now a new bucket with the tag `team = search` is available to the search team at once, and nobody edits a policy. AWS calls this **attribute-based access control**. Two things to know before you use it. Not every service supports tags in permissions, so check the service's documentation. And you must control who may change tags, because someone who can change a tag can change their own access.

### 14. How GitHub Actions gets access without a key

When you push code, a pipeline on GitHub's computers should deploy it to AWS. Those computers aren't part of AWS, so they have no role. The old solution was to store an access key in the GitHub settings. That's a permanent key again.

The modern solution uses the fact that GitHub can prove who's running a pipeline:

1. For each run, GitHub creates a short signed message: "This is the repository `acme/rag-api`, on the branch `main`."
2. The pipeline sends this message to STS and asks for a role.
3. The role's trust policy says: "I trust GitHub, but only for this repository and this branch."
4. STS checks the signature and returns temporary credentials.

This is called **OIDC federation**. Nothing is stored in GitHub that could be stolen. The important detail is step 3. If you forget to name the repository, other people's repositories may be able to use your role.

### 15. Walking through your first permission error

Let's put everything together with a situation you'll certainly meet. You deploy a Lambda function that calls a Bedrock model. The log shows:

```
AccessDeniedException: User: arn:aws:sts::123456789012:assumed-role/rag-query-role/rag-query
is not authorized to perform: bedrock:InvokeModel on resource:
arn:aws:bedrock:ap-south-1::foundation-model/amazon.nova-lite-v1:0
because no identity-based policy allows the bedrock:InvokeModel action
```

It looks frightening, but it tells you everything you need. Read it in four parts:

- **Who:** `assumed-role/rag-query-role`. The function is using the right role. Authentication worked.
- **What:** `bedrock:InvokeModel`. This is the action it needs.
- **On which thing:** the Nova Lite model in Mumbai.
- **Why not:** "no identity-based policy allows". Nothing forbids it. The permission is simply missing.

So you open the policy of `rag-query-role`, and you see that it allows only the Titan embedding model. Someone changed the model in the code and forgot the policy. You add the address of the new model, wait some seconds, and it works. You didn't need to guess, and you didn't need `*`.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: What happens to one request

```mermaid
flowchart LR
    P["Your code calls<br/>bedrock.converse()"] -->|"signed with its credentials"| AU["Who is this?<br/>(authentication)"]
    AU --> D{"Does any policy<br/>DENY it?"}
    D -->|"yes"| X["AccessDenied"]
    D -->|"no"| A{"Does any policy<br/>ALLOW it?"}
    A -->|"no"| X
    A -->|"yes"| OK["Bedrock runs the model"]
```

**How to read this diagram**

Follow one call of your code from left to right.

1. Your code calls `bedrock.converse()`. boto3 signs the request with the credentials of the role.
2. **"Who is this?"** AWS checks the signature. Now it knows which role is asking.
3. **"Does any policy DENY it?"** If yes, the arrow leads straight to `AccessDenied`.
4. **"Does any policy ALLOW it?"** If no, it also ends at `AccessDenied`. If yes, Bedrock runs the model.

Notice that **two arrows** end at `AccessDenied`. Either something forbids the request, or nothing allows it. The error looks similar, but the solution is different: in the first case, you have to remove or change a Deny, and in the second, you have to add an Allow. So read in the message which one it is. "No identity-based policy allows" means the second.

Official reference: [Policy evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)

### Diagram 2: How a Lambda function gets access without a key

```mermaid
sequenceDiagram
    participant L as Lambda service
    participant S as STS
    participant F as Your function
    participant B as Bedrock
    L->>S: I want to use rag-lambda-role
    S->>S: Check the trust policy
    S-->>L: Temporary credentials
    L->>F: Start the function with these credentials
    F->>B: Call the model (boto3 signs the request)
    B->>B: IAM checks the permissions policy
    B-->>F: Answer
```

**How to read this diagram**

This is a sequence diagram. The columns are the participants, time runs from top to bottom, and each arrow is a message.

1. Before your function starts, the Lambda service goes to **STS** and says, "I want to use `rag-lambda-role`."
2. STS looks into the **trust policy**: is Lambda permitted to do that? This is the only moment at which the trust policy is used.
3. STS returns **temporary credentials**. They expire after some hours.
4. Lambda starts your function and gives it these credentials. boto3 finds them by itself. That's why there's no key in your code.
5. Your function calls Bedrock. Now IAM checks the **permissions policy**, and it does so again for every further call.

**Remember:** the trust policy is checked once at the beginning, the permissions policy for every call after that.

Official reference: [IAM identities](https://docs.aws.amazon.com/IAM/latest/UserGuide/id.html)

---

## PART D: AI Engineering Use Case

### The business problem

A finance company wants an internal assistant. Employees upload documents with company rules, and other employees ask questions about them. The security team has three requirements. No AWS keys may appear in the code. Each part of the system may touch only what it needs. And an auditor must be able to see which program called the model.

### The design

```mermaid
flowchart LR
    U["Employee"] --> G["API Gateway"]
    G --> Q["Query function<br/>role: rag-query-role"]
    S["S3: policy documents"] -->|"new file"| I["Ingest function<br/>role: rag-ingest-role"]
    I -->|"read file"| S
    I -->|"create embeddings"| B["Bedrock"]
    I -->|"write vectors"| V["Vector store"]
    Q -->|"embeddings and answer"| B
    Q -->|"search"| V
```

**How to read this diagram**

There are two separate ways through this picture. Read them one after the other.

**The way of a question (top):** the employee asks through API Gateway. The query function creates an embedding of the question with Bedrock, searches in the vector store, and lets Bedrock write the answer. It uses the role `rag-query-role`.

**The way of a document (bottom):** a new file in S3 starts the ingest function. It reads the file, creates embeddings, and writes the vectors. It uses the role `rag-ingest-role`.

Now compare the arrows of the two functions, because every arrow is one permission:

- Only the ingest function has an arrow to S3 and may **write** to the vector store.
- The query function may only **search**.

So if somebody tricks the query function, which is the one that receives text from outside, they still can't read the original files or change the vectors. That's the reason for two roles instead of one.

### How you would decide on the permissions

Go through each function and ask: **what does it really do?**

The **ingest function** reads a file, calls the embedding model and writes vectors. So `rag-ingest-role` gets exactly this: read objects in this one bucket, call this one embedding model, write to the vector store, and write its own logs.

The **query function** creates an embedding of the question, searches, and calls the LLM. So `rag-query-role` may call the embedding model and one LLM and read from the vector store. It has **no** access to the S3 bucket and **can't write** to the vector store.

A beginner would ask: why two roles? One role with all permissions would be less work, and both functions belong to the same application.

Think about which of the two is in more danger. The query function handles text written by users. If someone finds a way to misuse it, for example through a manipulated prompt that reaches a tool, the attacker has the permissions of **that** function. With separate roles, they can't download the original documents and can't add false information to the search index. The second role takes five minutes to create and limits the damage of a bad day.

### Following one question through the system

An employee asks a question. API Gateway starts the query function. Lambda has already received temporary credentials for `rag-query-role`. The function calls Bedrock for the embedding, and IAM checks: may this role call this model? Yes. It searches the vector store, and access is checked again. Then it calls the LLM, and IAM checks that model too. AWS CloudTrail can record the calls with the name of the role, so the auditor sees which function called which model and when.

The function called three services and never handled a password.

### What goes wrong in practice

**The team changes to a newer model, and all answers fail with `AccessDeniedException`.** The role allows only the old model. This is annoying for five minutes, but it's also a protection: nobody can switch to a model that costs ten times more just by changing a setting. The fix is to add the new model's address to the policy.

**After a deployment, the first few requests fail and then everything works.** The new permission needed some seconds to spread. A retry in the code solves it.

**It works on the developer's laptop but not in Lambda.** This is the classic one. On the laptop, the code runs with the developer's administrator login. In Lambda, it runs with the limited role. The code is the same, but the identity isn't.

---

## PART E: Integration with AI Engineering Technologies

### Python / boto3

```python
import boto3

# Locally: uses your SSO profile. On Lambda/ECS: uses the attached role automatically.
session = boto3.Session(profile_name="learn", region_name="ap-south-1")  # drop profile_name in AWS
print(session.client("sts").get_caller_identity()["Arn"])
```

Assuming a role explicitly (cross-account or "least privilege for this one job"):

```python
import boto3

sts = boto3.client("sts")
resp = sts.assume_role(
    RoleArn="arn:aws:iam::123456789012:role/rag-readonly",
    RoleSessionName="eval-job-2026-12-21",   # shows up in CloudTrail
    DurationSeconds=3600,
)
creds = resp["Credentials"]

bedrock = boto3.client(
    "bedrock-runtime",
    region_name="ap-south-1",
    aws_access_key_id=creds["AccessKeyId"],
    aws_secret_access_key=creds["SecretAccessKey"],
    aws_session_token=creds["SessionToken"],
)
```

### FastAPI

A FastAPI app running on ECS Fargate never handles credentials: you attach a **task role**, and every boto3 client created inside the app uses it. Create clients once at startup (not per request) so the SDK can cache and refresh credentials:

```python
from contextlib import asynccontextmanager
import boto3
from fastapi import FastAPI

clients = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    clients["bedrock"] = boto3.client("bedrock-runtime")   # credentials from the ECS task role
    yield

app = FastAPI(lifespan=lifespan)
```

### LangChain / LangGraph

`langchain-aws` classes such as `ChatBedrockConverse` and `BedrockEmbeddings` create a boto3 client under the hood, so they follow the same credential chain. You can pass a pre-built client (with a specific session/role) instead of letting them build one:

```python
import boto3
from langchain_aws import ChatBedrockConverse

client = boto3.client("bedrock-runtime", region_name="ap-south-1")
llm = ChatBedrockConverse(model="in.anthropic.claude-haiku-5-5", client=client)
```

For LangGraph agents with tools, give the **runtime role** only the permissions the tools need. The agent's tools are code running under that role, so an LLM tricked into calling a tool can never exceed it.

### Docker

Never bake credentials into images (`ENV AWS_SECRET_ACCESS_KEY=...` or copying `~/.aws`). For local testing, mount your config read-only and pass the profile:

```powershell
docker run --rm -v ${HOME}\.aws:/root/.aws:ro -e AWS_PROFILE=learn my-rag-api
```

In AWS, the task/pod role provides credentials.

### CI/CD (GitHub Actions)

Use **OIDC federation**: GitHub issues a signed token, AWS trusts GitHub's OIDC provider, and the workflow assumes a deploy role. The trust policy restricts it to your repo and branch with conditions on `token.actions.githubusercontent.com:sub`. No AWS keys stored in GitHub secrets (details in [40: Login, permissions and CI/CD](../topic_09_production_architecture/40_auth_cicd_aws.md)).

---

## PART F: Practical Implementation

> **Cost:** everything in this practical is free. IAM, STS and Identity Center have no charges.

### 1. Prerequisites

- An AWS account with root MFA enabled and an admin user via IAM Identity Center.
- AWS CLI v2 configured with an SSO profile (here called `learn`).
- Python 3.10+ with `boto3` installed in a virtual environment.

### 2. Software

```powershell
aws --version              # AWS CLI v2
python --version
pip install boto3
```

### 3. Console: create a least-privilege role for a Lambda function

1. In the IAM console, open **Policies > Create policy**, and choose the **JSON** tab.
2. Paste the permissions policy from [Part B section 4](#4-the-two-sides-of-a-role) (change the bucket name). **Next**, name it `RagLambdaPermissions`, **Create policy**.
3. **Roles** > **Create role** > Trusted entity: **AWS service**, use case: **Lambda**. Then **Next**.
4. Attach `RagLambdaPermissions` and the AWS managed `AWSLambdaBasicExecutionRole` (for CloudWatch Logs). **Next**.
5. Name it `rag-lambda-role`, and choose **Create role**.
6. Open the role and look at the **Trust relationships** tab: you'll see the trust policy AWS generated for `lambda.amazonaws.com`.

### 4. CLI: the same thing

```powershell
# trust.json and perms.json contain the two policies from Part B section 4
aws iam create-role --role-name rag-lambda-role `
    --assume-role-policy-document file://trust.json --profile learn

aws iam put-role-policy --role-name rag-lambda-role `
    --policy-name RagLambdaPermissions `
    --policy-document file://perms.json --profile learn

aws iam attach-role-policy --role-name rag-lambda-role `
    --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole --profile learn
```

| Command | What it does |
|---|---|
| `create-role` | Creates the role with its **trust** policy |
| `put-role-policy` | Adds an **inline** permissions policy |
| `attach-role-policy` | Attaches a **managed** policy by ARN |

Useful read-only commands:

```powershell
aws sts get-caller-identity --profile learn                 # who am I
aws iam list-roles --query "Roles[].RoleName" --profile learn
aws iam get-role --role-name rag-lambda-role --profile learn
aws iam list-attached-role-policies --role-name rag-lambda-role --profile learn
aws iam simulate-principal-policy `
    --policy-source-arn arn:aws:iam::<ACCOUNT_ID>:role/rag-lambda-role `
    --action-names s3:GetObject s3:PutObject `
    --resource-arns arn:aws:s3:::acme-rag-docs/report.pdf --profile learn
```

`simulate-principal-policy` tells you, without making the real call, whether each action would be allowed. Expect `allowed` for `GetObject` and `implicitDeny` for `PutObject`.

### 5. Python/boto3: inspect a role and test permissions

```python
"""iam_inspect.py - print a role's policies and simulate two actions."""
import json
import boto3

ROLE_NAME = "rag-lambda-role"
session = boto3.Session(profile_name="learn")
iam = session.client("iam")

role = iam.get_role(RoleName=ROLE_NAME)["Role"]
print("Role ARN:", role["Arn"])
print("Trust policy:", json.dumps(role["AssumeRolePolicyDocument"], indent=2))

for p in iam.list_attached_role_policies(RoleName=ROLE_NAME)["AttachedPolicies"]:
    print("Managed:", p["PolicyName"])
for name in iam.list_role_policies(RoleName=ROLE_NAME)["PolicyNames"]:
    print("Inline:", name)

result = iam.simulate_principal_policy(
    PolicySourceArn=role["Arn"],
    ActionNames=["s3:GetObject", "s3:DeleteObject"],
    ResourceArns=["arn:aws:s3:::acme-rag-docs/report.pdf"],
)
for r in result["EvaluationResults"]:
    print(f'{r["EvalActionName"]:20} -> {r["EvalDecision"]}')
```

### 6. Project structure

```
iam-lab/
├── policies/
│   ├── trust-lambda.json
│   └── rag-lambda-permissions.json
├── iam_inspect.py
└── requirements.txt        # boto3
```

Keep policies as JSON files in Git so they're reviewed like code (later you'll generate them with infrastructure as code, [sub-topic 41](../topic_09_production_architecture/41_iac_ha_dr.md)).

### 7. IAM permissions needed for this lab

Your admin user already has them. A narrower lab policy would need `iam:CreateRole`, `iam:PutRolePolicy`, `iam:AttachRolePolicy`, `iam:GetRole`, `iam:List*`, `iam:SimulatePrincipalPolicy`, `iam:DeleteRole*`.

### 8. Network setup

None. IAM is a global service reached over the public AWS endpoint.

### 9. Security best practices

1. Root: MFA, no access keys, use only for the few root-only tasks.
2. Humans through Identity Center with MFA.
3. Workloads through roles; one role per workload.
4. Start from AWS managed policies when learning, then replace them with customer managed least-privilege policies. Use **IAM Access Analyzer policy generation** to build a policy from real CloudTrail activity.
5. Use conditions (`aws:RequestedRegion`, `aws:SourceVpce`, MFA) for sensitive actions.
6. Review unused roles and permissions (Access Analyzer shows "last accessed" information).
7. Never put credentials in code, Docker images, notebooks or Git.

### 10. Common errors

| Error | Meaning | Fix |
|---|---|---|
| `AccessDenied` / `AccessDeniedException` / `UnauthorizedOperation` | No policy allows it, or a Deny matched | Read the message: it names the action and often the resource. Compare with the policy. |
| `is not authorized to perform: sts:AssumeRole` | Trust policy doesn't trust you, or your identity lacks `sts:AssumeRole` | Fix the trust policy's `Principal`, and allow `sts:AssumeRole` on the role ARN |
| `The role defined for the function cannot be assumed by Lambda` | Trust policy doesn't include `lambda.amazonaws.com`, or the role was just created | Fix trust policy; retry after a few seconds |
| `MalformedPolicyDocument` | Invalid JSON or wrong element | Validate JSON; check `Version`, ARNs, no trailing commas |
| `InvalidClientTokenId` | Bad or deleted access key | Remove stale env vars (`AWS_ACCESS_KEY_ID`) |
| `ExpiredToken` | Temporary credentials expired | Re-login (`aws sso login`) or refresh |

### 11. Debugging techniques

1. `aws sts get-caller-identity`: confirm *which* identity is actually used.
2. Read the full error: action, resource, and sometimes "because no identity-based policy allows" or "with an explicit deny in a service control policy".
3. **IAM Policy Simulator** (console) or `simulate-principal-policy`.
4. **CloudTrail Event history**: find the failed call, its `errorCode` and the exact principal.
5. **IAM Access Analyzer** to validate policy syntax and find over-permissive grants.

### 12. Cost considerations

Free. Indirect cost risk: leaked keys used for crypto mining. Prevention is IAM hygiene plus budgets.

### 13. Cleanup

```powershell
aws iam detach-role-policy --role-name rag-lambda-role `
    --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole --profile learn
aws iam delete-role-policy --role-name rag-lambda-role --policy-name RagLambdaPermissions --profile learn
aws iam delete-role --role-name rag-lambda-role --profile learn
```

A role must have all policies detached/deleted before it can be deleted. If you created `RagLambdaPermissions` as a managed policy in the console, delete it under **Policies** too.

### Development vs production

| Development | Production |
|---|---|
| `AdministratorAccess` on your personal sandbox account | Narrow customer managed policies per workload |
| One role shared across functions while experimenting | One role per function/service |
| Policies created by clicking in the console | Policies in infrastructure as code, reviewed in pull requests |
| Wildcard resources (`*`) to get started | Specific ARNs and conditions |

---

## PART G: Interview Preparation

**Question 1: What is the difference between an IAM user and an IAM role? Which would you use for a Lambda function that calls Bedrock?**

**Answer:**
An IAM user is a permanent identity with long-term credentials: a password and/or access keys that work until someone rotates or deletes them. An IAM role has no long-term credentials. A trusted principal assumes it through STS and receives temporary credentials (an access key ID, secret key and session token) that expire, by default after an hour. A role has two policies: a trust policy saying who can assume it and a permissions policy saying what it can do.
For a Lambda function calling Bedrock I'd use an execution role. Its trust policy trusts `lambda.amazonaws.com`, and its permissions allow `bedrock:InvokeModel` on the specific model or inference profile ARNs it needs, plus CloudWatch Logs. The function code just creates a boto3 client and never sees a key.

**Why:**
Temporary, automatically rotated credentials remove the biggest risk in cloud security: leaked long-term keys. Interviewers want to hear "roles for workloads" without hesitation.

**Real-world example:**
A document-summarisation Lambda with a role allowing only `s3:GetObject` on the upload bucket and `bedrock:InvokeModel` on one model. Even if the code had a vulnerability, it couldn't touch any other bucket or model.

**Possible follow-up question:**
How does the Lambda code actually get those temporary credentials?

**Follow-up answer:**
When the function starts, Lambda assumes the execution role and injects the temporary credentials into the runtime as environment variables (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN`). boto3's default credential chain reads them automatically. Lambda refreshes them, so the code never handles expiry.

---

**Question 2: Explain how IAM evaluates a request when there are both Allow and Deny statements.**

**Answer:**
Every request starts as an implicit deny. IAM gathers all applicable policies: identity-based policies on the caller, resource-based policies on the target, and any guardrails such as SCPs, resource control policies, permissions boundaries and session policies. If any policy has an explicit Deny that matches, the request is denied immediately; an explicit Deny always wins. If there are guardrail policies, each of them must allow the action, otherwise it's an implicit deny. Then, if at least one identity-based or resource-based policy explicitly allows the action, it's allowed. If nothing allows it, it stays denied.

**Why:**
This logic explains almost every confusing `AccessDenied`. It's also how security teams enforce rules that individual developers can't override: put a Deny in an SCP.

**Real-world example:**
A company allows `bedrock:*` for its AI team but has an SCP that denies all actions outside `ap-south-1` and `ap-south-2` for data residency. A developer trying a model in `us-east-1` gets denied even though their own role allows `bedrock:*`.

**Possible follow-up question:**
If an SCP allows `s3:*` but the user's identity policy doesn't mention S3, can the user read S3?

**Follow-up answer:**
No. SCPs never grant permissions; they only set the maximum. The identity (or resource) policy still has to explicitly allow the action. SCP allow plus no identity allow equals implicit deny.

---

**Question 3: How would you give a GitHub Actions pipeline permission to deploy to AWS without storing access keys?**

**Answer:**
I'd set up OIDC federation. In IAM, I create an OIDC identity provider for `token.actions.githubusercontent.com`. Then I create a deploy role whose trust policy allows `sts:AssumeRoleWithWebIdentity` from that provider, with conditions that the token's audience is `sts.amazonaws.com` and the `sub` claim matches my repository and branch or environment, for example `repo:my-org/rag-api:ref:refs/heads/main`. The role's permissions allow only what deployment needs: pushing to one ECR repository and updating one ECS service. In the workflow, the `aws-actions/configure-aws-credentials` action requests the token and assumes the role, getting temporary credentials for that run only.

**Why:**
Long-lived keys in CI secrets are a common breach path. OIDC gives short-lived, scoped credentials, and the `sub` condition stops other repositories or forks from using the role.

**Real-world example:**
A RAG API repository where merges to `main` build a Docker image, push it to ECR and roll out a new ECS task definition, all under a role that can't do anything else.

**Possible follow-up question:**
What happens if you forget the `sub` condition?

**Follow-up answer:**
Any GitHub repository's workflow that can get a token for that audience could potentially assume your role, which is a serious vulnerability. The `sub` (and ideally the audience) condition pins the trust to your specific repository and ref.

---

**Question 4: A Lambda function gets `AccessDeniedException` when calling `bedrock:InvokeModel`, but the role policy has `"Action": "bedrock:InvokeModel"`. What do you check?**

**Answer:**
I'd go through it systematically:
1. **Is the function really using that role?** Check the function configuration; log `sts.get_caller_identity()` once.
2. **Resource ARN:** does the policy's `Resource` match what's actually called? A common miss: the app calls a **cross-Region inference profile** ID, which needs permission on the inference profile ARN *and* on the foundation model ARNs in the Regions it routes to. Also check the Region and model ID spelling.
3. **Right action:** streaming calls need `bedrock:InvokeModelWithResponseStream`. The Converse API uses the same `InvokeModel` permissions, but `ConverseStream` needs the streaming one.
4. **Explicit denies:** SCPs (for example a Region restriction), permission boundaries on the role, or conditions that don't match.
5. **Model access:** some models require access to be enabled or agreements accepted for the account; that error message is different from a pure IAM deny, so read it carefully.
6. **Timing:** if the policy was just attached, wait a few seconds and retry.

**Why:**
It shows a structured approach: identity, then action, then resource, then guardrails, rather than just adding `bedrock:*` on `*`.

**Real-world example:**
A team switched from a direct model ID to a cross-Region inference profile for better throughput and started getting denials until they added the profile ARN and the destination model ARNs.

**Possible follow-up question:**
Would you fix it by attaching `AmazonBedrockFullAccess`?

**Follow-up answer:**
Not in production. It might confirm it's a permissions issue during debugging in a dev account, but the fix is to add the exact missing action and resource ARN. Full access lets the function call any model, including expensive ones, and manage Bedrock resources it should never touch.

---

**Question 5: What is the confused deputy problem, and how do you prevent it?**

**Answer:**
A confused deputy is when a service with permission to act on your resources is tricked into using that permission on behalf of someone else. Example: you allow `sns.amazonaws.com` to invoke your Lambda. Without restrictions, *another account's* SNS topic could also trigger it, because the principal is just "the SNS service". You prevent it by adding conditions to the trust or resource-based policy: `aws:SourceArn` (the exact topic, bucket or agent ARN allowed) and/or `aws:SourceAccount` (your account ID). For cross-account roles assumed by a third party, you require an **external ID** in the trust policy.

**Why:**
Service principals are shared by all AWS customers, so you must pin *which* resource is allowed to use them.

**Real-world example:**
A Lambda that serves as a Bedrock Agent action group has a resource-based policy allowing `bedrock.amazonaws.com` to invoke it, with `aws:SourceArn` set to that specific agent's ARN, so no other agent anywhere can call it.

**Possible follow-up question:**
What's an external ID for?

**Follow-up answer:**
When a SaaS vendor's AWS account assumes a role in your account, the external ID is a value unique to you that the vendor must pass on `AssumeRole`. It prevents another of the vendor's customers from tricking the vendor into accessing your account with their own setup.

---

## PART H: Production Notes and Troubleshooting

### How companies organise this

Companies don't put everything into one AWS account. They have separate accounts for development, testing and production, so a mistake in development can't touch customer data. Employees log in once through Identity Center and choose the account they need.

Roles have names that explain themselves, such as `rag-ingest-prod-role`. Policies are kept in Git like code. When someone wants a new permission, they open a pull request, and a colleague asks "why does it need this?" before it's approved.

A tool called **IAM Access Analyzer** helps in two ways. It shows which permissions a role hasn't used for a long time, so you can remove them. And it can create a policy from what a role really did in the past weeks, which is a good starting point for least privilege.

### The mistakes that cause real incidents

**A temporary administrator role that stays forever.** Someone is under time pressure and attaches `AdministratorAccess` to a Lambda function "only for today". Two years later, it's still there. If you do this in a test account, write down when you'll remove it.

**Keys in places where nobody expects them.** They aren't only in code, but also in notebook outputs, Docker images, screenshots and chat messages. The only complete solution is to have no permanent keys at all.

**An agent with too much power.** An agent's tools run with the permissions of the role behind them. A sentence in the prompt like "never delete anything" is a request to the model. A missing `Delete` permission is a fact. Only the second one is security.

**Trust that's too wide.** If a role's trust policy allows everyone, or a GitHub role doesn't check **which** repository is asking, strangers may be able to use it.

### How to find a permission problem step by step

1. Run `get-caller-identity`, or log its result once in your function. Are you the identity you think you are?
2. Read the whole error message. It names the action, and often the resource and the reason, for example "no identity-based policy allows" or "explicit deny in a service control policy".
3. Compare the action in the message with the policy, letter by letter. Streaming answers from Bedrock need `bedrock:InvokeModelWithResponseStream`, which isn't the same as `bedrock:InvokeModel`.
4. Compare the resource. Is the Region right? Is it the bucket or the files in it?
5. If everything looks right, look for a Deny outside your role. [3: IAM policy types](03_iam_policy_types.md) shows where.

| What you notice | The most likely reason |
|---|---|
| Works locally, fails in Lambda | Your own login has more permissions than the role |
| Works in one Region only | The policy names one Region, or the company forbids the others |
| Listing files works, reading fails | `/*` is missing at the end of the bucket address |
| Fails right after a change, then works | The change needed some seconds to spread |
| The function can't use the role at all | The trust policy is wrong |

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. IAM checks each request to AWS and asks who is sending it and whether they may do it.
2. Everything is forbidden until a policy allows it, and a Deny always wins over an Allow.
3. An IAM user has permanent keys that can leak. A role gives temporary credentials that expire, so programs should use roles.
4. A role has a trust policy, which says who may use it, and a permissions policy, which says what it may do.
5. boto3 finds credentials by itself, so the same code runs on your laptop and in AWS with different identities.
6. Each part of an AI system should have its own small role, so a problem in one part doesn't spread to the others.
7. Customers of your application don't belong in IAM.

**What a real AI Engineer takes away:** when you design an AI system, write down for each part what it must read, write and call. That list is your IAM policy. Never rely on the prompt to stop a model from doing something its role allows.

---

### References

- [How IAM works](https://docs.aws.amazon.com/IAM/latest/UserGuide/intro-structure.html)
- [IAM identities](https://docs.aws.amazon.com/IAM/latest/UserGuide/id.html)
- [Policy evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)
- [Security best practices in IAM](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)
- [IAM and AWS STS quotas](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_iam-quotas.html)
- [IAM Identity Center](https://docs.aws.amazon.com/singlesignon/latest/userguide/what-is.html)
- [Identity-based policy examples for Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/security_iam_id-based-policy-examples.html)

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Foundations and access.

**Previous:** [1: AWS Global Infrastructure: Regions, Availability Zones and Edge Locations](01_global_infrastructure.md) · **Next:** [3: Identity-Based vs Resource-Based Policies](03_iam_policy_types.md)
