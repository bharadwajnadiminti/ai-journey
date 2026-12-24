# Topic 24 - Exercise 2: How old is it?
#
# What to do:
#   1. Write age_text(moment, now), which returns "just now", "5 minutes ago", "3 hours ago" or "2 days ago".
#   2. It pays attention to one and many: "1 hour ago", "2 hours ago".
#   3. A moment in the future gives a ValueError, and so does a value without a time zone.
#   4. Test it with at least 6 fixed pairs. Never use the real current time in the tests.
#
# Hints:
#   - (now - moment).total_seconds()
#   - moment.tzinfo is None means naive.
#
# You're done when:
#   - 59 seconds give "just now", 60 give "1 minute ago", and 86,400 give "1 day ago".

# Write your code below
