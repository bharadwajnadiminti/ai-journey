# 8: Design: enterprise search with permissions

**[Topic 2: AI system design](../README.md#topic-2-ai-system-design)** · **Sub-topic 8 of 11** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [7: Design: a support chatbot](07_design_chatbot.md) · **Next:** [9: Design: a document processing pipeline](09_design_document_pipeline.md)

---

## Overview

"Our employees search for information for two hours a day. Build something with AI." This is the most frequent AI project in companies, and the most frequent design question for RAG. In this sub-topic, you design a search over millions of documents from ten systems, with rights, up-to-dateness and answers with sources.

**After this sub-topic you can**

- design connectors that fetch changes from other systems
- carry permissions right through to the answer
- choose the size of the index and estimate it
- put the search path together with a time budget
- plan how quality is measured and becomes better

**Why an AI Engineer needs it:** RAG in a notebook takes one afternoon. RAG over 10 systems with rights is what companies pay for. Here you put together what you learned in [Retrieval-augmented generation](../../07_rag/README.md) and [Authentication, authorisation and AI security](../../10_auth_and_ai_security/README.md).

## 1. Clarify

- **Who?** 20,000 employees in three countries.
- **Which sources?** SharePoint, Confluence, Jira, e-mail archive, Google Drive. Which first? (Always ask. Two good sources beat ten bad ones.)
- **Search or answers?** Both: an answer with sources, and below it the list of results.
- **Rights?** Strict: nobody may see anything in the answer that they couldn't open in the original.
- **How up to date?** New documents within 15 minutes, withdrawn rights within 5.
- **How quick?** First token under 2 seconds.
- **Languages?** English, German, Hindi.

**Not:** changing documents, agents with write access.

## 2. Estimate

```python
documents, chunks_each, dims = 8_000_000, 6, 1024
chunks = documents * chunks_each
print(f"{chunks / 1e6:.0f} million chunks")
for name, bytes_per_number in (("float32", 4), ("int8", 1), ("1 bit", 1 / 8)):
    print(f"  vectors in {name:8}: {chunks * dims * bytes_per_number / 1e9:6.0f} GB")
print(f"first embedding: {chunks * 450 / 1e9:.0f} billion tokens, {chunks * 450 / 1e6 * 0.02:,.0f} dollars")
changes = documents * 0.01
print(f"changes a day: {changes:,.0f} documents, {changes / 86_400:.1f} per second")
questions = 20_000 * 4
print(f"questions: {questions:,} a day, peak {questions / 28_800 * 4:.0f} per second, {questions * (6_000 * 2 + 400 * 10) / 1e6:,.0f} dollars a day with a medium model")
```

```text
48 million chunks
  vectors in float32 :    197 GB
  vectors in int8    :     49 GB
  vectors in 1 bit   :      6 GB
first embedding: 22 billion tokens, 432 dollars
changes a day: 80,000 documents, 0.9 per second
questions: 80,000 a day, peak 11 per second, 1,280 dollars a day with a medium model
```

What follows from this: 48 million vectors are too many for "simply pgvector on a small server", but nothing special for a vector database with int8. The load by questions is small. **The difficult part is reading in with rights, not searching.**

## 3. Interface

```text
POST /search   {"query", "filters": {"source", "from", "type"}}   -> results with title, excerpt, link
POST /ask      {"question", "conversation_id"}                    -> stream: answer with [1], [2], then sources
POST /feedback {"answer_id", "value", "reason", "clicked": [...]}
```

No parameter `user_id` or `groups`! They come from the signed token ([OAuth 2.0, OpenID Connect and SSO](../../10_auth_and_ai_security/topic_01_authentication/05_oauth_and_oidc.md)).

## 4. Two paths

```mermaid
flowchart LR
    subgraph In["Reading in"]
        S["Sources"] --> K["Connectors"] --> Q["Queue"] --> P["Text, chunks,<br/>embeddings"] --> V[("Index<br/>vectors + words + rights")]
        S -->|"rights, groups"| V
    end
    subgraph Ask["Asking"]
        U["Question"] --> R["Rewrite"] --> H["Hybrid search<br/>with a rights filter"] --> RR["Rerank"] --> L["Answer with sources"]
    end
    V --> H
```

**How to read this diagram**

There are two boxes that run at different times. They meet at the index.

1. **Upper box, reading in:** connectors fetch the documents from the sources. Through a queue, they go to the processing, and at the end they're in the index.
2. **The second arrow from the sources to the index** carries the rights and groups. It's separate, because rights change without the document changing.
3. **Lower box, asking:** the question is rewritten, searched for with a rights filter, reranked, and answered.
4. **The line between them** is the index.

Each has its own requirements. Reading in may take minutes, but it mustn't forget anything. Asking has to be finished in seconds.

If somebody says "the search doesn't find my new document", you now know which box to look in first: the upper one.

## 5. Going deeper: connectors

Each source needs a connector with three abilities:

1. **Fetch everything once**, in pages, carrying on after an interruption.
2. **Fetch changes**: webhooks where available, plus a query "what has changed since ...?" every 5 minutes. Webhooks get lost, that's why both.
3. **Recognise deletions**: the forgotten case. What's deleted in the source has to disappear from the index. If the source doesn't report it, compare all the IDs at night.

```python
import hashlib

index, embedded = {}, 0
def sync(source):
    """Compares the source with the index and only does what's necessary."""
    global embedded
    report = {"new": 0, "content": 0, "only rights": 0, "deleted": 0}
    for doc_id, (text, groups) in source.items():
        digest = hashlib.sha256(text.encode()).hexdigest()
        old = index.get(doc_id)
        if old and old["hash"] == digest and old["groups"] == groups: continue
        if old and old["hash"] == digest: old["groups"] = groups; report["only rights"] += 1; continue
        embedded += 1; index[doc_id] = {"hash": digest, "groups": groups, "text": text}
        report["content" if old else "new"] += 1
    gone = [d for d in index if d not in source]
    if len(gone) > 0.05 * max(len(index), 20): raise RuntimeError(f"{len(gone)} deletions? The source is probably incomplete")
    for d in gone: del index[d]; report["deleted"] += 1
    return report

source = {f"d{i}": (f"text {i}", {"all"}) for i in range(100)}
print(sync(source))
source["d1"] = ("text 1, new", {"all"}); source["d2"] = ("text 2", {"hr"}); del source["d3"]
print(sync(source), "| embeddings in total:", embedded)
try: sync({k: v for k, v in list(source.items())[:60]})
except RuntimeError as error: print("stopped:", error)
```

```text
{'new': 100, 'content': 0, 'only rights': 0, 'deleted': 0}
{'new': 0, 'content': 1, 'only rights': 1, 'deleted': 1} | embeddings in total: 101
stopped: 39 deletions? The source is probably incomplete
```

Changing rights doesn't cost an embedding. And the safety catch against mass deletion has saved more than one search index.

## 6. Going deeper: rights

Every chunk carries who may read it: groups, users, tenant. The search filters **in the database**, before the results are chosen ([Permissions, updates and deletion](../../07_rag/topic_03_production_rag/10_permission_aware_rag.md)):

```text
WHERE tenant = 'acme' AND (groups && ARRAY['all', 'engineering', 'project-x']) ORDER BY embedding <=> $1 LIMIT 50
```

Difficult points:

- **Nested groups**: Asha is in "Backend", that's in "Engineering", that's in "All". Resolve it when logging in, cache it for 5 minutes.
- **Withdrawn right**: the index has it only after the next synchronisation. For sensitive sources, additionally ask the source for the last 10 results: "may she?".
- **Filter with a very small share**: if somebody may only see 0.1% of the documents, an approximate vector search finds too little. The database has to support filtered searching, or you search these few exactly.
- **Caches**: rights in the key ([4: Caching strategies](../topic_01_building_blocks/04_caching_strategies.md)).
- **Leaks via the detour**: titles in suggestions, "3 results hidden", summaries across documents. All of these can give something away.

A test that belongs into every CI: 50 people with known rights ask for 50 secret documents. The number of hits has to be 0.

## 7. Going deeper: the search path

```python
BUDGET = [("login, rights from the cache", 10), ("rewrite the question (small model)", 250), ("embedding", 40), ("vector + word search in parallel", 60),
          ("merge, limit per document", 5), ("rerank 50 results", 150), ("build the context", 10), ("first token of the answer", 900)]
total = 0
for step, ms in BUDGET:
    total += ms; print(f"{step:38} {ms:5} ms  {total:6} ms")
```

```text
login, rights from the cache              10 ms      10 ms
rewrite the question (small model)       250 ms     260 ms
embedding                                 40 ms     300 ms
vector + word search in parallel          60 ms     360 ms
merge, limit per document                  5 ms     365 ms
rerank 50 results                        150 ms     515 ms
build the context                         10 ms     525 ms
first token of the answer                900 ms    1425 ms
```

- **Rewriting** only in conversations ("and in Germany?" becomes a complete question).
- **Hybrid** always: product names, error codes and abbreviations are only found by the word search ([Hybrid search and reranking](../../07_rag/topic_02_better_retrieval/05_hybrid_search_reranking.md)).
- **Ranking signals** in addition to similarity: up-to-dateness, how often it's opened, official source before personal notes. In companies, the biggest problem is often **five versions of the same document**.
- **Answer**: only from the sources, with numbers, with a refusal. If the best score is too low, show the list without an answer.

```mermaid
flowchart LR
    A["rights"] --> B["rewrite the<br/>question"] --> C["embedding"] --> V["vector search"]
    C --> W["word search"]
    V --> M["merge"]
    W --> M
    M --> R["rerank 50"] --> K["context"] --> L["answer with<br/>sources"]
```

**How to read this diagram**

This is the lower box from before in detail. Think about the time while reading it: the user is waiting.

1. **Rights** of the user, from a cache.
2. **Rewrite the question** with a small model, if it's a follow-up question.
3. **The embedding** of the question.
4. **Vector search and word search at the same time.** Only the slower one counts for the duration.
5. **Merge** the two lists.
6. **Rerank the 50 best.**
7. **Build the context, and answer with sources.**

Everything before the answer together should take less than a second. The reranker and the rewriting are the expensive ones there. If it's too slow, first ask whether really every question has to be rewritten. For the first question in a conversation, it isn't necessary.

## 8. Quality

Without measurement, it's a matter of taste. So from the beginning:

1. **300 real questions** from the search log and from specialist departments, each with the right document ([Building evaluation datasets](../../08_evals_and_observability/topic_01_measuring_quality/02_eval_datasets.md)).
2. **Two measurements**: is the right document among the first 10 (recall), and is the answer faithful to the sources ([Evaluating RAG](../../08_evals_and_observability/topic_02_evaluating_systems/05_rag_evaluation.md))?
3. **Signals from operation**: clicks on sources, searches without a click, the same question asked again within a minute, thumbs.
4. **The list "no results"** is a gift: it shows the departments what isn't documented anywhere.

## 9. Weak points

- **Outdated and contradictory documents**: show the date, prefer the newest, report contradictions instead of choosing silently.
- **Prompt injection in documents**: anybody can write into Confluence. No write tools, and mark contents as data ([Prompt injection and AI risks](../../10_auth_and_ai_security/topic_03_api_and_ai_security/11_prompt_injection.md)).
- **Limits of the sources**: SharePoint slows you down with 429. The first complete reading in takes days, so plan it.
- **Change of the embedding model**: a second index beside it, switch over after the evals.
- **Failure of the reranker or model**: list of results without an answer.

## 10. Buy or build?

There's a lot ready-made: Glean, Microsoft Copilot, Amazon Quick, Bedrock Knowledge Bases ([Bedrock Knowledge Bases](../../12_aws/topic_04_bedrock/18_bedrock_knowledge_bases.md)). A good answer names the possibility:

- **Buy** if it's about ordinary sources and an ordinary search.
- **Build** if the search is part of your product, sources are unusual, or if quality in a special field decides.
- **Mixed**: ready-made connectors, your own search and answer.

## How an AI Engineer uses this

Your first project of this kind. Management wants all ten systems. You suggest: Confluence and the HR documents, 300 people, six weeks.

- **Week 1:** 120 real questions collected. 40% can't be answered with any document. This alone is worth a presentation.
- **Weeks 2 and 3:** connectors with rights. Confluence has page restrictions that aren't in the ordinary response of the interface. The rights test finds it: 14 pages about salaries would have been visible for everybody.
- **Week 4:** recall@10 at 71%. Reason: of 9,000 pages, 3,800 haven't been changed for four years. Page age as a signal, archived areas out: 86%.
- **Weeks 5 and 6:** 300 people test. Thumbs up 74%.

The next source is Jira, because 30% of the questions without a result were about error codes. That was decided by the data and not by the loudest department.

## Common mistakes

- Connecting all the sources at once.
- Filtering rights only after the search, or in the prompt.
- Forgetting deletions.
- Only vector search.
- Beginning without real questions.
- Leaving old versions in the index without a signal.

## Interview questions with answers

**Question 1: Design an AI search across all the documents of a company.**

**Answer:** I clarify sources, rights, up-to-dateness and size. Then there are two paths. Reading in: connectors with a first complete run and then changes, a queue, text extraction, chunks, embeddings, and an index with vectors, words and rights. Asking: take identity and groups from the token, rewrite the question if necessary, hybrid search with a rights filter in the database, rerank, answer only from sources, with references and a refusal. I go deeper into rights, including withdrawn ones and nested groups, and into synchronisation with deletions. Quality with 300 real questions, recall and faithfulness, plus clicks. I begin with two sources and one department.

**Why it matters:** The interviewer waits for rights. Whoever mentions them only when asked has lost points.

**Real example:** 14 pages with salaries would have been visible, because page restrictions were missing from the ordinary response.

**Follow-up:** 48 million vectors: which database? **Answer:** Something with filtered search, hybrid, int8, and several copies, such as OpenSearch, Qdrant or Vespa. With 5 million, I'd stay with pgvector.

---

**Question 2: An employee was moved to another department this morning. When may they no longer find the old documents?**

**Answer:** The aim has to be agreed, let's say 5 minutes. Group membership comes from the identity service and is cached for at most that long, so it applies quickly, because the filter compares the user's groups with those of the document. What takes longer are changed rights **on the document**, because the index first has to be synchronised. For sensitive sources, I check the last results directly with the source before they go to the model. And cached answers contain the groups in the key, so the old ones no longer fit.

**Why it matters:** The distinction between user groups and document rights is the subtle point.

**Real example:** We had set the token to 8 hours. For a whole day, somebody still had the old groups. Now 15 minutes.

**Follow-up:** What about answers in the old chat history? **Answer:** They've already been read by the person. New questions in this conversation get their sources anew. For strictly confidential matters, histories are deleted after a period.

### More questions, short answers

1. **What's a connector?** A program that fetches contents, changes, deletions and rights from a source.
2. **Why webhooks plus polling?** Webhooks can get lost.
3. **What do you do with a small rights share in the vector search?** Database with real filtering, or an exact search within the permitted documents.
4. **What's the most useful evaluation for the company?** The list of questions without a result.

## Quick revision

- Reading in is harder than asking.
- Connector: everything, changes, deletions, rights.
- Filter in the database, groups from the token.
- Hybrid, rerank, age as a signal.
- 300 real questions first.
- Two sources, one department, then more.

## Quick self-check

1. Only the rights of a document have changed. What has to be calculated anew?
2. A source suddenly delivers 40% fewer documents. What should the synchronisation do?
3. Why isn't it enough to write "don't show confidential things" into the prompt?

<details>
<summary>Answers</summary>

1. No embedding, only the rights field of the chunks.
2. Stop and raise an alarm, instead of deleting 40%.
3. The model already has the confidential text. An instruction can be circumvented, a filter before it can't.

</details>

## Resources

- [Microsoft Graph: delta queries](https://learn.microsoft.com/en-us/graph/delta-query-overview): fetching only changes from SharePoint and others
- [Anthropic: contextual retrieval](https://www.anthropic.com/engineering/contextual-retrieval): better chunks for large collections
- [Google: Zanzibar](https://research.google/pubs/zanzibar-googles-consistent-global-authorization-system/): how rights are checked at a large scale

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of AI system design.

**Previous:** [7: Design: a support chatbot](07_design_chatbot.md) · **Next:** [9: Design: a document processing pipeline](09_design_document_pipeline.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2015_system_design/topic_02_ai_system_design/08_design_enterprise_search.md)*
