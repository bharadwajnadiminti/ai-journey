# Topic 19: Embeddings, Semantic Search, Hybrid Search and Reranking

> Level 3 — Vector Databases and RAG on AWS · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

Embeddings enable semantic similarity. Hybrid search combines lexical matching such as BM25 with vector retrieval. Reranking uses a stronger relevance model to reorder an initial candidate set.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Embeddings, Semantic Search, Hybrid Search and Reranking]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Evaluate retrieval separately using labelled query-document pairs. Tune candidate count and filters; reranking improves ordering but adds latency and cost.

## 3. AI Engineering use case

Technical documentation search benefits from lexical matching for exact error codes and vector matching for paraphrases. A reranker prioritises the best passages.

## 4. Production considerations

Evaluate retrieval separately using labelled query-document pairs. Tune candidate count and filters; reranking improves ordering but adds latency and cost.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** Why hybrid search?

**Answer:** Combines exact-term and semantic matching.

**Question 2:** What does reranking do?

**Answer:** Re-scores a candidate set for query relevance.

**Question 3:** What ranking metric?

**Answer:** nDCG or MRR, plus recall@k.

## 7. Quick revision

- **Core idea:** Embeddings, Semantic Search, Hybrid Search and Reranking solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** Technical documentation search benefits from lexical matching for exact error codes and vector matching for paraphrases. A reranker prioritises the best passages.
- **Production takeaway:** Evaluate retrieval separately using labelled query-document pairs. Tune candidate count and filters; reranking improves ordering but adds latency and cost.
- **Next topic:** Topic 20: Production RAG Architecture.

## 8. References

- https://docs.aws.amazon.com/opensearch-service/latest/developerguide/search-pipelines.html
- https://docs.aws.amazon.com/bedrock/latest/userguide/rerank.html
