# Topic 1: IAM: Users, Roles, Policies and Permissions

**Level 1: AWS Core Fundamentals** · Topic 1 of 42 · Next: [Topic 2: Identity-Based vs Resource-Based Policies](02-iam-policy-types.md)

---

## PART A: Topic Overview

### 1. What is IAM?

**AWS Identity and Access Management (IAM)** is the AWS service that decides **who** can do **what** on **which** AWS resources, and **under what conditions**.

Simple analogy: an office building.

| Building | AWS IAM |
|---|---|
| The building | Your AWS account |
| A person with an employee ID | An IAM user or an Identity Center user |
| A department (Finance, Engineering) | An IAM group |
| A temporary visitor badge you pick up at reception | An IAM role (temporary credentials) |
| The rules printed on the badge ("floors 2 and 3, 9 AM to 6 PM") | An IAM policy |
| The security guard checking every door | IAM evaluating every API request |

Every single AWS API call, whether from the console, the CLI, boto3, a Lambda function or a container, is checked by IAM. If IAM says no, nothing happens.

Two words you must keep separate:

- **Authentication (AuthN):** proving *who you are*. Password + MFA, access keys, SSO login, or a role's temporary token.
- **Authorization (AuthZ):** deciding *what you're allowed to do*. This is what policies control.

### 2. Why is IAM important for an AI engineer?

An AI application on AWS is a set of components calling each other:

- A FastAPI container calls **Bedrock** to generate an answer.
- A Lambda function reads PDFs from **S3** and writes embeddings to **OpenSearch**.
- A LangGraph agent calls tools that query **DynamoDB**.
- A CI/CD pipeline pushes a Docker image to **ECR** and deploys to **ECS**.

Every arrow in that picture is an API call that IAM must allow. If you get IAM wrong you get one of two failures:

1. **Too little permission:** `AccessDeniedException` and a broken app.
2. **Too much permission:** a security hole. A prompt-injected agent with `AdministratorAccess` can delete your whole account.

IAM is also the most common topic in AWS interviews, because it shows whether you can build things *safely*.

### 3. What problem does IAM solve?

| Problem | IAM's answer |
|---|---|
| Sharing one root password across the team | Separate identities per person, each with MFA |
| Hard-coding access keys in Python code | Roles that give temporary credentials automatically |
| Everyone having full access "to keep it simple" | Fine-grained policies (least privilege) |
| Not knowing who deleted a resource | Every call is tied to an identity and logged in CloudTrail |
| Letting another company's account use your bucket | Cross-account roles and resource-based policies |
| Giving a Lambda function access to Bedrock without secrets | An execution role the function assumes |

### 4. Where is IAM used in real AI applications?

- **Lambda execution role** allowing `bedrock:InvokeModel` on one specific model and `s3:GetObject` on one bucket.
- **ECS task role** letting a FastAPI RAG service read a secret from Secrets Manager.
- **SageMaker execution role** for training jobs that read datasets from S3 and write model artifacts back.
- **Bedrock Knowledge Base service role** that lets Bedrock read your S3 documents and write to your vector store.
- **Bedrock Agent service role** that lets the agent call its foundation model.
- **GitHub Actions OIDC role** so your CI/CD pipeline deploys without storing AWS keys in GitHub.
- **IAM Identity Center** for data scientists and engineers signing in with company SSO.

### 5. Why do organisations choose IAM?

They don't really choose it; it's built into AWS and **free**. What organisations choose is *how* to use it:

- Central sign-in through **IAM Identity Center** connected to their corporate directory (Okta, Microsoft Entra ID, Google Workspace).
- **Roles everywhere** for workloads, so there are no long-lived keys to leak.
- **Least privilege** policies reviewed with **IAM Access Analyzer**.
- **Guardrails** across many accounts with AWS Organizations **SCPs** (covered in Topic 2).

### 6. Advantages and limitations

