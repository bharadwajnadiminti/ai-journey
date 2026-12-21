# Topic 5: Amazon EC2

> Level 1 — AWS Core Fundamentals · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

EC2 provides resizable virtual machines. You select instance family, size, storage, network and operating system. It offers host-level control compared with managed containers or serverless compute.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Amazon EC2]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Use launch templates and Auto Scaling for repeatability. Attach an instance profile role, use private subnets, encrypt EBS, patch hosts and export logs/metrics. Keep durable state outside replaceable instances.

## 3. AI Engineering use case

AI use case: host a FastAPI/LangChain service or custom ingestion worker. For Bedrock-backed inference, CPU and network capacity may be sufficient because the foundation model runs as a managed service.

## 4. Production considerations

Use launch templates and Auto Scaling for repeatability. Attach an instance profile role, use private subnets, encrypt EBS, patch hosts and export logs/metrics. Keep durable state outside replaceable instances.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** When choose EC2 over Fargate?

**Answer:** When host control, specialised drivers or hardware is required.

**Question 2:** How does EC2 access S3 securely?

**Answer:** Through an instance profile role and temporary credentials.

**Question 3:** Why avoid local instance state?

**Answer:** Instances can be replaced; durable state belongs in managed storage.

## 7. Quick revision

- **Core idea:** Amazon EC2 solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** AI use case: host a FastAPI/LangChain service or custom ingestion worker. For Bedrock-backed inference, CPU and network capacity may be sufficient because the foundation model runs as a managed service.
- **Production takeaway:** Use launch templates and Auto Scaling for repeatability. Attach an instance profile role, use private subnets, encrypt EBS, patch hosts and export logs/metrics. Keep durable state outside replaceable instances.
- **Next topic:** Topic 6: AWS Security Groups.

## 8. References

- https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/concepts.html
- https://aws.amazon.com/ec2/instance-types/
