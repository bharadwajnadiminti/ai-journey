# Topic 5 - Exercise 1: The right index
#
# 1. Run OpenSearch and PostgreSQL with pgvector locally in containers. 100,000 vectors with 256 dimensions.
# 2. Compute the exact neighbours for 200 questions. That's your truth.
# 3. HNSW in both. Change m, ef_construction and ef_search. Measure recall@10 and p95 for each combination.
# 4. With a filter that only matches 1% of the rows: what happens to recall and duration?
# 5. Duration for loading, size on disk, memory.
# 6. In ex1.md: a diagram of recall against duration, and the costs per month of both on AWS for this amount.

# Write your code below
