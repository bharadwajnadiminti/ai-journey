# Topic 4: Amazon S3

**Level 1: AWS Core Fundamentals** · Topic 4 of 42 · Previous: [Topic 3: Global Infrastructure](03-global-infrastructure.md) · Next: [Topic 5: Amazon EC2](05-amazon-ec2.md)

---

## PART A: Topic Overview

### 1. What is Amazon S3?

**Amazon Simple Storage Service (S3)** is AWS's **object storage** service: you store files ("objects") of almost any size in containers called **buckets**, and read/write them over HTTPS with an API.

Analogy: a gigantic, infinitely large cloakroom.

| Cloakroom | S3 |
|---|---|
| The cloakroom counter | A bucket |
| Your coat | An object (the file + its metadata) |
| The ticket number | The object key (`docs/2026/policy.pdf`) |
| The rules about who can collect coats | Bucket policy + IAM |
| Cheaper basement storage for coats nobody collects for months | Infrequent-access and Glacier storage classes |

There are no real folders in S3. `docs/2026/policy.pdf` is one key; the console just *displays* `/` as folders. The part before the file name is called a **prefix**.

### 2. Why is S3 important for an AI engineer?

S3 is the **default data layer of AI on AWS**:

- Raw documents for RAG (PDFs, HTML, Word files).
- Training and evaluation datasets (JSONL, Parquet, images).
- Model artifacts (`model.tar.gz` from SageMaker, fine-tuning outputs from Bedrock).
- Bedrock Knowledge Bases read data sources from S3.
- Batch inference inputs and outputs for Bedrock and SageMaker.
- Logs, prompt/response archives, evaluation reports.
- **S3 Vectors:** native vector storage and similarity search in S3 (GA since December 2025) for low-cost RAG.

### 3. What problem does it solve?

| Problem | S3's answer |
|---|---|
| Disks fill up and need resizing | Virtually unlimited storage, pay per GB actually stored |
| Hardware failures lose data | Designed for 99.999999999% (11 nines) durability, data stored across multiple AZs |
| Sharing files between many servers/services | Every service can read/write via HTTPS API |
| Expensive storage for old data | Storage classes and lifecycle rules move data to cheaper tiers |
| Giving users temporary upload/download access safely | Presigned URLs |
| Reacting when a new file arrives | Event notifications to Lambda, SQS, SNS, EventBridge |

### 4. Where is S3 used in real AI applications?

- A user uploads a PDF via a **presigned URL** → S3 event → Lambda parses, chunks and embeds it.
- A **data lake** of curated documents feeding several RAG apps.
- **Bedrock batch inference**: JSONL prompts in, JSONL responses out, both in S3.
- **SageMaker training** reads datasets from S3 and writes model artifacts back.
- Storing **evaluation datasets** and results for LLM regression tests.
- Archiving prompts/responses for audit with **Object Lock** (write-once-read-many).

### 5. Why do organisations choose S3?

Durability, practically unlimited scale, tight integration with every AWS service (and most AI tools), fine-grained security, and low cost with tiering.

### 6. Advantages and limitations

| Advantages | Limitations |
|---|---|
| 11 nines durability, high availability | Not a file system: no in-place edits/appends to an object (you rewrite the whole object) |
| Unlimited capacity, objects up to 50 TB | Higher latency than a local disk (tens of ms per request) |
| Strong read-after-write consistency | Listing millions of keys is slow; design key structure |
| Many storage classes for cost | Request costs add up with millions of tiny objects |
| Events, versioning, replication, lifecycle, Object Lock | Bucket names globally unique; renaming requires copy + delete |
| Integrates with everything | Misconfigured policies can expose data publicly |

### 7. When to choose S3 over alternatives

| Need | Choose |
|---|---|
| Store files/documents/datasets/artifacts, accessed via API | **S3** |
| Block storage disk for one EC2 instance (OS, database files) | **EBS** |
| Shared POSIX file system for many instances/containers | **EFS** (or FSx for high-performance workloads) |
| Structured records with fast key lookups | **DynamoDB** |
| Relational queries | **RDS/Aurora** |
| Vectors at low cost, infrequent queries | **S3 Vectors** |
| Vectors with low-latency, high-QPS, hybrid search | **OpenSearch** (Topic 17) |

---

## PART B: Important Concepts

### 1. Core terminology

