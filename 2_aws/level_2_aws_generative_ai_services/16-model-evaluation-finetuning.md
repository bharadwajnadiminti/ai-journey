# Topic 16: Model Evaluation and Fine-Tuning

**Level 2: AWS Generative AI Services** · Topic 16 of 42 · Previous: [Topic 15: Bedrock Guardrails](15-bedrock-guardrails.md) · Next: [Topic 17: OpenSearch Vector Engine](../level_3_vector_databases_and_rag/17-opensearch-vector-engine.md)

---

## PART A: Topic Overview

### 1. What are model evaluation and fine-tuning?

- **Model evaluation** means measuring how well a model (or a RAG system) performs on *your* task, with numbers you can compare: accuracy, correctness, faithfulness, helpfulness, safety, latency and cost.
- **Fine-tuning (model customisation)** means changing a model's weights with your data so it performs better on a specific task, style or domain.

On Bedrock:

| Capability | What it offers |
|---|---|
| **Bedrock Evaluations** | Automatic (programmatic metrics), LLM-as-a-judge, human evaluation for models; RAG evaluation for Knowledge Bases and external RAG sources |
| **Model customisation** | Supervised fine-tuning, reinforcement fine-tuning, distillation, continued pre-training (availability varies by model) |
| **Custom model inference** | Provisioned Throughput, or on-demand custom model deployment for supported models |
| **Custom Model Import** | Bring weights of supported open-model architectures that you trained elsewhere |

Analogy: hiring and training staff. Evaluation is the interview and regular performance reviews (same test for every candidate). Fine-tuning is sending an employee on a specialised course. You don't send someone on a course before checking whether better instructions (prompting) or a reference manual (RAG) would solve the problem.

### 2. Why is this important for an AI engineer?

"How do you know your LLM app is good?" is the most common senior-level question. Evaluation drives model selection, prompt changes, RAG tuning and safe releases. Fine-tuning is the next lever when prompting and RAG are not enough, and you must know when it's worth the cost.

### 3. What problem does it solve?

| Problem | Solution |
|---|---|
| Choosing between models by gut feel | Evaluation on your dataset with consistent metrics |
| Prompt changes silently break things | Regression evaluation in CI |
| RAG answers unreliable | RAG evaluation: retrieval relevance, faithfulness, correctness |
| Model can't follow a niche format/style even with good prompts | Supervised fine-tuning |
| Large model too slow/expensive | Distillation to a smaller student model |
| Model lacks domain vocabulary | Continued pre-training (supported models) |
| Quality judged by complex criteria, not exact answers | Reinforcement fine-tuning with reward functions |

### 4. Where is it used?

Model selection before launch, prompt/RAG regression tests, release gates for agents, compliance evidence (safety metrics), custom classifiers/extractors, cost reduction via distillation, brand-voice generation.

### 5. Why do organisations care?

Evaluation reduces risk and justifies decisions with evidence. Customisation can cut costs (smaller models) and raise quality for high-volume, narrow tasks.

### 6. Advantages and limitations

| | Evaluation | Fine-tuning |
|---|---|---|
| Advantages | Objective comparisons; catches regressions; built-in metrics and judge models | Better task performance, shorter prompts, smaller/cheaper models |
| Limitations | Needs a good dataset; LLM judges have bias; human eval is slow/expensive | Needs quality labelled data; training cost; custom model hosting cost; must re-tune when base model changes; doesn't add fresh facts reliably |

### 7. Decision ladder: what to try first

| Step | Technique | Cost/effort |
|---|---|---|
| 1 | Better prompts (instructions, examples, structured output) | Lowest |
| 2 | RAG (Knowledge Bases) for knowledge/facts | Low–medium |
| 3 | Tool use/agents for live data and actions | Medium |
| 4 | Fine-tuning / distillation for behaviour, format, style, cost | Medium–high |
| 5 | Continued pre-training / training your own model | Highest |

**Rule:** facts that change → RAG. Behaviour, format or style that prompting can't fix, or cost reduction at high volume → fine-tune/distil. Evaluate at every step.

---

## PART B: Important Concepts

### 1. Evaluation types in Bedrock

