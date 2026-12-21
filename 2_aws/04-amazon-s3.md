# 04 — Amazon S3: Object Storage for AI and RAG Applications

![S3 to RAG ingestion](assets/04-amazon-s3.svg)


**Level:** 1 — AWS Core Fundamentals

## A. Topic overview

Amazon Simple Storage Service (S3) is scalable object storage. It stores files as objects inside buckets and is commonly used for PDFs, images, CSV/Parquet datasets, logs, model artefacts and RAG source documents.

For AI Engineers, S3 is often the durable data layer feeding ingestion, training and inference workflows.

## B. Important concepts

| Concept | Meaning |
|---|---|
| Bucket | Top-level container for objects; names are unique within an AWS partition |
| Object | Stored data plus metadata |
| Key | Object identifier; prefixes create a folder-like organisation |
| Versioning | Retains multiple versions of objects |
| Lifecycle rule | Transitions or expires objects based on age, prefix or tags |
| Storage class | Cost, availability and retrieval profile |
| Presigned URL | Time-limited URL granting a specific S3 operation |
| SSE-S3 / SSE-KMS | Server-side encryption using S3-managed or KMS keys |

### Common storage classes

| Class | Typical fit |
|---|---|
| S3 Standard | Frequently accessed source documents |
| S3 Intelligent-Tiering | Access pattern is variable or unknown |
| S3 Standard-IA | Infrequent access with millisecond retrieval |
| S3 One Zone-IA | Re-creatable data where single-AZ resilience is acceptable |
| Glacier Instant Retrieval | Archive requiring millisecond retrieval |
| Glacier Flexible Retrieval | Archive with minutes-to-hours restore options |
| Glacier Deep Archive | Long-term archive with longer restore times |

Consider retrieval charges, minimum storage duration and restore time, not only storage price.

### Example object layout

```text
company-rag/
├── raw/
│   ├── policies/leave-policy.pdf
│   └── manuals/product-guide.pdf
├── processed/
│   └── manifests/ingestion.json
└── evaluation/
    └── test-questions.jsonl
```

### RAG ingestion flow

```mermaid
flowchart LR
  A[PDF / DOCX / CSV] --> B[S3 raw bucket]
  B --> C[Ingestion event or job]
  C --> D[Extract and chunk]
  D --> E[Embedding model]
  E --> F[(Vector store)]
  F --> G[Retriever]
  G --> H[LLM response]
```

S3 stores source files. The vector store holds embeddings and retrieval metadata; it is not a replacement for the original files.

## C. AI Engineering use case

An enterprise uploads `leave-policy.pdf` to S3. An ingestion worker extracts text, creates chunks, attaches document/version metadata, generates embeddings and writes vectors to a database. At query time, the retriever returns relevant chunks and an LLM produces an answer grounded in that context.

Keep tenant and access-control metadata with each document/chunk. A shared bucket alone does not enforce document-level authorisation.

## D. Integration

- **Python/Boto3:** upload, download, list and tag objects.
- **FastAPI:** accept file uploads and persist objects.
- **Lambda/EventBridge/SQS:** trigger or schedule ingestion workflows.
- **Bedrock Knowledge Bases:** S3 can be configured as a data source.
- **OpenSearch/Aurora pgvector:** store vector representations and metadata.
- **KMS/IAM:** control encryption keys and object access.

```python
import boto3

s3 = boto3.client("s3")
s3.upload_file(
    Filename="leave-policy.pdf",
    Bucket="company-rag-documents",
    Key="raw/policies/leave-policy.pdf",
)
```

Use a role-based credential provider, enable appropriate bucket controls and handle upload failures. Do not hardcode credentials.

## E. Interview questions and answers

### Question 1: What is Amazon S3 and why is it useful for AI applications?

**Answer:** S3 is object storage for files and unstructured data. AI pipelines use it for source documents, datasets, model artefacts, evaluation files and outputs. It integrates with ingestion services and Bedrock Knowledge Bases.

### Question 2: What is the difference between a bucket and an object?

**Answer:** A bucket is the container. An object is the stored data, identified by its key and accompanied by metadata. Prefixes make keys appear folder-like, but S3 is an object store rather than a traditional hierarchical file system.

