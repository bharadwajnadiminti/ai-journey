# Topic 15: Bedrock Guardrails

> Level 2 — AWS Generative AI Services · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

Guardrails provides configurable controls to detect/filter selected harmful content, denied topics, sensitive information and prompt attacks for supported workflows.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Bedrock Guardrails]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Guardrails are one safety layer, not a security boundary. Test false positives/negatives; they do not replace authorisation or secure retrieval.

## 3. AI Engineering use case

A customer-facing assistant applies guardrails to input/output while the application separately enforces tenant permissions, business rules and data access.

## 4. Production considerations

Guardrails are one safety layer, not a security boundary. Test false positives/negatives; they do not replace authorisation or secure retrieval.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** Do Guardrails replace IAM?

**Answer:** No.

**Question 2:** Can they guarantee zero unsafe output?

**Answer:** No; defence in depth and evaluation are needed.

**Question 3:** What prevents cross-tenant leakage?

**Answer:** Backend authorisation and tenant-scoped retrieval.

## 7. Quick revision

- **Core idea:** Bedrock Guardrails solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** A customer-facing assistant applies guardrails to input/output while the application separately enforces tenant permissions, business rules and data access.
- **Production takeaway:** Guardrails are one safety layer, not a security boundary. Test false positives/negatives; they do not replace authorisation or secure retrieval.
- **Next topic:** Topic 16: Model Evaluation and Fine-tuning.

## 8. References

- https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html
