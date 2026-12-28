# Topic 2 - Exercise 4: Search with permissions
#
# You need PostgreSQL with the extension pgvector (for example the Docker image
# pgvector/pgvector:pg17, or a free database at Neon or Supabase).
#
# 1. Table chunks: id, department, body, meta jsonb, embedding vector(256).
# 2. fake_embed(text) -> list[float]
#      No model needed: a vector with 256 numbers in which every word raises one position
#      (hash of the word modulo 256). Bring it to length 1. Use hashlib, not hash().
# 3. Insert at least 30 short passages from 3 departments.
# 4. search(conn, question, departments, limit=5, min_similarity=0.2) -> list[dict]
#      - filters by the allowed departments IN SQL
#      - returns body, department, similarity
#      - returns nothing if everything is below the limit
# 5. Show that a user from 'it' never gets a passage from 'hr', whatever they ask.
# 6. Create an HNSW index and look with EXPLAIN at whether it's used. With 30 rows, it probably
#    isn't. Why?
# 7. Add 20,000 generated rows and compare the hits with and without the index. Calculate the
#    recall: how many of the exact top 5 does the index find?

# Write your code below
