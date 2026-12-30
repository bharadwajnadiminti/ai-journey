# 11: Amazon API Gateway

**[Topic 3: Serverless applications](../README.md#topic-3-serverless-applications)** · **Sub-topic 11 of 43** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [10: AWS Lambda](10_lambda.md) · **Next:** [12: Amazon DynamoDB](12_dynamodb.md)

---

## PART A: Topic Overview

### What API Gateway is, explained from scratch

In [10: Lambda](10_lambda.md) you wrote a Lambda function that can answer a question using RAG. At this point only you can run it, from the AWS console or the command line. A React website, a mobile app or another team's backend can't use it yet, because they all talk over HTTP. They need a URL such as `https://api.mycompany.com/ask` where they can send a request and get an answer.

Amazon API Gateway gives you that URL. You create an API, define which paths it has (`/ask`, `/documents`, `/feedback`), and connect each path to the code that should handle it. When a request arrives, API Gateway checks it, passes it to your Lambda function or container, waits for the result, and sends the result back to the caller.

If you have used FastAPI, you already know half of this. In FastAPI you write `@app.post("/ask")` and a Python function runs when that path is called. API Gateway does the same matching of paths to code, but it runs as a managed AWS service in front of your code. You don't run a server for it, and it handles thousands of requests at once without any work from you.

### Why you don't just expose your code directly

You could put your AI code on a server with a public address and let everyone call it. Think about what happens next with an LLM application:

- **Anyone can call it.** Every call costs you Bedrock tokens. Someone who finds the URL can write a loop that sends 100,000 long prompts overnight, and you get the bill.
- **You don't know who is calling.** Your RAG system must only show a user the documents they're allowed to see. For that, you need a trustworthy user ID on each request.
- **One heavy user can block everyone.** If one customer's script sends 500 requests per second, they use up your Bedrock quota, and all your other customers get errors.
- **Bad requests reach your code.** Empty questions, 5 MB prompts and missing fields all start a Lambda function that you pay for.

API Gateway deals with these before your code runs. It rejects callers without a valid login token, limits how fast each caller can send requests, can check the shape of the JSON body, and records every request in a log. Your Lambda function receives only requests that already passed those checks, so it can focus on the AI work.

### What an AI Engineer actually uses it for

- **A question endpoint**: `POST /ask` receives a question, runs retrieval, calls the model and returns the answer with its sources.
- **An upload endpoint**: `POST /documents` returns a pre-signed S3 URL, so the browser can upload a PDF directly to S3.
- **A job endpoint for slow work**: `POST /reports` starts a long AI job and immediately returns a job ID. `GET /reports/{job_id}` tells the caller whether it's finished.
- **A streaming chat endpoint**: the answer appears word by word while the model is still generating.
- **A feedback endpoint**: `POST /feedback` stores thumbs up and thumbs down, which later become your evaluation dataset ([sub-topic 21](../topic_04_bedrock/21_model_evaluation_finetuning.md)).
- **A webhook**: Slack, GitHub or a payment system calls your URL when something happens, and your AI workflow starts.

### The one limit that shapes every AI API

API Gateway was designed for normal web requests that finish in under a second. LLM calls don't. A long answer can take 20 to 60 seconds, and an agent that makes several tool calls can take minutes.

An HTTP API waits at most **30 seconds** for your code, and that can't be raised. A REST API waits **29 seconds** by default. For Regional and private REST APIs, you can ask AWS to raise it. When the time is up, the user gets a `504` error, even though your Lambda function is still running and you're still paying for the model call.

So before you build an AI endpoint, ask how long the slowest answer takes. The three standard solutions are streaming, running the work in the background, and keeping a WebSocket open. [Part B](#part-b-important-concepts-explained-one-at-a-time) explains each of them.

---

## PART B: Important Concepts, Explained One at a Time

### 1. The journey of one request

Follow a single question through the system. A user types "What is our leave policy?" and presses Enter. The browser sends this:

```http
POST /ask HTTP/1.1
Host: abc123.execute-api.ap-south-1.amazonaws.com
Authorization: Bearer eyJraWQiOi...
Content-Type: application/json

{"question": "What is our leave policy?"}
```

API Gateway then does the following, in order:

1. It looks at the method and path (`POST /ask`) and finds the matching **route**. If there isn't one, the caller gets `404` and nothing else runs.
2. It runs the **authoriser** for that route. The authoriser checks the token in the `Authorization` header. If the token is missing, expired or fake, the caller gets `401` and your code never runs.
3. It checks **throttling**. If requests are arriving faster than you allow, the caller gets `429 Too Many Requests`.
4. It calls the **integration**, which is the backend you connected to this route. Here that's your Lambda function.
5. Lambda returns a result, and API Gateway turns it into an HTTP response for the browser.

The important point is that steps 1 to 3 cost you almost nothing. The expensive part, the model call, happens only after all the checks pass.

### 2. What your Lambda function receives and must return

With a **Lambda proxy integration**, API Gateway sends the whole request to Lambda as one JSON event. This is what it looks like for an HTTP API, with the less useful fields removed:

```json
{
  "routeKey": "POST /ask",
  "rawPath": "/ask",
  "headers": {"content-type": "application/json"},
  "requestContext": {
    "requestId": "JKJaXmPLvHcESHA=",
    "authorizer": {"jwt": {"claims": {"sub": "user-8841", "email": "asha@example.com"}}}
  },
  "body": "{\"question\": \"What is our leave policy?\"}",
  "isBase64Encoded": false
}
```

Two things surprise beginners here. First, `body` is a **string**, not a dictionary, so you must call `json.loads(event["body"])`. Second, the user's identity is in `requestContext.authorizer`, and API Gateway put it there after checking the token. You should take the user ID from there and never from the request body, because a caller can write anything they like in the body.

Your function must answer in a fixed shape:

```python
return {
    "statusCode": 200,
    "headers": {"content-type": "application/json"},
    "body": json.dumps({"answer": "..."}),   # must be a string
}
```

If you return a different shape from a REST API's Lambda function, the caller gets `502 Bad Gateway`. That error usually means that Lambda ran, but API Gateway couldn't understand its reply.

### 3. HTTP API, REST API and WebSocket API: which one to create

The console asks you to choose an API type, and the names are confusing. "HTTP API" and "REST API" are both used for ordinary HTTP requests. They're two products: REST API is the older one with more features, and HTTP API is the newer, simpler and cheaper one.

| What you need | HTTP API | REST API | WebSocket API |
|---|---|---|---|
| Lower price and simple setup | Yes | Costs more | Priced by messages and connection time |
| Check login tokens (JWT) | Built in | Built in | Through a Lambda authoriser |
| API keys with a separate limit per customer | No | Yes | Yes |
| AWS WAF directly on the API | No | Yes | No |
| Check the JSON body before your code runs | No | Yes | No |
| Private API reachable only from your VPC | No | Yes | No |
| Stream the response while it's being generated | No | Yes | Your code pushes messages |
| Longest wait for your code | 30 s, fixed | 29 s by default, can be raised for Regional and private APIs | 29 s per message, but the connection stays open for up to 2 hours |

Here's how you would choose in real projects:

- **An internal tool or a simple backend** where answers come back in a few seconds: choose an HTTP API. It's cheaper and has less to configure.
- **A product that sells AI access to customers**, where each customer has a plan with its own limit: choose a REST API, because you need usage plans. The same is true if your security team requires WAF.
- **A chat screen that shows words as they are generated**: choose a REST API with response streaming.
- **A live assistant where both sides send messages at any time**, such as a voice agent or a shared workspace: choose a WebSocket API.

### 4. Solving the timeout problem, option one: streaming

With normal (buffered) responses, API Gateway waits until your code has produced the complete answer and then sends it. With **response streaming**, it passes each piece on as soon as your code produces it. A REST API supports this when you set the integration's response transfer mode to `STREAM`.

Streaming helps in two ways. The user sees the first words after about a second instead of looking at a spinner for 25 seconds. A streamed response can also run for up to **15 minutes**, so long answers don't hit the 29-second wall.

There is still a limit on silence. If nothing is sent for 5 minutes on a Regional or private API, the connection closes. On an edge-optimised API, that limit is only 30 seconds. An agent that thinks quietly for 40 seconds before its first word would fail on an edge-optimised API, so agents often send small progress messages such as "Searching the policy documents".

There are trade-offs. A streamed response can't be cached or changed by API Gateway. If the user closes the browser, your Lambda function may continue running and you still pay for it.

### 5. Solving the timeout problem, option two: do the work in the background

Some AI work takes minutes no matter what. Summarising a 300-page contract is one example. For this work, don't keep the caller waiting. Split it into two endpoints:

1. `POST /summaries` creates a record with status `PENDING` in DynamoDB, puts a message on an SQS queue, and returns `202 Accepted` with a job ID. This takes a fraction of a second.
2. A separate Lambda worker reads the queue, does the slow work and saves the result with status `DONE`.
3. The browser calls `GET /summaries/{job_id}` every few seconds until the status is `DONE`.

`202` is the HTTP status code that means "I accepted your request, but the work isn't finished yet". This design also survives crashes. If the worker fails halfway, the message goes back to the queue and is tried again, while the user's page keeps showing "processing".

### 6. Solving the timeout problem, option three: WebSockets

A normal HTTP request is one question and one answer. A WebSocket is a connection that stays open, so your backend can send a message at any moment without being asked.

API Gateway keeps the connection for you and gives it a **connection ID**. Your Lambda function saves that ID in DynamoDB. When there's something to send, such as the next few words of an answer, it calls the `PostToConnection` API with the connection ID and the text.

You take on more work with this option: you must store connection IDs, remove dead ones, and make the frontend reconnect. A connection closes after 2 hours, or after 10 minutes without any traffic. If you only need to stream an answer, REST streaming is simpler. Choose WebSockets when the server must send messages the user didn't just ask for.

### 7. Checking who is calling: authorisers

An **authoriser** decides whether a request may continue. There are three common kinds.

**JWT authoriser.** Your users log in with Amazon Cognito, Okta, Microsoft Entra ID or a similar service. After login the browser holds a **JWT**, a signed piece of text that says who the user is and when the login expires. API Gateway checks the signature, the expiry time and the intended audience. If all are fine, it passes the claims to your code. You write no code for this, and it's the normal choice for apps with a login screen.

**Lambda authoriser.** API Gateway calls a small Lambda function that you wrote, and that function returns allow or deny. Use it when your rules are special, for example when customers send a key that you must look up in your own database.

**IAM authorisation.** The caller signs the request with AWS credentials. Use it when one AWS service calls another, for example when a container in the billing team's account calls your AI API. No passwords or keys need to be shared.

There's one more feature with a misleading name. An **API key** in API Gateway identifies a customer so that you can count and limit their requests. It is not a safe login method, because it's a fixed string that never expires on its own and is easy to leak. Use API keys together with an authoriser, not instead of one.

```mermaid
flowchart LR
    U["request with a token"] --> A{"authoriser:<br/>valid?"}
    A -->|"no"| X["401, your code<br/>never runs"]
    A -->|"yes"| L["Lambda gets the<br/>user's ID"] --> C{"may this user do<br/>exactly this?"}
    C -->|"yes"| Y["answer"]
    C -->|"no"| Z["403"]
```

**How to read this diagram**

There are two diamonds, two different questions. Many people forget the second.

1. A request arrives with a token. The **authoriser** checks it: is the signature right, is it still valid? This is about **who** you are.
2. If not, the answer is 401. Your code doesn't run at all, so it costs you nothing.
3. If the token is right, Lambda receives the user's ID, already checked.
4. Now **your code** asks the second question: may this user do exactly this? For example, does chat 4711 belong to them? This is about **what** you may do.
5. If not, the answer is 403.

**Remember:** API Gateway can answer the first question for you. It can't answer the second, because it doesn't know whose chat 4711 is. Someone who's logged in properly still isn't allowed to see everything.

### 8. Protecting your model budget: throttling and usage plans

Throttling uses two numbers. The **rate** is how many requests per second are allowed over time. The **burst** is how many can arrive at the same instant. With a rate of 10 and a burst of 20, twenty people can press Enter at the same moment, but a script that keeps sending 50 requests per second gets `429` errors.

A REST API can also have **usage plans**. You create a plan such as "Free: 1 request per second, 1,000 per month" and another such as "Pro: 20 per second, 100,000 per month", and attach each customer's API key to one of them.

There's a catch that matters for AI: API Gateway counts **requests**, and Bedrock charges for **tokens**. One request with a 50-word question and one with a 100-page document both count as one. So real AI products have a second limit inside the application. After every model call, you read the `usage` field from the Bedrock response and add the tokens to that customer's daily total in DynamoDB ([sub-topic 12](12_dynamodb.md)). Before the next call, you check whether they have any budget left. AWS also says that usage plan limits are applied on a best-effort basis, so don't rely on them as an exact cost control.

### 9. CORS: the error every frontend developer sends you

You test your API with `curl` and it works. The frontend developer opens the web page and sees "blocked by CORS policy". Both of you are right.

Browsers have a safety rule. A page loaded from `https://app.mycompany.com` may not read a response from `https://api.mycompany.com` unless the API says it's allowed. The API says so with headers such as `Access-Control-Allow-Origin: https://app.mycompany.com`. Before a JSON `POST`, the browser also sends a small `OPTIONS` request to ask for permission. `curl` isn't a browser, so it never checks.

In an HTTP API you turn on CORS and list the allowed origins. In a REST API with proxy integration, you create the `OPTIONS` method (the console can do it for you), and your Lambda function must also return the headers. List your real frontend address. Don't use `*` for an API that has logged-in users.

```mermaid
sequenceDiagram
    participant B as browser on app.mycompany.com
    participant G as API Gateway
    B->>G: OPTIONS: may app.mycompany.com send a POST?
    G-->>B: yes, with these headers
    B->>G: the real POST
    G-->>B: answer, also with the CORS header
```

**How to read this diagram**

Time runs from top to bottom. The browser is on a page from `app.mycompany.com` and wants to call an API at another address.

1. Before the real request, the browser sends a small one by itself, with the method `OPTIONS`. It asks: "May this page send you a POST?" This is called a **preflight**.
2. API Gateway answers: yes, this page is on the list, with these headers.
3. Only now does the browser send the real POST.
4. The answer has to contain the CORS header again. If it's missing, the browser throws the answer away and shows the error, although your API worked properly.

This explains why it works with `curl`: `curl` doesn't ask first. The rule is only in the browser.

**When searching for the mistake,** open the network tab in the browser. If the `OPTIONS` request is red, the setting in API Gateway is missing. If the POST is red, your function isn't returning the header.

### 10. Stages, custom domains and deployments

A **stage** is a named, running copy of your API such as `dev` or `prod`, each with its own URL and settings. In a REST API, changes do nothing until you **deploy** them to a stage. Many beginners change a setting, see no difference, and spend an hour searching for a bug when they only forgot to deploy. HTTP APIs can deploy automatically.

The default URL contains a random ID. For real users, you attach a **custom domain** like `api.mycompany.com` with a free certificate from AWS Certificate Manager. If you later replace the whole API, the address your customers use stays the same.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: What happens to one request

```mermaid
sequenceDiagram
    participant B as Browser
    participant G as API Gateway
    participant L as Lambda (RAG code)
    participant R as Bedrock
    B->>G: POST /ask with login token
    alt Token missing or expired
        G-->>B: 401 (Lambda never runs)
    else Too many requests
        G-->>B: 429 (Lambda never runs)
    else Request is fine
        G->>L: Event with body and verified user ID
        L->>R: Retrieve chunks, then call the model
        R-->>L: Answer and token usage
        L-->>G: statusCode 200 and JSON body
        G-->>B: 200 with the answer
    end
```

**How to read this diagram**

Time runs from top to bottom. The box marked **alt** contains three possible outcomes, and exactly one of them happens.

1. The browser sends a question with its login token.
2. **First case:** the token is missing or expired. API Gateway answers with 401 by itself.
3. **Second case:** the user has sent too many requests. API Gateway answers with 429.
4. **Third case:** everything's fine. Only now does your Lambda function run. It receives the question and the verified user ID, looks up the suitable chunks, asks the model, and returns the answer.

Compare how long the three cases are. In the first two, the arrow turns back at API Gateway. Rejected requests never reach Lambda or Bedrock, so they never cost you Lambda time or model tokens. If someone sends you 10,000 requests without a token, your model bill stays at zero.

Official reference: [API Gateway HTTP APIs](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api.html)

### Diagram 2: Choosing a pattern by how long the answer takes

```mermaid
flowchart TD
    A["How long can the slowest answer take?"] -->|"A few seconds"| B["HTTP API + Lambda<br/>normal request and response"]
    A -->|"10 seconds to a few minutes,<br/>and the user is watching"| C["REST API with response streaming"]
    A -->|"Minutes, and the user<br/>can come back later"| D["POST returns 202 and a job ID<br/>SQS + worker do the work"]
    A -->|"Both sides send messages<br/>at any time"| E["WebSocket API"]
```

**How to read this diagram**

There's one question at the top: how long can the **slowest** answer take? Each arrow leads to a different design.

1. **A few seconds:** HTTP API and Lambda. Request, answer, finished. The simplest one, so take it if it's enough.
2. **Ten seconds to a few minutes, and the user is watching:** streaming. The first words appear quickly, and the connection stays open while more text comes.
3. **Minutes, and the user can come back later:** the API answers immediately with 202 and a job number. The work is done by a worker behind a queue. The browser asks later whether it's finished.
4. **Both sides send messages at any time:** WebSocket, for example when several people work on one document.

Start from the slowest answer, not the average one. An endpoint that takes 8 seconds on average and 45 seconds on a bad day will still return 504 errors on the bad day, because API Gateway normally waits for at most about 30 seconds.

Official reference: [Stream the integration response in API Gateway](https://docs.aws.amazon.com/apigateway/latest/developerguide/response-transfer-mode.html)

---

## PART D: AI Engineering Use Case

### The business problem

You work at a company that sells HR software. The product team wants an assistant inside the app. An employee asks "How many days of paternity leave do I get?", and the assistant answers from that company's own policy documents. There are 200 client companies. HR admins also want to upload a new policy PDF and get a summary of what changed. The largest client has 9,000 employees, and one of the smaller clients has already asked for an API so they can connect it to their own chatbot.

### The design

```mermaid
flowchart LR
    U["HR web app"] -->|"login token"| G["API Gateway (REST API)"]
    P["Client's own chatbot"] -->|"login token + API key"| G
    G -->|"POST /ask (stream)"| ASK["Lambda: RAG answer"]
    G -->|"POST /documents"| UP["Lambda: pre-signed URL"]
    G -->|"POST /comparisons"| JOB["Lambda: create job"]
    G -->|"GET /comparisons/id"| STAT["Lambda: read status"]
    ASK --> KB["Vector search, filtered by company"]
    ASK --> BR["Bedrock model"]
    JOB --> DB["DynamoDB: job status"]
    JOB --> Q["SQS queue"]
    Q --> W["Lambda worker: compare policies"]
    W --> BR
    W --> DB
    STAT --> DB
```

**How to read this diagram**

On the left are the two callers, in the middle is the API with four paths, and on the right is what's behind each path. Go through the paths one by one.

1. **`POST /ask`:** a question. The function searches in the documents of this company and streams the answer from the model.
2. **`POST /documents`:** an upload. The function only creates a presigned link. The file goes directly to S3.
3. **`POST /comparisons`:** compare two long policies. This takes minutes. So the function only writes down a job in DynamoDB, puts it into the queue, and answers immediately with a job number. The worker does the comparison and writes the result to DynamoDB.
4. **`GET /comparisons/id`:** "Is it finished?" This function only reads the status.

Notice the difference between the callers: the client's own chatbot also sends an API key. With it, you can count and limit how much this one client uses.

**Remember:** each path has the design that fits its duration: stream, link, or job.

### Building it, decision by decision

**Which API type?** The team needs streaming for `/ask`, a separate limit for the client that uses the API directly, and WAF because the security team asks for it. All three point to a REST API. If it were only an internal tool with short answers, an HTTP API would be enough.

**How do we know which company the user belongs to?** Employees log in through Cognito, and the token contains a `company_id` claim. API Gateway checks the token and passes the claims to Lambda. The RAG code uses that `company_id` as a filter in the vector search. It never reads the company from the request body, because then any user could change it and read another company's policies.

**Why does `/ask` stream?** Answers take 4 to 20 seconds. With streaming, the employee starts reading after about a second.

**Why does `/comparisons` return a job ID?** Comparing two 80-page policies takes several model calls and about 3 minutes. The endpoint saves a job record, queues the work and returns `202`. The page shows "Comparing documents" and checks the status every 5 seconds.

**Why does `/documents` not accept the PDF itself?** An API Gateway request can be at most 10 MB, and Lambda accepts 6 MB. Scanned policies are often bigger. The browser gets a pre-signed URL and uploads straight to S3.

**How do we stop one client from using everything?** The external client's API key is on a usage plan of 5 requests per second. In addition, each company has a daily token budget in DynamoDB. When it runs out, the API returns `429` with a clear message.

### What happens on a bad day

| What goes wrong | What the user sees | What the design does |
|---|---|---|
| Bedrock is throttling | A short delay, or "Please try again" | The code retries a few times with increasing waits, then returns a clear `503` |
| A client's script sends 300 requests per second | That client gets `429` | The usage plan stops it, and other clients notice nothing |
| The comparison worker crashes | The page keeps showing "processing" | SQS delivers the message again. After repeated failures the job is marked `FAILED` |
| A stolen token is used after it expires | `401` | API Gateway rejects it before any code runs |

---

## PART E: Integration with AI Engineering Technologies

### A complete `/ask` handler in Python

This works behind an HTTP API with a JWT authoriser. Notice how much of it is about checking input and handling errors. That's normal for production code.

```python
# app.py
import json
import logging
import os

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError, ReadTimeoutError

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Give up before API Gateway does (30 s), so the user gets our message and not a bare 504.
bedrock = boto3.client(
    "bedrock-runtime",
    config=Config(read_timeout=22, connect_timeout=2, retries={"total_max_attempts": 1}),
)
MODEL_ID = os.environ["MODEL_ID"]
MAX_QUESTION_CHARS = 2000


def reply(status: int, payload: dict) -> dict:
    return {
        "statusCode": status,
        "headers": {"content-type": "application/json"},
        "body": json.dumps(payload),
    }


def handler(event, context):
    # 1. Who is asking? This was verified by the authoriser, so we can trust it.
    claims = event["requestContext"]["authorizer"]["jwt"]["claims"]
    user_id = claims["sub"]

    # 2. Is the request usable? Reject bad input before spending any tokens.
    try:
        question = json.loads(event.get("body") or "{}").get("question", "")
    except (json.JSONDecodeError, AttributeError):
        return reply(400, {"error": "Body must be a JSON object"})
    if not isinstance(question, str) or not question.strip():
        return reply(400, {"error": "question is required"})
    if len(question) > MAX_QUESTION_CHARS:
        return reply(400, {"error": f"question must be under {MAX_QUESTION_CHARS} characters"})

    # 3. Do the AI work. In a real app, retrieval (sub-topic 25) comes before this call.
    try:
        response = bedrock.converse(
            modelId=MODEL_ID,
            system=[{"text": "You answer HR policy questions. Be short and clear."}],
            messages=[{"role": "user", "content": [{"text": question}]}],
            inferenceConfig={"maxTokens": 1000},
        )
    except ReadTimeoutError:
        return reply(504, {"error": "The answer took too long. Try a shorter question."})
    except ClientError as error:
        code = error.response["Error"]["Code"]
        logger.error("Bedrock call failed: %s", code)
        if code == "ThrottlingException":
            return reply(503, {"error": "The assistant is busy. Please try again shortly."})
        return reply(502, {"error": "The assistant is not available right now."})

    # 4. Record usage per user, so cost questions can be answered later.
    usage = response["usage"]
    logger.info(json.dumps({"user": user_id, "in": usage["inputTokens"], "out": usage["outputTokens"]}))

    # Some models return other block types first, so pick the text blocks.
    blocks = response["output"]["message"]["content"]
    answer = "".join(block["text"] for block in blocks if "text" in block)
    return reply(200, {"answer": answer})
```

**Read more:** [25: Production RAG](../topic_05_vector_databases_and_rag/25_production_rag_aws.md)

The user sees a short message, while the real error code goes to the logs. Never send raw exceptions to the caller, because they can contain ARNs, table names and other internal details.

### FastAPI behind API Gateway

If your team already has a FastAPI application, you have two ways to use it.

**Inside Lambda.** Mangum ([sub-topic 10](10_lambda.md)) turns the API Gateway event into a normal web request. You create one catch-all route, `ANY /{proxy+}`, and FastAPI does the rest. This works well for small APIs without streaming.

**In a container.** FastAPI runs on ECS Fargate ([sub-topic 27](../topic_06_containers_on_aws/27_ecs_fargate.md)) behind a private load balancer. API Gateway reaches it through a **VPC link**, a private connection from API Gateway into your VPC. Your container has no public address, so every request must pass API Gateway's checks first.

This is a FastAPI streaming endpoint that works in a container:

```python
import os

import boto3
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

app = FastAPI()
bedrock = boto3.client("bedrock-runtime")


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


def generate(question: str):
    stream = bedrock.converse_stream(
        modelId=os.environ["MODEL_ID"],
        messages=[{"role": "user", "content": [{"text": question}]}],
        inferenceConfig={"maxTokens": 1000},
    )["stream"]
    for event in stream:
        text = event.get("contentBlockDelta", {}).get("delta", {}).get("text")
        if text:
            yield text      # each piece goes to the user immediately


@app.post("/ask")
def ask(body: AskRequest):
    return StreamingResponse(generate(body.question), media_type="text/plain")
```

For the words to reach the browser one by one, **every** part of the path must stream: Bedrock (`converse_stream`), your code (`yield`) and API Gateway (transfer mode `STREAM`). If any one of them collects the full answer first, the user sees nothing until the end. When streaming "doesn't work", check these three places in that order.

For Python inside Lambda, use the Lambda Web Adapter from [sub-topic 10](10_lambda.md), because native response streaming is only in the Node.js runtimes.

### LangChain, LangGraph and agents

LangChain and LangGraph run inside your Lambda function or container, and API Gateway doesn't know about them. What matters is how you connect their behaviour to the API:

- `chain.stream()` or `graph.stream()` gives you pieces that you `yield` to the response.
- A LangGraph conversation needs a `thread_id`. Create it on the server, connect it to the verified user, and check on every request that this user owns that thread. Otherwise a user could guess an ID and read someone else's conversation.
- An agent that runs for minutes belongs behind the job pattern: return `202`, run it in a worker or in AgentCore Runtime ([sub-topic 19](../topic_04_bedrock/19_bedrock_agents.md)), and store the result.

You can also use an API in the other direction. AgentCore Gateway can turn your existing APIs into tools that an agent can call.

---

## PART F: Practical Implementation

> **Cost:** API Gateway charges per request, so this lab costs a fraction of a rupee plus a few model tokens. There's no hourly charge for the API types used here. Caching on REST APIs does have an hourly charge, so leave it off.

### Step 1: Prerequisites

You need the profile `learn` from [0: Set up your AWS account](../topic_01_foundations_and_iam/00_set_up_aws.md), access to one text model in Bedrock, and the ability to create a Lambda function ([sub-topic 10](10_lambda.md)).

### Step 2: Create the Lambda function

1. Create a Python 3.13, arm64 function called `ask-api-lab`.
2. Paste the handler from [Part E](#part-e-integration-with-ai-engineering-technologies). For this lab we have no login yet, so replace the `claims` and `user_id` lines with `user_id = "lab-user"`.
3. Set the handler to `lambda_function.handler`, the timeout to 28 seconds and the memory to 512 MB.
4. Add the environment variable `MODEL_ID` with the value `in.anthropic.claude-haiku-5-5`. Outside India, use the prefix of your area, for example `us.` or `eu.`.
5. Allow the function's role to call `bedrock:InvokeModel` on this profile and on the model behind it. How the policy looks is in [15: Bedrock](../topic_04_bedrock/15_bedrock_architecture.md).

### Step 3: Create the API in the console

1. Open **API Gateway > Create API > HTTP API > Build**.
2. Add an integration of type **Lambda** and choose `ask-api-lab`. Name the API `ask-api-lab`.
3. Add the route `POST /ask`.
4. Keep the `$default` stage with automatic deployment on.
5. After it's created, open **Throttling** and set the `$default` stage to a rate of 2 and a burst of 5. Do this before you share the URL with anyone, because this lab API has no login.

### Step 4: Call it

Create a file called `question.json` with your question. Then send it with `curl`. On Windows, write `curl.exe` instead of `curl`.

```json
{"question": "Explain RAG in two sentences"}
```

```shell
curl -X POST https://YOUR_API_ID.execute-api.ap-south-1.amazonaws.com/ask -H "Content-Type: application/json" -d "@question.json"
```

Now send an empty question and check that you get `400`. Then send ten requests quickly and look for `429`. Testing the failures matters as much as testing the success, because your users will find them.

### Step 5: Add login checks

1. Create a Cognito user pool with one test user, and an app client.
2. In the API, open **Authorization > Manage authorizers > Create** and choose **JWT**.
3. Set the issuer to `https://cognito-idp.ap-south-1.amazonaws.com/<user-pool-id>` and the audience to the app client ID.
4. Attach the authoriser to `POST /ask`, and restore the `claims` lines in the function.
5. Call the API without a token. You should get `401`, and CloudWatch should show that Lambda did **not** run.

### Step 6: The same work from the command line

List your HTTP APIs, then the routes of one API:

```shell
aws apigatewayv2 get-apis --query "Items[].{Name:Name,Id:ApiId}" --profile learn
aws apigatewayv2 get-routes --api-id YOUR_API_ID --profile learn
```

This command sets the throttling on the default stage:

```shell
aws apigatewayv2 update-stage --api-id YOUR_API_ID --stage-name '$default' --default-route-settings "ThrottlingRateLimit=2,ThrottlingBurstLimit=5" --profile learn
```

`apigatewayv2` is for HTTP and WebSocket APIs. `apigateway` is for REST APIs. If your API doesn't show up in a list, you're probably using the wrong one. The boto3 clients have the same two names.

### Step 7: How a team defines it in code

```yaml
Transform: AWS::Serverless-2016-10-31
Parameters:
  UserPoolId: {Type: String}
  AppClientId: {Type: String}
  ModelId: {Type: String}
  ModelArn: {Type: String}
Resources:
  AskApi:
    Type: AWS::Serverless::HttpApi
    Properties:
      CorsConfiguration:
        AllowOrigins: ["https://app.example.com"]
        AllowMethods: [POST]
        AllowHeaders: [authorization, content-type]
      DefaultRouteSettings: {ThrottlingRateLimit: 20, ThrottlingBurstLimit: 40}
      Auth:
        DefaultAuthorizer: UserLogin
        Authorizers:
          UserLogin:
            IdentitySource: $request.header.Authorization
            JwtConfiguration:
              issuer: !Sub https://cognito-idp.${AWS::Region}.amazonaws.com/${UserPoolId}
              audience: [!Ref AppClientId]
  AskFunction:
    Type: AWS::Serverless::Function
    Properties:
      Runtime: python3.13
      Architectures: [arm64]
      Handler: app.handler
      CodeUri: src/
      Timeout: 28
      MemorySize: 512
      Environment: {Variables: {MODEL_ID: !Ref ModelId}}
      Policies:
        - Statement:
            - {Effect: Allow, Action: bedrock:InvokeModel, Resource: !Ref ModelArn}
      Events:
        Ask:
          Type: HttpApi
          Properties: {ApiId: !Ref AskApi, Method: POST, Path: /ask}
```

Because `DefaultAuthorizer` is set on the API, every new route requires a login unless someone deliberately turns it off. That's a safer default than adding security to each route by hand.

### Step 8: Network setup

The lab needs no VPC. In production, the usual choices are a VPC link to reach private containers, and a private REST API when only systems inside your VPC may call it.

### Step 9: Errors you will see and what they mean

| What the caller sees | What it usually means | What to do |
|---|---|---|
| `401 Unauthorized` | The token is missing, expired, or has the wrong issuer or audience | Decode the token and compare `iss`, `aud` and `exp` with the authoriser settings |
| `403 Forbidden` or `Missing Authentication Token` on a REST API | Often a wrong path or stage name, not a login problem | Check the URL, and check that you deployed the API |
| `404 Not Found` on an HTTP API | No route matches this method and path | Compare the request with the list of routes |
| `429 Too Many Requests` | Throttling or a usage plan limit | Slow down and retry, or raise the limit on purpose |
| `500 Internal Server Error` | Lambda crashed, or API Gateway isn't allowed to call it | Read the Lambda logs. If there are none, check the function's resource policy |
| `502 Bad Gateway` | Lambda returned a shape API Gateway doesn't understand | `body` must be a string, and `statusCode` must be present |
| `504 Gateway Timeout`, or `503` on some HTTP API timeouts | The code took longer than the integration timeout | Stream, use the job pattern, or limit `maxTokens` |
| Works in `curl` but not in the browser | CORS | Allow the exact frontend origin, including `https://` |

### Step 10: Cleanup

Delete the API, the Lambda function, its log group, the IAM role and the Cognito user pool.

### Development versus production

| In development | In production |
|---|---|
| Random `execute-api` URL | Custom domain with a certificate |
| Open API with a low throttle | A login check on every route, plus WAF for public REST APIs |
| CORS allows `localhost` | CORS allows only the real frontend |
| You look at errors by hand | Access logs, and alarms on `5xx` rate and latency |
| One stage | Separate `dev` and `prod`, usually in separate AWS accounts |

---

## PART G: Interview Preparation

**Question 1: Your LLM endpoint behind API Gateway sometimes returns 504. How do you fix it?**

**Answer:**
A 504 means the backend didn't answer before the integration timeout, which is 30 seconds for an HTTP API and 29 seconds by default for a REST API. First I'd check the latency numbers to see where the time goes: a cold start, retrieval, or the model itself. Then I'd choose a fix based on the use case. If a user is watching the answer, I'd stream it through a REST API with response transfer mode set to STREAM, which can run for up to 15 minutes. If the work naturally takes minutes, I'd return 202 with a job ID, put the work on SQS, and let the client check the status. For a Regional or private REST API, I can also request a higher timeout, but that only hides the problem if answers keep getting longer. I'd also set a client timeout on the Bedrock call that's shorter than the gateway timeout, so the user gets a helpful error.

**Why:**
This is the most common practical problem when people put LLMs behind API Gateway.

**Real-world example:**
A contract summary endpoint works in tests with 5-page files and fails with 80-page files. Moving it to the job pattern removes the time limit completely.

**Possible follow-up question:**
Why does the cost continue after the user gets a 504?

**Follow-up answer:**
API Gateway stops waiting, but it doesn't stop the Lambda function. The function keeps running until it finishes or reaches its own timeout, and the model tokens are still charged. That's why the Lambda timeout and the Bedrock client timeout should be close to the gateway timeout for synchronous endpoints.

---

**Question 2: When would you choose a REST API over an HTTP API?**

**Answer:**
I start with an HTTP API because it's cheaper and simpler, and it has JWT authorisers built in. I choose a REST API when I need something the HTTP API doesn't have: response streaming, API keys with usage plans for each customer, AWS WAF attached directly, request validation before my code runs, caching, or a private API. For AI products, streaming and per-customer limits are the most common reasons.

**Why:**
The interviewer wants to know whether you pick services by requirement or by habit.

**Real-world example:**
An internal document search tool uses an HTTP API. The customer-facing version of the same product uses a REST API, because each customer has a paid plan with its own limit and the chat answers are streamed.

**Possible follow-up question:**
Can you use WAF with an HTTP API at all?

**Follow-up answer:**
Not directly. You can put CloudFront in front of the HTTP API and attach WAF to CloudFront, but then you must also make sure callers can't go around CloudFront and use the API's own URL.

---

**Question 3: How do you protect an LLM API from abuse and unexpected cost?**

**Answer:**
I use several layers. API Gateway verifies the user with a JWT authoriser, so anonymous calls never reach the model. Throttling limits requests per second, and usage plans limit each customer. Because the cost depends on tokens and not on requests, the application also limits input length, sets `maxTokens`, and keeps a daily token count per customer in DynamoDB. WAF blocks known bad traffic. Finally, I set AWS Budgets and a CloudWatch alarm on token usage, so we find out about a problem on the same day and not at the end of the month.

**Why:**
Request limits alone don't protect an LLM application, and many candidates miss the difference between requests and tokens.

**Real-world example:**
A customer's integration sends full 100-page documents in every request. The request rate looks normal, but the token budget catches it within the first hour.

**Possible follow-up question:**
Where do you get the token count from?

**Follow-up answer:**
The Converse API returns a `usage` object with input, output and total tokens. With streaming, the same information arrives in the `metadata` event at the end of the stream.

---

**Question 4: How do you make sure users of one company can't see another company's documents through your API?**

**Answer:**
The company ID must come from the verified login token and never from the request body, a query parameter or the prompt. API Gateway's authoriser checks the token and passes the claims to my code. My code then adds the company ID as a mandatory filter on the vector search and on every database query. The model only ever sees chunks that already belong to that company, so no prompt can make it reveal other data. I also write automated tests that log in as company A and try to read company B's data.

**Why:**
A data leak between customers is one of the most serious failures an AI product can have.

**Real-world example:**
An early version accepts `company_id` in the JSON body. A tester changes one number and receives another client's leave policy. Reading the ID from the token fixes it.

**Possible follow-up question:**
Why not simply tell the model in the prompt to answer only for this company?

**Follow-up answer:**
A prompt is an instruction, not a security control. The model can make mistakes or be tricked by prompt injection. Access control must happen in code, before the data reaches the model.

---

## PART H: Production Notes and Troubleshooting

### What production teams do

They define the API in code and deploy it through a pipeline. A route without an authoriser should fail the review. They turn on access logs in JSON format with the request ID, route, status, total latency and integration latency. They also write the API Gateway request ID in the Lambda logs, so one ID connects a user's complaint to the exact log lines.

### Finding out where the time goes

API Gateway reports two latency numbers. `Latency` is the whole time from receiving the request to returning the response. `IntegrationLatency` is the time spent waiting for your backend. If both are high, your code or the model is slow. If only `Latency` is high, look at the authoriser and API Gateway settings. This comparison takes a minute and saves you from optimising the wrong thing.

### Security problems seen in real systems

| Problem | How it happens | How to prevent it |
|---|---|---|
| A route without login | Someone adds a test route and forgets it | Set a default authoriser, and review routes automatically |
| The user ID is taken from the body | It's quick during development | Read identity only from the authoriser claims |
| CORS set to `*` | It makes the browser error go away | List the exact origins |
| Internal details in error messages | Exceptions are returned directly | Generic message for the user, details in the logs |
| The backend can be called without the gateway | The container or function URL is public | Keep backends private and use a VPC link or IAM |

### Cost and scaling

API Gateway is usually a small part of the bill for an AI application, because the model tokens cost much more. API Gateway accounts also have a default limit on requests per second for each Region, shared by all your APIs. If a load test on a test API runs in the same account as production, it can cause `429` errors for real users. That's one good reason for separate accounts.

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. API Gateway gives your AI code a URL and checks each request before your code runs. A rejected request costs you no Lambda time and no tokens.
2. For Lambda, the request arrives as a JSON event, `body` is a string, and the reply must contain `statusCode` and a string `body`.
3. Choose an HTTP API for simple and cheap APIs, a REST API for streaming, customer limits and WAF, and a WebSocket API when the server must send messages at any time.
4. The wait limit is about 30 seconds. Stream the answer when a user is watching, and use a job ID with a queue when the work takes minutes.
5. Take the user's identity from the verified token and never from the request body.
6. Request limits don't control LLM cost on their own. Count tokens per customer as well.
7. A `502` usually means your function's reply has the wrong shape, a `504` means it was too slow, and an error that appears only in the browser usually means CORS.

**What a real AI Engineer takes away:** when you design an AI endpoint, first find out how long the slowest answer takes and who is allowed to ask. Those two answers decide the API type, the pattern and most of the security.

---

### References

- [Choose between REST APIs and HTTP APIs](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-vs-rest.html)
- [Stream the integration response for your proxy integrations](https://docs.aws.amazon.com/apigateway/latest/developerguide/response-transfer-mode.html)
- [Configure a Lambda proxy integration with response streaming](https://docs.aws.amazon.com/apigateway/latest/developerguide/response-streaming-lambda-configure.html)
- [HTTP API quotas](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-quotas.html)
- [WebSocket API quotas](https://docs.aws.amazon.com/apigateway/latest/developerguide/apigateway-execution-service-websocket-limits-table.html)
- [How to increase the integration timeout](https://repost.aws/knowledge-center/api-gateway-timeout-limit)

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Serverless applications.

**Previous:** [10: AWS Lambda](10_lambda.md) · **Next:** [12: Amazon DynamoDB](12_dynamodb.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_03_serverless_applications/11_api_gateway.md)*
