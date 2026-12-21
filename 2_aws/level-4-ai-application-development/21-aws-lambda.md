# Topic 21: AWS Lambda

> Level 4 — AI Application Development · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

Lambda runs code in response to events without managing servers. It suits short-lived event-driven tasks and API backends within runtime, memory, timeout and concurrency limits.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[AWS Lambda]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Keep handlers idempotent, use queues for buffering and design around retries and timeouts. Lambda is not ideal for every long-running or GPU-heavy task.

## 3. AI Engineering use case

An S3 upload event invokes Lambda to validate metadata, write a job record and dispatch heavier parsing/embedding to a queue or container worker.

## 4. Production considerations

Keep handlers idempotent, use queues for buffering and design around retries and timeouts. Lambda is not ideal for every long-running or GPU-heavy task.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** Why SQS with Lambda?

**Answer:** Buffer spikes, decouple producers and control retries.

**Question 2:** What is cold start?

**Answer:** Initialisation overhead for a new execution environment.

**Question 3:** How avoid duplicates?

**Answer:** Idempotency keys and durable state.

## 7. Quick revision

- **Core idea:** AWS Lambda solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** An S3 upload event invokes Lambda to validate metadata, write a job record and dispatch heavier parsing/embedding to a queue or container worker.
- **Production takeaway:** Keep handlers idempotent, use queues for buffering and design around retries and timeouts. Lambda is not ideal for every long-running or GPU-heavy task.
- **Next topic:** Topic 22: Amazon API Gateway.

## 8. References

- https://docs.aws.amazon.com/lambda/latest/dg/welcome.html
