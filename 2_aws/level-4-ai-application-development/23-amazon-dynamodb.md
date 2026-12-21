# Topic 23: Amazon DynamoDB

> Level 4 — AI Application Development · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

DynamoDB is a managed NoSQL key-value/document database for low-latency access at scale. Data modelling starts with access patterns and partition/sort keys.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Amazon DynamoDB]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Design keys to distribute traffic and support known queries. Avoid scans in hot paths. Use conditional writes for idempotency and optimistic concurrency.

## 3. AI Engineering use case

Store chat session metadata, job state, idempotency records, preferences or agent workflow state. Do not assume it is a vector database for every use case.

## 4. Production considerations

Design keys to distribute traffic and support known queries. Avoid scans in hot paths. Use conditional writes for idempotency and optimistic concurrency.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** Why key design?

**Answer:** It determines distribution and efficient access.

**Question 2:** When use GSI?

**Answer:** For an alternate query pattern.

**Question 3:** How implement idempotency?

**Answer:** Conditional writes using a unique request key.

## 7. Quick revision

- **Core idea:** Amazon DynamoDB solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** Store chat session metadata, job state, idempotency records, preferences or agent workflow state. Do not assume it is a vector database for every use case.
- **Production takeaway:** Design keys to distribute traffic and support known queries. Avoid scans in hot paths. Use conditional writes for idempotency and optimistic concurrency.
- **Next topic:** Topic 24: Amazon SQS, SNS and EventBridge.

## 8. References

- https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Introduction.html
