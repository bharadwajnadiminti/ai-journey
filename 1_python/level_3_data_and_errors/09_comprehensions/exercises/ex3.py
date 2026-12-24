# Topic 09 - Exercise 3: Build a lookup table
#
# What to do:
#   1. Build a dict by_id: document id to the whole document.
#   2. Build a dict titles: id to title, only for documents that are published.
#   3. Turn titles around: title to id.
#   4. Print the documents that the search found, in the order of found_ids. Skip ids that don't exist.
#
# Hints:
#   - {doc["id"]: doc for doc in documents}
#   - "in by_id" checks the keys.
#
# You're done when:
#   - Part 4 prints "Leave policy" and then "VPN guide".

documents = [
    {"id": "d1", "title": "VPN guide", "published": True},
    {"id": "d2", "title": "Leave policy", "published": True},
    {"id": "d3", "title": "Draft budget", "published": False},
]
found_ids = ["d2", "d9", "d1"]

# Write your code below
