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

### boto3: encrypt a small text directly

Everything up to 4 KB can be encrypted directly by KMS. This is enough for a customer number, a token or a short note. Save it as `kms_direct.py`:

```python
"""kms_direct.py: encrypts a short text, and only for one customer"""
import boto3

kms = boto3.Session(profile_name="learn", region_name="ap-south-1").client("kms")
KEY = "alias/rag-lab-key"

encrypted = kms.encrypt(
    KeyId=KEY,
    Plaintext=b"patient-id:12345",
    EncryptionContext={"tenant_id": "acme"},
)["CiphertextBlob"]
print("encrypted:", encrypted[:20], "and so on")

readable = kms.decrypt(
    CiphertextBlob=encrypted,
    EncryptionContext={"tenant_id": "acme"},
)["Plaintext"]
print("readable: ", readable.decode())

try:
    kms.decrypt(CiphertextBlob=encrypted, EncryptionContext={"tenant_id": "globex"})
except kms.exceptions.InvalidCiphertextException:
    print("With the wrong customer, KMS refuses")
```

Look at three things:

- The text is written as `b"..."`. KMS works with bytes and not with letters. For a normal text, write `text.encode()`, and after decrypting `.decode()`.
- When decrypting, you don't have to name the key. KMS sees in the encrypted data which one it was.
- The last part shows the idea from [Part B, section 6](#6-encryption-context-a-label-that-must-be-right) in action. The data are right, the key is right, and the role has the permission. But the label is another one, so KMS refuses.

### Envelope encryption: a larger file

A PDF doesn't fit into 4 KB. So you ask KMS for a data key and encrypt the file yourself. The encryption is done by the package `cryptography`, which you install with `pip install cryptography`. Save this as `kms_envelope.py`:

```python
"""kms_envelope.py: encrypts data of any size with a data key"""
import os

import boto3
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

kms = boto3.Session(profile_name="learn", region_name="ap-south-1").client("kms")


def encrypt(data: bytes, tenant: str) -> dict:
    data_key = kms.generate_data_key(
        KeyId="alias/rag-lab-key", KeySpec="AES_256",
        EncryptionContext={"tenant_id": tenant})
    nonce = os.urandom(12)
    ciphertext = AESGCM(data_key["Plaintext"]).encrypt(nonce, data, None)
    return {"ciphertext": ciphertext, "nonce": nonce, "encrypted_key": data_key["CiphertextBlob"]}


def decrypt(item: dict, tenant: str) -> bytes:
    key = kms.decrypt(
        CiphertextBlob=item["encrypted_key"],
        EncryptionContext={"tenant_id": tenant})["Plaintext"]
    return AESGCM(key).decrypt(item["nonce"], item["ciphertext"], None)


if __name__ == "__main__":
    document = os.urandom(1_000_000)              # stands for a PDF of 1 MB
    item = encrypt(document, "acme")
    print("size of the encrypted file:", len(item["ciphertext"]))
    print("size of the encrypted key: ", len(item["encrypted_key"]))
    print("the same as before:        ", decrypt(item, "acme") == document)
```

These are the steps from Part B, section 2, one by one:

1. `generate_data_key` returns the data key twice: readable in `Plaintext`, and encrypted in `CiphertextBlob`.
2. `AESGCM(...)` encrypts the file with the readable one, on your own computer. KMS never sees the file.
3. The **nonce** is a random number that's used only once. It makes sure that the same file looks different each time it's encrypted. It isn't secret, but you need it again for decrypting.
4. The function returns three things that belong together: the encrypted file, the nonce and the **encrypted** key. The readable key isn't among them. When the function ends, nobody has it any more.

`AESGCM` can do one more thing. If somebody changes even a single byte of the encrypted file, decrypting ends in an error. So you also notice manipulation.

**For production, take the AWS Encryption SDK for Python** (`aws-encryption-sdk`) instead of your own code. It does the same steps, stores the three parts in one fixed format, can reuse data keys for a short time, and has been checked by specialists. The code above is for understanding.

### S3: let the service do the work

In most cases, you don't write any of this yourself. You only tell S3 which key it should use:

```python
import boto3

s3 = boto3.Session(profile_name="learn", region_name="ap-south-1").client("s3")
s3.put_object(
    Bucket="YOUR_BUCKET",
    Key="acme/raw/doc.pdf",
    Body=b"the content of the file",
    ServerSideEncryption="aws:kms",
    SSEKMSKeyId="alias/rag-lab-key",
    BucketKeyEnabled=True,
)
```

S3 then does the envelope encryption by itself. When you read the file with `get_object`, you don't have to say anything about keys. S3 asks KMS, and if your role may use the key, you get the readable file. `BucketKeyEnabled=True` makes sure that S3 doesn't ask KMS for every single file.

It's even better to set the key once as the **default encryption** of the bucket. Then it applies to every upload, and nobody can forget it.

### FastAPI, LangChain and LangGraph: mostly invisible

A loader for files from S3, a vector store and a retriever for Bedrock all work as before, even if the data are encrypted with your own key. Only the role under which your application runs also needs `kms:Decrypt` for this key.

You call KMS yourself only if you want to encrypt single fields. A typical case: LangGraph stores the state of a conversation in a database, and the users of your support assistant write their address and their contract number in it. Then you can encrypt the messages before they're stored. Remember that nobody can search in them afterwards.

### Bedrock: with which key are my documents encrypted there?

Bedrock stores things for you too, for example the settings of an agent, the data of a Knowledge Base in between, or a model that you've trained further. When you create them, you can name the ARN of your own key. Then the role that you gave to the Knowledge Base or to the agent has to be allowed in the key policy. For some functions, the service `bedrock.amazonaws.com` itself also needs access. The documentation of each function tells you which one.

### Containers and servers

The disks of your GPU servers (EBS), the temporary storage of a task on Fargate and the images in ECR can also be encrypted with your own key. You choose it once when you create them, and after that you don't notice it any more.

---

## PART F: Practical Implementation

> **Cost:** a key of your own costs a fixed amount per month, calculated by the hour, and a tiny amount per 10,000 uses. After the lab, plan its deletion. AWS demands a waiting time of at least 7 days, but you don't pay the monthly amount during this time.

You'll create one key by clicking, read its key policy, encrypt a text with a command, and see how KMS refuses if the label is wrong.

### Step 1: What you need

You need the profile `learn` from [0: Set up your AWS account](../topic_01_foundations_and_iam/00_set_up_aws.md), and Python with boto3. For the example with the larger file, you also need the package `cryptography`.

### Step 2: Create a key in the console

1. Open **KMS**, choose **Customer managed keys** on the left, and then **Create key**.
2. As the type, take **Symmetric**, and as the use, **Encrypt and decrypt**. With this, the same key encrypts and decrypts. The other kind, asymmetric, is for signatures. Leave the setting **Single-Region key**.
3. As the alias, enter `rag-lab-key`. Write a short description, and add the tag `project` with the value `rag-lab`.
4. Now the console asks two separate questions, and you know them from Part B, section 4: who may **manage** the key, and who may **use** it? In this lab, choose the user or role with which you're signed in for both, for example `learn-admin`. In production, these would be two different groups.
5. Before you finish, the console shows you the complete **key policy**. Take some time for it. You'll find three parts: the statement "Enable IAM User Permissions" with the word `root`, one for those who manage, and one for those who use. Choose **Finish**.
6. Open the key and go to the tab for **rotation**. Switch on the automatic rotation. There you can also choose after how many days it should happen. The default is one year.

### Step 3: Look at the key with commands

The first command shows you the key, and you'll find its ID in the field `KeyId`. Write it instead of `YOUR_KEY_ID` in the others:

```shell
aws kms describe-key --key-id alias/rag-lab-key --profile learn
aws kms get-key-policy --key-id YOUR_KEY_ID --policy-name default --query Policy --output text --profile learn
aws kms get-key-rotation-status --key-id YOUR_KEY_ID --profile learn
aws kms list-grants --key-id YOUR_KEY_ID --profile learn
```

`describe-key` understands the alias. The other three want the real ID. The second command shows the key policy again, as you saw it in the console. The last one shows the **grants**. These are permissions that a service has received in addition to the key policy. If, for example, a server with an encrypted disk is running, you find an entry of EC2 there. For your new key, the list is empty.

If you wanted to create a key with commands instead of clicking, it would work like this. You don't have to run it now, because every key costs money:

```shell
aws kms create-key --description "second key for the lab" --query KeyMetadata.KeyId --output text --profile learn
aws kms create-alias --alias-name alias/rag-lab-key-2 --target-key-id YOUR_KEY_ID --profile learn
aws kms enable-key-rotation --key-id YOUR_KEY_ID --profile learn
```

A key created in this way gets the simplest key policy. It contains only the statement with `root`, so only the IAM policies of your account decide.

### Step 4: Encrypt a text and read it again

Create a file called `note.txt` with a short sentence in it, for example "The contract with acme ends in June". Then encrypt it:

```shell
aws kms encrypt --key-id alias/rag-lab-key --plaintext fileb://note.txt --encryption-context tenant_id=acme --query CiphertextBlob --output text --profile learn
```

`fileb://` with a `b` means that the file is read as bytes. The answer is a long text of letters and numbers. That's your encrypted sentence. Copy it completely and write it instead of `THE_LONG_TEXT`:

```shell
aws kms decrypt --ciphertext-blob THE_LONG_TEXT --encryption-context tenant_id=acme --query Plaintext --output text --profile learn
```

The answer still doesn't look like your sentence. The reason is that the AWS CLI shows bytes in a form called **Base64**. This isn't encryption, only another way of writing them. This command turns it back, with the answer instead of `THE_ANSWER`:

```shell
python -c "import base64, sys; print(base64.b64decode(sys.argv[1]).decode())" THE_ANSWER
```

Now repeat the command for decrypting with `tenant_id=globex`. You get `InvalidCiphertextException`. The message doesn't say that the label is wrong, because KMS doesn't want to help an attacker. Remember it, so that you won't search for a broken file one day.

### Step 5: The two programs

Run `kms_direct.py` and `kms_envelope.py` from Part E. In the second one, compare the sizes: the file has 1 MB, and the encrypted key is less than 200 bytes long. Only this small part has travelled to KMS.

```text
kms-lab/
├── kms_direct.py
├── kms_envelope.py
└── requirements.txt     boto3[crt] and cryptography, one per line
```

### Step 6: Which permissions does this lab need?

Here too, there are the two groups. **To use** a key, a program needs `kms:Encrypt`, `kms:Decrypt`, `kms:GenerateDataKey` and `kms:DescribeKey`, and usually even fewer. An application that only reads needs nothing but `kms:Decrypt`. **To manage** a key, you need `kms:CreateKey`, `kms:CreateAlias`, `kms:EnableKeyRotation`, `kms:PutKeyPolicy`, `kms:ScheduleKeyDeletion` and `kms:TagResource`.

And don't forget: a permission in IAM is only worth something if the key policy trusts the IAM of the account, or if it names your role.

### Step 7: Network

If your program calls KMS itself and is in a private subnet, it needs an interface endpoint with the name `com.amazonaws.ap-south-1.kms`, or a NAT gateway. If S3 or Aurora use the key for you, you don't have to do anything. These services find their own way to KMS.

### Step 8: The security rules that matter most

1. **Use keys of your own for sensitive data in production,** and one for each area or for each large customer.
2. **Separate those who manage a key from those who use it.**
3. **Limit the use** with `kms:ViaService` to a certain service, and with the encryption context to a certain customer.
4. **Switch on the automatic rotation.**
5. **Set an alarm for the rare and dangerous actions:** `DisableKey`, `ScheduleKeyDeletion` and `PutKeyPolicy`, and also for when somebody tries to use a key that's waiting to be deleted.
6. **Never manage keys as the root user** of the account.
7. **If your own program encrypts, take the AWS Encryption SDK** and don't invent a procedure.

### Step 9: Errors you'll probably meet

| Error message | What it means | What to do |
|---|---|---|
| `AccessDeniedException` from KMS | The key policy or IAM doesn't allow it, or a condition isn't met | Check both policies, then `kms:ViaService` and the encryption context |
| `InvalidCiphertextException` | The encryption context is different, it's another key, or the data were changed | Use exactly the same context as when encrypting |
| `KMSInvalidStateException` or `DisabledException` | The key is switched off or waiting to be deleted | Switch it on again, or cancel the deletion |
| `ThrottlingException` | Too many requests per second | Switch on the S3 Bucket Key, reuse data keys, repeat with growing pauses, or ask AWS for a higher limit |
| S3 answers `AccessDenied` for an encrypted file | The role may read the file but not use the key | Add `kms:Decrypt` for this key |
| `ValidationException`, and the text mentions 4096 bytes | The text is too long for `encrypt` | Use a data key, as in `kms_envelope.py` |

### Step 10: How to find the cause

**Look into CloudTrail.** Every use of a key is recorded there, with the names `Decrypt` and `GenerateDataKey`. You see who it was, the encryption context, and in the field `errorCode` why it was refused.

**Read the key policy** with `get-key-policy`, and test the IAM side with the policy simulator.

**Check which key was really used.** For a file in S3, the command `aws s3api head-object` shows it in the field `SSEKMSKeyId`. It's quite often not the one that you expected, for example because the file is older than the setting of the bucket.

### Step 11: What costs money

You pay for every key of your own per month, and for the requests. So don't create a key for each file or each user. One for each area, or for each large customer, is enough. If many small files are read, the requests can become more expensive than the keys. Then the S3 Bucket Key helps, and in your own programs the reuse of data keys.

### Step 12: Clean-up

First ask yourself whether anything is still encrypted with this key. If you encrypted files in a bucket with it, delete them or copy them with another key, because nobody can read them later.

```shell
aws kms delete-alias --alias-name alias/rag-lab-key --profile learn
aws kms schedule-key-deletion --key-id YOUR_KEY_ID --pending-window-in-days 7 --profile learn
```

The key now waits for 7 days. In this time, it can't be used, and you can still bring it back with `aws kms cancel-key-deletion` and `aws kms enable-key`. After that, it's gone for ever.

### Development versus production

| While you're learning or developing | In production |
|---|---|
| The standard keys of AWS are enough | Keys of your own, with a key policy that somebody has written down and explained |
| The same person manages and uses the key | Two different groups |
| No rotation | Rotation is on, and alarms report when somebody switches off a key |

---

## PART G: Interview Preparation

**Question 1: What's envelope encryption, and why does AWS use it?**

**Answer:**
With envelope encryption, there are two keys. A data key encrypts the file, and the main key in KMS encrypts the data key. My program asks KMS for a data key and gets it twice, once readable and once encrypted. It encrypts the file with the readable one, forgets it, and stores the encrypted one next to the file. To read the file later, it sends the encrypted data key to KMS. KMS checks the permission and returns the readable one. AWS does it like this for several reasons. KMS itself only encrypts up to 4 KB. Encrypting on my own server is much faster than sending large files around. And still, nobody can read anything without KMS, and every use is recorded.

**Why:**
S3, EBS, RDS and nearly every other service work in this way. Whoever understands it also understands why they need a permission for the key to read a file.

**Real-world example:**
An AI support system stores long conversations with names and addresses in S3. Each conversation is encrypted with its own data key.

**Possible follow-up question:**
What does the S3 Bucket Key change?

**Follow-up answer:**
Without it, S3 asks KMS for a data key for every single file. With the Bucket Key, S3 gets one key for the whole bucket for a short time and creates the keys for the files from it by itself. AWS says that this saves up to 99 percent of the requests. It's cheaper, and I don't hit the limit so easily when I process many files. The protection stays the same. Only in CloudTrail do I see fewer entries, and they name the bucket instead of the single file.

---

**Question 2: When is the standard key of AWS enough, and when do you need a key of your own?**

**Answer:**
The keys that AWS manages, such as `aws/s3`, are enough if I only want the data to be encrypted. But I can't change their policy, I can't share them with another account, and I can't switch them off. I need a key of my own as soon as control matters: when I want to decide who may use it, when another account should read the data, when each customer should have their own key, or when I must be able to stop all access at once. With my own key, I can also delete all data of a customer by deleting their key. For health data, banks, and systems over several accounts, I'd always take one.

**Why:**
Large customers almost always ask this before they give their documents to an AI system.

**Real-world example:**
A bank agrees to a RAG system only if the documents and the vectors are encrypted with a key whose policy nobody but the bank's own security team may change.

**Possible follow-up question:**
How do you share an encrypted file in S3 with another account?

**Follow-up answer:**
It has to be encrypted with a key of my own, because the standard key can't be shared. Then I need permissions in three places. The key policy allows the role of the other account to use `kms:Decrypt`. The bucket policy allows it to use `s3:GetObject`. And the other account gives its own role both permissions too. If one of the three is missing, it says `AccessDenied`.

---

**Question 3: How do you use KMS to separate customers from each other in an AI application?**

**Answer:**
That depends on how many there are and how large they are. A large customer gets a key of their own, for their part of S3 and for their vectors. Then I can prove exactly who has used it, I can switch it off, and if the customer leaves, I delete it, and all their data become unreadable. For many small customers, that would be too expensive and too much work. They share a key, but with every encryption, I add the ID of the customer as the encryption context. The key policy demands that this ID matches the tag of the role that's calling. So a bug that loads the data of the wrong customer ends in an error message. Both are only one layer. In addition, there's the filter in the vector search and the permissions for the folders.

**Why:**
With this question, the interviewer checks whether you can translate security into a design that also works with a thousand customers.

**Real-world example:**
A provider of HR software loses a customer. The key of this customer is switched off, and from the same second, all their documents and vectors are unreadable, even in the backups.

**Possible follow-up question:**
What speaks against a key for every customer?

**Follow-up answer:**
Each key costs money every month, and somebody has to look after its policy, its rotation and its alarms. With thousands of customers, I'd also reach the limits per Region. That's why many companies do both: a shared key with the encryption context for the small customers, and separate keys for the large ones.

---

**Question 4: Somebody switched on encryption with KMS for a bucket. Since then, the sync of the Bedrock Knowledge Base fails. Why?**

**Answer:**
The role of the Knowledge Base may still read the files, but it may not use the new key. For an encrypted file, it needs both. So I add `kms:Decrypt` for exactly this key to its role. Then I check the key policy: does it trust the IAM of the account, or does it name the role? If I want to be strict, I limit it with `kms:ViaService` to S3. If the bucket or the key is in another account, both sides have to allow it. At the end, I check whether the vector store uses a key of its own too, because then the role needs a permission there as well.

**Why:**
A typical case from real life, where three services meet: S3, KMS and Bedrock. The person who switched on the encryption usually doesn't know who else reads from the bucket.

**Real-world example:**
A security team encrypted the bucket with all documents with its own key. On the next morning, the search only returned old results, because no new document had come in since. After the role had been added to the key policy, everything worked again.

**Possible follow-up question:**
How do you find out who uses a key before you change something about it?

**Follow-up answer:**
I look into CloudTrail and search for all uses of this key over some weeks, for example with Athena. I group them by role and by service. Then I know which programs would stop working. In addition, I look at the grants with `list-grants`, because services such as EC2 get their permission in this way.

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
