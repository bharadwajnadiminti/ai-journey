# ai-journey

Notes for everyone who wants to become an AI Engineer: from the first line of Python to agents in production. In simple English, with diagrams, real examples, exercises and interview questions.

**New here? [Start here](START_HERE.md).** The page shows what an AI Engineer does, what you need, what it costs, and where to begin as a beginner, with experience in data, or as a developer.

This branch, `full-notes`, holds the notes for all 17 subjects, in the order in which they build on each other. The [`learning`](https://github.com/bharadwajnadiminti/ai-journey/tree/learning) branch is my own copy: it shows what I've finished and what I'm working on now.

**Contents:** [Start here](START_HERE.md) · [The order](#the-order) · [How it's built](#how-its-built) · [All subjects](#all-subjects) · [Projects](#projects) · [Running the code](#running-the-code) · [Resources](#resources)

## The order

Each subject uses what came before it. There are no dates and no deadlines: a topic is finished when its exercises work. **Core** is what you need for a complete first application, the rest is for a second round.

| # | Subject | Why it comes here | Sub-topics | Core |
|---|---|---|---|---|
| 1 | [Python basics](01_python_basics/README.md) | Every later subject is written in Python, so this comes first | 19 | 15 |
| 2 | [Git and the command line](02_git_and_command_line/README.md) | Used every day from here on, for every exercise and project | 8 | 6 |
| 3 | [Professional Python](03_professional_python/README.md) | Turns scripts into software that others can use and trust | 18 | 8 |
| 4 | [SQL and databases](04_sql_and_data/README.md) | The data of almost every application is in a database, and an AI feature reads and writes there too | 9 | 4 |
| 5 | [APIs with FastAPI](05_fastapi/README.md) | The way an AI feature reaches a website, an app or another team | 11 | 6 |
| 6 | [LLM engineering](06_llm_engineering/README.md) | The heart of the job, and the basis for RAG and agents | 13 | 10 |
| 7 | [Retrieval-augmented generation](07_rag/README.md) | Lets a model answer from your own documents | 11 | 7 |
| 8 | [Evals and observability](08_evals_and_observability/README.md) | Proves that an AI feature works, and shows when it stops working | 9 | 6 |
| 9 | [Agents and MCP](09_agents_and_mcp/README.md) | Easier to build safely once quality can be measured | 12 | 6 |
| 10 | [Authentication, authorisation and AI security](10_auth_and_ai_security/README.md) | Protects the applications built so far | 12 | 6 |
| 11 | [Docker and CI/CD](11_docker_and_cicd/README.md) | Packages the applications and tests every change automatically | 6 | 4 |
| 12 | [AWS for AI engineering](12_aws/README.md) | Now there are real applications to deploy | 43 | 14 |
| 13 | [Machine learning and deep learning](13_ml_and_deep_learning/README.md) | Explains what happens inside the models, needed for fine-tuning | 11 | 3 |
| 14 | [Fine-tuning and LLMOps](14_fine_tuning_and_llmops/README.md) | Builds directly on transformers and evals | 7 | 1 |
| 15 | [System design](15_system_design/README.md) | Combines everything into complete systems | 11 | 3 |
| 16 | [Interview preparation](16_interview_preparation/README.md) | Final revision with everything in place | 5 |  |

[Data structures and algorithms](17_dsa/README.md) (16 sub-topics) run alongside from the end of subject 1, one pattern at a time, because they need regular practice more than a fixed place.

## How it's built

```text
01_python_basics/                      a subject, in the order it should be learned
  README.md                            its topics and sub-topics
  topic_01_fundamentals/               a topic
    01_setup_and_variables.md          a sub-topic: explanation, diagrams, code, mistakes,
    02_numbers_and_strings.md          interview questions with answers, quick revision
    exercises/                         the exercises for the whole topic
      tasks.md                         task, hints and expected result
      ex1.py ... ex4.py, bonus.py      you write your answers here
      check.py                         tests them, for the Python and DSA topics
    solutions/                         worked solutions with comments, for the first topics
```

1. Read the sub-topics of a topic in order, and type the examples yourself.
2. Open `exercises/tasks.md` and write your code in the exercise files.
3. Test it with `python check.py 1`, or compare it with the expected result in `tasks.md`.
4. When the exercises work, go to the next topic.

[Start here](START_HERE.md#how-to-work-with-a-topic) says more about this, and also [what was tested and what wasn't](START_HERE.md#what-was-tested-and-what-wasnt).

## All subjects

The notes with **core** behind them are for the first round.

### 1. Python basics

<details>
<summary>5 topics, 19 sub-topics</summary>

**Topic 1: Fundamentals**

- [1. Setup and variables](01_python_basics/topic_01_fundamentals/01_setup_and_variables.md) · **core**
- [2. Numbers and strings](01_python_basics/topic_01_fundamentals/02_numbers_and_strings.md) · **core**
- [3. Lists and copies](01_python_basics/topic_01_fundamentals/03_lists_and_copies.md) · **core**
- [4. Conditions and loops](01_python_basics/topic_01_fundamentals/04_conditions_and_loops.md) · **core**
- [5. Dicts, tuples and sets](01_python_basics/topic_01_fundamentals/05_dicts_tuples_sets.md) · **core**
- [Exercises](01_python_basics/topic_01_fundamentals/exercises/tasks.md)

**Topic 2: Functions and modules**

- [6. Functions and arguments](01_python_basics/topic_02_functions_and_modules/06_functions_and_arguments.md) · **core**
- [7. Scope, lambda and functions as values](01_python_basics/topic_02_functions_and_modules/07_scope_and_lambda.md)
- [8. Modules and packages](01_python_basics/topic_02_functions_and_modules/08_modules_and_packages.md) · **core**
- [Exercises](01_python_basics/topic_02_functions_and_modules/exercises/tasks.md)

**Topic 3: Data and errors**

- [9. Comprehensions](01_python_basics/topic_03_data_and_errors/09_comprehensions.md) · **core**
- [10. Exceptions](01_python_basics/topic_03_data_and_errors/10_exceptions.md) · **core**
- [11. Files and paths](01_python_basics/topic_03_data_and_errors/11_files_and_paths.md) · **core**
- [12. JSON and JSONL](01_python_basics/topic_03_data_and_errors/12_json_and_jsonl.md) · **core**
- [Exercises](01_python_basics/topic_03_data_and_errors/exercises/tasks.md)

**Topic 4: Object-oriented programming**

- [13. Classes and objects](01_python_basics/topic_04_oop/13_classes_and_objects.md) · **core**
- [14. Dataclasses](01_python_basics/topic_04_oop/14_dataclasses.md) · **core**
- [15. Inheritance and composition](01_python_basics/topic_04_oop/15_inheritance_and_composition.md)
- [16. Dunder methods](01_python_basics/topic_04_oop/16_dunder_methods.md)
- [17. Class methods, static methods and the MRO](01_python_basics/topic_04_oop/17_class_static_methods_mro.md)
- [Exercises](01_python_basics/topic_04_oop/exercises/tasks.md)

**Topic 5: Environments and debugging**

- [18. Environments, uv and logging](01_python_basics/topic_05_environments_and_debugging/18_environments_uv_logging.md) · **core**
- [19. Debugging](01_python_basics/topic_05_environments_and_debugging/19_debugging.md) · **core**
- [Exercises](01_python_basics/topic_05_environments_and_debugging/exercises/tasks.md)

</details>

### 2. Git and the command line

<details>
<summary>3 topics, 8 sub-topics</summary>

**Topic 1: Command line and Git basics**

- [1. Command line basics](02_git_and_command_line/topic_01_command_line_and_git_basics/01_command_line_basics.md) · **core**
- [2. Git basics](02_git_and_command_line/topic_01_command_line_and_git_basics/02_git_basics.md) · **core**
- [3. Undoing changes safely](02_git_and_command_line/topic_01_command_line_and_git_basics/03_undoing_changes.md) · **core**
- [Exercises](02_git_and_command_line/topic_01_command_line_and_git_basics/exercises/tasks.md)

**Topic 2: Branches and GitHub**

- [4. Branches and merging](02_git_and_command_line/topic_02_branches_and_github/04_branches_and_merging.md) · **core**
- [5. Remotes and pull requests](02_git_and_command_line/topic_02_branches_and_github/05_remotes_and_pull_requests.md) · **core**
- [6. Merge conflicts and rebase](02_git_and_command_line/topic_02_branches_and_github/06_conflicts_and_rebase.md)
- [Exercises](02_git_and_command_line/topic_02_branches_and_github/exercises/tasks.md)

**Topic 3: Working like a team**

- [7. Good commits and code review](02_git_and_command_line/topic_03_working_like_a_team/07_commits_and_code_review.md)
- [8. Working with coding agents](02_git_and_command_line/topic_03_working_like_a_team/08_coding_agents.md) · **core**
- [Exercises](02_git_and_command_line/topic_03_working_like_a_team/exercises/tasks.md)

</details>

### 3. Professional Python

<details>
<summary>5 topics, 18 sub-topics</summary>

**Topic 1: Advanced Python**

- [1. Iterators and generators](03_professional_python/topic_01_advanced_python/01_iterators_and_generators.md) · **core**
- [2. Decorators](03_professional_python/topic_01_advanced_python/02_decorators.md)
- [3. Context managers](03_professional_python/topic_01_advanced_python/03_context_managers.md)
- [4. Type hints](03_professional_python/topic_01_advanced_python/04_type_hints.md) · **core**
- [Exercises](03_professional_python/topic_01_advanced_python/exercises/tasks.md)

**Topic 2: Standard library**

- [5. collections, itertools and functools](03_professional_python/topic_02_standard_library/05_collections_itertools_functools.md)
- [6. Regular expressions](03_professional_python/topic_02_standard_library/06_regular_expressions.md)
- [7. Dates and time zones](03_professional_python/topic_02_standard_library/07_dates_and_time_zones.md)
- [Exercises](03_professional_python/topic_02_standard_library/exercises/tasks.md)

**Topic 3: Testing, validation and design**

- [8. Testing with pytest](03_professional_python/topic_03_testing_and_design/08_pytest.md) · **core**
- [9. Pydantic](03_professional_python/topic_03_testing_and_design/09_pydantic.md) · **core**
- [10. HTTP with httpx](03_professional_python/topic_03_testing_and_design/10_http_with_httpx.md) · **core**
- [11. Clean code and design patterns](03_professional_python/topic_03_testing_and_design/11_clean_code_and_design_patterns.md)
- [Exercises](03_professional_python/topic_03_testing_and_design/exercises/tasks.md)

**Topic 4: Performance and data**

- [12. async and await](03_professional_python/topic_04_performance_and_data/12_async.md) · **core**
- [13. Threads, processes and the GIL](03_professional_python/topic_04_performance_and_data/13_threads_processes_gil.md)
- [14. Memory and speed](03_professional_python/topic_04_performance_and_data/14_memory_and_speed.md)
- [15. NumPy](03_professional_python/topic_04_performance_and_data/15_numpy.md) · **core**
- [16. Pandas](03_professional_python/topic_04_performance_and_data/16_pandas.md)
- [Exercises](03_professional_python/topic_04_performance_and_data/exercises/tasks.md)

**Topic 5: Project and interviews**

- [17. Mini project: an evaluation tool](03_professional_python/topic_05_python_project_and_interviews/17_mini_project.md) · **core**
- [18. Python interview preparation](03_professional_python/topic_05_python_project_and_interviews/18_interview_prep.md)
- [Exercises](03_professional_python/topic_05_python_project_and_interviews/exercises/tasks.md)

</details>

### 4. SQL and databases

<details>
<summary>3 topics, 9 sub-topics</summary>

**Topic 1: SQL for analysis**

- [0. SQL from zero](04_sql_and_data/topic_01_sql_queries/00_sql_from_zero.md) · **core**
- [1. Joins, grouping and subqueries](04_sql_and_data/topic_01_sql_queries/01_joins_and_grouping.md) · **core**
- [2. CTEs and window functions](04_sql_and_data/topic_01_sql_queries/02_ctes_and_window_functions.md)
- [Exercises](04_sql_and_data/topic_01_sql_queries/exercises/tasks.md)

**Topic 2: PostgreSQL for applications**

- [3. Tables, keys and constraints](04_sql_and_data/topic_02_postgres_for_applications/03_tables_keys_constraints.md) · **core**
- [4. Indexes and query plans](04_sql_and_data/topic_02_postgres_for_applications/04_indexes_and_query_plans.md)
- [5. Transactions and locks](04_sql_and_data/topic_02_postgres_for_applications/05_transactions_and_locks.md)
- [6. PostgreSQL from Python](04_sql_and_data/topic_02_postgres_for_applications/06_postgres_from_python.md) · **core**
- [7. JSONB and pgvector](04_sql_and_data/topic_02_postgres_for_applications/07_jsonb_and_pgvector.md) · **core**
- [Exercises](04_sql_and_data/topic_02_postgres_for_applications/exercises/tasks.md)

**Topic 3: Data pipelines**

- [8. ETL pipelines](04_sql_and_data/topic_03_data_pipelines/08_etl_pipelines.md)
- [9. Spark, Kafka and NoSQL](04_sql_and_data/topic_03_data_pipelines/09_spark_kafka_nosql.md)
- [Exercises](04_sql_and_data/topic_03_data_pipelines/exercises/tasks.md)

</details>

### 5. APIs with FastAPI

<details>
<summary>3 topics, 11 sub-topics</summary>

**Topic 1: HTTP and FastAPI basics**

- [1. HTTP methods and status codes](05_fastapi/topic_01_http_and_rest/01_http_methods_and_status_codes.md) · **core**
- [2. REST design](05_fastapi/topic_01_http_and_rest/02_rest_design.md)
- [3. First FastAPI application](05_fastapi/topic_01_http_and_rest/03_fastapi_first_app.md) · **core**
- [4. Request and response models](05_fastapi/topic_01_http_and_rest/04_request_and_response_models.md) · **core**
- [Exercises](05_fastapi/topic_01_http_and_rest/exercises/tasks.md)

**Topic 2: Structure, data and tests**

- [5. Dependencies and project structure](05_fastapi/topic_02_structure_and_data/05_dependencies_and_structure.md) · **core**
- [6. Database and pagination](05_fastapi/topic_02_structure_and_data/06_database_and_pagination.md)
- [7. Testing APIs](05_fastapi/topic_02_structure_and_data/07_testing_apis.md) · **core**
- [Exercises](05_fastapi/topic_02_structure_and_data/exercises/tasks.md)

**Topic 3: Patterns for AI APIs**

- [8. async endpoints and streaming](05_fastapi/topic_03_ai_api_patterns/08_async_and_streaming.md) · **core**
- [9. Background jobs and queues](05_fastapi/topic_03_ai_api_patterns/09_background_jobs_and_queues.md)
- [10. Caching with Redis](05_fastapi/topic_03_ai_api_patterns/10_redis_caching.md)
- [11. Services and production](05_fastapi/topic_03_ai_api_patterns/11_services_and_production.md)
- [Exercises](05_fastapi/topic_03_ai_api_patterns/exercises/tasks.md)

</details>

### 6. LLM engineering

<details>
<summary>3 topics, 13 sub-topics</summary>

**Topic 1: How LLMs work and first calls**

- [1. How LLMs work](06_llm_engineering/topic_01_llm_foundations/01_how_llms_work.md) · **core**
- [2. Calling LLM APIs](06_llm_engineering/topic_01_llm_foundations/02_calling_llm_apis.md) · **core**
- [3. Tokens, cost and latency](06_llm_engineering/topic_01_llm_foundations/03_tokens_cost_latency.md) · **core**
- [Exercises](06_llm_engineering/topic_01_llm_foundations/exercises/tasks.md)

**Topic 2: Prompts, context and output**

- [4. Prompting](06_llm_engineering/topic_02_prompts_and_context/04_prompting.md) · **core**
- [5. Context engineering](06_llm_engineering/topic_02_prompts_and_context/05_context_engineering.md) · **core**
- [6. Structured output](06_llm_engineering/topic_02_prompts_and_context/06_structured_output.md) · **core**
- [7. Tool calling](06_llm_engineering/topic_02_prompts_and_context/07_tool_calling.md) · **core**
- [Exercises](06_llm_engineering/topic_02_prompts_and_context/exercises/tasks.md)

**Topic 3: Building LLM applications**

- [8. Reliability and errors](06_llm_engineering/topic_03_llm_applications/08_reliability_and_errors.md) · **core**
- [9. Caching and model routing](06_llm_engineering/topic_03_llm_applications/09_caching_and_model_routing.md)
- [10. Images, PDFs and audio](06_llm_engineering/topic_03_llm_applications/10_multimodal_input.md)
- [11. Open models](06_llm_engineering/topic_03_llm_applications/11_open_models.md)
- [12. A first LLM application with simple evals](06_llm_engineering/topic_03_llm_applications/12_first_llm_app_and_evals.md) · **core**
- [13. A chat page with Streamlit](06_llm_engineering/topic_03_llm_applications/13_streamlit_chat.md) · **core**
- [Exercises](06_llm_engineering/topic_03_llm_applications/exercises/tasks.md)

</details>

### 7. Retrieval-augmented generation

<details>
<summary>3 topics, 11 sub-topics</summary>

**Topic 1: Search with meaning**

- [1. What RAG is and when to use it](07_rag/topic_01_retrieval_basics/01_rag_overview.md) · **core**
- [2. Embeddings](07_rag/topic_01_retrieval_basics/02_embeddings.md) · **core**
- [3. Loading and chunking documents](07_rag/topic_01_retrieval_basics/03_chunking.md) · **core**
- [4. Vector databases](07_rag/topic_01_retrieval_basics/04_vector_databases.md) · **core**
- [Exercises](07_rag/topic_01_retrieval_basics/exercises/tasks.md)

**Topic 2: Better retrieval**

- [5. Hybrid search and reranking](07_rag/topic_02_better_retrieval/05_hybrid_search_reranking.md) · **core**
- [6. Query rewriting](07_rag/topic_02_better_retrieval/06_query_transformation.md)
- [7. Prompts, sources and refusals](07_rag/topic_02_better_retrieval/07_rag_answers.md) · **core**
- [Exercises](07_rag/topic_02_better_retrieval/exercises/tasks.md)

**Topic 3: RAG in production**

- [8. RAG built without a framework](07_rag/topic_03_production_rag/08_rag_from_scratch.md) · **core**
- [9. RAG with LangChain and LlamaIndex](07_rag/topic_03_production_rag/09_rag_frameworks.md)
- [10. Permissions, updates and deletion](07_rag/topic_03_production_rag/10_permission_aware_rag.md)
- [11. Advanced RAG](07_rag/topic_03_production_rag/11_advanced_rag.md)
- [Exercises](07_rag/topic_03_production_rag/exercises/tasks.md)

</details>

### 8. Evals and observability

<details>
<summary>3 topics, 9 sub-topics</summary>

**Topic 1: Measuring quality**

- [1. Why evals, and error analysis](08_evals_and_observability/topic_01_measuring_quality/01_why_evals.md) · **core**
- [2. Building evaluation datasets](08_evals_and_observability/topic_01_measuring_quality/02_eval_datasets.md) · **core**
- [3. Metrics and the statistics you need](08_evals_and_observability/topic_01_measuring_quality/03_metrics_and_statistics.md) · **core**
- [4. LLM as a judge](08_evals_and_observability/topic_01_measuring_quality/04_llm_as_judge.md) · **core**
- [Exercises](08_evals_and_observability/topic_01_measuring_quality/exercises/tasks.md)

**Topic 2: Evaluating RAG and agents**

- [5. Evaluating RAG](08_evals_and_observability/topic_02_evaluating_systems/05_rag_evaluation.md) · **core**
- [6. Evaluating agents](08_evals_and_observability/topic_02_evaluating_systems/06_agent_evaluation.md)
- [Exercises](08_evals_and_observability/topic_02_evaluating_systems/exercises/tasks.md)

**Topic 3: Evals in production**

- [7. Evals in CI](08_evals_and_observability/topic_03_evals_in_production/07_evals_in_ci.md)
- [8. Tracing and monitoring](08_evals_and_observability/topic_03_evals_in_production/08_tracing_and_monitoring.md) · **core**
- [9. A/B tests and user feedback](08_evals_and_observability/topic_03_evals_in_production/09_ab_tests_and_feedback.md)
- [Exercises](08_evals_and_observability/topic_03_evals_in_production/exercises/tasks.md)

</details>

### 9. Agents and MCP

<details>
<summary>3 topics, 12 sub-topics</summary>

**Topic 1: Agent foundations**

- [1. Agents and workflows](09_agents_and_mcp/topic_01_agent_foundations/01_what_agents_are.md) · **core**
- [2. An agent without a framework](09_agents_and_mcp/topic_01_agent_foundations/02_agent_from_scratch.md) · **core**
- [3. Designing good tools](09_agents_and_mcp/topic_01_agent_foundations/03_tools_design.md) · **core**
- [4. Memory and planning](09_agents_and_mcp/topic_01_agent_foundations/04_memory_and_planning.md)
- [Exercises](09_agents_and_mcp/topic_01_agent_foundations/exercises/tasks.md)

**Topic 2: LangGraph and several agents**

- [5. LangGraph basics](09_agents_and_mcp/topic_02_langgraph_and_multi_agent/05_langgraph_basics.md) · **core**
- [6. Human approval and guardrails](09_agents_and_mcp/topic_02_langgraph_and_multi_agent/06_human_in_the_loop.md) · **core**
- [7. Several agents](09_agents_and_mcp/topic_02_langgraph_and_multi_agent/07_multi_agent.md)
- [Exercises](09_agents_and_mcp/topic_02_langgraph_and_multi_agent/exercises/tasks.md)

**Topic 3: MCP, skills and production**

- [8. Model Context Protocol](09_agents_and_mcp/topic_03_mcp_and_production/08_mcp.md) · **core**
- [9. MCP servers with login and safety](09_agents_and_mcp/topic_03_mcp_and_production/09_mcp_security.md)
- [10. Agent Skills](09_agents_and_mcp/topic_03_mcp_and_production/10_agent_skills.md)
- [11. Coding agents in depth](09_agents_and_mcp/topic_03_mcp_and_production/11_coding_agents_in_depth.md)
- [12. Agents in production](09_agents_and_mcp/topic_03_mcp_and_production/12_agents_in_production.md)
- [Exercises](09_agents_and_mcp/topic_03_mcp_and_production/exercises/tasks.md)

</details>

### 10. Authentication, authorisation and AI security

<details>
<summary>3 topics, 12 sub-topics</summary>

**Topic 1: Authentication: who are you?**

- [1. Authentication and authorisation basics](10_auth_and_ai_security/topic_01_authentication/01_auth_basics.md) · **core**
- [2. Passwords, sessions and cookies](10_auth_and_ai_security/topic_01_authentication/02_passwords_sessions_cookies.md)
- [3. API keys](10_auth_and_ai_security/topic_01_authentication/03_api_keys.md) · **core**
- [4. JWT access and refresh tokens](10_auth_and_ai_security/topic_01_authentication/04_jwt.md) · **core**
- [5. OAuth 2.0, OpenID Connect and SSO](10_auth_and_ai_security/topic_01_authentication/05_oauth_and_oidc.md)
- [Exercises](10_auth_and_ai_security/topic_01_authentication/exercises/tasks.md)

**Topic 2: Authorisation: what may you do?**

- [6. Roles, attributes and scopes](10_auth_and_ai_security/topic_02_authorization/06_rbac_abac_scopes.md) · **core**
- [7. Separating customers](10_auth_and_ai_security/topic_02_authorization/07_multi_tenant_isolation.md)
- [8. Login and roles in FastAPI](10_auth_and_ai_security/topic_02_authorization/08_fastapi_auth_project.md)
- [Exercises](10_auth_and_ai_security/topic_02_authorization/exercises/tasks.md)

**Topic 3: API and AI security**

- [9. API security and OWASP](10_auth_and_ai_security/topic_03_api_and_ai_security/09_api_security.md)
- [10. Managing secrets](10_auth_and_ai_security/topic_03_api_and_ai_security/10_secrets_management.md) · **core**
- [11. Prompt injection and AI risks](10_auth_and_ai_security/topic_03_api_and_ai_security/11_prompt_injection.md) · **core**
- [12. Personal data, budgets and audit logs](10_auth_and_ai_security/topic_03_api_and_ai_security/12_privacy_and_audit.md)
- [Exercises](10_auth_and_ai_security/topic_03_api_and_ai_security/exercises/tasks.md)

</details>

### 11. Docker and CI/CD

<details>
<summary>2 topics, 6 sub-topics</summary>

**Topic 1: Docker**

- [1. Containers and images](11_docker_and_cicd/topic_01_docker/01_docker_basics.md) · **core**
- [2. A good Dockerfile for an AI application](11_docker_and_cicd/topic_01_docker/02_dockerfile_for_ai_apps.md) · **core**
- [3. Docker Compose](11_docker_and_cicd/topic_01_docker/03_docker_compose.md) · **core**
- [Exercises](11_docker_and_cicd/topic_01_docker/exercises/tasks.md)

**Topic 2: CI/CD and Kubernetes**

- [4. CI with GitHub Actions](11_docker_and_cicd/topic_02_cicd_and_kubernetes/04_github_actions.md) · **core**
- [5. Deployment and releases](11_docker_and_cicd/topic_02_cicd_and_kubernetes/05_deployment_strategies.md)
- [6. Kubernetes concepts](11_docker_and_cicd/topic_02_cicd_and_kubernetes/06_kubernetes_concepts.md)
- [Exercises](11_docker_and_cicd/topic_02_cicd_and_kubernetes/exercises/tasks.md)

</details>

### 12. AWS for AI engineering

<details>
<summary>9 topics, 43 sub-topics</summary>

**Topic 1: Foundations and access**

- [0. Set up your AWS account](12_aws/topic_01_foundations_and_iam/00_set_up_aws.md) · **core**
- [1. AWS Global Infrastructure: Regions, Availability Zones and Edge Locations](12_aws/topic_01_foundations_and_iam/01_global_infrastructure.md) · **core**
- [2. IAM: Users, Roles, Policies and Permissions](12_aws/topic_01_foundations_and_iam/02_iam_fundamentals.md) · **core**
- [3. Identity-Based vs Resource-Based Policies](12_aws/topic_01_foundations_and_iam/03_iam_policy_types.md)
- [Exercises](12_aws/topic_01_foundations_and_iam/exercises/tasks.md)

**Topic 2: Storage, compute and network**

- [4. Amazon S3](12_aws/topic_02_storage_compute_network/04_amazon_s3.md) · **core**
- [5. Amazon EC2](12_aws/topic_02_storage_compute_network/05_amazon_ec2.md)
- [6. Amazon VPC](12_aws/topic_02_storage_compute_network/06_amazon_vpc.md) · **core**
- [7. AWS Security Groups](12_aws/topic_02_storage_compute_network/07_security_groups.md) · **core**
- [8. AWS Secrets Manager](12_aws/topic_02_storage_compute_network/08_secrets_manager.md) · **core**
- [9. AWS KMS](12_aws/topic_02_storage_compute_network/09_aws_kms.md)
- [Exercises](12_aws/topic_02_storage_compute_network/exercises/tasks.md)

**Topic 3: Serverless applications**

- [10. AWS Lambda](12_aws/topic_03_serverless_applications/10_lambda.md) · **core**
- [11. Amazon API Gateway](12_aws/topic_03_serverless_applications/11_api_gateway.md) · **core**
- [12. Amazon DynamoDB](12_aws/topic_03_serverless_applications/12_dynamodb.md)
- [13. Amazon SQS, SNS and EventBridge](12_aws/topic_03_serverless_applications/13_messaging_events.md)
- [14. AWS Step Functions and AWS AppConfig](12_aws/topic_03_serverless_applications/14_step_functions_appconfig.md)
- [Exercises](12_aws/topic_03_serverless_applications/exercises/tasks.md)

**Topic 4: Amazon Bedrock**

- [15. Amazon Bedrock Architecture and Foundation Models](12_aws/topic_04_bedrock/15_bedrock_architecture.md) · **core**
- [16. Bedrock Model Access and APIs: Converse API and InvokeModel API](12_aws/topic_04_bedrock/16_bedrock_apis.md) · **core**
- [17. Amazon Titan Embeddings](12_aws/topic_04_bedrock/17_bedrock_embeddings.md)
- [18. Bedrock Knowledge Bases](12_aws/topic_04_bedrock/18_bedrock_knowledge_bases.md) · **core**
- [19. Bedrock Agents](12_aws/topic_04_bedrock/19_bedrock_agents.md)
- [20. Bedrock Guardrails](12_aws/topic_04_bedrock/20_bedrock_guardrails.md)
- [21. Model Evaluation and Fine-tuning](12_aws/topic_04_bedrock/21_model_evaluation_finetuning.md)
- [Exercises](12_aws/topic_04_bedrock/exercises/tasks.md)

**Topic 5: Vector databases and RAG on AWS**

- [22. Amazon OpenSearch and Vector Engine](12_aws/topic_05_vector_databases_and_rag/22_opensearch_vector_engine.md)
- [23. Aurora PostgreSQL and pgvector](12_aws/topic_05_vector_databases_and_rag/23_aurora_pgvector.md)
- [24. Embeddings, Semantic Search, Hybrid Search and Reranking](12_aws/topic_05_vector_databases_and_rag/24_retrieval_techniques.md)
- [25. Production RAG Architecture](12_aws/topic_05_vector_databases_and_rag/25_production_rag_aws.md)
- [Exercises](12_aws/topic_05_vector_databases_and_rag/exercises/tasks.md)

**Topic 6: Containers on AWS**

- [26. Docker and Amazon ECR](12_aws/topic_06_containers_on_aws/26_docker_ecr.md) · **core**
- [27. Amazon ECS and AWS Fargate](12_aws/topic_06_containers_on_aws/27_ecs_fargate.md) · **core**
- [28. Amazon EKS](12_aws/topic_06_containers_on_aws/28_eks.md)
- [29. Application Load Balancer and Auto Scaling](12_aws/topic_06_containers_on_aws/29_load_balancing_scaling.md)
- [Exercises](12_aws/topic_06_containers_on_aws/exercises/tasks.md)

**Topic 7: Amazon SageMaker AI**

- [30. Amazon SageMaker AI and SageMaker Studio](12_aws/topic_07_sagemaker/30_sagemaker_overview.md)
- [31. Training Jobs, Processing Jobs, Model Deployment and Inference](12_aws/topic_07_sagemaker/31_sagemaker_workloads.md)
- [32. Model Monitoring and SageMaker Pipelines](12_aws/topic_07_sagemaker/32_sagemaker_operations.md)
- [Exercises](12_aws/topic_07_sagemaker/exercises/tasks.md)

**Topic 8: Monitoring, security and cost**

- [33. Amazon CloudWatch, AWS CloudTrail and AWS X-Ray](12_aws/topic_08_monitoring_and_security/33_observability_aws.md) · **core**
- [34. IAM Security Best Practices, KMS Encryption and AWS WAF](12_aws/topic_08_monitoring_and_security/34_security_hardening.md)
- [35. LLM Observability, Logging and Monitoring](12_aws/topic_08_monitoring_and_security/35_llm_observability_aws.md)
- [36. Cost Optimisation, Fault Tolerance and Resilience](12_aws/topic_08_monitoring_and_security/36_cost_resilience.md)
- [Exercises](12_aws/topic_08_monitoring_and_security/exercises/tasks.md)

**Topic 9: Production AI architecture**

- [37. Enterprise RAG Architecture](12_aws/topic_09_production_architecture/37_enterprise_rag_architecture.md)
- [38. Scalable LLM Applications and AI Agent Deployment](12_aws/topic_09_production_architecture/38_scalable_llm_agents.md)
- [39. Multi-Tenant AI Applications and Asynchronous Processing](12_aws/topic_09_production_architecture/39_multitenancy_async.md)
- [40. Authentication, Authorisation and CI/CD for AI Applications](12_aws/topic_09_production_architecture/40_auth_cicd_aws.md)
- [41. Infrastructure as Code, High Availability and Disaster Recovery](12_aws/topic_09_production_architecture/41_iac_ha_dr.md)
- [42. Enterprise AI System Design Capstone](12_aws/topic_09_production_architecture/42_enterprise_ai_capstone.md)
- [43. Azure and Google Cloud, If You Know AWS](12_aws/topic_09_production_architecture/43_azure_and_google_cloud.md)
- [Exercises](12_aws/topic_09_production_architecture/exercises/tasks.md)

</details>

### 13. Machine learning and deep learning

<details>
<summary>3 topics, 11 sub-topics</summary>

**Topic 1: Machine learning foundations**

- [1. The machine learning workflow](13_ml_and_deep_learning/topic_01_ml_foundations/01_ml_workflow.md) · **core**
- [2. Linear and logistic regression](13_ml_and_deep_learning/topic_01_ml_foundations/02_linear_models.md)
- [3. Decision trees, forests and XGBoost](13_ml_and_deep_learning/topic_01_ml_foundations/03_trees_and_boosting.md)
- [4. Metrics and validation](13_ml_and_deep_learning/topic_01_ml_foundations/04_ml_metrics.md) · **core**
- [5. Clustering and dimension reduction](13_ml_and_deep_learning/topic_01_ml_foundations/05_unsupervised_learning.md)
- [Exercises](13_ml_and_deep_learning/topic_01_ml_foundations/exercises/tasks.md)

**Topic 2: Deep learning with PyTorch**

- [6. Neural networks](13_ml_and_deep_learning/topic_02_deep_learning/06_neural_networks.md)
- [7. PyTorch and the training loop](13_ml_and_deep_learning/topic_02_deep_learning/07_pytorch_training_loop.md)
- [8. Training well](13_ml_and_deep_learning/topic_02_deep_learning/08_training_well.md)
- [Exercises](13_ml_and_deep_learning/topic_02_deep_learning/exercises/tasks.md)

**Topic 3: Transformers**

- [9. Attention and transformers](13_ml_and_deep_learning/topic_03_transformers/09_attention_and_transformers.md) · **core**
- [10. Tokenizers and generation](13_ml_and_deep_learning/topic_03_transformers/10_tokenizers_and_generation.md)
- [11. Hugging Face basics](13_ml_and_deep_learning/topic_03_transformers/11_hugging_face_basics.md)
- [Exercises](13_ml_and_deep_learning/topic_03_transformers/exercises/tasks.md)

</details>

### 14. Fine-tuning and LLMOps

<details>
<summary>2 topics, 7 sub-topics</summary>

**Topic 1: Fine-tuning**

- [1. Fine-tuning, RAG or a better prompt](14_fine_tuning_and_llmops/topic_01_fine_tuning/01_when_to_fine_tune.md) · **core**
- [2. Preparing training data](14_fine_tuning_and_llmops/topic_01_fine_tuning/02_training_data.md)
- [3. LoRA and QLoRA](14_fine_tuning_and_llmops/topic_01_fine_tuning/03_lora_and_qlora.md)
- [4. Preference tuning and distillation](14_fine_tuning_and_llmops/topic_01_fine_tuning/04_alignment_and_distillation.md)
- [Exercises](14_fine_tuning_and_llmops/topic_01_fine_tuning/exercises/tasks.md)

**Topic 2: LLMOps**

- [5. Quantization](14_fine_tuning_and_llmops/topic_02_llmops/05_quantization.md)
- [6. Serving models with vLLM](14_fine_tuning_and_llmops/topic_02_llmops/06_serving_with_vllm.md)
- [7. The LLMOps lifecycle](14_fine_tuning_and_llmops/topic_02_llmops/07_llmops_lifecycle.md)
- [Exercises](14_fine_tuning_and_llmops/topic_02_llmops/exercises/tasks.md)

</details>

### 15. System design

<details>
<summary>2 topics, 11 sub-topics</summary>

**Topic 1: Building blocks**

- [1. A method for design questions](15_system_design/topic_01_building_blocks/01_design_method.md) · **core**
- [2. Scaling and load balancing](15_system_design/topic_01_building_blocks/02_scaling_and_load_balancing.md)
- [3. Databases at scale](15_system_design/topic_01_building_blocks/03_databases_at_scale.md)
- [4. Caching strategies](15_system_design/topic_01_building_blocks/04_caching_strategies.md)
- [5. Queues and events](15_system_design/topic_01_building_blocks/05_queues_and_events.md)
- [6. Reliability](15_system_design/topic_01_building_blocks/06_reliability.md)
- [Exercises](15_system_design/topic_01_building_blocks/exercises/tasks.md)

**Topic 2: AI system design**

- [7. Design: a support chatbot](15_system_design/topic_02_ai_system_design/07_design_chatbot.md) · **core**
- [8. Design: enterprise search with permissions](15_system_design/topic_02_ai_system_design/08_design_enterprise_search.md) · **core**
- [9. Design: a document processing pipeline](15_system_design/topic_02_ai_system_design/09_design_document_pipeline.md)
- [10. Design: an LLM inference platform](15_system_design/topic_02_ai_system_design/10_design_llm_inference.md)
- [11. Design: a multi-tenant AI product](15_system_design/topic_02_ai_system_design/11_design_multi_tenant_ai_saas.md)
- [Exercises](15_system_design/topic_02_ai_system_design/exercises/tasks.md)

</details>

### 16. Interview preparation

<details>
<summary>1 topics, 5 sub-topics</summary>

**Topic 1: Preparing for interviews**

- [1. How AI Engineer interviews work](16_interview_preparation/topic_01_interview_topics/01_ai_engineer_interviews.md)
- [2. Question bank: LLMs, RAG, agents and evals](16_interview_preparation/topic_01_interview_topics/02_ai_question_bank.md)
- [3. Question bank: backend, data and cloud](16_interview_preparation/topic_01_interview_topics/03_backend_question_bank.md)
- [4. Talking about projects and behaviour](16_interview_preparation/topic_01_interview_topics/04_project_and_behavioural.md)
- [5. Product thinking for AI Engineers](16_interview_preparation/topic_01_interview_topics/05_product_thinking.md)
- [Exercises](16_interview_preparation/topic_01_interview_topics/exercises/tasks.md)

</details>

### 17. Data structures and algorithms

<details>
<summary>6 topics, 16 sub-topics</summary>

**Topic 1: Big-O, arrays and hashing**

- [1. Solving problems and Big-O](17_dsa/topic_01_arrays_and_hashing/01_problem_solving_and_big_o.md) · **core**
- [2. Arrays and hashing](17_dsa/topic_01_arrays_and_hashing/02_arrays_and_hashing.md) · **core**
- [Exercises](17_dsa/topic_01_arrays_and_hashing/exercises/tasks.md)

**Topic 2: Pointers, windows, stacks and search**

- [3. Two pointers](17_dsa/topic_02_pointers_windows_stacks/03_two_pointers.md)
- [4. Sliding window](17_dsa/topic_02_pointers_windows_stacks/04_sliding_window.md)
- [5. Stacks](17_dsa/topic_02_pointers_windows_stacks/05_stacks.md)
- [6. Binary search](17_dsa/topic_02_pointers_windows_stacks/06_binary_search.md)
- [Exercises](17_dsa/topic_02_pointers_windows_stacks/exercises/tasks.md)

**Topic 3: Linked lists and recursion**

- [7. Linked lists](17_dsa/topic_03_linked_lists_and_recursion/07_linked_lists.md)
- [8. Recursion](17_dsa/topic_03_linked_lists_and_recursion/08_recursion.md)
- [Exercises](17_dsa/topic_03_linked_lists_and_recursion/exercises/tasks.md)

**Topic 4: Trees, tries and heaps**

- [9. Trees, BFS and DFS](17_dsa/topic_04_trees_and_heaps/09_trees.md)
- [10. Tries](17_dsa/topic_04_trees_and_heaps/10_tries.md)
- [11. Heaps](17_dsa/topic_04_trees_and_heaps/11_heaps.md)
- [Exercises](17_dsa/topic_04_trees_and_heaps/exercises/tasks.md)

**Topic 5: Backtracking and graphs**

- [12. Backtracking](17_dsa/topic_05_backtracking_and_graphs/12_backtracking.md)
- [13. Graphs](17_dsa/topic_05_backtracking_and_graphs/13_graphs.md)
- [Exercises](17_dsa/topic_05_backtracking_and_graphs/exercises/tasks.md)

**Topic 6: Dynamic programming and greedy**

- [14. Dynamic programming](17_dsa/topic_06_dynamic_programming_and_greedy/14_dynamic_programming.md)
- [15. Greedy and intervals](17_dsa/topic_06_dynamic_programming_and_greedy/15_greedy_and_intervals.md)
- [16. Math and bit manipulation](17_dsa/topic_06_dynamic_programming_and_greedy/16_math_and_bits.md)
- [Exercises](17_dsa/topic_06_dynamic_programming_and_greedy/exercises/tasks.md)

</details>

## Projects

| # | Project | After | What it is |
|---|---|---|---|
| 1 | Ask your documents | [Retrieval-augmented generation](07_rag/README.md) | A RAG application over real documents: hybrid search, sources and a refusal when nothing fits. It gets an evaluation dashboard in subject 8, and login with document rights in subject 10 |
| 2 | Data analyst agent | [Agents and MCP](09_agents_and_mcp/README.md) | An agent that turns a question into SQL, runs it with read-only rights, draws a chart and writes a summary, with a person approving risky steps |
| 3 | In production on AWS | [AWS for AI engineering](12_aws/README.md) | One of the two projects packaged, deployed, monitored and secured on AWS, with evals running before every release |

## Running the code

The notes use Python 3.13. Create one environment for the whole repo, in its main folder. On Windows, in PowerShell:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
```

On a Mac or on Linux:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
```

[Setup and variables](01_python_basics/topic_01_fundamentals/01_setup_and_variables.md) explains each step, and what to do if one doesn't work. From here on, all the commands are the same on every system. Run an exercise from inside its own `exercises` folder, so that imports and data files are found:

```shell
cd 01_python_basics/topic_01_fundamentals/exercises
python ex1.py
python check.py 1
```

The last line tests exercise 1. It's there for all the topics in Python basics, Professional Python, and Data structures and algorithms.

## Resources

| Area | Resource |
|---|---|
| Python | [Official Python tutorial](https://docs.python.org/3/tutorial/), [CS50's Introduction to Programming with Python](https://cs50.harvard.edu/python/) |
| Git | [Pro Git](https://git-scm.com/book/en/v2), [Learn Git Branching](https://learngitbranching.js.org/) |
| SQL | [PostgreSQL Exercises](https://pgexercises.com/) |
| FastAPI and login | [FastAPI tutorial](https://fastapi.tiangolo.com/tutorial/), [FastAPI security](https://fastapi.tiangolo.com/tutorial/security/), [OAuth 2.0](https://oauth.net/2/), [OWASP API Security Top 10](https://owasp.org/API-Security/) |
| Docker | [Docker: Get started](https://docs.docker.com/get-started/) |
| LLMs | [Anthropic prompt engineering tutorial](https://github.com/anthropics/prompt-eng-interactive-tutorial), [OpenAI Cookbook](https://developers.openai.com/cookbook), [Hugging Face LLM Course](https://huggingface.co/learn/llm-course) |
| Agents | [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), [Hugging Face Agents Course](https://huggingface.co/learn/agents-course), [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview), [Model Context Protocol](https://modelcontextprotocol.io/) |
| Evals and observability | [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents), [Ragas](https://docs.ragas.io/), [Langfuse](https://langfuse.com/docs) |
| Machine learning | [Neural Networks: Zero to Hero](https://karpathy.ai/zero-to-hero.html), [The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/) |
| Fine-tuning | [Hugging Face PEFT quicktour](https://huggingface.co/docs/peft/main/en/quicktour) |
| AWS | [AWS Skill Builder](https://skillbuilder.aws/) |
| System design | [System Design Primer](https://github.com/donnemartin/system-design-primer) |
| DSA | [NeetCode 150](https://neetcode.io/practice), [Tech Interview Handbook](https://www.techinterviewhandbook.org/) |
