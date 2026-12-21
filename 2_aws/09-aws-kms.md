# 09 — AWS KMS: Encryption Keys and Data Protection

![KMS envelope encryption](assets/09-aws-kms.svg)


**Level:** 1 — AWS Core Fundamentals

## A. Topic overview

AWS Key Management Service (KMS) creates and manages cryptographic keys used to protect data. AWS services such as S3, EBS, RDS and Secrets Manager integrate with KMS to encrypt data at rest.

For AI systems, KMS helps protect source documents, datasets, databases, logs and credentials. Encryption does not replace authorisation: key access must be controlled separately.

## B. Important concepts

| Term | Meaning |
|---|---|
| KMS key | Logical cryptographic key managed by KMS |
| AWS-owned key | Key infrastructure owned and managed by AWS for a service |
| AWS-managed key | Key created/managed by AWS for an account and service |
| Customer-managed key | Key whose policy and lifecycle the customer controls |
| Key policy | Primary resource policy controlling use of a KMS key |
| Grant | Delegated permission to use a KMS key |
| Envelope encryption | Encrypt data with a data key; protect the data key using a KMS key |
| Rotation | Replace key material according to supported rotation settings |

### Envelope encryption

```mermaid
flowchart TD
  A[Plaintext document] --> B[Generate data key]
  B --> C[Encrypt document with data key]
  B --> D[Encrypt data key under KMS key]
  C --> E[Store encrypted document]
  D --> F[Store encrypted data key]
  E --> G[Decrypt when authorised]
  F --> G
  G --> H[KMS authorises and decrypts data key]
  H --> I[Decrypt document]
```

KMS generally protects data keys rather than directly encrypting arbitrarily large files. AWS services commonly use envelope encryption behind the scenes.

### Key policy vs IAM policy

KMS key policies are central to key authorisation. IAM permissions alone do not automatically grant key use unless the key policy enables IAM policy delegation or otherwise authorises the principal. Design both deliberately.

## C. AI Engineering use case

An enterprise RAG platform stores confidential PDFs in S3 with SSE-KMS. The ingestion role can read approved objects and use the relevant key for decryption; the upload role can encrypt new objects. The database uses encryption at rest. Key administrators and data readers are separated to reduce privilege concentration.

Encryption does not decide which employee may retrieve a document from the RAG application. The application must enforce document-level access before returning retrieved chunks.

## D. Integration

- **S3:** SSE-KMS protects objects using a KMS key.
- **EBS:** encrypt volumes and snapshots.
- **RDS/Aurora:** encrypt database storage and supported backups.
- **Secrets Manager:** encrypt secret values.
- **CloudTrail:** log KMS API activity and key administration events.
- **Python/Boto3:** call KMS APIs when application-managed cryptographic operations are needed; service-side encryption is usually configured on the service.

## E. Interview questions and answers

### Question 1: What is AWS KMS?

**Answer:** KMS is a managed service for creating and controlling cryptographic keys used to encrypt and protect data. It integrates with S3, EBS, RDS and Secrets Manager.

### Question 2: What is the difference between SSE-S3 and SSE-KMS?

**Answer:** SSE-S3 uses S3-managed encryption keys and key handling. SSE-KMS integrates S3 encryption with KMS keys, enabling key policies, grants and audit events. SSE-KMS can introduce API request costs and permission dependencies.

### Question 3: What is envelope encryption?

**Answer:** Envelope encryption encrypts data with a data key and encrypts that data key under a KMS key. The encrypted data and encrypted data key can be stored together; an authorised decrypt operation recovers the data key so the content can be decrypted.

### Question 4: Why might an application receive AccessDenied reading an SSE-KMS S3 object?

**Answer:** It may have S3 GetObject permission but lack KMS Decrypt permission, or the key policy/grant may not authorise the role. Inspect bucket policy, IAM policy, key policy, grants, key ARN and caller identity.

### Question 5: Does encrypting a RAG document mean every user can safely search it?

**Answer:** No. Encryption protects data at rest and in transit, but it does not enforce per-user visibility after the application decrypts and retrieves content. The retrieval system must apply tenant and user authorisation filters before supplying context to the LLM.

## F. Quick revision

- KMS manages encryption keys.
- SSE-KMS adds key-policy and audit controls.
- Envelope encryption protects large data efficiently.
- Key policy is central to key access.
- Encryption is not a substitute for application-level authorisation.
- **Takeaway:** encrypt RAG data, but also enforce who is allowed to retrieve each document.

**Next:** [10 — Amazon Bedrock architecture](10-bedrock-architecture.md)

## References

- [AWS KMS Developer Guide](https://docs.aws.amazon.com/kms/latest/developerguide/overview.html)
- [KMS key policies](https://docs.aws.amazon.com/kms/latest/developerguide/key-policies.html)
- [S3 SSE-KMS](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html)

## G. Key governance for production AI systems

### 1. Separate key administration from data use

A security or platform team can administer the KMS key policy while application roles receive only the required cryptographic operations. This separation reduces the risk that a compromised application can change key policy or disable the key.

### 2. Encryption context

Some KMS operations support an encryption context: non-secret key/value data that is cryptographically bound to the encrypted operation. It can be used in policy conditions and must be supplied consistently for decryption. Never put passwords, tokens, personal data or other secrets in encryption context because it is not encrypted as a secret field.

### 3. Grants and service integrations

AWS services may use KMS grants to perform operations on behalf of a principal. A KMS AccessDenied investigation should consider the caller role, key policy, IAM permission, grants, service integration and encryption context.

### 4. Key rotation is not re-encryption

Automatic rotation changes key material used by the logical KMS key. KMS can continue to decrypt ciphertext created under older backing material for that key. Rotating a key does not automatically rewrite every object, database record or backup under a new key ARN. If policy requires re-encryption under another key, plan a separate data migration.

### 5. Key deletion and availability

Disabling a key or scheduling its deletion can make dependent data inaccessible. Key lifecycle events should be controlled, audited and tested. Before deleting a key, identify every bucket, database, secret, backup, snapshot and application payload that depends on it.

## H. KMS troubleshooting and common mistakes

| Symptom | Possible cause | Check |
|---|---|---|
| S3 write fails with KMS error | GenerateDataKey not permitted | IAM permission, key policy and bucket encryption setting |
| S3 read fails | Decrypt not permitted | Caller role, key policy, grants and object key ARN |
| Works for admin but not app | Admin has broader key access | Runtime role and key policy |
| Decrypt fails with context | Encryption context differs | Original context values and exact matching |
| Historical data unavailable | Key disabled/deleted or wrong key | Key state, aliases, key ARN and lifecycle |
| Unexpected KMS calls/cost | High request volume or poor application pattern | Service metrics, request patterns and caching where applicable |

### Mini scenario: protect a RAG bucket

Use a customer-managed key for the bucket when key-level separation, audit and control are required. Grant upload roles the encryption operations they need and query/ingestion roles only the decryption operations required. Keep key administration separate. Test both upload and read paths using the actual workload role before production.

**Reminder:** encryption at rest does not enforce document-level access in a RAG retriever. Keep tenant/user authorisation checks in the application and retrieval layer.
