# 8: AWS Secrets Manager

**[Topic 2: Storage, compute and network](../README.md#topic-2-storage-compute-and-network)** · **Sub-topic 8 of 43** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [7: AWS Security Groups](07_security_groups.md) · **Next:** [9: AWS KMS](09_aws_kms.md)

---

## PART A: Topic Overview

### What Secrets Manager is, explained from scratch

Your chatbot needs a database password to read embeddings. Perhaps it also needs a key for a second LLM provider, and a token to create tickets in Jira. These values have one thing in common: anyone who knows them can use them. They're called **secrets**.

Where do you put them? On your laptop, the usual answer is a file named `.env`. That's all right for a first test. In a real project, it leads to trouble. The file is accidentally pushed to GitHub. It's copied into the Docker image, and everyone who can download the image can read it. A colleague sends it in a chat. After a year, nobody knows how many copies exist.

**AWS Secrets Manager** is a central, encrypted place for such values. Your code doesn't contain the password any more. It contains only the **name** of the secret, and asks for the value when it needs it:

```python
sm = boto3.client("secretsmanager")
secret = sm.get_secret_value(SecretId="prod/rag-api/pgvector")["SecretString"]
```

The name isn't secret. You can put it on GitHub. Without permission, nobody can do anything with it.

### Isn't this just moving the problem?

This is a good question that many beginners ask. If my program needs a password to get the password, haven't I gained nothing?

The answer is the IAM role from [sub-topic 2](../topic_01_foundations_and_iam/02_iam_fundamentals.md). Your program doesn't need a password to ask Secrets Manager. AWS already knows who it is, because it's running with its role. The role says: "This program may read exactly this one secret." So the chain ends with an identity that AWS gives, not with another password that you have to hide somewhere.

### Why it's especially important for AI applications

An ordinary web application often has one secret, the database password. An AI application collects many: keys for LLM providers, for vector databases such as Pinecone, for monitoring tools, and one for every external system that an agent uses.

LLM keys are a particularly popular target. Whoever has yours can use expensive models at your cost, and stolen keys are resold. Database passwords open the way to all your company's documents.

There's also a danger that ordinary applications don't have. **AI applications record a lot of text.** Prompts, tool calls and intermediate results are saved so that you can find mistakes. If a secret gets into a prompt or into the state of an agent, it's suddenly in the logs, in the monitoring tool and possibly in the chat history. [Part H](#part-h-production-notes-and-troubleshooting) explains how to prevent this.

### What it does for you

**It encrypts and guards.** Only roles with permission can read a secret, and each secret can have its own permission.

**It keeps a record.** CloudTrail notes who read which secret and when. The value itself isn't recorded.

**It can change passwords automatically.** This is called rotation, and is the most important difference from a simple encrypted file.

**It keeps old versions,** so a wrong change can be undone.

### When you don't need it

Not everything in a configuration is secret. The model ID, the temperature and the number of search results can be read by anyone. These belong in **Parameter Store** or **AppConfig** ([sub-topic 14](../topic_03_serverless_applications/14_step_functions_appconfig.md)). Parameter Store can also save values in encrypted form, and in its simple version it costs nothing, but it can't change passwords by itself.

And the best secret is the one that doesn't exist. For Bedrock, S3 or DynamoDB, you need no key, because the IAM role is enough. If someone wants to store an AWS access key in Secrets Manager, ask first why the program doesn't have a role.

| What you want to store | Where it belongs |
|---|---|
| Database password | Secrets Manager |
| Key for an external LLM provider or a tool | Secrets Manager |
| Model ID, number of search results, address of a service | Parameter Store or AppConfig |
| Switch such as "use the new prompt" | AppConfig |
| AWS access key | nowhere: use a role |

---

## PART B: Important Concepts, Explained One at a Time

### 1. A secret has a name and a value

The **name** should say what it is and where it belongs. A good pattern is `environment/application/purpose`, for example `prod/rag-api/pgvector`. Later, you can give a role access to everything that begins with `prod/rag-api/`.

The **value** is a text. For a database, you usually store several things together in JSON:

```json
{
  "username": "rag_app",
  "password": "an-example-only",
  "host": "my-cluster.cluster-abc.ap-south-1.rds.amazonaws.com",
  "port": 5432
}
```

This has the advantage that your program gets everything it needs with one call. A value can be up to 64 KB, which is plenty.

One detail causes errors: AWS adds a hyphen and six random characters to the address (ARN) of the secret. If you write the address by hand in an IAM policy, end it with `-*` or `/*`, otherwise it won't match.

### 2. What happens when your code asks for a secret

In the short time of the call, several things happen:

1. Your program sends a signed request with its role.
2. Secrets Manager checks whether this role may read this secret.
3. The secret is stored in encrypted form. Secrets Manager asks KMS to decrypt it, and KMS checks whether the role may use the key.
4. The value is sent back over an encrypted connection.
5. CloudTrail records the access.

You see from step 3 that there may be **two** permissions: `secretsmanager:GetSecretValue`, and also `kms:Decrypt` if you use your own key. If you use the standard key of AWS, you don't need to worry about the second one.

### 3. Don't ask each time: caching

A call takes some tens of milliseconds and costs a little. If you ask again for each user request, you make every answer slower and pay for the same answer a thousand times.

So your program remembers the value in memory for some time, for example ten minutes. This is called **caching**. AWS offers a ready-made Python library for it, `aws-secretsmanager-caching`, and an extension for Lambda.

But a cache has a weakness. If the password has been changed in the meantime, your program still has the old one. That's why good code has a second rule: **if the login fails, get the secret again and try once more.** With this, your application survives a password change without anyone having to restart it.

### 4. Changing passwords automatically: rotation

Why should you change a password that nobody has stolen? Because you often don't know whether it was stolen. If it's changed every 30 days, an old copy is worthless after 30 days at the latest.

By hand, nobody likes to do this. You need to change it in the database and in the application at the same moment, otherwise the application fails. Secrets Manager does it in four steps:

1. It creates a new password and saves it as "coming soon".
2. It sets the new password in the database.
3. It logs in with it as a test.
4. Only if this works does it make the new password the current one.

If something goes wrong in step 2 or 3, the old one stays current. For the databases from Amazon, a large part of this is already prepared. For others, you write a Lambda function that does these four steps.

### 5. The labels on the versions

In these steps, there are several versions of the same secret for a while. Secrets Manager marks them with labels:

- `AWSCURRENT` is the one that's valid now. Your code gets it automatically.
- `AWSPENDING` is the new one that's still being tested.
- `AWSPREVIOUS` is the one before.

You rarely need to use them yourself. But if a wrong value was saved, you can use `AWSPREVIOUS` to return to the last one.

### 6. Changing without interruption: two users

There's a critical moment in rotation. The database already accepts only the new password, but some of your containers still have the old one in memory. New connections fail for a short time.

One solution is the "try again" rule from [section 3](#3-dont-ask-each-time-caching). An even smoother one uses **two database users**, for example `rag_app` and `rag_app_clone`. They have the same rights. At each rotation, only the password of the one that's **not in use** is changed, and then the secret points to it. The other one still works with its old password. Programs with the old value in memory can continue until they ask again.

This method is called **alternating users**. It's a popular interview answer to "How do you change a password without downtime?"

```text
              user rag_app          user rag_app_clone       the secret points to
before        password A            password B (old)         rag_app
rotation 1    password A valid      gets password C          rag_app_clone
rotation 2    gets password D       password C valid         rag_app

Only the one that's not in use is changed, so programs with the old value go on working.
```

**How to read this diagram**

Each line is a moment in time. In the two middle columns are the two database users, and on the right is the one that your programs are using at the moment.

1. **Before:** the secret points to `rag_app` with password A.
2. **Rotation 1:** `rag_app_clone`, the one that nobody is using, gets the new password C. Only then does the secret point to it. `rag_app` with password A **remains valid**.
3. **Rotation 2:** now it's the other way round. `rag_app` gets password D, and the secret points to it again. Password C remains valid.

What's this good for? Your containers remember the password for some minutes. A container that still has the old value can go on working with it, because it hasn't been changed. If there were only one user, all the programs would have wrong passwords for a moment, and you'd see errors with every rotation.

### 7. Keys that nobody can change automatically

For the key of an external LLM provider, there's often no way for AWS to create a new one. Then you do it by hand, but in the right order:

1. Create a second key at the provider.
2. Save it in Secrets Manager.
3. Wait until all programs have the new one. This takes as long as your cache.
4. Check at the provider that the old key is no longer used.
5. Only now delete the old one.

If you delete the old one first, your application is down until the last program has the new one. Write this order down so that a colleague can follow it on a stressful day.

### 8. How the secret gets into your program

There are two ways, and they need permissions in different places.

**Your program asks for it itself** with boto3. Then the role of your program needs the permission. The program can ask again at any time and thus notices changes.

**The platform puts it in at the start.** In ECS, you write in the container settings: "Take this secret and give it to the program as the environment variable `DB_PASSWORD`." Your code remains simple. But the value is read **only at the start**. If the password changes, the container still has the old one until it's restarted. And here, it isn't the role of your program that needs the permission, but the **task execution role**, because ECS itself reads the secret before your program runs.

Many people give the permission to the wrong role and then don't understand why the container doesn't start. Remember: whoever reads the secret needs the permission.

In Lambda, you use the first way, best with the extension. In Kubernetes, there's an add-on that provides secrets as files.

### 9. Databases that manage their password themselves

When you create an Aurora or RDS database, you can choose that AWS manages the main password itself. It's then created in Secrets Manager, and AWS changes it regularly. No human ever sees it.

For new databases, this is the best choice. But don't use this main user in your application. It may do everything. Create a separate user for your program that may only do what it needs.

### 10. Access from another account and from a private network

A secret can have its own policy, just like a bucket. With it, a role from another account can read it. For this, the secret must be encrypted with your own KMS key, because the standard key of AWS can't be shared with other accounts.

If your program runs in a private subnet without internet access, it needs an endpoint for Secrets Manager ([6: Amazon VPC](06_amazon_vpc.md)). Otherwise, it hangs at the very first step, when starting.

### 11. Deleting, with a safety net

When you delete a secret, it isn't gone immediately. By default, it can still be restored for 30 days, and you can shorten that to 7. This is helpful, because you often only notice afterwards that another program was still using it.

As a result, you can't immediately create a new one with the same name. In exercises, this is annoying. There, you can force immediate deletion, but never do that in production.

### 12. What it costs

You pay a small amount per secret and month, and a very small amount per 10,000 calls. For ten secrets, this hardly matters. It becomes noticeable in two cases: if you store each configuration value as its own secret, or if you fetch the secret again for each user request.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: Your program asks for a secret

```mermaid
sequenceDiagram
    participant App as Your FastAPI application
    participant SM as Secrets Manager
    participant KMS as KMS
    App->>SM: I need prod/rag-api/pgvector (signed with my role)
    SM->>SM: May this role read this secret?
    SM->>KMS: Please decrypt
    KMS-->>SM: Decrypted
    SM-->>App: The value, over an encrypted connection
    App->>App: Remember it for 10 minutes
```

**How to read this diagram**

Time runs from top to bottom. There are three participants: your program, Secrets Manager and KMS.

1. Your program asks for the secret by its **name**. There's no password in this request. It identifies itself with its IAM role.
2. Secrets Manager asks IAM: may this role read this secret? If not, it ends here with `AccessDenied`.
3. The value is stored encrypted. So Secrets Manager has it decrypted by KMS.
4. Your program receives the value over an encrypted connection.
5. It remembers the value for 10 minutes. For the next requests, none of the steps above are repeated.

The last line saves time and money: without it, there'd be a call for every question that a user asks. But don't remember it for ever, because then your program wouldn't notice when the password has been changed.

Official overview: [What is AWS Secrets Manager?](https://docs.aws.amazon.com/secretsmanager/latest/userguide/intro.html)

### Diagram 2: A password is changed

```mermaid
flowchart LR
    V1["Password 1<br/>is used"] --> S1["Create password 2<br/>AWSPENDING"]
    S1 --> S2["Set it in<br/>the database"]
    S2 --> S3{"Does the login<br/>work?"}
    S3 -->|"yes"| OK["Password 2 is AWSCURRENT<br/>password 1 is AWSPREVIOUS"]
    S3 -->|"no"| BACK["Password 1 stays<br/>AWSCURRENT, alarm"]
```

**How to read this diagram**

Read it from left to right. AWSPENDING, AWSCURRENT and AWSPREVIOUS are labels that are attached to a version of the password.

1. At the start, password 1 is being used.
2. A function creates password 2. It gets the label **AWSPENDING**: it exists, but nobody uses it yet.
3. The function sets it in the database.
4. **The diamond:** it tries to log in with the new password.
5. **It works:** password 2 becomes AWSCURRENT. From now on, programs that ask get this one. Password 1 becomes AWSPREVIOUS.
6. **It doesn't work:** password 1 stays AWSCURRENT, and you get an alarm. For the users, nothing has changed.

The important thing is the order. The test comes **before** the change. A password that doesn't work never becomes the current one.

Official explanation: [How rotation works](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html)

### Diagram 3: Two ways into a container

```mermaid
flowchart TB
    S["Secret"] -->|"way 1: ECS reads it at the start<br/>task execution role"| E["Environment variable"]
    E --> A["Your program"]
    S -->|"way 2: the program asks itself<br/>task role"| A
```

**How to read this diagram**

The secret is at the top, your program at the bottom. There are two ways between them.

**Way 1, on the left:** ECS reads the secret **before** your program starts, and puts it into an environment variable. Your code only reads `os.environ`. This needs a permission on the **task execution role**. The disadvantage: if the secret changes, the container still has the old value until it's restarted.

**Way 2, on the right:** your program asks Secrets Manager itself while it's running. This needs a permission on the **task role**. A bit more code, but a changed password arrives without a restart.

The name of the role on each arrow is the important part. If you give the permission to the wrong one, the container doesn't start (way 1) or you get `AccessDenied` in your program (way 2).

Official reference: [Pass Secrets Manager secrets to ECS containers](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/specifying-sensitive-data.html)

---

## PART D: AI Engineering Use Case

### The business problem

A software company runs a RAG platform. In an inspection, two things are noticed. The key for an external LLM provider is in a `.env` file **in the Docker image**. And the database password hasn't changed for two years. At least five former employees knew it. The company wants to solve both without its customers noticing.

### The design

```mermaid
flowchart LR
    ECS["FastAPI containers"] -->|"ask, remember for 10 minutes"| SM["Secrets Manager"]
    SM --- S1["Database login<br/>changes every 30 days"]
    SM --- S2["Key for the external LLM<br/>changed by hand"]
    S1 --> ROT["Rotation function"]
    ROT -->|"sets the new password"| AUR["Aurora with pgvector"]
    ECS --> AUR
    ECS -->|"no key needed, IAM role"| BR["Bedrock"]
    ECS --> EXT["External LLM provider"]
```

**How to read this diagram**

Begin at the containers on the left. Five things go on from there.

1. They ask **Secrets Manager** for the values and remember them for 10 minutes.
2. Secrets Manager holds two secrets: the database login, which changes every 30 days by itself, and the key for the external provider, which has to be changed by hand, because AWS can't create a key at another company.
3. The **rotation function** belongs to the database login. It sets the new password in Aurora, so that the secret and the database always fit together.
4. With the login, the containers connect to **Aurora**. With the key, they call the **external LLM provider**.
5. **Bedrock** has no secret at all. The IAM role is enough.

Look at the last point again: it's the best kind of secret, one that doesn't exist. What isn't stored can't be stolen and doesn't have to be changed.

### Building it, decision by decision

**First, the most urgent thing: the key in the image.** Is it enough to remove the file and build a new image? No. The old images are still stored, and the key is in every one of them. Even within an image, deleting it in a later step doesn't help, because the earlier layers can still be read. A key that was once in an image counts as **known**. The company creates a new one, stores it in Secrets Manager, and then deletes the old one at the provider.

**Second: how does the program get it?** The team lets the program ask for it itself, instead of having ECS put it in at the start. The reason is the rotation: the program should notice a change without a restart. It remembers the value for ten minutes.

**Third: how does the database password change without an interruption?** With two alternating users. The team also adds the rule "if the login fails, fetch the secret again and try once". It first tries the first rotation in the test environment while a load test is running. Not one request fails.

**Fourth: who may read what?** The role of the application may read exactly these two secrets. Production and test have separate secrets in separate accounts. No developer can read the production password, and it turns out that nobody needs to.

### What about Bedrock?

In the diagram, there's no secret on the arrow to Bedrock. The program uses its role. There's nothing to store, change or lose. In an interview, this is a strong argument when you're asked why a company should choose Bedrock instead of the direct API of a provider.

### What can go wrong

**The rotation function can't reach the database.** It needs a way through the network and a rule in the security group of the database. If it fails, the old password stays valid, and the application continues to run. But without an alarm, nobody notices that nothing has been changed for months. So set an alarm for failed rotations.

**Secrets Manager can't be reached when starting.** Then the program should stop with a clear message, instead of starting and failing with each request.

**Someone saves an invalid value by hand.** With `AWSPREVIOUS`, you can go back.

---

## PART E: Integration with AI Engineering Technologies

### boto3: save a secret and read it again

```python
import json
import boto3

secrets = boto3.Session(profile_name="learn", region_name="ap-south-1").client("secretsmanager")

secrets.create_secret(
    Name="dev/rag-lab/first-try",
    SecretString=json.dumps({"username": "rag_app", "password": "an-example-only", "host": "localhost"}),
    Tags=[{"Key": "project", "Value": "rag-lab"}],
)

answer = secrets.get_secret_value(SecretId="dev/rag-lab/first-try")
login = json.loads(answer["SecretString"])
print(login["username"])      # never print the password
```

Secrets Manager stores a text and doesn't care what's in it. `json.dumps` turns the dictionary into a text before it's saved, and `json.loads` turns the text back into a dictionary after reading. If you forget the second step, `login["username"]` ends in an error, because a text has no fields.

In real life, your application only **reads** secrets. They're created by a person or by a tool, and the role of the application has no permission for `create_secret` at all.

### FastAPI: ask once, then remember it

This is the file `config.py`, which you can use in almost every project. It asks Secrets Manager only if it doesn't know the value yet, or if the value is older than ten minutes:

```python
"""config.py: fetches secrets and remembers them for ten minutes"""
import json
import time

import boto3

TTL_SECONDS = 600
_client = boto3.client("secretsmanager", region_name="ap-south-1")
_cache: dict[str, tuple[float, dict]] = {}


def get_secret(name: str) -> dict:
    now = time.monotonic()
    if name in _cache:
        fetched_at, value = _cache[name]
        if now - fetched_at < TTL_SECONDS:
            return value
    print("asking Secrets Manager for", name)
    value = json.loads(_client.get_secret_value(SecretId=name)["SecretString"])
    _cache[name] = (now, value)
    return value


def forget(name: str) -> None:
    _cache.pop(name, None)
```

`_cache` is a normal dictionary. For each name, it remembers two things: the moment of the last request, and the value. TTL means "time to live", so how long a value may be used. `time.monotonic()` is a clock that only runs forwards. It's better here than the normal time, which can jump when the computer adjusts its clock. The line with `print` only shows the name of the secret and never the value.

`forget` is for the rule from [Part B, section 3](#3-dont-ask-each-time-caching): if a login fails, get the secret again and try once more. For a database, it looks like this:

```python
"""db.py: connects to the database and survives a changed password"""
import psycopg

from app.config import forget, get_secret

SECRET = "dev/rag-lab/vector-db"


def open_connection() -> psycopg.Connection:
    db = get_secret(SECRET)
    return psycopg.connect(host=db["host"], port=db["port"], dbname="postgres",
                           user=db["username"], password=db["password"])


def connect() -> psycopg.Connection:
    try:
        return open_connection()
    except psycopg.OperationalError as error:
        if "password authentication failed" not in str(error):
            raise
        forget(SECRET)                 # somebody has probably changed the password
        return open_connection()       # the second attempt fetches the new one
```

Note that the program doesn't repeat every error. If the database can't be reached at all, a new password doesn't help, and the error is passed on. And it tries only **once** more. If the new password is wrong too, something else is the matter.

If you'd rather not write this yourself, there's a ready-made library from AWS. Install it with `pip install aws-secretsmanager-caching`:

```python
import boto3
from aws_secretsmanager_caching import SecretCache

client = boto3.Session(profile_name="learn", region_name="ap-south-1").client("secretsmanager")
cache = SecretCache(client=client)
text = cache.get_secret_string("dev/rag-lab/vector-db")
```

It returns the text, so you still need `json.loads`. By default, it asks again after one hour. After a failed login, call `cache.refresh_secret_now("dev/rag-lab/vector-db")`, which does the same as our `forget`.

### LangChain and LangGraph: hand over the key, and keep it out of the state

Most libraries look for the key in an environment variable. That's convenient, but then it often ends up in the image or in the settings of a container. Fetch it and hand it over yourself:

```python
from langchain_openai import ChatOpenAI

from app.config import get_secret

key = get_secret("dev/rag-lab/llm-key")["api_key"]
fallback_llm = ChatOpenAI(model="gpt-6.2-sol", api_key=key)
```

For the vector store on PostgreSQL, you build the address of the database from the parts of the secret. Here's a trap: passwords that a machine has created often contain characters such as `/`, `@` or `#`, and these have a special meaning in an address. `quote_plus` replaces them, so that the address stays valid:

```python
from urllib.parse import quote_plus

from app.config import get_secret

db = get_secret("dev/rag-lab/vector-db")
connection = (f'postgresql+psycopg://{db["username"]}:{quote_plus(db["password"])}'
              f'@{db["host"]}:{db["port"]}/postgres')
```

**In LangGraph**, there's one more rule. A tool that needs a token fetches it itself, at the moment when it's called, with `get_secret`. Never put it into the state of the graph. LangGraph saves this state in a database after each step, and then your token would be there in plain text.

### Lambda: the ready-made extension

AWS offers an extension for Lambda. You add it as a **layer**, and it then runs as a small helper beside your function. It fetches the secrets and remembers them, even between several calls. Your function asks it over a local address:

```python
import json
import os
import urllib.request


def get_secret(name: str) -> dict:
    request = urllib.request.Request(
        f"http://localhost:2773/secretsmanager/get?secretId={name}",
        headers={"X-Aws-Parameters-Secrets-Token": os.environ["AWS_SESSION_TOKEN"]},
    )
    with urllib.request.urlopen(request, timeout=3) as response:
        answer = json.loads(response.read())
    return json.loads(answer["SecretString"])


def handler(event, context):
    key = get_secret("prod/rag/external-llm-key")["api_key"]
    # call the model with the key here
    return {"statusCode": 200, "body": "ok"}
```

The header with the session token proves to the helper that the request really comes from your function. You don't need boto3 for this, so the function also starts a bit faster. `json.loads` appears twice, because the answer of the helper is JSON, and the secret within it is JSON as well.

### Docker and ECS: hand over the secret at the start

First, the most important rule: a `.env` file never belongs in an image. Whoever has the image can read it, and even if you delete the file in a later line of the Dockerfile, it stays in the older layer. Write `.env` into the file `.dockerignore`.

On ECS, you write in the task definition which secret the container should get as an environment variable:

```json
"secrets": [
  {
    "name": "DB_PASSWORD",
    "valueFrom": "arn:aws:secretsmanager:ap-south-1:123456789012:secret:prod/rag/pgvector-app-AbCdEf:password::"
  }
]
```

The task definition contains only the address of the secret and not the value. The end, `:password::`, says that only this one field of the JSON text should be handed over. The two colons after it stay empty. You could name a certain version there.

Remember from Part B, section 8: the value is read once, when the container starts. After a change of the password, you need new containers. If your application should notice changes by itself, it has to fetch the secret with `get_secret`.

---

## PART F: Practical Implementation

> **Cost:** you pay a small amount per month for each secret, calculated by the hour, and a tiny amount per 10,000 requests. If you delete the secrets of this lab today, it costs less than one rupee, and the credits of a new account cover it.

You'll save two secrets, once by clicking and once with commands. Then you'll change one and see what happens to the old version, and at the end a small API uses the secret without ever showing it.

### Step 1: What you need

You need the profile `learn` from [0: Set up your AWS account](../topic_01_foundations_and_iam/00_set_up_aws.md), and Python with boto3. Use only invented values in this lab, never a real key.

### Step 2: Create a secret in the console

1. Open **Secrets Manager** and choose **Store a new secret**.
2. As the type, choose **Other type of secret**. The other types are for databases, where AWS already knows which fields it needs.
3. Under **Key/value pairs**, write `api_key` on the left and `dummy-value-for-lab` on the right. As the encryption key, leave `aws/secretsmanager`. This is the standard key of AWS, and it's free. Choose **Next**.
4. As the name, enter `dev/rag-lab/llm-key`. Write a short description, and add the tag `project` with the value `rag-lab`. Choose **Next**.
5. Leave automatic rotation switched off. It needs a program that can create a new key at the provider, and for our invented key, there's no provider. Choose **Next**, and then **Store**.
6. Open the secret again. You don't see the value at first. Only when you choose **Retrieve secret value** does it appear. AWS records that you did this.
7. Look at the **Secret ARN**. At the end, there are the six random characters from Part B, section 1. Further down, under **Sample code**, AWS shows you ready-made code for several languages.

### Step 3: The same with commands

A secret doesn't belong directly in a command, because your terminal remembers every command that you've ever typed. So create a file called `db.json`:

```json
{"username": "rag_app", "password": "an-example-only", "host": "localhost", "port": 5432}
```

Now create a second secret from it, and then read the first one:

```shell
aws secretsmanager create-secret --name dev/rag-lab/vector-db --secret-string file://db.json --tags "Key=project,Value=rag-lab" --profile learn
aws secretsmanager get-secret-value --secret-id dev/rag-lab/llm-key --query SecretString --output text --profile learn
```

**Delete the file `db.json` afterwards.** Its job is done, and it's the only place where the password is still in plain text.

### Step 4: Change a value, and find the old one again

Create a file called `new-key.json` with a new value:

```json
{"api_key": "dummy-value-number-2"}
```

```shell
aws secretsmanager put-secret-value --secret-id dev/rag-lab/llm-key --secret-string file://new-key.json --profile learn
aws secretsmanager list-secret-version-ids --secret-id dev/rag-lab/llm-key --profile learn
aws secretsmanager get-secret-value --secret-id dev/rag-lab/llm-key --version-stage AWSPREVIOUS --query SecretString --output text --profile learn
```

`put-secret-value` doesn't overwrite anything, but adds a new version. In the list from the second command, you see two versions. The new one has the label `AWSCURRENT`, and the old one now has `AWSPREVIOUS`. The third command reads the old one. This is your way back if somebody has saved a wrong value.

One more command is useful in daily work. It shows everything **about** a secret, for example when it was last changed and which key encrypts it, but never the value. So you can also show the result to a colleague:

```shell
aws secretsmanager describe-secret --secret-id dev/rag-lab/llm-key --profile learn
```

### Step 5: Use the secret in a small API

Create this folder, with `config.py` from Part E:

```text
secrets-lab/
├── app/
│   ├── config.py         get_secret() with the memory of ten minutes
│   └── main.py           the API
├── requirements.txt      boto3[crt], fastapi, uvicorn, one per line
└── .gitignore            contains .env and *.json with secrets
```

This is `main.py`. It proves that the key was found, but doesn't give it away:

```python
"""main.py: uses the secret, but never shows it"""
from fastapi import FastAPI

from app.config import get_secret

app = FastAPI()


@app.get("/health")
def health() -> dict:
    key = get_secret("dev/rag-lab/llm-key")["api_key"]
    return {"llm_key_loaded": len(key) > 0}
```

There's no profile in the code, because it should run on AWS later without any change. So tell your terminal which one to take, and then start the API in the folder `secrets-lab`:

**Windows (PowerShell):**

```powershell
$env:AWS_PROFILE = "learn"
uvicorn app.main:app
```

**Mac and Linux:**

```bash
export AWS_PROFILE=learn
uvicorn app.main:app
```

Open `http://127.0.0.1:8000/health` in the browser and reload the page several times. In the terminal, the line `asking Secrets Manager for dev/rag-lab/llm-key` appears only **once**, although you've sent several requests. That's the cache at work. If you now change the secret as in step 4, the API still has the old value for up to ten minutes. This is exactly the situation for which `forget` was written.

### Step 6: Which permissions does the application need?

You need a lot of permissions for the lab, but the application only needs to read. Its role gets this policy:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "secretsmanager:GetSecretValue",
      "Resource": "arn:aws:secretsmanager:ap-south-1:YOUR_ACCOUNT_ID:secret:dev/rag-lab/*"
    },
    {
      "Effect": "Allow",
      "Action": "kms:Decrypt",
      "Resource": "arn:aws:kms:ap-south-1:YOUR_ACCOUNT_ID:key/YOUR_KEY_ID",
      "Condition": {
        "StringEquals": {"kms:ViaService": "secretsmanager.ap-south-1.amazonaws.com"}
      }
    }
  ]
}
```

The first part permits everything that begins with `dev/rag-lab/`. Here you see why a good pattern for names is worth it. You need the second part only if you use a **KMS key of your own**. The condition says: this role may use the key, but only through Secrets Manager, and not for anything else.

### Step 7: Network

If your application is in a private subnet, it needs a way to Secrets Manager: an interface endpoint with the name `com.amazonaws.ap-south-1.secretsmanager`, or a NAT gateway. A function for rotation even needs **two** ways: one to Secrets Manager, and one to the database whose password it should change. If one is missing, the rotation gets stuck halfway.

### Step 8: The security rules that matter most

1. **One secret for each login and each environment,** with a name such as `prod/rag-api/pgvector`.
2. **Every role may only read what it needs,** by the beginning of the name or by tags.
3. **For very sensitive secrets, use a KMS key of your own,** and always if another account should read them.
4. **Switch on rotation wherever it's possible,** and set an alarm for when it fails.
5. **Remember the value for some minutes, but fetch it again if a login fails.**
6. **Never write a secret into a log, a prompt, a trace or the state of an agent.**
7. **Let a tool search for secrets in your code** as a last safety net, for example the secret scanning of GitHub or `git-secrets`.

### Step 9: Errors you'll probably meet

| Error message | What it means | What to do |
|---|---|---|
| `ResourceNotFoundException` | There's no secret with this name in this Region | Check the name and the Region. From another account, you need the complete ARN |
| `AccessDeniedException` | The role isn't allowed to read it, or it may not use the key | Add `secretsmanager:GetSecretValue`, for your own key also `kms:Decrypt`, and look at the policy of the secret |
| `DecryptionFailure` | Secrets Manager can't use the KMS key | Look at the key policy, and whether the key is switched off |
| `InvalidRequestException`, with "scheduled for deletion" or "marked for deletion" | The secret was deleted and is still in the waiting time | Bring it back with `restore-secret`, or choose another name |
| A version keeps the label `AWSPENDING` | The rotation stopped halfway | Look into the log of the rotation function and check its way to the database, then start the rotation again |
| The ECS task doesn't start: `unable to pull secrets` | The **execution role** has no permission, or there's no way to Secrets Manager | Give the permission to this role, or create the endpoint |

### Step 10: How to find the cause

**Look into CloudTrail.** Every reading of a secret is recorded there with the name `GetSecretValue`: who it was, when, and whether it was allowed. If a secret has got into the wrong hands, this is also where you begin.

**Read the log of the rotation function** in CloudWatch. It shows in which of the four steps it stopped.

**Ask with `describe-secret`** whether rotation is switched on, and when it last worked.

### Step 11: What costs money

You pay per secret and month, and copies in other Regions count as well. The requests cost almost nothing, as long as you remember the value. So you can save like this: put values that belong together into one secret, for example user, password and address of the same database. Settings that aren't secret don't belong here at all. In Parameter Store, they're free in the standard version.

### Step 12: Clean-up

```shell
aws secretsmanager delete-secret --secret-id dev/rag-lab/llm-key --force-delete-without-recovery --profile learn
aws secretsmanager delete-secret --secret-id dev/rag-lab/vector-db --force-delete-without-recovery --profile learn
aws secretsmanager delete-secret --secret-id dev/rag-lab/first-try --force-delete-without-recovery --profile learn
```

If you haven't run the first example from Part E, the last command reports that this secret doesn't exist, and that's fine. The long option deletes at once, without the waiting time of 30 days. For a lab, that's right, because you can use the names again. In production, never use it. Also delete the two JSON files if they're still there.

### Development versus production

| While you're learning or developing | In production |
|---|---|
| A `.env` file on your own computer that's in `.gitignore`, or a separate secret for development | Secrets Manager with rotation, a KMS key of your own, and a private endpoint |
| You change values by hand | AWS changes them automatically, and an alarm tells you if it fails |
| You may read all secrets of your lab | Every role reads only its own secrets |

---

## PART G: Interview Preparation

**Question 1: Your AI application on AWS uses a model from an external provider. How do you handle the API key?**

**Answer:**
I store the key in Secrets Manager, with a name that contains the environment, for example `prod/rag-api/llm-provider`, and encrypt it with a KMS key of our own. The role of the application may read exactly this one secret and use this one key, nothing else. The application fetches the key when it starts, through a private endpoint, and remembers it in memory for some minutes. If the provider refuses the key, the application fetches it again. The key is never in the code, in the image, in a log, in a trace or in a prompt. With CloudTrail, I can see who has read it. To change it, I create a second key at the provider, save it as a new version, wait until all containers have it, and only then delete the old one.

**Why:**
The interviewer wants to hear the whole life of a secret: where it's stored, who may read it, how the program gets it, and how it's changed.

**Real-world example:**
An agent uses Bedrock, and if Bedrock refuses requests because there are too many, it switches to an external model. The key for this is in Secrets Manager, and each container fetches it only once every ten minutes.

**Possible follow-up question:**
Why don't you simply use an environment variable?

**Follow-up answer:**
If the value is written directly in the settings of the container or the function, everybody who may look at these settings can read it. It also likes to end up in images and in the logs of the pipeline, and to change it, I have to deploy again. With Secrets Manager, the value is encrypted in one place, I decide who may read it, and I can see who did. The application may still get it as an environment variable at the start, but then the settings contain only the address of the secret.

---

**Question 2: When do you use Secrets Manager, and when Parameter Store?**

**Answer:**
Secrets Manager is for real secrets, especially if they have to be changed regularly. It can do this automatically, it can share secrets with other accounts and copy them to other Regions, and a value may have up to 64 KB. For this, I pay a small amount per secret and month. Parameter Store is for settings. They're arranged like folders, the standard version is free, and a value may have up to 4 KB. It can encrypt values too, but it doesn't change them by itself. So I put passwords of databases and API keys into Secrets Manager. The name of the model, the version of the prompt and addresses go into Parameter Store. If I want to roll out a setting carefully, or switch a function on and off, I take AppConfig.

**Why:**
A classic comparison. With the right choice, you save money and work, and you show that not every setting is a secret.

**Real-world example:**
`/rag/prod/model_id` and `/rag/prod/top_k` are in Parameter Store. The login for the vector database, `prod/rag/pgvector`, is in Secrets Manager, and its password is changed automatically.

**Possible follow-up question:**
Can an application that only knows Parameter Store also read a secret from Secrets Manager?

**Follow-up answer:**
Yes. There's a special path for this, `/aws/reference/secretsmanager/` followed by the name of the secret. Parameter Store then fetches the value from Secrets Manager. This helps with applications that already read all their settings from Parameter Store.

---

**Question 3: How does the automatic change of a password work, and how do you prevent an interruption?**

**Answer:**
A function does it in four steps. It creates a new password and saves it as a version with the label `AWSPENDING`. It sets this password in the database. It logs in with it to test it. And only if that works does the label `AWSCURRENT` move to the new version, and the old one becomes `AWSPREVIOUS`. For databases from Amazon, AWS already offers this ready-made. To prevent an interruption, I use two database users with the same rights. Only the one that's not in use gets a new password, so all running programs can continue with the old one. In addition, my application only remembers the password for a short time, and if a login fails, it fetches it again and tries once more. And I set an alarm for when the change fails.

**Why:**
It's easy to say "we change our passwords regularly". The interviewer wants to know whether you can do it while thousands of users are working.

**Real-world example:**
The password of an Aurora database with vectors changes every 30 days. The RAG API in front of it answers many requests per second, and not a single one fails, because there are two users.

**Possible follow-up question:**
What happens if ECS hands over the password as an environment variable at the start?

**Follow-up answer:**
Then the running container still has the old value after the change, because the variable is set only once. With two users, that still works until the next change, because the old one remains valid that long. Otherwise, I have to start new containers after each change. It's better if the application fetches the secret itself and remembers it for some minutes.

---

**Question 4: Your ECS tasks don't start. The message is "ResourceInitializationError: unable to pull secrets". What do you check?**

**Answer:**

1. **The right role.** ECS fetches the secret before my program runs. So the **task execution role** needs the permission `secretsmanager:GetSecretValue`, and `kms:Decrypt` if we use our own key. The permission is often given to the task role by mistake.
2. **The way.** In a private subnet, the task needs a NAT gateway or an endpoint for Secrets Manager. Without a NAT gateway, it also needs the endpoints for ECR and for the logs.
3. **The address.** Is the ARN in `valueFrom` complete, is the Region right, and is the name of the JSON field at the end correct?
4. **The secret itself.** Has somebody deleted it, or does its own policy forbid access?

**Why:**
This error happens in almost every project once. It shows whether you know the difference between the two roles, and whether you think of the network.

**Real-world example:**
A RAG service was moved into private subnets without a NAT gateway. From then on, no container started any more. An endpoint for Secrets Manager solved it.

**Possible follow-up question:**
What's the difference between the task role and the task execution role?

**Follow-up answer:**
The task execution role belongs to ECS. ECS uses it to prepare the start: it fetches the image from ECR, reads the secrets and sends the logs to CloudWatch. The task role belongs to my program. With it, my code calls other services of AWS while it's running, for example Bedrock or S3.

---

## PART H: Production Notes and Troubleshooting

### What to do in real projects

- Use the same naming pattern for all secrets, and separate environments, preferably in separate accounts.
- Give each role permission for individual secrets, never for all of them.
- Let AWS manage the main password of your databases.
- Turn on rotation where it's possible, with an alarm if it fails.
- For the others, write down the order for changing them by hand, and enter a date in the calendar.
- Let a tool check each commit for secrets before it reaches GitHub.

### The special danger in AI applications: secrets in texts

Here are four ways in which secrets get out, although Secrets Manager is used properly:

**In the prompt.** Someone writes the API key into the system prompt so that the agent can call a tool. From now on, a skilful user can get the model to reveal it. **A model must never see a secret.** The agent only says "call the tool `create_ticket`". The code of the tool fetches the token and uses it.

**In the state of the agent.** LangGraph saves the state after each step so that it can continue later. If the token is in the state, it's in the database with it. Fetch it within the tool and don't return it.

**In the monitoring.** Tools such as LangSmith record the inputs and outputs of each step. Check what's recorded, and remove sensitive fields before.

**In error messages.** Some libraries write the complete connection address, including the password, in the error message. This then ends up in the log.

### If a secret has become public

Speed counts more than finding out who's to blame. First, make it useless: create a new one and delete the old one. Then look at what it was used for in the meantime. Only after that, clean up the place where it was found. Deleting it from Git isn't enough, because it stays in the history and in every copy.

### When something doesn't work

| What you notice | What to check |
|---|---|
| `AccessDeniedException` when reading | The permission for this secret, and `kms:Decrypt` for your own key |
| The ECS container doesn't even start | The **execution role** is missing the permission |
| It hangs and ends in a timeout | No endpoint and no NAT gateway in the private subnet |
| Login errors after a rotation | The program still has the old value in memory |
| `ResourceNotFoundException` | Wrong name, wrong Region or wrong account |
| The name can't be used again | The old one is still waiting for its final deletion |
| The value looks strange | It's JSON. Use `json.loads` before you take the password out |

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. A secret doesn't belong in code, in the image or on GitHub. The program knows only its name and gets the value while running.
2. The program doesn't need another password for this, because it identifies itself with its IAM role.
3. Remember the value for some minutes, and fetch it again if a login fails.
4. Rotation creates a new password, sets it, tests it and only then makes it valid. With two alternating users, nobody notices.
5. If ECS puts the secret in at the start, the execution role needs the permission. If your program asks itself, it's the task role.
6. Settings that aren't secret belong in Parameter Store or AppConfig.
7. A model must never see a secret, not in a prompt, not in the state and not in a tool's result.

**What a real AI Engineer takes away:** first ask whether you can avoid the secret with an IAM role. If not, store it in Secrets Manager, let only one role read it, and use it in the code of the tool, far away from the model.

---

### References

- [What is AWS Secrets Manager?](https://docs.aws.amazon.com/secretsmanager/latest/userguide/intro.html)
- [Rotate secrets](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html)
- [How rotation works](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html)
- [Secrets Manager best practices](https://docs.aws.amazon.com/secretsmanager/latest/userguide/best-practices.html)
- [Use Secrets Manager secrets in Lambda (extension)](https://docs.aws.amazon.com/secretsmanager/latest/userguide/retrieving-secrets_lambda.html)
- [Pass secrets to ECS containers](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/specifying-sensitive-data.html)
- [Parameter Store](https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-parameter-store.html)

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Storage, compute and network.

**Previous:** [7: AWS Security Groups](07_security_groups.md) · **Next:** [9: AWS KMS](09_aws_kms.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_02_storage_compute_network/08_secrets_manager.md)*
