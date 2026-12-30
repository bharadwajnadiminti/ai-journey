# 1: HTTP methods and status codes

**[Topic 1: HTTP and FastAPI basics](../README.md#topic-1-http-and-fastapi-basics)** · **Sub-topic 1 of 11** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [Spark, Kafka and NoSQL (SQL and databases)](../../04_sql_and_data/topic_03_data_pipelines/09_spark_kafka_nosql.md) · **Next:** [2: REST design](02_rest_design.md)

---

## Overview

When a website shows an answer from your assistant, two programs have talked to each other over **HTTP**. One sends a request, and the other sends a response. In [HTTP with httpx](../../03_professional_python/topic_03_testing_and_design/10_http_with_httpx.md), you learned the side that asks. Now you change sides and build the one that answers. For this, you have to know the rules of the conversation well.

**After this sub-topic you can**

- take a request and a response apart
- choose the right method for an action
- explain what "safe" and "idempotent" mean, and why it matters
- choose the right status code
- look at what's really being sent

**Why an AI Engineer needs it:** the providers of language models are HTTP services as well. If you know what `429` and `503` mean, you know when it's worth trying again. And if your own API uses the codes correctly, the programs of others can react correctly too.

## 1. A request and its response

```mermaid
sequenceDiagram
    participant C as Client (browser, app, script)
    participant S as Server (your API)
    C->>S: POST /v1/questions + headers + body
    Note over S: check, work, answer
    S-->>C: 200 OK + headers + body
```

**How to read this diagram**

There are only two arrows, and the whole web is based on them.

1. **The request goes to the server.** It consists of a method and an address (`POST /v1/questions`), headers with additional information such as the key, and a body with the actual data.
2. **The server checks it, works and answers.**
3. **The response goes back.** It has a status (`200 OK`), its own headers and a body with the answer.

It's always the client that begins. The server can't send anything on its own initiative. And after the response, it has forgotten everything: with the next request, it doesn't know who you are. That's why the key has to be sent along every time, and why the history of a chat has to be stored somewhere.

This is what really travels over the network, as text:

```text
POST /v1/questions?language=en HTTP/1.1
Host: api.example.com
Authorization: Bearer eyJhbGciOi...
Content-Type: application/json

{"question": "How many days of leave do I get?"}
```

| Part | In the example | Meaning |
|---|---|---|
| Method | `POST` | What should be done |
| Path | `/v1/questions` | With what |
| Query | `?language=en` | Additional settings |
| Headers | `Authorization`, `Content-Type` | Information about the request |
| Body | the JSON | The actual data |

And the response:

```text
HTTP/1.1 200 OK
Content-Type: application/json
X-Request-ID: req_8f2a

{"answer": "Employees get 24 days.", "sources": ["hr_policy.pdf"]}
```

The first line contains the **status code**. A program looks at this number first, and only then at the content.

HTTP has no memory. Every request stands alone, and the server doesn't know that the same person asked something a second ago. That's why a login has to be sent with every request, and why a chat has to be stored somewhere.

## 2. The methods

| Method | Meaning | Example |
|---|---|---|
| `GET` | Read something | `GET /conversations/42` |
| `POST` | Create something, or start an action | `POST /conversations` |
| `PUT` | Replace something completely | `PUT /prompts/answer` |
| `PATCH` | Change a part | `PATCH /conversations/42` with a new title |
| `DELETE` | Remove something | `DELETE /documents/7` |

Two properties are more important than the names:

- **Safe:** the request changes nothing. Only `GET` (and `HEAD`, `OPTIONS`) promise this. Browsers and search engines rely on it and call `GET` addresses without asking anybody. If `GET /documents/7/delete` deleted something, a program that only wanted to look at links would empty your database.
- **Idempotent:** sending the same request twice leads to the same state as sending it once. This is true of `GET`, `PUT` and `DELETE`, but **not** of `POST`. Two times `POST /orders` creates two orders.

This decides what a client may do after a broken connection. It can simply repeat a `GET`. With a `POST`, it doesn't know whether the first one worked. For important actions, the client therefore sends a unique key, usually in the header `Idempotency-Key`, and the server recognises the repetition ([idempotency](../../04_sql_and_data/topic_02_postgres_for_applications/05_transactions_and_locks.md#6-idempotency-safe-even-when-it-runs-twice)).

Asking a model is a `POST`, although nothing seems to be created. There are two reasons: the question can be long, and addresses have limits. And it would end up in the address, which is written into many log files.

## 3. The status codes

The first digit says whose turn it is:

| Range | Meaning | Who has to do something? |
|---|---|---|
| 2xx | It worked | Nobody |
| 3xx | Look somewhere else | The client follows the new address |
| 4xx | The request was wrong | The client has to change something |
| 5xx | The server failed | The server; the client may try again later |

You need these in everyday work:

| Code | Name | When |
|---|---|---|
| 200 | OK | Normal answer with content |
| 201 | Created | Something new has been created. The header `Location` says where |
| 202 | Accepted | The job has been accepted, but isn't finished yet ([9: Background jobs and queues](../topic_03_ai_api_patterns/09_background_jobs_and_queues.md)) |
| 204 | No Content | It worked, and there's nothing to say, for example after `DELETE` |
| 400 | Bad Request | The request makes no sense |
| 401 | Unauthorized | Not logged in, or the token is invalid |
| 403 | Forbidden | Logged in, but not allowed |
| 404 | Not Found | Doesn't exist |
| 409 | Conflict | Contradicts the current state, for example "already exists" |
| 413 | Content Too Large | The file is too big |
| 422 | Unprocessable Content | JSON is readable, but the content is invalid. FastAPI's answer to wrong input |
| 429 | Too Many Requests | Limit reached. The header `Retry-After` says when to try again |
| 500 | Internal Server Error | A bug on the server |
| 502 | Bad Gateway | A service behind it gave an invalid answer |
| 503 | Service Unavailable | Overloaded or being maintained |
| 504 | Gateway Timeout | A service behind it took too long |

**401 or 403?** With 401, logging in helps. With 403, it doesn't, because we know who you are, and you still may not. The name of 401 is misleading. "Unauthenticated" would be more accurate.

**403 or 404?** If somebody asks for a document that they may not see, `403` tells them that it exists. For confidential things, answer with `404`.

```mermaid
flowchart TB
    A["Something goes wrong"] --> B{"Whose turn is it?"}
    B -->|"the client's"| C{"what's the matter?"}
    B -->|"the server's"| G["5xx"]
    C -->|"doesn't fit the rules"| D["400 or 422"]
    C -->|"who are you?"| E["401"]
    C -->|"I know you,<br/>but you may not"| F["403"]
    C -->|"doesn't exist"| H["404"]
    C -->|"too often"| I["429"]
```

**How to read this diagram**

Something went wrong, and you're looking for the right number. The first question is: whose turn is it to change something?

1. **The server's:** 5xx. The client did everything right and can try again later.
2. **The client's:** 4xx. Then ask what's the matter.
3. **The data doesn't fit the rules:** 400 or 422, for example a missing field.
4. **I don't know who you are:** 401. The key is missing or wrong.
5. **I know you, but you may not do this:** 403.
6. **It doesn't exist:** 404.
7. **Too many requests:** 429. This is the only one here where simply waiting helps.

401 and 403 are often mixed up, also in interviews. 401 means "log in". 403 means "logging in again won't help you".

## 4. The most common mistake: 200 for everything

Some APIs always answer with 200 and hide the error in the body:

```text
HTTP/1.1 200 OK
{"success": false, "error": "model overloaded"}
```

For a person, this is readable. But all the tools in between only look at the number. The monitoring shows 100 percent success. The client doesn't try again. A cache might even store the error. So send a status that fits, and explain the details in the body.

## 5. Important headers

| Header | Direction | Meaning |
|---|---|---|
| `Content-Type` | both | Format of the body, for example `application/json` |
| `Accept` | request | Which format the client would like |
| `Authorization` | request | Proof of who's asking |
| `Retry-After` | response | Seconds until a new attempt makes sense |
| `Cache-Control` | response | May this answer be stored, and for how long? |
| `X-Request-ID` | both | A number with which a request can be found in all logs |

The last one is a gift to your future self. If a customer writes "I got an error, the ID is req_8f2a", you find the request in seconds.

## 6. Looking at it yourself

You can watch every request. In the browser, press `F12` and open the tab **Network**. In the terminal, `curl` shows everything with `-v`:

```shell
curl -v https://httpbin.org/status/429
curl -X POST https://httpbin.org/post -H "Content-Type: application/json" -d "@question.json"
```

The second line sends the content of a file. For this, create `question.json` with the text `{"question": "Hi"}`. You could also write the JSON directly into the command, but every terminal treats the quotation marks differently. A file works everywhere.

On Windows, write `curl.exe`, because `curl` is another command in older versions of PowerShell. And you can try out a service without a network from Python, which is useful for understanding:

```python
import httpx

def fake_api(request: httpx.Request) -> httpx.Response:
    if request.headers.get("Authorization") != "Bearer secret":
        return httpx.Response(401, json={"error": "please log in"})
    if request.method == "GET" and request.url.path == "/conversations/42":
        return httpx.Response(200, json={"id": 42, "title": "Leave"})
    return httpx.Response(404, json={"error": "not found"})

client = httpx.Client(transport=httpx.MockTransport(fake_api), base_url="https://api.example.com")
login = {"Authorization": "Bearer secret"}

for headers, path in [({}, "/conversations/42"), (login, "/conversations/42"), (login, "/conversations/99")]:
    response = client.get(path, headers=headers)
    print(response.status_code, response.reason_phrase, response.json())
# 401 Unauthorized {'error': 'please log in'}
# 200 OK {'id': 42, 'title': 'Leave'}
# 404 Not Found {'error': 'not found'}
```

## 7. HTTPS

With HTTP, everything travels as readable text, including the login. **HTTPS** is the same protocol inside an encrypted connection. The certificate also proves that you're really talking to `api.example.com`. In production, there's no reason for HTTP without encryption. Usually, a load balancer or a proxy in front of your application takes care of it ([Application Load Balancer and Auto Scaling](../../12_aws/topic_06_containers_on_aws/29_load_balancing_scaling.md)).

HTTP/2 and HTTP/3 transfer the same content more efficiently. For your code, nothing changes.

## How an AI Engineer uses this

Your assistant calls a model provider and gets an error. What should your API answer, and is it worth trying again? This small table is part of nearly every AI service:

```python
def decide(status: int) -> tuple[bool, int]:
    """For an error of the provider: (try again?, status for our own client)"""
    if status == 429:
        return True, 503         # OUR limit at the provider has been reached; not the user's fault
    if status in (500, 502, 503, 529):
        return True, 503
    if status in (401, 403):
        return False, 500        # our key is wrong: our bug, and never the user's
    if status == 400:
        return False, 500        # we've built a wrong request
    return False, 502

for code in (429, 503, 401, 400):
    print(code, decide(code))
# 429 (True, 503)
# 503 (True, 503)
# 401 (False, 500)
# 400 (False, 500)
```

Think about the third line. If you passed on the 401 of the provider, the app would believe that the user isn't logged in, and would show the login page. The user logs in again, gets 401 again, and despairs. In truth, your API key has expired. **Never pass on the status of a service behind you without thinking.**

`529` isn't an official code. Some providers use it for "overloaded". Look into the documentation of the service you're calling.

## Common mistakes

- `GET` for actions that change something.
- 200 with an error in the body.
- 500 for wrong input of the user. Then your alarm goes off although nothing is broken.
- Repeating a `POST` after a timeout without an `Idempotency-Key`.
- Repeating a 400. The request is wrong and will still be wrong the tenth time.
- Personal data or keys in the address. Addresses end up in logs and in the history of the browser.

## Interview questions with answers

**Question 1: What does "idempotent" mean, and which methods are?**

**Answer:** Sending the same request several times leads to the same state as sending it once. `GET`, `PUT` and `DELETE` are idempotent, `POST` isn't. `PATCH` depends on the content: "set the title to X" is, "add 1" isn't. It's important for repetitions after network errors.

**Why it matters:** In distributed systems, nobody knows for sure whether a request arrived. Whoever doesn't think about this builds systems that charge twice.

**Real example:** A payment button in an app was pressed twice, because the first answer took a long time. With an idempotency key, the second request got the same answer as the first one, and only one payment was made.

**Follow-up:** Is `DELETE` idempotent if the second call gives 404? **Answer:** Yes. It's about the state on the server and not about the answer. After both calls, the resource is gone.

---

**Question 2: What's the difference between 401 and 403, and between 502 and 503?**

**Answer:** 401 means "I don't know who you are", so the client should log in. 403 means "I know who you are, and you may not". 502 means that my server got a bad answer from a service behind it. 503 means that my server itself can't work at the moment, and the client may try again later.

**Why it matters:** Clients act according to these numbers. A wrong code leads to a wrong reaction, for example an endless login loop.

**Real example:** An API answered an expired token with 403. The app only renewed tokens after a 401. The users had to log in again every hour until the code was corrected.

**Follow-up:** What do you return when the user's token budget is used up? **Answer:** 429 with an explanation in the body and, if it's renewed at a fixed time, a `Retry-After`. Some use 402, "Payment Required", if an upgrade would help.

### More questions, short answers

1. **Why is HTTP called stateless?** The server remembers nothing between two requests. Everything needed has to be sent along or stored.
2. **When 202?** The work has been accepted and is running in the background.
3. **What does a 5xx say?** The error is on the side of the server. The same request may work later.
4. **Why `POST` for a question to a model?** Long content, private content, and it isn't a pure reading of something that exists.

## Quick revision

| Situation | Method and code |
|---|---|
| Read | `GET`, 200 |
| Create | `POST`, 201 |
| Start a long job | `POST`, 202 |
| Change a part | `PATCH`, 200 |
| Delete | `DELETE`, 204 |
| Input invalid | 422 (or 400) |
| Not logged in, not allowed | 401, 403 |
| Too many requests | 429 with `Retry-After` |
| Provider is down | 503 (or 502, 504) |

## Quick self-check

1. Which code do you send if somebody creates a user whose email address already exists?
2. A client gets 503. May it repeat the request? And with 422?
3. Why is `GET /reset-password?email=...` a bad idea?

<details>
<summary>Answers</summary>

1. 409 Conflict.
2. With 503, yes, after a pause (with a `POST`, only if repeating is safe). With 422, no, because the content is wrong.
3. `GET` shouldn't change anything, programs may call such addresses by themselves, and the email address ends up in logs.

</details>

## Resources

- [MDN: HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP): the best reference for methods, codes and headers
- [http.dev](https://http.dev/): every status code, explained in detail
- [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110): the standard itself, for cases of doubt

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of HTTP and FastAPI basics.

**Previous:** [Spark, Kafka and NoSQL (SQL and databases)](../../04_sql_and_data/topic_03_data_pipelines/09_spark_kafka_nosql.md) · **Next:** [2: REST design](02_rest_design.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2005_fastapi/topic_01_http_and_rest/01_http_methods_and_status_codes.md)*
