# Topic 42: Enterprise AI System Design Capstone

> Level 8 — Production AI Architecture · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

The capstone combines identity, networking, ingestion, retrieval, inference, orchestration, observability, governance and resilience into one production AI system.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Enterprise AI System Design Capstone]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Start from requirements: users, data sensitivity, traffic, latency, quality, availability, RTO/RPO and budget. Choose the simplest architecture that meets them.

## 3. AI Engineering use case

Design a multi-tenant knowledge assistant that ingests PDFs/web content, cites sources, uses Bedrock, enforces document ACLs and meets defined latency, availability and cost targets.

## 4. Production considerations

Start from requirements: users, data sensitivity, traffic, latency, quality, availability, RTO/RPO and budget. Choose the simplest architecture that meets them.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** How begin system design?

**Answer:** Define functional/non-functional requirements, users, data, scale, latency, quality, security and budget.

**Question 2:** Most important RAG security boundary?

**Answer:** Trusted backend authorisation before context construction.

**Question 3:** Prove production readiness?

**Answer:** Tests, SLOs, observability, threat model, failure handling, deployment and recovery evidence.

## 7. Quick revision

- **Core idea:** Enterprise AI System Design Capstone solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** Design a multi-tenant knowledge assistant that ingests PDFs/web content, cites sources, uses Bedrock, enforces document ACLs and meets defined latency, availability and cost targets.
- **Production takeaway:** Start from requirements: users, data sensitivity, traffic, latency, quality, availability, RTO/RPO and budget. Choose the simplest architecture that meets them.
- **Next topic:** Learning path complete — review the capstone and practise full system design..

## 8. References

- https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html
- https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/generative-ai-lens.html
