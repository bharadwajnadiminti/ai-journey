# Topic 34: IAM Security Best Practices, KMS Encryption and AWS WAF

> Level 7 — Monitoring and Security · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

This topic combines workload identity, least privilege, encryption and web application protection. WAF filters HTTP requests; IAM and KMS protect AWS resources and data.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[IAM Security Best Practices, KMS Encryption and AWS WAF]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** WAF is not application authorisation. IAM is not a network firewall. KMS encryption does not enforce tenant-level document permissions. Use layered controls.

## 3. AI Engineering use case

A public AI API uses WAF rules against common web exploits and abusive traffic, IAM roles for service access, and KMS for encrypted storage.

## 4. Production considerations

WAF is not application authorisation. IAM is not a network firewall. KMS encryption does not enforce tenant-level document permissions. Use layered controls.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** What does WAF protect against?

**Answer:** Selected web request patterns and abusive traffic.

**Question 2:** Does KMS replace IAM?

**Answer:** No.

**Question 3:** Why federation?

**Answer:** Central workforce identity and temporary access without long-lived IAM user credentials.

## 7. Quick revision

- **Core idea:** IAM Security Best Practices, KMS Encryption and AWS WAF solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** A public AI API uses WAF rules against common web exploits and abusive traffic, IAM roles for service access, and KMS for encrypted storage.
- **Production takeaway:** WAF is not application authorisation. IAM is not a network firewall. KMS encryption does not enforce tenant-level document permissions. Use layered controls.
- **Next topic:** Topic 35: LLM Observability, Logging and Monitoring.

## 8. References

- https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html
- https://docs.aws.amazon.com/waf/latest/developerguide/what-is-aws-waf.html
