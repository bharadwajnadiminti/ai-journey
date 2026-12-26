# AWS for AI Engineering

AWS from fundamentals to production AI systems, written for everyone who wants to work as an AI Engineer, GenAI Engineer or LLM Engineer. You don't need any previous knowledge of AWS, only basic Python (Topics 1 to 3 of the [Python track](../1_python/README.md)). The focus is building, securing, scaling and running real AI applications (RAG, agents, model serving) on AWS, and explaining those designs in interviews.

**Progress: 42 of 42 topics written.**

## How every topic is organised

| Part | Contents |
|---|---|
| A. Topic overview | What it is, why it matters for AI engineering, the problem it solves, where it's used, advantages, limitations, when to choose it |
| B. Important concepts | Each idea explained one at a time in plain English: how it works, why it matters, settings, limits, security, cost |
| C. Visual learning | Diagrams with explanations and links to the official AWS pages that show AWS's own diagrams |
| D. AI engineering use case | A realistic business problem, the services involved, request flow, design reasoning, failure handling |
| E. Integration | Python, boto3, FastAPI, LangChain, LangGraph, Bedrock, Docker and AWS compute |
| F. Practical implementation | Console steps, CLI commands, boto3 code, IAM permissions, networking, errors, debugging, cost, cleanup |
| G. Interview preparation | Questions with answers, reasoning, real-world examples and follow-up questions with answers |
| H. Production notes | Design recommendations, vulnerabilities, scaling, common mistakes, troubleshooting tables |
| I. Quick revision | The ideas you should be able to explain in your own words, the main takeaway, next topic |

**About diagrams:** diagrams are written in Mermaid, which GitHub renders directly, so they never break. Every topic also links to the official AWS documentation pages that contain AWS's own architecture diagrams. All external links were checked against the official AWS documentation.

**Cost note:** practicals mark which steps create billable resources and end with cleanup instructions.

