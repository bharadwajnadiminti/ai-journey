# 9: AWS KMS

**[Topic 2: Storage, compute and network](../README.md#topic-2-storage-compute-and-network)** · **Sub-topic 9 of 42** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [8: AWS Secrets Manager](08_secrets_manager.md) · **Next:** [10: AWS Lambda](../topic_03_serverless_applications/10_lambda.md)

---

## PART A: Topic Overview

### What encryption is, and why a key is the problem

**Encryption** turns readable text into something unreadable. "Salary: 12 lakh" becomes a meaningless sequence of characters. Only someone with the right **key** can turn it back. A key is simply a long, random number.

If someone steals the encrypted file but not the key, they've stolen nothing useful. So the security of your data now depends completely on the key. And this leads to the actual question: **where do you keep the key?** If it's next to the data, encryption doesn't help. If you lose it, your data is gone for ever.

**AWS Key Management Service**, or **KMS**, answers this question. It stores keys in special, protected hardware. The special thing about it is that you never get the key itself. You can only ask KMS to use it for you: "Please decrypt this." KMS checks whether you're allowed to, does it and writes it down.

### Where you've already met it

You've used KMS without noticing. S3 can encrypt your documents with it ([sub-topic 4](04_amazon_s3.md)). Secrets Manager protects your passwords with it ([sub-topic 8](08_secrets_manager.md)). Disks, databases, DynamoDB tables, SQS queues and logs can do the same. In most cases, it's a setting when you create something, and the service does the rest.

So why a whole topic? For two reasons.

**First, it causes some of the most confusing errors in AWS.** Your role may read the file in S3. You check the policy three times, and it's right. And still you get `AccessDenied`. The file is encrypted, and your role may not use the key. If you know this, you find the cause in a minute. If you don't, it can take a day.

**Second, business customers ask about it.** Your company wants to sell an AI assistant to a bank. The security questionnaire asks: "Is the data encrypted with a key that's under your control? Who can use it? Can access be withdrawn immediately? What happens to our data at the end of the contract?" You can answer all these questions with KMS.

### Which data in an AI system is affected

More than most people think. The original documents are obvious. But the **chunks** in the vector database contain the same text. The **chat history** contains what employees asked, often with names and numbers. **Logs** can contain complete prompts. **Test questions** often come from real conversations. A **model that you trained** with internal data may have learned something from it.

Whoever encrypts only the PDF files, but not the rest, has locked the front door and left the windows open.

### What it's good for, and what not

Encryption at rest protects if someone gets hold of the stored data without permission. And your own key gives you control: a list of who may use it, a record of each use, and a switch that makes everything unreadable at once.

It does **not** protect you if your application itself is attacked. Your application is allowed to decrypt, because it has to work. An attacker who controls it can therefore also read. That's why small permissions ([2: IAM](../topic_01_foundations_and_iam/02_iam_fundamentals.md)) remain just as important.

You don't need KMS to store passwords. That's what Secrets Manager is for, and it uses KMS in the background.

---

## PART B: Important Concepts, Explained One at a Time

### 1. Three kinds of keys, depending on who's in charge

**Keys that belong to AWS.** AWS uses them in the background, for example for the standard encryption in S3. You don't see them, you can't change anything, and they cost nothing. Your data is encrypted, and for many projects that's enough.

**Keys that AWS manages in your account.** They have names such as `aws/s3` or `aws/secretsmanager`. You can see them and find their use in the records, but you can't change who may use them. Because of this, you also can't give another account access.

**Keys that you manage yourself.** They're called **customer managed keys**. You create them, decide who may use them, and can switch them off. They cost a small amount per month and per use.

When do you need your own? When a customer or a rule requires it, when another account should have access, when you want to separate customers from each other, or when you must be able to stop access immediately. For a learning project, the standard is completely sufficient.

### 2. Envelope encryption: why there are two keys

KMS itself can encrypt only very small things: at most 4 KB. A PDF has several megabytes. And it would be slow to send each large file to KMS and back.

The solution uses a second key. It's one of the most popular interview questions about KMS, so let's go through it slowly with an example. You want to store a contract of 5 MB in encrypted form:

1. Your program asks KMS: "Please give me a new key for one file." This is called a **data key**.
2. KMS returns it in **two forms**: once readable, and once encrypted with your main key.
3. Your program encrypts the contract with the readable data key. This happens on your own server, so it's fast.
4. Your program **forgets the readable data key**. It removes it from memory.
5. It stores the encrypted contract, and next to it the **encrypted data key**.

Later, someone wants to read the contract:

1. The program takes the encrypted data key and sends it to KMS: "Please decrypt this."
2. KMS checks the permission and returns the readable data key.
3. The program uses it to decrypt the contract.

The data key lies next to the file, but nobody can use it without KMS. The large file never travels to KMS, only the tiny key. And whoever may not use the main key can't read any file. This method is called **envelope encryption**.

When you use S3, Aurora or DynamoDB with KMS, the service does all this by itself. You need to write it only if your own application should encrypt single fields.

### 3. The key policy: the only place that counts

Each key has a **key policy** that says who may do what with it. You already know such policies from buckets. But for keys, there's a stricter rule: **if the key policy doesn't allow it, nobody may do it.** An administrator with full rights in IAM can't do it either.

In practice, the key policy almost always contains this statement:

```json
{
  "Sid": "Enable IAM User Permissions",
  "Effect": "Allow",
  "Principal": {"AWS": "arn:aws:iam::123456789012:root"},
  "Action": "kms:*",
  "Resource": "*"
}
```

It looks as if the root user could do everything. But `root` here means the **whole account**. The sentence says: "Trust the IAM policies of this account." After that, you can give permissions with IAM as usual.

If you delete this statement and make a mistake with the rest, it can happen that nobody can manage the key any more. Then only AWS Support can help. AWS even warns you about it when saving.

### 4. Two different groups: those who manage and those who use

A good key policy separates two tasks:

**Those who manage the key** may switch it on and off, change its policy and plan its deletion. They may **not** decrypt.

**Those who use the key** may encrypt and decrypt. They may not change anything about the key.

So the administrator can't read the salaries, and the application can't delete the key. Banks require this separation. For your own applications, the important permissions are `kms:Decrypt` for reading and `kms:GenerateDataKey` for writing. A program that only reads documents doesn't need the second one.

### 5. Allowing it only through a certain service

Your role should be able to read encrypted files in S3. For this, it needs `kms:Decrypt`. But then it could also decrypt other things directly with this key.

With a condition, you can limit this: "You may use the key, but only if the request comes through S3." The condition is called `kms:ViaService`, with a value such as `s3.ap-south-1.amazonaws.com`. This is a small addition with a large effect, and you'll see it in many professional policies.

### 6. Encryption context: a label that must be right

When encrypting, you can add a piece of information, for example `{"tenant_id": "acme"}`. It isn't secret, and it isn't hidden. But it's connected firmly to the encrypted data. When decrypting, you must provide **exactly the same** information. Otherwise, KMS refuses.

What is it good for? Suppose your application has a bug. It serves the customer "globex", but by mistake it loads an entry of "acme". It tries to decrypt it with `tenant_id: globex`, as this is the customer from the login. This fails. The bug leads to an error message and not to a data leak.

The context also appears in the CloudTrail records. So you can prove to a customer when their data was decrypted. For the same reason, **don't write anything confidential in it**.

### 7. Rotation: a new key without encrypting everything again

As with passwords, you should also change keys from time to time. The idea sounds frightening: do you then have to decrypt and encrypt again millions of files?

No. When you turn on **automatic rotation**, KMS creates new key material, by default once a year. New data is encrypted with the new material. The old one is kept, and KMS knows which one belongs to which data. The name and address of the key remain the same. Your application doesn't notice anything.

With your own keys, this is off at first. You have to turn it on, and it's only one click.

```text
key "documents"                     the name and the address stay the same
  material 2026   ---> decrypts everything from 2026
  material 2027   ---> encrypts everything new, decrypts everything from 2027
```

**How to read this diagram**

From the outside, it's one key with the name "documents". Your programs only know this name. Inside, there are several versions of the actual key material, one below the other.

1. After the rotation in 2027, everything **new** is encrypted with the material from 2027.
2. The material from 2026 is **kept**. It's needed to read what was encrypted in 2026.
3. When decrypting, KMS finds the right version by itself. It's noted in the encrypted data.

So after a rotation, you don't have to do anything: no file is encrypted again, no address changes, no code changes.

**Remember:** rotation limits how much is encrypted with the same material. It doesn't protect old data any better. If you believe a key has been stolen, rotation alone isn't enough.

### 8. Aliases: a readable name

A key has an ID such as `1234abcd-12ab-34cd-56ef-1234567890ab`. Nobody can remember that. So you give it a name, an **alias**: `alias/rag-docs-prod`. Use it in your code. If you ever switch to a completely different key, you only change what the alias points to.

In IAM policies, however, you usually need the real address of the key and not the alias.

### 9. Switching off and deleting: the most dangerous button in AWS

You can **switch off** a key. From this moment, nothing that was encrypted with it can be decrypted. You can switch it on again, and everything works as before. It's the fastest way to stop access in an emergency.

You can also **delete** it. Then all data encrypted with it is lost for ever. AWS can't recover it, nobody can. Because the consequences are so serious, there's a waiting time of 7 to 30 days in which you can cancel it. AWS recommends switching a key off first, and waiting to see if something stops working.

Sometimes, this is exactly what you want. If each customer has their own key and a customer leaves, you delete the key. All their documents, vectors and chats become unreadable, even in old backups that you can't easily search. This is called **crypto-shredding**, and it's an elegant answer to the question "How do you delete all our data?"

```mermaid
stateDiagram-v2
    On: On
    Off: Switched off, nothing can be read
    Wait: Waiting time, 7 to 30 days
    Gone: Deleted, the data is lost for ever
    On --> Off: switch off
    Off --> On: switch on again
    Off --> Wait: delete
    Wait --> Off: cancel
    Wait --> Gone: time is over
```

**How to read this diagram**

Each box is a state of the key, and each arrow is something you can do.

1. **On:** normal operation.
2. **Off:** nothing that was encrypted with this key can be read any more. But one arrow leads back. You can switch it on again at any time, and everything works as before.
3. **Waiting time:** you've asked for the key to be deleted. For 7 to 30 days, nothing happens except waiting. During this time, you can still cancel.
4. **Deleted:** no arrow leads away from here. All the data encrypted with it are lost for ever.

**How to do it safely:** switch the key off first and wait for a few weeks. If a program still needs it, you'll see errors, and you can switch it on again within a second. Only delete it when nobody has complained.

### 10. Keys belong to a Region

A key in Mumbai doesn't exist in Hyderabad. If you copy encrypted data to a second Region ([sub-topic 1](../topic_01_foundations_and_iam/01_global_infrastructure.md)), it needs a key there as well. When S3 copies files between Regions, it can encrypt them there with another key.

If your own application encrypts data in one Region and must decrypt it in another, there are **multi-Region keys**. They're related keys with the same content in several Regions. Use them only if you really need this.

### 11. Limits and costs, and how to reduce them

You pay a small amount per month for each of your own keys and a tiny amount per 10,000 uses. There's also a limit on how many requests per second are possible.

Both become noticeable when you process many files. If you read a million documents for your RAG system, and each one leads to a request to KMS, you may see `ThrottlingException`. The most important remedy is **S3 Bucket Keys**: S3 gets one key for a short time and uses it for many files. According to AWS, this can reduce the requests by up to 99 percent. It's a single setting on the bucket.

### 12. Other keys than for encryption

You'll also see **asymmetric** keys. These consist of two parts, one public and one private. They're used mostly for **signing**: you prove that a message comes from you and wasn't changed. This is useful for login tokens, for example.

And there's **CloudHSM**, a hardware device only for you, for companies with special regulations. As an AI Engineer, you need only know that it exists.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: Envelope encryption

```mermaid
sequenceDiagram
    participant App as Your program (or S3)
    participant KMS as KMS (the main key stays here)
    Note over App,KMS: Writing
    App->>KMS: Give me a data key
    KMS-->>App: Data key, readable and encrypted
    App->>App: Encrypt the file with the readable one
    App->>App: Forget the readable one, store file and encrypted key
    Note over App,KMS: Reading
    App->>KMS: Decrypt this data key
    KMS->>KMS: Is this allowed?
    KMS-->>App: Readable data key
    App->>App: Decrypt the file
```

**How to read this diagram**

Time runs from top to bottom, and there are two parts: writing and reading. On the right is KMS, which never gives away its main key.

**Writing a file:**

1. Your program asks KMS for a data key.
2. KMS returns the same small key twice: once readable, once encrypted with the main key.
3. Your program encrypts the file with the readable one. This happens on your side and is fast, even with 5 GB.
4. It throws the readable key away. It stores the file together with the **encrypted** key.

**Reading it again:**

5. Your program sends the small encrypted key to KMS. KMS checks whether you're permitted to, and returns it readable.
6. With this, your program decrypts the file.

Look at the arrows to KMS: the file itself never appears on them. Only the small key travels. And since KMS is asked with each reading, you can stop access at any time, and each use is recorded.

Official explanation and AWS diagram: [Envelope encryption (AWS KMS concepts)](https://docs.aws.amazon.com/kms/latest/developerguide/kms-cryptography.html#enveloping)

### Diagram 2: Why reading a file from S3 needs two permissions

```mermaid
flowchart LR
    R["Your role"] -->|"1. s3:GetObject"| S3["S3"]
    S3 -->|"2. kms:Decrypt<br/>in the name of your role"| KMS["KMS key"]
    KMS -->|"allowed"| OK["You get the file"]
    KMS -->|"not allowed"| NO["AccessDenied,<br/>although S3 is right"]
```

**How to read this diagram**

You want to read one file, but the picture shows two questions.

1. Your role asks S3: `s3:GetObject`. This is the first permission.
2. The file is encrypted. So S3 asks KMS to decrypt the key for the file, and it does so **in the name of your role**. This is the second permission, `kms:Decrypt`.
3. If KMS says yes, you get the file.
4. If KMS says no, you get `AccessDenied`, although your permission for S3 is completely right.

This is one of the most confusing errors in AWS. You're reading from S3, so you check the S3 policy again and again, and it's correct.

**Remember:** if a file is encrypted with your own key and you see `AccessDenied`, look for the letters `kms` in the error message. It isn't enough that S3 may use the key. You must be allowed to.

Official reference: [Using SSE-KMS with S3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html) and [S3 Bucket Keys](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-key.html)

### Diagram 3: Who decides on the use of a key?

```mermaid
flowchart TB
    Q{"What does the key policy say?"}
    Q -->|"this role may use the key"| OK["Allowed<br/>(in the same account)"]
    Q -->|"trust the IAM policies<br/>of this account"| I{"Does the role's<br/>IAM policy allow it?"}
    Q -->|"nothing about it"| NO["AccessDenied"]
    I -->|"yes"| OK
    I -->|"no"| NO
```

**How to read this diagram**

Begin at the top with the key policy. It decides which of the three ways is taken.

1. **Left: "this role may use the key."** The role is named directly. Finished, it's allowed (in the same account).
2. **Middle: "trust the IAM policies of this account."** The key policy passes the decision on. Now the second question counts: does the role's own IAM policy allow it? Yes means allowed, no means `AccessDenied`.
3. **Right: nothing about it.** Then it's over. Whatever is in the role's IAM policy isn't considered at all.

The third way is what makes KMS different from most services. With S3 in your own account, an Allow on the role is enough. With KMS, the key policy has to agree first.

**Remember:** always start with the key policy. The middle way is the standard when you create a key in the console.

Official reference: [Key policies in AWS KMS](https://docs.aws.amazon.com/kms/latest/developerguide/key-policies.html)

---

## PART D: AI Engineering Use Case

### The business problem

A company sells an AI assistant for HR questions to other companies. Each customer uploads documents with contracts, salaries and rules. Large customers have three demands:

1. "Our data must be encrypted with a key that's used only for us."
2. "We want to be able to see when it was accessed."
3. "If we cancel, you must prove that everything has been destroyed."

### The design

```mermaid
flowchart TB
    API["Application<br/>knows the customer from the login"] --> S3["Documents in S3"]
    API --> V["Vector store"]
    API --> D["Chat history"]
    S3 --> KA["Key for customer Acme"]
    V --> KA
    D --> KA
    KA --> CT["CloudTrail<br/>records each use"]
```

**How to read this diagram**

Read it from top to bottom. The picture shows the key for **one** customer, Acme. Each further customer has their own.

1. The application knows from the login which customer is asking. It never takes this from the text of the question.
2. It reads documents, vectors and chat history. These are three different storage places.
3. All three are encrypted with the **same** key, the one for Acme.
4. KMS records each use in CloudTrail. So you can show the customer who used their data and when.

Why one key per customer? If Acme leaves, you delete one key, and their documents, vectors and chats are unreadable at once, in backups too. And if there's a mistake in the code and the wrong customer's file is requested, the key is another barrier.

### Building it, decision by decision

**First: does every customer need their own key?** The company has 20 large and 3,000 small customers. A key for each large customer costs little and fulfils the demands. For the small ones, 3,000 keys would be a lot to manage. They share one, but each entry is encrypted with the encryption context `tenant_id`. So there are two levels, and this is also stated openly in the contract.

**Second: what has to be encrypted with it?** The team goes through the path of a document and makes a list: the PDF, the chunks, the vector store, the chat history and the logs. The logs are nearly forgotten. They contain questions such as "Why is my salary lower than ...?" The team decides to record no complete prompts at all, as you don't have to protect what you don't store.

A technical point matters for the vector store: some services encrypt an entire collection or database with **one** key. Whoever wants a separate key for each customer therefore needs a separate collection for each large customer. This decision is made at the beginning, because it's very hard to change later.

**Third: who may do what?** The application may encrypt and decrypt. A small group in the security team manages the keys but can't decrypt. Nobody else has rights. A company-wide rule additionally forbids everyone except this group from deleting keys.

**Fourth: how is it proven?** CloudTrail records each use of the key. For the customer, a report is created from it each month.

### A customer cancels

1. The customer gets an export of their data.
2. The key is **switched off**. From this moment, the application can't read anything belonging to this customer any more.
3. The team waits 30 days. If the customer changes their mind, everything can be restored with one click.
4. The deletion is planned, with a further waiting time.
5. After that, all copies are unreadable, including those in backups. The customer gets the record as proof.

Without separate keys, someone would have to search through every backup by hand and could never be quite sure of having found everything.

### What can go wrong

**A new function can't read anything.** It has S3 rights, but nobody thought of the key. This happens with each new part of the system, and it's the first thing to check.

**When 500,000 documents are loaded, KMS slows down.** The S3 Bucket Key was switched off. After it was switched on, the problem was gone. It applies only to newly written files.

**Someone switches off the wrong key.** A customer can't work any more. An alarm reports within minutes that a key was switched off. It's switched on again, and no data is lost. With an immediate deletion, this would've been a catastrophe.

---

## PART E: Integration with AI Engineering Technologies

### boto3: direct encrypt/decrypt (small data)

```python
import boto3

kms = boto3.Session(profile_name="learn", region_name="ap-south-1").client("kms")
KEY = "alias/rag-lab-key"

ct = kms.encrypt(KeyId=KEY, Plaintext=b"patient-id:12345",
                 EncryptionContext={"tenant_id": "acme"})["CiphertextBlob"]
pt = kms.decrypt(CiphertextBlob=ct, EncryptionContext={"tenant_id": "acme"})["Plaintext"]
print(pt)   # b'patient-id:12345'
```

### Envelope encryption for larger data

```python
import os
import boto3
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

kms = boto3.client("kms", region_name="ap-south-1")

def encrypt_blob(data: bytes, tenant: str) -> dict:
    dk = kms.generate_data_key(KeyId="alias/rag-lab-key", KeySpec="AES_256",
                               EncryptionContext={"tenant_id": tenant})
    nonce = os.urandom(12)
    ciphertext = AESGCM(dk["Plaintext"]).encrypt(nonce, data, None)
    return {"ciphertext": ciphertext, "nonce": nonce, "encrypted_key": dk["CiphertextBlob"]}

def decrypt_blob(item: dict, tenant: str) -> bytes:
    key = kms.decrypt(CiphertextBlob=item["encrypted_key"],
                      EncryptionContext={"tenant_id": tenant})["Plaintext"]
    return AESGCM(key).decrypt(item["nonce"], item["ciphertext"], None)
```

For production, prefer the **AWS Encryption SDK for Python** (`aws-encryption-sdk`), which implements envelope encryption, message formats, key caching and multi-key setups correctly.

### Using a customer managed key with S3 from Python

```python
s3 = boto3.client("s3", region_name="ap-south-1")
s3.put_object(Bucket="acme-rag-docs-123", Key="acme/raw/doc.pdf", Body=b"...",
              ServerSideEncryption="aws:kms", SSEKMSKeyId="alias/rag-lab-key",
              BucketKeyEnabled=True)
```

Usually you set **default bucket encryption** instead so every upload uses the customer managed key automatically.

### FastAPI / LangChain / LangGraph

Mostly transparent: S3 loaders, vector stores and Bedrock retrievers work unchanged as long as the runtime role has `kms:Decrypt` on the relevant keys. Explicit KMS calls appear when you encrypt sensitive fields yourself (for example storing PII-laden conversation turns from a LangGraph checkpointer).

### Bedrock

When creating Knowledge Bases, agents, custom models or batch jobs, you can pass a KMS key ARN. The key policy must allow the Bedrock service role (and sometimes `bedrock.amazonaws.com` with `kms:ViaService`/source conditions) to use it.

### Docker / compute

EBS volumes for GPU instances, ECS Fargate ephemeral storage, and ECR repositories can be encrypted with customer managed keys.

---

## PART F: Practical Implementation

> **Cost:** a customer managed key has a monthly fee (prorated hourly) plus request fees. Schedule deletion after the lab (minimum 7-day waiting period; you're not charged the monthly fee while it's pending deletion).

### 1. Prerequisites

SSO profile, boto3, `cryptography` package for the envelope example.

### 2. Console

1. KMS > **Customer managed keys** > **Create key**. Choose Symmetric, Encrypt and decrypt, single-Region.
2. Alias `rag-lab-key`, description, tag `project=rag-lab`.
3. Key administrators: your SSO admin role. Key users: your SSO admin role (lab only; production separates them).
4. Review the generated **key policy** JSON: find the "Enable IAM User Permissions", admin and user statements. Then choose **Finish**.
5. Open the key > **Key rotation** tab, and enable automatic rotation (note the configurable period).

### 3. CLI

```powershell
$KEY = aws kms create-key --description "rag lab key" --query KeyMetadata.KeyId --output text --profile learn --region ap-south-1
aws kms create-alias --alias-name alias/rag-lab-key --target-key-id $KEY --profile learn --region ap-south-1
aws kms enable-key-rotation --key-id $KEY --profile learn --region ap-south-1

aws kms encrypt --key-id alias/rag-lab-key --plaintext fileb://secret.txt `
  --encryption-context tenant_id=acme --query CiphertextBlob --output text --profile learn --region ap-south-1 > ct.b64

aws kms describe-key --key-id alias/rag-lab-key --profile learn --region ap-south-1
aws kms get-key-policy --key-id $KEY --policy-name default --profile learn --region ap-south-1
aws kms list-grants --key-id $KEY --profile learn --region ap-south-1
```

| Command | Meaning |
|---|---|
| `create-key` | New symmetric customer managed key with default key policy |
| `create-alias` | Friendly name |
| `enable-key-rotation` | Automatic yearly rotation (period configurable) |
| `encrypt --plaintext fileb://` | Encrypt up to 4 KB (binary file input) |
| `get-key-policy` | View the mandatory key policy |
| `list-grants` | See delegated permissions (for example from services) |

### 4. Python

Use the [Part E](#part-e-integration-with-ai-engineering-technologies) snippets: direct encrypt/decrypt with context, then envelope encryption of a 1 MB file.

### 5. Project structure

```
kms-lab/
├── kms_direct.py
├── kms_envelope.py
└── requirements.txt    # boto3, cryptography
```

### 6. IAM permissions

For using the key: `kms:Encrypt`, `kms:Decrypt`, `kms:GenerateDataKey`, `kms:DescribeKey` (and the key policy must allow IAM or name you). For managing: `kms:CreateKey`, `kms:CreateAlias`, `kms:EnableKeyRotation`, `kms:PutKeyPolicy`, `kms:ScheduleKeyDeletion`, `kms:TagResource`.

### 7. Network setup

Private subnets: interface endpoint `com.amazonaws.ap-south-1.kms` (or NAT). AWS services using KMS on your behalf handle their own connectivity.

### 8. Security best practices

1. customer managed keys for sensitive production data; one key per data domain or tenant tier.
2. Separate key administrators from key users.
3. Use `kms:ViaService` and encryption context conditions.
4. Enable rotation.
5. Alarm on `DisableKey`, `ScheduleKeyDeletion`, `PutKeyPolicy` and on use of keys pending deletion.
6. Never use the root principal for daily key administration.
7. Prefer AWS Encryption SDK for client-side encryption.

### 9. Common errors

| Error | Cause | Fix |
|---|---|---|
| `AccessDeniedException` (KMS) | Key policy doesn't allow, IAM missing, or condition mismatch | Check key policy, IAM, `ViaService`, context |
| `InvalidCiphertextException` | Wrong encryption context, wrong key, or corrupted ciphertext | Pass identical context |
| `KMSInvalidStateException` / `DisabledException` | Key disabled or pending deletion | Re-enable / cancel deletion |
| `ThrottlingException` | Request rate above quota | Bucket Keys, data key caching, backoff, quota increase |
| S3 `AccessDenied` on encrypted objects | Missing `kms:Decrypt` | Add permission on key |
| `ValidationException ... 4096 bytes` | Plaintext too large for `Encrypt` | Use `GenerateDataKey` (envelope) |

### 10. Debugging

- CloudTrail: KMS events (`Decrypt`, `GenerateDataKey`) with `errorCode` and the encryption context.
- `get-key-policy` and IAM policy simulator (with KMS actions).
- Check which key a resource uses (`head-object` for S3 shows `SSEKMSKeyId`).

### 11. Cost considerations

Monthly fee per customer managed key, per-request fees, more keys = more cost. Use Bucket Keys for S3, cache data keys, and don't create keys per object or per user when per-tenant suffices.

### 12. Cleanup

```powershell
aws kms delete-alias --alias-name alias/rag-lab-key --profile learn --region ap-south-1
aws kms schedule-key-deletion --key-id $KEY --pending-window-in-days 7 --profile learn --region ap-south-1
```

Make sure nothing still uses the key before scheduling deletion.

### Development vs production

| Development | Production |
|---|---|
| Default AWS managed keys | customer managed keys with documented key policies |
| One person administers and uses | Separation of duties |
| Rotation off | Rotation on, alarms on key state changes |

---

## PART G: Interview Preparation

**Question 1: What is envelope encryption and why does AWS use it?**

**Answer:**
Envelope encryption means encrypting data with a data key, and encrypting that data key with a KMS key. The application calls `GenerateDataKey`, gets a plaintext data key and an encrypted copy, encrypts the data locally with the plaintext key, discards it, and stores the ciphertext alongside the encrypted data key. To decrypt, it sends the encrypted data key to KMS, which returns the plaintext key only if the caller is authorised. AWS uses it because KMS's direct `Encrypt` only handles 4 KB, local encryption is much faster for large data, only small keys cross the network, and access still depends on KMS permissions and is logged.

**Why:**
Fundamental to how S3, EBS, RDS and client-side encryption work.

**Real-world example:**
Encrypting large PII-laden conversation transcripts before storing them in S3 for an AI support system.

**Possible follow-up question:**
What does S3 Bucket Key change?

**Follow-up answer:**
Instead of calling KMS for a data key per object, S3 creates a bucket-level key from KMS for a period and derives per-object data keys from it, cutting KMS requests (and cost/throttling) by up to 99% while keeping SSE-KMS semantics. CloudTrail then shows fewer KMS events, at the bucket level.

---

**Question 2: AWS managed key vs customer managed key: when do you need a customer managed key?**

**Answer:**
AWS managed keys (like `aws/s3`) are created and controlled by AWS in your account; you can't edit their key policy, use them cross-account, or control rotation and deletion. Customer managed keys give full control: custom key policies and grants, cross-account access, enabling/disabling to revoke access, custom rotation, deletion for crypto-shredding, tags, and clear audit separation. I'd use a customer managed key for regulated or sensitive data, multi-account architectures, per-tenant isolation, or whenever a security review requires customer control over keys.

**Why:**
Common requirement in enterprise AI deals.

**Real-world example:**
A bank requiring its RAG corpus and vector store to be encrypted with keys whose policy only the bank's security team can change.

**Possible follow-up question:**
How would you share an encrypted S3 object with another account?

**Follow-up answer:**
It must be encrypted with a customer managed key (AWS managed keys can't be shared). The key policy allows the other account's role to `kms:Decrypt`, that role's identity policy allows it too, and the bucket policy allows `s3:GetObject`. Both accounts must allow both S3 and KMS actions.

---

**Question 3: How would you use KMS for tenant isolation in a multi-tenant AI app?**

**Answer:**
Depending on tenant size: for enterprise tenants, a dedicated customer managed key per tenant used for their S3 prefix or bucket, vector collection and other stores, enabling per-tenant audit, revocation and crypto-shredding. For many small tenants, a shared customer managed key with encryption context `tenant_id` on every client-side encryption, and key policy conditions requiring the context to match the caller's tenant tag (ABAC). Encryption context appears in CloudTrail, giving per-tenant audit. Combined with tenant-scoped IAM and metadata filters in retrieval, this provides defence in depth.

**Why:**
Shows practical multi-tenancy security design.

**Real-world example:**
An HR SaaS disabling an offboarded customer's key, making all their documents and embeddings unreadable instantly.

**Possible follow-up question:**
What's the downside of one key per tenant?

**Follow-up answer:**
Cost (monthly fee per key), operational overhead (policies, rotation, monitoring for thousands of keys) and KMS quotas per Region. That's why shared keys with encryption context are common for small tenants and dedicated keys for enterprise tiers.

---

**Question 4: After enabling SSE-KMS on a bucket, a Bedrock Knowledge Base sync fails. Why?**

**Answer:**
The Knowledge Base service role can read S3 but isn't allowed to use the new key. Fix: add `kms:Decrypt` on the key ARN to the KB role's identity policy, and ensure the key policy allows that role (directly, or by enabling IAM in the account), possibly constrained with `kms:ViaService` for S3. If the key or bucket is in another account, both the key policy and the role's policy must allow it. Also check whether the KB's own vector store or data uses a customer managed key requiring permissions.

**Why:**
A realistic production gotcha connecting S3, KMS and Bedrock.

**Real-world example:**
A security team turned on customer managed key encryption for the document lake and all downstream ingestion broke until roles were added to the key policy.

**Possible follow-up question:**
How do you find which principals use a key before changing it?

**Follow-up answer:**
Query CloudTrail (or CloudTrail Lake/Athena) for KMS events on that key ARN over a representative period, grouped by principal and service, and check grants with `list-grants`.

---

## PART H: Production Notes and Troubleshooting

### What to do in real projects

- Decide at the beginning which data uses which key, and write it down.
- Use one key per area and environment, for example `alias/rag-docs-prod`. Don't use one key for everything, but don't create one for every file either.
- Turn on automatic rotation.
- Turn on the S3 Bucket Key for every bucket that uses KMS.
- Separate those who manage a key from those who use it.
- Set an alarm for three actions: switching off a key, planning a deletion, and changing a key policy. All three happen rarely, so you want to know each time.

### "I may read the file, and still I can't"

This is **the** KMS error. Follow this order:

1. Look at the encryption settings of the file in S3. Does it say `SSE-KMS`? Which key?
2. Does the role have `kms:Decrypt` for this key? For writing, does it also have `kms:GenerateDataKey`?
3. Does the key policy trust the IAM of the account, or does it name the role?
4. Is the key in another account? Then both sides must allow it, and it must be your own key, not `aws/s3`.
5. Is the key switched on?

Know one more trap: if you change the encryption of a bucket, it applies only to **new** files. The old ones keep their old key. So it can happen that a role can read the files from today but not those from last week.

### Other situations

| What you notice | The most likely reason |
|---|---|
| `InvalidCiphertextException` | The encryption context is different from the one used for encrypting |
| `ThrottlingException` from KMS | Too many requests. Bucket Key, caching, slower processing |
| `DisabledException` or `KMSInvalidStateException` | The key is switched off or waiting to be deleted |
| `ValidationException` when encrypting | More than 4 KB sent directly to KMS. Use a data key |
| An SQS queue no longer receives messages from S3 | The queue is encrypted, and S3 may not use the key |

### Encrypting fields yourself

Sometimes, you want to encrypt a single field, for example an identity number, before you store it in DynamoDB. Don't build the procedure yourself. Encryption that's almost right is wrong. Use the **AWS Encryption SDK**. It does envelope encryption, checks whether something was changed and can reuse data keys for a short time.

And think about searching first. An encrypted field can't be searched. An encrypted text can't be compared by meaning either, so the vector search needs the readable text at the moment the embedding is created.

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. KMS stores keys and uses them for you. You never get the main key itself.
2. In envelope encryption, a data key encrypts the file, and the main key encrypts the data key. That's fast, and still nobody can read without KMS.
3. The key policy is the first thing that counts. Usually, it says that the IAM policies of the account are trusted.
4. To read an encrypted file from S3, you need permission for the file and for the key.
5. An encryption context such as the customer's ID prevents a bug from decrypting another customer's data.
6. A key that's switched off can be switched on again. A deleted key takes all its data with it.
7. With one key per customer, you can delete all of a customer's data, including the backups, by deleting the key.

**What a real AI Engineer takes away:** if you get `AccessDenied` and all policies look right, look at the encryption. And when you design a system for several customers, decide about the keys on the first day, because the vector store and the storage structure depend on it.

---

### References

- [What is AWS KMS?](https://docs.aws.amazon.com/kms/latest/developerguide/overview.html)
- [AWS KMS concepts](https://docs.aws.amazon.com/kms/latest/developerguide/concepts.html)
- [Key policies](https://docs.aws.amazon.com/kms/latest/developerguide/key-policies.html)
- [Rotating keys](https://docs.aws.amazon.com/kms/latest/developerguide/rotate-keys.html)
- [Encryption context](https://docs.aws.amazon.com/kms/latest/developerguide/encrypt_context.html)
- [S3 Bucket Keys](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-key.html)
- [AWS Encryption SDK](https://docs.aws.amazon.com/encryption-sdk/latest/developer-guide/introduction.html)
- [Data encryption in Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/data-encryption.html)

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Storage, compute and network.

**Previous:** [8: AWS Secrets Manager](08_secrets_manager.md) · **Next:** [10: AWS Lambda](../topic_03_serverless_applications/10_lambda.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_02_storage_compute_network/09_aws_kms.md)*
