# Topic 24: Amazon SQS, SNS and EventBridge

> Level 4 — AI Application Development · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

SQS is a durable queue; SNS is pub/sub fan-out; EventBridge routes events using patterns to targets. They solve different decoupling and routing needs.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Amazon SQS, SNS and EventBridge]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Use SQS for buffering/competing consumers, SNS for fan-out, EventBridge for event routing. Delivery can be duplicated; consumers must be idempotent.

## 3. AI Engineering use case

A document upload event can reach SQS; independent consumers process ingestion, audit and notification. Queues buffer bursts and isolate failures.

## 4. Production considerations

Use SQS for buffering/competing consumers, SNS for fan-out, EventBridge for event routing. Delivery can be duplicated; consumers must be idempotent.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** SQS vs SNS?

**Answer:** Queue buffering/work distribution vs pub/sub fan-out.

**Question 2:** Why DLQ?

**Answer:** Isolate repeatedly failing messages.

**Question 3:** Why idempotent consumers?

**Answer:** Retries and at-least-once delivery can duplicate events.

## 7. Quick revision

- **Core idea:** Amazon SQS, SNS and EventBridge solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** A document upload event can reach SQS; independent consumers process ingestion, audit and notification. Queues buffer bursts and isolate failures.
- **Production takeaway:** Use SQS for buffering/competing consumers, SNS for fan-out, EventBridge for event routing. Delivery can be duplicated; consumers must be idempotent.
- **Next topic:** Topic 25: AWS Step Functions and AWS AppConfig.

## 8. References

- https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/welcome.html
- https://docs.aws.amazon.com/sns/latest/dg/welcome.html
- https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-what-is.html
