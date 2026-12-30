# 3: Identity-Based vs Resource-Based Policies

**[Topic 1: Foundations and access](../README.md#topic-1-foundations-and-access)** · **Sub-topic 3 of 42** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [2: IAM: Users, Roles, Policies and Permissions](02_iam_fundamentals.md) · **Next:** [4: Amazon S3](../topic_02_storage_compute_network/04_amazon_s3.md)

---

## PART A: Topic Overview

### Two places where a permission can be written

In [2: IAM](02_iam_fundamentals.md), you gave permissions to a role: "`rag-lambda-role` may read files in this bucket." The rule was attached to the one who acts. But there's a second place where you can write a rule: on the **thing** that's being used. A bucket can have its own rule that says: "I may be read by `rag-lambda-role`."

Both rules describe the same access from two sides:

- An **identity-based policy** is attached to a user or role. It says what that identity may do.
- A **resource-based policy** is attached to a resource, such as a bucket, a queue or an encryption key. It says who may use this resource.

You may know something similar from file sharing in Google Drive. Your account has certain abilities, such as creating documents. And each document has its own sharing list that says who can open it. To find out whether someone can read a document, you look at that document's list.

### Why isn't one kind enough?

For a small project in one account, identity-based policies are enough, and you may work for weeks without the other kind. You need resource-based policies in two situations, and both come up quickly in AI projects.

**Situation one: another AWS account needs access.** In larger companies, the data team has its own account with all company documents in S3. Your AI application runs in a different account. You can give your role any permission you like, but that can't open a bucket that belongs to someone else. Otherwise, anyone in the world could give themselves access to your data. The owner of the bucket must agree, and they do this with a policy on the bucket.

**Situation two: an AWS service must start something of yours.** When a PDF is uploaded, you want S3 to start your Lambda function. S3 isn't one of your roles, so there's nothing to attach an identity policy to. Instead, you put a rule on the function: "S3 may start me, but only for this bucket."

### Where you'll meet them in AI projects

- A **bucket policy** that lets an AI application in another account read documents.
- A policy on a **Lambda function** that allows S3, API Gateway or a Bedrock agent to call it.
- A **key policy** on a KMS encryption key. If it doesn't allow your role, you can't read the encrypted documents, even if you may read the bucket. This is one of the most confusing errors for beginners.
- A **queue policy** that lets EventBridge put messages in your SQS queue.
- A policy on an **ECR repository** that lets the production account download images from the build account.

### Rules above everything: guardrails

Large companies have another need. With 200 AWS accounts and 1,000 developers, someone will make a mistake one day. The security team wants rules that hold **even if** a developer writes a bad policy. Two examples: "Nobody uses Regions outside India", and "Nobody outside our company can read our buckets".

Such rules exist, and they work differently from normal policies. They never give access. They only set a limit. [Part B](#part-b-important-concepts-explained-one-at-a-time) explains them, because they're the reason for many errors that you can't solve in your own account.

---

## PART B: Important Concepts, Explained One at a Time

### 1. An identity-based policy, read as a sentence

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

"Allow reading all files in the folder `rag-corpus` of the bucket `datalake-prod`." Who is allowed? The policy doesn't say, because it doesn't need to. It's attached to a role, so it's about that role.

### 2. A resource-based policy names the person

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
    }
  ]
}
```

There's a new line here: `Principal`. This policy is attached to a bucket, so it must say **who** may read it. A principal can be a role, a whole account, or an AWS service.

This gives you a quick way to recognise which kind you're looking at. If a policy has a `Principal`, it belongs to a resource. The trust policy from [2: IAM](02_iam_fundamentals.md) also has one, because it's a resource-based policy attached to a role: it says who may use that role.

### 3. The dangerous star

`"Principal": "*"` means **everyone**, including people without any connection to your company. Together with `Allow`, it makes a bucket public. Many data leaks in the news happened this way.

With `Deny`, the same star is useful:

```json
{
  "Sid": "DenyInsecureTransport",
  "Effect": "Deny",
  "Principal": "*",
  "Action": "s3:*",
  "Resource": ["arn:aws:s3:::datalake-prod", "arn:aws:s3:::datalake-prod/*"],
  "Condition": { "Bool": { "aws:SecureTransport": "false" } }
}
```

Read it slowly: "Deny everyone everything in this bucket, **if** the connection isn't encrypted." Because a Deny always wins, nobody can use the bucket over an unencrypted connection. Many companies put this on every bucket.

### 4. The most important rule: same account or different accounts?

**In the same account, one Allow is enough.** It can be on the role or on the bucket. You don't need both.

**Between two accounts, both sides must allow it.** The role's account must say "my role may read this", and the bucket's account must say "that role may read me".

The reason becomes clear when you think about who decides. The bucket's owner decides who gets in. And your own company decides which outside places its programs may connect to. Each owner controls their own side.

Many people set up only the bucket policy, test it, get `AccessDenied` and don't understand why. When two accounts are involved, always check both sides.

```text
same account          role: Allow   bucket: (nothing)     ->  works
                      role: (nothing)   bucket: Allow     ->  works

