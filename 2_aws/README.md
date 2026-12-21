# AWS

Hands-on AWS for AI applications. Each lesson builds something real with Python (boto3), and the track ends with an AI app deployed on AWS.

| # | Topic | What gets built |
|---|---|---|
| [1_cloud_basics_setup](1_cloud_basics_setup) | Cloud basics, regions, secure account setup, cost alarms, AWS CLI, boto3 | A safe account and a first Python script that talks to AWS |
| 2 | IAM: users, roles, policies, least privilege | Policies written by hand, a role a program can assume |
| 3 | S3: buckets, objects, permissions, presigned URLs | A document store for RAG, upload/download from Python |
| 4 | Lambda + CloudWatch logs | Python functions that run on demand |
| 5 | API Gateway | A public HTTPS API in front of Lambda |
| 6 | DynamoDB | Storing chat history and app data |
| 7 | Secrets Manager / Parameter Store | API keys and config out of the code |
| 8 | Amazon Bedrock | Calling LLMs and embeddings from Python |
| 9 | Capstone | A serverless "ask your documents" API: S3 + Bedrock + Lambda + API Gateway |

Later, after Docker: ECR + ECS Fargate for containers, Cognito for user sign-in.
