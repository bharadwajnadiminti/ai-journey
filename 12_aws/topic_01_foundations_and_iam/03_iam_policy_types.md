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

### Python and boto3: put a policy on a bucket and read it again

A resource-based policy is attached to the thing itself, so you use the client of that service. For a bucket, it's the S3 client. This program puts the rule from [Part B](#3-the-dangerous-star) on a bucket, "nobody may use it without an encrypted connection":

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

AWS wants the policy as text, and that's why there's `json.dumps` on the way in and `json.loads` on the way out. Under `Resource`, there are two addresses: the bucket itself and the files in it. If one of them were missing, half of the actions would still be possible without encryption.

There's one thing to be careful about. **A bucket has exactly one policy, and `put_bucket_policy` replaces it completely.** If there was already a rule for another team in it, that rule is gone now. So in a real program, you first read the existing policy, add your statement to the list, and then write the whole list back.

### Python and boto3: S3 may start your Lambda function

You want every uploaded document to start your function `rag-ingest`. The function has a role that says what the function may do. But here, it's the other way round: S3 wants to do something with **your function**. So the function needs a policy of its own that lets S3 in:

```python
import boto3

lambda_client = boto3.client("lambda", region_name="ap-south-1")
lambda_client.add_permission(
    FunctionName="rag-ingest",
    StatementId="AllowS3Invoke",
    Action="lambda:InvokeFunction",
    Principal="s3.amazonaws.com",
    SourceArn="arn:aws:s3:::acme-rag-docs-123",   # only this bucket
    SourceAccount="123456789012",                 # only from my account
)
```

With `add_permission`, you don't write any JSON. boto3 adds one more statement to the policy of the function. The last two lines protect you against the confused deputy from [Part B](#7-when-aws-services-act-for-you). Without them, the rule would only say "S3 may start this function", and S3 works for all customers of AWS. If you connect the bucket and the function by clicking in the console, AWS creates this permission for you. If you do it in code, it's easy to forget, and then nothing happens after an upload, without any error message.

### FastAPI, LangChain and LangGraph: your code doesn't notice the difference

Whether access comes from a policy on your role, from a policy on the bucket or from both, the line in your code is the same. `s3.get_object(...)` or the retriever for Knowledge Bases from LangChain (`AmazonKnowledgeBasesRetriever`) simply runs with the role of your application, and AWS decides whether it's allowed.

What changes is the place where you search when something fails. If both sides belong to your account, look at the role first. If the bucket belongs to another account, you have to look at both sides, and one of them you may not even be able to see. In this case, send the other team the exact error message, the ARN of your role and the time of the attempt. With this, they can find it in their CloudTrail.

### Bedrock: two typical places

**A Knowledge Base has a role of its own.** When it reads your documents, Bedrock is working on your behalf. So it needs a role whose trust policy names `bedrock.amazonaws.com`. The permissions of this role must cover three things: reading the bucket, calling the embedding model, and writing into the vector store. If one of them is missing, the synchronisation fails, and the message tells you at which of the three steps.

**The Lambda function behind an agent has a policy of its own.** When a Bedrock agent uses a tool, Bedrock starts your Lambda function. It's the same situation as with S3 above: the function needs a resource-based policy that allows `bedrock.amazonaws.com`, with `aws:SourceArn` set to the ARN of exactly this agent.

### Docker and ECR: an image from another account

In many companies, the pipeline builds the images in one account, and production runs in another. When ECS in the production account wants to start a container, it has to fetch the image across the border between two accounts. As always in this case, both sides must agree:

- In the build account, the ECR repository has a policy that allows the role from the production account to use `ecr:BatchGetImage` and `ecr:GetDownloadUrlForLayer`.
- In the production account, the role needs the same permissions in its own policy. It's the **task execution role**, the role with which ECS prepares the container, and not the role of your application.

---

## PART F: Practical Implementation

