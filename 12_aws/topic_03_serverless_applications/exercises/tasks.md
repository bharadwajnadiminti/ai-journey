# Exercises for Topic 3: Serverless applications

[All topics](../../README.md)

**Sub-topics:** [10: AWS Lambda](../10_lambda.md) · [11: Amazon API Gateway](../11_api_gateway.md) · [12: Amazon DynamoDB](../12_dynamodb.md) · [13: Amazon SQS, SNS and EventBridge](../13_messaging_events.md) · [14: AWS Step Functions and AWS AppConfig](../14_step_functions_appconfig.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | A function that summarises documents | [10](../10_lambda.md), [4](../../topic_02_storage_compute_network/04_amazon_s3.md) | [`lambda_function.py`](lambda_function.py), [`test_lambda.py`](test_lambda.py), [`ex1.md`](ex1.md) | to do |
| Exercise 2 | A chat API with streaming | [11](../11_api_gateway.md), [10](../10_lambda.md), [12](../12_dynamodb.md) | [`template.yaml`](template.yaml), [`app.py`](app.py), [`ex2.md`](ex2.md) | to do |
| Exercise 3 | A queue that forgives mistakes | [13](../13_messaging_events.md), [10](../10_lambda.md) | [`producer.py`](producer.py), [`worker.py`](worker.py), [`ex3.md`](ex3.md) | to do |
| Exercise 4 | A workflow with approval | [14](../14_step_functions_appconfig.md) | [`workflow.asl.json`](workflow.asl.json), [`ex4.md`](ex4.md) | to do |
| Bonus | Everything local, everything tested | [10](../10_lambda.md), [12](../12_dynamodb.md), [13](../13_messaging_events.md) | [`bonus.py`](bonus.py), [`test_bonus.py`](test_bonus.py) | to do |

---

## Exercise 1: A function that summarises documents

**File:** [`lambda_function.py`](lambda_function.py), [`test_lambda.py`](test_lambda.py), [`ex1.md`](ex1.md) · **Sub-topics:** [10](../10_lambda.md), [4](../../topic_02_storage_compute_network/04_amazon_s3.md)

Uploading a file starts a function that writes a summary.

**The full task**

```text
1. S3 event for new files under in/, Lambda, Bedrock, result under out/. Never trigger itself in a loop.
2. Idempotent: the same event twice writes only one result and calls the model only once.
3. Errors: file too large, model throttled, invalid content. Which ones are repeated, which go to the failure target?
4. Measure cold start and warm start with 256, 512 and 1024 MB. Which setting is the cheapest per call?
5. Tests locally with a stored event and a stand-in for the model.
6. In ex1.md: when would Lambda be the wrong choice for this?
```

**Hints**

- The key in the S3 event is URL-encoded.
- Create the clients outside the handler.

**Expected result**

- 20 files at once: 20 results, no duplicates, and the cost of the run in cents.

---

## Exercise 2: A chat API with streaming

**File:** [`template.yaml`](template.yaml), [`app.py`](app.py), [`ex2.md`](ex2.md) · **Sub-topics:** [11](../11_api_gateway.md), [10](../10_lambda.md), [12](../12_dynamodb.md)

Build a small chat API without servers.

**The full task**

```text
1. POST /conversations, GET /conversations, POST /conversations/{id}/messages. Login with a JWT from Cognito.
2. The user ID comes from the token. A foreign conversation returns 404.
3. DynamoDB with one table: write down the access patterns first, then the keys.
4. The answer arrives as a stream. Measure the time to the first word.
5. Limits: requests per second in the gateway, tokens per day and user in DynamoDB with a conditional write.
6. Everything in one template (SAM or CDK). Set it up, test it, delete it.
```

**Hints**

- Check which kind of API currently supports streaming, and how long a request may take.
- For the daily limit: `ADD tokens :n` with a condition.

**Expected result**

- Two users, neither sees the conversations of the other, and the first word comes in under 2 seconds.

---

## Exercise 3: A queue that forgives mistakes

**File:** [`producer.py`](producer.py), [`worker.py`](worker.py), [`ex3.md`](ex3.md) · **Sub-topics:** [13](../13_messaging_events.md), [10](../10_lambda.md)

Process 1,000 documents with a model that's allowed 5 calls at the same time.

**The full task**

```text
1. SQS, Lambda with a maximum concurrency of 5, a dead-letter queue after 3 attempts.
2. Partial failures: 1 bad message in a batch of 10 must not repeat the 9 good ones.
3. Build in mistakes: 5% throttled, 1% permanently broken, 1% take longer than the timeout.
4. The visibility timeout: what happens if it's too short? Show it.
5. An alarm for the dead-letter queue, and a way of processing repaired messages again.
6. In ex3.md: how does EventBridge fit in here, and when would you use SNS?
```

**Hints**

- `ReportBatchItemFailures` for point 2.
- Rule of thumb: visibility timeout at least six times the timeout of the function.

**Expected result**

- 990 finished, 10 in the dead-letter queue, no document twice.

---

## Exercise 4: A workflow with approval

**File:** [`workflow.asl.json`](workflow.asl.json), [`ex4.md`](ex4.md) · **Sub-topics:** [14](../14_step_functions_appconfig.md)

Model a contract check as a Step Functions workflow.

**The full task**

```text
1. Steps: extract text, 4 checks in parallel, summarise, approval by a person, send or refuse.
2. Repetitions with growing pauses for throttling. A separate way for permanent errors.
3. Waiting for the approval with a task token, at most 3 days, then a reminder.
4. Large texts go through S3, not through the state.
5. The prompt version and the limit for the approval come from AppConfig. Change them during operation, and roll back.
6. In ex4.md: the same with LangGraph. What's easier where?
```

**Hints**

- You can test the approval by calling `send_task_success` on the command line.
- The state between steps is limited in size.

**Expected result**

- A run that waits overnight for the approval and costs nothing in the meantime.

---

## Bonus: Everything local, everything tested

**File:** [`bonus.py`](bonus.py), [`test_bonus.py`](test_bonus.py) · **Sub-topics:** [10](../10_lambda.md), [12](../12_dynamodb.md), [13](../13_messaging_events.md)

Test the chat API and the queue completely without an AWS account.

**The full task**

```text
1. Separate your code: a core without boto3, and a thin layer for AWS.
2. Tests for the core with simple stand-ins, under 1 second in total.
3. Tests for the layer with moto: conditional writes, pages, throttling.
4. One single test against real AWS, which sets everything up and deletes it again.
5. Which mistakes does moto not find? Give at least four, with an example from your own code.
```

**Hints**

- Rights, limits, time behaviour and real event formats are good candidates for point 5.

**Expected result**

- More than 40 local tests in under 10 seconds.
