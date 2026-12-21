# Topic 1: IAM – Users, Roles, Policies and Permissions

> Level 1 — AWS Core Fundamentals · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

AWS Identity and Access Management (IAM) controls **who can access AWS** and **what that identity is allowed to do**. Every call to an AWS service is authorised in the context of a principal, an action, a resource and the policies that apply to the request.

For an AI Engineer, IAM is not an optional administration topic. A RAG application may access S3 documents, invoke Amazon Bedrock, query OpenSearch, read secrets and write logs. Each component needs its own identity and only the permissions required for its job.

**Core principle: never put long-lived AWS access keys inside application code. Prefer IAM roles and temporary credentials.**

## 2. Visual reference: how IAM authorises a request

![AWS IAM authentication and authorization architecture](https://docs.aws.amazon.com/images/IAM/latest/UserGuide/images/intro-diagram_800.png)

*Source: [AWS IAM — How IAM works](https://docs.aws.amazon.com/IAM/latest/UserGuide/intro-structure.html). The diagram shows a principal authenticating, making a request, and having that request evaluated against applicable policies before accessing a resource.*

A simplified request flow:

```mermaid
flowchart LR
    A[Human or workload] --> B[Authenticate]
    B --> C[Principal and request]
    C --> D[Policy evaluation]
    D -->|Allowed| E[AWS resource or API]
    D -->|Denied| F[AccessDenied]
```

A request typically identifies:
- **Principal:** the user, role session, federated identity or AWS service making the request.
- **Action:** the API operation, such as `s3:GetObject` or `bedrock:InvokeModel`.
- **Resource:** the target ARN, such as a bucket object, secret or model resource.
- **Context:** information such as Region, source VPC endpoint, tags, time or principal attributes.

Authentication proves which principal is making the request. Authorisation decides whether that principal can perform the requested action.

## 3. IAM building blocks

| Component | Meaning | AI Engineering example |
|---|---|---|
| AWS account root user | Original account identity with unrestricted account-level access | Secure it with MFA; do not use for daily development |
| IAM user | Persistent identity with credentials | Legacy automation or a specific user case; avoid for new workloads |
| IAM group | Collection of IAM users for shared permissions | Group human developers by job function |
| IAM role | Assumable identity with temporary credentials | ECS task, Lambda function, EC2 instance or CI pipeline |
| Permissions policy | Defines allowed/denied actions and resources | Allow a query service to invoke a specific model |
| Trust policy | Defines who can assume a role | Allow ECS tasks to assume their task role |
| AWS STS | Issues temporary security credentials | Supplies short-lived role credentials to an application |
| Instance profile | Container through which an EC2 instance receives a role | EC2-hosted ingestion worker |
| Federation | Trusts an external identity provider | Engineers sign in through a corporate identity provider |

### IAM user vs IAM role

| IAM user | IAM role |
|---|---|
| Persistent identity | Assumable identity |
| Can have long-term credentials | Provides temporary credentials when assumed |
| Often associated with a human or legacy integration | Designed for delegated access by users, services or workloads |
| Access keys need lifecycle management | Temporary credentials are refreshed by the AWS credential provider |

For workforce access, consider IAM Identity Center and federation. For AWS workloads, use service roles.

### Trust policy vs permissions policy

A role has two separate security questions:

1. **Trust policy:** Who is allowed to assume this role?
2. **Permissions policy:** After assuming it, what can the role session do?

Example trust policy for an ECS task role:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": { "Service": "ecs-tasks.amazonaws.com" },
    "Action": "sts:AssumeRole"
  }]
}
```

This trust policy allows the ECS Tasks service to assume the role. It does not grant S3, Bedrock or OpenSearch access. Those permissions belong in the role's permissions policies.

## 4. How IAM evaluates permissions

A simplified mental model:

1. AWS identifies the principal and the requested action/resource.
2. AWS gathers the policies and controls applicable to the request.
3. An applicable explicit **Deny** overrides an Allow.
4. Otherwise, an applicable Allow is required.
5. Permission boundaries, SCPs, session policies, resource policies and endpoint policies may further constrain the result. Cross-account access has additional requirements.

Do not assume that attaching an Allow policy guarantees access. A bucket policy, KMS key policy, VPC endpoint policy, permissions boundary or organisation SCP may still block the request.

### Common IAM policy elements

| Element | Purpose |
|---|---|
| `Effect` | Allow or Deny |
| `Action` | API operations |
| `Resource` | ARN(s) affected |
| `Principal` | Identity named by a resource policy |
| `Condition` | Context-dependent restriction |
| `Sid` | Optional statement identifier |

Example: a narrowly scoped policy for reading objects from one S3 prefix:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": ["s3:GetObject"],
    "Resource": "arn:aws:s3:::company-rag/raw/approved/*"
  }]
}
```