> **Cost:** practically nothing. An empty bucket is free, and the few requests of this lab cost far less than a cent. Delete the bucket at the end anyway.

You'll put a policy on a bucket, look at it, and then ask AWS how it would decide with and without an encrypted connection.

### Step 1: What you need

You need the profile `learn` from [0: Set up your AWS account](00_set_up_aws.md), and Python with boto3. Then you need your account number, because it's part of the name of the bucket:

```shell
aws sts get-caller-identity --query Account --output text --profile learn
```

Write this number wherever you see `YOUR_ACCOUNT_ID` in this lab.

### Step 2: Create a bucket and its policy in the console

1. Open **S3** and choose **Create bucket**. Look at the Region at the top right: it should be Mumbai.
2. As the name, enter `policy-lab`, and choose that the name should belong to your account (**account regional namespace**). AWS then adds an ending with your account number and the Region, for example `policy-lab-111122223333-ap-south-1-an`. No other customer can ever have a bucket with this ending.
3. Leave **Block all public access** switched on. This is a second lock: even if you write a policy that opens the bucket to everybody, AWS refuses it. Create the bucket.
4. Open the bucket, then the tab **Permissions**, look for **Bucket policy**, and choose **Edit**.
5. Paste the policy from Step 3, with your own account number, and save it.
6. Look around on this page. There's a link to the **Policy generator**, which puts a policy together from questions and answers. And there are the results of **IAM Access Analyzer**, which warns you when somebody from outside can reach the bucket.

### Step 3: The same with commands

Skip this step if you've already created the bucket in the console, or use it to see how the same thing works without clicking.

```shell
aws s3 mb s3://policy-lab-YOUR_ACCOUNT_ID-ap-south-1-an --profile learn
```

`mb` stands for "make bucket". Because the name ends with your account number, the Region and `-an`, the command creates it in the part that's reserved for your account. You'll also see an older command in many instructions, `aws s3api create-bucket`. With it, you have to name the Region once more as `--create-bucket-configuration LocationConstraint=ap-south-1`, everywhere except in `us-east-1`. If you forget this, you get the error `IllegalLocationConstraintException`.

Now create a file called `deny-insecure.json`:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyInsecureTransport",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:*",
      "Resource": [
        "arn:aws:s3:::policy-lab-YOUR_ACCOUNT_ID-ap-south-1-an",
        "arn:aws:s3:::policy-lab-YOUR_ACCOUNT_ID-ap-south-1-an/*"
      ],
      "Condition": { "Bool": { "aws:SecureTransport": "false" } }
    }
  ]
}
```

This command puts it on the bucket. If there's already a policy, it's replaced:

```shell
aws s3api put-bucket-policy --bucket policy-lab-YOUR_ACCOUNT_ID-ap-south-1-an --policy file://deny-insecure.json --profile learn
```

Read it back, and ask AWS whether the bucket is public because of it:

```shell
aws s3api get-bucket-policy --bucket policy-lab-YOUR_ACCOUNT_ID-ap-south-1-an --profile learn
aws s3api get-bucket-policy-status --bucket policy-lab-YOUR_ACCOUNT_ID-ap-south-1-an --profile learn
```

The second command answers with `"IsPublic": false`. This may surprise you, because the policy contains `"Principal": "*"`. But it's a Deny. It takes something away from everybody and gives nothing to anybody. Only an Allow with a star would make the bucket public.

### Step 4: Ask AWS how it would decide

In [2: IAM](02_iam_fundamentals.md), you simulated a request with only the policies of a role. Here, the policy of the bucket has to be part of the calculation as well. You hand it over as `ResourcePolicy`. Save this as `simulate.py`:

```python
"""simulate.py: would my user get a file from the bucket, with and without an encrypted connection?"""
import boto3

ACCOUNT_ID = "YOUR_ACCOUNT_ID"
BUCKET = f"policy-lab-{ACCOUNT_ID}-ap-south-1-an"

