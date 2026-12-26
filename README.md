# ai-journey

Notes, exercises and projects for everyone who wants to become an AI engineer.
The path starts with the basics and goes all the way to production: Python, APIs, authentication, Docker, LLMs, RAG, agents, evaluations, cloud and system design.

You don't need any previous knowledge. Every new idea is explained in plain English, then shown in code or a diagram, and then connected with what AI engineers do in real projects.
The exercises are small pieces of real LLM work: estimating token costs, building prompts, choosing a model for a request, measuring the quality of answers.

New topics are added when the field changes.

## How to use this repo

1. Start with [Python](1_python/README.md), and follow the numbers. Later topics build on earlier ones.
2. Type the examples yourself and change them. Reading alone doesn't stick.
3. Solve the exercises of a topic before you look at a solution.
4. Answer the interview questions out loud before you read the answer below them.
5. Go at your own speed. Understanding a topic properly is worth more than finishing it quickly.

If you already know a subject, read only the "Quick revision" or the interview questions at the end of each page, and fill the gaps from there.

## Repo layout

| Folder | What's inside |
|---|---|
| [`1_python/`](1_python) | Python in 9 topics with 37 sub-topics. Every topic is a folder with one markdown file per sub-topic (explanation, diagrams, interview questions, resources) and one `exercises/` folder |
| [`2_aws/`](2_aws) | AWS for AI engineering in 42 topics across 8 levels: core AWS, Bedrock, vector databases and RAG, serverless apps, containers, SageMaker, monitoring and security, production AI architecture |

The other subjects of the learning path get their own numbered folders as they're written.

## Running the code

Python 3.13.

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
cd 1_python\level_1_fundamentals\exercises
python ex1.py
```

On macOS and Linux:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
cd 1_python/level_1_fundamentals/exercises
python ex1.py
```

Run the exercises from inside their own `exercises` folder, so that imports and data files are found.

## Skill map

This is what AI engineering jobs ask for, and how deep the knowledge should be:

🔴 must be strong · 🟡 working knowledge · 🟢 good to have

1. **Python** 🔴: basics, functions, OOP, comprehensions, decorators, generators, type hints, async/await, logging, pytest, venv/uv, requests/httpx, Pydantic, Pandas/NumPy
2. **DSA** 🔴: arrays, hashing, two pointers, sliding window, stacks, binary search, linked lists, trees, BFS/DFS, heaps, graphs, DP, backtracking, Big-O. Target: NeetCode 150
3. **SQL & data** 🟡: joins, window functions, CTEs, indexing, Postgres, pgvector, ETL basics, Spark/Kafka awareness
4. **Git & engineering** 🔴: branching, commits, PRs, merge conflicts, rebase basics, GitHub Actions CI/CD, clean code, code review
5. **APIs & backend** 🔴: HTTP methods, status codes, REST design, FastAPI, Pydantic validation, pagination, streaming (SSE), background tasks, Redis caching, queues (Celery) 🟢, microservices basics
6. **Authentication & authorization** 🔴
   - Authentication: API keys, sessions and cookies, password hashing (bcrypt/argon2), JWT access + refresh tokens, OAuth 2.0 (authorization code + PKCE, client credentials), OpenID Connect, SSO, MFA
   - Authorization: RBAC, ABAC, scopes/permissions, least privilege, multi-tenant isolation
   - API security: HTTPS/TLS, CORS, rate limiting, input validation, OWASP API Top 10, secrets management, never hardcoding keys
   - AI-specific: securing LLM API keys, per-user rate limits and token budgets, prompt-injection defense, permission-aware RAG (document-level ACLs), least-privilege agent tools, human approval for risky actions, MCP server auth, PII redaction, audit logging
