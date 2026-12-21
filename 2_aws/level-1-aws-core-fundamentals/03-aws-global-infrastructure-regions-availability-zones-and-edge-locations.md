# Topic 3: AWS Global Infrastructure – Regions, Availability Zones and Edge Locations

> Level 1 — AWS Core Fundamentals · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

A Region is a separate geographic area. Each Region contains multiple isolated Availability Zones (AZs). Edge locations support services such as CloudFront. Choose a Region based on service/model availability, data residency, latency, resilience and cost.

## 2. Architecture and important concepts

![AWS global infrastructure overview](https://assets.datacamp.com/production/repositories/6455/datasets/21baa8b9a40f4c4229a6b1f8f11c06696d2242a9/Screenshot%202023-10-08%20135553.png)

*Reference: [AWS Global Infrastructure](https://aws.amazon.com/about-aws/global-infrastructure/regions_az/). Verify current details on the official AWS page.*

```mermaid
flowchart LR
  A[Request or event] --> B[AWS Global Infrastructure – Regions, Availability Zones and Edge Locations]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Multi-AZ improves resilience to an AZ failure; it is not Regional disaster recovery. Multi-Region requires explicit replication, failover, model availability checks, secrets/configuration replication and tested recovery procedures. Define RTO and RPO before implementing DR.

## 3. AI Engineering use case

AI use case: deploy a RAG API, vector store and Bedrock integration in a Region that supports the chosen model and meets data-governance requirements. Use multiple AZs for regional high availability.

## 4. Production considerations

Multi-AZ improves resilience to an AZ failure; it is not Regional disaster recovery. Multi-Region requires explicit replication, failover, model availability checks, secrets/configuration replication and tested recovery procedures. Define RTO and RPO before implementing DR.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** Does an AZ equal one data centre?

**Answer:** An AZ consists of one or more discrete data centres.

**Question 2:** Is multi-AZ the same as multi-Region?

**Answer:** No; they address different failure domains.

**Question 3:** What matters when selecting a Bedrock Region?

**Answer:** Model availability, governance, latency, networking and cost.

## 7. Quick revision

- **Core idea:** AWS Global Infrastructure – Regions, Availability Zones and Edge Locations solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** AI use case: deploy a RAG API, vector store and Bedrock integration in a Region that supports the chosen model and meets data-governance requirements. Use multiple AZs for regional high availability.
- **Production takeaway:** Multi-AZ improves resilience to an AZ failure; it is not Regional disaster recovery. Multi-Region requires explicit replication, failover, model availability checks, secrets/configuration replication and tested recovery procedures. Define RTO and RPO before implementing DR.
- **Next topic:** Topic 4: Amazon EC2.

## 8. References

- https://docs.aws.amazon.com/global-infrastructure/latest/regions/aws-regions-availability-zones.html
- https://aws.amazon.com/about-aws/global-infrastructure/