| Term | Meaning |
|---|---|
| **Bucket** | Container for objects. Name globally unique, 3-63 characters, lowercase. Lives in one Region. |
| **Object** | Data + metadata, identified by key. Up to **50 TB**. |
| **Key** | Full name of the object: `tenant-a/docs/policy.pdf` |
| **Prefix** | Leading part of a key used like a folder: `tenant-a/docs/` |
| **Metadata** | System (Content-Type, size, ETag) and user-defined (`x-amz-meta-department: hr`) |
| **Tags** | Up to 10 key-value pairs per object, usable in IAM conditions and lifecycle rules |
| **Version ID** | With versioning enabled, every overwrite keeps the old version |
| **ETag** | Hash-like identifier of the object content (MD5 for simple uploads, not for multipart) |
| **Storage class** | Pricing/availability tier per object |

### 2. How a request flows

```mermaid
sequenceDiagram
    participant App as Python app (boto3)
    participant IAM as IAM / bucket policy
    participant S3 as S3 (ap-south-1)
    participant KMS as KMS (if SSE-KMS)
    App->>S3: PUT /docs/policy.pdf (signed with role credentials, HTTPS)
    S3->>IAM: Is this principal allowed s3:PutObject here?
    IAM-->>S3: Allowed
    S3->>KMS: GenerateDataKey (SSE-KMS only)
    KMS-->>S3: data key
    S3->>S3: Encrypt and store redundantly across AZs
    S3-->>App: 200 OK + ETag + VersionId
```

**Consistency:** since December 2020 S3 provides **strong read-after-write consistency** for all PUTs and DELETEs. After a successful write, any read returns the latest data; lists reflect it too.

### 3. Storage classes

| Class | Designed for | AZs | Min storage duration | Retrieval |
|---|---|---|---|---|
| **S3 Standard** | Frequently accessed data | ≥3 | None | Instant |
| **S3 Intelligent-Tiering** | Unknown or changing access patterns | ≥3 | None | Instant (archive tiers optional) |
| **S3 Express One Zone** | Single-digit ms latency, very high request rates (e.g. training data, hot caches) | **1** (directory buckets) | 1 hour | Instant, fastest |
| **S3 Standard-IA** | Infrequent access, needs instant retrieval | ≥3 | 30 days | Instant, per-GB retrieval fee |
| **S3 One Zone-IA** | Re-creatable infrequent data | **1** | 30 days | Instant, retrieval fee |
| **S3 Glacier Instant Retrieval** | Archive accessed about quarterly | ≥3 | 90 days | Milliseconds |
| **S3 Glacier Flexible Retrieval** | Archive, minutes-hours retrieval OK | ≥3 | 90 days | Minutes to hours |
| **S3 Glacier Deep Archive** | Long-term compliance archive | ≥3 | 180 days | Hours (up to ~12-48 h) |

For AI: active RAG documents in Standard (or Intelligent-Tiering), old training data and raw logs in IA/Glacier via lifecycle rules, hot training shards in Express One Zone.

### 4. Data protection features

| Feature | What it does | AI use |
|---|---|---|
| **Versioning** | Keeps every version; deletes become delete markers | Recover an overwritten dataset or document |
| **Lifecycle rules** | Transition to cheaper classes or expire after N days | Move raw uploads to Glacier after 90 days; expire temp chunks |
| **Replication (CRR/SRR)** | Async copy to another bucket (cross-Region or same-Region) | DR copy of the RAG corpus; replication time control for 15-minute SLA |
| **Object Lock** | WORM: objects can't be deleted/overwritten for a retention period | Audit archive of prompts/answers in regulated industries |
| **MFA Delete** | Require MFA to delete versions | Extra protection on critical buckets |
| **AWS Backup for S3** | Centralised backups | Compliance backups |

### 5. Security model

| Control | Purpose |
|---|---|
| **IAM identity policies** | What your roles can do |
| **Bucket policy** | Who can access this bucket (resource-based, Topic 2) |
| **Block Public Access** | Account- and bucket-level safety switch. **On by default** for new buckets |
| **Object Ownership: bucket owner enforced** | **ACLs disabled by default** since April 2023; the bucket owner owns every object |
| **Default encryption** | All new objects encrypted at rest by default with **SSE-S3** (since January 2023) |
| **SSE-KMS / DSSE-KMS** | Encryption with KMS keys you control (audit, key policies, revocation) |
| **SSE-C** | You supply the key on every request (rare) |
| **TLS** | Enforce with `aws:SecureTransport` deny |
| **VPC gateway endpoint** | Private access from your VPC without internet/NAT; free |
| **Access Points** | Named endpoints with their own policies per application or tenant |
| **Presigned URLs** | Time-limited access to one object without AWS credentials |
| **CloudTrail data events, server access logs** | Audit who read/wrote objects |

**Presigned URL limits:** valid up to **7 days** with SigV4 when signed with long-term credentials; when signed with temporary credentials (roles, SSO) the URL stops working when those credentials expire, even if you set a longer expiry.

### 6. Performance facts