**Commands:** the examples are written for PowerShell on Windows. On macOS and Linux, use a backslash `\` instead of the backtick at the end of a line, and set a variable with `B="my-bucket"` instead of `$B = "my-bucket"`. The AWS commands themselves are the same.

## Topics

### Level 1: AWS Core Fundamentals

| # | Topic | Status |
|---|---|---|
| 1 | [IAM: Users, Roles, Policies and Permissions](level_1_aws_core_fundamentals/01-iam-fundamentals.md) | Written |
| 2 | [Identity-Based vs Resource-Based Policies](level_1_aws_core_fundamentals/02-iam-policy-types.md) | Written |
| 3 | [AWS Global Infrastructure: Regions, Availability Zones and Edge Locations](level_1_aws_core_fundamentals/03-global-infrastructure.md) | Written |
| 4 | [Amazon S3](level_1_aws_core_fundamentals/04-amazon-s3.md) | Written |
| 5 | [Amazon EC2](level_1_aws_core_fundamentals/05-amazon-ec2.md) | Written |
| 6 | [Amazon VPC](level_1_aws_core_fundamentals/06-amazon-vpc.md) | Written |
| 7 | [AWS Security Groups](level_1_aws_core_fundamentals/07-security-groups.md) | Written |
| 8 | [AWS Secrets Manager](level_1_aws_core_fundamentals/08-secrets-manager.md) | Written |
| 9 | [AWS KMS](level_1_aws_core_fundamentals/09-aws-kms.md) | Written |

### Level 2: AWS Generative AI Services

| # | Topic | Status |
|---|---|---|
| 10 | [Amazon Bedrock Architecture and Foundation Models](level_2_aws_generative_ai_services/10-bedrock-architecture.md) | Written |
| 11 | [Bedrock Model Access and APIs: Converse API and InvokeModel API](level_2_aws_generative_ai_services/11-bedrock-apis.md) | Written |
| 12 | [Amazon Titan Embeddings](level_2_aws_generative_ai_services/12-bedrock-embeddings.md) | Written |
| 13 | [Bedrock Knowledge Bases](level_2_aws_generative_ai_services/13-bedrock-knowledge-bases.md) | Written |
| 14 | [Bedrock Agents](level_2_aws_generative_ai_services/14-bedrock-agents.md) | Written |
| 15 | [Bedrock Guardrails](level_2_aws_generative_ai_services/15-bedrock-guardrails.md) | Written |
| 16 | [Model Evaluation and Fine-tuning](level_2_aws_generative_ai_services/16-model-evaluation-finetuning.md) | Written |

### Level 3: Vector Databases and RAG on AWS

| # | Topic | Status |
|---|---|---|
| 17 | [Amazon OpenSearch and Vector Engine](level_3_vector_databases_and_rag/17-opensearch-vector-engine.md) | Written |
| 18 | [Aurora PostgreSQL and pgvector](level_3_vector_databases_and_rag/18-aurora-pgvector.md) | Written |
| 19 | [Embeddings, Semantic Search, Hybrid Search and Reranking](level_3_vector_databases_and_rag/19-retrieval-techniques.md) | Written |
| 20 | [Production RAG Architecture](level_3_vector_databases_and_rag/20-production-rag.md) | Written |

### Level 4: AI Application Development

| # | Topic | Status |
|---|---|---|
| 21 | [AWS Lambda](level_4_ai_application_development/21-lambda.md) | Written |
| 22 | [Amazon API Gateway](level_4_ai_application_development/22-api-gateway.md) | Written |
| 23 | [Amazon DynamoDB](level_4_ai_application_development/23-dynamodb.md) | Written |
| 24 | [Amazon SQS, SNS and EventBridge](level_4_ai_application_development/24-messaging-events.md) | Written |
| 25 | [AWS Step Functions and AWS AppConfig](level_4_ai_application_development/25-step-functions-appconfig.md) | Written |

### Level 5: Containerisation and Deployment

| # | Topic | Status |
|---|---|---|
| 26 | [Docker and Amazon ECR](level_5_containerisation_and_deployment/26-docker-ecr.md) | Written |
| 27 | [Amazon ECS and AWS Fargate](level_5_containerisation_and_deployment/27-ecs-fargate.md) | Written |
| 28 | [Amazon EKS](level_5_containerisation_and_deployment/28-eks.md) | Written |
| 29 | [Application Load Balancer and Auto Scaling](level_5_containerisation_and_deployment/29-load-balancing-scaling.md) | Written |

### Level 6: AWS Machine Learning Services

| # | Topic | Status |
|---|---|---|
| 30 | [Amazon SageMaker AI and SageMaker Studio](level_6_aws_machine_learning_services/30-sagemaker-overview.md) | Written |
| 31 | [Training Jobs, Processing Jobs, Model Deployment and Inference](level_6_aws_machine_learning_services/31-sagemaker-workloads.md) | Written |
| 32 | [Model Monitoring and SageMaker Pipelines](level_6_aws_machine_learning_services/32-sagemaker-operations.md) | Written |

### Level 7: Monitoring and Security

| # | Topic | Status |
|---|---|---|
| 33 | [Amazon CloudWatch, AWS CloudTrail and AWS X-Ray](level_7_monitoring_and_security/33-observability-aws.md) | Written |
| 34 | [IAM Security Best Practices, KMS Encryption and AWS WAF](level_7_monitoring_and_security/34-security-hardening.md) | Written |
| 35 | [LLM Observability, Logging and Monitoring](level_7_monitoring_and_security/35-llm-observability.md) | Written |
| 36 | [Cost Optimisation, Fault Tolerance and Resilience](level_7_monitoring_and_security/36-cost-resilience.md) | Written |

### Level 8: Production AI Architecture

| # | Topic | Status |
|---|---|---|
| 37 | [Enterprise RAG Architecture](level_8_production_ai_architecture/37-enterprise-rag-architecture.md) | Written |
| 38 | [Scalable LLM Applications and AI Agent Deployment](level_8_production_ai_architecture/38-scalable-llm-agents.md) | Written |
| 39 | [Multi-Tenant AI Applications and Asynchronous Processing](level_8_production_ai_architecture/39-multitenancy-async.md) | Written |
| 40 | [Authentication, Authorisation and CI/CD for AI Applications](level_8_production_ai_architecture/40-auth-cicd.md) | Written |
| 41 | [Infrastructure as Code, High Availability and Disaster Recovery](level_8_production_ai_architecture/41-iac-ha-dr.md) | Written |
| 42 | [Enterprise AI System Design Capstone](level_8_production_ai_architecture/42-enterprise-ai-capstone.md) | Written |

## Folder structure

One folder per level, with the topic files directly inside it:

```
2_aws/
├── README.md
├── level_1_aws_core_fundamentals/
│   ├── 01-iam-fundamentals.md
│   ├── 02-iam-policy-types.md
│   ├── 03-global-infrastructure.md
│   ├── 04-amazon-s3.md
│   ├── 05-amazon-ec2.md
│   ├── 06-amazon-vpc.md
│   ├── 07-security-groups.md
│   ├── 08-secrets-manager.md
│   ├── 09-aws-kms.md
├── level_2_aws_generative_ai_services/
│   ├── 10-bedrock-architecture.md
│   ├── 11-bedrock-apis.md
│   ├── 12-bedrock-embeddings.md
│   ├── 13-bedrock-knowledge-bases.md
│   ├── 14-bedrock-agents.md
│   ├── 15-bedrock-guardrails.md
│   ├── 16-model-evaluation-finetuning.md
├── level_3_vector_databases_and_rag/
│   ├── 17-opensearch-vector-engine.md
│   ├── 18-aurora-pgvector.md
│   ├── 19-retrieval-techniques.md
│   ├── 20-production-rag.md
├── level_4_ai_application_development/
│   ├── 21-lambda.md
│   ├── 22-api-gateway.md
│   ├── 23-dynamodb.md
│   ├── 24-messaging-events.md
│   ├── 25-step-functions-appconfig.md
├── level_5_containerisation_and_deployment/
│   ├── 26-docker-ecr.md
│   ├── 27-ecs-fargate.md
│   ├── 28-eks.md
│   ├── 29-load-balancing-scaling.md
├── level_6_aws_machine_learning_services/
│   ├── 30-sagemaker-overview.md
│   ├── 31-sagemaker-workloads.md
│   ├── 32-sagemaker-operations.md
├── level_7_monitoring_and_security/
│   ├── 33-observability-aws.md
│   ├── 34-security-hardening.md
│   ├── 35-llm-observability.md
│   ├── 36-cost-resilience.md
├── level_8_production_ai_architecture/
│   ├── 37-enterprise-rag-architecture.md
│   ├── 38-scalable-llm-agents.md
│   ├── 39-multitenancy-async.md
│   ├── 40-auth-cicd.md
│   ├── 41-iac-ha-dr.md
│   ├── 42-enterprise-ai-capstone.md
```

The Python track is in [`../1_python`](../1_python).
