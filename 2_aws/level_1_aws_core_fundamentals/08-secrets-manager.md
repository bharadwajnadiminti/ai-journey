# Topic 8: AWS Secrets Manager

**Level 1: AWS Core Fundamentals** · Topic 8 of 42 · Previous: [Topic 7: Security Groups](07-security-groups.md) · Next: [Topic 9: AWS KMS](09-aws-kms.md)

---

## PART A: Topic Overview

### 1. What is AWS Secrets Manager?

**AWS Secrets Manager** stores, encrypts, controls access to, and **rotates** secrets: database passwords, API keys (OpenAI, Anthropic, Cohere, Pinecone, Slack), OAuth tokens and certificates. Your code fetches the secret at runtime with an IAM-authorised API call instead of keeping it in code, environment files or Git.

Analogy: a bank locker.

| Bank locker | Secrets Manager |
|---|---|
| Valuables in a locker, not under your mattress | Secrets stored centrally, not in code/.env |
| Only people on the authorised list can open it | IAM policies + resource policy decide who can read |
| The bank's vault security | KMS encryption at rest |
| Visit log at the counter | CloudTrail logs every `GetSecretValue` |
| Changing the lock combination regularly | Automatic rotation |

### 2. Why is it important for an AI engineer?

AI apps are full of secrets:

- Third-party LLM API keys (if you use providers outside Bedrock).
- Vector database credentials (Aurora pgvector password, Pinecone/Weaviate API keys, OpenSearch master user).
- Tool credentials for agents (Jira, Salesforce, GitHub, Slack tokens).
- Webhook signing secrets, JWT signing keys.

Leaked LLM keys are abused within minutes (attackers resell access), and leaked DB passwords expose your knowledge base. Secrets Manager is the standard AWS answer, and interviewers expect you to say "fetch from Secrets Manager using the task role" rather than "put it in an environment variable".

### 3. What problem does it solve?

| Problem | Secrets Manager answer |
|---|---|
| Keys hard-coded in code or committed `.env` files | Central store, fetched at runtime |
| Same password used for years | Automatic rotation (managed for RDS/Aurora/Redshift/DocumentDB; Lambda-based for others) |
| Nobody knows who read a secret | CloudTrail audit of every access |
| Secrets readable by anyone with server access | IAM-controlled access per role, KMS encryption |
| Multi-Region apps need the same secret | Replication to other Regions |
| Secrets shared across accounts | Resource-based policies |

### 4. Where is it used in AI applications?

- ECS task definition injects the Aurora pgvector credentials as environment variables from Secrets Manager at task start.
- A Lambda fetches an external LLM provider key (cached) to call a fallback model.
- RDS/Aurora with **managed master user password** stored and rotated in Secrets Manager automatically.
- Bedrock Knowledge Bases connecting to third-party vector stores (Pinecone, Redis Enterprise, MongoDB Atlas) reference credentials stored in Secrets Manager.
- Bedrock Agents/AgentCore tools retrieving OAuth tokens for external APIs.
- CI/CD pipelines reading deployment secrets.

### 5. Why do organisations choose it?

Rotation built in, fine-grained IAM and resource policies, KMS integration, auditing, cross-Region replication and native integration with RDS, ECS, EKS, Lambda, CloudFormation and Bedrock.

### 6. Advantages and limitations

| Advantages | Limitations |
|---|---|
| Automatic rotation | Costs per secret per month + per API call |
| KMS encryption, CloudTrail audit | Up to 64 KB per secret value |
| IAM + resource-based policies | API rate limits: cache in high-traffic apps |
| Native integrations (RDS, ECS, Lambda extension, EKS CSI driver) | Rotation for non-AWS secrets needs your own Lambda |
| Replication across Regions | Doesn't stop your app from logging the secret after fetching it |

### 7. Secrets Manager vs alternatives

| Need | Choose |
|---|---|
| Secrets needing rotation, cross-account sharing, audit | **Secrets Manager** |
| Plain configuration values (model IDs, feature flags, URLs), or low-cost secrets without rotation | **Systems Manager Parameter Store** (SecureString for encrypted values) |
| Dynamic feature flags and safe config rollout | **AWS AppConfig** (Topic 25) |
| Encryption keys themselves | **KMS** (Topic 9) |
| TLS certificates for load balancers | **AWS Certificate Manager** |

| | Secrets Manager | Parameter Store |
|---|---|---|
| Purpose | Secrets with lifecycle | Configuration (+ simple secrets) |
| Rotation | Built in | No (DIY) |
| Max size | 64 KB | 4 KB (standard), 8 KB (advanced) |
| Cost | Per secret per month + per 10,000 API calls | Standard tier free; advanced tier per parameter per month; higher throughput tier per call |
| Cross-account | Resource policies | Advanced tier sharing via AWS RAM |
| Replication | Built in multi-Region | No |

