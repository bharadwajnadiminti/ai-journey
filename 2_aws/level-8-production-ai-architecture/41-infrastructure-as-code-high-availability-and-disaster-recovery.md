# Topic 41: Infrastructure as Code, High Availability and Disaster Recovery

> Level 8 — Production AI Architecture · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

Infrastructure as Code defines cloud resources in version-controlled templates. High availability reduces downtime within a deployment; DR restores service after larger failures.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Infrastructure as Code, High Availability and Disaster Recovery]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** DR design must follow business RTO/RPO. IaC improves repeatability but does not guarantee safe changes; review destructive plans, protect state, detect drift and test rollback.

## 3. AI Engineering use case

Define VPC, IAM, ECS, S3, queues and monitoring with CDK, CloudFormation or Terraform. Deploy across AZs and maintain tested backup/restore or secondary-Region strategy.

## 4. Production considerations

DR design must follow business RTO/RPO. IaC improves repeatability but does not guarantee safe changes; review destructive plans, protect state, detect drift and test rollback.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** RTO vs RPO?

**Answer:** Target recovery time vs acceptable data-loss window.

**Question 2:** Does multi-AZ equal DR?

**Answer:** No.

**Question 3:** Why IaC?

**Answer:** Repeatability, reviewability, automation and drift management.

## 7. Quick revision

- **Core idea:** Infrastructure as Code, High Availability and Disaster Recovery solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** Define VPC, IAM, ECS, S3, queues and monitoring with CDK, CloudFormation or Terraform. Deploy across AZs and maintain tested backup/restore or secondary-Region strategy.
- **Production takeaway:** DR design must follow business RTO/RPO. IaC improves repeatability but does not guarantee safe changes; review destructive plans, protect state, detect drift and test rollback.
- **Next topic:** Topic 42: Enterprise AI System Design Capstone.

## 8. References

- https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/Welcome.html
- https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/disaster-recovery.html
