# Topic 2: Identity-Based vs Resource-Based Policies

**Level 1: AWS Core Fundamentals** · Topic 2 of 42 · Previous: [Topic 1: IAM Fundamentals](01-iam-fundamentals.md) · Next: [Topic 3: Global Infrastructure](03-global-infrastructure.md)

---

## PART A: Topic Overview

### 1. What is this topic about?

In Topic 1 you attached policies to **identities** (users, groups, roles). That's only half the picture. AWS has several **policy types**, and the two you'll use every week are:

- **Identity-based policies:** attached to *who* is acting. "This role may read bucket X."
- **Resource-based policies:** attached to *the thing being accessed*. "This bucket may be read by role Y."

Analogy: a concert.

| Concert | AWS |
|---|---|
| Your ticket says "you may enter Gate 3" | Identity-based policy (travels with you) |
| Gate 3's guest list says "these people may enter" | Resource-based policy (lives on the resource) |
| Venue rule: "nobody enters after 10 PM" | SCP / RCP (organisation-wide guardrail) |
| "This staff member can only issue tickets for Gates 1-3" | Permissions boundary (cap on what an identity can ever get) |
| A wristband valid only for tonight's show | Session policy (narrows one session) |

### 2. Why is it important for an AI engineer?

AI systems constantly cross boundaries:

- **Cross-account:** the data platform team's account owns the S3 data lake; your RAG app runs in another account.
- **Service-to-service:** Bedrock Knowledge Bases reading your S3 bucket; a Bedrock Agent invoking your Lambda; S3 triggering an ingestion Lambda; EventBridge sending to SQS.
- **Encryption:** every KMS key has a **key policy** (a resource-based policy). If it doesn't allow your role, your encrypted documents are unreadable, even with `s3:GetObject`.

Most "I have the permission but still get AccessDenied" problems in AI pipelines come from a missing resource-based policy, a KMS key policy, or an SCP.

### 3. What problem does it solve?

| Problem | Policy type that solves it |
|---|---|
| Give a role in *your* account access to things | Identity-based |
| Let *another account* (or an AWS service) access your resource without creating a role for them | Resource-based |
| Prevent anyone in the company using non-approved Regions | SCP (Service Control Policy) |
| Ensure no one outside your organisation can access your S3/KMS/Secrets resources, whatever individual policies say | RCP (Resource Control Policy) |
| Let developers create roles without being able to create admin roles | Permissions boundary |
| Give one job a narrower subset of a role's permissions | Session policy |

### 4. Where is it used in real AI applications?

- **S3 bucket policy** allowing a Bedrock Knowledge Base service role and denying any non-TLS access.
- **Lambda resource-based policy** allowing `bedrock.amazonaws.com` (for an agent action group), `s3.amazonaws.com` (for upload triggers) or `apigateway.amazonaws.com` to invoke the function.
- **KMS key policy** allowing the ingestion role to decrypt documents and the SageMaker role to encrypt model artifacts.
- **SQS queue policy** allowing an SNS topic or EventBridge rule to send messages to an embeddings queue.
- **Secrets Manager resource policy** letting a role in a shared-services account read an LLM provider API key.
- **ECR repository policy** allowing the production account to pull images built in the CI account.
- **OpenSearch Serverless data access policies** (a service-specific resource-side policy) naming which roles can read/write a vector collection.

### 5. Why would an organisation choose one over the other?

| Choose identity-based when | Choose resource-based when |
|---|---|
| Access is within one account | Access is cross-account and you don't want callers to switch roles |
| You manage permissions per workload | An AWS service needs to call your resource (S3 → Lambda) |
| You want one place to see "what can this role do?" | You want one place to see "who can touch this sensitive resource?" |
| | You want to deny broadly at the resource (e.g. deny everything not from my VPC endpoint) |

In practice you use **both**: identity policies for normal access, resource policies to lock down sensitive resources and enable service/cross-account access.

### 6. Advantages and limitations

| | Identity-based | Resource-based |
|---|---|---|
| Advantages | Supported by every service; easy to reason about per workload | Cross-account without role switching; protects the resource no matter who has identity permissions; required for service principals |
| Limitations | Can't grant other accounts access alone; can't protect a resource from other identities' allows | **Not every service supports them**; size limits (S3 bucket policy 20 KB); scattered across many resources; easy to accidentally make public with `"Principal": "*"` |

