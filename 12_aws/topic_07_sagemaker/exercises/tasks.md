# Exercises for Topic 7: Amazon SageMaker AI

[All topics](../../README.md)

**Sub-topics:** [30: Amazon SageMaker AI and SageMaker Studio](../30_sagemaker_overview.md) · [31: Training Jobs, Processing Jobs, Model Deployment and Inference](../31_sagemaker_workloads.md) · [32: Model Monitoring and SageMaker Pipelines](../32_sagemaker_operations.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | From the notebook to the job | [30](../30_sagemaker_overview.md), [31](../31_sagemaker_workloads.md) | [`train.py`](train.py), [`launch.py`](launch.py), [`ex1.md`](ex1.md) | to do |
| Exercise 2 | Four kinds of endpoints | [31](../31_sagemaker_workloads.md) | [`serve.py`](serve.py), [`ex2.md`](ex2.md) | to do |
| Exercise 3 | Noticing drift | [32](../32_sagemaker_operations.md) | [`drift.py`](drift.py), [`test_drift.py`](test_drift.py), [`ex3.md`](ex3.md) | to do |
| Exercise 4 | A pipeline with an approval | [32](../32_sagemaker_operations.md), [30](../30_sagemaker_overview.md) | [`pipeline.py`](pipeline.py), [`ex4.md`](ex4.md) | to do |
| Bonus | SageMaker or not? | [30](../30_sagemaker_overview.md), [31](../31_sagemaker_workloads.md) | [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: From the notebook to the job

**File:** [`train.py`](train.py), [`launch.py`](launch.py), [`ex1.md`](ex1.md) · **Sub-topics:** [30](../30_sagemaker_overview.md), [31](../31_sagemaker_workloads.md)

Turn a notebook into a training job that can be repeated.

**The full task**

```text
1. A small classifier with scikit-learn: urgency of support tickets. First locally, with arguments for all settings.
2. The same script as a SageMaker training job: data from S3, model back to S3, metrics into the log.
3. Run it locally first in the same container, then once on a small instance, with a time limit.
4. Then as spot. What do you save?
5. Record the experiment: parameters, metrics, version of data and code. Repeat run 1 exactly.
6. In ex1.md: costs per run, and what you'd need SageMaker for at all with this task.
```

**Hints**

- `max_run` protects you against a job that never ends.
- Delete Studio apps and notebooks after use. They cost money even when they do nothing.

**Expected result**

- The same metric locally and in the job, and a run for a few cents.

---

## Exercise 2: Four kinds of endpoints

**File:** [`serve.py`](serve.py), [`ex2.md`](ex2.md) · **Sub-topics:** [31](../31_sagemaker_workloads.md)

Choose the right kind of delivery with a calculation instead of a feeling.

**The full task**

```text
1. Four loads: a) 50 requests/s all day, b) 200 a day at random, c) 100,000 once at night, d) files of 500 MB, 10 minutes each.
2. For each: real-time, serverless, asynchronous or batch transform? Calculate the costs per month for all four kinds.
3. Set up one of them for your classifier (serverless is the cheapest for trying out). Measure the cold start.
4. Your own container with /ping and /invocations, tested locally.
5. The same model in Lambda or on Fargate: what would that cost, and what would be missing?
6. Delete the endpoint. Check it.
```

**Hints**

- A real-time endpoint costs money by the hour, whether or not somebody asks.

**Expected result**

- A table with 16 cells, and a clear winner per load.

---

## Exercise 3: Noticing drift

**File:** [`drift.py`](drift.py), [`test_drift.py`](test_drift.py), [`ex3.md`](ex3.md) · **Sub-topics:** [32](../32_sagemaker_operations.md)

Recognise that a model is getting worse before a customer reports it.

**The full task**

```text
1. Simulate 12 weeks of requests. From week 7 on, the inputs change slowly, from week 10 on, the meaning changes.
2. Measure per week: PSI per feature, distribution of the predictions, and the real accuracy (known 2 weeks later).
3. Limits for a warning and an alarm. How many weeks before the accuracy do they react?
4. False alarms: 12 weeks without a change. How often is there a warning?
5. The same for a RAG system: what are the "inputs" there? Topics of the questions, language, hit values.
6. Describe how you'd run this on AWS, now that Model Monitor is closed to new customers.
```

**Hints**

- A job on a schedule and a metric in CloudWatch are enough.

**Expected result**

- The alarm comes at least two weeks before the accuracy visibly falls, with at most one false alarm.

---

## Exercise 4: A pipeline with an approval

**File:** [`pipeline.py`](pipeline.py), [`ex4.md`](ex4.md) · **Sub-topics:** [32](../32_sagemaker_operations.md), [30](../30_sagemaker_overview.md)

Automate the way from new data to the approved model.

**The full task**

```text
1. Steps: check the data, prepare, train, evaluate, compare with the current model, register.
2. Only register if it's better by at least 1 point and not worse than 2 points in any group.
3. Approval by a person in the registry, then delivery.
4. Provoke three cases: broken data, a worse model, a better model with one bad group.
5. A cache, so that an unchanged step doesn't run again.
6. In ex4.md: which data, which code and which run does the model come from that's active today? Show the trail.
```

**Hints**

- Develop with the local mode of the pipeline.

**Expected result**

- Two of the three cases are stopped before the registry.

---

## Bonus: SageMaker or not?

**File:** [`bonus.md`](bonus.md) · **Sub-topics:** [30](../30_sagemaker_overview.md), [31](../31_sagemaker_workloads.md)

An AI Engineer often needs SageMaker less than the architecture pictures suggest. Check it.

**The full task**

```text
1. Take 8 tasks: calling an LLM, embeddings for 1 million texts, a reranker of your own, fine-tuning a small LLM,
   forecasting, an experiment log, running an open model, evaluating prompts.
2. For each one: SageMaker, Bedrock, a container on ECS, Batch, or a tool outside AWS? With reasons and rough costs.
3. Ask yourself for each: what would a team of three have to look after?
4. Summarise it as a decision tree with at most six questions.
```

**Hints**

- Name the point at which your answer changes: how much traffic, how many models, how many people?

**Expected result**

- A page that you could show in an interview when somebody asks "have you used SageMaker?".
