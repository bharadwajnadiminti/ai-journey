# Topic 40: Authentication, Authorisation and CI/CD for AI Applications

> Level 8 — Production AI Architecture · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

Authentication verifies identity; authorisation determines permitted actions. CI/CD automates build, test, security checks and controlled deployment of application/infrastructure changes.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Authentication, Authorisation and CI/CD for AI Applications]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** A valid JWT does not grant access to every document. Validate issuer, audience, expiry and signature, then enforce business permissions. Keep CI and runtime roles separate.

## 3. AI Engineering use case

A user authenticates through an OIDC provider. FastAPI validates token claims and applies application permissions; CI uses OIDC federation to assume a deployment role rather than storing cloud keys.

## 4. Production considerations

A valid JWT does not grant access to every document. Validate issuer, audience, expiry and signature, then enforce business permissions. Keep CI and runtime roles separate.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** Authentication vs authorisation?

**Answer:** Proving identity vs deciding permitted actions.

**Question 2:** Why OIDC for CI?

**Answer:** Short-lived role credentials instead of stored keys.

**Question 3:** Is JWT validation enough for document access?

**Answer:** No, resource-level permissions are required.

## 7. Quick revision

- **Core idea:** Authentication, Authorisation and CI/CD for AI Applications solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** A user authenticates through an OIDC provider. FastAPI validates token claims and applies application permissions; CI uses OIDC federation to assume a deployment role rather than storing cloud keys.
- **Production takeaway:** A valid JWT does not grant access to every document. Validate issuer, audience, expiry and signature, then enforce business permissions. Keep CI and runtime roles separate.
- **Next topic:** Topic 41: Infrastructure as Code, High Availability and Disaster Recovery.

## 8. References

- https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_providers_create_oidc.html
- https://docs.aws.amazon.com/codepipeline/latest/userguide/welcome.html
