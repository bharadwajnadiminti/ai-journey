# Topic 8: AWS Secrets Manager

> Level 1 — AWS Core Fundamentals · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

Secrets Manager stores, encrypts, retrieves and can rotate secrets such as database credentials and external provider API keys.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[AWS Secrets Manager]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Use separate secrets by environment and consumer. Cache with a bounded refresh policy; ensure connection pools recover after rotation. Do not log secret values. Grant GetSecretValue on exact secret ARNs.

## 3. AI Engineering use case

AI use case: a FastAPI service retrieves a third-party model-provider key or database password using its task role. Bedrock normally uses IAM credentials, not a static API key.

## 4. Production considerations

Use separate secrets by environment and consumer. Cache with a bounded refresh policy; ensure connection pools recover after rotation. Do not log secret values. Grant GetSecretValue on exact secret ARNs.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** Should Bedrock credentials be stored in Secrets Manager?

**Answer:** Usually no; use IAM roles.

**Question 2:** Why cache secrets?

**Answer:** To reduce latency/API calls while retaining refresh.

**Question 3:** What can fail after rotation?

**Answer:** Long-lived connections or processes that never refresh credentials.

## 7. Quick revision

- **Core idea:** AWS Secrets Manager solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** AI use case: a FastAPI service retrieves a third-party model-provider key or database password using its task role. Bedrock normally uses IAM credentials, not a static API key.
- **Production takeaway:** Use separate secrets by environment and consumer. Cache with a bounded refresh policy; ensure connection pools recover after rotation. Do not log secret values. Grant GetSecretValue on exact secret ARNs.
- **Next topic:** Topic 9: AWS KMS.

## 8. References

- https://docs.aws.amazon.com/secretsmanager/latest/userguide/intro.html
