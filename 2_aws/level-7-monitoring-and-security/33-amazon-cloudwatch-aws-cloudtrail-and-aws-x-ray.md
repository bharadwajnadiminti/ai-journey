# Topic 33: Amazon CloudWatch, AWS CloudTrail and AWS X-Ray

> Level 7 — Monitoring and Security · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

CloudWatch collects metrics, logs and alarms; CloudTrail records AWS API activity; X-Ray traces requests across instrumented components.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Amazon CloudWatch, AWS CloudTrail and AWS X-Ray]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Use correlation IDs and structured logs. Avoid logging secrets, raw sensitive prompts or full retrieved documents by default. CloudTrail is an audit trail, not a replacement for application logs.

## 3. AI Engineering use case

Trace a RAG request across API, FastAPI, retrieval and Bedrock. CloudWatch shows operational health, CloudTrail shows who changed/called AWS APIs, and X-Ray shows distributed request paths.

## 4. Production considerations

Use correlation IDs and structured logs. Avoid logging secrets, raw sensitive prompts or full retrieved documents by default. CloudTrail is an audit trail, not a replacement for application logs.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** CloudWatch vs CloudTrail?

**Answer:** Operational metrics/logs vs AWS API audit.

**Question 2:** What does X-Ray diagnose?

**Answer:** Latency/errors across request segments.

**Question 3:** What should an LLM trace capture?

**Answer:** Stage timings, model ID, token counts, retrieval metrics and safe correlation metadata.

## 7. Quick revision

- **Core idea:** Amazon CloudWatch, AWS CloudTrail and AWS X-Ray solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** Trace a RAG request across API, FastAPI, retrieval and Bedrock. CloudWatch shows operational health, CloudTrail shows who changed/called AWS APIs, and X-Ray shows distributed request paths.
- **Production takeaway:** Use correlation IDs and structured logs. Avoid logging secrets, raw sensitive prompts or full retrieved documents by default. CloudTrail is an audit trail, not a replacement for application logs.
- **Next topic:** Topic 34: IAM Security Best Practices, KMS Encryption and AWS WAF.

## 8. References

- https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html
- https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html
- https://docs.aws.amazon.com/xray/latest/devguide/aws-xray.html
