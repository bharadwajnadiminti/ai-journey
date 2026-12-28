# Topic 3 - Exercise 2: Load it, twice
#
# 1. Table articles: source_id as the key, title, body, content_hash, updated_at, embedded_at.
# 2. load(conn, articles) -> dict with inserted, updated, unchanged
#      - an upsert that never replaces a newer version with an older one
#      - embedded_at is set to NULL if and only if the CONTENT has changed (compare the hash)
# 3. Run the pipeline twice in a row. The second time, everything has to be unchanged.
# 4. Load the two versions of article 1 in the wrong order. The newer one has to win.
# 5. Remove article 6 from the source. Write sync_deleted(conn, current_ids), which removes it from
#    the table, but refuses if more than 20 percent would be deleted at once.
#    Why is this protection useful?

# Write your code below
