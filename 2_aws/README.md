# AWS for AI Engineering

A production-focused AWS learning path for AI Engineer, Generative AI Engineer, LLM Engineer and AWS AI Engineer roles (3–5 years' experience).

**Teaching style:** concise explanations first, one topic at a time. Every interview question is followed immediately by its answer. Ask for deeper explanation or implementation when needed.

## Published notes — Level 1: AWS Core Fundamentals

Each of the nine published lessons now includes an embedded, locally stored SVG teaching diagram. The notes also include additional production design guidance and troubleshooting sections.

The first nine topics are documented and linked below. The order follows the lessons already covered in this learning journey.

| # | Topic | Notes | Diagram |
|---:|---|---|---|
| 01 | IAM: users, roles, policies and permissions | [01-iam-fundamentals.md](01-iam-fundamentals.md) | [Diagram](assets/01-iam-fundamentals.svg) |
| 02 | Identity-based vs resource-based policies | [02-iam-policy-types.md](02-iam-policy-types.md) | [Diagram](assets/02-iam-policy-types.svg) |
| 03 | Regions, Availability Zones and edge locations | [03-global-infrastructure.md](03-global-infrastructure.md) | [Diagram](assets/03-global-infrastructure.svg) |
| 04 | Amazon S3 | [04-amazon-s3.md](04-amazon-s3.md) | [Diagram](assets/04-amazon-s3.svg) |
| 05 | Amazon EC2 | [05-amazon-ec2.md](05-amazon-ec2.md) | [Diagram](assets/05-amazon-ec2.svg) |
| 06 | Amazon VPC | [06-amazon-vpc.md](06-amazon-vpc.md) | [Diagram](assets/06-amazon-vpc.svg) |
| 07 | Security Groups | [07-security-groups.md](07-security-groups.md) | [Diagram](assets/07-security-groups.svg) |
| 08 | AWS Secrets Manager | [08-secrets-manager.md](08-secrets-manager.md) | [Diagram](assets/08-secrets-manager.svg) |
| 09 | AWS KMS | [09-aws-kms.md](09-aws-kms.md) | [Diagram](assets/09-aws-kms.svg) |

## Upcoming learning sequence

These are the next subjects in the roadmap. A topic link will appear here once its notes are published.

### Level 2 — AWS Generative AI Services
10. Amazon Bedrock architecture and foundation models  
11. Model access and Bedrock APIs: Converse and InvokeModel  
12. Amazon Titan Embeddings  
13. Bedrock Knowledge Bases  
14. Bedrock Agents  
15. Bedrock Guardrails  
16. Model evaluation and fine-tuning  

### Level 3 — Vector Databases and RAG on AWS
17. Amazon OpenSearch and Vector Engine  
18. Aurora PostgreSQL and pgvector  
19. Embeddings, semantic search, hybrid search and reranking  
20. Production RAG architecture  

### Level 4 — AI Application Development
21. AWS Lambda  
22. Amazon API Gateway  
23. Amazon DynamoDB  
24. Amazon SQS, SNS and EventBridge  
25. Step Functions and AWS AppConfig  

### Level 5 — Containerisation and Deployment
26. Docker and Amazon ECR  
27. Amazon ECS and AWS Fargate  
28. Amazon EKS  
29. Application Load Balancer and Auto Scaling  

### Level 6 — AWS Machine Learning Services
30. Amazon SageMaker AI and SageMaker Studio  
31. Training jobs, processing jobs, model deployment and inference  
32. Model monitoring and SageMaker Pipelines  

### Level 7 — Monitoring and Security
33. CloudWatch, CloudTrail and X-Ray  
34. IAM/KMS security practices and AWS WAF  
35. LLM observability, logging and tracing  
36. Cost optimisation, fault tolerance and resilience  

### Level 8 — Production AI Architecture
37. Enterprise RAG architecture  
38. Scalable LLM applications and AI agent deployment  
39. Multi-tenant AI applications and asynchronous processing  
40. Authentication, authorisation and CI/CD  
41. Infrastructure as Code, high availability and disaster recovery  
42. Enterprise AI system design capstone  

## Standard structure for every topic

A. **Topic overview** — what it is, why it matters and what problem it solves.  
B. **Important concepts** — essential terminology and components.  
C. **AI Engineering use case** — a realistic example and architecture diagram.  
D. **Integration** — Python/Boto3, FastAPI, LangChain/LangGraph and related AWS services.  
E. **Interview questions and answers** — 3–5 relevant questions; every answer immediately follows its question.  
F. **Quick revision** — key points, terminology, real-world takeaway and exact next topic.

Each published topic includes a locally stored SVG diagram under assets/, embedded directly in its Markdown page. The SVG files are scalable and remain version-controlled in this repository. Examples are illustrative; confirm current regional availability, API versions, quotas and pricing before deploying.

## Production safety checklist

- Use IAM roles and temporary credentials; never commit access keys or tokens.
- Apply least privilege and inspect identity, resource and KMS key policies.
- Keep application and data tiers private where practical.
- Encrypt sensitive data at rest and in transit.
- Add audit logs, metrics, traces, alarms and budget alerts.
- Clean up billable resources after experiments.
- Test restore, failover and disaster recovery.

## Official references

- [AWS Documentation](https://docs.aws.amazon.com/)
- [AWS Architecture Center](https://aws.amazon.com/architecture/)
- [AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/)
- [Amazon Bedrock documentation](https://docs.aws.amazon.com/bedrock/)