7. **Docker & deployment** 🔴: Dockerfile, images, Compose; Kubernetes 🟢
8. **Cloud (AWS)** 🟡: EC2, Lambda, ECS, S3, RDS, IAM, Secrets Manager, API Gateway, Cognito, Bedrock
9. **ML & DL foundations** 🟡: scikit-learn, regression, trees, XGBoost, metrics, PyTorch training loop, neural nets, transformers
10. **LLM engineering** 🔴: prompting, system prompts, few-shot, structured output, tool calling, OpenAI/Anthropic/Gemini APIs, open models, tokens, cost, caching, latency
11. **RAG** 🔴: embeddings, chunking, vector DBs (pgvector/Qdrant), hybrid search, reranking, query rewriting, LangChain/LlamaIndex, plus one RAG built without a framework
12. **Agents** 🔴: agent loop, tools, memory, planning, LangGraph, multi-agent patterns, MCP, guardrails, human-in-the-loop
13. **Evals & observability** 🔴: eval datasets, LLM-as-judge, RAGAS, hallucination measurement, Langfuse/LangSmith tracing, A/B tests
14. **Fine-tuning & LLMOps** 🟢: LoRA/QLoRA, Hugging Face, vLLM, quantization, fine-tune vs RAG
15. **System design** 🔴: caching, load balancing, databases, queues, scaling; AI design (chatbot, enterprise search, doc-AI pipeline, LLM inference/batching, multi-tenant AI SaaS auth)

## Learning path

The order matters more than the speed. DSA runs alongside everything else, because a few problems every week work much better than many at once.

| Stage | Focus | You're ready for the next stage when |
|---|---|---|
| 1 | Python foundations, Git, first DSA patterns | You've solved the exercises of Python topics 1–9, and you use Git for your own code |
| 2 | FastAPI, authentication, testing, Docker, first LLM app | You've built a FastAPI service in Docker with JWT login, routes for different roles and pytest tests |
| 3 | LLM engineering, RAG, evaluations | Project 1 works: text-to-SQL ("ask your data in English") with JWT and RBAC, or permission-aware RAG with a dashboard for evaluations |
| 4 | Agents, MCP, observability, basics of PyTorch and transformers | Project 2 works: an agent that analyses data (query → analysis → chart → summary) with least-privilege tools and an approval step |
| 5 | AWS, deployment, introduction to fine-tuning | Your projects run on AWS |
| 6 | System design (classic and AI), DSA graphs and dynamic programming | You've worked through at least 6 design problems from start to finish |

