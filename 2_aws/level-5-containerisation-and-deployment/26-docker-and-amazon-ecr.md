# Topic 26: Docker and Amazon ECR

> Level 5 — Containerisation and Deployment · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

Docker packages an application and dependencies into an image. ECR is a managed container registry for storing and scanning images.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Docker and Amazon ECR]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Keep images small, reproducible and non-root. Never bake secrets into image layers. Use scanning and lifecycle policies.

## 3. AI Engineering use case

Package FastAPI/LangChain into an immutable image, push to ECR and deploy through ECS. Pin dependencies and use image digests or immutable tags for repeatable releases.

## 4. Production considerations

Keep images small, reproducible and non-root. Never bake secrets into image layers. Use scanning and lifecycle policies.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** Image vs container?

**Answer:** Image is package template; container is running instance.

**Question 2:** Why ECR?

**Answer:** Managed private registry integrated with AWS.

**Question 3:** Avoid secret leaks?

**Answer:** Retrieve secrets at runtime, not in Docker build layers.

## 7. Quick revision

- **Core idea:** Docker and Amazon ECR solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** Package FastAPI/LangChain into an immutable image, push to ECR and deploy through ECS. Pin dependencies and use image digests or immutable tags for repeatable releases.
- **Production takeaway:** Keep images small, reproducible and non-root. Never bake secrets into image layers. Use scanning and lifecycle policies.
- **Next topic:** Topic 27: Amazon ECS and AWS Fargate.

## 8. References

- https://docs.docker.com/get-started/
- https://docs.aws.amazon.com/AmazonECR/latest/userguide/what-is-ecr.html
