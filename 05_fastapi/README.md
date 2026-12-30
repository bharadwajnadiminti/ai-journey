# APIs with FastAPI

**Subject 5 of 17** · [All subjects](../README.md)

The way an AI feature reaches a website, an app or another team.

## Topics

| Topic | Sub-topics | Exercises |
|---|---|---|
| [1. HTTP and FastAPI basics](#topic-1-http-and-fastapi-basics) | 1 to 4 | [5 exercises](topic_01_http_and_rest/exercises/tasks.md) |
| [2. Structure, data and tests](#topic-2-structure-data-and-tests) | 5 to 7 | [5 exercises](topic_02_structure_and_data/exercises/tasks.md) |
| [3. Patterns for AI APIs](#topic-3-patterns-for-ai-apis) | 8 to 11 | [5 exercises](topic_03_ai_api_patterns/exercises/tasks.md) |

## Topic 1: HTTP and FastAPI basics

| Sub-topic | What's inside | First round |
|---|---|---|
| [1. HTTP methods and status codes](topic_01_http_and_rest/01_http_methods_and_status_codes.md) | Request and response, headers, methods, idempotency, the status codes you need | core |
| [2. REST design](topic_01_http_and_rest/02_rest_design.md) | Resources and names, versions, error format, designing an API for an assistant | later |
| [3. First FastAPI application](topic_01_http_and_rest/03_fastapi_first_app.md) | Routes, path and query parameters, running with uvicorn, automatic docs | core |
| [4. Request and response models](topic_01_http_and_rest/04_request_and_response_models.md) | Pydantic in FastAPI, validation errors, response_model, different models for input and output | core |

**Exercises:** [tasks for HTTP and FastAPI basics](topic_01_http_and_rest/exercises/tasks.md)

## Topic 2: Structure, data and tests

| Sub-topic | What's inside | First round |
|---|---|---|
| [5. Dependencies and project structure](topic_02_structure_and_data/05_dependencies_and_structure.md) | `Depends`, routers, settings, lifespan, middleware, error handlers | core |
| [6. Database and pagination](topic_02_structure_and_data/06_database_and_pagination.md) | Sessions per request, CRUD, offset and cursor pagination | later |
| [7. Testing APIs](topic_02_structure_and_data/07_testing_apis.md) | TestClient, replacing dependencies, a fake model, testing errors | core |

**Exercises:** [tasks for Structure, data and tests](topic_02_structure_and_data/exercises/tasks.md)

## Topic 3: Patterns for AI APIs

| Sub-topic | What's inside | First round |
|---|---|---|
| [8. async endpoints and streaming](topic_03_ai_api_patterns/08_async_and_streaming.md) | `def` or `async def`, server-sent events, streaming a model answer | core |
| [9. Background jobs and queues](topic_03_ai_api_patterns/09_background_jobs_and_queues.md) | BackgroundTasks, job IDs, Redis queue, Celery, retries | later |
| [10. Caching with Redis](topic_03_ai_api_patterns/10_redis_caching.md) | Cache-aside, expiry, keys, caching answers and embeddings, rate limits | later |
| [11. Services and production](topic_03_ai_api_patterns/11_services_and_production.md) | Health checks, workers, timeouts, monolith and microservices, WebSockets | later |

**Exercises:** [tasks for Patterns for AI APIs](topic_03_ai_api_patterns/exercises/tasks.md)
