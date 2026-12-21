# Topic 39: Multi-Tenant AI Applications and Asynchronous Processing

> Level 8 — Production AI Architecture · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

Multi-tenancy serves multiple organisations while isolating data, configuration, quotas and operations. Asynchronous processing handles tasks that should not block an interactive request.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Multi-Tenant AI Applications and Asynchronous Processing]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Isolation can be logical metadata filtering, schema/index-level or account-level. Never rely only on tenant ID supplied by the browser; derive it from authenticated identity.

## 3. AI Engineering use case

A SaaS RAG platform processes large tenant documents asynchronously. Workers use validated tenant metadata from trusted job context, not arbitrary browser-supplied identifiers.

## 4. Production considerations

Isolation can be logical metadata filtering, schema/index-level or account-level. Never rely only on tenant ID supplied by the browser; derive it from authenticated identity.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** Avoid cache leakage?

**Answer:** Include tenant and permission scope in cache keys and re-authorise.

**Question 2:** Why async ingestion?

**Answer:** Parsing/embedding may exceed interactive latency.

**Question 3:** What is noisy neighbour?

**Answer:** One tenant consumes disproportionate shared capacity.

## 7. Quick revision

- **Core idea:** Multi-Tenant AI Applications and Asynchronous Processing solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** A SaaS RAG platform processes large tenant documents asynchronously. Workers use validated tenant metadata from trusted job context, not arbitrary browser-supplied identifiers.
- **Production takeaway:** Isolation can be logical metadata filtering, schema/index-level or account-level. Never rely only on tenant ID supplied by the browser; derive it from authenticated identity.
- **Next topic:** Topic 40: Authentication, Authorisation and CI/CD for AI Applications.

## 8. References

- https://docs.aws.amazon.com/wellarchitected/latest/saas-lens/welcome.html
- https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/welcome.html
