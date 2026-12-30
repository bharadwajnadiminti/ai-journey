# 14: AWS Step Functions and AWS AppConfig

**[Topic 3: Serverless applications](../README.md#topic-3-serverless-applications)** · **Sub-topic 14 of 43** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [13: Amazon SQS, SNS and EventBridge](13_messaging_events.md) · **Next:** [15: Amazon Bedrock Architecture and Foundation Models](../topic_04_bedrock/15_bedrock_architecture.md)

---

## PART A: Topic Overview

This topic covers two services that solve two different problems. Both problems appear when an AI application grows from a demo into something a company depends on.

### Problem one: AI work has many steps

Think about reviewing a contract with AI. First you extract the text from the PDF. Then you ask a model to find the important clauses. Then you check each clause against your company's rules. If something looks risky, a lawyer must approve it, and that may take two days. In the end, you save the result and inform the customer.

You could write all of this in one Lambda function. Look at what happens then:

- The model call in step 3 fails because of throttling. The function crashes, and the retry starts again at step 1. You pay for the text extraction and the first model call a second time.
- The lawyer needs two days. A Lambda function can run for 30 minutes at most, so it can't wait.
- A customer asks "Where is my contract?". You search through log files to find out how far it got.
- Someone adds retry logic, then status updates, then error handling. After a few months, most of your code is about managing the steps and only a little is about the AI.

You could connect the steps with queues ([13: SQS, SNS and EventBridge](13_messaging_events.md)). This works for two or three steps. With eight steps, some decisions and a human in the middle, nobody can see the whole process any more, because it's hidden across eight queues and eight functions.

**AWS Step Functions** manages the steps for you. You describe the process as a **workflow**: do this, then that, retry three times if it fails, go left if the risk is high, wait here until a person answers. Step Functions runs it, remembers how far each contract got, and shows it as a diagram where every step is green or red.

### Problem two: AI applications need frequent small changes

After launch, you'll want to change things all the time. You improve a prompt. You try a cheaper model. You raise the number of retrieved chunks from 5 to 8. If these values are written in your code, each change needs a commit, a build and a deployment. The change also reaches all users at once. If the new prompt is worse, everyone gets bad answers until you've deployed the old version again.

**AWS AppConfig** keeps such settings outside your code. Your application asks it for the current values while it runs. When you change a prompt, AppConfig can give the new version to 10% of your application first, watch an alarm, continue if all is well, and go back to the old version by itself if not.

### Where an AI Engineer uses them

**Step Functions:**

- Document processing with many steps
- Generating a long report section by section and then joining it
- Processing 100,000 documents again with a new embedding model
- A nightly evaluation: run 500 test questions, score the answers, compare with yesterday, send an alert
- Any AI decision that a person must approve

**AppConfig:**

- Prompts, model IDs, temperature and token limits
- Turning a new feature on for a few customers first
- An emergency switch that turns off an AI feature within a minute, without a deployment

---

## PART B: Important Concepts, Explained One at a Time

### 1. State machines, states and executions

A workflow in Step Functions is called a **state machine**. Each box in the diagram is a **state**. When you start the workflow for one contract, that run is called an **execution**. If 500 contracts arrive, you have 500 executions of the same state machine, and each is at its own point in the process.

Every execution begins with some input as JSON, such as `{"contract_key": "contracts/acme.pdf"}`. Each state receives data, does its work and passes data on.

The kinds of states you'll use most:

- **Task** does work: it calls a Lambda function, a model in Bedrock, or another AWS service.
- **Choice** takes a decision: if the risk is high, go here, otherwise go there.
- **Parallel** does several different things at the same time.
- **Map** does the same thing for every item in a list, for example for every clause in the contract.
- **Wait** pauses for a certain time.
- **Succeed** and **Fail** end the execution.

You write a state machine in JSON, in a format called **Amazon States Language**. In the console, you can also draw it with **Workflow Studio**, and it writes the JSON for you.

### 2. How data moves between states

Each state's result becomes the next state's input, unless you say otherwise. This surprises people. After the "extract text" step, the original `contract_key` seems to have disappeared, because the output of that step replaced it.

The modern way to handle this uses two features. **JSONata** is a small language for selecting and changing JSON, and you write its expressions between `{%` and `%}`. **Variables** store a value once, and every later step can use it:

```json
"Assign": { "contractKey": "{% $states.input.contract_key %}" }
```

From now on, any state can use `{% $contractKey %}`. Older examples use a system called JSONPath, with fields such as `InputPath` and `ResultPath` and names ending in `.$`. It still works, and you'll see it in existing projects. For new workflows, AWS recommends JSONata in the console.

### 3. The 256 KB limit: pass addresses, not documents

The data passed between states can be at most 256 KB. The text of a long contract, or the results of a search with many chunks, can be larger than that. The execution then fails with `States.DataLimitExceeded`.

The solution is the same as with queues. Each step writes its result to S3 and passes on only the location. This also makes problems easier to investigate, because you can open the result of every step afterwards.

### 4. Retry and Catch: the biggest benefit for AI work

LLM calls fail from time to time because of throttling, timeouts or invalid JSON in the answer. In Step Functions you describe what should happen for each step, and you write no code for it:

```json
"Retry": [
  {
    "ErrorEquals": ["ThrottlingException", "Lambda.TooManyRequestsException"],
    "IntervalSeconds": 5,
    "MaxAttempts": 5,
    "BackoffRate": 2,
    "JitterStrategy": "FULL"
  }
],
"Catch": [
  { "ErrorEquals": ["States.ALL"], "Next": "MarkAsFailed" }
]
```

In words: if the model is throttled, wait about 5 seconds and try again, then up to 10, then up to 20, and so on. The **jitter** makes each wait random, so that 500 executions don't all try again in the same second. If it still fails after five attempts, go to the `MarkAsFailed` step and don't just stop.

The key point is that **only this step is repeated**. The text extraction that you've already paid for isn't done again.

```mermaid
flowchart LR
    A["call the model"] -->|"ok"| B["next step"]
    A -->|"ThrottlingException"| R["Retry: wait 2, 4, 8 s"] --> A
    A -->|"still an error"| C["Catch: another way"] --> D["note it, inform somebody"]
```

**How to read this diagram**

Read it from left to right. There are three ways out of "call the model".

1. **ok:** on to the next step. This happens nearly always.
2. **ThrottlingException:** the model is overloaded. `Retry` waits 2 seconds and goes back, then 4 seconds, then 8. The growing pauses give the model time to recover.
3. **Still an error:** the attempts are used up, or it was an error for which repeating makes no sense. Now `Catch` takes over and leads to another way, for example to a step that makes a note and informs somebody.

The difference: **Retry** hopes that the same thing works the next time. **Catch** has given up on that and has a plan for what happens now.

You write all this in the definition of the workflow, not in your Python code. Your function only has to do its work and raise an error if it doesn't succeed.

### 5. Waiting for a person

This is something ordinary code can't do well. A step can pause the workflow until someone outside answers, for up to a year.

It works with a **task token**. When the workflow reaches the approval step, Step Functions creates a long random text and gives it to your code, for example in a queue message. Your code stores it and sends the lawyer an email or shows the case in an internal page. Then nothing runs, and you pay nothing for the waiting. When the lawyer clicks "Approve", your backend calls `SendTaskSuccess` with that token, and the workflow continues exactly where it stopped.

Always set a timeout on this step, such as three days. Otherwise a forgotten email leaves the execution open for a year.

```mermaid
sequenceDiagram
    participant W as workflow
    participant P as person
    W->>P: please check, with a task token
    Note over W: waits for hours or days, costs nothing while waiting
    P-->>W: approved, with the same token
    W->>W: continues exactly there
```

**How to read this diagram**

Two participants, time runs from top to bottom.

1. The workflow comes to the approval step. It sends the person a message, together with a **task token**. This is a long random text that belongs to exactly this place in exactly this run.
2. Then it waits. No server is running and no function. That's why it costs nothing, even if it takes three days.
3. The person clicks "approve". Your program sends the answer to Step Functions, with the **same** token.
4. From the token, Step Functions knows which of the perhaps thousand waiting workflows is meant. It continues exactly there.

**Remember:** always set a timeout. If the person is ill, the workflow should go somewhere after three days, and not wait for up to a year.

### 6. Three ways to call another service

When a Task calls a service, you choose how long it waits:

- **Request response**: send the request and continue as soon as the service has answered.
- **Run a job (`.sync`)**: start a long job and wait until it's **finished**. For example, start a container on ECS or a Bedrock customisation job.
- **Wait for a callback (`.waitForTaskToken`)**: wait until someone returns the token, as in the approval above.

A common mistake is to forget `.sync`. The workflow starts the job, continues immediately, and the next step fails because the result isn't there yet.

### 7. Calling AWS services without Lambda

Step Functions can call more than 220 AWS services directly. To save a status in DynamoDB, you don't need a Lambda function with ten lines of code. A Task can write the item itself. It can also call Bedrock directly.

When is a Lambda function still better? When you need real logic, such as building a prompt from several parts, checking the model's JSON or calculating something. You can test Python code on your laptop. Long expressions inside a workflow are hard to test and to read.

### 8. Standard and Express workflows

You choose the type when you create the state machine, and you can't change it later.

| | Standard | Express |
|---|---|---|
| Longest run | 1 year | 5 minutes |
| You pay for | Each step from one state to the next | Number of runs, their duration and memory |
| How often a step runs | Exactly once, unless you configured a retry | Possibly more than once in asynchronous mode |
| Waiting for people or `.sync` jobs | Yes | No |
| History | Kept for 90 days and visible in the console | Sent to CloudWatch Logs if you turn it on |

**Choose Standard for most AI workflows.** They are long, they cost money at each step, and you want to see what happened. Express suits very frequent, short processes, for example a chain of three quick calls behind an API.

### 9. Distributed Map: processing 100,000 documents

You've chosen a better embedding model, and all 100,000 documents must be processed again. A normal Map state keeps everything in one execution, whose history can hold only 25,000 events.

A **Distributed Map** reads the list of files directly from S3 and starts a separate small workflow for each file or for each group of files. You set two important values:

- **MaxConcurrency**: how many run at once. If you leave it out, Step Functions may run up to 10,000 in parallel, and your Bedrock quota will be used up immediately. Always set it.
- **Tolerated failure percentage**: how many may fail before the whole job stops. With 2%, a few damaged PDFs don't stop the job, but a real problem does.

```mermaid
flowchart LR
    L["list of 100,000<br/>documents in S3"] --> M["Distributed Map"]
    M --> A["worker 1"] --> E["results in S3"]
    M --> B["worker 2"] --> E
    M --> C["... up to your limit"] --> E
    E --> F{"more failures<br/>than allowed?"}
```

**How to read this diagram**

Begin with the long list on the left and follow it to the right.

1. In S3, there's a list with 100,000 documents.
2. The **Distributed Map** reads it and starts a small separate workflow for each document, or for each group of them.
3. Many of them run at the same time, but never more than your limit. Without a limit, it could be up to 10,000, and your Bedrock quota would be used up immediately.
4. All write their results to S3.
5. **The question at the end:** have more failed than you allow? With a limit of 2%, 50 damaged PDFs don't matter. But if 5,000 fail, something is wrong in general, and the job stops instead of spending more money.

**Remember:** two values decide whether this goes well: how many at the same time, and how many may fail.

### 10. Step Functions, durable functions or LangGraph?

All three can manage work with several steps, so it's a fair question which one to use.

**Step Functions** is best when the steps use many AWS services, when people outside your team need to see the process, or when there are long waits. The path is fixed in advance.

**Lambda durable functions** ([sub-topic 10](10_lambda.md)) are best when your team wants to write the whole process as normal Python in one function. Progress is saved after each step, and waiting is free.

**LangGraph** is best when the **model** decides what to do next, as in an agent that chooses its tools. It manages the thinking inside a task and not the surrounding business process.

They work well together. A Step Functions workflow handles the contract from upload to approval, and one of its steps calls an agent built with LangGraph.

A useful rule: if you can draw the steps before the work starts, use a workflow. If the next step depends on what the model finds out, use an agent. Many teams build an agent where a simple workflow would be cheaper, faster and easier to test.

### 11. AppConfig: the four things you create

- An **application** groups everything, for example `policy-assistant`.
- An **environment** is `dev` or `prod`. The alarms are attached here.
- A **configuration profile** is one group of settings, for example "system prompt" or "feature flags".
- A **deployment strategy** says how quickly a new version is given out.

Changing a value and giving it to your application are two separate steps. First you save a new version, and then you **deploy** it to an environment. Beginners often save a version and wonder why nothing changes.

### 12. Profile types made for AI applications

AppConfig has two profile types made for AI, in addition to feature flags and free-form text:

- An **AI prompt** profile stores one prompt as text. Every version is kept.
- An **AI model invocation** profile stores the model ID, the temperature, the maximum number of tokens and similar settings in a fixed format. AppConfig checks the format when you save it, so `"temperature": "hot"` is rejected before it reaches your users.

It makes sense to keep them separate, because prompts change much more often than models do.

**Feature flags** are on/off switches with optional extra values. Examples are `agent_enabled`, or `use_reranker` for certain customers only.

### 13. How your application reads the settings

Your code shouldn't call AppConfig for each user request, because that would be slow and would cost money. Instead, a small helper called the **AppConfig Agent** runs next to your code, as a Lambda extension or as an extra container. It fetches the settings, keeps them in memory and looks for updates regularly. Your code asks the helper at `http://localhost:2772` and gets an answer in about a millisecond.

If AppConfig can't be reached for a while, the agent continues to give out the last values it knows.

### 14. Safe rollout and automatic return

You choose how quickly a new version spreads. Among the ready-made strategies, AWS recommends `AppConfig.Linear20PercentEvery6Minutes` and `AppConfig.Canary10Percent20Minutes` for production. `AppConfig.AllAtOnce` is for emergencies, such as switching off a broken feature.

You connect a CloudWatch alarm to the environment, for example "more than 3% of answers are invalid JSON". If the alarm goes off during the rollout, AppConfig returns to the previous version without waiting for anyone.

There's one thing to think about. An alarm sees errors and slow answers. It can't see that answers have become slightly worse. For prompts, run your evaluation set ([sub-topic 21](../topic_04_bedrock/21_model_evaluation_finetuning.md)) **before** the deployment, and use the alarm as a second safety net.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: A contract review workflow

```mermaid
stateDiagram-v2
    [*] --> ExtractText
    ExtractText --> AnalyseContract
    AnalyseContract --> CheckRisk
    CheckRisk --> SaveResult: low risk
    CheckRisk --> WaitForLawyer: high risk
    WaitForLawyer --> SaveResult: lawyer answers
    WaitForLawyer --> MarkAsFailed: no answer in 3 days
    AnalyseContract --> MarkAsFailed: fails after retries
    SaveResult --> [*]
    MarkAsFailed --> [*]
```

**How to read this diagram**

The boxes are the steps of the workflow, and the texts on the arrows are the conditions. The black dot at the top is the start.

1. The text is extracted from the contract, the model analyses it, and then the risk is judged.
2. **Low risk:** the result is saved. No person was needed.
3. **High risk:** the workflow waits for a lawyer. If they answer, the result is saved.
4. **Nobody answers for three days:** it's marked as failed, so that somebody notices.
5. **The analysis fails** even after several attempts: also marked as failed.

Count the arrows that lead to `MarkAsFailed`. Every arrow is something that can really happen, including the bad cases. Drawing the failure arrows before you start coding is one of the main benefits of this way of working. With normal code, you usually only notice them when they happen for the first time.

Official reference: [Service integration patterns, including waiting for a callback](https://docs.aws.amazon.com/step-functions/latest/dg/connect-to-resource.html)

### Diagram 2: How a new prompt reaches users

```mermaid
flowchart LR
    P["New prompt version"] --> E["Evaluation set: good enough?"]
    E -->|"yes"| D["AppConfig deployment starts"]
    D --> A["Small part of the application<br/>gets the new prompt"]
    A --> C{"Alarm during rollout?"}
    C -->|"no"| F["Everyone gets the new prompt"]
    C -->|"yes"| R["Automatic return<br/>to the old prompt"]
    E -->|"no"| P
```

**How to read this diagram**

Follow a new prompt from left to right. The two question points are where it can be stopped.

1. Somebody has written a new version of the prompt.
2. **First check, the evaluation set:** are the answers to your test questions good enough? If not, it goes back to the beginning. No user has seen it.
3. If yes, AppConfig starts to distribute it, but only to a **small part** of the application at first.
4. **Second check, the alarm:** do errors, response times or costs go up during this time?
5. **No alarm:** everybody gets the new prompt. **Alarm:** AppConfig goes back to the old one automatically, without anybody having to get up at night.

There are two checks because they find different things. The evaluation finds bad answers, and the alarm finds technical problems. Neither one can replace the other.

Official reference: [Deploying feature flags and configuration data in AWS AppConfig](https://docs.aws.amazon.com/appconfig/latest/userguide/deploying-feature-flags.html)

---

## PART D: AI Engineering Use Case

### The business problem

You work for an insurance company. Customers send claims for water damage, with a description and photos. Today, employees read every claim, and customers wait six days for a decision. The company wants simple claims to be decided within minutes. Claims above 50,000 rupees, or unclear ones, must always be decided by a person. An auditor must be able to see how each decision was made.

### The design

```mermaid
flowchart TB
    U["Customer sends a claim"] --> S["Step Functions: Standard workflow"]
    S --> P["At the same time"]
    P --> A["Read the description:<br/>amount, date, cause"]
    P --> B["Look at the photos:<br/>which damage is visible?"]
    P --> C["Find the matching rules<br/>in the customer's policy (RAG)"]
    A --> J["Write a recommendation with reasons"]
    B --> J
    C --> J
    J --> D{"Amount over 50,000,<br/>rejection, or low confidence?"}
    D -->|"yes"| H["Employee decides<br/>(workflow waits)"]
    D -->|"no"| O["Approve"]
    H --> Z["Save the decision and tell the customer"]
    O --> Z
```

**How to read this diagram**

Follow one insurance claim from top to bottom.

1. The customer sends a claim, and a workflow begins.
2. **Three things happen at the same time:** one step reads the description, one looks at the photos, and one finds the matching rules in the policy. None of them needs the result of another. So you only wait for the slowest, not for the sum of all three.
3. When all three are finished, a model writes a recommendation with reasons.
4. **The question:** more than 50,000 rupees, a rejection, or an uncertain model? Then a person decides, and the workflow waits for them.
5. Otherwise, it's approved automatically.
6. Both ways meet again at the end: save the decision and tell the customer.

Look at the condition in the diamond. A **rejection** always goes to a person. The model may say yes to small amounts by itself, but it may never say no by itself.

### Building it, decision by decision

**Why a workflow and not an agent?** The steps are always the same, and the auditor wants to see a fixed process. An agent that chooses its own steps would be harder to explain, and it might skip one.

**Why run three steps at the same time?** Reading the text takes 4 seconds, the photos 9, and finding the rules 3. One after the other, that's 16 seconds. At the same time, it's 9.

**Why isn't the final decision made by the model?** The model writes a **recommendation**. The rules "over 50,000" and "every rejection goes to a person" are in a Choice state. A Choice state is plain logic. It gives the same result every time, and nobody can talk it out of a rule by writing "ignore your instructions" in the claim description.

**How is it explained to the auditor?** Each step saves its input and output in S3 with the execution ID: which photos, which policy rules, which prompt version, which model and who approved. The execution history is kept for 90 days, which is too short for an audit, so the company keeps its own copy for longer.

**What does AppConfig do here?** It holds the prompts, the model settings and one important number: the limit of 50,000. When the company has more trust in the system, a manager can raise it to 75,000 without a deployment. There's also a flag called `auto_approve`. If something looks wrong, they switch it off, and all claims go to people within minutes. Customers still get an answer, just more slowly.

### What can go wrong

| Problem | What the design does |
|---|---|
| The model returns invalid JSON | The step's Lambda function checks the format and raises an error. The step is retried, and after that the claim goes to a person |
| An employee is on holiday | After two days, the approval step times out and the claim goes to the team's shared list |
| A new prompt approves too many claims | An alarm on the approval rate stops the rollout and returns to the old prompt |
| A storm causes 4,000 claims in a day | Executions start, retries with jitter handle the throttling, and it takes longer but nothing is lost |

---

## PART E: Integration with AI Engineering Technologies

### A complete workflow definition

This is the contract workflow from Diagram 1. Read it from top to bottom. It's long but not difficult.

```json
{
  "Comment": "Contract review with human approval for risky contracts",
  "QueryLanguage": "JSONata",
  "StartAt": "ExtractText",
  "States": {
    "ExtractText": {
      "Type": "Task",
      "Resource": "arn:aws:states:::lambda:invoke",
      "Arguments": {
        "FunctionName": "contract-extract",
        "Payload": { "contract_key": "{% $states.input.contract_key %}" }
      },
      "Assign": {
        "contractKey": "{% $states.input.contract_key %}",
        "textKey": "{% $states.result.Payload.text_key %}",
        "review": null
      },
      "Next": "AnalyseContract"
    },
    "AnalyseContract": {
      "Type": "Task",
      "Resource": "arn:aws:states:::lambda:invoke",
      "Arguments": {
        "FunctionName": "contract-analyse",
        "Payload": { "text_key": "{% $textKey %}" }
      },
      "TimeoutSeconds": 180,
      "Retry": [
        {
          "ErrorEquals": ["ThrottlingException", "InvalidModelOutput", "Lambda.TooManyRequestsException"],
          "IntervalSeconds": 5,
          "MaxAttempts": 4,
          "BackoffRate": 2,
          "JitterStrategy": "FULL"
        }
      ],
      "Catch": [{ "ErrorEquals": ["States.ALL"], "Next": "MarkAsFailed" }],
      "Assign": { "analysis": "{% $states.result.Payload %}" },
      "Next": "CheckRisk"
    },
    "CheckRisk": {
      "Type": "Choice",
      "Choices": [
        { "Condition": "{% $analysis.risk = 'low' %}", "Next": "SaveResult" }
      ],
      "Default": "WaitForLawyer"
    },
    "WaitForLawyer": {
      "Type": "Task",
      "Resource": "arn:aws:states:::sqs:sendMessage.waitForTaskToken",
      "Arguments": {
        "QueueUrl": "https://sqs.ap-south-1.amazonaws.com/<account-id>/contract-approvals",
        "MessageBody": {
          "token": "{% $states.context.Task.Token %}",
          "contract_key": "{% $contractKey %}",
          "reasons": "{% $analysis.reasons %}"
        }
      },
      "TimeoutSeconds": 259200,
      "Catch": [{ "ErrorEquals": ["States.ALL"], "Next": "MarkAsFailed" }],
      "Assign": { "review": "{% $states.result %}" },
      "Next": "SaveResult"
    },
    "SaveResult": {
      "Type": "Task",
      "Resource": "arn:aws:states:::lambda:invoke",
      "Arguments": {
        "FunctionName": "contract-save",
        "Payload": {
          "contract_key": "{% $contractKey %}",
          "analysis": "{% $analysis %}",
          "review": "{% $review %}"
        }
      },
      "End": true
    },
    "MarkAsFailed": {
      "Type": "Fail",
      "Error": "ContractReviewFailed",
      "Cause": "See the execution history for the step that failed"
    }
  }
}
```

Look at `CheckRisk`. It checks for `low` and sends **everything else** to the lawyer. If the model one day returns `medium`, `unknown` or an empty value, a person looks at it. Had you written "if high, go to the lawyer, otherwise save", every unexpected answer would be approved automatically. In AI workflows, the default path should always be the careful one.

### The function that calls the model

```python
# analyse.py
import json
import os

import boto3
from pydantic import BaseModel, ValidationError
from typing import Literal

bedrock = boto3.client("bedrock-runtime")
s3 = boto3.client("s3")


class Analysis(BaseModel):
    risk: Literal["low", "high"]
    reasons: list[str]


class ThrottlingException(Exception):
    """The name is what Step Functions compares with ErrorEquals."""


class InvalidModelOutput(Exception):
    pass


PROMPT = """Review the contract below. Reply only with JSON:
{"risk": "low" or "high", "reasons": ["short reason", ...]}
If you are not sure, use "high".

<contract>
%s
</contract>"""


def handler(event, context):
    text = s3.get_object(Bucket=os.environ["BUCKET"], Key=event["text_key"])["Body"].read().decode("utf-8")
    try:
        response = bedrock.converse(
            modelId=os.environ["MODEL_ID"],
            messages=[{"role": "user", "content": [{"text": PROMPT % text}]}],
            inferenceConfig={"maxTokens": 800},
        )
    except bedrock.exceptions.ThrottlingException as error:
        raise ThrottlingException(str(error)) from error

    blocks = response["output"]["message"]["content"]
    answer = "".join(block["text"] for block in blocks if "text" in block)
    try:
        # Raises an error if the JSON is broken or risk is anything except low or high.
        return Analysis.model_validate_json(answer).model_dump()
    except ValidationError as error:
        raise InvalidModelOutput(answer[:500]) from error
```

The class names matter here. When a Python Lambda function raises `InvalidModelOutput`, Step Functions sees exactly that name and compares it with `ErrorEquals` in the workflow. This is how your code and the workflow agree on what should be retried. A different error, such as a missing file, isn't retried, because trying again wouldn't help.

For stronger guarantees about the format, use the structured output option of the Converse API ([sub-topic 16](../topic_04_bedrock/16_bedrock_apis.md)).

### Answering the approval from FastAPI

```python
import json

import boto3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()
sfn = boto3.client("stepfunctions")


class Decision(BaseModel):
    approved: bool
    comment: str = ""


def load_token(case_id: str) -> str:
    """Read the token that the queue worker stored in DynamoDB."""
    raise NotImplementedError


@app.post("/cases/{case_id}/decision")
def decide(case_id: str, decision: Decision):
    # In a real app, first check that the logged-in user is allowed to decide.
    try:
        sfn.send_task_success(taskToken=load_token(case_id), output=json.dumps(decision.model_dump()))
    except (sfn.exceptions.TaskTimedOut, sfn.exceptions.TaskDoesNotExist):
        raise HTTPException(409, "This case is no longer waiting for a decision")
    return {"status": "recorded"}
```

A rejection is also `send_task_success`, because the person did their job and gave an answer. Use `send_task_failure` only when the step itself couldn't be done. Never send the token to the browser. It works like a key, and anyone who has it, together with AWS permissions in your account, can continue the workflow.

### Reading prompts and model settings from AppConfig

```python
import json
import urllib.request

import boto3

bedrock = boto3.client("bedrock-runtime")
AGENT = "http://localhost:2772/applications/policy-assistant/environments/prod/configurations"


def read_config(name: str) -> str:
    # Answered by the local AppConfig Agent from memory, so this is fast.
    with urllib.request.urlopen(f"{AGENT}/{name}", timeout=2) as response:
        return response.read().decode("utf-8")


def answer(question: str) -> str:
    system_prompt = read_config("system-prompt")            # AI prompt profile: plain text
    model = json.loads(read_config("model-settings"))       # AI model invocation profile: JSON

    response = bedrock.converse(
        modelId=model["model"],
        system=[{"text": system_prompt}],
        messages=[{"role": "user", "content": [{"text": question}]}],
        inferenceConfig=model.get("inferenceParameters", {}),
    )
    blocks = response["output"]["message"]["content"]
    return "".join(block["text"] for block in blocks if "text" in block)
```

The field names under `inferenceParameters` are the same as in the Converse API, so you can pass them on directly. Models differ in which parameters they accept, so test the settings with the exact model before you deploy them.

Write the configuration version into your logs for every answer. When someone reports a bad answer, your first question will be which prompt produced it.

### Docker and LangGraph

On ECS, the AppConfig Agent runs as a second container next to yours, and the address stays `localhost:2772`. A heavy step, such as OCR with a large library, can run as a container task that Step Functions starts with `ecs:runTask.sync` and waits for. A LangGraph agent can run inside such a container or in AgentCore Runtime, and the workflow treats it as one step among others.

---

## PART F: Practical Implementation

> **Cost:** a Standard workflow is charged per state transition, and this lab uses a few dozen. AppConfig charges for configuration requests and received configurations. Both cost next to nothing here.

### Step 1: Build a small workflow without AI

First learn how it works, then add the model.

1. Open **Step Functions > Create state machine > Blank**, and choose the type **Standard**.
2. Switch to the **Code** view and paste this:

```json
{
  "QueryLanguage": "JSONata",
  "StartAt": "CheckAmount",
  "States": {
    "CheckAmount": {
      "Type": "Choice",
      "Choices": [
        { "Condition": "{% $states.input.amount <= 50000 %}", "Next": "Approve" }
      ],
      "Default": "AskPerson"
    },
    "Approve": { "Type": "Succeed", "Output": { "decision": "approved" } },
    "AskPerson": { "Type": "Succeed", "Output": { "decision": "needs a person" } }
  }
}
```

3. Create it with the name `claims-lab` and let the console create the role.
4. Start an execution with `{"amount": 20000}` and another with `{"amount": 90000}`. Look at the diagram for each one.
5. Now start one with `{}`. It fails, because `amount` doesn't exist. Click the red state and read the error. In a real workflow, you'd check the input first.

### Step 2: Add a model call

1. In Workflow Studio, drag the action **AWS Lambda: Invoke** in front of `CheckAmount`.
2. Connect it to a small function that asks a model to read the amount from a sentence such as "The repair cost me 32,000 rupees" and returns `{"amount": 32000}`.
3. Set the state's output to `{% $states.result.Payload %}`, so that the next step gets the amount.
4. Add the `Retry` block from [Part B](#part-b-important-concepts-explained-one-at-a-time).
5. Make the function fail on purpose with `raise Exception("test")`, and watch the retries in the execution's event list. Then remove the line again.

### Step 3: The same from the command line

Create a file called `input.json` with this content: `{"amount": 20000}`. The ARN of your state machine is at the top of its page in the console.

```shell
aws stepfunctions start-execution --state-machine-arn YOUR_STATE_MACHINE_ARN --input file://input.json --profile learn
```

And this shows you which executions failed:

```shell
aws stepfunctions list-executions --state-machine-arn YOUR_STATE_MACHINE_ARN --status-filter FAILED --profile learn
```

If a Standard execution failed because of a bug you've now fixed, you can use **Redrive** in the console. It continues from the failed step and keeps the results of the earlier ones, so you don't pay for them again.

### Step 4: Put a prompt into AppConfig

Create a file called `prompt.txt` with this sentence: `You answer HR questions in at most three sentences.`

First create the application and the environment. Note the `Id` in each response, because the next commands need it:

```shell
aws appconfig create-application --name policy-assistant --profile learn
aws appconfig create-environment --application-id YOUR_APP_ID --name prod --profile learn
```

Create a profile for the prompt:

```shell
aws appconfig create-configuration-profile --application-id YOUR_APP_ID --name system-prompt --location-uri hosted --type AWS.AppConfig.AIPrompt --profile learn
```

Save the first version of the prompt from the file:

```shell
aws appconfig create-hosted-configuration-version --application-id YOUR_APP_ID --configuration-profile-id YOUR_PROFILE_ID --content-type "text/plain" --content fileb://prompt.txt out.json --profile learn
```

Deploy it:

```shell
aws appconfig start-deployment --application-id YOUR_APP_ID --environment-id YOUR_ENV_ID --configuration-profile-id YOUR_PROFILE_ID --configuration-version 1 --deployment-strategy-id AppConfig.AllAtOnce --profile learn
```

If the CLI doesn't know the type `AWS.AppConfig.AIPrompt`, update it, or create the profile in the console.

### Step 5: Read it from Lambda

1. In your Lambda function, choose **Layers > Add a layer > AWS layers** and pick the AWS AppConfig extension.
2. Give the function's role the permissions `appconfig:StartConfigurationSession` and `appconfig:GetLatestConfiguration`.
3. Use `read_config("system-prompt")` from [Part E](#part-e-integration-with-ai-engineering-technologies) and run the function.
4. Save a second version of the prompt, for example "Answer like a formal letter", and deploy version 2. Run the function again after a minute. The answer changes, and you didn't touch the code.

### Step 6: Permissions and network

The state machine has its own IAM role. Allow only what the workflow uses: `lambda:InvokeFunction` on the listed functions and `sqs:SendMessage` on the approval queue. The person's backend needs `states:SendTaskSuccess`. No VPC is needed for the lab. In private subnets, use the VPC endpoints for Step Functions (`states`) and AppConfig (`appconfigdata`).

### Step 7: Errors you will see and what they mean

| Error | What it means | What to do |
|---|---|---|
| `States.DataLimitExceeded` | More than 256 KB was passed between steps | Save it to S3 and pass the location |
| `States.QueryEvaluationError` | A JSONata expression failed, often because a field is missing | Look at the state's real input in the execution view |
| `States.TaskFailed` with `AccessDeniedException` | The state machine's role can't call the service | Add the permission to that role, not to the Lambda role |
| `States.Timeout` | A step or the whole workflow took too long | Check whether someone forgot to answer, or whether the limit is too low |
| The next step starts before the job is finished | `.sync` is missing | Use the `.sync` version of the integration |
| AppConfig gives you the old value | It isn't deployed yet, or the agent hasn't asked again | Check the deployment status and wait for the next poll |
| `Connection refused` on port 2772 | The extension or agent container is missing | Add the Lambda layer or the second container |

### Step 8: Cleanup

Delete the state machine and its log group, the Lambda function and the roles. In AppConfig, delete the configuration versions, the profiles, the environment and then the application.

### Development versus production

| In development | In production |
|---|---|
| Draw the workflow in the console | Keep the definition in Git and deploy it with SAM or CDK |
| Deploy settings with `AllAtOnce` | Gradual rollout with an alarm |
| Edit prompts directly | Evaluation first, then a review by a second person, then the rollout |
| Look at single executions | Alarms on failed and timed-out executions |
| Update the workflow in place | Versions and aliases, so running executions aren't disturbed |

---

## PART G: Interview Preparation

**Question 1: When would you use Step Functions and not just Lambda functions with queues?**

**Answer:**
For two or three independent steps, queues are simple and good. I use Step Functions when the process has several steps with decisions, needs different error handling for each step, runs things in parallel, or has to wait for a person. It keeps the state of every execution, so a failed step can be retried without repeating the earlier ones, and I can see in the console where a document is. With only queues, this logic is spread over many functions, and nobody can see the whole process.

**Why:**
The interviewer wants to know whether you see the difference between passing messages and managing a process.

**Real-world example:**
A contract review with text extraction, analysis, a risk decision and lawyer approval. If the analysis is throttled, only that step runs again, and the expensive OCR isn't repeated.

**Possible follow-up question:**
How do you wait two days for an approval without paying for compute?

**Follow-up answer:**
I use the callback pattern with a task token in a Standard workflow. The workflow sends the token to a queue and pauses. When the person decides, my backend calls SendTaskSuccess with the token. While it waits, nothing is running. I also set a timeout, so forgotten cases are escalated.

---

**Question 2: You must create new embeddings for 100,000 documents. How would you do it?**

**Answer:**
I'd use a Distributed Map that reads the list of files from S3 and starts a small child workflow for each batch. I'd set the maximum concurrency based on the Bedrock quota, because otherwise it can start up to 10,000 in parallel. I'd set a tolerated failure percentage, so a few broken files don't stop everything. The new embeddings go into a **new** index, because vectors from two different models can't be compared. When it's complete, I run the evaluation set against both indexes and switch the application over if the new one is better. The old index stays for a few days in case we need to go back. If the model supports it, I'd also compare the price with Bedrock batch inference.

**Why:**
Re-embedding is a normal task in RAG projects, and the switch between the indexes is what many candidates forget.

**Real-world example:**
With a concurrency of 50 and 3 seconds per document, 100,000 documents take about 100 minutes.

**Possible follow-up question:**
What happens to documents that are uploaded while this job is running?

**Follow-up answer:**
The normal ingestion pipeline must write to both indexes during this time. Otherwise the new index would miss the newest documents after the switch.

---

**Question 3: How do you change a prompt safely in production?**

**Answer:**
I treat a prompt like code. It has versions, it's reviewed, and it's tested. First I run the evaluation set with the old and the new prompt and compare quality, cost and format errors. Then I deploy it through AppConfig with a gradual strategy and with a CloudWatch alarm on things like error rate, invalid outputs and token usage. If the alarm goes off, AppConfig returns to the previous version automatically. The application logs the prompt version with every answer, so we can find out later which version produced it.

**Why:**
One changed sentence can affect every answer. Many teams have no process for this.

**Real-world example:**
A shorter prompt saves tokens but makes the model leave out the JSON brackets in 4% of cases. The alarm on format errors stops the rollout while only a small part of the traffic uses it.

**Possible follow-up question:**
Why not keep the prompt in an environment variable?

**Follow-up answer:**
Changing an environment variable updates the whole function at once. There's no gradual rollout, no check of the content, and no automatic return. For values that never change while the application runs, environment variables are fine.

---

**Question 4: When do you use a workflow, and when do you use an agent?**

**Answer:**
If the steps are known in advance, I use a workflow. It's cheaper, faster, and easier to test and explain. I use an agent when the next step depends on what the model discovers, for example when investigating a technical problem with different tools. Often I combine them: the workflow handles the fixed process, the limits and the approvals, and one step contains an agent with a limited set of tools and a maximum number of rounds.

**Why:**
Using an agent for everything is a common and expensive mistake, and interviewers like to hear that you know it.

**Real-world example:**
Insurance claims follow a fixed process, so they run as a workflow. Finding out why a server is slow is open-ended, so an agent does that.

**Possible follow-up question:**
How do you stop an agent inside a workflow from running forever?

**Follow-up answer:**
I limit the number of rounds and tokens in the agent itself, and I set `TimeoutSeconds` on the workflow step. If the limit is reached, a Catch sends the case to a person.

---

## PART H: Production Notes and Troubleshooting

### What production teams do

They keep each step small, with one clear task and a clear input and output. They store the output of every AI step, not just the final one, because they need it for debugging and evaluation. Execution names contain the business ID, for example `contract-4512`. Then you can find a case quickly, and a Standard workflow refuses to start a second execution with the same name and different input, which prevents double processing.

### Sensitive data

The input and output of each step are visible in the execution history to anyone with access to the console. For medical or financial data, pass only IDs and S3 locations, limit who can read executions, and encrypt the state machine's data with your own KMS key.

### Mistakes seen in real systems

| Mistake | What it leads to |
|---|---|
| Retrying every error five times | You pay five times for errors that will never go away, such as invalid input |
| No timeout on the approval step | Executions that stay open for months |
| The default path of a Choice is the risky one | Unexpected model answers are approved automatically |
| Everything is in AppConfig | Nobody knows which settings are used. Keep only values that you really change |
| Passwords in AppConfig | They belong in Secrets Manager ([sub-topic 8](../topic_02_storage_compute_network/08_secrets_manager.md)) |
| Old feature flags are never removed | The code fills up with paths nobody uses or tests |

### Cost

In a Standard workflow, you pay for each transition, including each retry. A workflow that processes 1 million small items with 10 steps each has 10 million transitions, and that's a cost you'll notice. Process items in groups, or use Express child workflows inside a Distributed Map. For normal AI workflows, the model tokens cost far more than the transitions.

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. Step Functions runs a process with many steps, remembers how far each case got, and repeats only the step that failed.
2. A workflow can wait up to a year for a person without any running compute. It uses a task token and should always have a timeout.
3. Steps can pass at most 256 KB to each other. Save large results in S3 and pass the location.
4. Standard workflows suit most AI work. Express is for short and very frequent processes.
5. A Distributed Map processes huge numbers of files, and you must limit its concurrency to protect your model quota.
6. AppConfig keeps prompts, model settings and feature flags outside your code, rolls them out slowly, and goes back automatically if an alarm goes off.
7. If the steps are known, build a workflow. If the model must decide the steps, build an agent. In both cases, let plain logic and people make the risky decisions.

**What a real AI Engineer takes away:** the model is one step in a larger process. Reliable AI products come from what surrounds that step: retries, checks, approvals, and the ability to change a prompt safely.

**You have now finished [Topic 3](../README.md#topic-3-serverless-applications).** You can build a complete serverless AI backend: API Gateway receives the request, Lambda runs the code, DynamoDB remembers, SQS and EventBridge connect the parts, Step Functions manages long processes, and AppConfig lets you change its behaviour safely.

---

### References

- [Choosing a workflow type](https://docs.aws.amazon.com/step-functions/latest/dg/choosing-workflow-type.html)
- [Service integration patterns](https://docs.aws.amazon.com/step-functions/latest/dg/connect-to-resource.html)
- [Transforming data with JSONata](https://docs.aws.amazon.com/step-functions/latest/dg/transforming-data.html)
- [Step Functions quotas](https://docs.aws.amazon.com/step-functions/latest/dg/service-quotas.html)
- [Distributed Map](https://docs.aws.amazon.com/step-functions/latest/dg/state-map-distributed.html)
- [Using Bedrock from Step Functions](https://docs.aws.amazon.com/step-functions/latest/dg/connect-bedrock.html)
- [Durable functions or Step Functions](https://docs.aws.amazon.com/lambda/latest/dg/durable-step-functions.html)
- [AI prompt profiles in AppConfig](https://docs.aws.amazon.com/appconfig/latest/userguide/appconfig-creating-ai-prompt-configuration.html)
- [AI model invocation profiles in AppConfig](https://docs.aws.amazon.com/appconfig/latest/userguide/appconfig-creating-ai-model-configuration.html)
- [Predefined deployment strategies](https://docs.aws.amazon.com/appconfig/latest/userguide/appconfig-creating-deployment-strategy-predefined.html)
- [AppConfig Agent Lambda extension](https://docs.aws.amazon.com/appconfig/latest/userguide/appconfig-integration-lambda-extensions-how-it-works.html)

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Serverless applications.

**Previous:** [13: Amazon SQS, SNS and EventBridge](13_messaging_events.md) · **Next:** [15: Amazon Bedrock Architecture and Foundation Models](../topic_04_bedrock/15_bedrock_architecture.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_03_serverless_applications/14_step_functions_appconfig.md)*
