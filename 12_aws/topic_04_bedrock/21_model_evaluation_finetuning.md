# 21: Model Evaluation and Fine-tuning

**[Topic 4: Amazon Bedrock](../README.md#topic-4-amazon-bedrock)** · **Sub-topic 21 of 42** · [All topics](../README.md) · [Exercises for Topic 4](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [20: Bedrock Guardrails](20_bedrock_guardrails.md) · **Next:** [22: Amazon OpenSearch and Vector Engine](../topic_05_vector_databases_and_rag/22_opensearch_vector_engine.md)

---

## PART A: Topic Overview

### Two questions that every AI project has to answer

You change one sentence in the prompt. You try three questions, the answers look better, and you publish it. Two days later, a colleague reports that another kind of question no longer works at all. You hadn't tried it.

This happens in almost every first LLM project. The reason is that nobody can judge the quality of an LLM application by looking at it. This leads to the first question: **how do I know whether it's good?** The answer is called **evaluation**. You measure the quality with a fixed set of questions, and you do it again with each change.

The second question comes later: **what do I do if it isn't good enough?** Usually, a better prompt or a better search helps. Sometimes, however, you have to change the model itself by training it with your own examples. This is called **fine-tuning** or, more generally, **customisation**.

The order isn't chance. Without evaluation, you can't even know whether fine-tuning helped. So measuring comes first.

### Why this matters so much for your career

Calling an LLM is something that everyone can learn in a day. What distinguishes an experienced AI Engineer is a sentence like this: "With the new prompt, the share of correct answers rises from 81 to 88 percent, the costs remain the same, but for questions about returns it gets slightly worse. I suggest the following ..."

"How do you know that your application is good?" is one of the most frequent questions in interviews for higher positions. Many candidates answer: "We tested it, and the users were satisfied." That isn't enough.

### Evaluation, explained simply

You know tests from normal software: `assert add(2, 3) == 5`. With an LLM, this doesn't work, because the same right answer can be worded in a hundred ways. You need other methods: comparing with a sample answer, a second model as a judge, or people. Bedrock offers tools for all three.

### Fine-tuning, explained simply

A model consists of billions of numbers that were determined during training. In fine-tuning, you show it several hundred or thousand examples of your task: "For this input, I want this output." The numbers are adjusted slightly. After that, it does this task better without your having to explain it each time.

A common misunderstanding: "We train the model with our documents, then it knows everything about our company." This hardly works. Fine-tuning teaches a model **how** it should do something, not reliably **what** it should know. If a rule changes, you'd have to train again, and the model still can't tell you its source. For knowledge, use RAG.

### In which order should you try things?

Each step costs more than the previous one. Go on only when you've measured that the current one isn't enough:

1. **A better prompt**, with clear instructions and a few examples. It costs nothing.
2. **RAG**, if knowledge is missing ([18: Knowledge Bases](18_bedrock_knowledge_bases.md)).
3. **Tools**, if current data or actions are missing ([19: Bedrock Agents](19_bedrock_agents.md)).
4. **Fine-tuning**, if style, format or a special task isn't good enough despite good prompts, or if a small model should become as good as a large one.

Most projects never reach step 4. That isn't a failure but a sign of good engineering.

---

## PART B: Important Concepts, Explained One at a Time

### 1. The evaluation set: your most valuable file

Everything begins with a list of examples. Each entry contains a question and what a good answer must contain:

```json
{"prompt": "Can I return a product after 40 days?", "referenceResponse": "No. Returns are possible within 30 days of delivery.", "category": "returns"}
```

Where do they come from? The best source is **real questions** from users, with names and numbers removed. If there are no users yet, let experts write some. Take care that the list contains:

- simple and difficult questions
- all important topics
- questions that your system **can't** answer, where "I don't know" is right
- unclear questions and attempts to trick it

50 are enough to begin with. 200 to 500 are good for serious decisions. Each error that a user reports is added. In this way, the list becomes better over time, and no error can return unnoticed.

### 2. What do you measure?

"Good" consists of several things that you should look at separately:

**Is the answer correct?** Does it match the sample answer?

**Is it complete?** Or is half missing?

**Is it supported by the source?** In RAG, this is called **faithfulness**. An answer can be correct by chance, although it isn't in the document. That's dangerous, because next time, chance won't help.

**Does it fit the question?**

**Is it harmless?** No insults, no personal data.

**What does it cost, and how long does it take?** The best answer is of little use if it takes 40 seconds.

For the search in RAG, there are two separate questions: were the passages found **relevant**, and were **all** the necessary ones found? With these, you can see whether a mistake lies in the search or in the model.

### 3. Three ways to judge

**By calculation.** If there's exactly one right answer, simply compare. Is the category right? Is the JSON valid? Is the number the same? This is quick, free and always gives the same result. Use it wherever it's possible.

**With a model as a judge.** For free texts, a strong model gets the question, sample answer and actual answer, and gives points with a reason. This is called **LLM-as-a-judge**. It can judge thousands of answers in minutes.

**By people.** Experts read the answers. It's the most reliable but also the slowest and most expensive way. Use it for important decisions, and to check whether the judge model judges correctly.

### 4. Can you trust a model as a judge?

Not blindly. It has habits: it often prefers longer answers, sometimes the first of two, and occasionally texts that sound like its own.

So check it. Let experts judge 50 answers, and compare. If the model agrees in 90 percent of cases, you can use it. If it's only 65 percent, change its instructions. Don't ask vaguely, "Is this good, from 1 to 10?", but precisely: "Does the answer contain a statement that isn't in the source? Yes or no." The clearer the question, the more reliable the judge.

### 5. Evaluation in Bedrock

**Bedrock Evaluations** can take over a large part of the work. You put your list in S3, choose a model, a kind of evaluation and the metrics, and start a job. The result is a report. There are variants for comparing models, with calculated values, with a judge or with people. There's also one for RAG systems, both for Knowledge Bases and for your own.

You don't have to use it. A Python script of 60 lines that calls your application, compares the answers and saves a table is often the better start. What matters is that you **do** it, not with which tool.

### 6. Before and after publishing

**Before** publishing, you run your list. If the value falls below a limit, the change isn't published. This can run automatically with each pull request ([40: Login, permissions and CI/CD](../topic_09_production_architecture/40_auth_cicd_aws.md)).

**After** it, you observe the reality. Real users ask things that nobody had thought of. Look at a random sample each week, count the thumbs down and look at how often people give up. The bad cases go into your list. And the circle begins again.

### 7. When fine-tuning is worth it

There are three good reasons:

**The style or format isn't right**, although your prompt is good. For example, the model should write findings exactly as your doctors do.

**The task is narrow and very frequent.** For two million e-mails per month, a small trained model can replace a large, expensive one.

**Your prompt has become extremely long**, because you explain everything with 40 examples. A trained model no longer needs them. Each request becomes shorter and cheaper.

And there are three bad reasons: "So it knows our documents", "Because others do it too", and "Because the first prompt didn't work well."

### 8. The kinds of customisation

**Supervised fine-tuning** is the usual way. You have pairs of input and desired output. You usually need several hundred to a few thousand good ones.

**Distillation** uses a large model as a teacher and a small one as a student. You give only the questions, the large one writes the answers, and the small one learns from them. This is useful if the large one does the task well but is too expensive.

**Reinforcement fine-tuning** doesn't use sample answers but a scoring: the model tries things out, and your function says how good it was. It's suitable if you can recognise a good answer easily but find it hard to write one, for example code that must pass a test.

**Continued pre-training** gives the model a very large amount of texts from your field, without questions and answers. You rarely need this.

Not every model supports every kind, and this changes. Check the current table before you plan.

There's another way: if you've trained an open model elsewhere, you can bring it into Bedrock with **Custom Model Import** and call it like the others.

### 9. Good training data is everything

The model learns what you show it, including the mistakes. 500 carefully checked examples are better than 10,000 careless ones. Pay attention to these points:

- The examples should look like real inputs.
- Rare cases must appear too, not only the simple ones.
- Two people should give the same answer for the same example. If they don't agree, the model can't learn it.
- Remove personal data. A trained model can later repeat a sentence from the training word for word.

### 10. Three parts, strictly separated

Divide your examples into three groups:

**Training:** the model learns from this.

**Validation:** with this, you check during training whether it's getting better.

**Test:** this is used only once, at the very end. The model has never seen it, and you haven't used it for decisions.

If test examples get into the training, your result will look fantastic and be worthless. The model has simply seen the answers before, so the score says nothing about how it handles new questions. This happens more often than you'd think, for example because the same e-mail is in the data twice.

```text
all examples   [ training ~80%                     | validation ~10% | test ~10% ]
                 the model learns from these         watch while       look at it ONCE,
                                                     training          at the very end
```

**How to read this diagram**

The long bar is all of your examples. It's cut into three parts before you do anything else.

1. **Training, about 80%:** the model learns from these.
2. **Validation, about 10%:** you look at these during the training to see whether it's still getting better. The model doesn't learn from them, but **you** make decisions with them, for example when to stop.
3. **Test, about 10%:** you look at these once, right at the end.

Why isn't one test set enough? If you try ten settings and take the best on the validation data, you've chosen the one that fits **these** examples best, partly by luck. Only examples that have had no influence at all tell you how good the model really is with new ones.

**Remember:** if you've looked at the test results and then change something, it's no longer a test set.

### 11. Learning too much: overfitting

If you train for too long, the model learns the examples by heart instead of understanding the principle. It's then perfect on the training data and poor on new inputs. This is called **overfitting**.

You recognise it by two curves. The error on the training data continues to fall. But the error on the validation data begins to **rise** again. At this point, you should've stopped. The remedies are fewer passes (**epochs**), or more and more varied examples.

```text
error
  |  \
  |   \  \_                        validation
  |    \    \__          ____-----
  |     \      \___.____/
  |      \_        ^
  |        \__     | stop here
  |           \_________________   training
  +------------------------------> time

From that point on, the model only learns the examples by heart.
```

**How to read this diagram**

To the right is time, upwards is the error. Lower is better. There are two curves.

1. **The lower curve, training:** it always continues to fall. The model gets better and better with the examples that it knows.
2. **The upper curve, validation:** these are examples that the model isn't learning from. At first, this curve falls too. The model is really learning something.
3. **At the marked point**, the upper curve begins to rise. From here on, the model only learns the training examples by heart. With new examples, it gets worse.

So the best model isn't the one at the end but the one at the marked point. That's why you save intermediate states during training and take the best one afterwards.

**Remember:** as long as both fall, carry on. When they separate, stop.

### 12. Running the trained model

Your model is ready. But where does it run? In Bedrock, there are two ways:

**On demand**, if the base model supports it: you pay per token, as usual. This is ideal if the usage varies.

**Provisioned Throughput:** you rent fixed capacity per hour. You pay even if nobody asks a question. That can be thousands of dollars per month. Delete it immediately after tests.

Clarify this **before** the training. Some projects fail not because of quality but because running the model costs more than the large model it was supposed to replace.

### 13. A model gets old

Your base model will eventually be replaced by a newer one. Then you train again. And sometimes the new base model, without any training, is already better than your old trained one. So keep the data, the evaluation set and the scripts. They're more valuable than the trained model itself.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: The circle of improvement

```mermaid
flowchart LR
    D["Evaluation set<br/>questions + good answers"] --> E["Measure"]
    C["Change<br/>prompt, model, search"] --> E
    E --> G{"Better than<br/>before?"}
    G -->|"no"| C
    G -->|"yes"| P["Publish"]
    P --> M["Observe<br/>real users"]
    M -->|"new mistakes become<br/>new test questions"| D
```

**How to read this diagram**

Follow the arrows round. It's a circle that you go through again and again.

1. You have an evaluation set: questions with good answers.
2. You change something: the prompt, the model, or the search.
3. You **measure** the new version with the evaluation set.
4. **Better than before?** If no, back to the change. If yes, publish it.
5. You observe real users. They ask things that you hadn't thought of.
6. New mistakes become new test questions, and the circle begins again.

Two things are worth noticing. There's no way from "Change" to "Publish" that goes past "Measure". And the arrow at the bottom right is what makes the system better every month, because the test set grows with exactly those cases that went wrong in reality.

Official reference: [Evaluate the performance of Amazon Bedrock resources](https://docs.aws.amazon.com/bedrock/latest/userguide/evaluation.html)

### Diagram 2: What's wrong, and what helps?

```mermaid
flowchart TD
    S{"What exactly is wrong?"} -->|"it doesn't know a fact"| R["RAG"]
    S -->|"it needs current data"| T["Tool"]
    S -->|"it misunderstands the task"| P["Better prompt, examples"]
    S -->|"style or format, despite<br/>good prompts"| F["Fine-tuning"]
    S -->|"good, but too expensive"| DI["Smaller model,<br/>perhaps distillation"]
```

**How to read this diagram**

Begin with the question, "What exactly is wrong?" Each answer leads to a different solution.

1. **It doesn't know a fact:** RAG. Give it the document.
2. **It needs current data**, such as a stock level: a tool that asks the system.
3. **It misunderstands the task:** a better prompt, with two or three examples.
4. **The style or format is wrong, although the prompt is good:** now fine-tuning is worth considering.
5. **It's good but too expensive:** a smaller model, perhaps taught by the large one.

Fine-tuning is only one of five ends. Many teams begin with it, although a better prompt would've been enough.

**How to use it:** the answer depends on the **kind** of mistake. So read 30 wrong answers first and sort them by cause. If 25 of them are missing facts, you know what to do.

Official reference: [Customize your model to improve its performance](https://docs.aws.amazon.com/bedrock/latest/userguide/custom-models.html)

---

## PART D: AI Engineering Use Case

### The business problem

A logistics company receives two million e-mails per month. Each must be assigned to one of 25 categories, and the tracking number must be taken out. A large model does this with 94 percent accuracy but costs too much. The company wants about the same quality for less than half the price.

### The design

```mermaid
flowchart TB
    H["Old e-mails with<br/>the right category"] --> P["Remove personal data,<br/>divide into three parts"]
    P --> TR["Training + validation"]
    P --> TE["Test: 1,000 e-mails"]
    TR --> J["Train a small model"]
    J --> CM["Trained model"]
    TE --> V["Compare all candidates"]
    CM --> V
    V --> D{"Good enough and<br/>cheaper?"}
    D -->|"yes"| PR["Nightly batch job"]
    D -->|"no"| X["Keep the old one,<br/>look for the cause"]
```

**How to read this diagram**

Follow the old e-mails from top to bottom.

1. The company has old e-mails for which employees have chosen the right category. That's the treasure.
2. Personal data is removed, and everything is divided into three parts.
3. **The left way:** training and validation data go into the training of a small model.
4. **The right way:** the 1,000 test e-mails go past the training, directly to the comparison.
5. In the comparison, **all** the candidates are tested with the same e-mails: the trained model, and also the present one and a large one with a good prompt.
6. **The question at the end** has two parts: good enough **and** cheaper. Only if both are true does it go into the nightly job.

The way "no" isn't a failure. You keep the old one, look for the cause, and have saved yourself a bad change.

### Building it, decision by decision

**First: measure what's there.** Before anyone talks about training, the team sets up a test with 1,000 e-mails whose right category two people have confirmed. Then it tests what's possible without any training. (All numbers here are invented for the example.)

| Candidate | Accuracy | Relative cost |
|---|---|---|
| Large model | 94 % | 100 |
| Small model, simple prompt | 78 % | 6 |
| Small model, better prompt with examples | 88 % | 9 |

The better prompt alone brought ten percentage points, in an afternoon.

**Second: look at the remaining mistakes.** Many concern the categories "delivery delayed" and "delivery lost". Even the two people often disagreed here! The team talks to the customer service department and defines the boundary more clearly: "lost" means more than ten days. Now it's 90 percent. It wasn't a problem of the model at all but one of the task.

**Third: is training worth it now?** Four percentage points are missing. With two million e-mails, this means 80,000 more wrongly sorted e-mails per month, and each one costs an employee about a minute. So yes, it's worth it.

**Fourth: train.** The company has 20,000 e-mails with the right category from the past. Personal data is removed, duplicates are deleted, and care is taken that no test e-mail appears in it. Supervised fine-tuning is right here, as the correct answers already exist. The result is 94 percent, as good as the large model.

**Fifth: calculate the operation.** The chosen base model can be used on demand after training. So there are no fixed costs. As the work is done at night, it runs as a batch job. In total, it costs about a tenth.

### And if they'd started with training right away?

They'd have trained with contradictory examples for "delayed" and "lost", been disappointed at the result, and not known why. Measuring first and reading the mistakes saved the project.

### What can go wrong

**The company introduces a new category.** The trained model doesn't know it and assigns these e-mails somewhere else. So every month, 200 random e-mails are checked by people. If the accuracy falls, training is repeated.

**An e-mail is unclear.** The model should be allowed to say "unsure". These go to the large model or a person. In this way, you combine the low price of the small one with the quality of the large one.

---

## PART E: Integration with AI Engineering Technologies

### Python: a minimal evaluation harness (works with any model)

```python
import json, time
import boto3

rt = boto3.Session(profile_name="learn").client("bedrock-runtime", region_name="ap-south-1")
INTENTS = ["track_order", "refund", "address_change", "complaint", "other"]

def text_of(response: dict) -> str:
    return "".join(b["text"] for b in response["output"]["message"]["content"] if "text" in b)

def classify(model_id: str, email: str) -> tuple[str, dict]:
    r = rt.converse(
        modelId=model_id,
        system=[{"text": f"Classify the email into one of {INTENTS}. Reply with the label only."}],
        messages=[{"role": "user", "content": [{"text": email}]}],
        inferenceConfig={"maxTokens": 1000},            # one word, but some models think first
    )
    return text_of(r).strip().lower(), r["usage"]

def evaluate(model_id: str, path: str = "test.jsonl") -> dict:
    correct = total = tokens = 0
    start = time.time()
    with open(path, encoding="utf-8") as f:
        for line in f:
            case = json.loads(line)                     # {"email": "...", "label": "refund"}
            pred, usage = classify(model_id, case["email"])
            correct += pred == case["label"]
            total += 1
            tokens += usage["inputTokens"] + usage["outputTokens"]
    return {"model": model_id, "accuracy": round(correct / total, 3),
            "avg_tokens": tokens // total, "seconds": round(time.time() - start, 1)}

for m in ["in.anthropic.claude-sonnet-5-6", "in.anthropic.claude-haiku-5-5"]:      # a large and a small one
    print(evaluate(m))
```

### LLM-as-a-judge (simple version)

```python
JUDGE = "in.anthropic.claude-sonnet-5-6"

def judge(question: str, reference: str, answer: str) -> int:
    prompt = (f"Question: {question}\nReference answer: {reference}\nCandidate answer: {answer}\n"
              "Score the candidate 1-5 for correctness against the reference. Reply with the number only.")
    r = rt.converse(modelId=JUDGE, messages=[{"role": "user", "content": [{"text": prompt}]}],
                    inferenceConfig={"maxTokens": 1000})
    return int(text_of(r).strip()[0])
```

Use a judge model different from the model being tested where possible, and spot-check judge scores against human labels.

### boto3: start a Bedrock evaluation job (shape)

```python
bedrock = boto3.Session(profile_name="learn").client("bedrock", region_name="<region>")
# create_evaluation_job takes: jobName, roleArn, evaluationConfig (automated with datasetMetricConfigs
# or LLM-as-judge with evaluatorModelConfig), inferenceConfig (models to evaluate), outputDataConfig (S3).
# The exact nested structure is long and version-specific: copy it from the console's
# "view API request" or the evaluation docs rather than writing it from memory.
```

### boto3: supervised fine-tuning job (shape)

```python
job = bedrock.create_model_customization_job(
    jobName="intent-sft-001",
    customModelName="intent-classifier-v1",
    roleArn="arn:aws:iam::<ACCOUNT_ID>:role/BedrockCustomizationRole",
    baseModelIdentifier="<customizable-base-model-id>",
    customizationType="FINE_TUNING",
    trainingDataConfig={"s3Uri": "s3://<bucket>/train.jsonl"},
    validationDataConfig={"validators": [{"s3Uri": "s3://<bucket>/validation.jsonl"}]},
    outputDataConfig={"s3Uri": "s3://<bucket>/output/"},
    hyperParameters={"epochCount": "2", "learningRate": "0.00001", "batchSize": "1"},
)
print(job["jobArn"])
```

Hyperparameter names and valid ranges differ per base model: check the model's customisation page.

### Training data example (illustrative conversation format)

```json
{"schemaVersion": "bedrock-conversation-2024", "system": [{"text": "Classify the email intent."}], "messages": [{"role": "user", "content": [{"text": "Where is my parcel AWB123?"}]}, {"role": "assistant", "content": [{"text": "track_order"}]}]}
```

One JSON object per line. The exact schema depends on the base model (some use `prompt`/`completion` pairs). Follow the data-preparation page for your model.

### Deploying the custom model on demand

```python
dep = bedrock.create_custom_model_deployment(
    modelDeploymentName="intent-classifier-v1-dep",
    modelArn="<custom-model-arn>")
# When status is Active, use the deployment ARN as modelId in converse()/invoke_model().
```

### FastAPI, LangChain, LangGraph

- FastAPI: keep the model ID in config so that switching from the base model to your own is only a change in the configuration after the evaluation.
- LangChain: `ChatBedrockConverse(model="<custom-deployment-arn>")` works like any model; evaluation frameworks (RAGAS, DeepEval, LangSmith) can wrap Bedrock models as candidates or judges.
- LangGraph: evaluate full graphs on task datasets (end-to-end success), not only single LLM calls.

### Docker / compute

Evaluation scripts run fine in CI (GitHub Actions/CodeBuild) with an IAM role; Bedrock does the training compute for customisation jobs; heavier custom training of open models belongs to SageMaker ([30: SageMaker AI](../topic_07_sagemaker/30_sagemaker_overview.md) and [31: SageMaker training and inference](../topic_07_sagemaker/31_sagemaker_workloads.md)).

---

## PART F: Practical Implementation

> **BILLABLE:** evaluations cost model tokens (plus judge tokens). Fine-tuning jobs cost per training token × epochs and custom models have monthly storage fees. **Provisioned Throughput is billed hourly and can be very expensive. Don't buy it for learning.** For this lab, do the evaluation harness only; read through the fine-tuning steps without running them unless you've set a budget.

### 1. Prerequisites

[16: Bedrock APIs](16_bedrock_apis.md) lab; a small JSONL test set (30 to 50 labelled examples you write yourself, no confidential data); two candidate models.

### 2. Console (evaluation)

1. Bedrock > **Evaluations** > Create > Model evaluation (automatic or LLM-as-judge).
2. Choose model(s), task type, metrics, dataset (S3 JSONL or built-in), output S3 location, service role.
3. Run; open the report: scores per metric, example-level explanations from the judge.
4. Try a **RAG evaluation** with a Knowledge Base if you still have one from [sub-topic 18](18_bedrock_knowledge_bases.md) (remember its cost).

### 3. Console (customisation, read-only walkthrough)

Open **Bedrock > Custom models > Customize model**. There you choose the method (fine-tuning, distillation and so on), the base model, the data, the hyperparameters, the output, the role and, if you want, a VPC and a KMS key. At the end, you see an estimate of the costs. Then deployment options (on-demand or Provisioned Throughput).

### 4. CLI

```powershell
aws bedrock list-evaluation-jobs --profile learn --region <region>
aws bedrock list-model-customization-jobs --profile learn --region <region>
aws bedrock list-custom-models --profile learn --region <region>
aws bedrock list-provisioned-model-throughputs --profile learn --region <region>   # should be empty!
```

### 5. Project structure

```
eval-lab/
├── data/test.jsonl            # labelled cases (versioned)
├── eval_classify.py           # accuracy, tokens, latency per model
├── judge.py                   # LLM-as-judge for open-ended answers
├── report.md                  # results table you write up
└── ci/eval.yml                # run on every prompt/model change (later topics)
```

### 6. IAM

- Evaluation jobs and customisation jobs need a **service role** Bedrock can assume (`bedrock.amazonaws.com` trust), with S3 read/write on dataset/output prefixes, `bedrock:InvokeModel` on evaluated/judge models, and KMS permissions if used.
- Your user needs `bedrock:CreateEvaluationJob`, `bedrock:CreateModelCustomizationJob`, `iam:PassRole` for that role.

### 7. Network and security

Customisation jobs can run with VPC configuration (subnets + security groups) and S3 gateway endpoint so data never traverses the internet; encrypt datasets and custom models with customer managed KMS keys; strip PII before training (models can memorise training data).

### 8. Common errors

| Error | Cause | Fix |
|---|---|---|
| `ValidationException` on training data | Wrong JSONL schema for the base model | Follow model data format; validate lines |
| Job fails on S3 access | Service role lacks permissions / KMS key policy | Fix role and key policy; `iam:PassRole` |
| Base model not customisable in Region | Method/model not supported there | Check supported models/Regions |
| Custom model can't be invoked | Not deployed (needs on-demand deployment or Provisioned Throughput) | Create deployment |
| Judge scores look random | Vague rubric, judge = candidate model | Clear rubric, different judge, calibrate with human labels |

### 9. Debugging

Inspect per-example results, not only averages; group failures by intent/question type; check training vs validation loss curves for customisation jobs.

### 10. Cost

Evaluate on a representative sample first; use small models as judges where they agree with humans; prefer on-demand custom model deployment over Provisioned Throughput for variable traffic; delete unused custom models and deployments.

### 11. Cleanup

Delete custom model deployments, Provisioned Throughput (if any, immediately), unused custom models, evaluation output in S3 if not needed, and service roles created for the lab.

### Development vs production

| Dev | Prod |
|---|---|
| Ad-hoc test prompts | Versioned evaluation datasets |
| Manual comparison | Automated evaluation gates in CI/CD |
| Single metric | Quality + safety + latency + cost |
| Fine-tune first | First the prompt, then RAG, then tools, then fine-tuning, and each step is evaluated |

---

## PART G: Interview Preparation

**Question 1: How do you evaluate an LLM application before releasing it?**

**Answer:**
I build a versioned evaluation dataset from real (anonymised) user questions, covering all intents, edge cases, unanswerable and adversarial prompts, with reference answers or expected sources. I define metrics that match the product: correctness, completeness and format validity for generation; faithfulness and context relevance/recall for RAG; task success and correct tool use for agents; plus safety, latency and cost per request. I run automatic metrics and LLM-as-a-judge at scale (Bedrock Evaluations or frameworks like RAGAS), calibrate the judge against a human-labelled sample, compare candidates against the current baseline, and gate releases on thresholds. After release I monitor online signals and add failures back into the dataset.

**Why:**
Shows mature, evidence-driven engineering.

**Real-world example:**
A RAG assistant release blocked because faithfulness dropped from 0.91 to 0.84 after a chunking change.

**Possible follow-up question:**
What are the weaknesses of LLM-as-a-judge?

**Follow-up answer:**
Judges can be biased toward longer or more confident answers, toward their own model family's style, and toward the first option in pairwise comparisons; they can also be inconsistent. Mitigate with clear rubrics, reference answers, a different judge model, randomised order, and periodic calibration against human ratings.

---

**Question 2: When would you fine-tune a model instead of using RAG?**

**Answer:**
RAG is for knowledge: facts that are large, private or change often, with citations. Fine-tuning is for behaviour: a consistent output format, tone, classification or extraction pattern that prompting can't achieve reliably, or to make a smaller model perform a narrow task well so it's cheaper and faster (distillation). I'd fine-tune only after strong prompts and RAG were evaluated and fell short, when I have quality labelled data and high enough volume to justify training and hosting costs. Often the answer is both: a fine-tuned model that follows the format, fed by RAG for facts.

**Why:**
A very common interview question with a clear expected framework.

**Real-world example:**
Distilling a large model into a small one for intent classification of 2 million emails a month at a fraction of the cost.

**Possible follow-up question:**
Why not fine-tune facts into the model?

**Follow-up answer:**
Fine-tuned facts go stale and require retraining to update, the model can still hallucinate or mix facts, there are no citations for verification, and access control per document is impossible once knowledge is in the weights.

---

**Question 3: Explain the customisation options in Amazon Bedrock.**

**Answer:**
Supervised fine-tuning trains on labelled pairs of prompt and response to improve specific tasks. Reinforcement fine-tuning improves alignment using reward functions (for example Lambda functions scoring responses) or invocation logs, instead of fixed labels. Distillation uses a larger teacher model to generate responses for your prompts and fine-tunes a smaller student model to match it. Continued pre-training adapts a model to a domain with large unlabelled text. Separately, Custom Model Import lets you bring weights of supported open architectures trained elsewhere. Custom models are served via on-demand custom model deployment (for supported models) or Provisioned Throughput. Supported methods vary by base model and Region.

**Why:**
Tests AWS-specific knowledge.

**Real-world example:**
A team used RFT with a Lambda reward checking SQL validity and correctness to improve a text-to-SQL model.

**Possible follow-up question:**
What's the cost trap with custom models?

**Follow-up answer:**
Provisioned Throughput is billed hourly whether or not you use it, so forgotten deployments are expensive. Use on-demand deployment where supported, and set budgets and cleanup automation.

---

**Question 4: Your fine-tuned model scores well on the test set but performs poorly in production. Why?**

**Answer:**
Likely causes: the test set wasn't representative (distribution shift between historic data and live traffic), data leakage between train and test inflating scores, overfitting to training patterns, production prompts formatted differently from training examples, new intents or vocabulary since training, or production inputs being longer/noisier. I'd sample and label production traffic, compare distributions, check prompt templates match training format, verify no leakage, and add the new cases to training and evaluation data, with a fallback to a larger model for low-confidence predictions.

**Why:**
Shows practical ML judgement beyond tooling.

**Real-world example:**
A support classifier trained on emails failed on WhatsApp messages (short, Hinglish), fixed by adding those examples.

**Possible follow-up question:**
How do you detect such issues early?

**Follow-up answer:**
Monitor prediction distributions and confidence over time, sample production outputs for human review, track business metrics (re-routing rates), and run shadow evaluations comparing the custom model with a reference model on live samples.

---

## PART H: Production Notes and Troubleshooting

### What to do in real projects

- Create the evaluation set in the first week, not shortly before the launch.
- Store it together with the code, with versions.
- Look at the values per category too, not just the average. An average of 90 percent can hide the fact that one important topic is at 40.
- Change only one thing at a time.
- Read the wrong answers yourself. No number replaces this.
- Always keep a way back to the previous model.

### How to fool yourself

**Too few examples.** With 20 questions, one single answer already changes the result by five percentage points. A difference of 85 to 90 can then be pure chance.

**Only easy questions.** Those who build the system unconsciously write questions that it can answer.

**Improving on the test set.** If you change the prompt 30 times until the test is perfect, it's perfect for these questions only. Keep a second set that you use rarely.

**Running it only once.** LLMs vary. For important decisions, run it several times.

### Protecting the data

Real questions from users contain personal data. Remove it before you store them. Encrypt training data and models. Only a few people should have access. And consider: a model trained with confidential data is itself confidential.

### When something doesn't work

| What you notice | What to check |
|---|---|
| Values differ with each run | Temperature on 0, more examples, clearer questions for the judge |
| The judge and people disagree | Make the instructions more precise, ask yes/no questions |
| Test is good, users are unhappy | Your questions don't resemble the real ones. Add real ones |
| The trained model is worse than before | Contradictory or too few examples, wrong format, too many epochs |
| Perfect in training, poor in the test | Overfitting |
| Almost 100 percent in the test | Suspicious. Did test examples get into the training? |
| Customisation job fails immediately | Format of the JSONL file, rights of the service role, Region |
| An unexpectedly high bill | Provisioned Throughput is still running |

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. Without a fixed set of test questions, you can't know whether a change was an improvement.
2. You can judge by calculation, with a model as a judge or with people. Check the judge model against people.
3. In RAG, measure the search and the answer separately.
4. Try in this order: prompt, RAG, tools, and only then fine-tuning.
5. Fine-tuning changes behaviour and format. For knowledge, RAG is better.
6. Test data must never get into the training.
7. Before training, calculate what it will cost to run the model.

**What a real AI Engineer takes away:** read thirty wrong answers and sort them by cause. This hour tells you more about the next step than any discussion about which model is better.

---

### References

- [Evaluate the performance of Amazon Bedrock resources](https://docs.aws.amazon.com/bedrock/latest/userguide/evaluation.html)
- [Customize your model to improve its performance](https://docs.aws.amazon.com/bedrock/latest/userguide/custom-models.html)
- [Implementing on-demand deployment with customized Amazon Nova models (AWS ML blog)](https://aws.amazon.com/blogs/machine-learning/implementing-on-demand-deployment-with-customized-amazon-nova-models-on-amazon-bedrock/)
- [Security best practices for fine-tuning in Amazon Bedrock (AWS ML blog)](https://aws.amazon.com/blogs/machine-learning/security-best-practices-to-consider-while-fine-tuning-models-in-amazon-bedrock/)
- [Amazon Bedrock pricing](https://aws.amazon.com/bedrock/pricing/)

---

**Practise:** [the exercises for Topic 4](exercises/tasks.md) cover all the sub-topics of Amazon Bedrock.

**Previous:** [20: Bedrock Guardrails](20_bedrock_guardrails.md) · **Next:** [22: Amazon OpenSearch and Vector Engine](../topic_05_vector_databases_and_rag/22_opensearch_vector_engine.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_04_bedrock/21_model_evaluation_finetuning.md)*
