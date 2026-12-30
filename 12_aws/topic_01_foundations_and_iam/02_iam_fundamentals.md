# 2: IAM: Users, Roles, Policies and Permissions

**[Topic 1: Foundations and access](../README.md#topic-1-foundations-and-access)** · **Sub-topic 2 of 43** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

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

**You and your colleagues** sign in with a login that only gives you temporary access. In a company, this is **IAM Identity Center**. It gives everybody one login page for all accounts, and after signing in, you get access that expires after some hours. If you learn alone, `aws login` from [0: Set up your AWS account](00_set_up_aws.md) does the same for your own account.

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

For this reason, you should create no access keys, and in companies, people no longer get IAM users at all. They log in through Identity Center. In your own account for exercises, an IAM user with a password and MFA but **without an access key** is fine, and that's what you created in [0: Set up your AWS account](00_set_up_aws.md). You need to understand IAM users because older companies still have many, and because interviewers ask about them.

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

On your laptop it uses your login. In Lambda it uses the role. How? boto3 looks in several places in a fixed order and takes the first credentials it finds: values written directly in the code, then environment variables, then the files in your `.aws` folder with your login, and finally the special address where containers and servers get their role's credentials.

This explains a strange problem. Suppose you once set `AWS_ACCESS_KEY_ID` as an environment variable on your laptop and forgot about it. You log in with `aws login`, but boto3 still uses the old key, because environment variables come first. When you're not sure who you are, ask AWS:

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

### Python and boto3: who am I at the moment?

The most useful three lines for this topic ask AWS which identity your program is using:

```python
import boto3

session = boto3.Session(profile_name="learn", region_name="ap-south-1")
print(session.client("sts").get_caller_identity()["Arn"])
```

On your laptop, the answer is your daily user, because the profile `learn` belongs to it. In Lambda or ECS, there's no profile. There you write `boto3.Session()` without a name, and boto3 finds the role that's attached to the function or the container. Many permission problems are solved at this point, because the answer isn't the role that you expected.

**Taking on another role in the code.** Sometimes a program should work with fewer rights for one task, or it needs data from another AWS account. Then it takes on a role by itself. It asks STS for temporary credentials and creates a client with them:

```python
import boto3

sts = boto3.client("sts")
response = sts.assume_role(
    RoleArn="arn:aws:iam::123456789012:role/rag-readonly",
    RoleSessionName="eval-job-2026-12-21",
    DurationSeconds=3600,
)
creds = response["Credentials"]

bedrock = boto3.client(
    "bedrock-runtime",
    region_name="ap-south-1",
    aws_access_key_id=creds["AccessKeyId"],
    aws_secret_access_key=creds["SecretAccessKey"],
    aws_session_token=creds["SessionToken"],
)
```

Three details are worth knowing:

- **`RoleSessionName`** is a name that you choose freely. It appears in CloudTrail, the record of all actions in your account. If you write the name of the job into it, you can still see months later which program did something.
- **`DurationSeconds`** says how long the credentials are valid, here one hour. After that, this client stops working, and you have to ask STS again. A job that runs for three hours must take care of this itself.
- **There are three values, not two.** The session token belongs to every temporary login. If you forget it, AWS answers with `InvalidClientTokenId`, although the other two values are right.

### FastAPI: the container has a role, and your code doesn't know it

A FastAPI application on ECS Fargate never touches any credentials. You attach a **task role** to the container, and every client that you create in the code uses it automatically. The only thing you have to decide is **when** you create the clients: once at the start of the application, and not for every request. Then boto3 can keep the temporary credentials, renew them in time, and reuse the open connections:

```python
from contextlib import asynccontextmanager

import boto3
from fastapi import FastAPI

clients = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    clients["bedrock"] = boto3.client("bedrock-runtime")   # uses the task role of the container
    yield

app = FastAPI(lifespan=lifespan)
```

Everything before `yield` runs once, when the application starts. If you created the client inside the function that answers a question instead, every single request would first have to look for credentials and open a new connection. You'd notice this as a slower answer.

### LangChain and LangGraph: they use the same role

Classes such as `ChatBedrockConverse` and `BedrockEmbeddings` from `langchain-aws` create a boto3 client inside. So they find their credentials in the same places as your own code, and you don't have to configure anything. If you want to use a certain session or role, you create the client yourself and hand it over:

```python
import boto3
from langchain_aws import ChatBedrockConverse

client = boto3.client("bedrock-runtime", region_name="ap-south-1")
llm = ChatBedrockConverse(model="in.anthropic.claude-haiku-5-5", client=client)
```

For agents, IAM is especially important. An agent decides by itself which tool it calls, and somebody can try to trick it with a manipulated document. But its tools are normal functions of yours, and they run with the role of your application. So give this role only what the tools really need. If the role can only read one table, then even an agent that was tricked can't delete it. What the role may not do, the agent can't do either, whatever the model writes.

### Docker: credentials never belong in the image

There are two mistakes that you should never make: writing a key into the Dockerfile (`ENV AWS_SECRET_ACCESS_KEY=...`), and copying your folder `~/.aws` into the image. An image is stored in a registry, and everyone who may download it can read everything in it. Even if you delete the file in a later step, it's still in an earlier layer.

To test a container on your laptop, you lend it your login only while it's running:

```shell
docker run --rm -v "${HOME}/.aws:/root/.aws" -e AWS_PROFILE=learn my-rag-api
```

The part after `-v` makes your folder `.aws` visible inside the container, and `-e` tells boto3 which profile it should take. When the container ends, nothing of it remains in the image. Older instructions add `:ro` at the end of the path, so that the container can only read the folder. With `aws login`, leave this out. boto3 renews your access every 15 minutes and has to save it there.

On ECS, Lambda or EKS, you need none of this. There, the role of the task, the function or the pod delivers the credentials.

### GitHub Actions: a role instead of a key

Your pipeline has to upload an image and update a service, so it needs access to AWS. In the past, people stored an access key as a secret in GitHub. Today you use **OIDC**: GitHub gives the running workflow a signed token that says which repository and which branch it belongs to. AWS checks the signature and lends the workflow a role for a short time. In the trust policy of this role, you write exactly which repository and which branch may use it. The value for this is called `token.actions.githubusercontent.com:sub`. So there's no AWS key in GitHub that somebody could steal. [40: Login, permissions and CI/CD](../topic_09_production_architecture/40_auth_cicd_aws.md) shows the complete setup.

---

## PART F: Practical Implementation

> **Cost:** everything in this lab is free. AWS doesn't charge anything for IAM and STS.

You'll create the role `rag-lambda-role` from [Part B](#4-the-two-sides-of-a-role), once by clicking and once with commands. Then you'll ask AWS what this role may do, without running a single real action.

### Step 1: What you need

You need the profile `learn` from [0: Set up your AWS account](00_set_up_aws.md) and Python with boto3 in a virtual environment. Check that you're logged in:

```shell
aws sts get-caller-identity --profile learn
```

### Step 2: Create the role in the console

1. Open **IAM**, then **Policies**, and choose **Create policy**. Switch to the tab **JSON**.
2. Paste the permissions policy from [Part B, section 4](#4-the-two-sides-of-a-role), and write the name of your own bucket instead of `acme-rag-docs`. If you don't have a bucket yet, leave the name as it is. IAM doesn't check whether it exists. Choose **Next**, name the policy `RagLambdaPermissions`, and choose **Create policy**.
3. Open **Roles** and choose **Create role**. As **Trusted entity type**, take **AWS service**, and as the use case, **Lambda**. With this, you've answered the question "who may use this role?".
4. On the next page, tick two policies: your own `RagLambdaPermissions`, and `AWSLambdaBasicExecutionRole` from AWS. The second one allows the function to write its logs to CloudWatch. Without it, the function works, but you see no log messages, and you can't find any mistakes.
5. Name the role `rag-lambda-role`, and choose **Create role**.
6. Open the new role, and look at the tab **Trust relationships**. There you find the trust policy that AWS has written for you. Compare it with the one in Part B: it names `lambda.amazonaws.com`.

### Step 3: The same with commands

Delete the role in the console again before you begin, or take another name in the commands. Two roles can't have the same name.

Save the two documents from [Part B, section 4](#4-the-two-sides-of-a-role) as files in your folder: the trust policy as `trust.json`, and the permissions policy as `perms.json`. Then create the role. It needs its trust policy from the beginning:

```shell
aws iam create-role --role-name rag-lambda-role --assume-role-policy-document file://trust.json --profile learn
```

The role exists now, but it may not do anything yet. This command gives it your own permissions:

```shell
aws iam put-role-policy --role-name rag-lambda-role --policy-name RagLambdaPermissions --policy-document file://perms.json --profile learn
```

The policy is now **inline**. This means that it's written directly into this one role, and it disappears together with it. In the console, you created a separate policy instead, which several roles can share. The last command attaches such a separate policy, the one from AWS for the logs:

```shell
aws iam attach-role-policy --role-name rag-lambda-role --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole --profile learn
```

It's easy to confuse the last two commands. `put-role-policy` writes the text of a policy into the role. `attach-role-policy` connects the role to a policy that already exists somewhere else, and that's why it needs an address (an ARN) and no file.

### Step 4: Look at what you've created

These commands only read, so you can try them as often as you like. The first one lists the names of all roles in your account. You'll also see some that AWS created by itself:

```shell
aws iam list-roles --query "Roles[].RoleName" --profile learn
```

This one shows one role with its trust policy:

```shell
aws iam get-role --role-name rag-lambda-role --profile learn
```

And this one shows which separate policies are attached to it. Your inline policy isn't in this list. For that, there's `list-role-policies`:

```shell
aws iam list-attached-role-policies --role-name rag-lambda-role --profile learn
```

### Step 5: Ask what the role may do, without trying it

AWS can calculate for you how a request would be decided. Write your own account number into this command:

```shell
aws iam simulate-principal-policy --policy-source-arn arn:aws:iam::YOUR_ACCOUNT_ID:role/rag-lambda-role --action-names s3:GetObject s3:PutObject --resource-arns arn:aws:s3:::acme-rag-docs/report.pdf --profile learn
```

The question is: "If this role wanted to read and write the file `report.pdf`, what would the answer be?" Look for `EvalDecision` in the result. For `s3:GetObject`, you see `allowed`, because your policy allows it. For `s3:PutObject`, you see `implicitDeny`. The word **implicit** means that nobody has forbidden it, but nobody has allowed it either. If a policy with a Deny were responsible, you'd see `explicitDeny`. No file is read or written here, and the bucket doesn't even have to exist.

### Step 6: The same with Python

Save this as `iam_inspect.py`. It prints everything about a role and then tests two actions:

```python
"""iam_inspect.py: shows the policies of a role and simulates two actions."""
import json

import boto3

ROLE_NAME = "rag-lambda-role"
session = boto3.Session(profile_name="learn")
iam = session.client("iam")

role = iam.get_role(RoleName=ROLE_NAME)["Role"]
print("Role ARN:", role["Arn"])
print("Trust policy:", json.dumps(role["AssumeRolePolicyDocument"], indent=2))

for policy in iam.list_attached_role_policies(RoleName=ROLE_NAME)["AttachedPolicies"]:
    print("Attached policy:", policy["PolicyName"])
for name in iam.list_role_policies(RoleName=ROLE_NAME)["PolicyNames"]:
    print("Inline policy:", name)

result = iam.simulate_principal_policy(
    PolicySourceArn=role["Arn"],
    ActionNames=["s3:GetObject", "s3:DeleteObject"],
    ResourceArns=["arn:aws:s3:::acme-rag-docs/report.pdf"],
)
for item in result["EvaluationResults"]:
    print(f'{item["EvalActionName"]:20} {item["EvalDecision"]}')
```

You can turn this into a real test. Write down what each role in your project must be able to do, and also what it must never be able to do, for example delete documents. If somebody later extends a policy too far, the test fails before the change reaches production.

This is how the folder of a small project looks:

```text
iam-lab/
├── policies/
│   ├── trust-lambda.json
│   └── rag-lambda-permissions.json
├── iam_inspect.py
└── requirements.txt     contains one line: boto3[crt]
```

The policies are files in Git, so changes to permissions are checked by a second person, just like changes to the code. Later, you'll no longer create roles with single commands, but describe them as code ([sub-topic 41](../topic_09_production_architecture/41_iac_ha_dr.md)).

### Step 7: Which permissions does this lab need?

Your daily user is an administrator and already has everything. If you had to write a small policy for this lab, it would need `iam:CreateRole`, `iam:PutRolePolicy` and `iam:AttachRolePolicy` to create the role, `iam:GetRole`, `iam:List*` and `iam:SimulatePrincipalPolicy` to look at it, and `iam:DeleteRole*` and `iam:DetachRolePolicy` to clean up.

You don't need any network settings. IAM exists once for the whole account, and you reach it over the public internet address of AWS.

### Step 8: The security rules that matter most

1. **Lock the root user away.** It gets MFA and no access keys, and you only use it for the few tasks that nobody else can do.
2. **People log in through IAM Identity Center, with MFA.** When somebody leaves the company, you switch them off in one place.
3. **Programs use roles, and each program has its own.** If five functions share one role, each of them can do what the other four need. And you can't change the role without risking the other four.
4. **Begin with a ready-made policy, and replace it later.** While you're learning, the policies from AWS are practical. For production, write your own with exactly the actions and resources that you need. **IAM Access Analyzer** helps you: it looks at what a role has really done in the last weeks, according to CloudTrail, and suggests a policy from it.
5. **Use conditions for sensitive actions.** With `aws:RequestedRegion`, you limit the Regions, with `aws:SourceVpce`, you allow requests only from your own network, and you can also demand that somebody has logged in with MFA.
6. **Clean up regularly.** Access Analyzer shows when a role or a permission was last used. What nobody has used for months can go.
7. **Never write credentials into code, Docker images, notebooks or Git.** This also applies to a "quick test", because these are the ones that get forgotten.

### Step 9: Errors you'll see and what they mean

| Error message | What it means | What to do |
|---|---|---|
| `AccessDenied`, `AccessDeniedException` or `UnauthorizedOperation` | No policy allows this action, or a Deny forbids it. The three names mean the same. Each service has its own | Read the whole message. It names the action, and often the resource too. Look for exactly this pair in your policy |
| `is not authorized to perform: sts:AssumeRole` | You wanted to take on a role. Either its trust policy doesn't name you, or you yourself have no permission for `sts:AssumeRole` | Check both sides: `Principal` in the trust policy of the role, and your own permissions |
| `The role defined for the function cannot be assumed by Lambda` | The trust policy doesn't contain `lambda.amazonaws.com`, or the role is only a few seconds old | Correct the trust policy. If it's right, wait for ten seconds and try again |
| `MalformedPolicyDocument` | The JSON isn't valid, or a part of it has the wrong name | Look for a comma too many at the end of a list, for the right `Version`, and for typing errors in the ARNs |
| `InvalidClientTokenId` | An access key is wrong or was deleted. Often it's an old one in an environment variable that you've forgotten | Delete `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` from your environment |
| `ExpiredToken` | Your temporary credentials have ended | Log in again with `aws login --profile learn` |

### Step 10: How to find the cause

Go through these questions in this order. The first ones are quick, and they solve most cases.

1. **Who am I really?** `aws sts get-caller-identity` shows it, and in Python the three lines from [Part E](#part-e-integration-with-ai-engineering-technologies). Often, the program uses another identity than you think.
2. **What exactly does the message say?** The end of a long message is often the best part. "Because no identity-based policy allows" means that a permission is missing. "With an explicit deny in a service control policy" means that the company forbids it, and your own policy can't change that.
3. **What does the simulation say?** Use the command from Step 5, or the **IAM Policy Simulator** in the console, with the action and the resource from the message.
4. **What did AWS record?** In CloudTrail, open the **Event history** and look for the failed call. There you see the `errorCode` and exactly which identity tried it.
5. **Is the policy itself in order?** IAM Access Analyzer checks its form, and it also warns you if it allows more than usual.

### Step 11: What it costs

IAM is free. But mistakes with IAM can become very expensive. When a key gets into the wrong hands, attackers start large servers with it and use them to generate cryptocurrency, and the bill goes to the owner of the account. Two things protect you: no permanent keys, and the budget alarm from [0: Set up your AWS account](00_set_up_aws.md).

### Step 12: Clean-up

A role can only be deleted when nothing is attached to it any more. So first you detach the policy of AWS, then you delete your inline policy, and at the end the role itself:

```shell
aws iam detach-role-policy --role-name rag-lambda-role --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole --profile learn
aws iam delete-role-policy --role-name rag-lambda-role --policy-name RagLambdaPermissions --profile learn
aws iam delete-role --role-name rag-lambda-role --profile learn
```

If you created `RagLambdaPermissions` in the console in Step 2, it's a separate policy and still exists. Delete it under **IAM > Policies**.

### Development versus production

| While you're learning or developing | In production |
|---|---|
| You have `AdministratorAccess` in your own account for exercises | Each program has a small policy of its own |
| Several functions share a role, so that you can try things quickly | One role per function or service |
| You create policies by clicking in the console | Policies are files in Git, and a second person checks every change |
| A star (`*`) as the resource, to begin with | Exact ARNs, and conditions for everything sensitive |

---

## PART G: Interview Preparation

**Question 1: What's the difference between an IAM user and an IAM role? Which one would you use for a Lambda function that calls Bedrock?**

**Answer:**
An IAM user is a permanent identity. It has a password, or access keys, or both, and they work until somebody changes or deletes them. A role has no permanent credentials. Somebody who's trusted takes it on through STS and receives temporary credentials: an access key ID, a secret key and a session token. After a certain time, usually one hour, they become worthless by themselves. A role also has two policies. The trust policy says who may take it on, and the permissions policy says what it may do.

For the Lambda function, I use a role, which is called the execution role there. Its trust policy names `lambda.amazonaws.com`. Its permissions allow `bedrock:InvokeModel` for exactly the model or the inference profile that the function uses, and writing logs to CloudWatch. In the code, I only create a boto3 client. It never sees a key.

**Why:**
Permanent keys that end up in the wrong place are the most common cause of incidents in the cloud. The interviewer wants to hear without hesitation that programs use roles.

**Real-world example:**
A Lambda function summarises uploaded documents. Its role allows only `s3:GetObject` for the upload bucket and `bedrock:InvokeModel` for one model. Even if somebody finds a hole in the code, they can't reach another bucket or another model with it.

**Possible follow-up question:**
How does the code in the Lambda function get these temporary credentials?

**Follow-up answer:**
Before the function starts, the Lambda service takes on the role and puts the credentials into three environment variables: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` and `AWS_SESSION_TOKEN`. boto3 looks for credentials in several places in a fixed order, and it finds these. Lambda also takes care that they're renewed in time, so my code doesn't have to think about it.

---

**Question 2: There's an Allow and a Deny for the same action. How does IAM decide?**

**Answer:**
At the beginning, the answer is always no. Then IAM collects all policies that apply to the request: the ones on the identity that asks, the ones on the resource, and the company-wide limits, such as SCPs, resource control policies, permissions boundaries and session policies. If a Deny in any of them fits, the request is refused, and nothing can change this. If there's no Deny, IAM looks at the limits. Each kind of limit that exists has to permit the action. After that, at least one policy on the identity or on the resource has to allow it. If none does, the answer stays no. So the short version is: a Deny always wins, and what nobody has allowed is forbidden.

**Why:**
This order explains nearly every confusing `AccessDenied`. It's also the reason why a security team can make rules that a single developer can't get around.

**Real-world example:**
A company allows its AI team `bedrock:*`. At the same time, an SCP forbids everything outside `ap-south-1` and `ap-south-2`, because the data must stay in India. A developer tries a new model in `us-east-1` and gets an `AccessDenied`, although their own role allows everything in Bedrock. Another Allow wouldn't help here.

**Possible follow-up question:**
An SCP allows `s3:*`, but the policy of the user doesn't mention S3. Can the user read from S3?

**Follow-up answer:**
No. An SCP never gives anybody a permission. It only says how far permissions may go at most. The user still needs an Allow in a policy of their own, or in the policy of the bucket. Without it, the request ends at the last step.

---

**Question 3: How do you give a GitHub Actions pipeline the right to deploy to AWS without storing access keys?**

**Answer:**
With OIDC. GitHub can give every workflow run a signed token that says which repository and which branch it belongs to. In IAM, I create an identity provider for `token.actions.githubusercontent.com`, so that AWS trusts these signatures. Then I create a role for the deployment. Its trust policy allows `sts:AssumeRoleWithWebIdentity`, but only under two conditions: the token must be intended for AWS (`sts.amazonaws.com`), and its `sub` value must name my repository and my branch, for example `repo:my-org@111111/rag-api@222222:ref:refs/heads/main`. The role itself may only do what a deployment needs, which is to upload images into one ECR repository and to update one ECS service. In the workflow, the action `aws-actions/configure-aws-credentials` fetches the token and takes on the role. The credentials are only valid for this one run.

**Why:**
Permanent keys in the settings of a pipeline are a well-known way into a company. With OIDC, there's nothing to steal, and the condition on `sub` keeps other repositories out.

**Real-world example:**
In the repository of a RAG application, every change that's merged into `main` builds a Docker image, uploads it to ECR and starts the new version on ECS. The role that does this can do nothing else, not even read the documents.

**Possible follow-up question:**
What happens if you forget the condition on `sub`?

**Follow-up answer:**
Then any workflow in any GitHub repository could take on my role, because GitHub gives all of them a valid token. That would be a serious security hole. So I always write my repository into the condition, and the branch or the environment too. One detail has changed recently: for repositories that were created after 15 July 2026, `sub` also contains the numbers of the owner and of the repository, as in my example. If I copy an older instruction without the numbers, the condition never fits, and the login fails.

---

**Question 4: A Lambda function gets `AccessDeniedException` for `bedrock:InvokeModel`, but its policy contains `"Action": "bedrock:InvokeModel"`. What do you check?**

**Answer:**
I go through it step by step, from the identity to the resource to the limits:

1. **Is the function really using this role?** I look at its configuration, and I print `sts.get_caller_identity()` once in the log.
2. **Does the `Resource` in the policy fit what's really called?** This is the most common cause. If the code uses an inference profile, the role needs permission for the profile **and** for the models in all Regions to which the profile can send the request. I also compare the Region and the model ID letter by letter.
3. **Is it the right action?** Streaming has an action of its own, `bedrock:InvokeModelWithResponseStream`. The Converse API uses the same permissions, so `Converse` needs `bedrock:InvokeModel`, and `ConverseStream` needs the one for streaming.
4. **Does something forbid it from above?** I look for an SCP that limits the Regions, for a permissions boundary on the role, and for conditions that aren't fulfilled.
5. **Is the model available for this account?** Some models have to be enabled first, or an agreement has to be accepted. The message is worded differently in this case, so I read it carefully.
6. **Is the policy brand new?** Then I wait for a few seconds and try again.

**Why:**
The question shows whether you search in a sensible order, or whether you immediately write `bedrock:*` for everything until it works.

**Real-world example:**
A team changed from a model ID to an inference profile, because it offers more capacity. From then on, all calls were refused. The policy still only contained the ARN of the model. When they added the ARN of the profile and the ARNs of the models in the other Regions, it worked.

**Possible follow-up question:**
Would you attach `AmazonBedrockFullAccess` to solve it?

**Follow-up answer:**
In a development account, I might do it for a minute, to find out whether it's a question of permissions at all. In production, no. With full access, the function could call every model, including the most expensive ones, and even change or delete other things in Bedrock. The right repair is to add exactly the missing action and the missing ARN.

---

**Question 5: What's the confused deputy problem, and how do you prevent it?**

**Answer:**
A deputy is somebody who acts on behalf of others. Here it's an AWS service that has the right to do something in my account, and that a stranger uses for their own purposes. An example: I allow the service SNS, `sns.amazonaws.com`, to start my Lambda function. But SNS is the same service for all customers of AWS. So a topic in somebody else's account could start my function too, because my rule only says "SNS may do this". I prevent this with a condition in the policy: `aws:SourceArn` names the exact topic, bucket or agent that I mean, and `aws:SourceAccount` names my own account. If another company takes on a role in my account, I also demand an **external ID**.

**Why:**
The name of a service in a policy looks very precise, but it stands for all customers of this service. Only the condition says whose topic or bucket it must be.

**Real-world example:**
A Lambda function is a tool of an agent in Bedrock. Its policy allows `bedrock.amazonaws.com` to start it, and with `aws:SourceArn` only for this one agent. No other agent in the world can call the function.

**Possible follow-up question:**
What's an external ID for?

**Follow-up answer:**
Imagine that we use a monitoring service from another company, and it takes on a role in our account to read our metrics. It does the same for hundreds of customers. If one of those customers entered the ARN of our role in their own settings, the service would fetch our data for them, without noticing. That's why the provider gives every customer a different value, the external ID, and our trust policy demands it. With a foreign ID, the request is refused.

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

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_01_foundations_and_iam/02_iam_fundamentals.md)*