two accounts          role: Allow   bucket: (nothing)     ->  AccessDenied
                      role: (nothing)   bucket: Allow     ->  AccessDenied
                      role: Allow   bucket: Allow         ->  works
```

**How to read this diagram**

Each line is one attempt. "Role" is the policy on the role, "bucket" is the policy on the bucket, and at the end is the result.

1. **The upper block, same account:** it's enough if **one** of the two sides says Allow. Lines 1 and 2 both work, although one side is empty.
2. **The lower block, two accounts:** one side is no longer enough. In the first two lines, there's an Allow, and you still get `AccessDenied`. Only the last line, with Allow on **both** sides, works.

The reason is simple. In your own account, you decide about both. But another company can't give itself access to your bucket, and you can't force your data on somebody else's role. So both owners have to agree.

**Remember:** if access works within the account but not from another one, one of the two sides is almost always missing.

### 5. The exception that surprises everyone: KMS keys

For encryption keys, the rule "one Allow is enough" doesn't quite work. A key trusts **only its own key policy**. If that policy doesn't mention you, and doesn't say that the account's IAM policies count, then nobody can use the key. Not even an administrator.

Normally, when you create a key in the console, AWS adds a sentence to the key policy that means "the IAM policies of this account count". After that, normal role permissions work as you'd expect. If you write key policies by hand and leave this sentence out, you may lock yourself out.

In practice, this means that reading an encrypted document needs **two** permissions: `s3:GetObject` for the file and `kms:Decrypt` for the key. If you have only the first, the error looks as if S3 refuses you, and you search in the wrong place.

### 6. Two ways to get into another account

Suppose your application in account B needs data in account A. You have two options.

**Option one: a resource-based policy.** Account A writes your role into its bucket policy. Your code stays the same and keeps its own identity. In one run, it can read from account A's bucket and write to your own database. For shared data, this is usually the simplest way.

**Option two: a role in the other account.** Account A creates a role that trusts account B. Your code assumes this role and gets temporary credentials. While it uses them, it **is** the role in account A and can no longer access things in account B. This works for all services, also for those without resource-based policies. A typical use is a build pipeline that deploys into the production account.

### 7. When AWS services act for you

Services have their own names as principals, such as `s3.amazonaws.com`, `lambda.amazonaws.com` or `bedrock.amazonaws.com`. If you allow `s3.amazonaws.com` to start your function, S3 can do it.

But S3 is used by millions of customers. Your rule says only "S3 may start this function". It doesn't say **whose** S3 bucket. In theory, a stranger could configure their own bucket to start your function with their files.

This is called the **confused deputy** problem: a service with real permission is used by the wrong person. You solve it with a condition that says exactly which resource and which account you mean:

```json
"Condition": {
  "ArnLike": { "aws:SourceArn": "arn:aws:s3:::acme-rag-docs-123" },
  "StringEquals": { "aws:SourceAccount": "123456789012" }
}
```

Make it a habit: whenever the principal is a service, add these conditions.

### 8. Permissions boundaries: a maximum for one role

Your developers need to create roles for their own Lambda functions. If you allow this, they could also create a role with administrator rights and use it. If you forbid it, they must ask an administrator every time.

A **permissions boundary** solves this. It's a policy that sets the maximum for a role. What the role can really do is only what's in **both** documents. If the role's own policy allows S3, Bedrock and IAM, and the boundary allows S3, Bedrock and logs, the result is S3 and Bedrock.

The company then says: "You may create roles, but only with this boundary attached." Developers can work freely, and nobody can give themselves more power.

```text
the role's own policy        S3   Bedrock   IAM
the boundary                 S3   Bedrock         Logs
                             ---  -------
