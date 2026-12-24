# Topic 28 - Exercise 1: A robust API client (httpx, status codes, timeouts, retry)
#
# You won't need the internet. fake_api below plays the server, through httpx.MockTransport.
#
# 1. class SearchHit(BaseModel):  document: str, score: float (between 0 and 1)
#
# 2. class SearchClient
#      __init__(self, http, attempts=3, wait=0.1)
#      search(self, question) -> list[SearchHit]
#        - GET /search with params={"q": question}
#        - repeats for 429, 500, 503 and network errors, with a doubled wait each time
#        - raises SearchError immediately for all other error codes
#        - raises SearchError if it still fails after the last attempt
#        - checks each hit with Pydantic
#
# Then:
#   1. search("leave policy")   works on the first attempt. Print the hits.
#   2. search("busy")           fails twice with 503, then works. Print the number of requests.
#   3. search("forbidden")      SearchError after exactly ONE request
#   4. search("down")           SearchError after exactly THREE requests
#   5. search("broken")         the server delivers a score of 7. What happens, and what
#                               SHOULD happen? Decide, build it, and explain it in a comment.
#   6. Write tests for cases 1 to 4 in a file test_ex1.py.
#
# Hints:
#   - http = httpx.Client(base_url="https://search.example.com", timeout=10,
#                         transport=httpx.MockTransport(fake_api))
#   - requests_seen counts the requests. Clear it before each case: requests_seen.clear()
#   - The worked example in the notes has the same structure.

import httpx

requests_seen = []


def fake_api(request):
    question = request.url.params["q"]
    requests_seen.append(question)
    if question == "forbidden":
        return httpx.Response(403, json={"error": "no access"})
    if question == "down":
        raise httpx.ConnectError("no connection", request=request)
    if question == "busy" and len(requests_seen) < 3:
        return httpx.Response(503)
    if question == "broken":
        return httpx.Response(200, json={"hits": [{"document": "hr.pdf", "score": 7}]})
    return httpx.Response(200, json={"hits": [
        {"document": "hr_policy.pdf", "score": 0.91},
        {"document": "it_guide.pdf", "score": 0.42},
    ]})


# Write your code below

