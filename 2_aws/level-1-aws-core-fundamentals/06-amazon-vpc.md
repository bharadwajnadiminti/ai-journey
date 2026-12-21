# Topic 6: Amazon VPC

> Level 1 — AWS Core Fundamentals · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

A VPC is a logically isolated network in an AWS Region. It defines IP ranges, subnets, routes, gateways and network controls.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Amazon VPC]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** A public subnet has a route to an Internet Gateway. A private subnet has no direct inbound internet route. NAT Gateway provides outbound IPv4 internet access when routed through it. Gateway and interface endpoints provide private access to supported AWS services.

## 3. AI Engineering use case

AI use case: expose only an ALB publicly, keep FastAPI containers and vector databases in private subnets, and use VPC endpoints for supported AWS services.

## 4. Production considerations

A public subnet has a route to an Internet Gateway. A private subnet has no direct inbound internet route. NAT Gateway provides outbound IPv4 internet access when routed through it. Gateway and interface endpoints provide private access to supported AWS services.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** What makes a subnet public?

**Answer:** Its route table has a route to an Internet Gateway.

**Question 2:** Why use VPC endpoints?

**Answer:** Private connectivity to supported AWS services.

**Question 3:** Does a VPC automatically isolate workloads?

**Answer:** No; routes, Security Groups, NACLs and service policies still matter.

## 7. Quick revision

- **Core idea:** Amazon VPC solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** AI use case: expose only an ALB publicly, keep FastAPI containers and vector databases in private subnets, and use VPC endpoints for supported AWS services.
- **Production takeaway:** A public subnet has a route to an Internet Gateway. A private subnet has no direct inbound internet route. NAT Gateway provides outbound IPv4 internet access when routed through it. Gateway and interface endpoints provide private access to supported AWS services.
- **Next topic:** Topic 7: AWS Secrets Manager.

## 8. References

- https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html
- https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints.html