### 7. When to choose which

- Same account, your own workload → identity-based is enough (resource-based optional extra lock).
- Another account needs access → identity policy **in their account** + resource policy **on your resource** (or a cross-account role).
- An AWS service invokes your resource → resource-based policy with `aws:SourceArn`/`aws:SourceAccount`.
- Organisation-wide rule → SCP (limits your principals) or RCP (limits access to your resources).

---

## PART B: Important Concepts

### 1. All the policy types

| Policy type | Attached to | Grants permissions? | Has `Principal`? | Typical example |
|---|---|---|---|---|
| Identity-based (managed or inline) | User, group, role | **Yes** | No | Role may `bedrock:InvokeModel` |
| Resource-based | Resource (S3 bucket, KMS key, Lambda, SQS, SNS, Secrets Manager secret, ECR repo, API Gateway...) | **Yes** | **Yes** | Bucket allows role from account B |
| Role trust policy | Role (it's a resource-based policy on the role) | Grants `sts:AssumeRole*` | Yes | Lambda service may assume this role |
| Permissions boundary | User or role | **No**, sets a maximum | No | Dev-created roles can never exceed "app permissions" |
| SCP (Service Control Policy) | Organization root, OU or account | **No**, sets a maximum for *principals* in those accounts | No | Deny all actions outside `ap-south-1`/`ap-south-2` |
| RCP (Resource Control Policy) | Organization root, OU or account | **No**, sets a maximum for *resources* in those accounts (supports S3, STS, KMS, SQS, Secrets Manager and more) | Yes | Deny access to our buckets from principals outside our org |
| Session policy | Passed in `AssumeRole` / federation call | **No**, narrows that session | No | Eval job session may only read one prefix |
| ACLs | Some resources (legacy S3 ACLs) | Yes (coarse) | Grantee | Disabled by default on new S3 buckets; avoid |
| Endpoint policy | VPC endpoint | **No**, limits what passes through the endpoint | Yes | Endpoint only reaches approved buckets |

**Key idea:** only identity-based, resource-based (including trust) and ACLs **grant**. Everything else only **restricts**.

### 2. Identity-based policy

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": ["s3:GetObject"],
    "Resource": "arn:aws:s3:::datalake-prod/rag-corpus/*"
  }]
}
```

No `Principal`: the principal is whoever the policy is attached to.

### 3. Resource-based policy (S3 bucket policy)

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowRagIngestRoleFromAppAccount",
      "Effect": "Allow",
      "Principal": { "AWS": "arn:aws:iam::222222222222:role/rag-ingest-role" },
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::datalake-prod/rag-corpus/*"
    },
    {
      "Sid": "DenyInsecureTransport",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:*",
      "Resource": ["arn:aws:s3:::datalake-prod", "arn:aws:s3:::datalake-prod/*"],
      "Condition": { "Bool": { "aws:SecureTransport": "false" } }
    }
  ]
}
```

Notice:

- `Principal` names **who**: an account (`"AWS": "arn:aws:iam::222222222222:root"` means the whole account, delegated to its admins), a specific role, a service (`"Service": "bedrock.amazonaws.com"`), or `"*"` (everyone; dangerous with Allow, normal with Deny + condition).
- The `Deny` with `"Principal": "*"` and a condition is a standard hardening pattern.

### 4. Same-account vs cross-account evaluation

**Same account:** an Allow in **either** the identity-based policy **or** the resource-based policy is enough (if no Deny, and guardrails allow).

> Nuance: for a few resources (notably **KMS keys** and **role trust policies**), the resource policy must allow access for identity policies to matter at all. A KMS key policy that doesn't enable IAM policies in the account means even an admin's identity policy doesn't help.

**Cross-account:** **both** sides must allow.

```mermaid
flowchart LR
    subgraph B["Account B (222222222222): app account"]
        R["rag-ingest-role<br/>Identity policy: ALLOW s3:GetObject<br/>on datalake-prod/rag-corpus/*"]
    end
    subgraph A["Account A (111111111111): data account"]
        S3["Bucket datalake-prod<br/>Bucket policy: ALLOW role B to s3:GetObject"]
    end
    R -->|"GetObject: allowed only if BOTH policies allow"| S3
```

