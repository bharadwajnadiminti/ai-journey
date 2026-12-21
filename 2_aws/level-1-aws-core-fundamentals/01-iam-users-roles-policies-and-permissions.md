# Topic 1: IAM – Users, Roles, Policies and Permissions

> Level 1 — AWS Core Fundamentals · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

IAM controls who can authenticate to AWS and what an authenticated principal may do. IAM users are long-lived identities; roles are assumable identities that provide temporary credentials. For modern workloads, prefer roles and federation over static access keys.

## 2. Architecture and important concepts

![AWS IAM authorization architecture](https://docs.aws.amazon.com/images/IAM/latest/UserGuide/images/intro-diagram_800.png)

*Source: [AWS — How IAM works](https://docs.aws.amazon.com/IAM/latest/UserGuide/intro-structure.html).*

```mermaid
flowchart LR
  A[Request or event] --> B[IAM – Users, Roles, Policies and Permissions]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Trust policy decides who may assume a role; permissions policy decides what the role session can do. STS issues temporary credentials. A request is evaluated against applicable identity/resource policies and guardrails; explicit Deny wins, and access is otherwise denied unless an applicable Allow exists.

## 3. AI Engineering use case

AI use case: use separate ECS task roles for the RAG query API and document-ingestion worker. The API role can invoke the approved Bedrock model and query the vector store; the worker can read source documents and write index records. This separation limits blast radius.

## 4. Production considerations

Trust policy decides who may assume a role; permissions policy decides what the role session can do. STS issues temporary credentials. A request is evaluated against applicable identity/resource policies and guardrails; explicit Deny wins, and access is otherwise denied unless an applicable Allow exists.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** How does a role differ from a user?

**Answer:** A role is assumed and provides temporary credentials; a user is a persistent identity.

**Question 2:** Why use roles for workloads?

**Answer:** They avoid embedded long-lived keys and support automatic credential rotation.

**Question 3:** Trust policy vs permissions policy?

**Answer:** Trust defines who can assume; permissions define allowed actions/resources.

## 7. Quick revision

- **Core idea:** IAM – Users, Roles, Policies and Permissions solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** AI use case: use separate ECS task roles for the RAG query API and document-ingestion worker. The API role can invoke the approved Bedrock model and query the vector store; the worker can read source documents and write index records. This separation limits blast radius.
- **Production takeaway:** Trust policy decides who may assume a role; permissions policy decides what the role session can do. STS issues temporary credentials. A request is evaluated against applicable identity/resource policies and guardrails; explicit Deny wins, and access is otherwise denied unless an applicable Allow exists.
- **Next topic:** Topic 2: AWS Global Infrastructure – Regions, Availability Zones and Edge Locations.

## 8. References

- https://docs.aws.amazon.com/IAM/latest/UserGuide/introduction.html
- https://docs.aws.amazon.com/IAM/latest/UserGuide/intro-structure.html
- https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles.html
