# Topic 28: Amazon EKS

> Level 5 — Containerisation and Deployment · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

EKS is managed Kubernetes. AWS operates the control plane while you manage worker capacity and Kubernetes resources according to the chosen compute model.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Amazon EKS]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** EKS adds Kubernetes operational complexity. Use workload identity rather than node-wide credentials, namespaces, network policies and resource requests/limits.

## 3. AI Engineering use case

Use EKS when an organisation standardises on Kubernetes, needs Kubernetes APIs/operators or has complex platform requirements. Do not choose it merely because the application uses containers.

## 4. Production considerations

EKS adds Kubernetes operational complexity. Use workload identity rather than node-wide credentials, namespaces, network policies and resource requests/limits.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** EKS vs ECS?

**Answer:** Kubernetes ecosystem/portability vs AWS-native simpler orchestration.

**Question 2:** How give Pods AWS permissions?

**Answer:** EKS Pod Identity or IAM Roles for Service Accounts.

**Question 3:** Why resource requests?

**Answer:** Scheduling and capacity planning.

## 7. Quick revision

- **Core idea:** Amazon EKS solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** Use EKS when an organisation standardises on Kubernetes, needs Kubernetes APIs/operators or has complex platform requirements. Do not choose it merely because the application uses containers.
- **Production takeaway:** EKS adds Kubernetes operational complexity. Use workload identity rather than node-wide credentials, namespaces, network policies and resource requests/limits.
- **Next topic:** Topic 29: Application Load Balancer and Auto Scaling.

## 8. References

- https://docs.aws.amazon.com/eks/latest/userguide/what-is-eks.html
