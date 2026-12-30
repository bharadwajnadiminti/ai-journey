# 8: AWS Secrets Manager

**[Topic 2: Storage, compute and network](../README.md#topic-2-storage-compute-and-network)** · **Sub-topic 8 of 42** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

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

### boto3 basics

```python
import json
import boto3

sm = boto3.Session(profile_name="learn", region_name="ap-south-1").client("secretsmanager")

sm.create_secret(
    Name="dev/rag-lab/vector-db",
    SecretString=json.dumps({"username": "rag_app", "password": "change-me", "host": "localhost"}),
    Tags=[{"Key": "project", "Value": "rag-lab"}],
)

value = json.loads(sm.get_secret_value(SecretId="dev/rag-lab/vector-db")["SecretString"])
print(value["username"])   # never print the password
```

### Simple cache for FastAPI

```python
import json
import time
import boto3

_sm = boto3.client("secretsmanager")
_cache: dict[str, tuple[float, dict]] = {}
TTL_SECONDS = 600

def get_secret(secret_id: str) -> dict:
    now = time.time()
    if secret_id in _cache and now - _cache[secret_id][0] < TTL_SECONDS:
        return _cache[secret_id][1]
    value = json.loads(_sm.get_secret_value(SecretId=secret_id)["SecretString"])
    _cache[secret_id] = (now, value)
    return value

def invalidate(secret_id: str) -> None:
    _cache.pop(secret_id, None)   # call this on an authentication failure, then retry once
```

Or use the official caching library:

```python
# pip install aws-secretsmanager-caching
import botocore.session
from aws_secretsmanager_caching import SecretCache, SecretCacheConfig

client = botocore.session.get_session().create_client("secretsmanager")
cache = SecretCache(config=SecretCacheConfig(), client=client)
secret_string = cache.get_secret_string("prod/rag/external-llm-key")
```

### LangChain / LangGraph

Fetch the key and pass it explicitly rather than relying on environment variables baked into images:

```python
from langchain_openai import ChatOpenAI

key = get_secret("prod/rag/external-llm-key")["api_key"]
fallback_llm = ChatOpenAI(model="<provider-model>", api_key=key)
```

For pgvector with LangChain's `PGVector`, build the connection string from the secret at startup. In LangGraph, tool nodes that need OAuth tokens should fetch them at call time from Secrets Manager (cached), never store them in graph state (state is often checkpointed to a database).

### Lambda extension

Add the AWS Parameters and Secrets Lambda Extension layer, then:

```python
import json
import os
import urllib.request

def handler(event, context):
    url = "http://localhost:2773/secretsmanager/get?secretId=prod/rag/external-llm-key"
    req = urllib.request.Request(url, headers={"X-Aws-Parameters-Secrets-Token": os.environ["AWS_SESSION_TOKEN"]})
    secret = json.loads(json.loads(urllib.request.urlopen(req).read())["SecretString"])
    ...
```

### Docker / ECS

Never `COPY .env` into images. In the task definition:

```json
"secrets": [
  {"name": "DB_PASSWORD", "valueFrom": "arn:aws:secretsmanager:ap-south-1:123456789012:secret:prod/rag/pgvector-app-AbCdEf:password::"}
]
```

The `:password::` suffix extracts one JSON key. Injected values are fixed at task start; a rotation requires new tasks (or fetch at runtime instead).

---

## PART F: Practical Implementation

> **Cost:** a secret is billed per month (prorated) plus per API call. A lab secret deleted the same day costs very little; new accounts' credits cover it. Delete it at the end.

### 1. Prerequisites

SSO profile, boto3.

### 2. Console

1. Secrets Manager > **Store a new secret** > **Other type of secret**.
2. Key/value: `api_key` = `dummy-value-for-lab`. Encryption key: `aws/secretsmanager`. Then **Next**.
3. Name `dev/rag-lab/llm-key`, description, tag `project=rag-lab`. Then **Next**.
4. Rotation: leave off (no rotation Lambda for a dummy key). Then **Next** and **Store**.
5. Open the secret, and choose **Retrieve secret value**. Note the ARN suffix and the **Sample code** section.

### 3. CLI

```powershell
aws secretsmanager create-secret --name dev/rag-lab/llm-key `
  --secret-string '{\"api_key\":\"dummy-value-for-lab\"}' --profile learn --region ap-south-1

aws secretsmanager get-secret-value --secret-id dev/rag-lab/llm-key `
  --query SecretString --output text --profile learn --region ap-south-1

aws secretsmanager put-secret-value --secret-id dev/rag-lab/llm-key `
  --secret-string '{\"api_key\":\"dummy-value-v2\"}' --profile learn --region ap-south-1

aws secretsmanager list-secret-version-ids --secret-id dev/rag-lab/llm-key --profile learn --region ap-south-1

aws secretsmanager describe-secret --secret-id dev/rag-lab/llm-key --profile learn --region ap-south-1
```

| Command | Meaning |
|---|---|
| `create-secret` | New secret (first version labelled `AWSCURRENT`) |
| `get-secret-value` | Read current value (logged in CloudTrail) |
| `put-secret-value` | New version; labels move (`AWSPREVIOUS` on old) |
| `list-secret-version-ids` | Versions and their staging labels |
| `describe-secret` | Metadata, rotation config, KMS key, never the value |

(In PowerShell, inner double quotes in JSON need escaping as shown, or put the JSON in a file and use `file://secret.json`.)

### 4. Python/boto3

Use the `get_secret` cache from [Part E](#part-e-integration-with-ai-engineering-technologies) with `dev/rag-lab/llm-key`.

### 5. Project structure

```
secrets-lab/
├── app/
│   ├── config.py      # get_secret() with cache
│   └── main.py        # FastAPI using config.get_secret
├── requirements.txt   # boto3, fastapi, uvicorn
└── .gitignore         # .env, never commit secrets
```

### 6. IAM permissions (app role)

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {"Effect": "Allow", "Action": "secretsmanager:GetSecretValue",
     "Resource": "arn:aws:secretsmanager:ap-south-1:<ACCOUNT_ID>:secret:dev/rag-lab/*"},
    {"Effect": "Allow", "Action": "kms:Decrypt",
     "Resource": "arn:aws:kms:ap-south-1:<ACCOUNT_ID>:key/<KEY_ID>",
     "Condition": {"StringEquals": {"kms:ViaService": "secretsmanager.ap-south-1.amazonaws.com"}}}
  ]
}
```

(The KMS statement is needed only with a customer managed key.)

### 7. Network setup

From private subnets: interface endpoint `com.amazonaws.ap-south-1.secretsmanager` (or NAT). Rotation Lambdas need network access to both the target database and Secrets Manager.

### 8. Security best practices

1. One secret per credential per environment; naming like `env/app/purpose`.
2. Least-privilege access by ARN prefix or tags.
3. Customer managed KMS key for sensitive and cross-account secrets.
4. Rotation enabled wherever possible; alarms on rotation failures.
5. Cache, but refresh on auth failures.
6. Never log, print or put secrets in LLM prompts, traces or graph state.
7. Secret scanning in CI (for example git-secrets, GitHub secret scanning) as a backstop.

### 9. Common errors

| Error | Cause | Fix |
|---|---|---|
| `ResourceNotFoundException` | Wrong name/Region | Check Region; use full ARN |
| `AccessDeniedException` | Missing `GetSecretValue` or `kms:Decrypt` | Add both; check resource policy |
| `DecryptionFailure` | KMS key policy/permission | Fix key policy/grants |
| `InvalidRequestException: ... scheduled for deletion` | Secret pending deletion | `restore-secret` or wait |
| Rotation stuck with `AWSPENDING` | Rotation Lambda failed mid-way | Check Lambda logs, network to DB, fix and retry rotation |
| ECS task fails: "unable to pull secrets" | Task **execution** role lacks permission or no network path | Grant execution role; add endpoint/NAT |

### 10. Debugging

- CloudTrail `GetSecretValue` events show who accessed what (and failures).
- Rotation Lambda CloudWatch Logs show the failing step.
- `describe-secret` shows rotation status and last rotated date.

### 11. Cost considerations

Monthly per-secret fee (replicas included) + per-10,000-call fee. Combine related values into one JSON secret where they share a lifecycle; cache to reduce calls; use Parameter Store for non-secret config.

### 12. Cleanup

```powershell
aws secretsmanager delete-secret --secret-id dev/rag-lab/llm-key --force-delete-without-recovery --profile learn --region ap-south-1
```

(`--force-delete-without-recovery` skips the recovery window; use it only for lab secrets.)

### Development vs production

| Development | Production |
|---|---|
| Local `.env` file (git-ignored) or a dev secret | Secrets Manager with rotation, KMS customer managed key, VPC endpoint |
| Manual updates | Rotation Lambdas / managed rotation, alarms |
| Broad read access | Per-secret least privilege, resource policies |

---

## PART G: Interview Preparation

**Question 1: How do you manage an external LLM provider API key in a production AI app on AWS?**

**Answer:**
Store it in Secrets Manager encrypted with a customer managed KMS key, named per environment (for example `prod/rag-api/llm-provider`). The application's runtime role (ECS task role or Lambda execution role) gets `secretsmanager:GetSecretValue` on that secret ARN and `kms:Decrypt` on the key, nothing broader. The app fetches the key at startup through a VPC endpoint and caches it in memory with a TTL, refreshing on authentication errors. It's never in code, Docker images, plain environment variables in task definitions, logs, traces or prompts. CloudTrail audits access. For rotation, I create a new key at the provider, put it as a new secret version, let caches refresh, then revoke the old key.

**Why:**
Shows a complete lifecycle: storage, access, retrieval, caching, rotation, audit.

**Real-world example:**
A LangGraph agent that falls back to an external model when Bedrock throttles; its key lives in Secrets Manager and is fetched once per container.

**Possible follow-up question:**
Why not just use an environment variable?

**Follow-up answer:**
Plain environment variables in task definitions or Lambda config are visible to anyone who can read the configuration, end up in images or CI logs, and can't be rotated without redeploys. Injecting from Secrets Manager (or fetching at runtime) keeps the source of truth encrypted, access-controlled and auditable.

---

**Question 2: Secrets Manager vs Parameter Store: when do you use each?**

**Answer:**
Secrets Manager is for secrets with a lifecycle: built-in rotation, cross-account resource policies, multi-Region replication, larger values (64 KB), at a per-secret monthly cost. Parameter Store is for configuration and simple secrets: hierarchical parameters, free standard tier with 4 KB values, SecureString encryption with KMS, but no built-in rotation. I'd keep database credentials and third-party API keys in Secrets Manager, and model IDs, prompt template versions, endpoint URLs and non-sensitive config in Parameter Store (or AppConfig if I need safe rollout and feature flags).

**Why:**
A classic comparison question; choosing correctly saves cost and effort.

**Real-world example:**
`/rag/prod/model_id` and `/rag/prod/top_k` in Parameter Store; `prod/rag/pgvector` in Secrets Manager with managed rotation.

**Possible follow-up question:**
Can Parameter Store reference a Secrets Manager secret?

**Follow-up answer:**
Yes. Parameter Store can retrieve Secrets Manager secrets through the reserved path `/aws/reference/secretsmanager/<secret-name>`, which helps apps that already read config from Parameter Store.

---

**Question 3: How does secret rotation work, and how do you avoid downtime?**

**Answer:**
Rotation is driven by a rotation function (or managed rotation for supported AWS databases). It creates a new credential as an `AWSPENDING` version, applies it to the target system, tests it, then moves `AWSCURRENT` to the new version and labels the old one `AWSPREVIOUS`. To avoid downtime, use the alternating-users strategy for databases (two users; the one not in use gets the new password, so existing connections keep working), keep app caches short or refresh on authentication failure, and use connection pools that re-read credentials for new connections. Monitor rotation failures with EventBridge/CloudWatch alarms.

**Why:**
Rotation without outages is a real operational concern.

**Real-world example:**
Aurora pgvector credentials rotating every 30 days under a high-traffic RAG API with zero failed requests.

**Possible follow-up question:**
What if your app injects the secret as an ECS environment variable?

**Follow-up answer:**
The value is fixed when the task starts, so after rotation existing tasks keep the old value. With alternating users that still works until the next rotation; otherwise you need to restart tasks (a new deployment) after rotation, or switch the app to fetch the secret at runtime with caching.

---

**Question 4: Your ECS tasks fail to start with "ResourceInitializationError: unable to pull secrets". What do you check?**

**Answer:**
1. The **task execution role** (not the task role) must have `secretsmanager:GetSecretValue` on the secret and `kms:Decrypt` if a customer managed key is used.
2. Network path: tasks in private subnets need a NAT gateway or a Secrets Manager interface endpoint (and ECR/logs endpoints if no NAT).
3. The `valueFrom` ARN and JSON key syntax are correct and in the same Region.
4. The secret isn't scheduled for deletion, and any resource policy doesn't deny the execution role.

**Why:**
Tests the task role vs execution role distinction and VPC awareness.

**Real-world example:**
Moving a RAG service into no-NAT private subnets broke startup until the Secrets Manager endpoint was added.

**Possible follow-up question:**
What's the difference between the task role and the task execution role?

**Follow-up answer:**
The task execution role is used by the ECS agent to set up the task: pull images from ECR, send logs to CloudWatch, and fetch secrets for injection. The task role is assumed by your application code inside the container for its own AWS calls, such as Bedrock or S3.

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
