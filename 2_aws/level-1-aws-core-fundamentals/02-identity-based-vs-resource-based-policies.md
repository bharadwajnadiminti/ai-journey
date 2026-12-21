# Topic 2: Identity-Based vs Resource-Based Policies

> Level 1 — AWS Core Fundamentals · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

Identity-based policies attach to users, groups or roles and describe what the identity can do. Resource-based policies attach to resources such as S3 buckets, SQS queues or KMS keys and define which principals may access them.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Identity-Based vs Resource-Based Policies]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** SCPs and permissions boundaries are permission ceilings, not grants. Session and VPC endpoint policies can further restrict requests. Cross-account access generally requires caller-side and resource-side authorisation. Always check explicit Deny and service-specific evaluation rules.

## 3. AI Engineering use case

AI use case: an ECS role in Account A reads a document bucket in Account B. The role policy and bucket policy must permit the intended access; SSE-KMS may also require KMS key-policy and IAM permissions.

## 4. Production considerations

SCPs and permissions boundaries are permission ceilings, not grants. Session and VPC endpoint policies can further restrict requests. Cross-account access generally requires caller-side and resource-side authorisation. Always check explicit Deny and service-specific evaluation rules.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** Do SCPs grant permissions?

**Answer:** No, they set maximum available permissions.

**Question 2:** Why can S3 GetObject fail even when the role policy allows it?

**Answer:** A bucket policy, KMS key policy, endpoint policy or explicit Deny may block it.

**Question 3:** What is a trust policy?

**Answer:** A resource policy on an IAM role that defines who may assume it.

## 7. Quick revision

- **Core idea:** Identity-Based vs Resource-Based Policies solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** AI use case: an ECS role in Account A reads a document bucket in Account B. The role policy and bucket policy must permit the intended access; SSE-KMS may also require KMS key-policy and IAM permissions.
- **Production takeaway:** SCPs and permissions boundaries are permission ceilings, not grants. Session and VPC endpoint policies can further restrict requests. Cross-account access generally requires caller-side and resource-side authorisation. Always check explicit Deny and service-specific evaluation rules.
- **Next topic:** Topic 3: Amazon S3.

## 8. References

- https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html
- https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html