| Type | How it scores | Use for |
|---|---|---|
| Automatic (programmatic) | Metrics like accuracy, robustness, toxicity on built-in or your datasets | Quick model comparisons on standard tasks |
| LLM-as-a-judge | A judge model scores responses on metrics (correctness, completeness, faithfulness, helpfulness, harmfulness, etc.) with explanations; custom metrics possible | Open-ended generation quality at scale |
| Human evaluation | Your team or experts rate/compare responses | High-stakes, subjective quality |
| RAG evaluation | Retrieval metrics (context relevance, coverage) and retrieve-and-generate metrics (correctness, faithfulness, citation quality, etc.) | Knowledge Bases or external RAG pipelines |

Datasets are JSONL in S3 (prompts, optional reference responses/ground truth). Results land in S3 and the console report.

### 2. Core evaluation metrics (know these for interviews)

| Metric | Question it answers |
|---|---|
| Correctness | Is the answer right vs the reference? |
| Completeness | Does it cover everything asked? |
| Faithfulness / groundedness | Is every claim supported by the context? |
| Answer relevance | Does it address the question? |
| Context relevance / precision | Are retrieved chunks relevant? |
| Context recall / coverage | Did retrieval find all needed info? |
| Harmfulness / toxicity | Is output unsafe? |
| Robustness | Does output stay stable under small input changes? |
| Latency, cost per request | Is it viable in production? |

### 3. Building an evaluation dataset

| Principle | Practice |
|---|---|
| Representative | Real user questions (anonymised), all intents, easy and hard |
| Labelled | Reference answers and/or expected sources |
| Includes edge cases | Unanswerable questions, ambiguous ones, adversarial prompts |
| Versioned | Stored in Git/S3 with versions; grows with production failures |
| Sized sensibly | 100–500 cases is a good start for most apps |

### 4. Customisation methods

| Method | Data | Changes | Typical use |
|---|---|---|---|
| **Supervised fine-tuning (SFT)** | Labelled prompt → response pairs (JSONL) | Weights | Format, style, classification, extraction |
| **Reinforcement fine-tuning (RFT)** | Prompts + reward functions (e.g. Lambda) or invocation logs | Weights via feedback | Complex quality criteria, reasoning tasks |
| **Distillation** | Prompts (teacher generates responses), optionally labelled pairs | Student weights | Make a small model match a large model on your task |
| **Continued pre-training** | Large unlabelled domain text | Weights | Domain vocabulary/knowledge (supported models) |
| **Custom Model Import** | Your trained weights (supported architectures) | — | Serve your own fine-tuned open model on Bedrock |

Supported base models and methods vary and change. Check the "supported models" table before planning.

### 5. Fine-tuning workflow on Bedrock

1. Prepare training (and validation) JSONL in S3 in the format required by the base model.
2. Create an IAM service role for Bedrock to read the data and write outputs (optionally KMS key + VPC config).
3. Create a customisation job: base model, method, hyperparameters (epochs, learning rate, batch size), data locations, output location.
4. Monitor training/validation loss metrics.
5. Evaluate the custom model against the base model on the same evaluation dataset.
6. Deploy for inference: **on-demand custom model deployment** (supported models) or **Provisioned Throughput**.
7. Monitor in production; re-tune when data or base model changes.

### 6. Hyperparameters (simplified)

| Hyperparameter | Effect | Too high | Too low |
|---|---|---|---|
| Epochs | Passes over the data | Overfitting (memorises) | Underfitting |
| Learning rate | Step size of updates | Unstable/forgetting | Slow learning |
| Batch size | Examples per update | Memory/less noise | Noisy updates |

Watch validation loss: if it rises while training loss falls, you're overfitting.

### 7. Custom model inference options

| Option | Billing | Notes |
|---|---|---|
| On-demand custom model deployment | Per token (supported models) | No hourly commitment; good for variable traffic |
| Provisioned Throughput | Per model unit per hour (with/without term) | Required for some custom models; guaranteed throughput; delete when idle |

### 8. Costs

| Item | Cost driver |
|---|---|
| Evaluation | Tokens for the evaluated model + judge model; human workforce time |
| Training | Tokens processed × epochs (plus storage) |
| Custom model storage | Monthly per model |
| Inference | Per token (on-demand deployment) or per hour (Provisioned Throughput) |

