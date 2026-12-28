# Topic 5 - Exercise 4: Keeping the index fresh
#
# 1. Sources: a folder that plays the part of S3. Events for new, changed and deleted.
# 2. Only recompute what's changed. Deleted ones disappear from the search within a minute.
# 3. Permissions come along and also change without the text changing.
# 4. A broken document doesn't stop the others. It lands in a list with the reason.
# 5. A comparison every night: source against index. It finds and repairs 5 differences that you build in.
# 6. Metrics: age of the oldest unprocessed change, failures, costs per 1,000 documents.

# Write your code below
