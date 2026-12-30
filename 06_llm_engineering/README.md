# LLM engineering

**Subject 6 of 17** · [All subjects](../README.md)

The heart of the job, and the basis for RAG and agents.

## Topics

| Topic | Sub-topics | Exercises |
|---|---|---|
| [1. How LLMs work and first calls](#topic-1-how-llms-work-and-first-calls) | 1 to 3 | [5 exercises](topic_01_llm_foundations/exercises/tasks.md) |
| [2. Prompts, context and output](#topic-2-prompts-context-and-output) | 4 to 7 | [5 exercises](topic_02_prompts_and_context/exercises/tasks.md) |
| [3. Building LLM applications](#topic-3-building-llm-applications) | 8 to 13 | [5 exercises](topic_03_llm_applications/exercises/tasks.md) |

## Topic 1: How LLMs work and first calls

| Sub-topic | What's inside | First round |
|---|---|---|
| [1. How LLMs work](topic_01_llm_foundations/01_how_llms_work.md) | Tokens, next-token prediction, training, context window, why models invent things | core |
| [2. Calling LLM APIs](topic_01_llm_foundations/02_calling_llm_apis.md) | Messages, roles, parameters, OpenAI, Claude and Gemini side by side, a common client | core |
| [3. Tokens, cost and latency](topic_01_llm_foundations/03_tokens_cost_latency.md) | Counting tokens, input and output prices, time to first token, a cost calculation | core |

**Exercises:** [tasks for How LLMs work and first calls](topic_01_llm_foundations/exercises/tasks.md)

## Topic 2: Prompts, context and output

| Sub-topic | What's inside | First round |
|---|---|---|
| [4. Prompting](topic_02_prompts_and_context/04_prompting.md) | Clear instructions, examples, roles, reasoning, step by step improvement, prompt versions | core |
| [5. Context engineering](topic_02_prompts_and_context/05_context_engineering.md) | Choosing what goes in the window, history, summaries, order, long context | core |
| [6. Structured output](topic_02_prompts_and_context/06_structured_output.md) | JSON schema, Pydantic, validation and repair, extraction from documents | core |
| [7. Tool calling](topic_02_prompts_and_context/07_tool_calling.md) | Describing tools, the loop, parallel calls, errors, safe tools | core |

**Exercises:** [tasks for Prompts, context and output](topic_02_prompts_and_context/exercises/tasks.md)

## Topic 3: Building LLM applications

| Sub-topic | What's inside | First round |
|---|---|---|
| [8. Reliability and errors](topic_03_llm_applications/08_reliability_and_errors.md) | Timeouts, retries, fallbacks, streaming errors, limits, idempotency | core |
| [9. Caching and model routing](topic_03_llm_applications/09_caching_and_model_routing.md) | Prompt caching, answer cache, semantic cache, small and large models, batch | later |
| [10. Images, PDFs and audio](topic_03_llm_applications/10_multimodal_input.md) | Vision input, documents, speech, when to use OCR | later |
| [11. Open models](topic_03_llm_applications/11_open_models.md) | Weights and licences, running a model locally, sizes and memory, hosted or own | later |
| [12. A first LLM application with simple evals](topic_03_llm_applications/12_first_llm_app_and_evals.md) | A support assistant end to end, a small test set, comparing two prompts | core |
| [13. A chat page with Streamlit](topic_03_llm_applications/13_streamlit_chat.md) | A page in Python for your testers, conversation, streaming, ratings, tests, login, and when it isn't enough | core |

**Exercises:** [tasks for Building LLM applications](topic_03_llm_applications/exercises/tasks.md)
