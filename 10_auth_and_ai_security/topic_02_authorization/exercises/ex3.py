# Topic 2 - Exercise 3: All the other places
#
# 1. Take your RAG application, or build a small one: search, cache for answers, files, a queue for uploads,
#    memory, traces.
# 2. In ex3.md: for each place, how a tenant could see the data of another.
# 3. One function each for the cache key, file path and search filter that doesn't work without a tenant.
# 4. A canary per tenant ("CANARY-ACME"). A test goes through all functions as the other tenant and searches for it.
# 5. Fair processing: tenant A uploads 500 files, tenant B one. B has to be finished within the first 3 jobs.
# 6. delete_tenant(tenant) with a report of what was deleted where, and a check that nothing is left.

# Write your code below