If either side is missing, the result is `AccessDenied`.

### 5. Two ways to do cross-account access

| | Resource-based policy | Cross-account role |
|---|---|---|
| How | Account A's resource policy names account B's role | Account A creates a role trusting account B; B's code calls `AssumeRole` |
| Caller keeps its own identity | **Yes** (can still use its own account's resources in the same code) | No, it becomes the role in account A |
| Works for | Services that support resource policies (S3, KMS, SQS, SNS, Lambda, Secrets Manager, ECR...) | Any service |
| Who "owns" objects written | Caller (for S3 with ACLs disabled, the bucket owner owns all objects) | Account A role |
| Typical AI use | Shared S3 data lake, shared ECR images | Central MLOps account deploying into prod accounts |

### 6. Service principals and the confused deputy

When an AWS service calls your resource, the principal is a **service principal**:

| Service principal | Example |
|---|---|
| `s3.amazonaws.com` | S3 invoking Lambda on upload |
| `bedrock.amazonaws.com` | Bedrock Agent invoking an action-group Lambda; Knowledge Base assuming its role |
| `events.amazonaws.com` | EventBridge sending to SQS/Lambda |
| `sns.amazonaws.com` | SNS delivering to SQS |
| `apigateway.amazonaws.com` | API Gateway invoking Lambda |
| `sagemaker.amazonaws.com` | SageMaker assuming its execution role |

Always add `aws:SourceArn` and/or `aws:SourceAccount` so only **your** bucket/agent/rule can use the permission.

### 7. Permissions boundaries

A permissions boundary is a managed policy attached to a user/role as a **ceiling**. Effective permissions = identity policy **∩** boundary.

```mermaid
flowchart LR
    IP["Identity policy<br/>s3:*, bedrock:*, iam:*"] --> E["Effective permissions<br/>(intersection)<br/>s3:* and bedrock:*"]
    PB["Permissions boundary<br/>s3:*, bedrock:*, logs:*"] --> E
```

Classic use: allow developers `iam:CreateRole` **only if** the new role has the boundary attached (condition `iam:PermissionsBoundary`), so they can't create an admin role and escalate.

### 8. SCPs and RCPs (AWS Organizations)

- **SCP:** "principals in these accounts can do at most X". Doesn't affect the management account. Doesn't affect service-linked roles.
- **RCP:** "resources in these accounts can be accessed at most like X", regardless of who the caller is. Great for "no access from outside our organisation" (`aws:PrincipalOrgID`).

Neither grants anything. Both commonly use **Deny** statements.

### 9. The full evaluation picture

```mermaid
flowchart TD
    A["Request"] --> D{"Explicit Deny anywhere?<br/>(identity, resource, SCP, RCP, boundary, session)"}
    D -->|Yes| X1["DENY"]
    D -->|No| O{"SCP allows? RCP allows?"}
    O -->|No| X2["DENY"]
    O -->|Yes| R{"Resource-based policy allows?<br/>(same account)"}
    R -->|Yes| OK1["ALLOW*"]
    R -->|No| I{"Identity policy allows?"}
    I -->|No| X3["DENY"]
    I -->|Yes| PB{"Permissions boundary allows?"}
    PB -->|No| X4["DENY"]
    PB -->|Yes| SP{"Session policy allows<br/>(if any)?"}
    SP -->|No| X5["DENY"]
    SP -->|Yes| OK2["ALLOW"]
```

\* Simplified: same-account resource-policy allows have special cases with boundaries and session policies. For cross-account, *both* the resource policy and the caller's identity side must allow. Read the official flowchart for the exact rules.

### 10. Which services support resource-based policies? (common ones)

| Supports resource-based policies | Doesn't (identity only) |
|---|---|
| S3 buckets, S3 Vectors buckets, KMS keys, Lambda functions, SQS queues, SNS topics, Secrets Manager secrets, ECR repositories, API Gateway REST APIs, EventBridge event buses, OpenSearch domains (domain access policy), Glue Data Catalog, CloudWatch Logs (some), Backup vaults | EC2 instances, most of DynamoDB historically (DynamoDB added resource-based policies for tables and streams in 2024), RDS instances (use IAM auth + network), Bedrock foundation model invocation (control via identity policies; some Bedrock resources like custom models and agents integrate with other mechanisms) |

When unsure, check the "AWS services that work with IAM" page: it has a "Resource-based policies" column.

### 11. Security, performance and cost

- **Security:** resource policies are where accidental **public access** happens (`"Principal": "*"` with Allow). S3 Block Public Access and IAM Access Analyzer external-access findings catch this.
- **Performance:** no measurable impact.
- **Cost:** all policy types are free. Organizations is free.

### 12. Comparison summary

| Question | Identity-based | Resource-based |
|---|---|---|
| Where attached | User/group/role | Resource |
| Names a Principal | No | Yes |
| Cross-account alone | No | No (caller side must allow too), but no role switch needed |
| Service-to-service triggers | No | Yes |
| Supported everywhere | Yes | No |
| Risk of public exposure | Low | **High if misconfigured** |

---

## PART C: Visual Learning

> Official AWS diagrams are on the linked pages. This repo uses verified official links plus Mermaid diagrams that render directly on GitHub.

### Diagram 1: Identity-based vs resource-based

```mermaid
flowchart LR
    subgraph ID["Identity-based: attached to WHO"]
        U["Role: rag-query-role"] --- P1["Policy: may s3:GetObject on bucket X"]
    end
    subgraph RB["Resource-based: attached to WHAT"]
        B["Bucket X"] --- P2["Bucket policy: rag-query-role may s3:GetObject"]
    end
```

Official page with AWS's diagram: [Identity-based policies and resource-based policies](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_identity-vs-resource.html)

**Explanation:** the same permission can be expressed from either side. In one account, either is enough. Across accounts, you need both. Resource-based policies are the only way to name *external* principals and AWS services directly on the resource.

### Diagram 2: Cross-account access

Official explanation: [Cross-account policy evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic-cross-account.html). Mermaid version in Part B section 4.

### Diagram 3: Policy types at a glance

Official overview: [Policies and permissions in IAM](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html). The table in Part B section 1 summarises every type on that page.

---

## PART D: AI Engineering Use Case

### Business problem

A bank's **data platform account** owns the curated document lake in S3, encrypted with a customer managed KMS key. The **GenAI app account** runs a Bedrock Knowledge Base and a query Lambda. Security wants: no copying data between accounts, no public access ever, TLS only, and nobody outside the organisation able to read the data even if someone writes a bad policy.

### Services involved

S3, KMS, IAM roles, Bedrock Knowledge Bases, Lambda, AWS Organizations (SCP + RCP).

### Architecture

```mermaid
flowchart LR
    subgraph APP["GenAI app account 222222222222"]
        KB["Bedrock Knowledge Base<br/>service role: kb-role"]
        QL["Query Lambda<br/>role: rag-query-role"]
    end
    subgraph DATA["Data platform account 111111111111"]
        S3["S3: datalake-prod/rag-corpus/<br/>bucket policy allows kb-role"]
        KMS["KMS key<br/>key policy allows kb-role kms:Decrypt"]
    end
    ORG["Organizations<br/>SCP: approved Regions only<br/>RCP: deny principals outside org"]
    KB -->|"s3:GetObject, s3:ListBucket"| S3
    KB -->|"kms:Decrypt"| KMS
    QL -->|"bedrock:Retrieve, InvokeModel"| KB
    ORG -.guards.-> APP
    ORG -.guards.-> DATA
```

### How they communicate and authenticate

1. `kb-role` (app account) has an **identity policy**: `s3:GetObject` on `datalake-prod/rag-corpus/*`, `s3:ListBucket` on the bucket, `kms:Decrypt` on the key ARN.
2. The **bucket policy** (data account) allows `kb-role`'s ARN those same actions, and denies non-TLS requests.
3. The **KMS key policy** (data account) allows `kb-role` `kms:Decrypt` (cross-account KMS also needs both sides).
4. **RCP** on the data account denies S3/KMS access to any principal whose `aws:PrincipalOrgID` isn't the bank's organisation.
5. **SCP** on both accounts denies actions outside approved Regions.

### Flow (ingestion sync)

1. Bedrock assumes `kb-role` (trust policy: `bedrock.amazonaws.com` with `aws:SourceAccount` = app account).
2. It lists and reads objects from the data account's bucket: identity side allows, bucket policy allows, RCP allows (same org), TLS used.
3. S3 needs KMS to decrypt: key policy and identity policy both allow `kms:Decrypt`.
4. Bedrock chunks, embeds and stores vectors in the app account's vector store.

### Why designed this way

- Data stays in its owning account; the owner controls access centrally in the bucket and key policies.
- The RCP is a safety net: even if a developer writes `"Principal": "*"`, outsiders still can't read.
- Least privilege on both sides.

### What happens when a component fails

| Missing piece | Symptom |
|---|---|
| Bucket policy doesn't name `kb-role` | KB sync fails with S3 access denied |
| Key policy missing | S3 returns access denied (KMS) even though S3 permissions are right |
| `s3:ListBucket` on bucket ARN missing | Sync finds zero documents or fails listing |
| RCP/SCP Deny | Denied with "explicit deny in a resource/service control policy" |

### Security and performance

- Use **S3 Bucket Keys** with SSE-KMS to cut KMS request volume (Topic 4/9).
- Turn on Access Analyzer for external access findings in the data account.

---

## PART E: Integration with AI Engineering Technologies

### Python/boto3: write and read a bucket policy

```python
import json
import boto3

s3 = boto3.Session(profile_name="learn").client("s3")
BUCKET = "acme-rag-docs-123"

policy = {
    "Version": "2012-10-17",
    "Statement": [{
        "Sid": "DenyInsecureTransport",
        "Effect": "Deny",
        "Principal": "*",
        "Action": "s3:*",
        "Resource": [f"arn:aws:s3:::{BUCKET}", f"arn:aws:s3:::{BUCKET}/*"],
        "Condition": {"Bool": {"aws:SecureTransport": "false"}},
    }],
}
s3.put_bucket_policy(Bucket=BUCKET, Policy=json.dumps(policy))
print(json.loads(s3.get_bucket_policy(Bucket=BUCKET)["Policy"]))
```

### Python/boto3: allow S3 to invoke an ingestion Lambda (resource-based policy on Lambda)

```python
import boto3

lam = boto3.client("lambda", region_name="ap-south-1")
lam.add_permission(
    FunctionName="rag-ingest",
    StatementId="AllowS3Invoke",
    Action="lambda:InvokeFunction",
    Principal="s3.amazonaws.com",
    SourceArn="arn:aws:s3:::acme-rag-docs-123",   # only this bucket
    SourceAccount="123456789012",                 # only from my account
)
```

### FastAPI / LangChain / LangGraph

Your app code doesn't change between identity- and resource-based access. A LangChain `AmazonKnowledgeBasesRetriever` or a boto3 `s3.get_object` call just runs with the runtime role; whether access was granted by the identity policy, a bucket policy, or both, is decided in AWS. What changes is **where** you debug when it fails.

### Bedrock

- **Knowledge Base service role** needs a trust policy for `bedrock.amazonaws.com` and permissions for S3, the embeddings model and the vector store.
- **Agent action group Lambda** needs a Lambda **resource-based** policy allowing `bedrock.amazonaws.com` with `aws:SourceArn` = the agent ARN.

### Docker / ECR

Cross-account image pulls: the ECR repository policy in the CI account allows the prod account's task execution role `ecr:BatchGetImage` and `ecr:GetDownloadUrlForLayer`; the prod role's identity policy allows them too.

---

## PART F: Practical Implementation

> **Cost:** an empty S3 bucket and a few policy calls cost essentially nothing (well within free allowances). Delete the bucket afterwards.

### 1. Prerequisites

Topic 1 setup (SSO profile `learn`), boto3.

### 2. Console: add a bucket policy

1. S3 → **Create bucket** → name `yourname-policy-lab-<random>` → Region `ap-south-1` → keep **Block all public access** ON → Create.
2. Open the bucket → **Permissions** → **Bucket policy** → **Edit**.
3. Paste the `DenyInsecureTransport` policy (replace the bucket name) → **Save**.
4. Note the **Policy generator** link and the **Access Analyzer** findings shown on this page.

### 3. CLI

```powershell
aws s3api create-bucket --bucket yourname-policy-lab-123 `
    --region ap-south-1 --create-bucket-configuration LocationConstraint=ap-south-1 --profile learn

aws s3api put-bucket-policy --bucket yourname-policy-lab-123 `
    --policy file://deny-insecure.json --profile learn

aws s3api get-bucket-policy --bucket yourname-policy-lab-123 --profile learn
aws s3api get-bucket-policy-status --bucket yourname-policy-lab-123 --profile learn   # IsPublic?
```

| Command | Meaning |
|---|---|
| `create-bucket ... LocationConstraint` | Outside `us-east-1` you must state the Region |
| `put-bucket-policy` | Attaches/replaces the resource-based policy |
| `get-bucket-policy-status` | Tells you whether the policy makes the bucket public |

### 4. Python: check a role's effective access with a resource policy

```python
import json
import boto3

iam = boto3.Session(profile_name="learn").client("iam")
s3 = boto3.Session(profile_name="learn").client("s3")

bucket_policy = s3.get_bucket_policy(Bucket="yourname-policy-lab-123")["Policy"]

result = iam.simulate_principal_policy(
    PolicySourceArn="arn:aws:iam::<ACCOUNT_ID>:role/rag-lambda-role",
    ActionNames=["s3:GetObject"],
    ResourceArns=["arn:aws:s3:::yourname-policy-lab-123/doc.pdf"],
    ResourcePolicy=bucket_policy,          # include the resource-based policy in the simulation
    ContextEntries=[{
        "ContextKeyName": "aws:SecureTransport",
        "ContextKeyValues": ["false"],
        "ContextKeyType": "boolean",
    }],
)
for r in result["EvaluationResults"]:
    print(r["EvalActionName"], r["EvalDecision"])   # expect explicitDeny (non-TLS)
```

### 5. Project structure

```
policy-lab/
├── policies/
│   ├── deny-insecure.json
│   └── lambda-allow-s3.json
├── simulate.py
└── requirements.txt
```

### 6. IAM permissions needed

`s3:CreateBucket`, `s3:PutBucketPolicy`, `s3:GetBucketPolicy`, `s3:GetBucketPolicyStatus`, `s3:DeleteBucket`, `iam:SimulatePrincipalPolicy`.

### 7. Network setup

None.

### 8. Security best practices

1. Keep **S3 Block Public Access** on at account level.
2. Never use `"Principal": "*"` with `Allow` unless you truly mean public, and then add conditions.
3. Add `aws:SourceArn` / `aws:SourceAccount` for service principals.
4. Use RCPs/SCPs for organisation-wide rules.
5. Enable IAM Access Analyzer to detect external and public access.
6. Prefer `aws:PrincipalOrgID` over listing many account IDs.

### 9. Common errors

| Error | Cause | Fix |
|---|---|---|
| `MalformedPolicy: Invalid principal in policy` | Role ARN doesn't exist (or was deleted and recreated) | Create the role first; recreated roles get a new internal ID, so re-save the policy |
| `AccessDenied` on `put-bucket-policy` | Block Public Access rejects a public policy | Don't make it public, or (rarely) adjust BPA deliberately |
| Cross-account `AccessDenied` | Only one side allows | Add both identity and resource policy statements |
| S3 works, but reads fail with KMS error | Key policy doesn't allow the caller | Update the key policy (Topic 9) |
| Lambda not triggered by S3 | Missing Lambda resource policy | `add_permission` with S3 principal |

### 10. Debugging techniques

- Error messages often say **which** policy type denied: "no identity-based policy allows", "no resource-based policy allows", "explicit deny in a service control policy", "...resource control policy", "...permissions boundary".
- Policy simulator with `ResourcePolicy`.
- `aws lambda get-policy --function-name rag-ingest` to see the Lambda's resource policy.
- Access Analyzer findings.

### 11. Cost

Free (policies). The bucket costs nothing while empty.

### 12. Cleanup

```powershell
aws s3api delete-bucket-policy --bucket yourname-policy-lab-123 --profile learn
aws s3 rb s3://yourname-policy-lab-123 --force --profile learn
```

### Development vs production

| Development | Production |
|---|---|
| Single account, identity policies only | Multi-account with bucket/key policies, SCPs, RCPs |
| Manual console edits | Policies in IaC with Access Analyzer validation in CI |

---

## PART G: Interview Preparation

**Question 1: What's the difference between identity-based and resource-based policies? When do you need both?**

**Answer:**
Identity-based policies are attached to a user, group or role and describe what that identity can do; they have no `Principal` element. Resource-based policies are attached to a resource such as an S3 bucket, KMS key, Lambda function or SQS queue and describe who can access it, so they include a `Principal`. Within one account, an allow in either is generally enough. Across accounts you need both: the caller's account must allow the action in its identity policy, and the resource's account must allow that caller in the resource policy. You also need resource-based policies whenever an AWS service invokes your resource, like S3 triggering a Lambda.

**Why:**
It explains cross-account design and the most common "I have permission but get AccessDenied" case.

**Real-world example:**
A RAG app account reading a data-lake bucket owned by a data platform account: the app role's identity policy allows `s3:GetObject`, and the bucket policy allows that role.

**Possible follow-up question:**
What's special about KMS key policies?

**Follow-up answer:**
Every KMS key must have a key policy, and IAM identity policies only work for a key if the key policy allows it (typically through a statement giving the account root principal access, which enables IAM policies). Without that, even an administrator can't use the key, which is why a missing key policy statement breaks encrypted S3 reads.

---

**Question 2: Explain SCPs, RCPs and permissions boundaries. Do any of them grant permissions?**

**Answer:**
None of them grant permissions; they only set maximums. An SCP, attached to an organisation root, OU or account, limits what principals in those accounts can do, for example denying all actions outside approved Regions. An RCP limits how resources in those accounts can be accessed, for example denying access to S3 buckets and KMS keys from any principal outside the organisation. A permissions boundary is attached to an individual user or role and caps its effective permissions to the intersection of its identity policy and the boundary; it's commonly used to let developers create roles without being able to escalate privileges.

**Why:**
These are the controls that enterprises use to enforce compliance regardless of individual mistakes.

**Real-world example:**
A GenAI platform with an SCP restricting Bedrock to India Regions for data residency, and an RCP preventing any external principal from reading document buckets.

**Possible follow-up question:**
Does an SCP affect the management account or service-linked roles?

**Follow-up answer:**
No. SCPs don't apply to the management account, and they don't restrict service-linked roles. That's one reason workloads should never run in the management account.

---

**Question 3: How do you let S3 trigger a Lambda function securely?**

**Answer:**
Configure the bucket's event notification to the function, and add a resource-based policy on the Lambda function allowing `lambda:InvokeFunction` for the principal `s3.amazonaws.com`, with `aws:SourceArn` set to the bucket ARN and `aws:SourceAccount` set to my account ID. The function's own execution role then needs identity permissions to read the uploaded object (and KMS decrypt if encrypted).

**Why:**
The `SourceArn`/`SourceAccount` conditions prevent the confused deputy problem: without them, any bucket (including someone else's with a similar setup) could invoke the function.

**Real-world example:**
Upload a PDF to `incoming/` → Lambda extracts text, chunks it, calls Titan Embeddings and writes vectors.

**Possible follow-up question:**
Why might bucket names make `SourceAccount` important?

**Follow-up answer:**
Bucket names are globally unique but can be deleted and recreated by another account. If you delete your bucket and someone else creates one with the same name, a policy with only `SourceArn` could match their bucket. `SourceAccount` pins it to your account.

---

**Question 4: A role in account B can't read objects from a bucket in account A even though the bucket policy allows the role. What could be wrong?**

**Answer:**
1. The role's **identity policy** in account B doesn't allow `s3:GetObject` on that bucket: cross-account needs both sides.
2. Objects are encrypted with **SSE-KMS** and the key policy (and the role's identity policy) don't allow `kms:Decrypt`.
3. The bucket policy names the role ARN, but the role was **deleted and recreated**, so the policy now references a stale principal ID.
4. An **SCP** in B or **RCP** in A denies it.
5. Old objects written with ACLs by another account might be owned by that writer if Object Ownership isn't set to "bucket owner enforced".
6. Wrong resource ARN (missing `/*`) or the object key is under a different prefix than allowed.

**Why:**
It covers the realistic layers: both-sides rule, encryption, principal IDs, guardrails, ownership.

**Real-world example:**
A Knowledge Base sync failing across accounts because the data lake used a customer managed KMS key whose policy didn't include the KB role.

**Possible follow-up question:**
How would you quickly see which layer denies it?

**Follow-up answer:**
Read the error message (it often names the policy type), check CloudTrail in both accounts for the failed event and its error code, and use the policy simulator with the bucket policy as the resource policy. For KMS, CloudTrail shows a separate `Decrypt` failure.

---

## PART H: Production Notes and Troubleshooting

### Production recommendations

- Resource policies on every sensitive resource with a **TLS-only deny** and an **org-only deny**.
- Use `aws:PrincipalOrgID` and RCPs instead of hand-maintained account lists.
- Keep bucket/key policies in IaC; validate with Access Analyzer `ValidatePolicy` and custom policy checks in CI.
- Monitor Access Analyzer external access findings.

### Vulnerabilities and prevention

| Risk | Prevention |
|---|---|
| Public bucket via `"Principal": "*"` | Block Public Access, Access Analyzer, RCP |
| Confused deputy via service principal | `aws:SourceArn`, `aws:SourceAccount` |
| Cross-account data exfiltration | RCP with `aws:PrincipalOrgID`; VPC endpoint policies |
| Privilege escalation via role creation | Permissions boundaries + condition on `iam:CreateRole` |

### Common mistakes

- Expecting a bucket policy alone to work cross-account.
- Forgetting KMS key policies.
- Recreating a role and not re-saving resource policies.
- Writing an SCP with `Allow` and expecting it to grant access.

### Troubleshooting table

| Message fragment | Meaning |
|---|---|
| "no identity-based policy allows" | Fix the caller's role |
| "no resource-based policy allows" | Fix the bucket/key/queue policy (cross-account) |
| "explicit deny in a service control policy" | Organisation guardrail |
| "explicit deny in a resource control policy" | Organisation resource guardrail |
| "explicit deny in a permissions boundary" / "because no permissions boundary allows" | Boundary on the role |
| "with an explicit deny in a resource-based policy" | e.g. TLS-only or VPC-only deny in bucket policy |

### Cost and fault tolerance

All free. Policies are globally replicated; plan for a few seconds of propagation after changes.

---

## PART I: Quick Revision

**Important points**

1. Identity-based: on the identity, no Principal. Resource-based: on the resource, has Principal.
2. Same account: either can allow. Cross-account: both must allow.
3. SCPs, RCPs, permissions boundaries and session policies only restrict.
4. Explicit Deny wins everywhere.
5. Service principals need `aws:SourceArn`/`aws:SourceAccount`.
6. KMS key policies are mandatory and gate everything.

**Key terminology:** resource-based policy, bucket policy, key policy, trust policy, service principal, SCP, RCP, permissions boundary, session policy, `aws:PrincipalOrgID`, confused deputy, cross-account role.

**Interview concepts:** both-sides rule, guardrails don't grant, S3 → Lambda permissions, troubleshooting cross-account access.

**Real-world takeaway:** in multi-account AI platforms, data owners protect buckets and keys with resource policies and organisation-wide RCPs; app teams get identity permissions in their own accounts.

**Common mistakes:** one-sided cross-account setup, missing KMS permissions, public principals, SCP "Allow" misconceptions.

**Production considerations:** IaC, Access Analyzer, TLS-only and org-only denies, boundaries for self-service role creation.

**Next topic:** [Topic 3: AWS Global Infrastructure: Regions, Availability Zones and Edge Locations](03-global-infrastructure.md)

---

### References

- [Identity-based and resource-based policies](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_identity-vs-resource.html)
- [Policies and permissions in IAM](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html)
- [Cross-account policy evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic-cross-account.html)
- [Permissions boundaries](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html)
- [Service control policies](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html)
- [Resource control policies](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_rcps.html)
- [The confused deputy problem](https://docs.aws.amazon.com/IAM/latest/UserGuide/confused-deputy.html)
- [AWS services that work with IAM](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_aws-services-that-work-with-iam.html)
