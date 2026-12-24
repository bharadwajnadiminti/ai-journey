# Topic 18 - Exercise 3: Reading page by page
#
# What to do:
#   1. Write a generator all_documents(fetch_page) that delivers all the documents, one by one.
#   2. fetch_page(cursor) returns a dict with items and next_cursor. The first call uses None, and None at the end means that there's no further page.
#   3. Count the calls. Show that only ONE page is loaded if you take only the first document.
#   4. Print all the documents and the number of calls.
#
# Hints:
#   - while True, and leave the loop when next_cursor is None.
#   - next(all_documents(fetch_page)) takes only the first element.
#
# You're done when:
#   - 1 call for the first document, and 3 calls for all five.

calls = {"count": 0}
PAGES = {
    None: {"items": ["doc1", "doc2"], "next_cursor": "p2"},
    "p2": {"items": ["doc3", "doc4"], "next_cursor": "p3"},
    "p3": {"items": ["doc5"], "next_cursor": None},
}


def fetch_page(cursor):
    calls["count"] += 1
    return PAGES[cursor]

# Write your code below