### 9. Comparison: prompt engineering vs RAG vs fine-tuning

| | Prompting | RAG | Fine-tuning |
|---|---|---|---|
| Adds new/fresh knowledge | Limited (context) | **Yes** | Poorly; goes stale |
| Changes behaviour/format | Somewhat | No | **Yes** |
| Cost to start | Very low | Low–medium | Medium–high |
| Update speed | Instant | Sync documents | Re-train |
| Explainability | Medium | High (citations) | Low |
| Inference cost | Long prompts cost tokens | Context tokens | Shorter prompts; maybe smaller model |

---

## PART C: Visual Learning

> Official diagrams are on the linked pages; diagrams here are Mermaid.

### Diagram 1: Evaluation-driven development loop

```mermaid
flowchart LR
    D["Evaluation dataset<br/>(JSONL in S3, versioned)"] --> E["Run evaluation<br/>(programmatic / LLM judge / human / RAG)"]
    C["Candidate: model, prompt,<br/>KB config, fine-tuned model"] --> E
    E --> R["Report: correctness, faithfulness,<br/>safety, latency, cost"]
    R --> G{"Beats baseline<br/>and meets thresholds?"}
    G -->|"yes"| P["Release (canary)"]
    G -->|"no"| C
    P --> M["Production monitoring<br/>+ new failure cases"] --> D
```

