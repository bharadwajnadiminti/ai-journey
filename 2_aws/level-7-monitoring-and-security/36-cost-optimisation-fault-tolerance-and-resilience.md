# Topic 36: Cost Optimisation, Fault Tolerance and Resilience

> Level 7 — Monitoring and Security · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

Cost optimisation balances performance, reliability and spend. Fault tolerance limits the impact of failures; resilience includes detection, recovery and graceful degradation.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Cost Optimisation, Fault Tolerance and Resilience]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Do not retry every failure indefinitely. Retry transient failures only, cap attempts and use jitter. Track cost per successful task, including model tokens, retrieval, compute, storage and observability.

## 3. AI Engineering use case

A RAG API controls token budgets, caches repeated retrieval, queues bulk ingestion and scales workers by backlog. If Bedrock is throttled, it uses bounded retries and controlled fallback.

## 4. Production considerations

Do not retry every failure indefinitely. Retry transient failures only, cap attempts and use jitter. Track cost per successful task, including model tokens, retrieval, compute, storage and observability.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** Why backoff with jitter?

**Answer:** Reduce synchronised retries during outages.

**Question 2:** What is a circuit breaker?

**Answer:** Temporarily stops calls to a failing dependency.

**Question 3:** How measure AI cost?

**Answer:** Cost per request/task across all components.

## 7. Quick revision

- **Core idea:** Cost Optimisation, Fault Tolerance and Resilience solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** A RAG API controls token budgets, caches repeated retrieval, queues bulk ingestion and scales workers by backlog. If Bedrock is throttled, it uses bounded retries and controlled fallback.
- **Production takeaway:** Do not retry every failure indefinitely. Retry transient failures only, cap attempts and use jitter. Track cost per successful task, including model tokens, retrieval, compute, storage and observability.
- **Next topic:** Topic 37: Enterprise RAG Architecture.

## 8. References

- https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html