---

## PART B: Important Concepts

### 1. Terminology

| Term | Meaning |
|---|---|
| **Secret** | Named container, e.g. `prod/rag-api/openai`. Has an ARN with a random 6-character suffix. |
| **Secret value** | `SecretString` (text, often JSON) or `SecretBinary` |
| **Version** | Each update creates a new version with a version ID |
| **Staging labels** | `AWSCURRENT` (in use), `AWSPENDING` (being rotated in), `AWSPREVIOUS` (last good) |
| **Rotation** | Process that creates a new credential, updates the target system, and moves labels |
| **Rotation function** | A Lambda that implements rotation steps (managed rotation for supported AWS databases needs no Lambda of your own) |
| **Resource policy** | Resource-based policy on a secret (cross-account access) |
| **Replica secret** | Read-only copy in another Region |
| **Recovery window** | Deleted secrets can be restored for 7-30 days (default 30) |

### 2. How retrieval works

```mermaid
sequenceDiagram
    participant App as FastAPI on ECS (task role)
    participant SM as Secrets Manager
    participant KMS as KMS
    participant CT as CloudTrail
    App->>SM: GetSecretValue(prod/rag-api/pgvector) signed with task role creds
    SM->>SM: IAM + resource policy check
    SM->>KMS: Decrypt (using the secret's KMS key)
    KMS-->>SM: plaintext data key
    SM-->>App: SecretString over TLS
    SM->>CT: Log GetSecretValue event (not the value)
    App->>App: Cache value in memory for N minutes
```

### 3. Rotation lifecycle

Rotation Lambda steps (for custom rotation):

| Step | What happens |
|---|---|
| `createSecret` | Generate new credential, store as version with `AWSPENDING` |
| `setSecret` | Apply the new credential to the target (database user, API provider) |
| `testSecret` | Verify the new credential works |
| `finishSecret` | Move `AWSCURRENT` to the new version; old one becomes `AWSPREVIOUS` |

Strategies: **single user** (change the password of one user, brief risk window) or **alternating users** (two DB users swapped each rotation for zero downtime). Schedules can be as frequent as every 4 hours.

For API keys from external providers that have no API to create keys, rotation is often a manual process with Secrets Manager just storing versions; plan for it.

### 4. Encryption

Every secret is encrypted with a KMS key: the AWS managed key `aws/secretsmanager` by default, or a **customer managed key** (required for cross-account access and for stricter control). Callers need `secretsmanager:GetSecretValue` **and** `kms:Decrypt` on a customer managed key.

### 5. Access control

- **Identity policies** for roles that read secrets, scoped to specific secret ARNs (use a wildcard for the random suffix: `arn:aws:secretsmanager:ap-south-1:123456789012:secret:prod/rag-api/*`).
- **Resource policies** on secrets for cross-account access, or to deny access not from a VPC endpoint.
- **ABAC** with tags (`project=rag`) for scalable access patterns.
- **VPC interface endpoint** for private access.

### 6. Integrations

| Integration | How |
|---|---|
| **ECS** | `secrets` in the container definition injects values as env vars at task start (task **execution** role needs read access) |
| **EKS** | Secrets Store CSI Driver with the AWS provider mounts secrets as files |
| **Lambda** | AWS Parameters and Secrets Lambda Extension: local HTTP cache endpoint, fewer API calls |
| **RDS/Aurora** | `ManageMasterUserPassword`: RDS creates, stores and rotates the master password |
| **CloudFormation/CDK** | Dynamic references `{{resolve:secretsmanager:...}}`, generated secrets |
| **Bedrock** | Third-party vector store credentials for Knowledge Bases; tool credentials for agents |

### 7. Caching

Calling `GetSecretValue` on every request is slow (network call) and costly. Cache secrets in memory with a TTL (e.g. 5-15 minutes) using the **AWS Secrets Manager caching library** for Python (`aws-secretsmanager-caching`), the Lambda extension, or your own simple cache. After rotation, refresh on authentication failure.

### 8. Limits

| Item | Value |
|---|---|
| Secret value size | 64 KB |
| Versions | Older versions without labels are cleaned up over time (keep using labels) |
| `GetSecretValue` rate | Thousands of requests per second per account per Region (quota; cache anyway) |
| Recovery window | 7-30 days |

### 9. Security considerations

- Never log secrets; scrub them from exceptions and traces (LangChain/LangSmith callbacks, OpenTelemetry attributes).
- Don't pass secrets as plain environment variables in task definitions; use `secrets` references so values aren't visible in the console/API.
- Scope access per secret; separate secrets per environment.
- Require VPC endpoint access for production secrets where appropriate.
- Monitor with CloudTrail; alert on unusual access.

