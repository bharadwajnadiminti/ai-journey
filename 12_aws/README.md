# AWS for AI engineering

**Subject 12 of 17** · [All subjects](../README.md)

Now there are real applications to deploy.

The focus is building, securing, scaling and running real AI applications (RAG, agents, model serving) on AWS, and being able to explain those designs.

**Start here:** [0: Set up your AWS account](topic_01_foundations_and_iam/00_set_up_aws.md) shows how to create an account, protect it, and log in from your terminal and from Python. All other AWS notes expect that you've done this once.

The numbered sub-topics all have the same nine parts:

| Part | Contents |
|---|---|
| A. Topic overview | What it is, the problem it solves, where it's used, when to choose it |
| B. Important concepts | Each idea on its own, in plain English: how it works, settings, limits, security, cost |
| C. Visual learning | Diagrams with explanations |
| D. AI engineering use case | A realistic problem, the services involved, the way of a request, what happens in a failure |
| E. Integration | Python, boto3, FastAPI, LangChain, LangGraph, Bedrock, Docker |
| F. Practical implementation | Console steps, CLI commands, boto3 code, permissions, errors, cost, clean-up |
| G. Interview preparation | Questions with answers, examples and follow-up questions |
| H. Production notes | Recommendations, common mistakes, tables for troubleshooting |
| I. Quick revision | The ideas to be able to explain in your own words |

**Cost:** the practical parts say which steps create something that costs money, and end with the clean-up. A few services, such as OpenSearch, EKS or a SageMaker endpoint, cost money for every hour in which they exist. If you don't want to pay for those, read the notes and leave out Part F.

**The Region:** the examples use Mumbai, `ap-south-1`. If you live somewhere else, the setup page shows which Region and which model name to take instead.

## Topics

