# Topic 13: Bedrock Knowledge Bases

> Level 2 — AWS Generative AI Services · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

Knowledge Bases for Bedrock is a managed RAG capability that connects data sources, performs ingestion and retrieval, and can augment generation with retrieved context.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Bedrock Knowledge Bases]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Managed ingestion accelerates development but does not remove data lifecycle, tenant isolation, retrieval evaluation or source-permission design. Validate chunking, metadata filters, sync and deletion behaviour.

## 3. AI Engineering use case

A policy assistant syncs S3 documents, creates chunks and embeddings, stores vectors in a supported backend and retrieves relevant passages with citations.

## 4. Production considerations

Managed ingestion accelerates development but does not remove data lifecycle, tenant isolation, retrieval evaluation or source-permission design. Validate chunking, metadata filters, sync and deletion behaviour.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** What does Knowledge Bases automate?

**Answer:** Much of ingestion, embedding, storage integration and retrieval.

**Question 2:** Does it guarantee correctness?

**Answer:** No.

**Question 3:** How isolate tenants?

**Answer:** Enforce tenant-scoped ingestion and retrieval filters in a trusted backend.

## 7. Quick revision

- **Core idea:** Bedrock Knowledge Bases solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** A policy assistant syncs S3 documents, creates chunks and embeddings, stores vectors in a supported backend and retrieves relevant passages with citations.
- **Production takeaway:** Managed ingestion accelerates development but does not remove data lifecycle, tenant isolation, retrieval evaluation or source-permission design. Validate chunking, metadata filters, sync and deletion behaviour.
- **Next topic:** Topic 14: Bedrock Agents.

## 8. References

- https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base.html
