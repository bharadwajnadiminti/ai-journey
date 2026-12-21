# Topic 20: Production RAG Architecture

> Level 3 — Vector Databases and RAG on AWS · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

Production RAG combines secure ingestion, chunking, embeddings, lexical/vector retrieval, reranking, context construction, generation, citations and evaluation.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Production RAG Architecture]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** RAG quality depends on source quality, chunking, retrieval and access control—not only the LLM. Make ingestion idempotent, propagate updates/deletions and evaluate retrieval and generation separately.

## 3. AI Engineering use case

An enterprise assistant answers from approved documents while respecting tenant, role and document-level permissions. Retrieval must never return a chunk the caller cannot access.

## 4. Production considerations

RAG quality depends on source quality, chunking, retrieval and access control—not only the LLM. Make ingestion idempotent, propagate updates/deletions and evaluate retrieval and generation separately.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** Why filter before generation?

**Answer:** Prevent unauthorised context entering the prompt.

**Question 2:** How reduce hallucinations?

**Answer:** Improve retrieval, constrain context, cite sources and evaluate.

**Question 3:** How handle deletion?

**Answer:** Remove/deactivate derived chunks and verify stale results are gone.

## 7. Quick revision

- **Core idea:** Production RAG Architecture solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** An enterprise assistant answers from approved documents while respecting tenant, role and document-level permissions. Retrieval must never return a chunk the caller cannot access.
- **Production takeaway:** RAG quality depends on source quality, chunking, retrieval and access control—not only the LLM. Make ingestion idempotent, propagate updates/deletions and evaluate retrieval and generation separately.
- **Next topic:** Topic 21: AWS Lambda.

## 8. References

- https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base.html
- https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/generative-ai-lens.html
