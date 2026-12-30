# Retrieval-augmented generation

**Subject 7 of 17** · [All subjects](../README.md)

Lets a model answer from your own documents.

## Topics

| Topic | Sub-topics | Exercises |
|---|---|---|
| [1. Search with meaning](#topic-1-search-with-meaning) | 1 to 4 | [5 exercises](topic_01_retrieval_basics/exercises/tasks.md) |
| [2. Better retrieval](#topic-2-better-retrieval) | 5 to 7 | [5 exercises](topic_02_better_retrieval/exercises/tasks.md) |
| [3. RAG in production](#topic-3-rag-in-production) | 8 to 11 | [5 exercises](topic_03_production_rag/exercises/tasks.md) |

## Topic 1: Search with meaning

| Sub-topic | What's inside | First round |
|---|---|---|
| [1. What RAG is and when to use it](topic_01_retrieval_basics/01_rag_overview.md) | The two pipelines, RAG or long context or fine-tuning, a first version in 40 lines | core |
| [2. Embeddings](topic_01_retrieval_basics/02_embeddings.md) | What a vector means, similarity, choosing a model, dimensions, limits | core |
| [3. Loading and chunking documents](topic_01_retrieval_basics/03_chunking.md) | PDFs, tables, chunk sizes, overlap, structure, metadata, parent and child chunks | core |
| [4. Vector databases](topic_01_retrieval_basics/04_vector_databases.md) | Exact and approximate search, HNSW, filters, pgvector, Qdrant, choosing one | core |

**Exercises:** [tasks for Search with meaning](topic_01_retrieval_basics/exercises/tasks.md)

## Topic 2: Better retrieval

| Sub-topic | What's inside | First round |
|---|---|---|
| [5. Hybrid search and reranking](topic_02_better_retrieval/05_hybrid_search_reranking.md) | BM25, combining results, cross-encoders, how many passages | core |
| [6. Query rewriting](topic_02_better_retrieval/06_query_transformation.md) | Follow-up questions, several queries, decomposition, HyDE, routing | later |
| [7. Prompts, sources and refusals](topic_02_better_retrieval/07_rag_answers.md) | The RAG prompt, citations, "I don't know", conflicts between documents | core |

**Exercises:** [tasks for Better retrieval](topic_02_better_retrieval/exercises/tasks.md)

## Topic 3: RAG in production

| Sub-topic | What's inside | First round |
|---|---|---|
| [8. RAG built without a framework](topic_03_production_rag/08_rag_from_scratch.md) | A complete small system with search, prompt, sources and tests | core |
| [9. RAG with LangChain and LlamaIndex](topic_03_production_rag/09_rag_frameworks.md) | What the frameworks offer, the same system again, when not to use them | later |
| [10. Permissions, updates and deletion](topic_03_production_rag/10_permission_aware_rag.md) | Document rights, tenants, keeping the index fresh, deleting data | later |
| [11. Advanced RAG](topic_03_production_rag/11_advanced_rag.md) | Contextual retrieval, GraphRAG, agentic RAG, text-to-SQL, documents as images | later |

**Exercises:** [tasks for RAG in production](topic_03_production_rag/exercises/tasks.md)
