# Topic 29: Application Load Balancer and Auto Scaling

> Level 5 — Containerisation and Deployment · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

ALB distributes HTTP/HTTPS requests across healthy targets. Auto Scaling adjusts compute capacity based on policies and metrics.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Application Load Balancer and Auto Scaling]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Scale on the bottleneck metric. CPU may not reflect LLM wait time; queue depth or requests per target may be more useful. Scaling API tasks does not increase Bedrock quotas.

## 3. AI Engineering use case

Scale a RAG API horizontally across ECS tasks or EC2 instances. Health checks remove unhealthy targets; scaling reacts to request count, CPU or queue backlog.

## 4. Production considerations

Scale on the bottleneck metric. CPU may not reflect LLM wait time; queue depth or requests per target may be more useful. Scaling API tasks does not increase Bedrock quotas.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** Why can scaling app tasks fail to fix latency?

**Answer:** The bottleneck may be model throttling, retrieval or database capacity.

**Question 2:** What does target tracking do?

**Answer:** Adjusts capacity to maintain a target metric.

**Question 3:** Why health checks?

**Answer:** Stop routing to unhealthy targets.

## 7. Quick revision

- **Core idea:** Application Load Balancer and Auto Scaling solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** Scale a RAG API horizontally across ECS tasks or EC2 instances. Health checks remove unhealthy targets; scaling reacts to request count, CPU or queue backlog.
- **Production takeaway:** Scale on the bottleneck metric. CPU may not reflect LLM wait time; queue depth or requests per target may be more useful. Scaling API tasks does not increase Bedrock quotas.
- **Next topic:** Topic 30: Amazon SageMaker AI and SageMaker Studio.

## 8. References

- https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html
- https://docs.aws.amazon.com/autoscaling/ec2/userguide/what-is-amazon-ec2-auto-scaling.html
