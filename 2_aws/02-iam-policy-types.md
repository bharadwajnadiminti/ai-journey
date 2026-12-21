# 02 — Identity-Based vs Resource-Based Policies

![IAM policy layers](assets/02-iam-policy-types.svg)


**Level:** 1 — AWS Core Fundamentals

## A. Topic overview

AWS evaluates multiple policy types when deciding whether a request is authorised. Two foundational types are **identity-based policies**, attached to an IAM identity, and **resource-based policies**, attached to a resource.

This distinction matters when a RAG application accesses S3, SNS, SQS, Lambda or a resource in another AWS account.

## B. Important concepts

| Feature | Identity-based policy | Resource-based policy |
|---|---|---|
| Attached to | User, group or role | Supported resource |
| Main question | What can this identity do? | Who can access this resource? |
| Principal field | Not used in ordinary identity policies | Identifies permitted principal |
| Examples | IAM role policy | S3 bucket or SQS queue policy |
| Cross-account use | Caller-side permission may be needed | Can grant an external principal access, subject to other controls |

Example identity policy:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": "s3:GetObject",
    "Resource": "arn:aws:s3:::team-rag-docs/*"
  }]
}
```

Example resource policy (illustrative bucket policy):

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": {"AWS": "arn:aws:iam::111122223333:role/RagQueryRole"},
    "Action": "s3:GetObject",
    "Resource": "arn:aws:s3:::team-rag-docs/*"
  }]
}
```

The account and role values are placeholders.

### Policy evaluation mental model

```mermaid
flowchart TD
  A[Request from principal] --> B[Identity policies]
  A --> C[Resource policies]
  A --> D[Other applicable controls]
  B --> E{Applicable explicit Deny?}
  C --> E
  D --> E
  E -->|Yes| F[Deny]
  E -->|No| G{Required Allow and constraints satisfied?}
  G -->|Yes| H[Allow]
  G -->|No| I[Implicit deny]
```

Exact evaluation depends on principal type and account boundary. SCPs and permissions boundaries constrain permissions; they do not independently grant access. An applicable explicit Deny overrides an Allow.

## C. AI Engineering use case

A central data account stores approved enterprise documents in S3. An AI application in a separate account must read them. The bucket owner can configure a bucket policy naming the external application's role. The caller also needs required identity permissions, and organisation policies, KMS key policy and other controls must permit the request.

For many same-account S3 cases, an identity-based Allow is sufficient; a bucket policy is not automatically required.

## D. Integration

- **Boto3:** AWS evaluates the policies when the signed API request arrives.
- **S3:** bucket policies govern bucket and object access.
- **SQS/SNS:** queue/topic policies can permit service or cross-account publishers and consumers.
- **Lambda:** resource-based permissions can allow another service/account to invoke a function.
- **OpenSearch/KMS:** resource and key policies may add further authorisation requirements.

## E. Interview questions and answers

### Question 1: What is the difference between identity-based and resource-based policies?

**Answer:** An identity-based policy is attached to an IAM identity and describes actions that identity may perform. A resource-based policy is attached to a resource and identifies principals that may access it. An S3 bucket policy is a common example.

### Question 2: Can both policy types apply to the same request?

**Answer:** Yes. AWS evaluates all applicable policy types and other permission controls. An Allow in one policy does not override an applicable explicit Deny elsewhere.

### Question 3: What happens when one policy allows an action and another explicitly denies it?

**Answer:** The explicit Deny takes precedence. The request is denied even if another applicable policy contains an Allow.

### Question 4: Why use a resource policy for cross-account S3 access?

**Answer:** The resource owner can name a principal from another account in the bucket policy. The caller still needs required identity permissions, and KMS, organisation and other applicable controls must also permit access.

### Question 5: An ECS task reads S3 in its own account but receives AccessDenied on a bucket in another account. What would you inspect?

**Answer:** Check the task role identity policy, bucket policy Principal and resource ARN, exact action (GetObject versus ListBucket), SCPs and permissions boundaries, and KMS key policy/grants if SSE-KMS is used. Confirm the actual caller role and object path.

## F. Quick revision

- Identity policy: what can this identity do?
- Resource policy: who can access this resource?
- Explicit Deny overrides Allow.
- Cross-account access needs caller-side and resource-side analysis.
- KMS key policies can independently block encrypted-object access.
- **Takeaway:** debug AccessDenied by tracing principal, action, resource and every applicable policy layer.

**Next:** [03 — AWS global infrastructure](03-global-infrastructure.md)

## References

- [IAM policies and permissions](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html)
- [Policy evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)
- [S3 bucket policies](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-policies.html)

## G. Additional policy layers used in production

Identity-based and resource-based policies are the starting point. Production AWS accounts commonly use several other policy mechanisms.

| Policy/control | Attached or applied to | What it does |
|---|---|---|
| Trust policy | IAM role | Who may assume the role |
| Permissions boundary | IAM user or role | Maximum permissions identity policies can grant |
| SCP | AWS Organization/account/OU | Maximum permissions available within governed accounts |
| Session policy | Role session | Further restricts a session's permissions |
| VPC endpoint policy | VPC endpoint | Controls which requests may pass through that endpoint |
| KMS key policy | KMS key | Controls principals and services allowed to use the key |

These mechanisms are not interchangeable. For example, an SCP does not grant S3 access; it can restrict the maximum permissions available to an account.

### Policy evaluation: a useful debugging model

For an ordinary same-account identity request, begin by identifying whether an applicable Allow exists in the identity policy or resource policy. Then check for an explicit Deny and applicable permission limits. For cross-account requests, the caller-side and resource-owner-side authorisation requirements both matter. Resource policy behaviour can vary by principal type, so consult the service-specific policy evaluation rules for complex cases.

### Cross-account S3 access example

Assume the RAG workload runs in Account A and documents live in Account B.

- The task role in Account A has an identity policy allowing the required S3 action on the Account B object ARN.
- The Account B bucket policy grants that exact Account A role access to the required prefix.
- If SSE-KMS is used with a customer-managed key, the KMS key policy and caller's KMS permissions allow the required operation.
- Any SCP, permissions boundary, endpoint policy or explicit Deny must not block the request.

## H. Common mistakes and troubleshooting

1. **Bucket ARN vs object ARN:** ListBucket uses the bucket ARN; GetObject uses object ARNs such as bucket-name/prefix/*.
2. **Wrong Principal:** a resource policy naming an IAM user does not automatically grant the intended ECS task role.
3. **KMS omitted:** S3 access can be allowed while KMS decryption is denied.
4. **Endpoint policy overlooked:** a request through a VPC endpoint can be blocked even when the identity policy looks correct.
5. **Over-broad wildcard:** Action:* or Resource:* makes reviews difficult and expands blast radius.

Useful tools include IAM Policy Simulator, IAM Access Analyzer, CloudTrail and the policy validation tools in the IAM console. Simulators are aids, not a replacement for testing the actual request path.

### Scenario: SNS to SQS for document ingestion

An ingestion service publishes an event to an SNS topic and SQS receives it. The producer role needs permission to publish to the topic. The SQS queue policy must allow the intended SNS topic to send messages. The consumer role separately needs permission to receive and delete messages. This is a good example of identity and resource policies working together.
