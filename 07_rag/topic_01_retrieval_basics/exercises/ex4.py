# Topic 1 - Exercise 4: Search with a real database
#
# 1. A class VectorStore with upsert(chunks), delete_document(id), search(vector, k, filters).
#    Implement it twice: Qdrant with ":memory:", and exactly with NumPy.
# 2. The same tests run against both: order, filter by department, strict filter with only 1 percent
#    fitting, replacing a document, deleting a document, an empty database.
# 3. Generate 50,000 random vectors in 100 groups. Measure search time and recall@10 compared with the
#    exact search, for three values of the search effort (hnsw_ef).
# 4. Print the table, and choose a setting for "at least 97 percent, as fast as possible".

# Write your code below
