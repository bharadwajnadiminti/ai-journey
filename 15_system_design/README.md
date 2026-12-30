# System design

**Subject 15 of 17** · [All subjects](../README.md)

Combines everything into complete systems.

## Topics

| Topic | Sub-topics | Exercises |
|---|---|---|
| [1. Building blocks](#topic-1-building-blocks) | 1 to 6 | [5 exercises](topic_01_building_blocks/exercises/tasks.md) |
| [2. AI system design](#topic-2-ai-system-design) | 7 to 11 | [5 exercises](topic_02_ai_system_design/exercises/tasks.md) |

## Topic 1: Building blocks

| Sub-topic | What's inside | First round |
|---|---|---|
| [1. A method for design questions](topic_01_building_blocks/01_design_method.md) | Requirements, estimates, interface, data, diagram, weak points | core |
| [2. Scaling and load balancing](topic_01_building_blocks/02_scaling_and_load_balancing.md) | Vertical, horizontal, stateless services, load balancers, CDNs | later |
| [3. Databases at scale](topic_01_building_blocks/03_databases_at_scale.md) | SQL or NoSQL, replication, sharding, CAP, consistency | later |
| [4. Caching strategies](topic_01_building_blocks/04_caching_strategies.md) | Where to cache, invalidation, eviction, stampedes | later |
| [5. Queues and events](topic_01_building_blocks/05_queues_and_events.md) | Decoupling, delivery guarantees, idempotency, back pressure | later |
| [6. Reliability](topic_01_building_blocks/06_reliability.md) | SLOs, timeouts, retries, circuit breakers, graceful degradation | later |

**Exercises:** [tasks for Building blocks](topic_01_building_blocks/exercises/tasks.md)

## Topic 2: AI system design

| Sub-topic | What's inside | First round |
|---|---|---|
| [7. Design: a support chatbot](topic_02_ai_system_design/07_design_chatbot.md) | Requirements, flow, memory, handover, cost, evaluation | core |
| [8. Design: enterprise search with permissions](topic_02_ai_system_design/08_design_enterprise_search.md) | Connectors, rights, freshness, hybrid search | core |
| [9. Design: a document processing pipeline](topic_02_ai_system_design/09_design_document_pipeline.md) | Extraction, validation, human review, throughput | later |
| [10. Design: an LLM inference platform](topic_02_ai_system_design/10_design_llm_inference.md) | Gateway, batching, routing, quotas, GPUs | later |
| [11. Design: a multi-tenant AI product](topic_02_ai_system_design/11_design_multi_tenant_ai_saas.md) | Isolation, plans and limits, billing, login | later |

**Exercises:** [tasks for AI system design](topic_02_ai_system_design/exercises/tasks.md)
