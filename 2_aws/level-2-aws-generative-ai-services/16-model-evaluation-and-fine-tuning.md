# Topic 16: Model Evaluation and Fine-tuning

> Level 2 — AWS Generative AI Services · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

Evaluation measures whether a model/application meets task requirements. Fine-tuning updates model behaviour using curated examples; RAG supplies external context at inference time.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Model Evaluation and Fine-tuning]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Keep golden evaluation data separate from training data. Track model, prompt, retrieval and dataset versions. Fine-tuning does not automatically add current factual knowledge.

## 3. AI Engineering use case

Evaluate candidate models on representative questions for factuality, relevance, refusal behaviour, latency and cost. Fine-tune only when prompt/RAG improvements do not solve a repeatable behaviour gap.

## 4. Production considerations

Keep golden evaluation data separate from training data. Track model, prompt, retrieval and dataset versions. Fine-tuning does not automatically add current factual knowledge.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** RAG or fine-tuning?

**Answer:** RAG for changing external knowledge; fine-tuning for stable behaviour/style.

**Question 2:** Why golden datasets?

**Answer:** Repeatable regression measurement.

**Question 3:** What metrics matter?

**Answer:** Quality, groundedness, safety, latency, throughput and cost.

## 7. Quick revision

- **Core idea:** Model Evaluation and Fine-tuning solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** Evaluate candidate models on representative questions for factuality, relevance, refusal behaviour, latency and cost. Fine-tune only when prompt/RAG improvements do not solve a repeatable behaviour gap.
- **Production takeaway:** Keep golden evaluation data separate from training data. Track model, prompt, retrieval and dataset versions. Fine-tuning does not automatically add current factual knowledge.
- **Next topic:** Topic 17: Amazon OpenSearch and Vector Engine.

## 8. References

- https://docs.aws.amazon.com/bedrock/latest/userguide/model-evaluation.html
- https://docs.aws.amazon.com/bedrock/latest/userguide/custom-models.html
