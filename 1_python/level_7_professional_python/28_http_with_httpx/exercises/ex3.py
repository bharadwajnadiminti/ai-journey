# Topic 28 - Exercise 3: Respect Retry-After
#
# What to do:
#   1. Write get(client, url, sleep), which repeats for 429 and 503, at most 4 times in total.
#   2. If there's a Retry-After header, exactly this time is waited. Otherwise 1, 2, 4 seconds.
#   3. If the wait would be longer than 30 seconds, give up immediately with a clear error.
#   4. Don't really wait: pass in sleep and collect the times in a list.
#   5. Write one check with assert for each case.
#
# Hints:
#   - response.headers.get("retry-after") is text or None.
#
# You're done when:
#   - For /busy, the waiting times are [3, 1] or [3, 2], depending on how you count. Decide, and explain it in a comment.

import httpx

script = {
    "/busy": [(429, {"retry-after": "3"}), (503, {}), (200, {})],
    "/closed": [(429, {"retry-after": "3600"})],
}


def server(request):
    status, headers = script[request.url.path].pop(0)
    return httpx.Response(status, headers=headers, json={"ok": status == 200})


client = httpx.Client(base_url="https://api.example.com", transport=httpx.MockTransport(server))

# Write your code below