### Question 3: Which S3 storage class would you use for RAG source documents?

**Answer:** S3 Standard is a sensible starting point for frequently accessed documents. Intelligent-Tiering may suit variable access patterns. Decide using retrieval latency, restore time, minimum duration and retrieval charges.

### Question 4: How does S3 integrate with Bedrock Knowledge Bases?

**Answer:** S3 can be configured as a Knowledge Base data source. Ingestion reads supported documents, chunks content, creates embeddings and stores vectors in the configured vector store. Retrieval uses those vectors to provide context to a model.

### Question 5: How would you secure sensitive enterprise documents in S3?

**Answer:** Block public access, use least-privilege IAM and bucket policies, enable encryption (SSE-KMS when key-level control is needed), enforce TLS, enable versioning where useful, audit access and use VPC endpoints where appropriate. Enforce document-level authorisation in the retrieval layer too.

## F. Quick revision

- S3 is object storage; buckets contain objects.
- Keys and prefixes organise content.
- Versioning helps recover overwritten or deleted objects.
- Lifecycle rules automate transitions and expiration.
- SSE-KMS gives control over encryption keys.
- **Takeaway:** S3 keeps original RAG documents; a vector store keeps their searchable representations.

**Next:** [05 — Amazon EC2](05-amazon-ec2.md)

## References

- [Amazon S3 User Guide](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html)
- [S3 storage classes](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html)
- [S3 security best practices](https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html)

## G. Production patterns for S3-backed AI ingestion

### 1. Make ingestion idempotent

S3 event-driven workflows should be designed for retries and duplicate notifications. A practical idempotency key can be derived from bucket, object key and version ID. Record ingestion status and ensure a retry does not create duplicate vector chunks.

### 2. Keep a clear raw/processed boundary

Treat the raw uploaded object as the durable source of truth. Store derived text, manifests and processing outcomes separately. If the parser or embedding model changes, the source can be reprocessed without asking the user to upload the document again.

Example structure:

    s3://company-rag/
      raw/tenant-123/policies/leave-policy.pdf
      extracted/tenant-123/document-version-abc.json
      manifests/tenant-123/document-version-abc.json
      evaluation/golden-questions.jsonl

Do not put secret values or sensitive user data into object names. Object keys can appear in logs and audit trails.

### 3. Use presigned URLs carefully

A backend can issue a short-lived presigned PUT URL so a browser uploads directly to S3. This reduces API server bandwidth. Restrict the target key and expiry, validate file type/size and malware-scan where required, and do not treat possession of the URL as proof that the uploader may query the document later.

### 4. Lifecycle and retention

Use lifecycle rules to transition stale data or expire temporary processing output. Ensure retention rules do not conflict with legal hold, compliance retention, recovery and RAG re-ingestion requirements. S3 Object Lock may be suitable for immutable retention use cases when configured to meet the policy.

### 5. Separate upload and read permissions

A browser upload flow should not receive broad bucket credentials. Use a presigned URL or narrowly scoped upload role, and keep the query service's read access separate from ingestion write/delete permissions.

## H. S3 troubleshooting and mistakes

| Symptom | Possible cause | Investigation |
|---|---|---|
| AccessDenied on upload | Missing PutObject or KMS GenerateDataKey | Role, bucket policy, encryption key |
| Upload works but event is missing | Notification configuration or destination permission | S3 event config, queue policy, CloudTrail |
| Same document indexed twice | Duplicate event or retry | Idempotency key and processing ledger |
| Old content returned after update | Stale vector chunks | Object version tracking and delete/upsert logic |
| Browser upload fails | CORS, URL expiry or signed-header mismatch | S3 CORS, expiry and request headers |
| Archive object is unavailable | Restore needed | Storage class and restore state |

**Data protection note:** S3 server-side encryption protects objects at rest. It does not decide whether a user is authorised to retrieve a chunk from the vector database after ingestion. Apply access filters at retrieval time.

### Mini scenario: document replacement

When a policy is replaced, record a new source version, mark the old ingestion generation as superseded, create fresh chunks and vectors, then remove or deactivate old chunks only after the new generation is verified. This avoids a period in which users receive stale policy text.