- At least **3,500 PUT/COPY/POST/DELETE** and **5,500 GET/HEAD requests per second per prefix**. Spread hot traffic across prefixes for more.
- **Multipart upload:** required above 5 GB per PUT, recommended above ~100 MB; parallel parts, retry individual parts. boto3's `upload_file` does it automatically.
- **Byte-range GETs** to download parts in parallel.
- **S3 Transfer Acceleration** for long-distance uploads via edge locations.
- **Mountpoint for Amazon S3** mounts a bucket as a local file system for read-heavy workloads such as training.

### 7. Events and integrations

`s3:ObjectCreated:*`, `s3:ObjectRemoved:*` and others can trigger **Lambda**, **SQS**, **SNS**, or go to **EventBridge** (richer filtering, many targets). Event delivery is at-least-once, so consumers must be idempotent.

### 8. S3 Vectors (preview of Level 3)

- New bucket type: **vector bucket** containing **vector indexes**.
- Store embeddings with metadata and run similarity queries without managing a cluster.
- GA December 2025: up to 2 billion vectors per index, 10,000 indexes per vector bucket; sub-second latency for infrequent queries, around 100 ms for frequent ones.
- Integrates with Bedrock Knowledge Bases and can tier with OpenSearch.
- Trade-off: cheapest at scale, but not designed for very high QPS or complex hybrid search (use OpenSearch for that).

### 9. Limits worth knowing

| Item | Limit |
|---|---|
| Max object size | 50 TB |
| Max single PUT | 5 GB |
| Multipart parts | 10,000 parts, 5 MB to 5 GB each (last part can be smaller) |
| Buckets per account | 10,000 by default (can request more) |
| Bucket policy size | 20 KB |
| Tags per object | 10 |
| Key length | 1,024 bytes |

### 10. Cost model

| Cost component | Notes |
|---|---|
| Storage | Per GB-month, depends on class and Region |
| Requests | Per 1,000 PUT/LIST (pricier) and GET (cheaper) |
| Retrieval | For IA and Glacier classes |
| Data transfer out | To internet; to other Regions |
| Management features | Inventory, analytics, Object Lambda, replication, KMS requests |

Tips: lifecycle rules, Intelligent-Tiering for unpredictable data, avoid millions of tiny objects, **S3 Bucket Keys** to reduce KMS request costs, gateway endpoint instead of NAT for private access.

### 11. S3 vs EBS vs EFS

| | S3 | EBS | EFS |
|---|---|---|---|
| Type | Object | Block | File (NFS) |
| Access | HTTPS API | Attached to one EC2 (Multi-Attach for io volumes) | Mounted by many instances/containers/Lambda |
| Scope | Regional | Zonal (one AZ) | Regional (multi-AZ) |
| Scale | Unlimited | Up to 64 TiB per volume | Elastic, petabytes |
| Latency | Tens of ms | Sub-ms | Low ms |
| AI use | Datasets, documents, artifacts | OS disk, local DB, model cache on EC2 | Shared model weights, notebooks |

---

## PART C: Visual Learning

> Official AWS diagrams are on the linked pages. The diagrams here are Mermaid, rendered by GitHub.

### Diagram 1: Buckets, prefixes and objects

```mermaid
flowchart TB
    B["Bucket: acme-rag-docs (ap-south-1)"]
    B --> P1["Prefix: tenant-a/raw/"]
    B --> P2["Prefix: tenant-a/processed/"]
    P1 --> O1["Object key: tenant-a/raw/policy.pdf<br/>+ metadata, tags, version ID"]
    P2 --> O2["Object key: tenant-a/processed/policy.chunks.jsonl"]
```

Official explanation: [What is Amazon S3?](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html)

**Explanation:** a bucket holds objects. Keys are flat strings; the `/` is just a character, but prefixes let you organise data, set lifecycle rules, scope IAM permissions (`tenant-a/*`) and spread request load.

### Diagram 2: Event-driven ingestion

```mermaid
flowchart LR
    U["User upload<br/>(presigned URL)"] --> S3["S3 bucket<br/>raw/"]
    S3 -->|"ObjectCreated event"| EB["EventBridge or SQS"]
    EB --> L["Lambda: parse, chunk, embed"]
    L -->|"Titan Embeddings"| BR["Bedrock"]
    L --> V["Vector store<br/>(S3 Vectors / OpenSearch)"]
    L --> S3P["S3 processed/"]
```