### 10. Performance and cost

- Latency: tens of ms per uncached call. Cache.
- Cost: a monthly fee per secret plus a fee per 10,000 API calls; replicas count as secrets. Parameter Store standard is free for simple config.

### 11. Comparison: where should this value live?

| Value | Where |
|---|---|
| Aurora password | Secrets Manager (managed rotation) |
| External LLM API key | Secrets Manager |
| Bedrock model ID, temperature, prompt version | Parameter Store or AppConfig |
| Feature flag "use reranker" | AppConfig |
| KMS key | KMS (never stored as a secret) |
| AWS access keys | **Nowhere**: use roles |

---

## PART C: Visual Learning

> Official diagrams are on the linked pages; diagrams here are Mermaid.

### Diagram 1: Retrieving a secret at runtime

The sequence diagram in Part B section 2. Official overview: [What is AWS Secrets Manager?](https://docs.aws.amazon.com/secretsmanager/latest/userguide/intro.html)

**Explanation:** the app authenticates with its role, Secrets Manager checks IAM and the secret's resource policy, decrypts with KMS, returns the value over TLS and logs the access (not the value) in CloudTrail.

### Diagram 2: Rotation with staging labels

```mermaid
flowchart LR
    V1["Version 1<br/>AWSCURRENT"] -->|"createSecret"| V2["Version 2<br/>AWSPENDING"]
    V2 -->|"setSecret + testSecret<br/>(update DB, verify)"| V2OK["Version 2 verified"]
    V2OK -->|"finishSecret"| FINAL["Version 2: AWSCURRENT<br/>Version 1: AWSPREVIOUS"]
```

Official explanation: [How rotation works](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html)

### Diagram 3: ECS injecting secrets

```mermaid
flowchart LR
    TD["Task definition<br/>secrets: DB_PASSWORD -> arn:...:secret:prod/pgvector"] --> AG["ECS agent<br/>(task EXECUTION role reads secret)"]
    AG --> C["Container env var DB_PASSWORD"]
    C --> APP["FastAPI connects to Aurora"]
```

Official reference: [Pass Secrets Manager secrets to ECS containers](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/specifying-sensitive-data.html)

---

## PART D: AI Engineering Use Case

### Business problem

A SaaS company's RAG platform uses Aurora pgvector, Bedrock for most generation, and an external LLM provider as a fallback for one premium feature. Previously the provider key was in a `.env` file baked into the Docker image, and the DB password hadn't changed in two years. Fix it with no downtime.

### Services involved

Secrets Manager (two secrets, customer managed KMS key), Aurora PostgreSQL (managed master password + app user rotation), ECS Fargate (FastAPI), Lambda (rotation), VPC endpoint for Secrets Manager, CloudTrail, CloudWatch alarms.

### Architecture

```mermaid
flowchart LR
    ECS["ECS Fargate: FastAPI + LangGraph<br/>task role"] -->|"GetSecretValue (cached 10 min)<br/>via VPC endpoint"| SM["Secrets Manager"]
    SM --> S1["prod/rag/pgvector-app<br/>alternating-users rotation, every 30 days"]
    SM --> S2["prod/rag/external-llm-key<br/>manual rotation runbook"]
    S1 --> ROT["Rotation Lambda<br/>(in VPC, reaches Aurora)"]
    ROT --> AUR["Aurora pgvector"]
    ECS --> AUR
    ECS --> BR["Bedrock (no secret needed: IAM role)"]
    ECS --> EXT["External LLM API (uses S2)"]
    SM -.encrypted with.-> KMS["KMS customer managed key"]
```

### Flow

1. On startup, the app fetches both secrets with its task role and caches them.
2. It connects to Aurora with the app user credentials; Bedrock calls need no secret at all (IAM role).
3. Every 30 days rotation runs: the Lambda creates the alternate DB user's new password, sets it, tests it, and promotes it.
4. The app's connection pool fails authentication on new connections after its cached value goes stale → the app refreshes the secret and reconnects (or the TTL expiry refreshes it first). With alternating users, the old credentials stay valid until the next rotation, so there's no outage.
5. For the external key: create a new key at the provider, `PutSecretValue`, wait for caches to refresh, revoke the old key at the provider.

### Why designed this way

- Removes secrets from images and code.
- Alternating-user rotation avoids downtime.
- Customer managed KMS key lets security revoke access centrally and audit decrypts.
- Bedrock via IAM eliminates a whole class of secrets: a strong argument for Bedrock in interviews.

### Failure handling

| Failure | Result / mitigation |
|---|---|
| Secrets Manager unreachable at startup | App fails fast with clear error; endpoint in every AZ; retries with backoff |
| Rotation Lambda can't reach Aurora | Rotation fails, `AWSCURRENT` unchanged (safe); alarm on rotation failure events |
| App caches old password forever | Authentication errors after rotation; implement refresh-on-auth-failure |
| Secret accidentally deleted | Restore within recovery window |

### Security and performance

- Task role allowed only those two secret ARNs + `kms:Decrypt` on the key.
- Resource policy denies access not via the VPC endpoint.
- Caching keeps added latency near zero for requests.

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

1. Secrets Manager → **Store a new secret** → **Other type of secret**.
2. Key/value: `api_key` = `dummy-value-for-lab` → Encryption key `aws/secretsmanager` → Next.
3. Name `dev/rag-lab/llm-key`, description, tag `project=rag-lab` → Next.
4. Rotation: leave off (no rotation Lambda for a dummy key) → Next → Store.
5. Open the secret → **Retrieve secret value**. Note the ARN suffix and the **Sample code** section.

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

Use the `get_secret` cache from Part E with `dev/rag-lab/llm-key`.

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
7. Secret scanning in CI (e.g. git-secrets, GitHub secret scanning) as a backstop.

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
| Local `.env` file (git-ignored) or a dev secret | Secrets Manager with rotation, KMS CMK, VPC endpoint |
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

### Production recommendations

- Naming convention and tags; separate accounts/environments.
- Customer managed KMS keys for production secrets.
- Rotation everywhere possible, with alarms and runbooks for manual rotations.
- VPC endpoints and resource policies restricting access paths.
- Caching in apps; refresh-on-failure logic.

### Vulnerabilities and prevention

| Vulnerability | Prevention |
|---|---|
| Secrets in Git/images/notebooks | Secrets Manager + scanning in CI |
| Secrets in logs/traces/LLM prompts | Redaction, never pass secrets to models, review observability callbacks |
| Overly broad `secretsmanager:*` | Per-ARN least privilege |
| Stale credentials forever | Rotation |
| Secrets in agent state checkpoints | Fetch at tool execution time, don't store in state |

### Performance and scalability

Cache values; avoid per-request calls; the Lambda extension and caching library handle this.

### Common mistakes

Confusing task role with execution role; forgetting KMS permissions; very long cache TTL with no refresh; using Secrets Manager for non-secret config at high call volumes.

### Troubleshooting

| Symptom | Check |
|---|---|
| Access denied | IAM, resource policy, KMS key policy |
| Timeouts | Network path: endpoint/NAT, SG on endpoint |
| Auth errors after rotation | App cache, connection pool |
| Rotation failing | Lambda logs, network to target, permissions |

### Cost and fault tolerance

Secrets Manager is regional and highly available; replicate secrets to DR Regions; cache to reduce cost.

---

## PART I: Quick Revision

**Important points**

1. Secrets Manager stores, encrypts (KMS), audits and rotates secrets.
2. Apps fetch secrets at runtime with their IAM role; cache them.
3. Staging labels: `AWSCURRENT`, `AWSPENDING`, `AWSPREVIOUS`.
4. Parameter Store for config; Secrets Manager for secrets with lifecycle.
5. ECS injection uses the task execution role; runtime fetches use the task role.
6. Bedrock via IAM roles needs no secret at all.

**Key terminology:** secret, version, staging label, rotation function, alternating users, resource policy, replica, recovery window, caching library, Lambda extension, Parameter Store SecureString.

**Interview concepts:** managing API keys, rotation without downtime, Secrets Manager vs Parameter Store, ECS secret injection failures.

**Real-world takeaway:** the best secret is no secret: use IAM roles for AWS services, and keep only third-party credentials in Secrets Manager.

**Common mistakes:** env-var secrets in images, missing KMS permissions, logging secrets, never rotating.

**Production considerations:** CMKs, rotation alarms, VPC endpoints, caching with refresh, per-secret least privilege.

**Next topic:** [Topic 9: AWS KMS](09-aws-kms.md)

---

### References

- [What is AWS Secrets Manager?](https://docs.aws.amazon.com/secretsmanager/latest/userguide/intro.html)
- [Rotate secrets](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html)
- [How rotation works](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html)
- [Secrets Manager best practices](https://docs.aws.amazon.com/secretsmanager/latest/userguide/best-practices.html)
- [Use Secrets Manager secrets in Lambda (extension)](https://docs.aws.amazon.com/secretsmanager/latest/userguide/retrieving-secrets_lambda.html)
- [Pass secrets to ECS containers](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/specifying-sensitive-data.html)
- [Parameter Store](https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-parameter-store.html)