what it can really do        S3   Bedrock                  only what's in both
```

**How to read this diagram**

Read the columns, not the lines. Each column is one service, and you compare the two policies in it.

1. **S3:** is in the role's policy and in the boundary. So it's permitted.
2. **Bedrock:** is in both as well. Permitted.
3. **IAM:** the role's policy allows it, but the boundary doesn't. So it's not permitted.
4. **Logs:** the boundary would allow it, but nobody has given it to the role. So it's not permitted either.

The bottom line shows what's left: only what's in **both**. A boundary therefore never gives permissions. It only sets the outer limit. This lets you allow a team to create its own roles without the risk that somebody gives themselves administrator rights.

### 9. SCPs and RCPs: rules for the whole company

Companies with many accounts manage them together with **AWS Organizations**. It offers two kinds of company-wide rules:

A **service control policy (SCP)** limits what the **people and programs** in these accounts can do. Example: "Nobody may use services outside the Mumbai and Hyderabad Regions."

A **resource control policy (RCP)** limits who can access the **resources** in these accounts. Example: "Nobody outside our organisation can read our buckets." Even if a developer makes a bucket public by mistake, strangers still can't read it.

The most common misunderstanding is that these rules give access. **They never do.** An SCP that allows S3 only means "S3 isn't forbidden here". Your role still needs its own permission.

### 10. Session policies: less access for one task

When your code assumes a role, it can pass along an extra policy that makes the permissions **smaller** for this one session. Suppose your worker role can read the folders of all customers. For each job, you start a session that can read only the folder of customer 17. If something goes wrong in that job, the other customers' data is still safe.

### 11. Putting it all together

When a request is checked, you can think of it as a list of questions:

1. Is there a Deny anywhere? Then the answer is no.
2. Do the company-wide rules permit it? If not, no.
3. Does the role or the resource allow it? Between two accounts: do **both** allow it? If not, no.
4. Does the role have a boundary or a session policy, and do they permit it? If not, no.
5. Otherwise, yes.

Only identity-based and resource-based policies can **give** access. All others can only take it away. If you remember this one sentence, you can solve most puzzles.

### 12. Which services have resource-based policies?

Not all of them do. The ones you'll use in AI projects are S3 buckets, KMS keys, Lambda functions, SQS queues, SNS topics, Secrets Manager secrets, ECR repositories, API Gateway REST APIs, EventBridge buses and DynamoDB tables. EC2 instances, for example, don't have them. When you're unsure, look at the AWS page "AWS services that work with IAM" in the references. It has a column for this.

### 13. Reading a policy you didn't write

At work, you'll read more policies than you write. Here's a method that works for all of them. Take this statement from an SQS queue:

```json
{
  "Effect": "Allow",
  "Principal": { "Service": "s3.amazonaws.com" },
  "Action": "sqs:SendMessage",
  "Resource": "arn:aws:sqs:ap-south-1:123456789012:rag-ingest-queue",
  "Condition": {
    "ArnLike": { "aws:SourceArn": "arn:aws:s3:::acme-rag-docs-123" },
    "StringEquals": { "aws:SourceAccount": "123456789012" }
  }
}
```

Ask five questions, always in this order:

1. **Is it Allow or Deny?** Allow.
2. **Who?** The S3 service. There's a principal, so this policy sits on a resource.
3. **What may it do?** Only send messages. It can't read them or delete the queue.
4. **On which thing?** On this one queue.
5. **Under which condition?** Only when the message is about this one bucket, which belongs to this one account.

In one sentence: "S3 may put messages in my ingest queue, but only for events from my own document bucket." If you can say a policy in one sentence, you've understood it. If you can't, it's probably trying to do too much.

### 14. Which one should you write? A simple way to decide

When you need to give access to something, go through these questions:

- **Is it one of your own roles, in your own account?** Write the permission on the role. When someone later asks "what can this function do?", they find everything in one place.
- **Is the other side in a different account?** Write it on both sides.
- **Must an AWS service start or write to something of yours?** Write it on the resource, with the source conditions.
- **Should something be forbidden for everyone, for example unencrypted connections?** Write a Deny on the resource.
- **Should something be forbidden in all accounts of the company?** That's an SCP or an RCP, and the platform team writes it.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: The same permission from two sides

```mermaid
flowchart LR
    subgraph ID["Written on the role"]
        U["rag-query-role"] --- P1["I may read bucket X"]
    end
    subgraph RB["Written on the bucket"]
        B["Bucket X"] --- P2["rag-query-role may read me"]
    end