Official reference: [Amazon S3 Event Notifications](https://docs.aws.amazon.com/AmazonS3/latest/userguide/EventNotifications.html)

**Explanation:** S3 emits an event for each new object. Putting SQS or EventBridge between S3 and Lambda adds buffering and retries; the Lambda must be idempotent because events can be delivered more than once.

### Diagram 3: Lifecycle across storage classes

```mermaid
flowchart LR
    ST["S3 Standard<br/>day 0"] -->|"after 30 days"| IA["Standard-IA"]
    IA -->|"after 90 days"| GIR["Glacier Instant Retrieval"]
    GIR -->|"after 365 days"| GDA["Glacier Deep Archive"]
    GDA -->|"after 7 years"| DEL["Expire (delete)"]
```

Official reference: [Managing the lifecycle of objects](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html) and [storage classes](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html)

---

## PART D: AI Engineering Use Case

### Business problem

A legal-tech startup lets each law firm (tenant) upload contracts and ask questions about them. Requirements: tenants must never see each other's data, uploads go directly from the browser (not through the API servers), processing is automatic, old raw files become cheap, and everything is encrypted with company-controlled keys.

### Services involved

S3 (with SSE-KMS, Bucket Keys, Block Public Access), KMS, API Gateway + Lambda (presign endpoint), SQS, Lambda (ingestion), Bedrock (Titan Text Embeddings V2), S3 Vectors or OpenSearch, CloudWatch.

### Architecture

```mermaid
flowchart LR
    B["Browser"] -->|"1. POST /upload-url"| API["API Gateway + Lambda (presign)"]
    API -->|"2. presigned PUT URL for tenant-x/raw/uuid.pdf"| B
    B -->|"3. PUT file directly"| S3["S3: contracts bucket<br/>SSE-KMS, versioning"]
    S3 -->|"4. ObjectCreated"| Q["SQS queue (+ DLQ)"]
    Q --> IL["Ingest Lambda"]
    IL -->|"5. GetObject"| S3
    IL -->|"6. embed chunks"| BR["Bedrock Titan Embeddings"]
    IL -->|"7. put vectors with tenant_id metadata"| V["Vector index"]
```

### Request flow

1. The browser asks the API for an upload URL. The presign Lambda authenticates the user, determines the tenant, and creates a presigned PUT URL for `tenant-x/raw/<uuid>.pdf`, valid for 5 minutes, with the content type fixed.
2. The browser uploads directly to S3. API servers never handle large files.
3. S3 encrypts with the KMS key (Bucket Key enabled) and sends an `ObjectCreated` event to SQS.
4. The ingest Lambda pulls the message, downloads the object, extracts text, chunks it, embeds chunks with Titan, and stores vectors with `tenant_id` metadata.
5. Lifecycle moves `*/raw/` objects to Standard-IA after 30 days and Glacier after 180 days.

### Why it's designed this way

- **Presigned URLs** offload bandwidth and avoid API Gateway's payload limits.
- **Tenant prefixes** allow IAM conditions (`s3:prefix`, resource ARNs) and per-tenant deletion.
- **SQS buffer** absorbs bursts (a firm uploads 5,000 contracts) and retries failures; a **dead-letter queue** captures poison files.
- **SSE-KMS** gives audit trails and the ability to revoke access via key policy; Bucket Keys cut KMS costs.

### Failure handling

| Failure | Behaviour |
|---|---|
| Corrupted PDF | Lambda fails → message retried → after N attempts goes to DLQ → alert |
| Bedrock throttling | Lambda raises → SQS retries later with visibility timeout; tune batch size and concurrency |
| Duplicate event | Idempotent processing keyed on bucket + key + version ID |
| Accidental overwrite/delete | Versioning allows restore |
| Region outage | Cross-Region Replication to DR bucket (if required) |

### Security and performance

- Block Public Access on; bucket policy denies non-TLS and requests not from the presign role or ingest role.
- Validate file type and size server-side (presigned POST policies can enforce size limits).
- Use key naming that spreads load (UUIDs) to avoid hot prefixes.

---

## PART E: Integration with AI Engineering Technologies

### boto3 essentials

```python
import boto3

s3 = boto3.Session(profile_name="learn", region_name="ap-south-1").client("s3")
BUCKET = "acme-rag-docs-123"

# Upload (automatically multipart for large files)
s3.upload_file("policy.pdf", BUCKET, "tenant-a/raw/policy.pdf",
               ExtraArgs={"ContentType": "application/pdf",
                          "Metadata": {"department": "hr"}})

# Read an object into memory
body = s3.get_object(Bucket=BUCKET, Key="tenant-a/raw/policy.pdf")["Body"].read()

# List with pagination (list_objects_v2 returns max 1,000 keys per call)
paginator = s3.get_paginator("list_objects_v2")
for page in paginator.paginate(Bucket=BUCKET, Prefix="tenant-a/raw/"):
    for obj in page.get("Contents", []):
        print(obj["Key"], obj["Size"])

# Presigned URLs
download_url = s3.generate_presigned_url(
    "get_object", Params={"Bucket": BUCKET, "Key": "tenant-a/raw/policy.pdf"}, ExpiresIn=300)
upload_url = s3.generate_presigned_url(
    "put_object", Params={"Bucket": BUCKET, "Key": "tenant-a/raw/new.pdf",
                          "ContentType": "application/pdf"}, ExpiresIn=300)
```

### FastAPI: an upload-URL endpoint

```python
import uuid
import boto3
from fastapi import FastAPI, Depends

app = FastAPI()
s3 = boto3.client("s3")   # credentials from the task role
BUCKET = "acme-rag-docs-123"

def current_tenant() -> str:
    return "tenant-a"       # in real life: from the verified JWT (Topic 40)

@app.post("/upload-url")
def upload_url(tenant: str = Depends(current_tenant)):
    key = f"{tenant}/raw/{uuid.uuid4()}.pdf"
    url = s3.generate_presigned_url(
        "put_object",
        Params={"Bucket": BUCKET, "Key": key, "ContentType": "application/pdf"},
        ExpiresIn=300,
    )
    return {"key": key, "url": url}
```

The client must send the same `Content-Type` header on the PUT, or the signature won't match.

### LangChain

```python
from langchain_community.document_loaders import S3FileLoader, S3DirectoryLoader

docs = S3DirectoryLoader("acme-rag-docs-123", prefix="tenant-a/raw/").load()
```

These loaders use boto3 underneath (same credentials). For production pipelines, many teams write their own loader for control over parsing, retries and metadata (tenant, source URI, version ID).

### LangGraph

Store large intermediate artifacts (extracted text, tool outputs, reports) in S3 and keep only the S3 URI in graph state, so checkpoints stay small.

### Bedrock

- Knowledge Bases: S3 as a data source (with optional `.metadata.json` sidecar files for filtering).
- Batch inference: input JSONL in S3, output JSONL to S3.
- Model customisation: training data and outputs in S3.
- Converse API can accept documents/images; for large files, many models accept S3 locations where supported.

### Docker / compute

Containers and Lambda read S3 with their role. For training on EC2/SageMaker, stream data with Mountpoint for S3 or SageMaker's FastFile mode instead of copying everything to disk first.

---

## PART F: Practical Implementation

> **Cost:** a few small files cost fractions of a rupee per month, well within free allowances. Delete the bucket afterwards.

### 1. Prerequisites

SSO profile `learn`, boto3, a couple of sample PDFs or text files.

### 2. Console steps

1. S3 → **Create bucket** → General purpose → name `yourname-rag-lab-<random>` → Region Asia Pacific (Mumbai).
2. Keep **ACLs disabled** and **Block all public access** on. Enable **Bucket Versioning**. Default encryption: SSE-S3 (or SSE-KMS with a key from Topic 9) → Create.
3. Open the bucket → **Create folder** `raw/` (this creates a zero-byte key `raw/`) → **Upload** a file into it.
4. Click the object: see key, ETag, storage class, encryption, version ID.
5. **Management** tab → **Create lifecycle rule**: prefix `raw/`, transition to Standard-IA after 30 days.
6. Object → **Object actions** → **Share with a presigned URL** → 5 minutes → open in a private browser window.

### 3. CLI

```powershell
$B = "yourname-rag-lab-123"
aws s3 mb s3://$B --region ap-south-1 --profile learn
aws s3api put-bucket-versioning --bucket $B --versioning-configuration Status=Enabled --profile learn

aws s3 cp .\policy.pdf s3://$B/raw/policy.pdf --profile learn
aws s3 ls s3://$B/raw/ --profile learn
aws s3 sync .\docs s3://$B/raw/ --profile learn          # upload a whole folder, only changed files
aws s3 presign s3://$B/raw/policy.pdf --expires-in 300 --profile learn

aws s3api head-object --bucket $B --key raw/policy.pdf --profile learn   # metadata, encryption, version
aws s3api list-object-versions --bucket $B --prefix raw/ --profile learn
```

| Command | Meaning |
|---|---|
| `aws s3 ...` | High-level commands (cp, sync, ls, rb) |
| `aws s3api ...` | One-to-one with the S3 API (all options) |
| `sync` | Uploads only new/changed files |
| `presign` | Time-limited download URL |

### 4. Python/boto3 mini-project: upload, list, presign, read text

```python
"""s3_lab.py"""
import boto3
from botocore.exceptions import ClientError

BUCKET = "yourname-rag-lab-123"
session = boto3.Session(profile_name="learn", region_name="ap-south-1")
s3 = session.client("s3")

def upload(path: str, key: str) -> None:
    s3.upload_file(path, BUCKET, key, ExtraArgs={"ContentType": "text/plain"})
    print("uploaded", key)

def list_keys(prefix: str) -> list[str]:
    keys = []
    for page in s3.get_paginator("list_objects_v2").paginate(Bucket=BUCKET, Prefix=prefix):
        keys += [o["Key"] for o in page.get("Contents", [])]
    return keys

def read_text(key: str) -> str:
    return s3.get_object(Bucket=BUCKET, Key=key)["Body"].read().decode("utf-8")

if __name__ == "__main__":
    try:
        upload("notes.txt", "raw/notes.txt")
        print(list_keys("raw/"))
        print(read_text("raw/notes.txt")[:200])
        print(s3.generate_presigned_url("get_object",
              Params={"Bucket": BUCKET, "Key": "raw/notes.txt"}, ExpiresIn=300))
    except ClientError as e:
        print("S3 error:", e.response["Error"]["Code"])
```

### 5. Project structure

```
s3-lab/
├── docs/              # sample files
├── s3_lab.py
└── requirements.txt   # boto3
```

### 6. IAM permissions (least privilege for the lab)

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {"Effect": "Allow", "Action": "s3:ListBucket",
     "Resource": "arn:aws:s3:::yourname-rag-lab-123"},
    {"Effect": "Allow", "Action": ["s3:GetObject", "s3:PutObject"],
     "Resource": "arn:aws:s3:::yourname-rag-lab-123/*"}
  ]
}
```

Note the two resources: bucket ARN for listing, `/*` for objects.

### 7. Network setup

From your laptop: public S3 endpoint over HTTPS. From private subnets in a VPC: add a **gateway VPC endpoint** for S3 (free) so traffic doesn't go through a NAT gateway (Topic 6).

### 8. Security best practices

1. Block Public Access on (account level).
2. ACLs disabled (bucket owner enforced).
3. Deny non-TLS in the bucket policy.
4. SSE-KMS with Bucket Keys for sensitive data.
5. Versioning (+ MFA Delete or Object Lock where required).
6. Least-privilege prefixes per app/tenant.
7. CloudTrail data events or server access logs for audit.
8. Short presigned URL expiry; generate them server-side after authorisation.
9. Scan uploaded files if users supply them (malware, size/type validation).

### 9. Common errors

| Error | Cause | Fix |
|---|---|---|
| `AccessDenied` on `GetObject` | Missing `/*` resource, bucket policy deny, or KMS key not allowed | Check ARN, bucket policy, key policy |
| `NoSuchKey` | Wrong key (case-sensitive, leading `/`) | `list_objects_v2` the prefix |
| `NoSuchBucket` / `PermanentRedirect` | Wrong name or wrong Region endpoint | Check name and Region |
| `BucketAlreadyExists` | Name taken by someone globally | Choose a more unique name |
| `SignatureDoesNotMatch` on presigned PUT | Different `Content-Type` header than signed, or clock skew | Send identical headers; sync clock |
| `SlowDown` (503) | Request rate too high on a prefix | Retry with backoff; spread prefixes |
| Presigned URL expires early | Signed with temporary credentials | Sign with a role whose session outlives the URL, or shorten expiry |

### 10. Debugging techniques

- `aws s3api head-object` for existence, metadata, encryption and version.
- CloudTrail (data events) for who did what.
- boto3 logging: `boto3.set_stream_logger("botocore", level="DEBUG")` (careful: verbose).
- Check the **Permissions** tab and **Access Analyzer for S3** in the console.

### 11. Cost considerations

Storage per GB-month, requests, retrievals, transfer out, KMS requests (use Bucket Keys), replication. Lifecycle rules and Intelligent-Tiering are your main savings tools. Versioning keeps old versions (which cost money): add a lifecycle rule to expire noncurrent versions.

### 12. Cleanup

```powershell
# Versioned buckets: delete all versions and delete markers first. Easiest in the console: Empty bucket.
aws s3 rm s3://yourname-rag-lab-123 --recursive --profile learn
aws s3 rb s3://yourname-rag-lab-123 --profile learn
```

If versioning was on, use the console's **Empty** button (it removes all versions), then delete the bucket.

### Development vs production

| Development | Production |
|---|---|
| One bucket, SSE-S3 | Separate buckets per data class/environment, SSE-KMS |
| Manual uploads | Presigned uploads + event-driven processing |
| No lifecycle | Lifecycle, noncurrent version expiry, replication as needed |
| Broad lab permissions | Prefix-scoped roles, Access Points per app |

---

## PART G: Interview Preparation

**Question 1: How would you design document upload and ingestion for a RAG application on S3?**

**Answer:**
I'd have clients upload directly to S3 using short-lived presigned URLs generated by an authenticated API, with keys scoped by tenant, like `tenant-id/raw/uuid.pdf`, and the content type fixed in the signature. The bucket has Block Public Access, SSE-KMS with Bucket Keys, versioning and a TLS-only policy. An `ObjectCreated` event goes to SQS (or EventBridge then SQS), and a Lambda or container consumes it: downloads, parses, chunks, embeds with Bedrock and writes vectors with tenant and source metadata. A dead-letter queue catches poison files, processing is idempotent using bucket, key and version ID, and lifecycle rules move old raw files to cheaper classes.

**Why:**
It covers security, scalability (direct uploads, buffering), reliability (DLQ, idempotency) and cost.

**Real-world example:**
A contracts Q&A product handling bursts of thousands of uploads per tenant without overloading the API servers.

**Possible follow-up question:**
Why put SQS between S3 and Lambda instead of invoking Lambda directly?

**Follow-up answer:**
SQS buffers bursts, lets me control concurrency and batch size to avoid Bedrock throttling, retries failed messages with a visibility timeout, and routes repeated failures to a DLQ for inspection. Direct S3-to-Lambda invocation is asynchronous with limited retries and less control.

---

**Question 2: Explain S3 storage classes and how you'd optimise storage costs for AI data.**

**Answer:**
S3 Standard is for frequently accessed data; Intelligent-Tiering automatically moves objects between access tiers for unknown patterns; Standard-IA and One Zone-IA are cheaper per GB but charge for retrieval and have a 30-day minimum; Glacier Instant Retrieval, Flexible Retrieval and Deep Archive are archive tiers with increasing retrieval times and minimum durations of 90 to 180 days; Express One Zone is a single-AZ, very low latency class for hot data. For AI data, I'd keep the active RAG corpus in Standard or Intelligent-Tiering, move raw uploads and old training snapshots to IA or Glacier with lifecycle rules, expire temporary artifacts and noncurrent versions, and use Express One Zone only for performance-critical training data.

**Why:**
Storage is often the biggest steady cost in data-heavy AI platforms; interviewers want trade-offs (retrieval fees, minimum durations).

**Real-world example:**
A team cut its storage bill significantly by expiring intermediate chunk files after 7 days and moving year-old evaluation logs to Glacier.

**Possible follow-up question:**
When is Intelligent-Tiering a bad idea?

**Follow-up answer:**
For millions of very small objects: Intelligent-Tiering charges a per-object monitoring fee, and objects smaller than 128 KB aren't auto-tiered. It's also unnecessary when access patterns are known; a simple lifecycle rule is cheaper.

---

**Question 3: A Lambda can list a bucket but gets AccessDenied on GetObject. Why?**

**Answer:**
Most likely the policy grants `s3:ListBucket` on the bucket ARN but `s3:GetObject` is missing or scoped to the bucket ARN without `/*`. Object actions need `arn:aws:s3:::bucket/*` (or a prefix). Other causes: objects are encrypted with SSE-KMS and the role lacks `kms:Decrypt` or the key policy doesn't allow it; the bucket policy has an explicit deny (non-TLS, VPC endpoint condition, or a prefix restriction); objects are owned by another account because ACLs were used before Object Ownership was enforced; or an SCP/RCP denies it.

**Why:**
This is the single most common S3 permissions bug.

**Real-world example:**
A Knowledge Base ingestion role that could list the corpus bucket but couldn't read files encrypted with the data team's KMS key.

**Possible follow-up question:**
How do you confirm it's KMS?

**Follow-up answer:**
The error message usually mentions KMS; CloudTrail shows a failed `kms:Decrypt` event for that role. A quick test is reading an unencrypted or SSE-S3 object in the same bucket.

---

**Question 4: How do you secure an S3 bucket that holds sensitive documents used by an LLM?**

**Answer:**
Layered controls: account-level Block Public Access; ACLs disabled; SSE-KMS with a customer managed key whose key policy only allows the specific ingestion and retrieval roles; bucket policy denying non-TLS requests, denying access not coming through our VPC endpoint (`aws:SourceVpce`) where appropriate, and restricting principals to our organisation; least-privilege IAM roles scoped to prefixes; versioning and possibly Object Lock; CloudTrail data events for audit; Macie to discover PII. On the AI side, only the retrieval layer reads documents, and access-control metadata (tenant, user groups) is stored alongside vectors so retrieval filters what each user can see.

**Why:**
It combines S3 controls with AI-specific concerns (retrieval-level authorisation).

**Real-world example:**
An HR policy assistant where documents are filtered by department so the LLM never receives chunks the user isn't allowed to read.

**Possible follow-up question:**
Isn't encrypting with KMS enough?

**Follow-up answer:**
No. Encryption at rest protects against storage-level exposure, but anyone with `s3:GetObject` plus `kms:Decrypt` reads plaintext. Access control (IAM, bucket and key policies) and retrieval-level filtering decide who can actually read.

---

## PART H: Production Notes and Troubleshooting

### Production recommendations

- Separate buckets by environment and data sensitivity.
- Key design: `tenant/type/date/uuid` to enable per-tenant permissions, lifecycle and spread load.
- Event-driven processing with SQS + DLQ; idempotent consumers.
- Lifecycle rules for transitions, expiry and noncurrent versions.
- Replication with Replication Time Control if RPO requires.
- S3 Storage Lens for org-wide visibility.

### Security vulnerabilities and prevention

| Vulnerability | Prevention |
|---|---|
| Public bucket | Block Public Access (account level), Access Analyzer, RCP |
| Over-broad roles reading all buckets | Prefix-scoped policies, Access Points |
| Leaked presigned URLs | Short expiry; generate after auth; never log them |
| Malicious uploads (malware, prompt injection inside documents) | Scan files; sanitise extracted text; treat document content as untrusted input to the LLM |
| Data exfiltration from inside the VPC | VPC endpoint policies limiting buckets |

### Performance and scalability

- Spread keys across prefixes for >3,500 writes/sec.
- Multipart and parallel uploads/downloads (boto3 Transfer Manager, CRT).
- Avoid listing huge buckets in request paths; keep an index (DynamoDB) of documents.

### Common mistakes

- Using S3 like a database (listing to find things).
- Millions of tiny objects (request and monitoring costs).
- Forgetting noncurrent versions cost money.
- Hard-coding bucket names without environment separation.

### Troubleshooting table

| Symptom | Check |
|---|---|
| Event not triggering Lambda | Event configuration prefix/suffix filters, Lambda resource policy, destination permissions |
| Duplicate processing | At-least-once delivery; add idempotency |
| Bills rising | Storage Lens, versioning, request counts, transfer out, KMS requests |
| Slow downloads abroad | Transfer Acceleration or CloudFront |

### Cost optimisation and fault tolerance

S3 Standard already spans multiple AZs. For Region-level resilience, replicate. Optimise cost with lifecycle, Intelligent-Tiering, Bucket Keys and gateway endpoints.

---

## PART I: Quick Revision

**Important points**

1. S3 = object storage: buckets (regional, globally unique names) + objects (key, data, metadata), up to 50 TB each.
2. 11 nines durability; strong read-after-write consistency.
3. Block Public Access and SSE-S3 encryption are on by default; ACLs disabled by default.
4. Storage classes + lifecycle rules control cost.
5. Presigned URLs give time-limited access without credentials.
6. Events trigger processing; consumers must be idempotent.
7. S3 Vectors adds native low-cost vector storage.

**Key terminology:** bucket, object, key, prefix, storage class, lifecycle, versioning, replication (CRR/SRR), Object Lock, presigned URL, multipart upload, SSE-S3/SSE-KMS, Bucket Key, Block Public Access, Access Point, gateway endpoint, S3 Vectors.

**Interview concepts:** RAG ingestion design, storage class trade-offs, `ListBucket` vs `GetObject` ARNs, layered S3 security, S3 vs EBS vs EFS.

**Real-world takeaway:** in most AI systems S3 is the system of record for documents and artifacts; everything else (vectors, caches, indexes) can be rebuilt from it.

**Common mistakes:** missing `/*`, KMS permissions, public policies, tiny objects, unexpired versions.

**Production considerations:** key design, event buffering with DLQ, encryption with KMS, lifecycle, replication for DR.

**Next topic:** [Topic 5: Amazon EC2](05-amazon-ec2.md)

---

### References

- [What is Amazon S3?](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html)
- [S3 storage classes](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html)
- [Security best practices for S3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html)
- [Sharing objects with presigned URLs](https://docs.aws.amazon.com/AmazonS3/latest/userguide/ShareObjectPreSignedURL.html)
- [S3 Event Notifications](https://docs.aws.amazon.com/AmazonS3/latest/userguide/EventNotifications.html)
- [Optimizing S3 performance](https://docs.aws.amazon.com/AmazonS3/latest/userguide/optimizing-performance.html)
- [S3 maximum object size increased to 50 TB](https://aws.amazon.com/about-aws/whats-new/2025/12/amazon-s3-maximum-object-size-50-tb/)
- [Amazon S3 Vectors GA](https://aws.amazon.com/about-aws/whats-new/2025/12/amazon-s3-vectors-generally-available/)
