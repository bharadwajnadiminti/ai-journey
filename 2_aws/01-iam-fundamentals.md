# 01 — AWS IAM: Users, Roles, Policies and Permissions

![IAM: workload identity flow](assets/01-iam-fundamentals.svg)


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

## G. Production IAM design patterns

The safest approach is to assign permissions to the component that performs the operation, not to a generic “AI application” identity.

| Workload | Recommended identity pattern | Typical access |
|---|---|---|
| FastAPI query service on ECS | ECS task role | Read query-time configuration, invoke Bedrock, query vector store |
| S3 ingestion worker | Separate ECS/Lambda role | Read incoming objects, write derived records and vectors |
| EC2 application | Instance profile role | Access only required AWS APIs |
| Lambda function | Function execution role | Access the exact queues, tables, buckets or model APIs needed |
| CI/CD runner | Federated role assumption | Deploy infrastructure and application versions |

**ECS task role vs execution role:** application code obtains credentials from the task role. ECS uses the task execution role for platform activities such as pulling an image from ECR and sending container logs. Giving the application secret-reading permissions on the execution role is a common design mistake.

### Useful policy conditions

Conditions can make permissions more precise. Examples include restricting requests to a particular AWS Region, requiring secure transport, constraining a service principal's source account/resource, or limiting use through an approved VPC endpoint. Use a condition only when it matches the actual service request context; an incorrect condition can break legitimate calls.

### A practical least-privilege workflow

1. Start with the minimum actions the application needs.
2. Scope resources to exact ARNs and prefixes wherever the service supports it.
3. Deploy to a non-production environment and exercise expected workflows.
4. Review denied calls and CloudTrail events.
5. Use IAM Access Analyzer policy generation or policy validation to identify opportunities and errors.
6. Remove unused permissions and review changes periodically.

## H. Common mistakes and troubleshooting

| Problem | What usually went wrong | How to investigate |
|---|---|---|
| Works on laptop, fails in ECS | The local profile has permissions absent from the task role | Call STS GetCallerIdentity in both environments |
| Lambda cannot start or log | Its role trust or basic execution permissions are wrong | Check trust policy and CloudWatch log permissions |
| Bedrock call denied | Model identifier, Region or invocation path requires different permissions | Check exact API, model/inference profile and caller ARN |
| S3 object read denied | Object ARN, bucket policy or KMS permissions are incomplete | Separate S3 authorisation from KMS decryption |
| Role assumption denied | Caller is not trusted or trust condition does not match | Inspect Principal, sts:AssumeRole and conditions |

**Security reminder:** never attach AdministratorAccess to an application role to “make the error go away”. Find the missing action and resource, then grant only what is required.

### Mini scenario: isolate ingestion permissions

The document ingestion job needs s3:GetObject on incoming files and permission to write vectors. The query API needs Bedrock invocation and vector search, but not permission to delete or re-index all source documents. Separate roles ensure a compromise of the query API cannot automatically modify the knowledge corpus.
