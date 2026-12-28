# Topic 2 - Exercise 3: Pages that don't jump
#
# 1. GET /messages?limit=&cursor= : newest first, sorted by (created_at, id).
# 2. The answer contains items and next_cursor (null on the last page).
# 3. Fill in 1,000 messages. Every 10 have the same time.
# 4. Test: walk through all pages with limit 7. Every message appears exactly once.
# 5. Test: insert a new message after every page. Still, none of the old ones is missing or appears twice.
# 6. Do 5 with an offset as well, and count how many appear twice.
# 7. A damaged cursor gives 400, not 500.

# Write your code below
