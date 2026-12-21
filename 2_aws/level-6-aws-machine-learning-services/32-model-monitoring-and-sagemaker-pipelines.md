# Topic 32: Model Monitoring and SageMaker Pipelines

> Level 6 — AWS Machine Learning Services · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

SageMaker Pipelines orchestrates repeatable ML steps such as processing, training, evaluation and registration. Model Monitor detects selected data/model quality issues against baselines.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Model Monitoring and SageMaker Pipelines]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Monitoring needs meaningful baselines and, for outcome quality, ground truth. Drift is a signal to investigate, not proof of model inaccuracy. Keep training and evaluation data separate.

## 3. AI Engineering use case

A pipeline validates data, trains a model, evaluates it and registers it only when metrics pass. Monitoring compares production inputs/predictions with baselines and alerts on drift.

## 4. Production considerations

Monitoring needs meaningful baselines and, for outcome quality, ground truth. Drift is a signal to investigate, not proof of model inaccuracy. Keep training and evaluation data separate.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** What is data drift?

**Answer:** Input distribution change relative to baseline.

**Question 2:** Does drift prove degradation?

**Answer:** No, investigate and evaluate outcomes.

**Question 3:** Why condition steps?

**Answer:** Prevent promotion when evaluation criteria fail.

## 7. Quick revision

- **Core idea:** Model Monitoring and SageMaker Pipelines solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** A pipeline validates data, trains a model, evaluates it and registers it only when metrics pass. Monitoring compares production inputs/predictions with baselines and alerts on drift.
- **Production takeaway:** Monitoring needs meaningful baselines and, for outcome quality, ground truth. Drift is a signal to investigate, not proof of model inaccuracy. Keep training and evaluation data separate.
- **Next topic:** Topic 33: Amazon CloudWatch, AWS CloudTrail and AWS X-Ray.

## 8. References

- https://docs.aws.amazon.com/sagemaker/latest/dg/pipelines.html
- https://docs.aws.amazon.com/sagemaker/latest/dg/model-monitor.html