| Advantages | Limitations |
|---|---|
| Free | Policy JSON is easy to get wrong and hard to read at scale |
| Very fine-grained (action, resource, condition) | Default quotas (for example 10 managed policies per role, can be raised to 20) |
| Temporary credentials via STS, no secrets in code | Changes are eventually consistent: a new permission can take a few seconds to apply |
| Integrated with every AWS service | Error messages sometimes don't say *which* policy denied you |
| Global: same identities in every Region | Complex evaluation when many policy types combine |
| Every call auditable via CloudTrail | Not a user-management system for your app's end users (use Cognito for that) |

### 7. When to use what

| Need | Use |
|---|---|
| Humans (you, your team) signing in to AWS | **IAM Identity Center** (recommended) |
| Code running on AWS (Lambda, ECS, EC2, SageMaker) | **IAM role** attached to the compute |
| Code running outside AWS (GitHub Actions, on-prem) | **IAM role via OIDC federation** or IAM Roles Anywhere; IAM user access keys only as a last resort |
| End users of *your* app (customers logging into your chatbot) | **Amazon Cognito** or your own identity provider, **not IAM users** |
| Emergency "break glass" access | Root user (with MFA, locked away) or a dedicated emergency IAM user |

---

## PART B: Important Concepts

### 1. The building blocks

| Term | What it is | Has long-term credentials? | Notes |
|---|---|---|---|
| **Root user** | The email that created the account | Yes (password, optionally keys) | Unlimited power, can't be restricted by IAM policies. Lock it away with MFA. |
| **IAM user** | A permanent identity in one account | Yes (password and/or access keys) | Now mostly for special cases. Prefer Identity Center for humans and roles for code. |
| **IAM group** | A collection of IAM users | No | Attach policies to the group, users inherit them. **Groups can't be nested and can't be a principal** in a policy. |
| **IAM role** | An identity *anyone trusted* can temporarily become | **No**, only temporary credentials | The most important concept in IAM. Used by services, apps, other accounts and SSO users. |
| **Policy** | A JSON document listing permissions | n/a | Attached to users, groups, roles or resources. |
| **Principal** | Whoever is making the request | n/a | A user, a role session, a service (`lambda.amazonaws.com`), or another account. |
| **STS** | Security Token Service | n/a | Issues temporary credentials when a role is assumed. |
| **ARN** | Amazon Resource Name | n/a | Unique ID: `arn:aws:iam::123456789012:role/rag-lambda-role` |

### 2. Users vs roles (the most asked IAM question)

| | IAM user | IAM role |
|---|---|---|
| Who uses it | One specific person or app | Anyone/anything the role **trusts** |
| Credentials | Long-term password / access keys | Temporary keys + session token, expire automatically (15 min to 12 h) |
| How you get in | Sign in or use keys directly | **Assume** the role (STS `AssumeRole`), or the service does it for you |
| Two policies? | Permissions only | **Trust policy** (who may assume it) + **permissions policy** (what it can do) |
| Risk if leaked | High: keys work until someone deletes them | Lower: credentials expire |
| Typical use | Legacy, break-glass, tools that can't use roles | Lambda, ECS, EC2, SageMaker, cross-account, CI/CD, SSO |

**Rule of thumb in production: humans use Identity Center, workloads use roles, and IAM users with access keys are the exception you have to justify.**

### 3. How a role works: trust policy + permissions policy

Every role has two sides:

```mermaid
flowchart LR
    A["Lambda service<br/>lambda.amazonaws.com"] -->|"1. sts:AssumeRole<br/>(allowed by TRUST policy)"| R["IAM role<br/>rag-lambda-role"]
    R -->|"2. STS returns temporary<br/>AccessKeyId, SecretAccessKey, SessionToken"| A
    A -->|"3. Calls Bedrock / S3 with temp creds<br/>(allowed by PERMISSIONS policy)"| S["Bedrock, S3"]
```

**Trust policy** ("who can become me"):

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

**Permissions policy** ("what I can do once someone becomes me"):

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

### 4. Anatomy of a policy document

