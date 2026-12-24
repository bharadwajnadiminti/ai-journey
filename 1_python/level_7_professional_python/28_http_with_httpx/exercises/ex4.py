# Topic 28 - Exercise 4: All the pages of a list
#
# What to do:
#   1. The API returns 2 documents per page and a field next with the address of the next page, or null.
#   2. Write a generator all_documents(client) that delivers all of them.
#   3. Protect yourself against an endless loop, in case the server always names the same page.
#   4. Count the requests. If you take only the first 3 documents, there may be only 2.
#
# Hints:
#   - itertools.islice(generator, 3) takes the first 3.
#   - A set with the addresses you've already seen is enough as protection.
#
# You're done when:
#   - 5 documents with 3 requests, and the endless loop is recognised with the address /loop.

import httpx

pages = {
    "/documents": {"items": ["d1", "d2"], "next": "/documents-2"},
    "/documents-2": {"items": ["d3", "d4"], "next": "/documents-3"},
    "/documents-3": {"items": ["d5"], "next": None},
    "/loop": {"items": ["x"], "next": "/loop"},
}


def server(request):
    return httpx.Response(200, json=pages[request.url.path])


client = httpx.Client(base_url="https://api.example.com", transport=httpx.MockTransport(server))

# Write your code below
