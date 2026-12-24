# Topic 24 - Exercise 3: Which documents have to be read again?
#
# What to do:
#   1. Dates come in three forms: 2026-02-01, 01/02/2026 (day first) and 1 Feb 2026. Write parse_date(text) for all three.
#   2. An unknown form raises a ValueError that contains the text.
#   3. Print the documents that are older than 180 days on the given day, the oldest first, with their age in days.
#
# Hints:
#   - Try the formats one after the other in a loop, with strptime in a try block.
#
# You're done when:
#   - vpn.pdf and leave.pdf are listed, in this order.

from datetime import date

today = date(2026, 9, 1)
documents = {
    "leave.pdf": "2026-02-01",
    "vpn.pdf": "15/11/2025",
    "faq.pdf": "1 Aug 2026",
}

# Write your code below