Official reference: [Evaluate the performance of Amazon Bedrock resources](https://docs.aws.amazon.com/bedrock/latest/userguide/evaluation.html)

**Explanation:** every change is a candidate scored on the same dataset; production failures feed back into the dataset.

### Diagram 2: Customisation decision tree

```mermaid
flowchart TD
    S{"What's wrong?"} -->|"Missing or changing facts"| RAG["Use RAG (Knowledge Bases)"]
    S -->|"Needs live data / actions"| TOOLS["Tool use / agents"]
    S -->|"Wrong format/style despite good prompts"| SFT["Supervised fine-tuning"]
    S -->|"Large model good but too slow/expensive"| DIS["Distillation to smaller model"]
    S -->|"Quality criteria hard to label, easy to score"| RFT["Reinforcement fine-tuning"]
    S -->|"Model doesn't understand domain language"| CPT["Continued pre-training"]
```

Official reference: [Customize your model to improve its performance](https://docs.aws.amazon.com/bedrock/latest/userguide/custom-models.html)

**Explanation:** match the technique to the failure; RAG and tools fix knowledge and freshness, customisation fixes behaviour and cost.

---

## PART D: AI Engineering Use Case

### Business problem

A logistics company classifies 2 million customer emails a month into 25 intents and extracts tracking numbers. A large model achieves 94% accuracy but costs too much and is slow. Goal: same quality at a fraction of the cost, proven with evaluation.

### Services involved

S3 (datasets), Bedrock Evaluations (programmatic + LLM-as-judge), Bedrock distillation or supervised fine-tuning of a small model, on-demand custom model deployment, Bedrock batch inference, CloudWatch.

### Architecture

```mermaid
flowchart TB
    LOGS["Historic emails + agent-labelled intents<br/>(PII removed)"] --> PREP["Glue/Lambda: build JSONL<br/>train / validation / test"]
    PREP --> S3["S3 (SSE-KMS)"]
    S3 --> JOB["Bedrock customisation job<br/>(distillation: large teacher → small student)"]
    JOB --> CM["Custom model"]
    CM --> DEP["On-demand custom model deployment"]
    S3 --> EV["Bedrock evaluation on test set:<br/>base small vs teacher vs custom"]
    DEP --> EV
    EV --> DEC{"≥ 93% accuracy, ≤ 40% of cost?"}
    DEC -->|"yes"| PROD["Nightly batch classification with custom model"]
```

### Flow

1. Build a labelled dataset of 20,000 emails (train/validation) and a held-out test set of 1,000.
2. Baseline: evaluate the large model and a small base model on the test set (accuracy, JSON validity, latency, cost).
3. Run distillation (teacher = large model) or supervised fine-tuning on the small model.
4. Evaluate the custom model on the same test set.
5. If it meets the bar, deploy on-demand and use it in nightly batch jobs; keep monitoring accuracy on sampled human-reviewed emails.

### Why this design

Held-out test set gives honest comparison; distillation uses the teacher's strength to label/augment; small custom model cuts cost and latency for a narrow, high-volume task.

### Failure handling

| Failure | Handling |
|---|---|
| Overfitting | Validation loss monitoring; fewer epochs; more diverse data |
| New intent appears | Fallback to large model when confidence low; add data; re-tune |
| Base model deprecated | Re-run customisation on a newer base model; evaluation gate |
| Data contains PII | Redact before training; encrypt; restrict access |

### Security and performance

Training data encrypted with customer managed KMS key; customisation job in VPC with S3 endpoint; custom model access restricted by IAM; evaluation reports stored with access control.

---

## PART E: Integration with AI Engineering Technologies

### Python: a minimal evaluation harness (works with any model)

```python
import json, time
import boto3

rt = boto3.Session(profile_name="learn").client("bedrock-runtime", region_name="ap-south-1")
INTENTS = ["track_order", "refund", "address_change", "complaint", "other"]

def classify(model_id: str, email: str) -> str:
    r = rt.converse(
        modelId=model_id,
        system=[{"text": f"Classify the email into one of {INTENTS}. Reply with the label only."}],
        messages=[{"role": "user", "content": [{"text": email}]}],
        inferenceConfig={"maxTokens": 10, "temperature": 0},
    )
    return r["output"]["message"]["content"][0]["text"].strip().lower(), r["usage"]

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

for m in ["<large-model-id>", "<small-model-id>"]:
    print(evaluate(m))
```

### LLM-as-a-judge (simple version)

```python
JUDGE = "<judge-model-id>"

def judge(question: str, reference: str, answer: str) -> int:
    prompt = (f"Question: {question}\nReference answer: {reference}\nCandidate answer: {answer}\n"
              "Score the candidate 1-5 for correctness against the reference. Reply with the number only.")
    r = rt.converse(modelId=JUDGE, messages=[{"role": "user", "content": [{"text": prompt}]}],
                    inferenceConfig={"maxTokens": 5, "temperature": 0})
    return int(r["output"]["message"]["content"][0]["text"].strip()[0])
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

- FastAPI: keep the model ID in config so switching base → custom is a config change after evaluation.
- LangChain: `ChatBedrockConverse(model="<custom-deployment-arn>")` works like any model; evaluation frameworks (RAGAS, DeepEval, LangSmith) can wrap Bedrock models as candidates or judges.
- LangGraph: evaluate full graphs on task datasets (end-to-end success), not only single LLM calls.

### Docker / compute

Evaluation scripts run fine in CI (GitHub Actions/CodeBuild) with an IAM role; Bedrock does the training compute for customisation jobs; heavier custom training of open models belongs to SageMaker (Topics 30–31).

---

## PART F: Practical Implementation

> **⚠️ BILLABLE:** evaluations cost model tokens (plus judge tokens). Fine-tuning jobs cost per training token × epochs and custom models have monthly storage fees. **Provisioned Throughput is billed hourly and can be very expensive. Don't buy it for learning.** For this lab, do the evaluation harness only; read through the fine-tuning steps without running them unless you've set a budget.

### 1. Prerequisites

Topic 11 lab; a small JSONL test set (30–50 labelled examples you write yourself, no confidential data); two candidate models.

### 2. Console (evaluation)

1. Bedrock → **Evaluations** → Create → Model evaluation (automatic or LLM-as-judge).
2. Choose model(s), task type, metrics, dataset (S3 JSONL or built-in), output S3 location, service role.
3. Run; open the report: scores per metric, example-level explanations from the judge.
4. Try a **RAG evaluation** with a Knowledge Base if you still have one from Topic 13 (remember its cost).

### 3. Console (customisation, read-only walkthrough)

Bedrock → **Custom models** → Customize model → choose method (fine-tuning, distillation, etc.) → base model → data, hyperparameters, output, role, optional VPC/KMS → review cost estimate. Then deployment options (on-demand or Provisioned Throughput).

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
| Fine-tune first | Prompt → RAG → tools → fine-tune, each evaluated |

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
Supervised fine-tuning trains on labelled prompt–response pairs to improve specific tasks. Reinforcement fine-tuning improves alignment using reward functions (for example Lambda functions scoring responses) or invocation logs, instead of fixed labels. Distillation uses a larger teacher model to generate responses for your prompts and fine-tunes a smaller student model to match it. Continued pre-training adapts a model to a domain with large unlabelled text. Separately, Custom Model Import lets you bring weights of supported open architectures trained elsewhere. Custom models are served via on-demand custom model deployment (for supported models) or Provisioned Throughput. Supported methods vary by base model and Region.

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

### Production recommendations

- Evaluation datasets versioned and growing; evaluation gates in CI/CD for prompts, models, KB configs and agents.
- Quality, safety, latency and cost tracked together.
- Fine-tune only with evidence; keep base-model fallback; plan re-tuning when base models are deprecated.
- On-demand custom deployments for variable load; Provisioned Throughput only for proven steady volume.

### Security vulnerabilities

| Risk | Prevention |
|---|---|
| PII memorised by custom model | Redact training data; minimise data |
| Training data exfiltration | KMS, VPC config, least-privilege service roles |
| Poisoned training data | Data provenance, review, validation sets |
| Leaking evaluation datasets with real user data | Anonymise; restrict S3 access |

### Performance and scalability

Batch evaluation jobs; smaller judge models where calibrated; custom small models for high-volume narrow tasks; batch inference for offline workloads.

### Common mistakes

Evaluating on a handful of hand-picked prompts; tuning on the test set; skipping baseline comparison; fine-tuning for facts; leaving Provisioned Throughput running.

### Troubleshooting

| Symptom | Check |
|---|---|
| Evaluation scores fluctuate run to run | Temperature, judge consistency, dataset size |
| Custom model worse than base | Data quality/quantity, hyperparameters, format mismatch |
| Validation loss rising | Overfitting: fewer epochs, more data |
| Surprise bill | Provisioned Throughput, judge tokens, repeated large evaluations |

### Cost and fault tolerance

Evaluate samples before full runs; reuse cached model outputs when only the judge changes; keep the base model as fallback if the custom deployment fails.

---

## PART I: Quick Revision

**Important points**

1. Evaluation first: dataset + metrics + baseline + thresholds, offline and online.
2. Bedrock Evaluations: automatic, LLM-as-judge, human, RAG evaluation.
3. Ladder: prompt → RAG → tools → fine-tune/distil → continued pre-training.
4. RAG for facts; fine-tuning for behaviour/format/cost.
5. Methods: SFT, RFT, distillation, continued pre-training; Custom Model Import.
6. Serve custom models via on-demand deployment (supported models) or Provisioned Throughput (hourly, delete when idle).

**Key terminology:** evaluation dataset, ground truth, LLM-as-a-judge, faithfulness, context recall, supervised fine-tuning, reinforcement fine-tuning, distillation, continued pre-training, epochs, overfitting, Provisioned Throughput, custom model deployment.

**Interview concepts:** evaluating LLM apps, fine-tune vs RAG, Bedrock customisation options, test-vs-production gaps.

**Real-world takeaway:** no change ships without numbers on a representative dataset.

**Common mistakes:** tiny eval sets, judge bias ignored, fine-tuning facts, idle Provisioned Throughput.

**Production considerations:** CI evaluation gates, monitoring, fallbacks, cost controls.

**Next topic:** [Topic 17: Amazon OpenSearch Vector Engine](../level_3_vector_databases_and_rag/17-opensearch-vector-engine.md) (Level 3: Vector Databases and RAG)

---

### References

- [Evaluate the performance of Amazon Bedrock resources](https://docs.aws.amazon.com/bedrock/latest/userguide/evaluation.html)
- [Customize your model to improve its performance](https://docs.aws.amazon.com/bedrock/latest/userguide/custom-models.html)
- [Implementing on-demand deployment with customized Amazon Nova models (AWS ML blog)](https://aws.amazon.com/blogs/machine-learning/implementing-on-demand-deployment-with-customized-amazon-nova-models-on-amazon-bedrock/)
- [Security best practices for fine-tuning in Amazon Bedrock (AWS ML blog)](https://aws.amazon.com/blogs/machine-learning/security-best-practices-to-consider-while-fine-tuning-models-in-amazon-bedrock/)
- [Amazon Bedrock pricing](https://aws.amazon.com/bedrock/pricing/)
