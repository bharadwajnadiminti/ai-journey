# Topic 27: Amazon ECS and AWS Fargate

> Level 5 — Containerisation and Deployment · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

ECS orchestrates containers using tasks and services. Fargate is serverless compute for ECS tasks, removing EC2 host management.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Amazon ECS and AWS Fargate]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Task role is for application AWS access; execution role is for ECS platform operations such as image pulls and log delivery. Fargate removes host management, not networking/IAM responsibilities.

## 3. AI Engineering use case

Run stateless FastAPI RAG APIs and ingestion workers as separate ECS services. Scale API by request load and workers by queue depth.

## 4. Production considerations

Task role is for application AWS access; execution role is for ECS platform operations such as image pulls and log delivery. Fargate removes host management, not networking/IAM responsibilities.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** Task role vs execution role?

**Answer:** Application permissions vs ECS startup/logging permissions.

**Question 2:** Why ECS service?

**Answer:** Maintains desired task count and deployments.

**Question 3:** When Fargate?

**Answer:** When workload fits and host management is not desired.

## 7. Quick revision

- **Core idea:** Amazon ECS and AWS Fargate solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** Run stateless FastAPI RAG APIs and ingestion workers as separate ECS services. Scale API by request load and workers by queue depth.
- **Production takeaway:** Task role is for application AWS access; execution role is for ECS platform operations such as image pulls and log delivery. Fargate removes host management, not networking/IAM responsibilities.
- **Next topic:** Topic 28: Amazon EKS.

## 8. References

- https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html
- https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html
