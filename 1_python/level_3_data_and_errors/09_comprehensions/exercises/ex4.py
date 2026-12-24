# Topic 09 - Exercise 4: Flatten and count
#
# What to do:
#   1. The search ran once for each of three questions. Make one list out of all the hits.
#   2. Build the set of all sources.
#   3. Build a dict: source to number of hits.
#   4. Build a list of (question, best source) for each question. Questions without hits get None.
#
# Hints:
#   - Two "for" in one comprehension: read them from left to right, like nested loops.
#   - max(hits, key=...) needs at least one element. Choose with if/else at the front.
#
# You're done when:
#   - hr.pdf appears 3 times, and the third question has None.

results = {
    "leave?": [("hr.pdf", 0.9), ("faq.pdf", 0.6), ("hr.pdf", 0.5)],
    "vpn?": [("it.pdf", 0.8), ("hr.pdf", 0.3)],
    "lunch?": [],
}

# Write your code below
