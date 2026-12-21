# Topic 14: Bedrock Agents

> Level 2 — AWS Generative AI Services · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

Bedrock Agents orchestrate models with instructions, action groups and optional knowledge bases to complete multi-step tasks.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Bedrock Agents]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Agents are not a replacement for deterministic business logic. Tool calls can fail, repeat or produce unsafe side effects. Design idempotent APIs, validate inputs and bound agent steps.

## 3. AI Engineering use case

An IT agent looks up a ticket, queries a knowledge base and creates an approved ticket update. Sensitive operations should require backend validation and approval.

## 4. Production considerations

Agents are not a replacement for deterministic business logic. Tool calls can fail, repeat or produce unsafe side effects. Design idempotent APIs, validate inputs and bound agent steps.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** What is an action group?

**Answer:** Actions exposed through an API schema and executor.

**Question 2:** How prevent unsafe actions?

**Answer:** Backend authorisation, validation, idempotency and approval.

**Question 3:** When use a fixed workflow?

**Answer:** When steps are predictable and deterministic.

## 7. Quick revision

- **Core idea:** Bedrock Agents solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** An IT agent looks up a ticket, queries a knowledge base and creates an approved ticket update. Sensitive operations should require backend validation and approval.
- **Production takeaway:** Agents are not a replacement for deterministic business logic. Tool calls can fail, repeat or produce unsafe side effects. Design idempotent APIs, validate inputs and bound agent steps.
- **Next topic:** Topic 15: Bedrock Guardrails.

## 8. References

- https://docs.aws.amazon.com/bedrock/latest/userguide/agents.html
