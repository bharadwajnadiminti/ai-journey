# 32: Model Monitoring and SageMaker Pipelines

**[Topic 7: Amazon SageMaker AI](../README.md#topic-7-amazon-sagemaker-ai)** · **Sub-topic 32 of 42** · [All topics](../README.md) · [Exercises for Topic 7](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [31: Training Jobs, Processing Jobs, Model Deployment and Inference](31_sagemaker_workloads.md) · **Next:** [33: Amazon CloudWatch, AWS CloudTrail and AWS X-Ray](../topic_08_monitoring_and_security/33_observability_aws.md)

---

## PART A: Topic Overview

### A model gets worse without anyone changing it

In [31: SageMaker training and inference](31_sagemaker_workloads.md), you deployed a classifier for customer messages. On the day of the launch, it's right in 93 percent of cases. You don't touch it. Half a year later, it's right in only 81 percent of cases. What happened?

Nothing broke. The code is the same, the file is the same, and there's no error in any log. But the **world** has changed. The shop now sells furniture. Customers write about assembly instructions and missing screws. The model learned from old messages, in which these words never appeared.

This is a fundamental difference from normal software. A function that calculates value-added tax gives the same correct result for ten years. A model describes the world **at the time of its training**. The further the world moves away from this, the worse it gets.

The dangerous thing is that nobody notices. The endpoint answers with status 200, in 30 milliseconds, with a label that sounds reasonable. It's just wrong.

### The two parts of this topic

This leads to two questions:

**How do I notice that the model is getting worse?** That's **monitoring**. You record what goes in and out, compare it with the past and raise an alarm if something changes.

**How do I get a better model into production without weeks of manual work?** That's a **pipeline**. It prepares new data, trains, evaluates, and registers the new version, always in the same way, at the push of a button or automatically.

Together, this is called **MLOps**. The word is made up of "machine learning" and "operations". It simply means that you run models as reliably as other software.

### What this has to do with LLMs

You may be thinking: "I use Bedrock and don't train anything. Does this concern me?" Yes, and more than you might think.

An LLM application becomes outdated as well. Users ask about new topics. Documents change. The provider withdraws a model version, and you have to change to a new one. Someone improves the prompt, and three other things get worse.

The principles from this topic apply in exactly the same way: record, compare with a fixed test set, decide automatically, and release only what has proved itself. A pipeline that evaluates a new prompt with 300 questions and stops it if it's worse is the same idea. [35: LLM observability](../topic_08_monitoring_and_security/35_llm_observability_aws.md) deepens this for LLMs.

---

## PART B: Important Concepts, Explained One at a Time

### 1. What can change: three kinds

**The inputs change.** Customers write about new topics, in a new language, or in shorter messages because there's now an app. This is called **data drift**. You can recognise it without knowing the right answers.

**The meaning changes.** The inputs look the same, but the correct answer is a different one. In the past, "Where's my order?" went to the delivery department. Since a reorganisation, it goes to the new service centre. This is called **concept drift**. You recognise it only if you know the right answers.

**Something is technically broken.** The app suddenly sends an empty field, or amounts in paise instead of rupees. This isn't a change in the world but a mistake. It's the most frequent cause of all, and the easiest one to find if you look for it.

So when something looks like drift, always check the third first.

```mermaid
flowchart TB
    A["The results look different"] --> B{"is something<br/>technically broken?"}
    B -->|"yes: empty field, wrong unit"| C["repair it, no new training"]
    B -->|"no"| D{"do the inputs<br/>look different?"}
    D -->|"yes"| E["data drift"]
    D -->|"no, but the right<br/>answer has changed"| F["concept drift"]
```

**How to read this diagram**

You've noticed that the results look different from before. Go through the questions from top to bottom, and don't change the order.

1. **Is something technically broken?** An empty field, or amounts in paise instead of rupees. This is the most frequent cause. You repair the source. A new training would be wrong here, because the model would learn from broken data.
2. **Do the inputs look different?** Customers write in a new language or about a new product. That's **data drift**. You can recognise it without knowing the right answers.
3. **The inputs look the same, but the right answer has changed:** since a reorganisation, "Where's my order?" goes to a different department. That's **concept drift**. You only notice it if you know the right answers.

In the last two cases, new training with new data helps.

### 2. The problem of the right answers

To know whether the model was right, you need the correct answer. It's called **ground truth**. Unfortunately, it usually comes late or never:

- For customer messages, you know after some days which department solved the case.
- For credit defaults, you know after months.
- For many things, you never find out.

So you work on two levels. **Immediately**, you observe what you can see without the right answer: the inputs, how the labels are distributed, how sure the model is. **Later**, when the right answers arrive, you calculate the real quality.

To be able to bring the two together, each prediction needs a **unique ID** that you store with it. Many teams forget this and can never calculate the quality afterwards.

### 3. What you should record

For each prediction, store the ID, the time, the input, the label, the certainty and the **version of the model**. Without the version, you can't say later which model made a mistake.

A real-time endpoint can do this by itself. The function is called **Data Capture**. You choose what percentage of the requests is recorded, and they're written to S3. This also works without Model Monitor.

You can also record it in your own application. That's often better, because you know more there: which user group, which channel, whether the LLM had to help.

Consider data protection. Customer messages contain names and addresses. Store only what you need, encrypted, for a limited time, or remove personal data beforehand.

### 4. Comparing: today against the past

To see a change, you need something to compare with, a **baseline**. Usually, this is the training data or a good week after the launch.

A simple comparison: in the baseline, 40 percent of all messages were about delivery. This week, it's 22 percent. That's noticeable, and somebody should look at it.

For a whole distribution, there's a widely used number, the **Population Stability Index (PSI)**. It summarises how different two distributions are. As a rule of thumb, below 0.1 hardly anything has changed, between 0.1 and 0.25 you should look, and above that the change is considerable. You'll calculate it yourself in [Part E](#part-e-integration-with-ai-engineering-technologies). It's ten lines of Python.

Don't treat such limits as laws of nature. In December, a shop has different messages from those in June, and that's no reason for concern. Limits must fit your business.

### 5. Changes in texts

For numbers and categories, this is simple. But how do you recognise that **texts** have changed?

A good way uses something you already know: **embeddings** ([sub-topic 17](../topic_04_bedrock/17_bedrock_embeddings.md)). You turn a random sample of the old and the new messages into vectors. If the new ones are in a different place, they're about different things.

There are also simpler signals, and they're often enough: the average length, the language, the proportion of unknown words, and above all **how often the model is unsure**. If the proportion of predictions below 0.8 rises from 10 to 25 percent, you know enough.

### 6. Which tools for this?

In many books and courses, you'll read about **SageMaker Model Monitor**. It did exactly this: compare recorded data with a baseline according to a timetable. AWS **no longer offers it to new customers**. The same applies to **SageMaker Clarify** for fairness and explanations. If your company already uses them, they continue to work.

For new projects, AWS recommends a combination:

- **Evidently AI**, an open-source tool for Python. It calculates drift and quality and creates clear reports.
- **MLflow** on SageMaker AI, to store the results next to the training results.
- **CloudWatch**, for your own measured values and alarms.
- **SNS**, for messages, and **EventBridge** as a timer.

For the beginning, it's often enough to calculate two or three values in a small nightly job and send them to CloudWatch. That's exactly what you'll do in the lab. If you need more, you can add Evidently.

### 7. Fairness

A model can be good on average and still treat some groups worse. A classifier for loan applications could be right in 95 percent of cases but reject women more often than men with the same income.

You find this only if you calculate the measured values **separately for each group**. "93 percent overall" can mean 95 percent for messages in English and 71 for those in Hindi. As soon as a model makes decisions about people, this isn't optional. In many countries, it's required by law.

### 8. Why a pipeline?

Imagine that you train the model again, by hand. You download new data, clean it with a notebook, start the training, look at the result, copy the file and change the endpoint. It takes two days. The third time, you forget a step. And your colleague does it differently.

A **pipeline** is this sequence, written down as a program. Each step is a job from [31: SageMaker training and inference](31_sagemaker_workloads.md). SageMaker Pipelines takes care of the order, passes the results on, repeats failed steps and records everything.

You already know the principle from Step Functions ([sub-topic 14](../topic_03_serverless_applications/14_step_functions_appconfig.md)). The difference is that SageMaker Pipelines specialises in models. It knows training jobs, metrics and the model registry. For general processes in an application, take Step Functions. For the way to a model, take Pipelines. And Pipelines itself has no additional charge. You pay for the jobs it starts.

### 9. The steps of a pipeline

A typical pipeline has five steps:

1. **Prepare:** clean the data, divide it into training and test data.
2. **Train.**
3. **Evaluate:** test the new model with the test data and write the result into a file.
4. **Decide:** is the result good enough?
5. **Register:** if yes, enter it in the model registry. If no, stop.

The connection between the steps comes about by itself. If you say "The training gets the output of the preparation", Pipelines knows that the preparation must come first. You don't have to define the order separately.

There are many other step types, for example for Lambda functions, for loops or for waiting for a person.

### 10. Parameters and repeated runs

You want to run the same pipeline with different data or different limits. For this, there are **parameters** with a default value. When starting, you can overwrite them, without changing the code.

If you're working on the last step, you don't want to repeat the training each time. With **caching**, Pipelines recognises that a step with exactly the same inputs has already run and takes the old result. That saves a lot of time and money during development. Be careful, though: if the content of a file changes but its path stays the same, Pipelines doesn't notice. So give data a new path for each version.

### 11. The condition: the most important step

Step 4 is what makes a pipeline safe. Without it, you'd replace a good model automatically with a bad one.

What do you compare with? A fixed limit such as "F1 at least 0.85" is a good start. It's better to compare additionally with **the current model**: "at least as good as the one in production". And both must be tested with the **same current** test data. Comparing today's result with one from half a year ago makes no sense, because the tasks may have become more difficult in the meantime.

Also look at individual groups. A new model can be better on average and at the same time be much worse for refunds.

```mermaid
flowchart LR
    T["train"] --> E["evaluate"] --> C{"better than the<br/>model in use?"}
    C -->|"yes"| R["registry: waiting<br/>for approval"]
    C -->|"no"| S["stop, nothing<br/>is changed"]
```

**How to read this diagram**

Read from left to right. The diamond is what makes the pipeline safe.

1. A new model is trained.
2. It's evaluated with test data.
3. **Is it better than the model in use?** Both are tested with the same current data. Otherwise, you're comparing two different exams.
4. **Yes:** it's entered in the registry and waits for a person's approval.
5. **No:** the pipeline stops. The old model simply continues to run.

Why might a newer model be worse? Perhaps there was a mistake in last month's data. Without the diamond, a bad model would replace a good one automatically at night, and you'd only find out from the customers' complaints.

**Remember:** "no" is a normal result here, and not an error.

### 12. The model registry and approval

A model that passes is entered in the **registry**. It's given a version number in a group, for example "ticket-classifier, version 7". Stored with it are the measured values, the data used and the pipeline run.

It has a status: **waiting for approval**, **approved** or **rejected**. In the beginning, a person should approve. They look at the report and some examples and click. When the status changes, EventBridge can start the deployment.

When everything has run reliably for some months, you can automate the approval for harmless models. For decisions about people or money, a human should remain involved.

### 13. When do you train again?

There are three ways:

**According to a timetable,** for example on the first of the month. It's simple and predictable, and a good beginning.

**When something happens:** an alarm reports drift, or 5,000 new examples have been collected.

**By hand,** for example after launching a new product.

Don't make the mistake of training automatically at every alarm without looking. If the app has a bug and sends empty fields, you'd train a model with broken data. The alarm should first wake a person, or the pipeline must check the data before training.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: The pipeline with its decision

```mermaid
flowchart LR
    D[("New data<br/>in S3")] --> P["Prepare"]
    P -->|"training data"| T["Train"]
    P -->|"test data"| E["Evaluate"]
    T -->|"model"| E
    E --> C{"Good<br/>enough?"}
    C -->|"yes"| R["Register,<br/>wait for approval"]
    C -->|"no"| F["Stop with<br/>an explanation"]
```

**How to read this diagram**

Follow the data from the left. After "Prepare", the way divides.

1. New data arrive in S3 and are prepared.
2. **Training data** go to the training, and a model comes out.
3. **Test data** go directly to the evaluation, past the training.
4. The evaluation gets both: the model and the test data. It calculates how good the model is.
5. **Good enough?** Yes: it's registered and waits for approval. No: the pipeline stops and explains why.

Note the two arrows after "Prepare". The training never sees the test data. That's the only reason why the result can be trusted. If they got into the training by mistake, the model would have wonderful numbers and be bad in reality.

Official reference: [Pipelines overview](https://docs.aws.amazon.com/sagemaker/latest/dg/pipelines-overview.html)

### Diagram 2: The cycle of monitoring and improving

```mermaid
flowchart TB
    EP["Model in production"] -->|"every prediction<br/>with an ID"| S3[("Records in S3")]
    GT["Right answers,<br/>days later"] --> J
    S3 --> J["Nightly job:<br/>calculate drift and quality"]
    J --> CW["CloudWatch"] -->|"limit exceeded"| AL["Alarm to the team"]
    AL --> H{"Look: broken data<br/>or a changed world?"}
    H -->|"broken"| FIX["Repair the source"]
    H -->|"changed"| PL["Start the pipeline"]
    PL -->|"approved"| EP
```

**How to read this diagram**

It's a circle. Begin at the top with the model in production.

1. Each prediction is recorded with an **ID**.
2. The **right answers** often only come days later, for example when an employee has corrected the department. Through the ID, they can be put together with the prediction.
3. A nightly job calculates: have the inputs changed? How many predictions were right?
4. If a limit is exceeded, the team gets an alarm.
5. **A person looks:** are the data broken, or has the world changed?
6. **Broken:** repair the source. **Changed:** start the pipeline and train again. After approval, the new model goes into production, and the circle begins again.

The question in the middle, asked by a person, is the most important point. Without it, every bug in the app would lead to a new and worse model.

Official reference: [Amazon SageMaker Model Monitor availability change (with the recommended replacements)](https://docs.aws.amazon.com/sagemaker/latest/dg/model-monitor-availability-change.html)

---

## PART D: AI Engineering Use Case

### The business problem

The shop from [30: SageMaker AI](30_sagemaker_overview.md) has been using its classifier for seven months. Now the support manager complains: "More and more messages end up in the wrong place." Nobody can say since when, how many or why. The team wants to know this in future **before** the support manager does. And a new model should take one day and not three weeks.

### The design

```mermaid
flowchart LR
    API["API"] --> EP["Classifier"]
    API -->|"ID, text, label,<br/>certainty, version"| S3[("Records")]
    TS["Ticket system"] -->|"who really<br/>solved it"| S3
    S3 --> N["Nightly job"] --> CW["CloudWatch"] --> SNS["Message to the team"]
    SNS -.->|"after checking"| PIPE["Pipeline"]
    PIPE --> REG["Registry"] -->|"approved"| DEP["Deployment<br/>with canary"] --> EP
```

**How to read this diagram**

There are two things that come together at the box "Records", and that's the key to the picture.

1. **What the model said:** the API writes down each prediction, with ID, text, label, certainty and version.
2. **What was right:** the ticket system reports which department really solved the case in the end.
3. The nightly job compares the two and sends the numbers to CloudWatch.
4. If something is wrong, the team gets a message.
5. **The dotted arrow, "after checking":** a person decides whether the pipeline is started. It doesn't start by itself.
6. The new model goes through the registry and the approval into the deployment, first with a small part of the traffic (canary), and then replaces the classifier.

The version in the records is important. When accuracy falls, you can see whether it began exactly with a new version.

### Building it, step by step

**First: record.** The API stores every prediction with an ID, the certainty and the model version. The ID is also written into the ticket. When a ticket is closed, the ticket system reports which department solved it. After three days, about 80 percent of the right answers are known.

**Second: choose three measured values.** The team deliberately doesn't begin with thirty:

- The proportion of unsure predictions, per day. It's known immediately.
- The PSI of the label distribution compared with the first month. It's also known immediately.
- The real hit rate, per department, three days later.

**Third: look at the past.** They calculate the values for the last seven months afterwards. The proportion of unsure cases rose clearly in week 22. That was exactly the week in which the shop began to sell furniture. An alarm would have reported it **four months** before the complaint.

**Fourth: the pipeline.** The code from the notebook becomes three scripts: `prepare.py`, `train.py` and `evaluate.py`. The pipeline takes the closed tickets of the last six months as data. The condition is that the F1 value must be at least 0.85 overall and at least 0.75 for each department.

**Fifth: approval.** The support manager gets a report with 50 examples in which the old and the new model disagree. They look at them for a quarter of an hour. This isn't just control: it also builds trust.

**Sixth: deployment.** After approval, a Lambda function starts the update of the endpoint, first with 10 percent of the traffic for one hour.

### Two alarms, two different causes

**In March,** the proportion of unsure cases rises to 40 percent within one hour. The team looks at the records: half of the texts are empty. A new version of the app sends the message in a different field. Nobody trains anything. The app is repaired.

**In May,** the PSI rises slowly over three weeks. The texts are fine, but many are about a new payment method. This is a real change. The team starts the pipeline with fresh data, and a day later, the new version is running.

Both alarms looked similar. Only looking at the data showed the difference.

---

## PART E: Integration with AI Engineering Technologies

### Calculating drift yourself

```python
import math
from collections import Counter


def psi(old: list[str], new: list[str]) -> float:
    """Population Stability Index for categories. 0 means: exactly the same distribution."""
    old_count, new_count = Counter(old), Counter(new)
    total = 0.0
    for label in set(old) | set(new):
        a = max(old_count[label] / len(old), 0.0001)      # avoids dividing by zero
        b = max(new_count[label] / len(new), 0.0001)
        total += (b - a) * math.log(b / a)
    return total


first_month = ["delivery"] * 40 + ["refund"] * 35 + ["invoice"] * 25
this_week = ["delivery"] * 22 + ["refund"] * 33 + ["invoice"] * 45
print(round(psi(first_month, this_week), 3))      # 0.226: worth looking at
```

For each label, the function asks: how large is the difference between the shares, and how large is it in relation to the old share? It adds all of this up. That's the whole secret.

### The nightly job

```python
import datetime as dt

import boto3

cloudwatch = boto3.client("cloudwatch", region_name="ap-south-1")


def report(name: str, value: float) -> None:
    cloudwatch.put_metric_data(
        Namespace="TicketClassifier",
        MetricData=[{
            "MetricName": name,
            "Value": value,
            "Timestamp": dt.datetime.now(dt.timezone.utc),
            "Dimensions": [{"Name": "ModelVersion", "Value": "7"}],
        }],
    )


def nightly(records: list[dict], baseline_labels: list[str]) -> None:
    if len(records) < 200:
        print("too few records for a reliable statement:", len(records))
        return
    unsure = sum(r["score"] < 0.8 for r in records) / len(records)
    empty = sum(not r["text"].strip() for r in records) / len(records)
    report("UnsureShare", unsure)
    report("EmptyTextShare", empty)
    report("LabelPSI", psi(baseline_labels, [r["label"] for r in records]))

    solved = [r for r in records if r.get("solved_by")]
    if solved:
        report("HitRate", sum(r["label"] == r["solved_by"] for r in solved) / len(solved))
```

Two details show experience. The check for at least 200 records prevents false alarms on quiet days. And `EmptyTextShare` finds technical mistakes that would otherwise look like drift.

### The complete pipeline

```python
# pipeline.py, for the SageMaker Python SDK version 3
from sagemaker.core.processing import ScriptProcessor
from sagemaker.core.shapes import ProcessingInput, ProcessingOutput, ProcessingS3Input, ProcessingS3Output
from sagemaker.core.workflow.conditions import ConditionGreaterThanOrEqualTo
from sagemaker.core.workflow.functions import JsonGet
from sagemaker.core.workflow.parameters import ParameterFloat, ParameterString
from sagemaker.core.workflow.pipeline_context import PipelineSession
from sagemaker.core.workflow.properties import PropertyFile
from sagemaker.mlops.workflow.condition_step import ConditionStep
from sagemaker.mlops.workflow.fail_step import FailStep
from sagemaker.mlops.workflow.model_step import ModelStep
from sagemaker.mlops.workflow.pipeline import Pipeline
from sagemaker.mlops.workflow.steps import ProcessingStep, TrainingStep
from sagemaker.serve import ModelBuilder
from sagemaker.train import ModelTrainer
from sagemaker.train.configs import Compute, InputData, SourceCode

ROLE = "arn:aws:iam::<account-id>:role/ticket-training"
BUCKET = "<bucket>"
REGISTRY = "<account-id>.dkr.ecr.ap-south-1.amazonaws.com"
TRAINING_IMAGE = f"{REGISTRY}/ticket-training:1"
SERVING_IMAGE = f"{REGISTRY}/ticket-serving:1"
BASE = "/opt/ml/processing"

session = PipelineSession()          # nothing starts yet, the steps are only collected
data_uri = ParameterString("DataUri", default_value=f"s3://{BUCKET}/tickets/2026-12/")
min_f1 = ParameterFloat("MinF1", default_value=0.85)


def s3_in(name, uri):
    return ProcessingInput(input_name=name, s3_input=ProcessingS3Input(
        s3_uri=uri, local_path=f"{BASE}/{name}", s3_data_type="S3Prefix", s3_input_mode="File"))


def s3_out(name):
    return ProcessingOutput(output_name=name, s3_output=ProcessingS3Output(
        s3_uri=f"s3://{BUCKET}/pipeline/{name}", local_path=f"{BASE}/{name}", s3_upload_mode="EndOfJob"))


def output_of(step, name):
    return step.properties.ProcessingOutputConfig.Outputs[name].S3Output.S3Uri


processor = ScriptProcessor(image_uri=TRAINING_IMAGE, command=["python3"], role=ROLE,
                            instance_count=1, instance_type="ml.m5.xlarge", sagemaker_session=session)

# 1. Prepare
prepare = ProcessingStep("Prepare", step_args=processor.run(
    code="src/prepare.py", inputs=[s3_in("raw", data_uri)], outputs=[s3_out("train"), s3_out("test")]))

# 2. Train, with the output of step 1
trainer = ModelTrainer(
    training_image=TRAINING_IMAGE, role=ROLE, sagemaker_session=session,
    source_code=SourceCode(source_dir="src", command="python train.py"),
    compute=Compute(instance_type="ml.m5.xlarge", instance_count=1),
    input_data_config=[InputData(channel_name="train", data_source=output_of(prepare, "train"))])
train = TrainingStep("Train", step_args=trainer.train())
model_file = train.properties.ModelArtifacts.S3ModelArtifacts

# 3. Evaluate, with the model from step 2 and the test data from step 1
report_file = PropertyFile(name="Report", output_name="report", path="metrics.json")
evaluate = ProcessingStep("Evaluate", property_files=[report_file], step_args=processor.run(
    code="src/evaluate.py",
    inputs=[s3_in("model", model_file), s3_in("test", output_of(prepare, "test"))],
    outputs=[s3_out("report")]))

# 5. Register, but only after the decision
builder = ModelBuilder(image_uri=SERVING_IMAGE, s3_model_data_url=model_file, role_arn=ROLE, sagemaker_session=session)
register = ModelStep("Register", step_args=builder.register(
    model_package_group_name="ticket-classifier",
    content_types=["application/json"], response_types=["application/json"],
    inference_instances=["ml.m5.large"], approval_status="PendingManualApproval"))

# 4. Decide
decide = ConditionStep(
    "GoodEnough",
    conditions=[ConditionGreaterThanOrEqualTo(
        left=JsonGet(step_name=evaluate.name, property_file=report_file, json_path="f1"), right=min_f1)],
    if_steps=[register],
    else_steps=[FailStep("TooWeak", error_message="The F1 value is below the limit")])

pipeline = Pipeline(name="ticket-classifier", parameters=[data_uri, min_f1],
                    steps=[prepare, train, evaluate, decide], sagemaker_session=session)
```

Don't be put off by the length. Read only the numbered comments first. Each step says which script runs and what goes in and out. The order results from `output_of(prepare, ...)` and `model_file`.

The special thing is the `PipelineSession`. Normally, `trainer.train()` would start a job immediately. With this session, it's only noted down and runs later as part of the pipeline.

### The script for evaluation

```python
# src/evaluate.py
import json
import pathlib
import tarfile

import joblib
import pandas as pd
from sklearn.metrics import f1_score

BASE = pathlib.Path("/opt/ml/processing")

with tarfile.open(BASE / "model" / "model.tar.gz") as archive:
    archive.extractall(BASE / "unpacked", filter="data")
model = joblib.load(BASE / "unpacked" / "model.joblib")

test = pd.read_csv(BASE / "test" / "test.csv")
predicted = model.predict(test["text"])
labels = sorted(test["label"].unique())
per_label = f1_score(test["label"], predicted, average=None, labels=labels)

metrics = {
    "f1": float(f1_score(test["label"], predicted, average="macro")),
    "worst_label_f1": float(min(per_label)),
    "rows": len(test),
}
(BASE / "report").mkdir(parents=True, exist_ok=True)
(BASE / "report" / "metrics.json").write_text(json.dumps(metrics))
print(metrics)
```

The condition in the pipeline reads exactly the field `f1` from this file. `average="macro"` means that each label counts the same, even if it's rare. Otherwise, a frequent label could hide the fact that a rare one is never recognised.

### The same idea for prompts, LangChain and LangGraph

If you replace "train" by "change the prompt", you get a pipeline for LLM applications:

1. Run the 300 test questions with the new prompt or graph.
2. Calculate the values: right passage found, answer supported, costs, duration.
3. Compare with the version in production.
4. Better or equal: register the prompt version, for example in Bedrock Prompt Management or as a new AppConfig version.
5. Worse: stop and show the examples that got worse.

You don't need SageMaker for this. A job in your CI system or a Step Functions workflow does it just as well. The **thought** behind it is the same.

---

## PART F: Practical Implementation

> **Cost:** each pipeline run starts several jobs that together run for about 10 to 15 minutes on normal machines. That's a few cents to a few tens of cents. Pipelines and the registry themselves have no separate charge. Don't set up a timetable for practising, or delete it immediately afterwards.

### Step 1: Prerequisites

The role, images and data from [31: SageMaker training and inference](31_sagemaker_workloads.md). In addition, you need `prepare.py`:

```python
# src/prepare.py
import pathlib

import pandas as pd
from sklearn.model_selection import train_test_split

BASE = pathlib.Path("/opt/ml/processing")

data = pd.concat(pd.read_csv(f) for f in (BASE / "raw").glob("*.csv"))
data = data.dropna(subset=["text", "label"])
data["text"] = data["text"].str.strip()
data = data[data["text"] != ""].drop_duplicates(subset="text")
if len(data) < 30:
    raise ValueError(f"Only {len(data)} usable rows. Is the data broken?")

train, test = train_test_split(data, test_size=0.2, stratify=data["label"], random_state=42)
for name, part in (("train", train), ("test", test)):
    (BASE / name).mkdir(parents=True, exist_ok=True)
    part.to_csv(BASE / name / f"{name}.csv", index=False)
print(len(train), "for training,", len(test), "for testing")
```

Removing duplicates happens **before** dividing. If the same text were in the training **and** in the test, the result would look better than it is. And the check with `raise` stops the pipeline early if the data is broken.

### Step 2: Create the model group

```shell
aws sagemaker create-model-package-group --model-package-group-name ticket-classifier --model-package-group-description "Assigns customer messages to a department" --profile learn
```

### Step 3: Create and start the pipeline

Add this to the end of `pipeline.py`:

```python
if __name__ == "__main__":
    pipeline.upsert(role_arn=ROLE)                       # creates it or updates it
    execution = pipeline.start(parameters={"MinF1": 0.7})
    print(execution.arn)
```

The person or role that starts it needs the rights to create pipelines and `iam:PassRole`. The role of the pipeline itself must be allowed to start processing and training jobs and to register models.

### Step 4: Watch it

In Studio, under **Pipelines**, you see the diagram from [Part C](#part-c-visual-learning), and each box changes its colour. From the command line:

```shell
aws sagemaker list-pipeline-execution-steps --pipeline-execution-arn YOUR_EXECUTION_ARN --query "PipelineExecutionSteps[].[StepName,StepStatus,FailureReason]" --output table --profile learn
```

Now start it a second time with `MinF1` at 0.999. The pipeline must end at "TooWeak". **Always test the case in which a check is supposed to say no.** A check that never says no protects you from nothing.

### Step 5: Approve the model

```python
import boto3

sm = boto3.Session(profile_name="learn", region_name="ap-south-1").client("sagemaker")
newest = sm.list_model_packages(
    ModelPackageGroupName="ticket-classifier", SortBy="CreationTime", SortOrder="Descending", MaxResults=1,
)["ModelPackageSummaryList"][0]
print(newest["ModelPackageVersion"], newest["ModelApprovalStatus"])

sm.update_model_package(
    ModelPackageArn=newest["ModelPackageArn"], ModelApprovalStatus="Approved",
    ApprovalDescription="Checked 50 examples, better for furniture topics",
)
```

Always write down **why** you approved it. In half a year, somebody will be glad about it.

### Step 6: Deploy automatically after approval

This EventBridge pattern reacts to an approval:

```json
{
  "source": ["aws.sagemaker"],
  "detail-type": ["SageMaker Model Package State Change"],
  "detail": {
    "ModelPackageGroupName": ["ticket-classifier"],
    "ModelApprovalStatus": ["Approved"]
  }
}
```

The target is a Lambda function. It creates a model from the package (`create_model` with `ModelPackageName` in the container), a new configuration, and calls `update_endpoint`.

### Step 7: Set an alarm

```shell
aws cloudwatch put-metric-alarm --alarm-name ticket-classifier-unsure --namespace TicketClassifier --metric-name UnsureShare --dimensions "Name=ModelVersion,Value=7" --statistic Average --period 86400 --evaluation-periods 2 --datapoints-to-alarm 2 --threshold 0.2 --comparison-operator GreaterThanThreshold --treat-missing-data breaching --alarm-actions YOUR_TOPIC_ARN --profile learn
```

`evaluation-periods 2` means that two days in a row must be noticeable. One strange day isn't an alarm yet. And `treat-missing-data breaching` is an important detail: if the nightly job fails and **no** values arrive, that's also an alarm. Otherwise, you'd believe that everything was fine, although nobody was looking.

### Step 8: Network setup

Pipeline jobs can run in your VPC, like all SageMaker jobs. If they load data from a private database, that's necessary. Better, though, is a separate export to S3. Then the training is repeatable, because the exact data is preserved.

### Step 9: Errors you will see and what they mean

| Error | What it means | What to do |
|---|---|---|
| `ClientError: ... step failed` without further text | The reason is in the job behind it | Open the job, and read its CloudWatch log |
| `No such file: metrics.json` | The evaluation wrote to a different folder | It must be the `local_path` of the output |
| `JsonGet` finds nothing | The field name doesn't match | Compare `json_path` with the file |
| `Model Package Group does not exist` | Step 2 is missing | Create the group |
| The change has no effect | A cached step was used | Use a new path, or switch off caching |
| `ImportError: sagemaker.workflow` | Old code for version 2 | In version 3, the modules have different names, as in [Part E](#part-e-integration-with-ai-engineering-technologies) |
| The alarm has the status `INSUFFICIENT_DATA` | Name or dimension is written differently | Compare them exactly with `put_metric_data` |

### Step 10: Cleanup

```shell
aws sagemaker delete-pipeline --pipeline-name ticket-classifier --client-request-token cleanup-ticket-classifier-pipeline-0001 --profile learn
aws cloudwatch delete-alarms --alarm-names ticket-classifier-unsure --profile learn
```

First delete all the versions in the model group and then the group itself. Also remove any timetables in EventBridge and endpoints from [31: SageMaker training and inference](31_sagemaker_workloads.md).

### Development versus production

| In development | In production |
|---|---|
| Start the pipeline by hand | Timetable or event, after checking the data |
| Small amount of data | Everything, with a version |
| Low limits | Limits for the whole and for each group |
| Approve it yourself | A second person approves |
| One account | Train in one account, deploy into another |

---

## PART G: Interview Preparation

**Question 1: What's drift, and how do you recognise it?**

**Answer:**
Drift means that reality has moved away from the training data. With data drift, the inputs change, for example because of new products. With concept drift, the correct answer to the same input changes. I recognise data drift by comparing distributions with a baseline, for example with the PSI, and by watching how often the model is unsure. For concept drift, I need the right answers, which often come later. Before I train again, I check whether the data is simply broken.

**Why:**
The last sentence is what distinguishes practice from theory. Most "drift alarms" turn out to be technical mistakes.

**Real-world example:**
The proportion of unsure predictions jumped to 40 percent within an hour. The cause was an app update that filled a wrong field, and not changed customer behaviour.

**Possible follow-up question:**
How do you monitor a model if you never get the right answers?

**Follow-up answer:**
I observe the inputs, the distribution of the answers and the certainty. In addition, I have people check a random sample regularly, perhaps 100 cases a week. Signals from use also help, such as how often an employee corrects a suggestion.

---

**Question 2: Which steps belong in a pipeline for training a model?**

**Answer:**
Preparing data, training, evaluating with separate test data, deciding and registering. The decision is the most important one: only if the new model reaches the limits and is at least as good as the current one is it entered in the registry. After that, a person or a rule approves it, and then it's deployed with canary. I always check the quality of the data before training.

**Why:**
The question tests whether you see quality checks as part of the process.

**Real-world example:**
A pipeline without a condition once replaced a good model at night with one that had been trained with half the data. Since then, there's been a minimum number of rows.

**Possible follow-up question:**
When do you use SageMaker Pipelines and when Step Functions?

**Follow-up answer:**
Pipelines for the way to a model, because it knows training jobs, metrics and the registry. Step Functions for processes in the application and for workflows with many different AWS services. Both can call each other.

---

**Question 3: What's a model registry for?**

**Answer:**
It answers the question of which version is where and how it came about. Each version has measured values, a link to the data and code, and an approval status. With it, I can see who approved what, and in case of a problem, I can quickly go back to the previous version. Without a registry, there are files with names like `final_v3`, and nobody knows which one is in production.

**Why:**
Traceability is a must in regulated industries such as banking and insurance.

**Real-world example:**
An auditor asks why a decision was made in March. The record contains model version 7, and the registry shows the data and the results.

**Possible follow-up question:**
How do you connect approval and deployment?

**Follow-up answer:**
EventBridge reports the change of status to "Approved". This starts a Lambda function or a CI/CD pipeline that updates the endpoint with a canary deployment.

---

**Question 4: How do you apply these ideas to an LLM application with Bedrock?**

**Answer:**
I treat the prompt, model version, search settings and guardrails like a model version. Each change runs through a pipeline with fixed test questions and is compared with production. In operation, I record the questions, the passages found, the answers and the feedback, and I regularly have a sample evaluated. I look for drift by comparing the topics of the questions, for example with embeddings. New, unknown topics often show that documents are missing.

**Why:**
As an AI Engineer, you'll be asked for this transfer more often than for the classic case.

**Real-world example:**
After changing to a new model version, the general quality rose, but answers in Hindi became worse. Only the evaluation by language showed it.

**Possible follow-up question:**
How do you deal with a provider withdrawing a model version?

**Follow-up answer:**
I follow the announced end dates and test the successor early with the same test set. As the model ID is a setting and not in the code, I can change step by step and go back.

---

**Question 5: How often should a model be trained again?**

**Answer:**
As often as the world it describes changes. For fraud detection, this can be weekly, and for recognising languages, perhaps never. I'd start with a fixed rhythm, such as monthly, and measure whether the new version is really better. If not, I train less often. In addition, there are alarms for sudden changes. More training isn't automatically better. Each new version is also a risk.

**Why:**
There's no fixed number. The interviewer wants to see that you justify it.

**Real-world example:**
A team trained every night. An evaluation showed that the monthly model was just as good. The costs fell to a thirtieth.

**Possible follow-up question:**
What's dangerous about training fully automatically with new data from operation?

**Follow-up answer:**
The model can learn from its own mistakes if its predictions are used as right answers. And someone could deliberately feed in false data. So I train only with checked labels and look at the data beforehand.

---

## PART H: Production Notes and Troubleshooting

### What to do in real projects

- Record from the **first** day. You can't make up for missing data later.
- Begin with three measured values that somebody really looks at.
- Give each prediction an ID and the model version.
- Keep a fixed test set that's never used for training, and add new cases every month.
- Write down who is responsible for the model. A model without an owner gets worse.
- Practise going back to the previous version **before** you need it.

### Alarms that nobody ignores

If an alarm goes off three times a week without anything being wrong, nobody will look at it the fourth time. So better a few good ones. Each alarm should answer three questions: What's happened? How bad is it? What's the first step? Write a link to a short guide in the message.

A useful structure has two levels. **Look at it today:** the PSI is above 0.25, or the proportion of unsure cases is rising. **Look at it immediately:** empty inputs, errors at the endpoint, no data at all.

### The trap of the feedback loop

A model decides which messages go to which department. The department solves them, and that becomes the "right answer". But employees also solve cases that were assigned wrongly, because it's quicker than passing them on. So the model's mistake becomes the truth, and the next model learns it.

A solution is to assign a small part of the messages, for example 2 percent, by hand. This part is your honest measure.

### When something doesn't work

| What you notice | What to check |
|---|---|
| The new model is excellent in the test and bad in production | Duplicates in training and test, or information that isn't available at the time of prediction |
| Drift alarms every weekend | People write differently on weekends. Compare weekdays with weekdays |
| The hit rate suddenly falls to 0 | The IDs no longer match, or the label names have changed |
| The pipeline is green, but the endpoint is old | Approval missing, or the event rule isn't working |
| Nobody knows why version 5 was approved | Make the reason a mandatory field |
| High costs for monitoring | Is a sample of 10 percent enough? |

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. A model gets worse without anyone changing it, because the world changes.
2. With data drift, the inputs change. With concept drift, the right answer changes.
3. Before training again, check whether the data is simply broken.
4. Record every prediction with an ID and the model version. Only then can you calculate the real quality later.
5. A pipeline prepares, trains, evaluates, decides and registers, always in the same way.
6. The condition in the pipeline protects you from replacing a good model with a bad one. Test that it can say no.
7. The registry shows which version is where, how it came about and who approved it.
8. Model Monitor and Clarify are closed to new customers. Evidently, MLflow and CloudWatch take their place.

**What a real AI Engineer takes away:** deploying isn't the end but the beginning. The same cycle applies to models, prompts and RAG systems: record, compare, improve, check, release. If you build it from the start, you find problems before your users do.

---

### References

- [Pipelines overview](https://docs.aws.amazon.com/sagemaker/latest/dg/pipelines-overview.html)
- [Amazon SageMaker Model Monitor availability change](https://docs.aws.amazon.com/sagemaker/latest/dg/model-monitor-availability-change.html)
- [Capture data from a real-time endpoint](https://docs.aws.amazon.com/sagemaker/latest/dg/model-monitor-data-capture-endpoint.html)
- [Model registration with Model Registry](https://docs.aws.amazon.com/sagemaker/latest/dg/model-registry.html)
- [Update the approval status of a model](https://docs.aws.amazon.com/sagemaker/latest/dg/model-registry-approve.html)
- [Schedule pipeline runs](https://docs.aws.amazon.com/sagemaker/latest/dg/pipeline-eventbridge.html)
- [Managed MLflow on Amazon SageMaker AI](https://docs.aws.amazon.com/sagemaker/latest/dg/mlflow.html)

---

**Practise:** [the exercises for Topic 7](exercises/tasks.md) cover all the sub-topics of Amazon SageMaker AI.

**Previous:** [31: Training Jobs, Processing Jobs, Model Deployment and Inference](31_sagemaker_workloads.md) · **Next:** [33: Amazon CloudWatch, AWS CloudTrail and AWS X-Ray](../topic_08_monitoring_and_security/33_observability_aws.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_07_sagemaker/32_sagemaker_operations.md)*
