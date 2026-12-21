# Topic 31: Training Jobs, Processing Jobs, Model Deployment and Inference

> Level 6 — AWS Machine Learning Services · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

Training jobs fit model parameters; processing jobs prepare or analyse data; deployment exposes a model for inference. Inference may be real-time, asynchronous or batch.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Training Jobs, Processing Jobs, Model Deployment and Inference]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Separate training and inference environments. Select inference mode based on latency, payload size, throughput and workload pattern. Version model artefacts and validate before production traffic.

## 3. AI Engineering use case

Train a classifier on curated risk data, preprocess features, deploy a real-time endpoint for online scoring and use batch transform for nightly portfolio scoring.

## 4. Production considerations

Separate training and inference environments. Select inference mode based on latency, payload size, throughput and workload pattern. Version model artefacts and validate before production traffic.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** Real-time vs batch inference?

**Answer:** Online low-latency requests vs offline bulk predictions.

**Question 2:** Why processing job?

**Answer:** Managed scalable preprocessing/evaluation.

**Question 3:** What is a model artefact?

**Answer:** Saved model and required files produced by training.

## 7. Quick revision

- **Core idea:** Training Jobs, Processing Jobs, Model Deployment and Inference solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** Train a classifier on curated risk data, preprocess features, deploy a real-time endpoint for online scoring and use batch transform for nightly portfolio scoring.
- **Production takeaway:** Separate training and inference environments. Select inference mode based on latency, payload size, throughput and workload pattern. Version model artefacts and validate before production traffic.
- **Next topic:** Topic 32: Model Monitoring and SageMaker Pipelines.

## 8. References

- https://docs.aws.amazon.com/sagemaker/latest/dg/how-it-works-training.html
- https://docs.aws.amazon.com/sagemaker/latest/dg/deploy-model.html