session = boto3.Session(profile_name="learn")
bucket_policy = session.client("s3").get_bucket_policy(Bucket=BUCKET)["Policy"]
iam = session.client("iam")

for encrypted in ("true", "false"):
    result = iam.simulate_principal_policy(
        PolicySourceArn=f"arn:aws:iam::{ACCOUNT_ID}:user/learn-admin",
        ActionNames=["s3:GetObject"],
        ResourceArns=[f"arn:aws:s3:::{BUCKET}/doc.pdf"],
        ResourcePolicy=bucket_policy,
        ContextEntries=[{
            "ContextKeyName": "aws:SecureTransport",
            "ContextKeyValues": [encrypted],
            "ContextKeyType": "boolean",
        }],
    )
    decision = result["EvaluationResults"][0]["EvalDecision"]
    print(f"encrypted connection: {encrypted:5}  decision: {decision}")
```

`learn-admin` is the daily user from [0: Set up your AWS account](00_set_up_aws.md). If yours has another name, change it. With **`ContextEntries`**, you tell AWS under which circumstances the request takes place, here with or without encryption.

You should see `allowed` for `true` and `explicitDeny` for `false`. Think about what this means: your user is an administrator and may do everything. The bucket still says no, because a Deny always wins, wherever it's written.

One limit is good to know. AWS can only include a resource-based policy in the simulation for an IAM **user**, and not for a role. If you want to know how a bucket policy works together with a role, make a real attempt with a test file, and look at the error message.

### Step 5: How the files are organised

```text
policy-lab/
├── policies/
│   ├── deny-insecure.json
│   └── lambda-allow-s3.json
├── simulate.py
└── requirements.txt     contains one line: boto3[crt]
```

As with all policies, these files belong in Git. A change to who may read the documents of your customers deserves the same check by a second person as a change to the code.

### Step 6: Which permissions does this lab need?

Your daily user has everything. A small policy for this lab would contain `s3:CreateBucket` and `s3:DeleteBucket` for the bucket itself, `s3:PutBucketPolicy`, `s3:GetBucketPolicy`, `s3:GetBucketPolicyStatus` and `s3:DeleteBucketPolicy` for its rules, and `iam:SimulatePrincipalPolicy` for the simulation. You don't need any network settings.

### Step 7: The security rules that matter most

1. **Leave S3 Block Public Access switched on for the whole account.** Then a single careless policy can't open a bucket to the world.
2. **Never write `"Principal": "*"` together with `Allow`,** unless you really mean everybody on the internet. And if you do, limit it with a condition.
3. **If a service is the principal, add `aws:SourceArn` and `aws:SourceAccount`.** Then the rule means your bucket and not any bucket.
4. **Use SCPs and RCPs for rules that apply to the whole company.** A rule that has to be repeated in 300 bucket policies will be missing in one of them.
5. **Switch on IAM Access Analyzer.** It goes through all policies and shows you which things can be reached from outside your account.
6. **Don't list 40 account numbers in a policy.** With the condition `aws:PrincipalOrgID`, you say "everybody from our organisation", and a new account is included automatically.

### Step 8: Errors you'll see and what they mean

| Error message | What it means | What to do |
|---|---|---|
| `MalformedPolicy: Invalid principal in policy` | The policy names a role that doesn't exist, or no longer exists | Create the role first. If it was deleted and created again, save the policy once more. AWS internally remembers a number for each role, and the new one has a different number, although the name is the same |
| `AccessDenied` for `put-bucket-policy`, although you're an administrator | Your policy would make the bucket public, and Block Public Access prevents it | Usually, the policy is wrong. Only change Block Public Access if the content really is meant for everybody |
| `AccessDenied` between two accounts | Only one side allows it | Add the missing side: the policy on the role, or the policy on the resource |
| Listing the files works, but reading fails with a message about KMS | The file is encrypted, and the policy of the key doesn't let you in | Extend the key policy ([9: KMS](../topic_02_storage_compute_network/09_aws_kms.md)) |
| Files arrive in the bucket, but the Lambda function never starts | The function has no policy that lets S3 in | Call `add_permission` as in [Part E](#part-e-integration-with-ai-engineering-technologies) |

### Step 9: How to find the cause

**Read the message to the end.** AWS often names the kind of policy that was responsible: "no identity-based policy allows", "no resource-based policy allows", or "with an explicit deny in" followed by a service control policy, a resource control policy or a permissions boundary. Then you know in which document you have to look, and whether you can change it yourself.

**Look at the policy of the resource.** For a Lambda function, this command shows who may start it. If S3 is missing there, you've found the reason:

```shell
aws lambda get-policy --function-name rag-ingest --profile learn
```

**Simulate the request**, with the policy of the bucket as `ResourcePolicy` as in Step 4.

**Ask Access Analyzer.** It answers the opposite question: not "why can't my role read this?" but "who else can read this?"

### Step 10: Clean-up

```shell
aws s3api delete-bucket-policy --bucket policy-lab-YOUR_ACCOUNT_ID-ap-south-1-an --profile learn
aws s3 rb s3://policy-lab-YOUR_ACCOUNT_ID-ap-south-1-an --force --profile learn
```

`rb` stands for "remove bucket", and `--force` deletes the files in it first. Policies cost nothing, and neither does an empty bucket. But forgotten buckets are exactly the places where nobody looks after the permissions any more.

### Development versus production

| While you're learning or developing | In production |
|---|---|
| One account, and permissions only on the roles | Several accounts, with policies on buckets and keys, and with SCPs and RCPs above them |
| You change policies in the console | Policies are written as code, and the pipeline lets Access Analyzer check them before they go live |

---

## PART G: Interview Preparation

**Question 1: What's the difference between identity-based and resource-based policies? When do you need both?**

**Answer:**
An identity-based policy is attached to a user, a group or a role, and it says what this identity may do. It doesn't need to say who's meant, because it hangs on that identity. A resource-based policy is attached to a thing, for example an S3 bucket, a KMS key, a Lambda function or an SQS queue, and it says who may use this thing. That's why it has a `Principal`. If both sides are in the same account, an Allow on one of them is normally enough. If they're in two different accounts, I need both: the account of the caller allows its role to go out, and the account of the owner allows this role to come in. I also need a resource-based policy when a service of AWS starts something of mine, for example when S3 starts a Lambda function after an upload.

**Why:**
With this difference, you can explain the most common riddle in larger companies: "I have the permission, and I still get AccessDenied."

**Real-world example:**
A RAG application in one account reads documents from the bucket of the data team in another account. The role of the application allows `s3:GetObject` for this bucket, and the policy of the bucket names this role. If you take away one of the two, nothing works.

**Possible follow-up question:**
What's special about the policies of KMS keys?

**Follow-up answer:**
Every key has a key policy, and it has the last word. The usual rule "one Allow in the same account is enough" doesn't apply here. The policies on my roles only count if the key policy says so. Usually, it contains a sentence that allows the whole account, and this means "the IAM policies of this account count too". If this sentence is missing, and the role isn't named either, not even an administrator can use the key. That's a common reason why reading an encrypted file from S3 fails, although the permission for S3 is correct.

---

**Question 2: Explain SCPs, RCPs and permissions boundaries. Does any of them give permissions?**

**Answer:**
No, none of them gives anything. All three only draw a line that the other policies can't cross. An SCP applies to accounts in an AWS organisation, and it limits what the users and roles in these accounts can do. For example, it can forbid everything outside the permitted Regions. An RCP looks at it from the other side and limits who can reach the resources in these accounts. For example, it can say that nobody from outside the organisation gets to our buckets and keys, whatever a single bucket policy says. A permissions boundary is attached to one single user or role. What this role can really do is only what's in its own policy **and** in the boundary. Companies use this so that developers can create roles themselves, without being able to give themselves more power.

**Why:**
With these three, a company makes sure that a rule holds even if a single person makes a mistake.

**Real-world example:**
A company runs a platform for GenAI. An SCP permits Bedrock only in the two Indian Regions, because the data has to stay in the country. An RCP makes sure that nobody outside the company can read the document buckets.

**Possible follow-up question:**
Does an SCP also apply to the management account?

**Follow-up answer:**
No. The management account is the one from which the organisation is controlled, and SCPs have no effect on it. They don't limit service-linked roles either, which AWS services create for themselves. That's one reason why no application should run in the management account. The rules that protect all others don't work there.

---

**Question 3: How do you let S3 start a Lambda function in a secure way?**

**Answer:**
Three things belong together. First, I configure the bucket so that it sends an event to the function after each upload. Second, the function gets a resource-based policy that allows the principal `s3.amazonaws.com` to use `lambda:InvokeFunction`. I limit it with two conditions: `aws:SourceArn` is the ARN of my bucket, and `aws:SourceAccount` is the number of my account. Third, the function needs its own role with the permission to read the uploaded file. If the bucket is encrypted with a key of my own, the role also needs `kms:Decrypt`.

**Why:**
Without the two conditions, the rule says that S3 may start the function, for whichever customer of AWS. This is the confused deputy problem, and the interviewer wants to see whether you think of it yourself.

**Real-world example:**
Somebody uploads a PDF into the folder `incoming/`. S3 starts the function, and it extracts the text, cuts it into chunks, creates embeddings with Amazon Titan and writes them into the vector store.

**Possible follow-up question:**
The ARN of the bucket is already unique. Why do you add `aws:SourceAccount` as well?

**Follow-up answer:**
The ARN of a bucket contains only its name and no account number. If I delete my bucket one day, a normal name becomes free again, and somebody else can create a bucket with the same name. The rule on my function would then fit the bucket of a stranger. With `aws:SourceAccount`, it only fits as long as the bucket belongs to me. Since March 2026, there's a second protection: buckets whose name ends with the account number, the Region and `-an` can only be created by this one account.

---

**Question 4: A role in account B can't read files from a bucket in account A, although the bucket policy names the role. What could be wrong?**

**Answer:**
I'd check these points, beginning with the most common one:

1. **The role itself has no permission.** Between two accounts, both sides must allow it. The bucket policy alone isn't enough. The role in account B also needs `s3:GetObject` for this bucket.
2. **The files are encrypted with a KMS key.** Then the role also needs `kms:Decrypt`, and here too on both sides: in its own policy and in the key policy.
3. **The role was deleted and created again.** The name in the bucket policy is the same, but internally, it still points to the old role. Saving the policy again repairs it.
4. **A rule from above forbids it.** That could be an SCP in account B, or an RCP in account A.
5. **The files belong to somebody else.** In old buckets, a file belongs to the account that uploaded it. If the setting "bucket owner enforced" is missing, the policy of the bucket doesn't apply to these files.
6. **The address in the policy doesn't fit.** Often the `/*` at the end is missing, or the file is in another folder than the one that's allowed.

**Why:**
A good answer goes through the layers in an order: both sides, encryption, identity, company-wide rules, owner. A weak answer is "I'd add more permissions".

**Real-world example:**
A Knowledge Base in one account should read documents from the data lake in another account. The bucket policy was right, but every synchronisation failed. The files were encrypted with a key, and the policy of this key didn't name the role of the Knowledge Base.

**Possible follow-up question:**
How do you quickly find out which of these layers says no?

**Follow-up answer:**
I read the complete error message first, because it often names the kind of policy. Then I look at CloudTrail in both accounts for the time of the attempt. There's an error code there, and a failed `Decrypt` appears as an entry of its own, so I can see at once whether the key is the reason. If it's still not clear, I test the parts one after another: first a file without encryption, then one with it.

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
