# Topic 17: Amazon OpenSearch and Vector Engine

> Level 3 — Vector Databases and RAG on AWS · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

OpenSearch is a managed search and analytics service. Its vector engine stores embeddings and supports nearest-neighbour retrieval alongside text search and filtering.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Amazon OpenSearch and Vector Engine]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Tune vector dimensions, similarity, k, HNSW parameters, shards and replicas against recall, latency, memory and cost. Benchmark with representative queries.

## 3. AI Engineering use case

A RAG index stores chunks, embeddings and metadata. Query vectors retrieve semantically similar chunks; metadata filters constrain results to the caller's tenant and permissions.

## 4. Production considerations

Tune vector dimensions, similarity, k, HNSW parameters, shards and replicas against recall, latency, memory and cost. Benchmark with representative queries.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** What is ANN?

**Answer:** Approximate nearest-neighbour search trades some exactness for scalable low latency.

**Question 2:** Why metadata filters?

**Answer:** Restrict by tenant, permissions, document status or source.

**Question 3:** How evaluate?

**Answer:** Recall@k, precision@k, latency and throughput.

## 7. Quick revision

- **Core idea:** Amazon OpenSearch and Vector Engine solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** A RAG index stores chunks, embeddings and metadata. Query vectors retrieve semantically similar chunks; metadata filters constrain results to the caller's tenant and permissions.
- **Production takeaway:** Tune vector dimensions, similarity, k, HNSW parameters, shards and replicas against recall, latency, memory and cost. Benchmark with representative queries.
- **Next topic:** Topic 18: Aurora PostgreSQL and pgvector.

## 8. References

- https://docs.aws.amazon.com/opensearch-service/latest/developerguide/knn.html