| Element | Required? | Meaning | Example |
|---|---|---|---|
| `Version` | Yes (in practice) | Policy language version. Always use `"2012-10-17"`; the older one breaks variables. | `"2012-10-17"` |
| `Statement` | Yes | A list of rules | `[ {...}, {...} ]` |
| `Sid` | No | A label for the statement | `"ReadRagDocuments"` |
| `Effect` | Yes | `Allow` or `Deny` | `"Allow"` |
| `Action` | Yes (or `NotAction`) | API operations, `service:Operation` | `"s3:GetObject"`, `"bedrock:*"` |
| `Resource` | Yes in identity policies | Which resources, by ARN | `"arn:aws:s3:::acme-rag-docs/*"` |
| `Condition` | No | Extra rules that must be true | only from a VPC, only with MFA, only in a Region |
| `Principal` | Only in resource-based and trust policies | Who the policy applies to | `{"Service": "lambda.amazonaws.com"}` |

**Common condition keys you should recognise:**

| Condition key | Use |
|---|---|
| `aws:MultiFactorAuthPresent` | Require MFA for sensitive actions |
| `aws:RequestedRegion` | Restrict actions to approved Regions (data residency) |
| `aws:SourceIp` | Only from your office IP range |
| `aws:SourceVpce` / `aws:SourceVpc` | Only through your VPC endpoint |
| `aws:PrincipalTag/<key>` and `aws:ResourceTag/<key>` | Attribute-based access control (ABAC): allow if the user's `team` tag matches the resource's `team` tag |
| `aws:SourceArn` / `aws:SourceAccount` | Stop the "confused deputy" problem when a service acts on your behalf |
| `s3:prefix` | Limit `ListBucket` to a folder-like prefix (per-tenant data) |

### 5. Types of identity policies

| Type | Who creates it | Reusable? | When to use |
|---|---|---|---|
| **AWS managed policy** | AWS (e.g. `AmazonS3ReadOnlyAccess`, `AmazonBedrockFullAccess`) | Yes | Learning, quick starts. Usually too broad for production. |
| **Customer managed policy** | You | Yes, attach to many roles | Production: least-privilege policies you version and review |
| **Inline policy** | You, embedded in one user/role/group | No | A strict 1:1 relationship that should be deleted with the identity |

### 6. How IAM evaluates a request (memorise this)

Inside one account, simplified:

```mermaid
flowchart TD
    A["Request arrives<br/>(principal, action, resource, context)"] --> B{"Any explicit DENY<br/>in any applicable policy?"}
    B -->|Yes| D1["DENIED"]
    B -->|No| C{"SCP / RCP / permissions boundary /<br/>session policy present<br/>and NOT allowing it?"}
    C -->|Yes| D2["DENIED (implicit)"]
    C -->|No| E{"Any explicit ALLOW<br/>(identity-based or resource-based)?"}
    E -->|Yes| OK["ALLOWED"]
    E -->|No| D3["DENIED (implicit deny = default)"]
```

Three rules:

1. **Everything is denied by default** (implicit deny).
2. **An explicit Allow** overrides the default.
3. **An explicit Deny always wins**, no matter how many Allows exist.

(Topic 2 extends this for cross-account access, where *both* accounts must allow the request.)

### 7. Temporary credentials and STS

When a role is assumed, STS returns three values:

| Value | Example shape |
|---|---|
| `AccessKeyId` | starts with `ASIA...` (temporary). Long-term user keys start with `AKIA...` |
| `SecretAccessKey` | 40 characters |
| `SessionToken` | long string; *must* be sent with temporary keys |

Session length: a role's **maximum session duration** is 1 hour by default and can be set up to **12 hours**. **Role chaining** (a role assuming another role) is capped at 1 hour.

Important STS APIs:

| API | Who uses it |
|---|---|
| `AssumeRole` | Apps and users assuming a role in the same or another account |
| `AssumeRoleWithWebIdentity` | OIDC federation: GitHub Actions, EKS pods (IRSA), Cognito |
| `AssumeRoleWithSAML` | Corporate SAML identity providers |
| `GetCallerIdentity` | "Who am I right now?" Always allowed; your first debugging command |

### 8. How compute gets its role (no keys anywhere)