```

**How to read this diagram**

The two boxes describe the **same** permission, but written in two different places.

1. **On the left**, the note hangs on the role: "I may read bucket X." This is an identity-based policy. Whoever manages the role writes it.
2. **On the right**, the note hangs on the bucket: "`rag-query-role` may read me." This is a resource-based policy. Whoever owns the bucket writes it.

In one account, either note is enough. Between two accounts, you need both.

**How this helps in practice:** when you want to know who can read a bucket, it isn't enough to look at the bucket. You also have to look at all the roles, because the permission may be written on the other side.

Official reference: [Identity-based policies and resource-based policies](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_identity-vs-resource.html)

### Diagram 2: Access between two accounts

```mermaid
flowchart LR
    subgraph B["Account B: your AI application"]
        R["rag-ingest-role<br/>policy: may read datalake-prod"]
    end
    subgraph A["Account A: the data team"]
        S["Bucket datalake-prod<br/>policy: rag-ingest-role may read me"]
        K["KMS key<br/>policy: rag-ingest-role may decrypt"]
    end
    R -->|"1. read the file"| S
    R -->|"2. decrypt it"| K
```

**How to read this diagram**

The two large boxes are two AWS accounts. Your application is in account B, and the data are in account A.

1. Arrow 1: the role reads the file from the bucket.
2. Arrow 2: the file is encrypted, so the role also has to use the key in KMS. S3 alone isn't enough.

Now count the permissions. For each arrow, you need one on each side:

| | Written on your role (B) | Written at the data team's (A) |
|---|---|---|
| Read the file | Allow on the bucket | Bucket policy |
| Decrypt it | Allow on the key | Key policy |

That makes four. If one of the four is missing, the file can't be read. The most frequently forgotten one is the key policy, because the error message appears when you're reading from S3, and everybody looks for the mistake there.

Official reference: [Cross-account policy evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic-cross-account.html)

---

## PART D: AI Engineering Use Case

### The business problem

A bank has a data team that keeps all approved documents in its own AWS account, encrypted with its own key. Another team is building an assistant with Bedrock Knowledge Bases in a second account. The security team says: the documents must not be copied, the bucket must never become public, and nobody outside the bank may read anything, even if someone makes a mistake.

### The design

```mermaid
flowchart LR
    subgraph APP["Application account"]
        KB["Bedrock Knowledge Base<br/>uses kb-role"]
    end
    subgraph DATA["Data team's account"]
        S3["S3: approved documents"]
        KMS["KMS key"]
    end
    KB -->|"list and read"| S3
    KB -->|"decrypt"| KMS
    ORG["Company-wide rules:<br/>only approved Regions,<br/>nobody from outside"] -.-> APP
    ORG -.-> DATA
