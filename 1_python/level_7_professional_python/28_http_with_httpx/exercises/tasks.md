# Exercises for Topic 28: HTTP with httpx

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | A robust search client | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | Look at a request | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | Respect Retry-After | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | All the pages of a list | [`ex4.py`](ex4.py) | to do |
| Bonus | A circuit breaker | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: A robust search client

**File:** [`ex1.py`](ex1.py)

Write a client with a timeout, a retry and a check of the answer, against a server that plays all kinds of failure.

The full task, with all the details and the starting data, is in the file.

---

## Exercise 2: Look at a request

**File:** [`ex2.py`](ex2.py)

1. Send a POST with a JSON body and an Authorization header to the fake server.
2. The server prints everything it receives: method, address, headers and body. In the output, the key must be hidden.
3. Send the same data once as query parameters with GET. Compare the two, and explain in a comment why prompts don't belong in the address.
4. Read the status code, a header and the JSON body from the response.

**Hints**

- request.method, request.url, request.headers, request.content
- client.post("/v1/generate", json={...}, headers={...})

**You're done when**

- The key doesn't appear in the output, and you've read three parts of the response.

---

## Exercise 3: Respect Retry-After

**File:** [`ex3.py`](ex3.py)

1. Write get(client, url, sleep), which repeats for 429 and 503, at most 4 times in total.
2. If there's a Retry-After header, exactly this time is waited. Otherwise 1, 2, 4 seconds.
3. If the wait would be longer than 30 seconds, give up immediately with a clear error.
4. Don't really wait: pass in sleep and collect the times in a list.
5. Write one check with assert for each case.

**Hints**

- response.headers.get("retry-after") is text or None.

**You're done when**

- For /busy, the waiting times are [3, 1] or [3, 2], depending on how you count. Decide, and explain it in a comment.

---

## Exercise 4: All the pages of a list

**File:** [`ex4.py`](ex4.py)

1. The API returns 2 documents per page and a field next with the address of the next page, or null.
2. Write a generator all_documents(client) that delivers all of them.
3. Protect yourself against an endless loop, in case the server always names the same page.
4. Count the requests. If you take only the first 3 documents, there may be only 2.

**Hints**

- itertools.islice(generator, 3) takes the first 3.
- A set with the addresses you've already seen is enough as protection.

**You're done when**

- 5 documents with 3 requests, and the endless loop is recognised with the address /loop.

---

## Bonus: A circuit breaker

**File:** [`bonus.py`](bonus.py)

1. If a service is down, there's no point in waiting for the timeout with every request. Write a class CircuitBreaker(max_failures, pause) with call(function).
2. After max_failures errors in a row, it's "open": calls are refused immediately with a CircuitOpen error, without calling the function.
3. When the pause is over, one single attempt is allowed. If it works, everything is normal again. If not, the pause starts anew.
4. A success resets the counter.
5. Pass in the clock, so that your tests don't have to wait.
6. Draw the three states as a Mermaid diagram in a comment.

**Hints**

- The states are usually called closed (normal), open (refuses) and half open (one attempt).

**You're done when**

- Your tests go through all the transitions between the states, without a real pause.