Two goals to aim for along the way: the 150 problems of [NeetCode 150](https://neetcode.io/practice), and three finished projects.

## Checklist

All the subjects of the learning path, in small steps. A ticked box means that the exercises for it are solved in this repo. Fork the repo and tick your own boxes as you go.

### Python foundations

9 topics with 37 sub-topics, details in [`1_python/`](1_python/README.md).

**Topic 1: Fundamentals**

- [x] 01 Setup and variables
- [x] 02 Numbers and strings
- [x] 03 Lists and copies
- [x] 04 Conditions and loops
- [x] 05 Dicts, tuples and sets

**Topic 2: Functions and modules**

- [x] 06 Functions and arguments
- [x] 07 Scope, lambda and functions as values
- [x] 08 Modules and packages

**Topic 3: Data and errors**

- [x] 09 Comprehensions
- [x] 10 Exceptions
- [x] 11 Files and paths
- [x] 12 JSON and JSONL

**Topic 4: Object-oriented programming**

- [ ] 13 Classes and objects
- [ ] 14 Dataclasses
- [ ] 15 Inheritance and composition
- [ ] 16 Dunder methods
- [ ] 17 Class methods, static methods and the MRO

**Topic 5: Advanced Python**

- [ ] 18 Iterators and generators
- [ ] 19 Decorators
- [ ] 20 Context managers
- [ ] 21 Type hints

**Topic 6: Standard library**

- [ ] 22 collections, itertools and functools
- [ ] 23 Regular expressions
- [ ] 24 Dates and time zones

**Topic 7: Professional Python**

- [ ] 25 Environments, uv and logging
- [ ] 26 Testing with pytest
- [ ] 27 Pydantic
- [ ] 28 HTTP with httpx
- [ ] 29 Clean code and design patterns
- [ ] 30 Debugging

**Topic 8: Performance and data**

- [ ] 31 async and await
- [ ] 32 Threads, processes and the GIL
- [ ] 33 Memory and speed
- [ ] 34 NumPy
- [ ] 35 Pandas

**Topic 9: Project and interviews**

- [ ] 36 Mini project: an evaluation tool
- [ ] 37 Interview preparation

### Git & engineering
- [ ] Git basics: init, add, commit, log, .gitignore
- [ ] Branching and merging
- [ ] GitHub: remotes, push/pull, pull requests
- [ ] Merge conflicts
- [ ] Rebase basics
- [ ] Code review and clean code habits
- [ ] GitHub Actions CI (lint + tests on every PR)

### APIs & FastAPI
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

### Authentication & authorization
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

### Docker
- [ ] Dockerfile basics
- [ ] Images, layers, tags, registries
- [ ] Docker Compose (app + Postgres + Redis)
- [ ] Dockerise the FastAPI app
- [ ] Kubernetes concepts (good to have)

### LLM engineering
- [ ] First LLM API app
- [ ] Tokens, cost and latency
- [ ] Prompting, system prompts, few-shot
- [ ] Structured output
- [ ] Tool/function calling
- [ ] Open models
- [ ] Caching LLM responses
- [ ] Key handling, per-user rate limits and token budgets
- [ ] Prompt-injection defense, PII redaction

### RAG
- [ ] Embeddings
- [ ] Chunking strategies
- [ ] Vector DBs: pgvector / Qdrant
- [ ] Hybrid search
- [ ] Reranking
- [ ] Query rewriting
- [ ] RAG built without a framework
- [ ] RAG with LangChain or LlamaIndex
- [ ] Permission-aware RAG (document-level ACLs)

### Evals & observability
- [ ] Building eval datasets
- [ ] LLM-as-judge
- [ ] RAGAS
- [ ] Hallucination measurement
- [ ] Tracing with Langfuse/LangSmith
- [ ] A/B tests

### Agents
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

### ML & DL foundations
- [ ] scikit-learn: regression, trees, XGBoost, metrics
- [ ] Neural nets and the PyTorch training loop
- [ ] Transformers: attention, tokenization, embeddings

### Cloud (AWS)

The notes for this part are in [`2_aws/`](2_aws/README.md).

- [ ] IAM: roles and policies
- [ ] EC2
- [ ] S3
- [ ] Lambda
- [ ] ECS
- [ ] RDS
- [ ] API Gateway
- [ ] Secrets Manager
- [ ] Cognito
- [ ] Bedrock
- [ ] Deploy all projects to AWS
- [ ] Fine-tuning intro: LoRA/QLoRA, Hugging Face (good to have)

### System design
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

### DSA patterns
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

### Projects
- [ ] Project 1: text-to-SQL with JWT + RBAC, or permission-aware RAG with an eval dashboard
- [ ] Project 2: an agent that analyses data, with least-privilege tools and an approval step
- [ ] Project 3: an LLM application that real people use, for example at work, for a club or as open source

## Resources

| Area | Resource |
|---|---|
| Python | [Official Python tutorial](https://docs.python.org/3/tutorial/), [CS50's Introduction to Programming with Python](https://cs50.harvard.edu/python/) |
| Git | [Pro Git](https://git-scm.com/book/en/v2), [Learn Git Branching](https://learngitbranching.js.org/) |
| DSA | [NeetCode 150](https://neetcode.io/practice), [Tech Interview Handbook](https://www.techinterviewhandbook.org/) |
| FastAPI & auth | [FastAPI tutorial](https://fastapi.tiangolo.com/tutorial/), [FastAPI security](https://fastapi.tiangolo.com/tutorial/security/), [OAuth 2.0](https://oauth.net/2/), [OWASP API Security Top 10](https://owasp.org/API-Security/) |
| Docker | [Docker: Get started](https://docs.docker.com/get-started/) |
| LLMs | [Anthropic prompt engineering tutorial](https://github.com/anthropics/prompt-eng-interactive-tutorial), [OpenAI Cookbook](https://cookbook.openai.com/), [Hugging Face LLM Course](https://huggingface.co/learn/llm-course) |
| Agents | [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), [Hugging Face Agents Course](https://huggingface.co/learn/agents-course), [LangGraph](https://langchain-ai.github.io/langgraph/), [Model Context Protocol](https://modelcontextprotocol.io/) |
| Evals & observability | [Ragas](https://docs.ragas.io/), [Langfuse](https://langfuse.com/docs) |
| ML / DL | [Neural Networks: Zero to Hero](https://karpathy.ai/zero-to-hero.html), [The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/) |
| Cloud | [AWS Skill Builder](https://skillbuilder.aws/) |
| System design | [System Design Primer](https://github.com/donnemartin/system-design-primer) |