```

**How to read this diagram**

Begin with the two boxes at the top and bottom, the two accounts, and then look at the dotted lines.

1. The Knowledge Base in the application account uses the role `kb-role`.
2. With it, it lists and reads the documents in the **data team's** bucket. For this, the bucket policy has to name the role.
3. It also needs the KMS key there, to decrypt them. For this, the key policy has to name the role.
4. **The dotted lines** come from the company-wide rules. They don't give anybody access. They're a frame around both accounts: only approved Regions, and nobody from outside the company. Even if somebody writes a much too generous bucket policy, this frame still holds.

**Remember:** solid arrows are access that somebody has granted. Dotted ones are limits that apply to everybody.

### Building it step by step

**Step 1: the role in the application account.** The team creates `kb-role`. Its trust policy allows the Bedrock service to use it, with a condition that it's for their own account. Its permissions policy says: list this bucket, read files in the folder `rag-corpus`, and decrypt with this key.

They test it, and it fails. That's expected, because so far only one side has agreed.

**Step 2: the bucket policy in the data account.** The data team adds a rule: `kb-role` from the application account may list the bucket and read this folder. They also add the rule that refuses unencrypted connections.

They test again. Now listing the files works, but reading them fails with `AccessDenied`. This is the point where many teams lose a day, because the S3 permissions are correct.

**Step 3: the key policy.** The files are encrypted, and the key doesn't know `kb-role`. The data team adds a rule to the key policy that allows `kms:Decrypt`. Now it works.

**Step 4: the safety net.** The security team adds two company-wide rules. An RCP refuses everybody who isn't part of the bank's organisation. An SCP forbids all Regions except the approved ones.

### Why is this better than copying the documents?

Copying would be easier: one job each night, and no permissions between accounts. But then two copies exist. When a document is withdrawn, someone must remember to delete it in both places, or the assistant continues to quote an old rule. The data team would no longer know who can read its documents. With this design, there's one copy, and its owner controls it.

### If something breaks later

| What you notice | What's probably missing |
|---|---|
| The sync finds no documents | `s3:ListBucket` on the bucket itself |
| Files are listed but can't be read | `kms:Decrypt`, on one of the two sides |
| It worked for months and then stopped | The role was deleted and created again. The bucket policy still points to the old one, even though the name is the same |
| The error mentions a service control policy | A company-wide rule. Talk to the security team |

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

[2: IAM](02_iam_fundamentals.md) setup (SSO profile `learn`), boto3.

### 2. Console: add a bucket policy

1. S3 > **Create bucket**. Name it `yourname-policy-lab-<random>`, choose the Region `ap-south-1`, keep **Block all public access** on, and create it.
2. Open the bucket > **Permissions** > **Bucket policy** > **Edit**.
3. Paste the `DenyInsecureTransport` policy (replace the bucket name), and choose **Save**.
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
| S3 works, but reads fail with KMS error | Key policy doesn't allow the caller | Update the key policy ([9: KMS](../topic_02_storage_compute_network/09_aws_kms.md)) |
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
| Manual console edits | Policies in infrastructure as code with Access Analyzer validation in CI |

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
Upload a PDF to `incoming/`. Lambda extracts the text, cuts it into chunks, calls Titan Embeddings and writes the vectors.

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

### What professional teams do

They keep S3 **Block Public Access** turned on for the whole account, so a wrong bucket policy can't make data public. They refuse unencrypted connections on each bucket. When many accounts of one company need access, they don't write a long list of account numbers. They use the condition `aws:PrincipalOrgID`, which means "everyone in our organisation". New accounts are then included automatically.

They also use IAM Access Analyzer, which reports every resource that can be reached from outside the account. In a company with hundreds of buckets, nobody would find these by reading policies.

### Four mistakes and how to recognise them

**Only one side agreed.** The bucket policy is perfect, but the role in the other account has no permission. Check both sides.

**The encryption key was forgotten.** S3 permissions are right on both sides, and reading still fails. Look at the key policy.

**The role was created again.** When you save a policy with a role's name, AWS remembers the role's internal ID. If the role is deleted and a new one with the same name is created, the policy doesn't match any more. Open the policy, enter the role again and save.

**Someone expects an SCP to give access.** It says `Allow s3:*`, and still nobody can read anything. It only sets the limit. The role's own policy is missing.

### The error message tells you where to look

Take the time to read the end of an `AccessDenied` message. It often names the kind of policy that stopped you:

| Words in the message | Where the solution is |
|---|---|
| "no identity-based policy allows" | Your role is missing a permission |
| "no resource-based policy allows" | The other side hasn't agreed |
| "explicit deny in a resource-based policy" | The bucket forbids it, for example because of an unencrypted connection |
| "explicit deny in a service control policy" | A company-wide rule. You can't change it yourself |
| "no permissions boundary allows" | The role has a maximum that's too small |

If the message doesn't help, search for the failed request in CloudTrail ([sub-topic 33](../topic_08_monitoring_and_security/33_observability_aws.md)). With two accounts, look in both.

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. A permission can be written on the one who acts or on the thing that's used. A policy on a resource names the person in `Principal`.
2. In one account, one Allow is enough. Between two accounts, both sides must allow.
3. An AWS service that starts something of yours needs a resource-based policy, with a condition that names your own resource and account.
4. For an encrypted file, you need permission for the file **and** for the key.
5. SCPs, RCPs, boundaries and session policies never give access. They only limit it.
6. `"Principal": "*"` with `Allow` means the whole world.

**What a real AI Engineer takes away:** when your AI application can't read data from another team, there are four places to check: your role, their bucket policy, the key and the company-wide rules. Go through them in this order, and you'll find the problem.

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

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Foundations and access.

**Previous:** [2: IAM: Users, Roles, Policies and Permissions](02_iam_fundamentals.md) · **Next:** [4: Amazon S3](../topic_02_storage_compute_network/04_amazon_s3.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_01_foundations_and_iam/03_iam_policy_types.md)*
