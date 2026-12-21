# Topic 18: Aurora PostgreSQL and pgvector

> Level 3 — Vector Databases and RAG on AWS · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

Aurora PostgreSQL is a managed relational database compatible with PostgreSQL. pgvector stores and searches vector embeddings alongside relational data.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Aurora PostgreSQL and pgvector]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Choose pgvector when relational joins and transactions matter and vector scale fits. Benchmark index maintenance, query plans, concurrent connections and memory.

## 3. AI Engineering use case

A RAG application can store users, document metadata, ACLs and embeddings in PostgreSQL, using SQL joins and vector similarity search.

## 4. Production considerations

Choose pgvector when relational joins and transactions matter and vector scale fits. Benchmark index maintenance, query plans, concurrent connections and memory.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** When pgvector over OpenSearch?

**Answer:** When relational data/SQL joins are central and vector scale fits.

**Question 2:** What do HNSW/IVFFlat provide?

**Answer:** Approximate vector indexes with different build/memory/recall trade-offs.

**Question 3:** Why connection pools?

**Answer:** Control connection overhead and avoid exhausting connections.

## 7. Quick revision

- **Core idea:** Aurora PostgreSQL and pgvector solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** A RAG application can store users, document metadata, ACLs and embeddings in PostgreSQL, using SQL joins and vector similarity search.
- **Production takeaway:** Choose pgvector when relational joins and transactions matter and vector scale fits. Benchmark index maintenance, query plans, concurrent connections and memory.
- **Next topic:** Topic 19: Embeddings, Semantic Search, Hybrid Search and Reranking.

## 8. References

- https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/CHAP_AuroraPostgreSQL.html
- https://github.com/pgvector/pgvector
