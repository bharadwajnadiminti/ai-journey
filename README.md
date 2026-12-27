# ai-journey

My hands-on log of moving from data analytics into AI engineering.
I came in with SQL, Excel, some Pandas and statistics, and I'm building up the engineering side from the ground up:
Python, cloud, APIs, auth, Docker, LLMs, RAG, agents, evals and system design.

The Python exercises are mostly tiny pieces of real LLM work: token cost estimates, prompt builders, model routing, eval harnesses.

**Contents:** [Repo layout](#repo-layout) · [Progress](#progress) · [Roadmap](#roadmap) · [Skill map](#skill-map) · [Checklists](#checklists) · [Running the code](#running-the-code) · [Resources](#resources)

## Repo layout

| Folder | What's inside |
|---|---|
| [`1_python/`](1_python/README.md) | Python in 9 topics with 37 sub-topics. Every topic is a folder with one markdown file per sub-topic (explanation, diagrams, interview questions, resources) and one `exercises/` folder |
| [`2_aws/`](2_aws/README.md) | AWS for AI engineering in 42 topics across 8 levels: core AWS, Bedrock, vector databases and RAG, serverless apps, containers, SageMaker, monitoring and security, production AI architecture |

New numbered folders get added as each part of the roadmap starts.

## Progress

| Track | Notes | Worked through |
|---|---|---|
| [Python](1_python/README.md) | 37 of 37 sub-topics written | 12 of 37 sub-topics, 20 of 50 exercises solved |
| [AWS](2_aws/README.md) | 42 of 42 topics written | 0 of 42 topics |
| DSA | | 0 of 150 problems ([NeetCode 150](https://neetcode.io/practice)) |
| Projects | | 0 of 3 |

A topic counts as worked through when I've done the exercises or the lab myself, not when the notes exist.

## Roadmap

The order is fixed, the pace isn't. A stage is finished when its milestone works. Nothing gets skipped, and important new topics are added along the way.

| Stage | Focus | Milestone | Status |
|---|---|---|---|
| 1 | Python basics ([topics 1–3](1_python/README.md#topic-1-fundamentals)) | All 20 exercises solved | Done |
| 2 | [AWS for AI engineering](2_aws/README.md) | All 42 topics worked through, with the labs in a real account | In progress |
| 3 | Rest of Python ([topics 4–9](1_python/README.md#topic-4-object-oriented-programming)), Git, start of DSA | All 50 exercises solved, evaluation tool built, clean commits on GitHub | Next |
| 4 | SQL & data, FastAPI, auth, testing, Docker | Dockerised FastAPI service with JWT auth, role-based routes and pytest tests | |
| 5 | LLM engineering, RAG, evals | Project 1: text-to-SQL "ask your data in English" with JWT + RBAC, or permission-aware RAG with an eval dashboard | |
| 6 | Agents, MCP, observability | Project 2: data-analyst agent (query → analyze → chart → summary) with least-privilege tools and an approval step. Project 3: an LLM project shipped in a real work setting | |
| 7 | ML & DL foundations, fine-tuning & LLMOps | A small model fine-tuned with LoRA, and compared with the original on an eval set | |
| 8 | System design (classic + AI), harder DSA (graphs, DP) | All projects deployed on AWS, 6+ design problems worked end to end, NeetCode 150 finished | |

DSA starts in stage 3 and then runs alongside everything else.

## Skill map

**Core** means it has to be strong. **Working** means I can use it on the job and explain it. **Extra** is good to have.

| # | Area | Level | What it covers |
|---|---|---|---|
| 1 | Python | Core | Basics, functions, OOP, comprehensions, decorators, generators, type hints, async/await, logging, pytest, venv/uv, httpx, Pydantic, Pandas/NumPy |
| 2 | DSA | Core | Arrays, hashing, two pointers, sliding window, stacks, binary search, linked lists, trees, BFS/DFS, heaps, graphs, DP, backtracking, Big-O |
| 3 | SQL & data | Working | Joins, window functions, CTEs, indexing, Postgres, pgvector, ETL basics, Spark/Kafka awareness |
| 4 | Git & engineering | Core | Branching, commits, PRs, merge conflicts, rebase basics, GitHub Actions CI/CD, clean code, code review, working with AI coding agents |
| 5 | APIs & backend | Core | HTTP methods, status codes, REST design, FastAPI, validation, pagination, streaming (SSE), background tasks, Redis caching, microservices basics. Extra: queues with Celery |
| 6 | Authentication & authorization | Core | See the [details below](#authentication-and-authorization-in-detail) |
| 7 | Docker & deployment | Core | Dockerfile, images, Compose. Extra: Kubernetes |
| 8 | Cloud (AWS) | Working | IAM, S3, EC2, VPC, Lambda, API Gateway, DynamoDB, SQS, Step Functions, ECS, RDS/Aurora, Cognito, Secrets Manager, Bedrock, OpenSearch, SageMaker, CloudWatch, infrastructure as code |
| 9 | ML & DL foundations | Working | Statistics, scikit-learn, regression, trees, XGBoost, metrics, PyTorch training loop, neural nets, transformers |
| 10 | LLM engineering | Core | Prompting, context engineering, few-shot, structured output, tool calling, multimodal input, OpenAI/Anthropic/Gemini APIs, open models, tokens, cost, caching, latency |
| 11 | RAG | Core | Embeddings, chunking, vector DBs (pgvector/Qdrant), hybrid search, reranking, query rewriting, LangChain/LlamaIndex, plus one RAG built without a framework |
| 12 | Agents | Core | Agent loop, tools, memory, planning, LangGraph, multi-agent patterns, MCP, guardrails, human-in-the-loop |
| 13 | Evals & observability | Core | Eval datasets, LLM-as-judge, RAGAS, hallucination measurement, agent evaluation, Langfuse/LangSmith tracing, A/B tests |
| 14 | Fine-tuning & LLMOps | Extra | LoRA/QLoRA, Hugging Face, vLLM, quantization, fine-tune vs RAG |
| 15 | System design | Core | Caching, load balancing, databases, queues, scaling. AI design: chatbot, enterprise search, doc-AI pipeline, LLM inference/batching, auth for multi-tenant AI SaaS |

### Authentication and authorization in detail

- **Authentication:** API keys, sessions and cookies, password hashing (bcrypt/argon2), JWT access + refresh tokens, OAuth 2.0 (authorization code + PKCE, client credentials), OpenID Connect, SSO, MFA
- **Authorization:** RBAC, ABAC, scopes/permissions, least privilege, multi-tenant isolation
- **API security:** HTTPS/TLS, CORS, rate limiting, input validation, OWASP API Top 10, secrets management, never hardcoding keys
- **AI-specific:** securing LLM API keys, per-user rate limits and token budgets, prompt-injection defense, permission-aware RAG (document-level ACLs), least-privilege agent tools, human approval for risky actions, MCP server auth, PII redaction, audit logging

## Checklists

Click a section to open it.

<details>
<summary><b>Python</b> (12 of 37)</summary>

**Topic 1: Fundamentals**

- [x] [01 Setup and variables](1_python/level_1_fundamentals/01_setup_and_variables.md)
- [x] [02 Numbers and strings](1_python/level_1_fundamentals/02_numbers_and_strings.md)
- [x] [03 Lists and copies](1_python/level_1_fundamentals/03_lists_and_copies.md)
- [x] [04 Conditions and loops](1_python/level_1_fundamentals/04_conditions_and_loops.md)
- [x] [05 Dicts, tuples and sets](1_python/level_1_fundamentals/05_dicts_tuples_sets.md)

**Topic 2: Functions and modules**

- [x] [06 Functions and arguments](1_python/level_2_functions_and_modules/06_functions_and_arguments.md)
- [x] [07 Scope, lambda and functions as values](1_python/level_2_functions_and_modules/07_scope_and_lambda.md)
- [x] [08 Modules and packages](1_python/level_2_functions_and_modules/08_modules_and_packages.md)

**Topic 3: Data and errors**

- [x] [09 Comprehensions](1_python/level_3_data_and_errors/09_comprehensions.md)
- [x] [10 Exceptions](1_python/level_3_data_and_errors/10_exceptions.md)
- [x] [11 Files and paths](1_python/level_3_data_and_errors/11_files_and_paths.md)
- [x] [12 JSON and JSONL](1_python/level_3_data_and_errors/12_json_and_jsonl.md)

**Topic 4: Object-oriented programming**

- [ ] [13 Classes and objects](1_python/level_4_oop/13_classes_and_objects.md)
- [ ] [14 Dataclasses](1_python/level_4_oop/14_dataclasses.md)
- [ ] [15 Inheritance and composition](1_python/level_4_oop/15_inheritance_and_composition.md)
- [ ] [16 Dunder methods](1_python/level_4_oop/16_dunder_methods.md)
- [ ] [17 Class methods, static methods and the MRO](1_python/level_4_oop/17_class_static_methods_mro.md)

**Topic 5: Advanced Python**

- [ ] [18 Iterators and generators](1_python/level_5_advanced_python/18_iterators_and_generators.md)
- [ ] [19 Decorators](1_python/level_5_advanced_python/19_decorators.md)
- [ ] [20 Context managers](1_python/level_5_advanced_python/20_context_managers.md)
- [ ] [21 Type hints](1_python/level_5_advanced_python/21_type_hints.md)

**Topic 6: Standard library**

- [ ] [22 collections, itertools and functools](1_python/level_6_standard_library/22_collections_itertools_functools.md)
- [ ] [23 Regular expressions](1_python/level_6_standard_library/23_regular_expressions.md)
- [ ] [24 Dates and time zones](1_python/level_6_standard_library/24_dates_and_time_zones.md)

**Topic 7: Professional Python**

- [ ] [25 Environments, uv and logging](1_python/level_7_professional_python/25_environments_uv_logging.md)
- [ ] [26 Testing with pytest](1_python/level_7_professional_python/26_pytest.md)
- [ ] [27 Pydantic](1_python/level_7_professional_python/27_pydantic.md)
- [ ] [28 HTTP with httpx](1_python/level_7_professional_python/28_http_with_httpx.md)
- [ ] [29 Clean code and design patterns](1_python/level_7_professional_python/29_clean_code_and_design_patterns.md)
- [ ] [30 Debugging](1_python/level_7_professional_python/30_debugging.md)

**Topic 8: Performance and data**

- [ ] [31 async and await](1_python/level_8_performance_and_data/31_async.md)
- [ ] [32 Threads, processes and the GIL](1_python/level_8_performance_and_data/32_threads_processes_gil.md)
- [ ] [33 Memory and speed](1_python/level_8_performance_and_data/33_memory_and_speed.md)
- [ ] [34 NumPy](1_python/level_8_performance_and_data/34_numpy.md)
- [ ] [35 Pandas](1_python/level_8_performance_and_data/35_pandas.md)

**Topic 9: Project and interviews**

- [ ] [36 Mini project: an evaluation tool](1_python/level_9_project_and_interviews/36_mini_project.md)
- [ ] [37 Interview preparation](1_python/level_9_project_and_interviews/37_interview_prep.md)

</details>

<details>
<summary><b>AWS</b> (0 of 42)</summary>

**Level 1: AWS Core Fundamentals**

- [ ] [01 IAM: Users, Roles, Policies and Permissions](2_aws/level_1_aws_core_fundamentals/01-iam-fundamentals.md)
- [ ] [02 Identity-Based vs Resource-Based Policies](2_aws/level_1_aws_core_fundamentals/02-iam-policy-types.md)
- [ ] [03 AWS Global Infrastructure: Regions, Availability Zones and Edge Locations](2_aws/level_1_aws_core_fundamentals/03-global-infrastructure.md)
- [ ] [04 Amazon S3](2_aws/level_1_aws_core_fundamentals/04-amazon-s3.md)
- [ ] [05 Amazon EC2](2_aws/level_1_aws_core_fundamentals/05-amazon-ec2.md)
- [ ] [06 Amazon VPC](2_aws/level_1_aws_core_fundamentals/06-amazon-vpc.md)
- [ ] [07 AWS Security Groups](2_aws/level_1_aws_core_fundamentals/07-security-groups.md)
- [ ] [08 AWS Secrets Manager](2_aws/level_1_aws_core_fundamentals/08-secrets-manager.md)
- [ ] [09 AWS KMS](2_aws/level_1_aws_core_fundamentals/09-aws-kms.md)

**Level 2: AWS Generative AI Services**

- [ ] [10 Amazon Bedrock Architecture and Foundation Models](2_aws/level_2_aws_generative_ai_services/10-bedrock-architecture.md)
- [ ] [11 Bedrock Model Access and APIs: Converse API and InvokeModel API](2_aws/level_2_aws_generative_ai_services/11-bedrock-apis.md)
- [ ] [12 Amazon Titan Embeddings](2_aws/level_2_aws_generative_ai_services/12-bedrock-embeddings.md)
- [ ] [13 Bedrock Knowledge Bases](2_aws/level_2_aws_generative_ai_services/13-bedrock-knowledge-bases.md)
- [ ] [14 Bedrock Agents](2_aws/level_2_aws_generative_ai_services/14-bedrock-agents.md)
- [ ] [15 Bedrock Guardrails](2_aws/level_2_aws_generative_ai_services/15-bedrock-guardrails.md)
- [ ] [16 Model Evaluation and Fine-tuning](2_aws/level_2_aws_generative_ai_services/16-model-evaluation-finetuning.md)

**Level 3: Vector Databases and RAG on AWS**

- [ ] [17 Amazon OpenSearch and Vector Engine](2_aws/level_3_vector_databases_and_rag/17-opensearch-vector-engine.md)
- [ ] [18 Aurora PostgreSQL and pgvector](2_aws/level_3_vector_databases_and_rag/18-aurora-pgvector.md)
- [ ] [19 Embeddings, Semantic Search, Hybrid Search and Reranking](2_aws/level_3_vector_databases_and_rag/19-retrieval-techniques.md)
- [ ] [20 Production RAG Architecture](2_aws/level_3_vector_databases_and_rag/20-production-rag.md)

**Level 4: AI Application Development**

- [ ] [21 AWS Lambda](2_aws/level_4_ai_application_development/21-lambda.md)
- [ ] [22 Amazon API Gateway](2_aws/level_4_ai_application_development/22-api-gateway.md)
- [ ] [23 Amazon DynamoDB](2_aws/level_4_ai_application_development/23-dynamodb.md)
- [ ] [24 Amazon SQS, SNS and EventBridge](2_aws/level_4_ai_application_development/24-messaging-events.md)
- [ ] [25 AWS Step Functions and AWS AppConfig](2_aws/level_4_ai_application_development/25-step-functions-appconfig.md)

**Level 5: Containerisation and Deployment**

- [ ] [26 Docker and Amazon ECR](2_aws/level_5_containerisation_and_deployment/26-docker-ecr.md)
- [ ] [27 Amazon ECS and AWS Fargate](2_aws/level_5_containerisation_and_deployment/27-ecs-fargate.md)
- [ ] [28 Amazon EKS](2_aws/level_5_containerisation_and_deployment/28-eks.md)
- [ ] [29 Application Load Balancer and Auto Scaling](2_aws/level_5_containerisation_and_deployment/29-load-balancing-scaling.md)

**Level 6: AWS Machine Learning Services**

- [ ] [30 Amazon SageMaker AI and SageMaker Studio](2_aws/level_6_aws_machine_learning_services/30-sagemaker-overview.md)
- [ ] [31 Training Jobs, Processing Jobs, Model Deployment and Inference](2_aws/level_6_aws_machine_learning_services/31-sagemaker-workloads.md)
- [ ] [32 Model Monitoring and SageMaker Pipelines](2_aws/level_6_aws_machine_learning_services/32-sagemaker-operations.md)

**Level 7: Monitoring and Security**

- [ ] [33 Amazon CloudWatch, AWS CloudTrail and AWS X-Ray](2_aws/level_7_monitoring_and_security/33-observability-aws.md)
- [ ] [34 IAM Security Best Practices, KMS Encryption and AWS WAF](2_aws/level_7_monitoring_and_security/34-security-hardening.md)
- [ ] [35 LLM Observability, Logging and Monitoring](2_aws/level_7_monitoring_and_security/35-llm-observability.md)
- [ ] [36 Cost Optimisation, Fault Tolerance and Resilience](2_aws/level_7_monitoring_and_security/36-cost-resilience.md)

**Level 8: Production AI Architecture**

- [ ] [37 Enterprise RAG Architecture](2_aws/level_8_production_ai_architecture/37-enterprise-rag-architecture.md)
- [ ] [38 Scalable LLM Applications and AI Agent Deployment](2_aws/level_8_production_ai_architecture/38-scalable-llm-agents.md)
- [ ] [39 Multi-Tenant AI Applications and Asynchronous Processing](2_aws/level_8_production_ai_architecture/39-multitenancy-async.md)
- [ ] [40 Authentication, Authorisation and CI/CD for AI Applications](2_aws/level_8_production_ai_architecture/40-auth-cicd.md)
- [ ] [41 Infrastructure as Code, High Availability and Disaster Recovery](2_aws/level_8_production_ai_architecture/41-iac-ha-dr.md)
- [ ] [42 Enterprise AI System Design Capstone](2_aws/level_8_production_ai_architecture/42-enterprise-ai-capstone.md)

</details>

<details>
<summary><b>Git &amp; engineering</b> (0 of 8)</summary>

- [ ] Git basics: init, add, commit, log, .gitignore
- [ ] Branching and merging
- [ ] GitHub: remotes, push/pull, pull requests
- [ ] Merge conflicts
- [ ] Rebase basics
- [ ] Code review and clean code habits
- [ ] GitHub Actions CI (lint + tests on every PR)
- [ ] Working with AI coding agents: writing a clear spec, reviewing and testing the result

</details>

<details>
<summary><b>SQL &amp; data</b> (0 of 6)</summary>

- [ ] Joins, grouping and subqueries
- [ ] CTEs and window functions
- [ ] Indexes and reading a query plan
- [ ] PostgreSQL basics and pgvector
- [ ] ETL: loading, cleaning and moving data
- [ ] Spark and Kafka: what they are for (good to have)

</details>

<details>
<summary><b>APIs &amp; FastAPI</b> (0 of 11)</summary>

- [ ] HTTP methods and status codes
- [ ] REST design
- [ ] FastAPI: routes, path/query params, request bodies
- [ ] Pydantic validation
- [ ] Pagination
- [ ] Streaming responses (SSE)
- [ ] Background tasks
- [ ] Redis caching
- [ ] Testing APIs with pytest
- [ ] Queues with Celery (good to have)
- [ ] Microservices basics

</details>

<details>
<summary><b>Authentication &amp; authorization</b> (0 of 16)</summary>

- [ ] API keys
- [ ] Sessions and cookies
- [ ] Password hashing (bcrypt/argon2)
- [ ] JWT access + refresh tokens
- [ ] OAuth 2.0: authorization code + PKCE
- [ ] OAuth 2.0: client credentials
- [ ] OpenID Connect, SSO basics, MFA concepts
- [ ] RBAC (roles)
- [ ] ABAC (attributes)
- [ ] Scopes/permissions and least privilege
- [ ] Multi-tenant isolation
- [ ] HTTPS/TLS, CORS, rate limiting, input validation
- [ ] OWASP API Top 10
- [ ] Secrets management (.env, AWS Secrets Manager)
- [ ] Hands-on: FastAPI + OAuth2 password flow + JWT + role-based routes
- [ ] Hands-on: "Login with Google" via OAuth

</details>

<details>
<summary><b>Docker &amp; deployment</b> (0 of 6)</summary>

- [ ] Dockerfile basics
- [ ] Images, layers, tags, registries
- [ ] Docker Compose (app + Postgres + Redis)
- [ ] Dockerise the FastAPI app
- [ ] Kubernetes concepts (good to have)
- [ ] Deploy all projects to AWS

</details>

<details>
<summary><b>LLM engineering</b> (0 of 11)</summary>

- [ ] First LLM API app
- [ ] Tokens, cost and latency
- [ ] Prompting, system prompts, few-shot
- [ ] Context engineering: choosing what goes into the context window, and what stays out
- [ ] Structured output
- [ ] Tool/function calling
- [ ] Images, PDFs and audio as input (multimodal)
- [ ] Open models
- [ ] Caching: whole responses and repeated prompt parts
- [ ] Key handling, per-user rate limits and token budgets
- [ ] Prompt-injection defense, PII redaction

</details>

<details>
<summary><b>RAG</b> (0 of 9)</summary>

- [ ] Embeddings
- [ ] Chunking strategies
- [ ] Vector DBs: pgvector / Qdrant
- [ ] Hybrid search
- [ ] Reranking
- [ ] Query rewriting
- [ ] RAG built without a framework
- [ ] RAG with LangChain or LlamaIndex
- [ ] Permission-aware RAG (document-level ACLs)

</details>

<details>
<summary><b>Evals &amp; observability</b> (0 of 7)</summary>

- [ ] Building eval datasets
- [ ] LLM-as-judge
- [ ] RAGAS
- [ ] Hallucination measurement
- [ ] Evaluating agents: the result and the steps that led to it
- [ ] Tracing with Langfuse/LangSmith
- [ ] A/B tests

</details>

<details>
<summary><b>Agents</b> (0 of 10)</summary>

- [ ] Agent loop
- [ ] Tools and least-privilege tool permissions
- [ ] Memory
- [ ] Planning
- [ ] LangGraph
- [ ] Multi-agent patterns
- [ ] MCP (incl. MCP server auth)
- [ ] Guardrails
- [ ] Human-in-the-loop approval for risky actions
- [ ] Audit logging

</details>

<details>
<summary><b>ML &amp; DL foundations</b> (0 of 4)</summary>

- [ ] Statistics for evaluations: averages, percentiles, sample size, confidence intervals
- [ ] scikit-learn: regression, trees, XGBoost, metrics
- [ ] Neural nets and the PyTorch training loop
- [ ] Transformers: attention, tokenization, embeddings

</details>

<details>
<summary><b>Fine-tuning &amp; LLMOps</b> (0 of 5)</summary>

- [ ] Fine-tuning, RAG or a better prompt: how to decide
- [ ] LoRA and QLoRA
- [ ] Hugging Face: models, datasets, training
- [ ] Quantization
- [ ] Serving an open model with vLLM

</details>

<details>
<summary><b>System design</b> (0 of 10)</summary>

- [ ] Caching
- [ ] Load balancing
- [ ] Databases: SQL vs NoSQL, indexing, replication
- [ ] Queues
- [ ] Scaling
- [ ] AI design: chatbot
- [ ] AI design: enterprise search
- [ ] AI design: doc-AI pipeline
- [ ] AI design: LLM inference/batching
- [ ] AI design: auth for multi-tenant AI SaaS

</details>

<details>
<summary><b>DSA patterns</b> (0 of 13)</summary>

- [ ] Big-O
- [ ] Arrays & hashing
- [ ] Two pointers
- [ ] Sliding window
- [ ] Stacks
- [ ] Binary search
- [ ] Linked lists
- [ ] Trees
- [ ] BFS/DFS
- [ ] Heaps
- [ ] Graphs
- [ ] Backtracking
- [ ] Dynamic programming

</details>

<details>
<summary><b>Projects</b> (0 of 3)</summary>

- [ ] Project 1: text-to-SQL with JWT + RBAC, or permission-aware RAG with an eval dashboard
- [ ] Project 2: data-analyst agent with least-privilege tools and an approval step
- [ ] Project 3: an LLM project shipped in a real work setting

</details>

## Running the code

Python 3.13.

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
cd 1_python\level_1_fundamentals\exercises
python ex1.py
```

Run the exercises from inside their own `exercises` folder, so that imports and data files are found.

## Resources

| Area | Resource |
|---|---|
| Python | [Official Python tutorial](https://docs.python.org/3/tutorial/), [CS50's Introduction to Programming with Python](https://cs50.harvard.edu/python/) |
| Git | [Pro Git](https://git-scm.com/book/en/v2), [Learn Git Branching](https://learngitbranching.js.org/) |
| DSA | [NeetCode 150](https://neetcode.io/practice), [Tech Interview Handbook](https://www.techinterviewhandbook.org/) |
| SQL | [PostgreSQL Exercises](https://pgexercises.com/) |
| FastAPI & auth | [FastAPI tutorial](https://fastapi.tiangolo.com/tutorial/), [FastAPI security](https://fastapi.tiangolo.com/tutorial/security/), [OAuth 2.0](https://oauth.net/2/), [OWASP API Security Top 10](https://owasp.org/API-Security/) |
| Docker | [Docker: Get started](https://docs.docker.com/get-started/) |
| LLMs | [Anthropic prompt engineering tutorial](https://github.com/anthropics/prompt-eng-interactive-tutorial), [OpenAI Cookbook](https://developers.openai.com/cookbook), [Hugging Face LLM Course](https://huggingface.co/learn/llm-course) |
| Agents | [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), [Hugging Face Agents Course](https://huggingface.co/learn/agents-course), [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview), [Model Context Protocol](https://modelcontextprotocol.io/) |
| Evals & observability | [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents), [Ragas](https://docs.ragas.io/), [Langfuse](https://langfuse.com/docs) |
| ML / DL | [Neural Networks: Zero to Hero](https://karpathy.ai/zero-to-hero.html), [The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/) |
| Fine-tuning | [Hugging Face PEFT quicktour](https://huggingface.co/docs/peft/main/en/quicktour) |
| Cloud | [AWS Skill Builder](https://skillbuilder.aws/) |
| System design | [System Design Primer](https://github.com/donnemartin/system-design-primer) |
