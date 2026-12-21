# 04 — Amazon S3: Object Storage for AI and RAG Applications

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
