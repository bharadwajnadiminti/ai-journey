# 01 — AWS IAM: Users, Roles, Policies and Permissions

**Level:** 1 — AWS Core Fundamentals

## A. Topic overview

AWS Identity and Access Management (IAM) controls **who can access AWS and what actions they can perform**. It is the authorisation foundation for production AI workloads.

AI services such as S3, Bedrock, Lambda, SageMaker, OpenSearch and Secrets Manager all rely on permissions. IAM ensures each component receives only the access it needs.

## B. Important concepts

| Concept | Meaning | AI engineering example |
|---|---|---|
| IAM User | Long-lived identity where specifically required | Individual developer identity |
| IAM Group | Collection of users with common permissions | Developer read-only group |
| IAM Role | Assumable identity providing temporary credentials | Lambda execution role |
| Permission policy | JSON rules describing allowed or denied actions | Allow model invocation |
| Trust policy | Defines who may assume a role | Trust the Lambda service |
| Principal | User, role, service or account making a request | ECS task role |
| Least privilege | Grant only access required | Read one S3 prefix only |

For workforce identities, prefer IAM Identity Center or federation where appropriate. For workloads, prefer roles and temporary credentials over long-lived access keys.

A policy statement commonly contains `Effect`, `Action`, `Resource` and optional `Condition`. `Principal` is used in resource-based policies and role trust policies, not ordinary identity policies.

### Example: narrow S3 read permission

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Sid": "ReadApprovedRagDocuments",
    "Effect": "Allow",
    "Action": ["s3:GetObject"],
    "Resource": "arn:aws:s3:::company-rag-documents/approved/*"
  }]
}
```

This allows object reads under the stated prefix. It does not grant listing, writing or access to other prefixes.

### How a workload obtains credentials

```mermaid
flowchart TD
  A[Lambda / ECS / EC2] --> B[Attached IAM role]
  B --> C[AWS credential provider]
  C --> D[Temporary credentials]
  D --> E[Signed AWS API request]
  E --> F[Policy evaluation]
  F --> G[Allow or deny]
```

## C. AI Engineering use case

A RAG backend runs on ECS. It needs to read approved S3 documents, invoke a Bedrock model and retrieve a database secret. Give the task a dedicated role with narrowly scoped permissions for those operations.

Do not put access keys in Python source, Docker images, committed environment files or notebooks. An ECS **task role** provides permissions to application code; the **task execution role** is used by ECS for tasks such as pulling images and publishing logs.

## D. Integration

- **Python/Boto3:** the standard credential provider chain discovers role credentials on supported AWS compute.
- **LangChain/LangGraph:** AWS integrations use the same credential chain.
- **FastAPI:** deployed code uses its workload role; local development can use a configured profile.
- **Bedrock:** IAM authorises model API calls; model access and regional support are separate considerations.
- **S3/OpenSearch:** API permissions may be combined with resource and network policies.

```python
import boto3

# On AWS use the attached workload role; locally use a configured profile.
session = boto3.Session()
identity = session.client("sts").get_caller_identity()
print(identity["Arn"])
```

## E. Interview questions and answers

### Question 1: What is IAM and why is it important for AI applications?

**Answer:** IAM controls access to AWS resources and API operations. It ensures a RAG service, agent or ML pipeline can access only required S3 objects, Bedrock operations, databases and secrets.

### Question 2: What is the difference between an IAM User and an IAM Role?

**Answer:** A user is an IAM identity that can have long-lived credentials, whereas a role is assumed by an authorised principal and provides temporary credentials. Workloads should generally use roles because they avoid permanent access keys.

### Question 3: What is the difference between a permission policy and a trust policy?

**Answer:** A permission policy defines what actions a role can perform. A trust policy defines which principals may assume that role. A Lambda role trusts the Lambda service and separately receives permissions such as invoking a model or reading an S3 object.

### Question 4: How would you let Lambda invoke a Bedrock model securely?

**Answer:** Attach an execution role to Lambda. Its trust policy permits Lambda to assume it. Its permission policy grants the required Bedrock runtime action on the appropriate model resource, with any additional inference-profile or foundation-model permissions needed by that invocation path. Avoid broad wildcards unless justified.

### Question 5: Explain least privilege in a RAG system.

**Answer:** Give each component only the actions and resources it needs. An ingestion worker may write to an ingestion prefix, while the query service may read approved sources and query the configured vector store. Separate roles reduce blast radius and improve auditability.

## F. Quick revision

- IAM is central to AWS API authorisation.
- Prefer workload roles and temporary credentials over static keys.
- Trust policy = who can assume; permission policy = what the role can do.
- Scope actions and resources tightly; an applicable explicit Deny overrides an Allow.
- **Takeaway:** give each AI application component its own least-privilege role.

**Next:** [02 — Identity-based vs resource-based policies](02-iam-policy-types.md)

## References

- [IAM User Guide](https://docs.aws.amazon.com/IAM/latest/UserGuide/introduction.html)
- [IAM best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)
- [Boto3 credentials](https://boto3.amazonaws.com/v1/documentation/api/latest/guide/credentials.html)
