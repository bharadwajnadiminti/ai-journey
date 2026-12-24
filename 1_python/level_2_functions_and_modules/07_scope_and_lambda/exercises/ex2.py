# Topic 07 - Exercise 2: Rank the search results
#
# What to do:
#   1. Sort the hits by score, the highest first.
#   2. Sort by source name, and within the same source by score with the highest first.
#   3. Print the newest document with max and a lambda.
#   4. Print the hits that have a score of at least 0.8, sorted by date.
#
# Hints:
#   - key may return a tuple. A minus sign turns the order of a number around.
#   - Dates written as year-month-day sort correctly as text.
#
# You're done when:
#   - In part 2, the order is faq 0.70, hr 0.92, hr 0.81, it 0.88.

hits = [
    {"source": "hr", "score": 0.81, "date": "2026-03-01"},
    {"source": "it", "score": 0.88, "date": "2025-11-20"},
    {"source": "hr", "score": 0.92, "date": "2024-07-15"},
    {"source": "faq", "score": 0.70, "date": "2026-05-09"},
]

# Write your code below