| Compute | Where the role is attached | How the SDK finds credentials |
|---|---|---|
| Lambda | Execution role | Environment variables injected by Lambda |
| ECS / Fargate | **Task role** (for your code) + **task execution role** (for ECS to pull images and write logs) | Container credentials endpoint |
| EC2 | **Instance profile** wrapping a role | Instance Metadata Service (use IMDSv2) |
| EKS | IRSA or EKS Pod Identity | Web identity token / Pod Identity agent |
| SageMaker | Execution role on the job, notebook or endpoint | Same as above, managed by SageMaker |
| Your laptop | Identity Center profile | `~/.aws/config` + cached SSO token |

boto3's **credential provider chain** checks, roughly in order: explicit parameters → environment variables → shared credentials/config files (including SSO profiles) → container credentials → instance metadata. Your code stays identical everywhere: `boto3.client("bedrock-runtime")`.

### 9. IAM Identity Center (for humans)

- One portal, sign in once, pick an account and a **permission set**.
- A permission set becomes a role in each assigned account (named `AWSReservedSSO_<PermissionSet>_...`).
- Connects to an external identity provider (Okta, Entra ID, Google) or uses its own directory.
- Users get **temporary** credentials for console and CLI (`aws configure sso`, `aws sso login`).

### 10. Service limits worth knowing (defaults, some adjustable)

| Item | Default |
|---|---|
| IAM users per account | 5,000 |
| Roles per account | 1,000 (adjustable) |
| Managed policies attached per user or role | 10 (adjustable up to 20) |
| Customer managed policy size | 6,144 characters |
| Inline policies total per role | 10,240 characters |
| Groups a user can be in | 10 |
| Policy versions kept per managed policy | 5 |

### 11. Security, performance and cost

- **Security:** MFA everywhere, no root access keys, least privilege, rotate or eliminate access keys, review with Access Analyzer, use permission boundaries to let teams create roles safely.
- **Performance:** IAM is evaluated on every call but adds no noticeable latency. The thing to know is **eventual consistency**: right after you create a role or attach a policy, the first calls can fail for a few seconds. Scripts that create a role and immediately use it should retry.
- **Cost:** IAM, STS and Identity Center are free. The cost of bad IAM is a breach or a runaway bill from leaked keys.

### 12. IAM compared with similar things

| | IAM | IAM Identity Center | Amazon Cognito |
|---|---|---|---|
| Who it's for | Workloads and admin-level identities in an account | Your workforce signing into AWS | **Your app's end users** |
| Typical scale | Hundreds of roles | Thousands of employees | Millions of customers |
| Example | Lambda role calling Bedrock | Data scientist opens SageMaker Studio | A customer logging in to your chatbot website |

---

## PART C: Visual Learning

> **About images:** the official AWS diagrams for this topic live on the pages linked below. This repo uses only verified official links and simple Mermaid diagrams (which GitHub renders directly), so no image here can break or be fake. Open each source link to see AWS's own diagram next to the explanation.

### Diagram 1: How IAM works (authentication → authorization → action)

```mermaid
flowchart LR
    P["Principal<br/>(user, role, app)"] -->|"1. Sign in / present credentials"| AU["Authentication<br/>Is this really who it says?"]
    AU -->|"2. Request: action + resource + context"| AZ["Authorization<br/>Do the policies allow it?"]
    AZ -->|"3. Allowed"| AC["Action performed<br/>e.g. s3:GetObject on a bucket"]
    AZ -->|"Denied"| X["AccessDenied error"]
```

