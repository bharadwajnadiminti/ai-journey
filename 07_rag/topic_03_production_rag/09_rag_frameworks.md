# 9: RAG with LangChain and LlamaIndex

**[Topic 3: RAG in production](../README.md#topic-3-rag-in-production)** · **Sub-topic 9 of 11** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [8: RAG built without a framework](08_rag_from_scratch.md) · **Next:** [10: Permissions, updates and deletion](10_permission_aware_rag.md)

---

## Overview

Frameworks such as LangChain and LlamaIndex offer ready-made building blocks for RAG: loaders for a hundred formats, splitters, connections to all vector databases, ready-made sequences. They save work and bring their own complexity. You've just built everything yourself, so now you can judge what they do for you.

**After this sub-topic you can**

- build the same system with LangChain and with LlamaIndex
- say what the central terms in both mean
- decide between a fixed sequence and an agent that searches
- name reasons for and against a framework
- keep your code independent of it as far as possible

**Why an AI Engineer needs it:** most job advertisements mention LangChain or LlamaIndex. And in many teams, you'll find an existing project with one of them. You should be able to read and change it, and know when you're better off without it.

Versions in these notes: LangChain 1.7, LlamaIndex 0.14 (December 2026). Both change quickly, and older articles often use classes that no longer exist.

## 1. The terms

| Idea | LangChain | LlamaIndex | In your own code |
|---|---|---|---|
| Document | `Document(page_content, metadata)` | `Document(text, metadata)` | file |
| Piece | `Document` | `Node` | `Chunk` |
| Divide | `TextSplitter` | `NodeParser` | `split_document` |
| Store | `VectorStore` | `VectorStoreIndex` | `Index` |
| Search | `Retriever` | `Retriever` | `search` |
| Search and answer | an agent or your own function | `QueryEngine` | `ask` |

LangChain is a general construction kit for LLM applications, and agents are its focus. LlamaIndex comes from the side of documents, and has more to offer for reading, dividing and searching.

## 2. With LangChain

```shell
uv add langchain langchain-text-splitters langchain-anthropic langchain-openai
```

So that this example runs without a key, the embedding is again a small stand-in:

```python
import math
import re
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_text_splitters import MarkdownHeaderTextSplitter

TEXT = """# Leave policy
## Annual leave
Every employee gets 24 days of paid leave per year.
## Interns
Interns get 12 days of paid leave per year.
## Receipts
Hand in receipts for expenses within 30 days."""

class ToyEmbeddings(Embeddings):
    groups = [["leave", "vacation", "holiday"], ["interns", "trainees"], ["receipts", "expenses"], ["employee", "employees"]]

    def embed_query(self, text: str) -> list[float]:
        words = re.findall(r"[a-z]+", text.lower())
        v = [sum(w in g for w in words) + 0.05 for g in self.groups]
        length = math.hypot(*v)
        return [x / length for x in v]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self.embed_query(t) for t in texts]

splitter = MarkdownHeaderTextSplitter([("#", "title"), ("##", "section")], strip_headers=False)
docs = splitter.split_text(TEXT)
store = InMemoryVectorStore(ToyEmbeddings())
store.add_documents(docs)

for doc, score in store.similarity_search_with_score("vacation for trainees", k=2):
    print(round(score, 2), doc.metadata, doc.page_content.splitlines()[-1])
```

```text
0.95 {'title': 'Leave policy', 'section': 'Interns'} Interns get 12 days of paid leave per year.
0.69 {'title': 'Leave policy', 'section': 'Annual leave'} Every employee gets 24 days of paid leave per year.
```

For a real project, you exchange two lines: `OpenAIEmbeddings(model="text-embedding-3-small")` instead of the toy, and for example `PGVector` or `QdrantVectorStore` instead of the memory. The rest stays. That's the greatest benefit.

## 3. A fixed sequence or an agent

There are two ways to connect the search with the model.

**Fixed sequence.** Always search, then always answer. One call, predictable, cheap:

```python
def format_docs(docs: list[Document]) -> str:
    return "\n\n".join(f"[{n}] {d.metadata['section']}: {d.page_content.splitlines()[-1]}" for n, d in enumerate(docs, start=1))

def answer(question: str, model) -> str:
    docs = store.similarity_search(question, k=2)
    messages = [{"role": "system", "content": "Answer only from the documents and give the number, for example [1].\n\n" + format_docs(docs)},
                {"role": "user", "content": question}]
    return model.invoke(messages).text
```

That's your own function, in which LangChain only provides the search and the model. For many applications, exactly this mixture is the best.

**An agent with a search tool.** The model decides whether, how often and what to search for:

```python
from langchain.agents import create_agent
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage
from langchain_core.tools import tool

@tool
def search_policies(query: str) -> str:
    """Searches the company policies. Use complete, specific questions. Returns numbered passages."""
    return format_docs(store.similarity_search(query, k=2))

class ScriptedModel(GenericFakeChatModel):                 # plays the model, for learning and for tests
    def bind_tools(self, tools, **kwargs):
        return self

scripted = ScriptedModel(messages=iter([
    AIMessage("", tool_calls=[{"name": "search_policies", "args": {"query": "vacation for trainees"}, "id": "1"}]),
    AIMessage("Interns get 12 days [1]."),
]))
agent = create_agent(scripted, tools=[search_policies],
                     system_prompt="Answer questions about company rules. Always search first, and give the numbers.")
result = agent.invoke({"messages": [{"role": "user", "content": "And how many do trainees get?"}]})
for message in result["messages"]:
    print(type(message).__name__, "|", (message.text or str(getattr(message, "tool_calls", ""))).splitlines()[0][:75])
```

```text
HumanMessage | And how many do trainees get?
AIMessage | [{'name': 'search_policies', 'args': {'query': 'vacation for trainees'}, 'i
ToolMessage | [1] Interns: Interns get 12 days of paid leave per year.
AIMessage | Interns get 12 days [1].
```

With a real model, you write `create_agent("anthropic:claude-opus-5-6", tools=[...])`. The loop behind it is the one you know from [Tool calling](../../06_llm_engineering/topic_02_prompts_and_context/07_tool_calling.md). LangChain builds it on LangGraph ([LangGraph basics](../../09_agents_and_mcp/topic_02_langgraph_and_multi_agent/05_langgraph_basics.md)).

| | Fixed sequence | Agent |
|---|---|---|
| Calls to the model | 1 (2 with rewriting) | 2 to 10 |
| Waiting time | Short, predictable | Longer, varying |
| Complicated questions with several searches | Weak | Good |
| Testing | Simple | More difficult |

Begin with the fixed sequence. Change to an agent if your evaluation shows many questions that need several searches.

```mermaid
flowchart LR
    subgraph F["fixed sequence"]
        A["question"] --> B["search"] --> C["answer"]
    end
    subgraph G["agent"]
        D["question"] --> E{"model"}
        E -->|"search (again)"| H["results"] --> E
        E -->|"enough"| I["answer"]
    end
```

**How to read this diagram**

The upper box runs like on rails, and in the lower one the model decides.

1. **Fixed sequence:** question, search, answer. Always one search and one call. You know in advance how long it takes and what it costs.
2. **Agent:** the model looks at the question and decides whether it wants to search. It sees the results and decides again: search with other words, or is it enough? This circle can run once or five times.

The agent is stronger with difficult questions, because it can correct a bad search itself. But it's slower, more expensive and harder to test, because it can take a different way every time.

Begin with the fixed sequence. Only when your test questions show that one search often isn't enough is the second one worth it.

## 4. With LlamaIndex

```python
from llama_index.core import Document as LlamaDocument
from llama_index.core import Settings, VectorStoreIndex
from llama_index.core.embeddings import BaseEmbedding
from llama_index.core.llms import MockLLM
from llama_index.core.node_parser import MarkdownNodeParser

class ToyLlamaEmbedding(BaseEmbedding):
    def _get_text_embedding(self, text: str) -> list[float]:
        return ToyEmbeddings().embed_query(text)
    def _get_query_embedding(self, query: str) -> list[float]:
        return ToyEmbeddings().embed_query(query)
    async def _aget_query_embedding(self, query: str) -> list[float]:
        return ToyEmbeddings().embed_query(query)

Settings.embed_model = ToyLlamaEmbedding()
Settings.llm = MockLLM(max_tokens=5)                       # a stand-in without a key

index = VectorStoreIndex.from_documents([LlamaDocument(text=TEXT, metadata={"source": "leave.md"})],
                                        transformations=[MarkdownNodeParser()])
retriever = index.as_retriever(similarity_top_k=2)
for node in retriever.retrieve("vacation for trainees"):
    print(round(node.score, 2), node.metadata["source"], node.text.splitlines()[-1])

query_engine = index.as_query_engine(similarity_top_k=2)
response = query_engine.query("How much vacation do trainees get?")
print(len(response.source_nodes), "sources")
```

```text
0.98 leave.md Interns get 12 days of paid leave per year.
0.72 leave.md # Leave policy
2 sources
```

Look at the second hit: it's only the heading "# Leave policy". The splitter of LlamaIndex made a chunk of its own out of it, and it takes up a place in the prompt without saying anything. You'd never notice this from the final answer. That's why you always print the chunks, with a framework too.

`as_query_engine()` contains everything in one line: search, prompt, call, sources. That's impressive in a demo. As soon as something's wrong, you have to know which prompt is used in it. `query_engine.get_prompts()` shows it. Look at it before you go live, and replace it with your own.

LlamaIndex is particularly strong at difficult documents, with parent and child nodes, automatic merging, and many loaders in **LlamaHub**. Some of its best functions for reading PDFs are a paid service.

## 5. For and against

**What speaks for a framework:**

- Connections. You don't want to write the loader for SharePoint yourself.
- Changing the vector database or model with little effort.
- Known patterns that new colleagues recognise.
- A quick start for a prototype.

**What speaks against it:**

- **Hidden prompts and calls.** You pay for calls that you don't see.
- **Changes.** Interfaces change. Projects with pinned old versions stay stuck there.
- **Searching for mistakes** through eight layers of somebody else's code.
- **The standard isn't the best** for your documents. The core, dividing and searching, you adapt anyway.

A good middle way that many teams take: **use the building blocks at the edges, and keep the core yourself.** Loaders, splitters and connections from the framework; the sequence, the prompts, the checks and the evaluation in your own code, behind your own small interface:

```python
from typing import Protocol

class Search(Protocol):
    def search(self, question: str, k: int) -> list[dict]: ...

class LangChainSearch:
    def __init__(self, store):
        self.store = store
    def search(self, question: str, k: int) -> list[dict]:
        return [{"text": d.page_content, "score": s, **d.metadata}
                for d, s in self.store.similarity_search_with_score(question, k=k)]

class LlamaSearch:
    def __init__(self, index):
        self.index = index
    def search(self, question: str, k: int) -> list[dict]:
        return [{"text": n.text, "score": n.score, **n.metadata}
                for n in self.index.as_retriever(similarity_top_k=k).retrieve(question)]

for backend in (LangChainSearch(store), LlamaSearch(index)):
    print(type(backend).__name__, [round(h["score"], 2) for h in backend.search("vacation for trainees", 2)])
# LangChainSearch [0.95, 0.69]
# LlamaSearch [0.98, 0.72]
```

With this, your evaluation runs unchanged with both, and also with your own index from [8: RAG built without a framework](08_rag_from_scratch.md).

Besides these two, you'll meet **Haystack** (clear pipelines, popular in Europe), **DSPy** (optimises prompts automatically with examples), and managed services such as Bedrock Knowledge Bases ([Bedrock Knowledge Bases](../../12_aws/topic_04_bedrock/18_bedrock_knowledge_bases.md)), which take over the whole preparation.

## How an AI Engineer uses this

You take over a project with an old version of LangChain. It uses `RetrievalQA` and `ConversationalRetrievalChain`, which no longer exist in the current version. The team is afraid of the update. You proceed like this:

1. **Write an evaluation first**, against the existing system: 40 questions, recall and answers. That's your safety net.
2. **Find out what the chain really does.** Switch on the logging and write down the prompts. There are two calls: rewriting and answering.
3. **Write both as functions of your own**: 60 lines, readable, with your own prompts.
4. **Keep the loaders and the vector store** from the framework, in the new version.
5. **Compare.** The same quality, 30 percent fewer tokens, because the old standard prompt contained unnecessary things.

The next update of the framework now concerns two files instead of the whole project.

## Common mistakes

- Learning the framework before understanding the principle.
- Copying code from old articles. Look at the version.
- Never having looked at the prompts used.
- An agent for simple questions, because the example showed one.
- Spreading objects of the framework through the whole project.
- Choosing a framework because of the number of its integrations, of which you need two.

## Interview questions with answers

**Question 1: LangChain, LlamaIndex or neither?**

**Answer:** For the edges, I like to use ready-made building blocks: loaders, splitters, connections. The core, so the search, prompts, checks and evaluation, I write myself, because that's where I need control and want to find mistakes quickly. LlamaIndex is stronger when it's about difficult documents, and LangChain with LangGraph when it's about agents with several steps. For a fixed sequence with one search and one call, I need neither.

**Why it matters:** The interviewer wants reasons and not enthusiasm or rejection.

**Real example:** In a prototype, the framework saved us three days with SharePoint and PDF. In production, we replaced the finished chain with 80 lines of our own, because we needed to check the sources.

**Follow-up:** How do you keep the project independent? **Answer:** With a small interface: a question in, passages with text, score and metadata out. The framework only appears in the class behind it.

---

**Question 2: What's the difference between a RAG chain and a RAG agent?**

**Answer:** In the chain, the sequence is fixed: search once, answer once. In the agent, the model has the search as a tool, and decides whether and how often it searches. The agent is better for questions with several steps and can improve its search if nothing fits. In return, it needs more calls and time and is harder to test. I begin with the chain, and only change when my evaluation shows that it's not enough.

**Why it matters:** Many examples immediately show agents. The costs of this are seldom mentioned.

**Real example:** Of 1,000 real questions, 8 percent needed more than one search. We send only these to the agent.

**Follow-up:** How do you prevent an agent from searching for ever? **Answer:** A limit for the number of steps and tokens, and the instruction to say after two unsuccessful searches that nothing was found.

### More questions, short answers

1. **What's a retriever?** A component that returns fitting documents for a question.
2. **What does a `QueryEngine` do?** Search, prompt, call and sources in one step.
3. **What do you look at first in somebody else's project with a framework?** The version, and the prompts that are really sent.
4. **What's DSPy for?** It optimises prompts and examples automatically with a measure of quality.

## Quick revision

- LangChain: a general construction kit, agents. LlamaIndex: documents and search.
- First a fixed sequence, an agent only when needed.
- Building blocks at the edges, the core yourself.
- Make hidden prompts visible.
- A small interface of your own, so that the evaluation runs with everything.

## Quick self-check

1. An article from 2024 uses `RetrievalQA`. What do you do?
2. `index.as_query_engine()` gives good answers. What do you check before going live?
3. For which part is a framework most worthwhile?

<details>
<summary>Answers</summary>

1. Look in the current documentation. This class belongs to the old interface. Its function can be written in a few lines yourself.
2. Which prompt it uses, how many calls it makes, what it does without fitting passages, and whether the sources are right.
3. For the connections: loading documents from many systems, and databases.

</details>

## Resources

- [LangChain documentation](https://docs.langchain.com/oss/python/langchain/overview): the current version
- [LlamaIndex documentation](https://developers.llamaindex.ai/python/framework/): with many examples for documents
- [Haystack](https://haystack.deepset.ai/): an alternative with clear pipelines

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of RAG in production.

**Previous:** [8: RAG built without a framework](08_rag_from_scratch.md) · **Next:** [10: Permissions, updates and deletion](10_permission_aware_rag.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2007_rag/topic_03_production_rag/09_rag_frameworks.md)*
