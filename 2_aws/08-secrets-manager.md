# 08 — AWS Secrets Manager: Secure Credential Management

![Secrets Manager lifecycle](assets/08-secrets-manager.svg)


**Level:** 1 — AWS Core Fundamentals

## A. Topic overview

AWS Secrets Manager securely stores, retrieves and rotates sensitive information such as database credentials, third-party API keys and application tokens.

AI applications connect to model providers, databases and external tools. Secrets Manager keeps those credentials out of source code, container images and Git repositories.

**Important:** Amazon Bedrock API calls normally authenticate with AWS credentials and IAM permissions. A third-party LLM provider key may instead be a secret stored in Secrets Manager.

## B. Important concepts

| Concept | Meaning |
|---|---|
| Secret | Sensitive key/value or text payload |
| KMS key | Encrypts secret values at rest |
| GetSecretValue | API operation to retrieve a secret |
| Rotation | Replacing credentials on a schedule or event |
| Version stage | Label associated with a secret version |
| AWSCURRENT | Current version |
| AWSPREVIOUS | Previous version |
| AWSPENDING | Candidate version during rotation |

Secrets Manager supports rotation workflows, commonly implemented with Lambda for supported database patterns. Rotation needs application coordination: clients must tolerate credential changes and connection pools may need to refresh.

### Retrieval path

```mermaid
sequenceDiagram
  participant App as FastAPI / ECS task
  participant IAM as Task IAM role
  participant SM as Secrets Manager
  participant KMS as AWS KMS
  App->>IAM: Obtain temporary role credentials
  App->>SM: GetSecretValue(secret ARN)
  SM->>KMS: Decrypt as required
  KMS-->>SM: Decryption result
  SM-->>App: Secret value
  App->>App: Use without logging secret
```

## C. AI Engineering use case

A LangChain service uses PostgreSQL and an external model provider. Store database credentials and the provider key as separate secrets. Give the ECS task role access only to those secret ARNs. Retrieve on startup or through a controlled refresh schedule, cache safely and never print secret values.

## D. Integration

- **Python/Boto3:** call `get_secret_value`.
- **FastAPI:** load secrets through a startup dependency or credential provider.
- **LangChain:** pass the retrieved external API key to the relevant integration.
- **ECS/Lambda:** task or execution roles authorise retrieval; distinguish deployment-time injection from runtime retrieval.
- **KMS:** encrypts secret values at rest.
- **CloudTrail:** audits Secrets Manager API activity.

```python
import json
import boto3

client = boto3.client("secretsmanager")
response = client.get_secret_value(SecretId="prod/rag/postgres")
secret = json.loads(response["SecretString"])

# Use values in a database client; never log or print them.
db_user = secret["username"]
db_password = secret["password"]
```

Use an IAM role in the running workload. Do not add access keys to code.

## E. Interview questions and answers

### Question 1: What is AWS Secrets Manager?

**Answer:** It is a managed service for securely storing, retrieving and rotating sensitive information such as database credentials and API keys. It centralises access control and reduces the need to put secrets in code or configuration files.

### Question 2: How are secrets protected at rest?

**Answer:** Secrets Manager encrypts secret values using AWS KMS. IAM controls who can retrieve secrets, and CloudTrail can record API activity. Key policies and grants also matter when a customer-managed KMS key is used.

### Question 3: What is secret rotation?

**Answer:** Rotation changes a credential periodically or in response to an event. Secrets Manager supports rotation workflows, often using Lambda. Applications must handle connection refresh and avoid assuming credentials never change.

### Question 4: How would you manage an external LLM provider key in a LangChain app on ECS?

**Answer:** Store the key in Secrets Manager, give the ECS task role permission to retrieve only that secret, and load it at runtime or through a controlled injection mechanism. Do not commit it to Git, bake it into an image or log it.

### Question 5: How does Secrets Manager differ from Systems Manager Parameter Store?

**Answer:** Both store configuration and secure values. Secrets Manager is purpose-built for secret lifecycle management and offers integrated rotation workflows. Parameter Store is useful for hierarchical configuration and SecureString parameters. Choose based on rotation, operations and cost.

## F. Quick revision

- Store secrets centrally; do not commit them.
- Workloads retrieve secrets using IAM roles.
- KMS encrypts secret values at rest.
- Rotation requires application and connection-pool readiness.
- Cache carefully; avoid retrieving on every request.
- **Takeaway:** Bedrock normally uses IAM; external provider keys belong in a secret store.

**Next:** [09 — AWS KMS](09-aws-kms.md)

## References

- [AWS Secrets Manager User Guide](https://docs.aws.amazon.com/secretsmanager/latest/userguide/intro.html)
- [Rotate secrets](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html)
- [Boto3 GetSecretValue](https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/secretsmanager/client/get_secret_value.html)

## G. Production secret lifecycle

### 1. Separate secrets by ownership and rotation boundary

A database password and an external provider API key should generally be separate secrets. They may have different owners, expiry schedules, application consumers and incident response actions.

### 2. Retrieval at deployment vs runtime

For ECS, secrets can be configured for injection into container environment variables when a task starts. Alternatively, application code can retrieve the secret at runtime. The task role and execution role requirements differ depending on the mechanism and configuration. Environment variables can be exposed through process inspection, crash reports or debugging, so restrict access and avoid logging them.

Runtime retrieval can offer more control over refresh behaviour. In either design, only the intended workload should access the secret.

### 3. Cache and refresh

Retrieving the secret on every request adds latency and service calls. Use a bounded cache and a refresh policy aligned with the rotation schedule. Handle a rotation event by creating new connections and retiring old connection pools safely. Never assume a process restart happens immediately after rotation.

### 4. Rotation lifecycle

A typical rotation workflow creates a pending credential, tests it against the target system, and promotes it to the current version only when validation succeeds. Monitor failed rotations and keep a recovery procedure. Do not build an application that permanently pins a secret version unless that is an intentional rollback design.

### 5. Cross-account access

A secret can be shared with an authorised principal in another account using a resource policy and an appropriate customer-managed KMS key configuration. The consuming role still needs the necessary permissions, and both the secret policy and KMS key policy must be reviewed.

## H. Secret handling mistakes and troubleshooting

- Never write secret values into application logs, traces, exception messages or support tickets.
- Do not commit .env files containing real credentials.
- Avoid broad GetSecretValue permissions on all secrets.
- Do not grant the query service secret rotation or deletion permissions.
- Do not rotate a database password without validating connection pool refresh.
- Monitor rotation Lambda errors and Secrets Manager API throttling/failures.
- Treat a presigned URL or temporary third-party credential as a secret too.

### Mini scenario: external provider key compromised

Disable or revoke the provider key at the provider, create a replacement, store it as a new secret version, validate the integration, promote the new version and monitor for unusual usage. Review logs and rotate any other credentials that may have been exposed in the same system.
