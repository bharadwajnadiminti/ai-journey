# Exercises for Topic 1: HTTP and FastAPI basics

[All topics](../../README.md)

**Sub-topics:** [1: HTTP methods and status codes](../01_http_methods_and_status_codes.md) · [2: REST design](../02_rest_design.md) · [3: First FastAPI application](../03_fastapi_first_app.md) · [4: Request and response models](../04_request_and_response_models.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | Explore with curl | [1](../01_http_methods_and_status_codes.md) | [`ex1.md`](ex1.md) | to do |
| Exercise 2 | Design an API on paper | [2](../02_rest_design.md), [1](../01_http_methods_and_status_codes.md) | [`ex2.md`](ex2.md) | to do |
| Exercise 3 | The first version | [3](../03_fastapi_first_app.md), [4](../04_request_and_response_models.md) | [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py) | to do |
| Exercise 4 | One format for all errors | [2](../02_rest_design.md), [4](../04_request_and_response_models.md) | [`ex4.py`](ex4.py), [`test_ex4.py`](test_ex4.py) | to do |
| Bonus | A client for your API | [1](../01_http_methods_and_status_codes.md), [2](../02_rest_design.md) | [`bonus.py`](bonus.py), [`test_bonus.py`](test_bonus.py) | to do |

---

## Exercise 1: Explore with curl

**File:** [`ex1.md`](ex1.md) · **Sub-topics:** [1](../01_http_methods_and_status_codes.md)

Read real requests and responses before you build your own.

**The full task**

```text
Start the server from section 1 of "First FastAPI application" and note command, status code and
observation for each point:

1. A successful GET with -i. Which headers does the response have?
2. A path that doesn't exist.
3. The right path with the wrong method.
4. A POST with a missing field. Copy the whole error message, and explain "loc".
5. A POST with Content-Type: text/plain instead of application/json. What happens?
6. The same request once from the terminal and once from /docs. Compare the headers.
7. Stop the server and send a request again. Is there a status code? Why not?
```

**Hints**

- `curl -i` shows the headers, and `curl -v` also shows what you send.
- `curl -X DELETE` chooses the method.

**Expected result**

- Among others: 200, 404, 405, 422. Point 7 has no status code, because nobody answered.

---

## Exercise 2: Design an API on paper

**File:** [`ex2.md`](ex2.md) · **Sub-topics:** [2](../02_rest_design.md), [1](../01_http_methods_and_status_codes.md)

Design the interface for an assistant that answers questions about contracts. No code yet.

**The full task**

```text
Users upload contracts, wait for the processing, ask questions about one or more contracts, see their
old conversations and rate answers. Admins see the usage per user.

1. A table of all endpoints: method, path, purpose, status code when successful, possible errors.
   (between 10 and 15)
2. For three of them, the full request and the full response as JSON: upload, question, list of
   conversations.
3. One common error format with three examples.
4. For every endpoint: may the client simply repeat it after a timeout? If not, what do you do about it?
5. Two decisions for which there was an alternative, with your reason. For example: is a rating a
   resource of its own?
```

**Hints**

- Processing takes minutes. Which status code fits, and how does the client learn that it's finished?
- Names are plural nouns. `/askQuestion` isn't one.

**Expected result**

- Somebody else could write a client from this file, without asking you anything.

---

## Exercise 3: The first version

**File:** [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py) · **Sub-topics:** [3](../03_fastapi_first_app.md), [4](../04_request_and_response_models.md)

Build a small API for articles, with the data in a dict.

**The full task**

```text
1. POST   /articles          201; title 1 to 200 characters, body at least 20, tags at most 5 and lower case
2. GET    /articles          filter by tag, text search with q, limit (1 to 50, default 10)
3. GET    /articles/{id}     404 if it doesn't exist
4. PATCH  /articles/{id}     only changes the fields that were sent
5. DELETE /articles/{id}     204
6. GET    /articles/count    don't let it collide with /articles/{id}
Unknown fields in the input are rejected. The response doesn't contain the internal field "source_path".
Test everything with the TestClient: at least 12 tests, half of them for errors.
```

**Hints**

- Three models: `ArticleIn`, `ArticlePatch`, `ArticleOut`.
- The order of the routes decides point 6.
- `model_dump(exclude_unset=True)` for point 4.

**Expected result**

- All tests are green, and `/docs` shows descriptions and examples that a stranger understands.

---

## Exercise 4: One format for all errors

**File:** [`ex4.py`](ex4.py), [`test_ex4.py`](test_ex4.py) · **Sub-topics:** [2](../02_rest_design.md), [4](../04_request_and_response_models.md)

Make sure that a client can rely on a single error format.

**The full task**

```text
Extend exercise 3. Every error, no matter where it comes from, looks like this:

  {"error": {"code": "...", "message": "...", "fields": [...], "request_id": "req_..."}}

1. Your own errors (not_found, conflict for a title that exists already).
2. Validation errors (invalid_input), with a list of the fields. The rejected input must NOT appear.
3. HTTPExceptions of the framework, such as an unknown path or a wrong method.
4. Unexpected exceptions (internal_error): the client gets a general sentence, the log gets the traceback.
5. The request ID is also in the header X-Request-ID and in the log line.
One test for each of the four kinds, and one that checks that a "secret" in the input isn't repeated.
```

**Hints**

- Exceptions of the framework: register a handler for `starlette.exceptions.HTTPException`.
- For point 4 in the test: `TestClient(app, raise_server_exceptions=False)`.

**Expected result**

- One helper in the client, `response.json()["error"]["code"]`, works for every error.

---

## Bonus: A client for your API

**File:** [`bonus.py`](bonus.py), [`test_bonus.py`](test_bonus.py) · **Sub-topics:** [1](../01_http_methods_and_status_codes.md), [2](../02_rest_design.md)

Change sides: write the client that others would use for your API.

**The full task**

```text
class ArticleClient(base_url, api_key, timeout=10)
  create, get, list, update, delete

1. Turns the error codes into exceptions: NotFound, InvalidInput, Conflict, ServerError.
2. Repeats up to three times for 429, 503 and lost connections, respects Retry-After, and never repeats
   a POST without an Idempotency-Key.
3. list() is a generator that loads further pages by itself.
4. Tests without a network: pass a transport to httpx.
```

**Hints**

- `httpx.Client(transport=httpx.MockTransport(handler))` or the transport of your application.
- Let the function that sleeps be passed in, so that the tests don't wait.

**Expected result**

- The tests take less than a second, although three repetitions with pauses are checked.