Official diagram and text: [How IAM works](https://docs.aws.amazon.com/IAM/latest/UserGuide/intro-structure.html)

**Explanation:**

- **Principal:** the identity sending the request: an IAM user, a role session, a federated user or an AWS service.
- **Authentication:** AWS checks the credentials (password + MFA, signed request with access keys, or temporary STS credentials).
- **Request context:** AWS bundles the **action** (`bedrock:InvokeModel`), the **resource** (the model ARN), the **principal**, and **environment data** (source IP, time, whether MFA was used, whether TLS is on).
- **Authorization:** IAM collects every policy that applies and runs the evaluation logic from Part B section 6.
- **Action:** only if allowed does the service actually perform the operation.

### Diagram 2: Users, groups, roles and policies

```mermaid
flowchart TB
    subgraph Account["AWS account 123456789012"]
        G1["Group: data-scientists"] --> U1["User: priya"]
        G1 --> U2["User: arjun"]
        PG["Policy: SageMakerUserAccess"] -.attached to.-> G1
        R1["Role: rag-lambda-role"]
        PR["Policy: RagLambdaPermissions"] -.attached to.-> R1
        TR["Trust policy: lambda.amazonaws.com"] -.on.-> R1
    end
    L["Lambda function"] -->|"assumes"| R1
```

Official reference: [IAM identities (users, groups, roles)](https://docs.aws.amazon.com/IAM/latest/UserGuide/id.html)

**Explanation:** policies attach to groups (users inherit them), and to roles. Users are permanent identities; the Lambda function doesn't have its own identity, it **assumes** the role and gets temporary credentials. The trust policy is what allows Lambda to do that.

### Diagram 3: Policy evaluation

Official flowchart: [Policy evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html). The Mermaid version is in Part B section 6. The official page's chart adds the cross-account and Organizations steps you'll meet in Topic 2.

---

## PART D: AI Engineering Use Case

### Business problem

A fintech company wants an internal "policy assistant": employees upload policy PDFs, and a RAG API answers questions about them. Security requirements: no AWS keys in code, each component can only touch what it needs, and auditors must see who called the model.

### Services involved

API Gateway, Lambda (ingestion and query), S3 (documents), Bedrock (Titan embeddings and an LLM), OpenSearch Serverless (vectors), CloudWatch Logs, CloudTrail, IAM.

### Architecture

```mermaid
flowchart LR
    U["Employee"] --> APIGW["API Gateway"]
    APIGW --> QL["Query Lambda<br/>role: rag-query-role"]
    S3["S3: policy-docs bucket"] -->|"ObjectCreated event"| IL["Ingest Lambda<br/>role: rag-ingest-role"]
    IL -->|"s3:GetObject"| S3
    IL -->|"bedrock:InvokeModel (Titan Embeddings)"| BR["Amazon Bedrock"]
    IL -->|"aoss:APIAccessAll (write)"| OS["OpenSearch Serverless"]
    QL -->|"bedrock:InvokeModel (embeddings + LLM)"| BR
    QL -->|"aoss:APIAccessAll (read)"| OS
    QL --> CW["CloudWatch Logs"]
    IL --> CW
    CT["CloudTrail records every API call<br/>with the role session name"]
```

### How the services communicate and authenticate

1. Each Lambda has its **own execution role**. Lambda assumes it automatically (trust policy: `lambda.amazonaws.com`).
2. boto3 inside Lambda picks up the temporary credentials from environment variables. No keys in code.
3. **rag-ingest-role** can: `s3:GetObject` on `policy-docs/*`, `bedrock:InvokeModel` on the Titan embeddings model ARN only, write to the OpenSearch collection, write its own logs.
4. **rag-query-role** can: invoke the embeddings model and the chosen LLM ARN only, read from OpenSearch, write logs. It **cannot** read raw S3 documents or write to the index.
5. OpenSearch Serverless additionally checks its own **data access policy** naming those role ARNs (a resource-side control; Topic 2 and Topic 17).

### Complete request flow (query)

1. Employee sends a question to API Gateway (authenticated by the company's identity provider; Topic 40).
2. API Gateway invokes the Query Lambda (API Gateway has permission via the Lambda's resource-based policy).
3. Lambda calls Bedrock to embed the question; IAM checks `bedrock:InvokeModel` on that model ARN.
4. Lambda searches OpenSearch; IAM + the collection's data access policy both allow it.
5. Lambda calls the LLM with the retrieved chunks; IAM checks the LLM's ARN.
6. CloudTrail logs every call as `assumed-role/rag-query-role/<function-name>`.

### Why it's designed this way

- **Separate roles per function** limit the blast radius: if the query function is compromised (for example by prompt injection that tricks it into tool calls), it still can't read raw documents or delete the index.
- **Resource-level ARNs** stop someone switching to an expensive model by changing one environment variable.
- **No secrets** means nothing to rotate or leak.

### What happens when something fails

| Failure | Symptom | Fix |
|---|---|---|
| Role missing `bedrock:InvokeModel` for the new model | `AccessDeniedException` from Bedrock | Add that model's ARN (or inference profile ARN) to the policy |
| Policy attached seconds ago | Intermittent `AccessDenied` right after deploy | Eventual consistency; retry, or wait before first use |
| Someone adds an explicit Deny via SCP for a Region | All Bedrock calls in that Region fail | Check Organizations SCPs (Topic 2) |
| Session expired in a long job | `ExpiredToken` | SDKs refresh automatically for roles; for manual `AssumeRole`, refresh before expiry |

### Security and performance considerations

- Tag roles (`app=policy-assistant`, `env=prod`) for ABAC and cost tracking.
- Add `aws:SourceAccount` / `aws:SourceArn` conditions on service trust policies where AWS documents them.
- Enable CloudTrail data events for S3 if auditors need object-level reads.
- IAM adds no meaningful latency; the slowest part of this flow is the LLM.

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
llm = ChatBedrockConverse(model="<model-or-inference-profile-id>", client=client)
```

For LangGraph agents with tools, give the **runtime role** only the permissions the tools need. The agent's tools are code running under that role, so an LLM tricked into calling a tool can never exceed it.

### Docker

Never bake credentials into images (`ENV AWS_SECRET_ACCESS_KEY=...` or copying `~/.aws`). For local testing, mount your config read-only and pass the profile:

```powershell
docker run --rm -v ${HOME}\.aws:/root/.aws:ro -e AWS_PROFILE=learn my-rag-api
```

In AWS, the task/pod role provides credentials.

### CI/CD (GitHub Actions)

Use **OIDC federation**: GitHub issues a signed token, AWS trusts GitHub's OIDC provider, and the workflow assumes a deploy role. The trust policy restricts it to your repo and branch with conditions on `token.actions.githubusercontent.com:sub`. No AWS keys stored in GitHub secrets (details in Topic 40).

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

1. IAM console → **Policies** → **Create policy** → **JSON** tab.
2. Paste the permissions policy from Part B section 3 (change the bucket name). **Next**, name it `RagLambdaPermissions`, **Create policy**.
3. **Roles** → **Create role** → Trusted entity: **AWS service** → Use case: **Lambda** → **Next**.
4. Attach `RagLambdaPermissions` and the AWS managed `AWSLambdaBasicExecutionRole` (for CloudWatch Logs). **Next**.
5. Name it `rag-lambda-role` → **Create role**.
6. Open the role and look at the **Trust relationships** tab: you'll see the trust policy AWS generated for `lambda.amazonaws.com`.

### 4. CLI: the same thing

```powershell
# trust.json and perms.json contain the two policies from Part B section 3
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

Keep policies as JSON files in Git so they're reviewed like code (later you'll generate them with infrastructure as code, Topic 41).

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

### Production design recommendations

- Multi-account setup with AWS Organizations (dev / staging / prod) and Identity Center for access.
- One role per workload, named clearly (`<app>-<component>-<env>-role`).
- Policies in infrastructure as code, reviewed in pull requests, validated by Access Analyzer in CI.
- Permission boundaries if developers are allowed to create roles themselves.
- Session names that identify the caller (`RoleSessionName=eval-job-1234`) for audit.
- Tag everything for ABAC and cost allocation.

### Security vulnerabilities and prevention

| Vulnerability | Prevention |
|---|---|
| Leaked access keys (GitHub, Docker images, notebooks) | No long-term keys; roles and SSO; secret scanning in CI |
| Over-permissive policies (`*:*`) | Least privilege; Access Analyzer unused-access findings |
| `iam:PassRole` on `*` | Restrict `PassRole` to specific role ARNs; otherwise a user can hand an admin role to a Lambda they create (privilege escalation) |
| Wildcard `Principal: "*"` in trust policies | Always name principals; add conditions |
| Confused deputy | `aws:SourceArn`, `aws:SourceAccount`, external ID |
| AI agent tool misuse via prompt injection | Agent runtime role scoped to exactly its tools; deny destructive actions explicitly |
| Root user used daily | MFA, no keys, alerting on root sign-in |

### Performance and scalability

- Create SDK clients once and reuse them; credential refresh is handled for you.
- IAM itself scales with AWS; the scaling concern is **organisational**: thousands of roles need naming, tagging and automation.
- STS has request quotas; very high-volume `AssumeRole` loops should cache credentials until near expiry.

### Common implementation mistakes

- Attaching `AdministratorAccess` to a Lambda "temporarily" and forgetting.
- Confusing the ECS **task role** (your code) with the **task execution role** (ECS pulling images and writing logs).
- Forgetting `/*` on S3 object ARNs: `arn:aws:s3:::bucket` is the bucket (for `ListBucket`); `arn:aws:s3:::bucket/*` is the objects (for `GetObject`).
- Using IAM users for app end users.
- Hard-coding the account ID and Region in many policies instead of parameterising them in IaC.

### Troubleshooting table

| Symptom | Likely cause | First check |
|---|---|---|
| Works locally, fails in Lambda | Local SSO admin vs narrow Lambda role | Compare `get_caller_identity()` in both |
| Works in one Region only | SCP Region restriction or resource ARN has a Region | Error message + SCPs |
| `ListBucket` works but `GetObject` fails | Missing `/*` resource | Policy resource ARNs |
| Cross-account access fails | Only one side allows it | Both identity and resource policy (Topic 2) |
| Fails right after deployment, then works | IAM eventual consistency | Add retry with backoff |

### Cost optimisation and fault tolerance

IAM is free and globally resilient. Design for its eventual consistency (retries) and avoid making your app's request path depend on *changing* IAM at runtime.

---

## PART I: Quick Revision

**Important points to remember**

1. IAM answers: who (principal) can do what (action) on which resource (ARN) under which conditions.
2. Everything is denied by default; explicit Allow grants; explicit Deny always wins.
3. Roles give temporary credentials through STS; use them for all workloads.
4. A role = trust policy (who can assume) + permissions policy (what it can do).
5. Humans use IAM Identity Center; app end users use Cognito, not IAM.
6. IAM is global and free.

**Key terminology:** principal, IAM user, group, role, trust policy, permissions policy, managed vs inline policy, STS, AssumeRole, session token, instance profile, task role, execution role, Identity Center, permission set, ARN, condition key, ABAC, least privilege, `iam:PassRole`, confused deputy, external ID.

**Important interview concepts:** user vs role; evaluation logic; least privilege; OIDC federation for CI/CD; troubleshooting `AccessDenied`; confused deputy; `PassRole` privilege escalation.

**One real-world takeaway:** in a RAG or agent system, give every component its own narrowly scoped role so that a compromised or prompt-injected component can't reach beyond its job.

**Common mistakes:** admin policies on workloads, long-term keys in code, missing `/*` on S3 ARNs, confusing task role and execution role, forgetting inference profile ARNs for Bedrock.

**Production considerations:** IaC-managed policies, Access Analyzer in CI, permission boundaries, tagging, multi-account with SCPs, CloudTrail for audit.

**Next topic:** [Topic 2: Identity-Based vs Resource-Based Policies](02-iam-policy-types.md)

---

### References

- [How IAM works](https://docs.aws.amazon.com/IAM/latest/UserGuide/intro-structure.html)
- [IAM identities](https://docs.aws.amazon.com/IAM/latest/UserGuide/id.html)
- [Policy evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)
- [Security best practices in IAM](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)
- [IAM and AWS STS quotas](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_iam-quotas.html)
- [IAM Identity Center](https://docs.aws.amazon.com/singlesignon/latest/userguide/what-is.html)
- [Identity-based policy examples for Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/security_iam_id-based-policy-examples.html)
