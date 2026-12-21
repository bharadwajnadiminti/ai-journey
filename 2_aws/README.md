# AWS for AI Engineering

Hands-on AWS, from zero to production AI systems. The goal is not a certificate. The goal is that when someone asks "how would you build and run this AI app on AWS?", I can explain where it runs, where the data lives, how it talks to AWS, how it survives failures, what it costs and how it's secured, and then actually build it.

## How every topic is written

Each topic folder has a `notes.md` with the same five parts:

| Part | What's in it |
|---|---|
| Warm-up quiz | 3 questions on earlier lessons, answers hidden |
| **Part 1: Topic explanation** | why it matters for AI engineering, the problem it solves, basics to industry level, architecture, terms, comparison tables, a real AI use case, how it connects to other services |
| **Part 2: Practical implementation** | prerequisites, console steps, AWS CLI, Python (boto3), project layout, security, common errors, cost |
| **Part 3: Interview preparation** | basic, intermediate, advanced, scenario and troubleshooting questions, each with answer, why, real-world example and follow-up |
| **Part 4: Hands-on assignment** | checklist, plus `exercises.md` (4 exercises + 1 bonus) and any `.py` files |
| **Part 5: Interview mode** | one interview question to answer in my own words, scored out of 10, before moving on |

A topic is done only when the exercises are reviewed and the Part 5 question has been answered and discussed.

## Topics

| # | Level | Topic | What gets built |
|---|---|---|---|
| [1](1_cloud_basics_setup) | 1. Fundamentals | Cloud computing fundamentals and AWS global infrastructure | A secure account, CLI login, a Python script that reads Regions and AZs |
| 2 | 2. Core infrastructure | AWS accounts, IAM, roles, policies and security | Hand-written policies, a role a program can assume, least privilege |
| 3 | 2. Core infrastructure | Amazon S3 (and how it differs from EBS/EFS) | A document store for RAG, uploads/downloads and presigned URLs from Python |
| 4 | 3. Networking and security | EC2, EBS and VPC: subnets, security groups, route tables | A small server in a VPC you designed, then torn down |
| 5 | 4. Compute and serverless | AWS Lambda, CloudWatch and CloudTrail | Python functions that run on demand, with logs and alarms |
| 6 | 4. Compute and serverless | API Gateway and Secrets Manager / Parameter Store | A public HTTPS API in front of Lambda, with no secrets in code |
| 7 | 5. Databases and storage | DynamoDB, RDS/Aurora and OpenSearch: choosing a database | Chat history in DynamoDB, a comparison you can defend in an interview |
| 8 | 5. Databases and storage | SQS, SNS and Step Functions | An async document-processing pipeline |
| 9 | 6. Containers and deployment | Docker, ECR, ECS (Fargate) and an EKS overview | A containerised FastAPI app running on Fargate |
| 10 | 7. Machine learning services | Amazon SageMaker AI: training, endpoints, fine-tuning and evaluation basics | A model behind a SageMaker endpoint (and when not to use one) |
| 11 | 8. Generative AI | Amazon Bedrock: models, Titan embeddings, Guardrails, cost | LLM and embedding calls from Python, with guardrails |
| 12 | 9. RAG and vector databases | RAG on AWS: vector stores, Bedrock Knowledge Bases | Capstone: serverless "ask your documents" API (S3 + Bedrock + Lambda + API Gateway) |
| 13 | 10 to 12. Agents, production, MLOps | Bedrock Agents and tool calling, production architecture, CI/CD, monitoring, cost optimisation | An agent with tools, a CI/CD pipeline, dashboards and budgets |
| 14 | 13 to 14. System design and mocks | AWS AI system design and full mock interviews | Whiteboard designs for common AI systems, scored mock interviews |

Python is paused while this track runs and resumes afterwards (see [`../1_python`](../1_python)).
