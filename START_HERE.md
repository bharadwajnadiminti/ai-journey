# Start here

These notes take you from the first line of Python to AI applications that run in production. They're written in simple English, and you don't need to have programmed before.

**On this page:** [What an AI Engineer does](#what-an-ai-engineer-does) · [What you need](#what-you-need) · [What it costs](#what-it-costs) · [Where to begin](#where-to-begin) · [The core notes](#the-core-notes) · [How to work with a topic](#how-to-work-with-a-topic) · [What was tested](#what-was-tested-and-what-wasnt) · [Found a mistake?](#found-a-mistake)

## What an AI Engineer does

An AI Engineer builds applications with models that somebody else has trained, such as Claude, GPT or Gemini. For example, an assistant that answers questions from the documents of a company, a program that reads invoices, or an agent that looks up an order and writes the reply.

The model is only one part of such an application. Most of the work is around it:

| Part of the work | Example | Subjects |
|---|---|---|
| Writing the program | A service in Python that a website can call | [Python basics](01_python_basics/README.md), [Professional Python](03_professional_python/README.md), [APIs with FastAPI](05_fastapi/README.md) |
| Giving the model the right information | Finding the three paragraphs that answer the question | [SQL and databases](04_sql_and_data/README.md), [LLM engineering](06_llm_engineering/README.md), [Retrieval-augmented generation](07_rag/README.md) |
| Measuring the quality | 200 test questions that run before every change | [Evals and observability](08_evals_and_observability/README.md) |
| Letting the model do something | Tools with which it looks something up or creates a ticket | [Agents and MCP](09_agents_and_mcp/README.md) |
| Protecting it | Everybody only sees what they're allowed to see | [Authentication, authorisation and AI security](10_auth_and_ai_security/README.md) |
| Running it | Containers, servers, monitoring, costs | [Docker and CI/CD](11_docker_and_cicd/README.md), [AWS for AI engineering](12_aws/README.md) |

You don't need higher mathematics for this. Training new models is the job of researchers and ML Engineers. How models work inside comes in [Machine learning and deep learning](13_ml_and_deep_learning/README.md), and only as far as it helps you to make good decisions.

## What you need

| What | From when on | The note that shows it |
|---|---|---|
| A computer with Windows, macOS or Linux and at least 8 GB of memory. You don't need a graphics card | The first day | |
| Python 3.13 and the editor VS Code | Subject 1 | [Setup and variables](01_python_basics/topic_01_fundamentals/01_setup_and_variables.md) |
| Git and a GitHub account | Subject 2 | [Git basics](02_git_and_command_line/topic_01_command_line_and_git_basics/02_git_basics.md) and [Remotes and pull requests](02_git_and_command_line/topic_02_branches_and_github/05_remotes_and_pull_requests.md) |
| The database PostgreSQL | Subject 4 | [SQL from zero](04_sql_and_data/topic_01_sql_queries/00_sql_from_zero.md) |
| A key for a model | Subject 6 | [Calling LLM APIs](06_llm_engineering/topic_01_llm_foundations/02_calling_llm_apis.md) |
| Docker | Subject 11 | [Containers and images](11_docker_and_cicd/topic_01_docker/01_docker_basics.md) |
| An AWS account | Subject 12 | [Set up your AWS account](12_aws/topic_01_foundations_and_iam/00_set_up_aws.md) |

You don't have to install all of this today. For the first weeks, Python and VS Code are enough.

## What it costs

The programs are free for learning: Python, VS Code, Git, PostgreSQL and Docker. So subjects 1 to 5 cost nothing. After that, two things can cost money.

**1. The models, from subject 6 on.** You pay for what you use, and a small model is enough for the exercises. At the price of `claude-haiku-5-5` in December 2026, a call with 1,000 tokens of input and 300 tokens of output costs 0.00025 dollars. So one dollar is enough for about 4,000 such calls. You buy credits in advance, and they expire after a year. At [OpenAI](https://help.openai.com/en/articles/8264644-how-does-prepaid-billing-work), the smallest amount is 5 dollars. For Claude, the rules are on [this page](https://support.claude.com/en/articles/8977456-how-do-i-pay-for-my-api-usage). If you want to pay nothing:

- The API for Google's Gemini has a free quota for several models ([prices and limits](https://aistudio.google.com/docs/pricing)). Google may use what you send there to improve its products, so never send anything private.
- Or you run a small model on your own computer. [Open models](06_llm_engineering/topic_03_llm_applications/11_open_models.md) shows how.

**2. AWS, in subject 12.** New customers get 100 dollars in credits, and up to 100 more for trying out certain services, for six months. [Set up your AWS account](12_aws/topic_01_foundations_and_iam/00_set_up_aws.md) shows how to set an alarm before anything costs money. Every AWS note says which steps cost something, and how to clean up afterwards. You can also read these notes without doing the practical part.

For the few exercises that need a graphics card, there are free offers in the browser, such as Google Colab ([LoRA and QLoRA](14_fine_tuning_and_llmops/topic_01_fine_tuning/03_lora_and_qlora.md)).

**The most important rule about money:** a key for a model is like a credit card. Never write it into your code, and never put it on GitHub. [Calling LLM APIs](06_llm_engineering/topic_01_llm_foundations/02_calling_llm_apis.md) shows how to do it right.

## Where to begin

| If this is you | Begin with | You can go quickly through | Take your time for |
|---|---|---|---|
| **You've never programmed** | [Setup and variables](01_python_basics/topic_01_fundamentals/01_setup_and_variables.md), and then everything in order | Nothing. Type every example yourself | [Python basics](01_python_basics/README.md). Everything later stands on it |
| **You work with data** (Excel, SQL, notebooks) | The [exercises of Topic 1](01_python_basics/topic_01_fundamentals/exercises/tasks.md) in Python. Read the notes for whatever you can't solve | [SQL for analysis](04_sql_and_data/README.md#topic-1-sql-for-analysis), [Pandas](03_professional_python/topic_04_performance_and_data/16_pandas.md), [Metrics and the statistics you need](08_evals_and_observability/topic_01_measuring_quality/03_metrics_and_statistics.md) | [Object-oriented programming](01_python_basics/README.md#topic-4-object-oriented-programming), [Testing, validation and design](03_professional_python/README.md#topic-3-testing-validation-and-design), [Git and the command line](02_git_and_command_line/README.md) and [APIs with FastAPI](05_fastapi/README.md). That's the part that people from data usually haven't done yet |
| **You're a developer**, but not in Python | The exercises of the first four Python topics, to learn the Python way | [Git and the command line](02_git_and_command_line/README.md), [HTTP and FastAPI basics](05_fastapi/README.md#topic-1-http-and-fastapi-basics), [Docker and CI/CD](11_docker_and_cicd/README.md) | [Type hints](03_professional_python/topic_01_advanced_python/04_type_hints.md), [Pydantic](03_professional_python/topic_03_testing_and_design/09_pydantic.md), [async and await](03_professional_python/topic_04_performance_and_data/12_async.md), and then everything from [LLM engineering](06_llm_engineering/README.md) on |
| **You already build things in Python** | [How LLMs work](06_llm_engineering/topic_01_llm_foundations/01_how_llms_work.md) in subject 6 | Subjects 1 to 5: only read the core notes that are new to you | [Evals and observability](08_evals_and_observability/README.md). Many developers leave this out at first, and it decides whether anybody can trust an AI feature |

**Not sure whether you know a topic already?** Do its exercises without reading the notes. If exercises 1 to 4 work, go on to the next topic. For the Python topics, `python check.py` tells you whether your answers are right.

## The core notes

There are 221 sub-topics here, and nobody needs all of them for a first application. 101 of them are the **core**. With these, you can build an assistant for your own documents, measure how good it is, give it tools, protect it, and run it on AWS. The others are for a second round, or for the day on which you need them at work. At the top of every note, you see to which group it belongs.

| Subject | Core notes |
|---|---|
| 1. [Python basics](01_python_basics/README.md) | [Setup and variables](01_python_basics/topic_01_fundamentals/01_setup_and_variables.md), [Numbers and strings](01_python_basics/topic_01_fundamentals/02_numbers_and_strings.md), [Lists and copies](01_python_basics/topic_01_fundamentals/03_lists_and_copies.md), [Conditions and loops](01_python_basics/topic_01_fundamentals/04_conditions_and_loops.md), [Dicts, tuples and sets](01_python_basics/topic_01_fundamentals/05_dicts_tuples_sets.md), [Functions and arguments](01_python_basics/topic_02_functions_and_modules/06_functions_and_arguments.md), [Modules and packages](01_python_basics/topic_02_functions_and_modules/08_modules_and_packages.md), [Comprehensions](01_python_basics/topic_03_data_and_errors/09_comprehensions.md), [Exceptions](01_python_basics/topic_03_data_and_errors/10_exceptions.md), [Files and paths](01_python_basics/topic_03_data_and_errors/11_files_and_paths.md), [JSON and JSONL](01_python_basics/topic_03_data_and_errors/12_json_and_jsonl.md), [Classes and objects](01_python_basics/topic_04_oop/13_classes_and_objects.md), [Dataclasses](01_python_basics/topic_04_oop/14_dataclasses.md), [Environments, uv and logging](01_python_basics/topic_05_environments_and_debugging/18_environments_uv_logging.md), [Debugging](01_python_basics/topic_05_environments_and_debugging/19_debugging.md) |
| 2. [Git and the command line](02_git_and_command_line/README.md) | [Command line basics](02_git_and_command_line/topic_01_command_line_and_git_basics/01_command_line_basics.md), [Git basics](02_git_and_command_line/topic_01_command_line_and_git_basics/02_git_basics.md), [Undoing changes safely](02_git_and_command_line/topic_01_command_line_and_git_basics/03_undoing_changes.md), [Branches and merging](02_git_and_command_line/topic_02_branches_and_github/04_branches_and_merging.md), [Remotes and pull requests](02_git_and_command_line/topic_02_branches_and_github/05_remotes_and_pull_requests.md), [Working with coding agents](02_git_and_command_line/topic_03_working_like_a_team/08_coding_agents.md) |
| 3. [Professional Python](03_professional_python/README.md) | [Iterators and generators](03_professional_python/topic_01_advanced_python/01_iterators_and_generators.md), [Type hints](03_professional_python/topic_01_advanced_python/04_type_hints.md), [Testing with pytest](03_professional_python/topic_03_testing_and_design/08_pytest.md), [Pydantic](03_professional_python/topic_03_testing_and_design/09_pydantic.md), [HTTP with httpx](03_professional_python/topic_03_testing_and_design/10_http_with_httpx.md), [async and await](03_professional_python/topic_04_performance_and_data/12_async.md), [NumPy](03_professional_python/topic_04_performance_and_data/15_numpy.md), [Mini project: an evaluation tool](03_professional_python/topic_05_python_project_and_interviews/17_mini_project.md) |
| 4. [SQL and databases](04_sql_and_data/README.md) | [SQL from zero](04_sql_and_data/topic_01_sql_queries/00_sql_from_zero.md), [Joins, grouping and subqueries](04_sql_and_data/topic_01_sql_queries/01_joins_and_grouping.md), [Tables, keys and constraints](04_sql_and_data/topic_02_postgres_for_applications/03_tables_keys_constraints.md), [PostgreSQL from Python](04_sql_and_data/topic_02_postgres_for_applications/06_postgres_from_python.md), [JSONB and pgvector](04_sql_and_data/topic_02_postgres_for_applications/07_jsonb_and_pgvector.md) |
| 5. [APIs with FastAPI](05_fastapi/README.md) | [HTTP methods and status codes](05_fastapi/topic_01_http_and_rest/01_http_methods_and_status_codes.md), [First FastAPI application](05_fastapi/topic_01_http_and_rest/03_fastapi_first_app.md), [Request and response models](05_fastapi/topic_01_http_and_rest/04_request_and_response_models.md), [Dependencies and project structure](05_fastapi/topic_02_structure_and_data/05_dependencies_and_structure.md), [Testing APIs](05_fastapi/topic_02_structure_and_data/07_testing_apis.md), [async endpoints and streaming](05_fastapi/topic_03_ai_api_patterns/08_async_and_streaming.md) |
| 6. [LLM engineering](06_llm_engineering/README.md) | [How LLMs work](06_llm_engineering/topic_01_llm_foundations/01_how_llms_work.md), [Calling LLM APIs](06_llm_engineering/topic_01_llm_foundations/02_calling_llm_apis.md), [Tokens, cost and latency](06_llm_engineering/topic_01_llm_foundations/03_tokens_cost_latency.md), [Prompting](06_llm_engineering/topic_02_prompts_and_context/04_prompting.md), [Context engineering](06_llm_engineering/topic_02_prompts_and_context/05_context_engineering.md), [Structured output](06_llm_engineering/topic_02_prompts_and_context/06_structured_output.md), [Tool calling](06_llm_engineering/topic_02_prompts_and_context/07_tool_calling.md), [Reliability and errors](06_llm_engineering/topic_03_llm_applications/08_reliability_and_errors.md), [A first LLM application with simple evals](06_llm_engineering/topic_03_llm_applications/12_first_llm_app_and_evals.md), [A chat page with Streamlit](06_llm_engineering/topic_03_llm_applications/13_streamlit_chat.md) |
| 7. [Retrieval-augmented generation](07_rag/README.md) | [What RAG is and when to use it](07_rag/topic_01_retrieval_basics/01_rag_overview.md), [Embeddings](07_rag/topic_01_retrieval_basics/02_embeddings.md), [Loading and chunking documents](07_rag/topic_01_retrieval_basics/03_chunking.md), [Vector databases](07_rag/topic_01_retrieval_basics/04_vector_databases.md), [Hybrid search and reranking](07_rag/topic_02_better_retrieval/05_hybrid_search_reranking.md), [Prompts, sources and refusals](07_rag/topic_02_better_retrieval/07_rag_answers.md), [RAG built without a framework](07_rag/topic_03_production_rag/08_rag_from_scratch.md) |
| 8. [Evals and observability](08_evals_and_observability/README.md) | [Why evals, and error analysis](08_evals_and_observability/topic_01_measuring_quality/01_why_evals.md), [Building evaluation datasets](08_evals_and_observability/topic_01_measuring_quality/02_eval_datasets.md), [Metrics and the statistics you need](08_evals_and_observability/topic_01_measuring_quality/03_metrics_and_statistics.md), [LLM as a judge](08_evals_and_observability/topic_01_measuring_quality/04_llm_as_judge.md), [Evaluating RAG](08_evals_and_observability/topic_02_evaluating_systems/05_rag_evaluation.md), [Tracing and monitoring](08_evals_and_observability/topic_03_evals_in_production/08_tracing_and_monitoring.md) |
| 9. [Agents and MCP](09_agents_and_mcp/README.md) | [Agents and workflows](09_agents_and_mcp/topic_01_agent_foundations/01_what_agents_are.md), [An agent without a framework](09_agents_and_mcp/topic_01_agent_foundations/02_agent_from_scratch.md), [Designing good tools](09_agents_and_mcp/topic_01_agent_foundations/03_tools_design.md), [LangGraph basics](09_agents_and_mcp/topic_02_langgraph_and_multi_agent/05_langgraph_basics.md), [Human approval and guardrails](09_agents_and_mcp/topic_02_langgraph_and_multi_agent/06_human_in_the_loop.md), [Model Context Protocol](09_agents_and_mcp/topic_03_mcp_and_production/08_mcp.md) |
| 10. [Authentication, authorisation and AI security](10_auth_and_ai_security/README.md) | [Authentication and authorisation basics](10_auth_and_ai_security/topic_01_authentication/01_auth_basics.md), [API keys](10_auth_and_ai_security/topic_01_authentication/03_api_keys.md), [JWT access and refresh tokens](10_auth_and_ai_security/topic_01_authentication/04_jwt.md), [Roles, attributes and scopes](10_auth_and_ai_security/topic_02_authorization/06_rbac_abac_scopes.md), [Managing secrets](10_auth_and_ai_security/topic_03_api_and_ai_security/10_secrets_management.md), [Prompt injection and AI risks](10_auth_and_ai_security/topic_03_api_and_ai_security/11_prompt_injection.md) |
| 11. [Docker and CI/CD](11_docker_and_cicd/README.md) | [Containers and images](11_docker_and_cicd/topic_01_docker/01_docker_basics.md), [A good Dockerfile for an AI application](11_docker_and_cicd/topic_01_docker/02_dockerfile_for_ai_apps.md), [Docker Compose](11_docker_and_cicd/topic_01_docker/03_docker_compose.md), [CI with GitHub Actions](11_docker_and_cicd/topic_02_cicd_and_kubernetes/04_github_actions.md) |
| 12. [AWS for AI engineering](12_aws/README.md) | [Set up your AWS account](12_aws/topic_01_foundations_and_iam/00_set_up_aws.md), [AWS Global Infrastructure: Regions, Availability Zones and Edge Locations](12_aws/topic_01_foundations_and_iam/01_global_infrastructure.md), [IAM: Users, Roles, Policies and Permissions](12_aws/topic_01_foundations_and_iam/02_iam_fundamentals.md), [Amazon S3](12_aws/topic_02_storage_compute_network/04_amazon_s3.md), [Amazon VPC](12_aws/topic_02_storage_compute_network/06_amazon_vpc.md), [AWS Security Groups](12_aws/topic_02_storage_compute_network/07_security_groups.md), [AWS Secrets Manager](12_aws/topic_02_storage_compute_network/08_secrets_manager.md), [AWS Lambda](12_aws/topic_03_serverless_applications/10_lambda.md), [Amazon API Gateway](12_aws/topic_03_serverless_applications/11_api_gateway.md), [Amazon Bedrock Architecture and Foundation Models](12_aws/topic_04_bedrock/15_bedrock_architecture.md), [Bedrock Model Access and APIs: Converse API and InvokeModel API](12_aws/topic_04_bedrock/16_bedrock_apis.md), [Bedrock Knowledge Bases](12_aws/topic_04_bedrock/18_bedrock_knowledge_bases.md), [Docker and Amazon ECR](12_aws/topic_06_containers_on_aws/26_docker_ecr.md), [Amazon ECS and AWS Fargate](12_aws/topic_06_containers_on_aws/27_ecs_fargate.md), [Amazon CloudWatch, AWS CloudTrail and AWS X-Ray](12_aws/topic_08_monitoring_and_security/33_observability_aws.md) |
| 13. [Machine learning and deep learning](13_ml_and_deep_learning/README.md) | [The machine learning workflow](13_ml_and_deep_learning/topic_01_ml_foundations/01_ml_workflow.md), [Metrics and validation](13_ml_and_deep_learning/topic_01_ml_foundations/04_ml_metrics.md), [Attention and transformers](13_ml_and_deep_learning/topic_03_transformers/09_attention_and_transformers.md) |
| 14. [Fine-tuning and LLMOps](14_fine_tuning_and_llmops/README.md) | [Fine-tuning, RAG or a better prompt](14_fine_tuning_and_llmops/topic_01_fine_tuning/01_when_to_fine_tune.md) |
| 15. [System design](15_system_design/README.md) | [A method for design questions](15_system_design/topic_01_building_blocks/01_design_method.md), [Design: a support chatbot](15_system_design/topic_02_ai_system_design/07_design_chatbot.md), [Design: enterprise search with permissions](15_system_design/topic_02_ai_system_design/08_design_enterprise_search.md) |
| 16. [Interview preparation](16_interview_preparation/README.md) | None. Read this subject when you begin to apply |
| 17. [Data structures and algorithms](17_dsa/README.md) | [Solving problems and Big-O](17_dsa/topic_01_arrays_and_hashing/01_problem_solving_and_big_o.md), [Arrays and hashing](17_dsa/topic_01_arrays_and_hashing/02_arrays_and_hashing.md) |

**Two subjects depend on your goal.** You need [Data structures and algorithms](17_dsa/README.md) if you want to apply for jobs with coding tests, and the two core notes help everybody. [Interview preparation](16_interview_preparation/README.md) is for the time when you begin to apply.

**Your company uses Azure or Google Cloud?** The notes about the cloud use AWS. The parts are the same everywhere, only the names are different. [Azure and Google Cloud, If You Know AWS](12_aws/topic_09_production_architecture/43_azure_and_google_cloud.md) translates them and shows what's really different.

**How long does it take?** The core has about 300,000 words, not counting the code. That's around 35 hours of reading, but the reading is the small part. Most of your time goes into typing the examples and solving the exercises, and that's where you learn. So count in months and not in weeks.

## How to work with a topic

1. **Get your own copy.** Click on **Code** and **Download ZIP** at the top of the repo. When you know Git from subject 2, make a fork instead (with the branch `full-notes`), and save your answers there.
2. **Read one sub-topic, and type the examples yourself.** Change something in each one, and guess what will happen before you run it. A wrong guess teaches you more than ten pages of reading.
3. **Take your time with the diagrams.** Below each one is a text that leads you through it step by step.
4. **Do the exercises.** Open `exercises/tasks.md`, and write your code in the files next to it. In the Python and DSA topics, `python check.py 1` tests exercise 1. It tells you what's right and what isn't yet, but not the solution.
5. **If you're stuck,** try for ten minutes, then read the hints, then the section in the note again. The first three Python topics also have worked solutions in the folder `solutions`.
6. **Say it aloud.** Each note has interview questions with answers. Cover the answer, and explain it in your own words first. What you can't explain, you haven't understood yet.
7. **Come back.** After a week, do the "Quick self-check" of an older note.

If you only have a little time, do exercises 1 and 2 of each topic. But don't leave them out completely, because reading alone feels like learning and disappears after a few days.

After subjects 7, 9 and 12, build something of your own. The [three projects](README.md#projects) are a suggestion.

## What was tested, and what wasn't

| What | How it was checked |
|---|---|
| Python in the notes | Run with Python 3.13, apart from short fragments and a few examples that need something special, such as a large download or a graphics card. Where a program calls a model, a small stand-in answered in its place. A real model will answer in different words |
| SQL | Run on PostgreSQL 16 and 18, one note after the other in the same database, as you would do it. The parts with the extension pgvector as well |
| AWS commands and boto3 calls | Compared with the official descriptions inside the AWS CLI and boto3, so the names of commands and settings exist. They were **not run in a real account**. If something is missing there, such as a permission or a quota, you may see an error that the note doesn't mention |
| The note about Azure and Google Cloud | The commands were **not run**. The call of a model was tested against a stand-in for all three clouds |
| Docker, Kubernetes and everything that needs a graphics card | **Not run.** The commands follow the official documentation |
| The chat page with Streamlit | Run with a stand-in for the model, and tried out in a browser. The login with `st.login` wasn't tried |
| Commands of Claude Code and Codex | **Not run.** They follow the official documentation. The programs around them, such as the hook and the small test bench, were run |
| `check.py` | Tested with empty files and with correct solutions |
| Links between the notes | Checked automatically. Links to other websites aren't |

Prices, limits and names of models change every few months. The date at the end of each note says when it was last checked. If a number matters for a decision, look it up on the official page that's linked in the note.

## Found a mistake?

At the end of every note, there's a link **Report a mistake**. It opens a form on GitHub, for which you need a free account. One sentence is enough: what's wrong, and what did you expect? This is how the notes get better for the next person.
