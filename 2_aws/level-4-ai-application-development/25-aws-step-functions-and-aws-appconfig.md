# Topic 25: AWS Step Functions and AWS AppConfig

> Level 4 — AI Application Development · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

Step Functions orchestrates multi-step workflows with state, retries, branching and parallel execution. AppConfig manages dynamic application configuration and feature flags.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[AWS Step Functions and AWS AppConfig]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Use Step Functions for explicit workflow state rather than burying it in one Lambda. AppConfig is for non-secret configuration; Secrets Manager is for credentials.

## 3. AI Engineering use case

A document pipeline runs extraction, moderation, chunking, embedding and indexing with retries. AppConfig gradually rolls out a new chunking strategy or model configuration.

## 4. Production considerations

Use Step Functions for explicit workflow state rather than burying it in one Lambda. AppConfig is for non-secret configuration; Secrets Manager is for credentials.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** Why Step Functions over one Lambda?

**Answer:** Durable orchestration, retries and visibility.

**Question 2:** AppConfig vs Secrets Manager?

**Answer:** Dynamic non-secret config vs sensitive credentials.

**Question 3:** Reliable workflow?

**Answer:** Idempotent steps, bounded retries and catch paths.

## 7. Quick revision

- **Core idea:** AWS Step Functions and AWS AppConfig solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** A document pipeline runs extraction, moderation, chunking, embedding and indexing with retries. AppConfig gradually rolls out a new chunking strategy or model configuration.
- **Production takeaway:** Use Step Functions for explicit workflow state rather than burying it in one Lambda. AppConfig is for non-secret configuration; Secrets Manager is for credentials.
- **Next topic:** Topic 26: Docker and Amazon ECR.

## 8. References

- https://docs.aws.amazon.com/step-functions/latest/dg/welcome.html
- https://docs.aws.amazon.com/appconfig/latest/userguide/what-is-appconfig.html
