# Topic 7: AWS Security Groups

> Level 1 — AWS Core Fundamentals · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

Security Groups are stateful virtual firewalls attached to network interfaces and supported resources. They contain allow rules for inbound and outbound traffic; they have no explicit deny rules.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[AWS Security Groups]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Use Security Group references instead of fixed private IPs where appropriate. Response traffic for an allowed connection is automatically permitted. Network ACLs are stateless and operate at subnet level.

## 3. AI Engineering use case

AI use case: ALB Security Group accepts HTTPS from clients; API Security Group accepts the application port only from the ALB Security Group; database Security Group accepts its port only from the API Security Group.

## 4. Production considerations

Use Security Group references instead of fixed private IPs where appropriate. Response traffic for an allowed connection is automatically permitted. Network ACLs are stateless and operate at subnet level.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** Are Security Groups stateful?

**Answer:** Yes.

**Question 2:** Can Security Groups explicitly deny a source?

**Answer:** No, they are allow-only.

**Question 3:** How should database access be scoped?

**Answer:** Allow the DB port from the application Security Group, not the public internet.

## 7. Quick revision

- **Core idea:** AWS Security Groups solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** AI use case: ALB Security Group accepts HTTPS from clients; API Security Group accepts the application port only from the ALB Security Group; database Security Group accepts its port only from the API Security Group.
- **Production takeaway:** Use Security Group references instead of fixed private IPs where appropriate. Response traffic for an allowed connection is automatically permitted. Network ACLs are stateless and operate at subnet level.
- **Next topic:** Topic 8: AWS KMS.

## 8. References

- https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html
