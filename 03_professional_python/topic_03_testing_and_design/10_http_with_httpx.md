# 10: HTTP with httpx

**[Topic 3: Testing, validation and design](../README.md#topic-3-testing-validation-and-design)** · **Sub-topic 10 of 18** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [9: Pydantic](09_pydantic.md) · **Next:** [11: Clean code and design patterns](11_clean_code_and_design_patterns.md)

---

## Overview

Every call to a model is an **HTTP request**: your program sends a message to a server and gets one back. This sub-topic shows how that works, and how to deal with a service that's slow, overloaded or not there at all.

**After this sub-topic you can**

- explain a request and a response with their parts
- call an API with httpx, with a timeout and a key
- distinguish between errors that are worth repeating and those that aren't
- test all of this without the internet

**Why an AI Engineer needs it:** the ready-made libraries of the model providers do exactly the same thing inside. If something goes wrong, the error message says `429` or `ReadTimeout`, and you have to know what that means. And for many internal services, there's no ready-made library.

## 1. What happens during an API call

Practically every model, database and tool can be reached through HTTP. You send a **request** and get a **response**.

A request consists of:
- a **method**: `GET` (give me something) or `POST` (here's something, do something with it)
- an **address** (URL)
- **headers**: additional information, such as your key
- often a **body**: the actual data, usually as JSON

A response consists of a **status code**, headers and a body. You should know these codes:

| Code | Meaning | What you do |
|---|---|---|
| 200 | All right | Use the answer |
| 400, 422 | Your request is wrong | Fix the request. Trying again won't help |
| 401, 403 | Not logged in, or not allowed | Check the key or permissions |
| 404 | Doesn't exist | Check the address |
| 429 | Too many requests | Wait, then try again |
| 500, 503 | The server has a problem | Wait, then try again |

The distinction in the right-hand column is important: for **your** mistakes, repeating is pointless. For **temporary** problems, it makes sense.

```mermaid
sequenceDiagram
    participant C as Your code
    participant S as Model service
    C->>S: POST /v1/generate<br/>with key and JSON
    alt everything is fine
        S-->>C: 200 and the answer
    else too many requests
        S-->>C: 429, wait and try again
    else wrong key
        S-->>C: 401, don't try again
    else no answer
        Note over C: the timeout ends the waiting
    end
```

**How to read this diagram**

On the left is your code, and on the right the model service. The request at the top is always the same: a POST with your key and JSON. Below it are the four things that can happen. Only one of them occurs.

1. **200:** everything is fine, and the answer is in it.
2. **429:** you've sent too many requests. The same request can work in a few seconds, so wait and try again.
3. **401:** your key is wrong. Trying again doesn't help, because the key will still be wrong. Stop and report it.
4. **No answer at all:** without a timeout, your program would stand there for ever. With a timeout, it stops waiting after a time that you've set.

So the most important question with every error is: **could the same request succeed the next time?** Only then is a repetition worth it.

## 2. The first request

```python
import httpx

response = httpx.get("https://api.github.com/repos/python/cpython", timeout=10)
print(response.status_code)            # 200
print(response.json()["full_name"])    # python/cpython
```

`response.json()` turns the JSON body into a dict. You may also know the library `requests`. It looks almost the same. We're using `httpx`, because it can also do **async**, which you'll need in [12: async and await](../topic_04_performance_and_data/12_async.md).

## 3. A client for several requests

```python
import json

import httpx

def fake_server(request: httpx.Request) -> httpx.Response:
    """Plays the role of an LLM service, so that we don't need the internet."""
    if request.headers.get("Authorization") != "Bearer test-key":
        return httpx.Response(401, json={"error": "invalid key"})
    question = json.loads(request.content)["prompt"]
    return httpx.Response(200, json={"text": f"answer to: {question}", "tokens": 12})

client = httpx.Client(
    base_url="https://llm.example.com",
    headers={"Authorization": "Bearer test-key"},
    timeout=httpx.Timeout(20, connect=5),
    transport=httpx.MockTransport(fake_server),     # leave this out for the real service
)

response = client.post("/v1/generate", json={"prompt": "What is RAG?"})
print(response.status_code, response.json())
# 200 {'text': 'answer to: What is RAG?', 'tokens': 12}
```

A `Client` keeps the connection open and uses it again. For many calls, that's noticeably faster. In addition, you state the address, key and timeout only once.

`MockTransport` is a great tool for tests: instead of really sending the request, httpx calls your function. Everything else is real.

**Always set a timeout.** httpx has 5 seconds as its default, which is often too short for a model. The library `requests` has none at all. There, your program may wait forever if the server doesn't answer.

## 4. Dealing with errors

A response with status 500 isn't an exception at first. Your program would simply carry on. That's why you call `raise_for_status()`:

```python
def ask(client, prompt):
    try:
        response = client.post("/v1/generate", json={"prompt": prompt})
        response.raise_for_status()                  # raises an error for 4xx and 5xx
        return response.json()["text"]
    except httpx.TimeoutException:
        return "The model took too long."
    except httpx.HTTPStatusError as error:
        return f"The service answered with {error.response.status_code}."
    except httpx.RequestError:
        return "The service can't be reached."

bad_client = httpx.Client(
    base_url="https://llm.example.com", transport=httpx.MockTransport(fake_server)
)
print(ask(client, "hi"))         # answer to: hi
print(ask(bad_client, "hi"))     # The service answered with 401.
```

There are three different kinds of failure: too slow, an answer with an error code, and no connection at all. The order matters: `TimeoutException` is a special kind of `RequestError`, so it has to come first.

```mermaid
flowchart TB
    A["send the request"] --> B{"did an answer come?"}
    B -->|"no connection"| C["ConnectError"]
    B -->|"too slow"| D["TimeoutException"]
    B -->|"yes"| E{"status?"}
    E -->|"4xx: my mistake"| F["repair the request,<br/>don't repeat it<br/>(except 429)"]
    E -->|"5xx: their problem"| G["wait and repeat"]
    E -->|"2xx"| H["use the answer"]
    C --> G
    D --> G
```

**How to read this diagram**

Read it from top to bottom. There are two questions, one after the other.

1. **Did an answer come at all?** If not, there are two reasons: no connection (`ConnectError`), or it took too long (`TimeoutException`). Both are often gone after a short time, so the arrows lead to "wait and repeat".
2. **An answer came. What status does it have?**
3. **2xx:** use the answer.
4. **4xx:** the mistake is on your side, for example a missing field or a wrong key. Repair the request. Repeating it wouldn't change anything. The exception is 429, "too many requests".
5. **5xx:** the server has a problem. You can't repair it, so wait and repeat.

**One thing people often forget:** httpx doesn't raise an error by itself for 4xx and 5xx. You have to call `response.raise_for_status()`.

## 5. Receiving a stream

```python
def streaming_server(request):
    return httpx.Response(200, text="RAG\nlooks\nthings\nup\n")

with httpx.Client(transport=httpx.MockTransport(streaming_server)) as stream_client:
    with stream_client.stream("GET", "https://llm.example.com/stream") as response:
        for line in response.iter_lines():
            print(line, end=" ")
print()    # RAG looks things up
```

Here, two things from [Topic 1](../README.md#topic-1-advanced-python) come together: a context manager that closes the connection, and a generator that delivers line by line.

## 6. Trying again, but with growing pauses

If a service is overloaded and a thousand programs all repeat their request at the same moment, they make it worse. That's why the pause doubles each time, and a bit of chance is added to it. This is called **exponential backoff with jitter**.

**The pauses between the attempts double each time, and a random part keeps many clients from calling at the same moment:**

```text
attempt 1        attempt 2              attempt 3                        attempt 4
  503               429                    503                              200
   |====~~|          |==========~~~|        |====================~~~~|       |
     1 s                  2 s                         4 s

====  the pause, which doubles after each failed attempt
~~~~  a random part on top (jitter)
```

**How to read this diagram**

Read it from left to right. Above each line is the status of the attempt, and between them are the pauses.

1. **Attempt 1** fails with 503, the server is overloaded. Pause: 1 second.
2. **Attempt 2** fails with 429. Pause: 2 seconds.
3. **Attempt 3** fails with 503 again. Pause: 4 seconds.
4. **Attempt 4** gets 200, and it's done.

The `=` part doubles each time. That gives an overloaded server time to recover. If you tried again every 100 milliseconds, you'd make things worse.

The `~` part is random. Imagine that 500 programs get an error at the same second. Without the random part, all 500 would return after exactly 1 second, and the server would be overloaded again.

```python
import random
import time
import httpx

RETRY_STATUS = {429, 500, 502, 503, 504}

def get_with_retry(client: httpx.Client, url: str, attempts: int = 4, sleep=time.sleep) -> httpx.Response:
    """GET with exponential backoff. Only repeats what's worth repeating."""
    for attempt in range(attempts):
        last = attempt == attempts - 1
        try:
            response = client.get(url)
        except httpx.TransportError:                 # timeout or no connection
            if last:
                raise
        else:
            if response.status_code not in RETRY_STATUS or last:
                response.raise_for_status()
                return response
        sleep(2 ** attempt + random.random())        # about 1, 2, 4 seconds
    raise AssertionError("unreachable")

answers = iter([503, 429, 200])
transport = httpx.MockTransport(lambda request: httpx.Response(next(answers), json={"ok": True}))
waited = []
with httpx.Client(transport=transport, base_url="https://api.example.com") as demo:
    print(get_with_retry(demo, "/status", sleep=waited.append).json())     # {'ok': True}
print([int(seconds) for seconds in waited])                                  # [1, 2]
```

Three details that are often asked about in interviews:

- **A maximum.** After four attempts, it's over. Otherwise, the user waits forever.
- **The header `Retry-After`.** With 429, many services tell you how long you should wait. If it's there, use this value instead of your own.
- **Only repeat what's safe.** Reading twice does no harm. Paying twice does. For such requests, many services accept an `Idempotency-Key`, by which they recognise the second attempt.

```text
attempt 1   x
wait        |-| 1 s + a bit of chance
attempt 2      x
wait           |--| 2 s + a bit of chance
attempt 3          x
wait               |----| 4 s + a bit of chance
attempt 4                 ok

Without the bit of chance, all the programs would come back at exactly the same moment.
```

**How to read this diagram**

This is the same process, but here time runs from top to bottom. The number of dashes shows how long each pause is.

1. **After attempt 1:** 1 second and a little bit of chance.
2. **After attempt 2:** 2 seconds and a little bit of chance.
3. **After attempt 3:** 4 seconds and a little bit of chance.
4. **Attempt 4 works.**

Add them up: the user has waited more than 7 seconds in total, plus the time of the attempts themselves. With two more attempts, there'd be another 8 and 16 seconds. So set a limit for the number of attempts, and think about who's waiting. In a nightly job, ten attempts are fine. In a chat, two or three are enough, and after that you show an honest message.

## 7. The status codes that you'll really meet

| Code | Meaning | What you do |
|---|---|---|
| 200 | Everything fine | Use the answer |
| 400, 422 | Your request is wrong | Read the message and repair the code |
| 401 | Key missing or wrong | Check the key |
| 403 | You aren't allowed to do this | Check the permissions |
| 404 | Doesn't exist | Check the address or the name of the model |
| 413 | Too large | Shorten the text |
| 429 | Too many requests | Wait and repeat |
| 500, 502, 503, 504 | A problem on the server | Wait and repeat |

The rule behind it: **4** means that **you** have to change something, so repeating is pointless. The exception is 429. **5** means that the **server** has a problem, so repeating can help.

## Worked example: a small LLM client, complete with tests

This is what a real, small module looks like. It uses logging, Pydantic, httpx and pytest, so the last four sub-topics together.

```python
# llm_client.py
import logging
import time

import httpx
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

TEMPORARY = {429, 500, 502, 503, 504}

class Completion(BaseModel):
    text: str = Field(min_length=1)
    tokens: int = Field(ge=0)

class LLMError(Exception):
    """The model couldn't deliver a usable answer."""

class LLMClient:
    def __init__(self, http: httpx.Client, attempts: int = 3, wait: float = 0.5):
        self.http = http
        self.attempts = attempts
        self.wait = wait

    def complete(self, prompt: str) -> Completion:
        for attempt in range(1, self.attempts + 1):
            start = time.perf_counter()
            try:
                response = self.http.post("/v1/generate", json={"prompt": prompt})
            except httpx.RequestError as error:
                reason = type(error).__name__
            else:
                if response.is_success:
                    completion = Completion.model_validate_json(response.content)
                    seconds = time.perf_counter() - start
                    logger.info("answer: %d tokens in %.2fs", completion.tokens, seconds)
                    return completion
                if response.status_code not in TEMPORARY:
                    raise LLMError(f"request rejected with status {response.status_code}")
                reason = f"status {response.status_code}"
            logger.warning("attempt %d of %d failed: %s", attempt, self.attempts, reason)
            if attempt < self.attempts:
                time.sleep(self.wait * 2 ** (attempt - 1))
        raise LLMError(f"no answer after {self.attempts} attempts")
```

And the tests:

```python
# test_llm_client.py
import httpx
import pytest

from llm_client import LLMClient, LLMError

def make_client(responses):
    """A client whose server gives the prepared responses one after the other."""
    remaining = iter(responses)
    http = httpx.Client(
        base_url="https://llm.example.com",
        transport=httpx.MockTransport(lambda request: next(remaining)),
    )
    return LLMClient(http, wait=0)

OK = httpx.Response(200, json={"text": "hello", "tokens": 3})

def test_normal_answer():
    assert make_client([OK]).complete("hi").text == "hello"

def test_tries_again_when_busy():
    client = make_client([httpx.Response(503), httpx.Response(429), OK])
    assert client.complete("hi").tokens == 3

def test_gives_up_after_three_attempts():
    with pytest.raises(LLMError, match="after 3 attempts"):
        make_client([httpx.Response(503)] * 3).complete("hi")

def test_a_wrong_key_is_not_repeated():
    client = make_client([httpx.Response(401)])      # a second call would fail here
    with pytest.raises(LLMError, match="401"):
        client.complete("hi")
```

```text
....                                                                     [100%]
4 passed in 0.18s
```

Take some time to read it. The key points are:

- The `httpx.Client` comes from outside. That's why the tests work without the internet and without a key.
- `wait` is a setting. With `wait=0`, the tests don't have to wait.
- Temporary errors are repeated, and your own mistakes aren't.
- The waiting time doubles: 0.5, then 1, then 2 seconds. This gives an overloaded service time to recover.
- The log contains the number of tokens and the duration, but not the question.

## How an AI Engineer uses this

A timeout is a decision about the product and not only a technical one. How long does somebody wait in front of a chat window? A model needs several seconds for a long answer, but if the connection hasn't been made after five seconds, it probably won't happen any more. httpx lets you set both separately:

```python
timeout = httpx.Timeout(connect=5.0, read=60.0, write=10.0, pool=5.0)
client_for_chat = httpx.Client(timeout=timeout)
print(client_for_chat.timeout.read)          # 60.0
client_for_chat.close()
```

With streaming, `read` is the time between two pieces and not for the whole answer. So a long answer isn't a problem, but a stream that suddenly stops is noticed.

## Common mistakes

- Forgetting `raise_for_status()` and then wondering about a strange `KeyError` in the JSON.
- Repeating after a 400 or 401.
- Calling without a timeout. With httpx, the default is 5 seconds, but with the library `requests`, there's none at all, and a program can hang forever.
- Creating a new client for every request. Then the connection is built up anew each time, which costs time.
- Writing the key into the address. Addresses end up in logs. Keys belong in the header.

## Interview questions with answers

**Question 1: Which errors do you repeat when calling an API?**

**Answer:** 429, 500, 502, 503, 504 and network errors, with a waiting time that gets longer, a bit of randomness, and a maximum number of attempts. If the answer contains a `Retry-After` header, I follow it. I don't repeat 400, 401, 403 and 404.

**Why it matters:** The first group is temporary. The second one is a mistake in the request, and that doesn't go away by waiting.

**Follow-up:** Why the randomness?

**Answer:** If a thousand programs fail at the same moment and all wait for exactly two seconds, they'll all come back at the same moment. A random addition (**jitter**) spreads them out.

---

**Question 2: What happens between your code and the model when you send a prompt?**

**Answer:** The program builds up an encrypted connection, and sends a POST request with a header that contains the key and a body with JSON. The server checks the key and the limits, the model calculates, and the answer comes back as JSON or in pieces as a stream.

**Why it matters:** Every step can fail in its own way: no connection, 401, 429, timeout, or a broken answer.

**Real example:** "The assistant doesn't answer" turned out to be a 413, because a user had pasted a whole PDF. The solution was a limit in the user interface and not a retry.

**Follow-up:** Why POST and not GET? **Answer:** The prompt can be long and confidential. It belongs in the body and not in the address.

---

**Question 3: Why exponential backoff with jitter?**

**Answer:** The growing pauses give an overloaded service time to recover. The random part prevents all the clients from coming back at the same moment.

**Why it matters:** Without jitter, there's a new wave of requests after each pause, and the service breaks down again.

**Real example:** 500 jobs start on the hour and get a 429. With a fixed pause of 2 seconds, they all come back together. With jitter, they spread out over several seconds.

**Follow-up:** What's the maximum number of attempts? **Answer:** For a person who's waiting, two or three. For a nightly job, more, with longer pauses.

---

**Question 4: What's an idempotent request?**

**Answer:** One that has the same effect whether it's sent once or several times. Reading and deleting are idempotent, creating an order isn't.

**Why it matters:** After a timeout, you don't know whether the server did the work. Only idempotent requests may simply be repeated.

**Real example:** An agent books a meeting room, and the answer doesn't arrive. If it simply repeats, the room is booked twice. With an idempotency key, the server recognises the second request.

**Follow-up:** Is a call to a model idempotent? **Answer:** Repeating does no harm, but it costs money again, and the answer can be different.

### More questions, short answers

1. **Which HTTP errors do you repeat?** 429, 5xx and network errors, with a growing waiting time. Not 400, 401, 403 or 404.
2. **Why always a timeout?** Otherwise, one hanging request blocks your program forever.

## Quick revision

| Rule | Reason |
|---|---|
| Always set a timeout | Otherwise, the program can hang |
| `raise_for_status()` | httpx doesn't raise an error for 4xx and 5xx by itself |
| One client for many requests | The connection is reused |
| Repeat 429 and 5xx, never other 4xx | Only these can go away by waiting |
| Pauses of 1, 2, 4 seconds plus chance | Protects the service |
| `httpx.MockTransport` in tests | No internet, no costs |

## Quick self-check

1. The service answers 429. Try again or not? And with 422?
2. What's the difference between a connect timeout and a read timeout?
3. Where does the API key belong?

<details>
<summary>Answers</summary>

1. 429 yes, after a wait. 422 no, because the request itself is wrong.
2. The first one is for building up the connection, the second one for waiting for data.
3. In a header, usually `Authorization: Bearer ...`. Never in the address.

</details>

## Resources

- [httpx: quickstart](https://www.python-httpx.org/quickstart/): the official introduction
- [httpx: timeouts](https://www.python-httpx.org/advanced/timeouts/): all four kinds
- [MDN: HTTP status codes](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status): every code with an explanation
- [AWS: timeouts, retries and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/): why the random part is so important

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Testing, validation and design.

**Previous:** [9: Pydantic](09_pydantic.md) · **Next:** [11: Clean code and design patterns](11_clean_code_and_design_patterns.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2003_professional_python/topic_03_testing_and_design/10_http_with_httpx.md)*