This example permits object reads from the specified prefix. It does not grant bucket listing; `s3:ListBucket` is a separate action on the bucket ARN.

## 5. AI Engineering use case: secure a production RAG application

Assume an application has three workloads:

```mermaid
flowchart TB
    U[User] --> API[FastAPI query service on ECS]
    API -->|Task role: InvokeModel| BR[Amazon Bedrock]
    API -->|Task role: Search| OS[OpenSearch]
    API -->|Task role: Read config| SM[Secrets Manager if needed]
    S3[S3 document bucket] --> Q[SQS ingestion queue]
    Q --> W[Document ingestion worker]
    W -->|Worker role: GetObject| S3
    W -->|Worker role: write index| OS
```

Use separate identities:

| Workload | Role permissions |
|---|---|
| ECS query API | Invoke approved Bedrock model; query the required vector index; read only required configuration |
| Ingestion worker | Read approved S3 prefixes; write/update vector records; publish processing status |
| Lambda event handler | Read the triggering event and enqueue a job |
| CI/CD pipeline | Deploy approved infrastructure and application versions; no routine production data access |

Why separate roles? If the query API is compromised, its role should not automatically be able to delete source documents or rewrite the entire knowledge base.

### ECS task role vs ECS task execution role

This distinction is frequently tested in interviews:

- **Task role:** credentials exposed to application code inside the container. Use it for Bedrock, S3, DynamoDB or other AWS API calls made by the application.
- **Task execution role:** used by ECS/Fargate platform operations, such as pulling a private ECR image and sending container logs to CloudWatch.

Do not put application data permissions on the execution role just because it is easier.

## 6. Integration with Python and Boto3

Boto3 uses a credential provider chain. In AWS, the preferred pattern is to let the runtime supply temporary credentials through the attached role.

```python
import boto3

# On ECS, EC2 or Lambda, Boto3 obtains role credentials
# from the AWS-provided credential environment.
sts = boto3.client("sts")
identity = sts.get_caller_identity()

print("Account:", identity["Account"])
print("Caller ARN:", identity["Arn"])
```

Use the identity check during debugging to confirm which role the application is actually using.

For Bedrock Runtime:

```python
import boto3

bedrock = boto3.client(
    "bedrock-runtime",
    region_name="ap-south-1"
)

# The attached IAM role supplies credentials.
# Add the model-specific Converse/InvokeModel request here.
```

The role must have the required Bedrock action for the selected model/API and the correct Region/model access configuration.

## 7. Practical implementation checklist

1. Secure the root user with MFA and avoid using it for daily tasks.
2. Use IAM Identity Center/federation for workforce access where possible.
3. Create a role for each application workload.
4. Configure the trust policy for the correct service principal or trusted identity.
5. Attach a least-privilege permissions policy.
6. Use exact resource ARNs and conditions where supported.
7. Confirm the runtime identity using `aws sts get-caller-identity`.
8. Test the intended operation and confirm that unrelated operations are denied.
9. Review activity with CloudTrail and permissions with IAM Access Analyzer.

Useful CLI commands:

```bash
aws sts get-caller-identity
aws iam get-role --role-name rag-query-task-role
aws iam list-attached-role-policies --role-name rag-query-task-role
```

These are read-only inspection commands. They do not create billable compute resources.

## 8. Security best practices

