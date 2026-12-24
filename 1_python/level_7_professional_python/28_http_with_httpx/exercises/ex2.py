# Topic 28 - Exercise 2: Look at a request
#
# What to do:
#   1. Send a POST with a JSON body and an Authorization header to the fake server.
#   2. The server prints everything it receives: method, address, headers and body. In the output, the key must be hidden.
#   3. Send the same data once as query parameters with GET. Compare the two, and explain in a comment why prompts don't belong in the address.
#   4. Read the status code, a header and the JSON body from the response.
#
# Hints:
#   - request.method, request.url, request.headers, request.content
#   - client.post("/v1/generate", json={...}, headers={...})
#
# You're done when:
#   - The key doesn't appear in the output, and you've read three parts of the response.

import httpx


def server(request: httpx.Request) -> httpx.Response:
    # print what arrives here
    return httpx.Response(200, json={"text": "RAG adds documents."}, headers={"x-request-id": "r-1"})


client = httpx.Client(base_url="https://llm.example.com", transport=httpx.MockTransport(server))

# Write your code below
