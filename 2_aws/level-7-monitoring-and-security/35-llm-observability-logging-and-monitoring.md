# Topic 35: LLM Observability, Logging and Monitoring

> Level 7 — Monitoring and Security · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

LLM observability measures service health and AI-specific behaviour: model latency, token usage, retrieval quality, tool calls, safety outcomes and groundedness.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[LLM Observability, Logging and Monitoring]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** A low API latency does not prove a good answer. Separate retrieval, generation and user outcome metrics. Use redacted traces and offline/online evaluation.

## 3. AI Engineering use case

Capture trace ID, model/version, prompt version, retrieval candidate IDs, token counts, per-stage latency and outcome ratings while minimising sensitive content retention.

## 4. Production considerations

A low API latency does not prove a good answer. Separate retrieval, generation and user outcome metrics. Use redacted traces and offline/online evaluation.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** What is unique about LLM observability?

**Answer:** Model, token, retrieval, tool and answer-quality signals.

**Question 2:** Why track time-to-first-token?

**Answer:** Perceived streaming responsiveness.

**Question 3:** Avoid sensitive exposure?

**Answer:** Redaction, metadata-first traces, access control and retention limits.

## 7. Quick revision

- **Core idea:** LLM Observability, Logging and Monitoring solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** Capture trace ID, model/version, prompt version, retrieval candidate IDs, token counts, per-stage latency and outcome ratings while minimising sensitive content retention.
- **Production takeaway:** A low API latency does not prove a good answer. Separate retrieval, generation and user outcome metrics. Use redacted traces and offline/online evaluation.
- **Next topic:** Topic 36: Cost Optimisation, Fault Tolerance and Resilience.

## 8. References

- https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/observability.html