| Topic | Sub-topics | Exercises |
|---|---|---|
| [1. Foundations and access](#topic-1-foundations-and-access) | 0 to 3 | [5 exercises](topic_01_foundations_and_iam/exercises/tasks.md) |
| [2. Storage, compute and network](#topic-2-storage-compute-and-network) | 4 to 9 | [5 exercises](topic_02_storage_compute_network/exercises/tasks.md) |
| [3. Serverless applications](#topic-3-serverless-applications) | 10 to 14 | [5 exercises](topic_03_serverless_applications/exercises/tasks.md) |
| [4. Amazon Bedrock](#topic-4-amazon-bedrock) | 15 to 21 | [5 exercises](topic_04_bedrock/exercises/tasks.md) |
| [5. Vector databases and RAG on AWS](#topic-5-vector-databases-and-rag-on-aws) | 22 to 25 | [5 exercises](topic_05_vector_databases_and_rag/exercises/tasks.md) |
| [6. Containers on AWS](#topic-6-containers-on-aws) | 26 to 29 | [5 exercises](topic_06_containers_on_aws/exercises/tasks.md) |
| [7. Amazon SageMaker AI](#topic-7-amazon-sagemaker-ai) | 30 to 32 | [5 exercises](topic_07_sagemaker/exercises/tasks.md) |
| [8. Monitoring, security and cost](#topic-8-monitoring-security-and-cost) | 33 to 36 | [5 exercises](topic_08_monitoring_and_security/exercises/tasks.md) |
| [9. Production AI architecture](#topic-9-production-ai-architecture) | 37 to 42 | [5 exercises](topic_09_production_architecture/exercises/tasks.md) |

## Topic 1: Foundations and access

| Sub-topic | What's inside |
|---|---|
| [0. Set up your AWS account](topic_01_foundations_and_iam/00_set_up_aws.md) | Which account to choose, protecting it, a budget alarm, the AWS CLI, logging in without keys, Region and model |
| [1. AWS Global Infrastructure: Regions, Availability Zones and Edge Locations](topic_01_foundations_and_iam/01_global_infrastructure.md) | Regions, Availability Zones, edge locations, choosing a region for AI |
| [2. IAM: Users, Roles, Policies and Permissions](topic_01_foundations_and_iam/02_iam_fundamentals.md) | Users, groups, roles, policies, how a request is decided |
| [3. Identity-Based vs Resource-Based Policies](topic_01_foundations_and_iam/03_iam_policy_types.md) | Both policy types, cross-account access, confused deputy |

**Exercises:** [tasks for Foundations and access](topic_01_foundations_and_iam/exercises/tasks.md)

## Topic 2: Storage, compute and network

| Sub-topic | What's inside |
|---|---|
| [4. Amazon S3](topic_02_storage_compute_network/04_amazon_s3.md) | Buckets, objects, storage classes, pre-signed URLs, events, protection |
| [5. Amazon EC2](topic_02_storage_compute_network/05_amazon_ec2.md) | Instance types, disks, GPUs, roles, prices |
| [6. Amazon VPC](topic_02_storage_compute_network/06_amazon_vpc.md) | Subnets, routes, NAT, endpoints, a private AI application |
| [7. AWS Security Groups](topic_02_storage_compute_network/07_security_groups.md) | Rules, groups that refer to groups, finding connection problems |
| [8. AWS Secrets Manager](topic_02_storage_compute_network/08_secrets_manager.md) | Storing, reading and rotating secrets, Parameter Store |
| [9. AWS KMS](topic_02_storage_compute_network/09_aws_kms.md) | Keys, envelope encryption, key policies |

**Exercises:** [tasks for Storage, compute and network](topic_02_storage_compute_network/exercises/tasks.md)

## Topic 3: Serverless applications

| Sub-topic | What's inside |
|---|---|
| [10. AWS Lambda](topic_03_serverless_applications/10_lambda.md) | Events, cold starts, limits, packages, connecting it to a model |
| [11. Amazon API Gateway](topic_03_serverless_applications/11_api_gateway.md) | HTTP, REST and WebSocket APIs, login, limits, streaming |
| [12. Amazon DynamoDB](topic_03_serverless_applications/12_dynamodb.md) | Keys, access patterns, chat history, conditional writes |
| [13. Amazon SQS, SNS and EventBridge](topic_03_serverless_applications/13_messaging_events.md) | Queues, topics, events, retries, dead-letter queues |
| [14. AWS Step Functions and AWS AppConfig](topic_03_serverless_applications/14_step_functions_appconfig.md) | Workflows, waiting for approval, changing settings without a release |

**Exercises:** [tasks for Serverless applications](topic_03_serverless_applications/exercises/tasks.md)

## Topic 4: Amazon Bedrock

| Sub-topic | What's inside |
|---|---|
| [15. Amazon Bedrock Architecture and Foundation Models](topic_04_bedrock/15_bedrock_architecture.md) | Models, regions, inference profiles, data protection, prices |
| [16. Bedrock Model Access and APIs: Converse API and InvokeModel API](topic_04_bedrock/16_bedrock_apis.md) | Converse, streaming, tool use, structured output, errors |
| [17. Amazon Titan Embeddings](topic_04_bedrock/17_bedrock_embeddings.md) | Vectors on Bedrock, dimensions, languages, batches |
| [18. Bedrock Knowledge Bases](topic_04_bedrock/18_bedrock_knowledge_bases.md) | Managed RAG, parsing, chunking, filters, sources |
| [19. Bedrock Agents](topic_04_bedrock/19_bedrock_agents.md) | Agents Classic, AgentCore, Strands, tools, memory |
| [20. Bedrock Guardrails](topic_04_bedrock/20_bedrock_guardrails.md) | Filters, denied topics, personal data, grounding checks |
| [21. Model Evaluation and Fine-tuning](topic_04_bedrock/21_model_evaluation_finetuning.md) | Evaluation jobs, judges, customising a model |

**Exercises:** [tasks for Amazon Bedrock](topic_04_bedrock/exercises/tasks.md)

## Topic 5: Vector databases and RAG on AWS

| Sub-topic | What's inside |
|---|---|
| [22. Amazon OpenSearch and Vector Engine](topic_05_vector_databases_and_rag/22_opensearch_vector_engine.md) | Indexes, k-NN, filters, serverless, cost |
| [23. Aurora PostgreSQL and pgvector](topic_05_vector_databases_and_rag/23_aurora_pgvector.md) | Vectors next to business data, indexes, row-level security |
| [24. Embeddings, Semantic Search, Hybrid Search and Reranking](topic_05_vector_databases_and_rag/24_retrieval_techniques.md) | Combining searches, reranking, measuring retrieval on AWS |
| [25. Production RAG Architecture](topic_05_vector_databases_and_rag/25_production_rag_aws.md) | Ingestion, permissions, quality and operation of a RAG system |

**Exercises:** [tasks for Vector databases and RAG on AWS](topic_05_vector_databases_and_rag/exercises/tasks.md)

## Topic 6: Containers on AWS

| Sub-topic | What's inside |
|---|---|
| [26. Docker and Amazon ECR](topic_06_containers_on_aws/26_docker_ecr.md) | Images for AWS, tags, scanning, clean-up |
| [27. Amazon ECS and AWS Fargate](topic_06_containers_on_aws/27_ecs_fargate.md) | Tasks, services, roles, deployments, scaling |
| [28. Amazon EKS](topic_06_containers_on_aws/28_eks.md) | Kubernetes on AWS, access, GPUs, when it pays off |
| [29. Application Load Balancer and Auto Scaling](topic_06_containers_on_aws/29_load_balancing_scaling.md) | Health checks, target tracking, streaming, the right metric |

**Exercises:** [tasks for Containers on AWS](topic_06_containers_on_aws/exercises/tasks.md)

## Topic 7: Amazon SageMaker AI

| Sub-topic | What's inside |
|---|---|
| [30. Amazon SageMaker AI and SageMaker Studio](topic_07_sagemaker/30_sagemaker_overview.md) | Studio, JumpStart, experiments, registry, costs |
| [31. Training Jobs, Processing Jobs, Model Deployment and Inference](topic_07_sagemaker/31_sagemaker_workloads.md) | Training, processing, endpoint types, own containers |
| [32. Model Monitoring and SageMaker Pipelines](topic_07_sagemaker/32_sagemaker_operations.md) | Drift, monitoring, pipelines, approval |

**Exercises:** [tasks for Amazon SageMaker AI](topic_07_sagemaker/exercises/tasks.md)

## Topic 8: Monitoring, security and cost

| Sub-topic | What's inside |
|---|---|
| [33. Amazon CloudWatch, AWS CloudTrail and AWS X-Ray](topic_08_monitoring_and_security/33_observability_aws.md) | Metrics, logs, alarms, traces, who did what |
| [34. IAM Security Best Practices, KMS Encryption and AWS WAF](topic_08_monitoring_and_security/34_security_hardening.md) | Least privilege, guardrails, encryption, web attacks |
| [35. LLM Observability, Logging and Monitoring](topic_08_monitoring_and_security/35_llm_observability_aws.md) | Traces with content, quality, tokens, alerts |
| [36. Cost Optimisation, Fault Tolerance and Resilience](topic_08_monitoring_and_security/36_cost_resilience.md) | Cost levers, retries, circuit breakers, quotas |

**Exercises:** [tasks for Monitoring, security and cost](topic_08_monitoring_and_security/exercises/tasks.md)

## Topic 9: Production AI architecture

| Sub-topic | What's inside |
|---|---|
| [37. Enterprise RAG Architecture](topic_09_production_architecture/37_enterprise_rag_architecture.md) | One platform for many teams, permissions, freshness |
| [38. Scalable LLM Applications and AI Agent Deployment](topic_09_production_architecture/38_scalable_llm_agents.md) | Long-running agents, state, scaling, deployment options |
| [39. Multi-Tenant AI Applications and Asynchronous Processing](topic_09_production_architecture/39_multitenancy_async.md) | Isolation, noisy neighbours, queues, cost per customer |
| [40. Authentication, Authorisation and CI/CD for AI Applications](topic_09_production_architecture/40_auth_cicd_aws.md) | Cognito, tokens, pipelines, evals before release |
| [41. Infrastructure as Code, High Availability and Disaster Recovery](topic_09_production_architecture/41_iac_ha_dr.md) | CDK, Terraform, several zones, recovery plans |
| [42. Enterprise AI System Design Capstone](topic_09_production_architecture/42_enterprise_ai_capstone.md) | From a vague wish to a complete design |

**Exercises:** [tasks for Production AI architecture](topic_09_production_architecture/exercises/tasks.md)