- Apply least privilege: grant only required actions on required resources.
- Prefer roles and temporary credentials over long-lived access keys.
- Enable MFA for privileged human access.
- Separate development, ingestion, query and deployment roles.
- Do not use the root user for routine work.
- Review role trust policies to prevent unintended role assumption.
- Avoid broad `*` actions/resources unless there is a justified service requirement.
- Treat KMS permissions separately from S3 permissions.
- Use CloudTrail and IAM Access Analyzer for audit and policy review.
- Test both allowed and denied operations.

## 9. Troubleshooting common IAM failures

| Symptom | Likely cause | What to check |
|---|---|---|
| Works locally, fails in ECS | Local profile has permissions not present in task role | STS caller identity and task role |
| `AccessDenied` on Bedrock | Wrong action, model, Region or role permission | Exact API action and model/inference profile |
| S3 read denied | Object ARN, bucket policy or KMS permission missing | Separate S3 authorisation from KMS decrypt |
| ECS cannot pull image | Execution role or ECR repository permission issue | Task execution role and ECR policy |
| Role cannot be assumed | Trust policy or service principal is incorrect | Trust policy and `sts:AssumeRole` path |
| Policy appears correct but request denied | Explicit Deny or permission ceiling | SCP, boundary, session policy and endpoint policy |

Useful tools: IAM Policy Simulator, IAM Access Analyzer, CloudTrail and the AWS Service Authorization Reference.

## 10. Interview questions and answers

**Question 1: What is the difference between an IAM user and an IAM role?**

**Answer:** An IAM user is a persistent identity that can have long-term credentials. An IAM role is an assumable identity that provides temporary credentials through STS. For AWS workloads such as ECS, Lambda and EC2, roles are preferred because they avoid embedding long-lived credentials in applications.

**Question 2: What is the difference between a trust policy and a permissions policy?**

**Answer:** A trust policy defines which principals can assume a role. A permissions policy defines which AWS actions and resources the assumed role can access. Both are required for a useful role: the workload must be allowed to assume it, and the resulting role session must have the necessary permissions.

**Question 3: How would you give an ECS-hosted RAG application access to Amazon Bedrock and S3 securely?**

**Answer:** Attach a dedicated ECS task role to the application task. Grant only the required Bedrock invocation action for the approved model and the required S3 actions on specific bucket prefixes. Let the ECS credential provider supply temporary credentials. Keep the task execution role limited to platform operations such as image pulls and log delivery.

**Question 4: An application receives AccessDenied even though its IAM policy contains Allow. How do you debug it?**

**Answer:** First call STS GetCallerIdentity to confirm the runtime principal. Then inspect the exact action and resource ARN, explicit Deny statements, trust policy, resource policy, permissions boundary, SCP, session policy, VPC endpoint policy and KMS key policy. Use CloudTrail and the IAM Policy Simulator as supporting tools, then test the actual workload path.

**Question 5: Why should different AI application components use different IAM roles?**

**Answer:** It follows least privilege and limits blast radius. The query API, ingestion worker and deployment pipeline have different responsibilities. Separate roles prevent a compromise of one component from automatically granting permissions belonging to another component.

## 11. Quick revision

- IAM answers **who is making the request** and **what they are allowed to do**.
- A trust policy controls role assumption; a permissions policy controls role actions.
- Prefer temporary role credentials over embedded access keys.
- ECS task role is for application code; task execution role is for ECS platform operations.
- Explicit Deny overrides Allow.
- Encryption permissions and resource policies must be checked independently.
- **AI Engineering takeaway:** use a distinct least-privilege role for every workload boundary.

**Next topic: Topic 2 — Identity-Based vs Resource-Based Policies.**

## 12. Official references

- [AWS IAM — What is IAM?](https://docs.aws.amazon.com/IAM/latest/UserGuide/introduction.html)
- [AWS IAM — How IAM works](https://docs.aws.amazon.com/IAM/latest/UserGuide/intro-structure.html)
- [AWS IAM — IAM roles](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles.html)
- [AWS IAM — Policy types](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html)
- [AWS IAM — Security best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)
