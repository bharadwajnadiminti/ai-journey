# Topic 10: Amazon Bedrock Architecture and Foundation Models

> Level 2 — AWS Generative AI Services · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

Bedrock is a managed service for building generative AI applications using supported foundation models through AWS APIs. It abstracts model-hosting infrastructure and provides model invocation, embeddings and related capabilities.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Amazon Bedrock Architecture and Foundation Models]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Model choice depends on task quality, latency, context size, modality, Region availability, throughput and cost. Bedrock does not remove application-level security or RAG access controls.

## 3. AI Engineering use case

A support assistant calls a Bedrock model from FastAPI, retrieves policy context from a vector store and returns grounded answers. The application still owns retrieval, authorisation, prompts, safety and observability.

## 4. Production considerations

Model choice depends on task quality, latency, context size, modality, Region availability, throughput and cost. Bedrock does not remove application-level security or RAG access controls.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** What does Bedrock manage?

**Answer:** Managed access to supported foundation models and related capabilities.

**Question 2:** How select a model?

**Answer:** Evaluate quality, latency, context, modality, availability and cost.

**Question 3:** Does Bedrock guarantee grounded answers?

**Answer:** No; retrieval and evaluation remain necessary.

## 7. Quick revision

- **Core idea:** Amazon Bedrock Architecture and Foundation Models solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** A support assistant calls a Bedrock model from FastAPI, retrieves policy context from a vector store and returns grounded answers. The application still owns retrieval, authorisation, prompts, safety and observability.
- **Production takeaway:** Model choice depends on task quality, latency, context size, modality, Region availability, throughput and cost. Bedrock does not remove application-level security or RAG access controls.
- **Next topic:** Topic 11: Bedrock Model Access and APIs – Converse API and InvokeModel API.

## 8. References

- https://docs.aws.amazon.com/bedrock/latest/userguide/what-is-bedrock.html
- https://docs.aws.amazon.com/bedrock/latest/userguide/models-supported.html
