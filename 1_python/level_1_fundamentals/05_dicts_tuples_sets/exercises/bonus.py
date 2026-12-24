# Topic 05 - Bonus: Merge the results of two searches
#
# What to do:
#   1. Keyword search and vector search each return a list of document names, best first.
#   2. Every document gets 1 / (60 + position) points per list, with positions starting at 1. If it's in both lists, add the points.
#   3. Print the documents with their points, best first, with 5 decimal places.
#   4. This method is called reciprocal rank fusion, and it's used in real hybrid search. Explain in a comment why a document that's in both lists wins.
#
# Hints:
#   - points[name] = points.get(name, 0) + ...
#   - enumerate(results, start=1) gives you the position.
#   - sorted(points, key=points.get, reverse=True)
#
# You're done when:
#   - b.pdf is in first place with 0.03252.

keyword_results = ["a.pdf", "b.pdf", "c.pdf"]
vector_results = ["b.pdf", "d.pdf", "a.pdf"]

# Write your code below
