# Topic 9: AWS KMS

> Level 1 — AWS Core Fundamentals · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

KMS creates and controls cryptographic keys. AWS services integrate with KMS for encryption at rest; applications can use KMS APIs for cryptographic operations.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[AWS KMS]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Envelope encryption encrypts data with a data key and protects that data key with a KMS key. Key policies are central to authorisation. Automatic key-material rotation does not rewrite every existing object under a different key.

## 3. AI Engineering use case

AI use case: use SSE-KMS for S3 source documents, encrypted database storage and Secrets Manager secrets. Customer-managed keys provide additional policy, audit and lifecycle control.

## 4. Production considerations

Envelope encryption encrypts data with a data key and protects that data key with a KMS key. Key policies are central to authorisation. Automatic key-material rotation does not rewrite every existing object under a different key.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** What is envelope encryption?

**Answer:** Data is encrypted with a data key and the data key is encrypted by KMS.

**Question 2:** Does key rotation rewrite old S3 objects?

**Answer:** No.

**Question 3:** Is encryption the same as authorisation?

**Answer:** No; encryption protects confidentiality, while IAM/application controls decide access.

## 7. Quick revision

- **Core idea:** AWS KMS solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** AI use case: use SSE-KMS for S3 source documents, encrypted database storage and Secrets Manager secrets. Customer-managed keys provide additional policy, audit and lifecycle control.
- **Production takeaway:** Envelope encryption encrypts data with a data key and protects that data key with a KMS key. Key policies are central to authorisation. Automatic key-material rotation does not rewrite every existing object under a different key.
- **Next topic:** Topic 10: Amazon Bedrock Architecture and Foundation Models.

## 8. References

- https://docs.aws.amazon.com/kms/latest/developerguide/concepts.html
- https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html
