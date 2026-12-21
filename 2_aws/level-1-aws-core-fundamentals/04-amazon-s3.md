# Topic 4: Amazon S3

> Level 1 — AWS Core Fundamentals · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

S3 is durable object storage for documents, datasets, logs, model artefacts and backups. It stores objects in buckets; it is not a relational database or a traditional block device.

## 2. Architecture and important concepts

![S3 event notification reference architecture](https://docs.aws.amazon.com/images/prescriptive-guidance/latest/patterns/images/pattern-img/cf6c1804-8c41-46f1-9f17-ff361708c595/images/760cf4c0-0cb3-48d1-92ae-1cf0fa8ae076.png)

*Source: [AWS Prescriptive Guidance — S3 event notifications](https://docs.aws.amazon.com/prescriptive-guidance/latest/patterns/subscribe-a-lambda-function-to-event-notifications-from-s3-buckets-in-different-aws-regions.html).*

```mermaid
flowchart LR
  A[Request or event] --> B[Amazon S3]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Track object versions and make event consumers idempotent because S3 notifications are at-least-once. Separate raw, processed and quarantine prefixes. Use lifecycle rules and retention policies deliberately.

## 3. AI Engineering use case

AI use case: users upload PDFs to S3; an event triggers parsing, chunking, embedding and vector indexing. S3 remains the source of truth, while vector records are derived data.

## 4. Production considerations

Track object versions and make event consumers idempotent because S3 notifications are at-least-once. Separate raw, processed and quarantine prefixes. Use lifecycle rules and retention policies deliberately.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** Why S3 rather than EBS for RAG files?

**Answer:** S3 is durable object storage decoupled from compute.

**Question 2:** Are S3 events exactly once?

**Answer:** No, delivery is at least once; consumers must handle duplicates.

**Question 3:** Does SSE-KMS enforce tenant-level retrieval access?

**Answer:** No, application authorisation and retrieval filters are still required.

## 7. Quick revision

- **Core idea:** Amazon S3 solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** AI use case: users upload PDFs to S3; an event triggers parsing, chunking, embedding and vector indexing. S3 remains the source of truth, while vector records are derived data.
- **Production takeaway:** Track object versions and make event consumers idempotent because S3 notifications are at-least-once. Separate raw, processed and quarantine prefixes. Use lifecycle rules and retention policies deliberately.
- **Next topic:** Topic 5: Amazon VPC.

## 8. References

- https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html
- https://docs.aws.amazon.com/AmazonS3/latest/userguide/EventNotifications.html
