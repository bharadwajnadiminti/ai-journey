# Topic 30: Amazon SageMaker AI and SageMaker Studio

> Level 6 — AWS Machine Learning Services · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

SageMaker AI is a managed platform for building, training, tuning, deploying and operating ML models. SageMaker Studio provides an integrated environment for ML development.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Amazon SageMaker AI and SageMaker Studio]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Separate model development from inference. Data governance, reproducibility, instance choice and endpoint scaling affect cost and reliability.

## 3. AI Engineering use case

Use SageMaker when training/hosting custom models or managing ML lifecycle. For many foundation-model API use cases, Bedrock reduces infrastructure responsibility.

## 4. Production considerations

Separate model development from inference. Data governance, reproducibility, instance choice and endpoint scaling affect cost and reliability.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** SageMaker vs Bedrock?

**Answer:** Custom ML lifecycle/training/hosting vs managed access to supported foundation models.

**Question 2:** What is a training job?

**Answer:** Managed execution of training code on provisioned compute.

**Question 3:** Why track experiments?

**Answer:** Reproducibility and comparison.

## 7. Quick revision

- **Core idea:** Amazon SageMaker AI and SageMaker Studio solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** Use SageMaker when training/hosting custom models or managing ML lifecycle. For many foundation-model API use cases, Bedrock reduces infrastructure responsibility.
- **Production takeaway:** Separate model development from inference. Data governance, reproducibility, instance choice and endpoint scaling affect cost and reliability.
- **Next topic:** Topic 31: Training Jobs, Processing Jobs, Model Deployment and Inference.

## 8. References

- https://docs.aws.amazon.com/sagemaker/latest/dg/whatis.html
