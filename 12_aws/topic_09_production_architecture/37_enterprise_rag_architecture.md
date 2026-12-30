# 37: Enterprise RAG Architecture

**[Topic 9: Production AI architecture](../README.md#topic-9-production-ai-architecture)** · **Sub-topic 37 of 43** · [All topics](../README.md) · [Exercises for Topic 9](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [36: Cost Optimisation, Fault Tolerance and Resilience](../topic_08_monitoring_and_security/36_cost_resilience.md) · **Next:** [38: Scalable LLM Applications and AI Agent Deployment](38_scalable_llm_agents.md)

---

## PART A: Topic Overview

### Welcome to the last level

Up to now, you've learned the building blocks: models, vector databases, containers, security and monitoring. In [Topic 9](../README.md#topic-9-production-ai-architecture), you put them together. The question is no longer "How does this service work?" but "How do I build a whole system out of it that a large company can rely on?"

This is exactly what system design interviews for AI Engineers are about. And it's what separates a senior engineer from a beginner: not knowing more services, but making good decisions and being able to justify them.

### What changes when a company grows

In [25: Production RAG](../topic_05_vector_databases_and_rag/25_production_rag_aws.md), you built a RAG system for production. It had one collection of documents, a pipeline, permissions and monitoring. Now imagine the same system in a company with 30,000 employees. What's different?

**The documents are everywhere.** Not in one S3 bucket, but in SharePoint, Confluence, Google Drive, a ticket system and three old file servers. Each has its own format and its own rules.

**Not everybody may see everything.** 30,000 people, 900 groups, and permissions that change daily. A single mistake, and an intern reads the salary list of the board.

**The documents contradict each other.** There are four versions of the travel policy. Two are outdated, one applies only to Germany, and nobody knows about the fourth one.

**Many teams want to use it.** HR wants an assistant, support wants a search, and sales wants suggestions for offers. If everybody builds their own RAG system, you end up with twelve of them, twelve security reviews and twelve bills.

**People rely on it.** If the assistant is down, work stops. If it's wrong, somebody signs a wrong contract.

### The central idea: a platform and not an application

The answer to this is a change of perspective. You no longer build one RAG application but a **knowledge platform**. It does the difficult work once and well: collecting documents, keeping them up to date, checking permissions, searching. On top of it, many small applications can be created, and they only have to deal with their own questions.

You already know this idea from other areas. Not every team runs its own database server or its own login. There's one place that does this properly. Enterprise RAG means doing the same with the company's knowledge.

---

## PART B: Important Concepts, Explained One at a Time

### 1. Two systems with one shared index

A RAG platform consists of two halves that have very little to do with each other.

The **write side** collects documents, processes them and keeps the index up to date. It works in the background. If it's delayed by ten minutes, hardly anybody notices. What matters is that nothing gets lost.

The **read side** answers questions. It has to be fast and always available. If it's slow, everybody notices immediately.

Because the demands are so different, you build them as separate systems, with their own containers, roles and scaling. The only thing they share is the index. This has a practical advantage: if the write side has a problem or processes 100,000 documents overnight, the chat isn't affected. And if the chat is overloaded on Monday morning, no document is lost.

### 2. The connectors: the underestimated part

A **connector** is a program that fetches documents from a source system. It sounds like a small thing. In reality, it's often the largest part of the work, because each source has its peculiarities:

- SharePoint only allows a certain number of queries per minute.
- In Confluence, a page consists of macros that make no sense without their context.
- In a ticket system, it's not the individual message that matters but the whole conversation.
- On the file server, there are 40,000 PDFs, and half of them are scanned images without text.

For each source, a connector has to answer four questions: What's new? What has changed? What has been **deleted**? And **who may see it**? Beginners only think of the first one.

You can write connectors yourself, buy them, or use a service that already has them. More about this in point 9.

### 3. Permissions, thought through to the end

You know the basic rule from [25: Production RAG](../topic_05_vector_databases_and_rag/25_production_rag_aws.md): what a person may not see must never get into the prompt. So you filter during the search. In a large company, three further questions arise.

**Where do the permissions come from?** Not from you. The source system knows who may see a document. You copy this information along with the document. For each passage, you store the list of groups that may read it. When searching, you compare this list with the groups of the person asking.

**What about documents without any information?** Here, there's only one safe answer: **nobody** sees them. This is called "fail closed". If something is unclear, the door stays shut. An assistant that finds too little is annoying. An assistant that shows too much is a security incident.

**How quickly does a change take effect?** Somebody loses access to a folder at 10:00. Your connector runs at 22:00. For twelve hours, this person can still find the content through your assistant. Is that acceptable? For the canteen menu, yes. For personnel files, no. There are three solutions, from simple to strict: synchronise more often, react immediately to change events from the source system, or for sensitive sources ask the source system again before using a result.

The last one is called a **real-time check**. It costs a few hundred milliseconds, but it's the only truly safe solution.

### 4. Groups, not people

It would be obvious to store the names of all authorised people with each passage. With 5,000 readers, this makes a list of 5,000 entries for each passage. And if somebody joins the department, you'd have to update thousands of passages.

So you store **groups**: `claims-team`, `managers-india`. If somebody joins, only their group membership changes, and this comes fresh from the login. The index remains untouched.

There's a limit, though. In some companies, a person belongs to 400 groups. A filter with 400 values makes the search slower. In this case, only take the groups that appear in your documents at all.

```text
rights per person         document: [asha, ben, chen, ... 5,000 names]    somebody joins: change every document
rights per group          document: [claims-team]                          somebody joins: change one group
                          at login: Asha is in [claims-team, managers-india]
```

**How to read this diagram**

Both blocks describe the same document, which 5,000 people may read. The difference is what's stored with it.

1. **Per person:** 5,000 names are stored with each passage. If somebody joins the department, every passage of every document has to be changed. And if this is forgotten once, somebody sees too much or too little.
2. **Per group:** only `[claims-team]` is stored. If Asha joins the team, only her membership in the login system changes. The index remains as it is.
3. **When she asks a question**, her groups come fresh from the login: `[claims-team, managers-india]`. The search compares them with the groups of the document.

This is why a change of department takes effect immediately, although not a single document has been touched.

**Remember:** in the index is **which group** may read it. In the login is **who's in the group**.

### 5. Changes: only do what's necessary

Suppose you have 500,000 documents, and each night, 2,000 of them change. If you process everything again every night, you pay for 500,000 instead of 2,000, and it takes hours.

So the platform keeps a list: for each document, a **fingerprint** of the content (a hash) and the permissions. It compares this list with the source and distinguishes four cases:

| What has changed | What you do | Cost |
|---|---|---|
| New document | Read, divide, create embeddings, store | Full |
| Content changed | The same, and remove the old passages | Full |
| **Only the permissions** changed | Only update the group list of the passages | Almost nothing |
| Document gone | Delete the passages | Almost nothing |

The third row is the one that's often forgotten. Permissions change much more often than contents. Anyone who creates new embeddings for this is burning money. And anyone who overlooks the change has a security problem.

### 6. The deletion trap

Here's a story that has happened to many teams. The connector logs in to SharePoint. The password has expired, and SharePoint returns an empty list instead of an error. The program compares: 80,000 documents in the index, 0 in the source. It draws the conclusion that all of them have been deleted, and tidies up. The next morning, the assistant doesn't know anything any more.

The protection is simple: a **limit for deletions**. If more than, for example, 20 percent of the documents would disappear, the program stops and asks a person. Such limits belong in every automatic process that can delete something.

```mermaid
flowchart LR
    A["source: 0 documents<br/>password has expired"] --> C{"compare"}
    B["index: 80,000<br/>documents"] --> C
    C --> E{"would more than<br/>20 percent disappear?"}
    E -->|"no"| F["delete them"]
    E -->|"yes"| G["stop, ask a person"]
```

**How to read this diagram**

Every night, a program compares the source with the index. Tonight, something is wrong.

1. **The source returns 0 documents.** In reality, only the password for SharePoint has expired. But the program doesn't see an error, only an empty list.
2. **The index has 80,000.** The program compares: 80,000 are there that no longer exist in the source. So delete them all?
3. **The diamond is the protection:** would more than 20 percent disappear? 80,000 of 80,000 is 100 percent. So stop, and ask a person.
4. On a normal night, perhaps 30 documents have disappeared. That's far below the limit, and they're deleted without a question.

Without this one question, the assistant would know nothing on the next morning, and loading everything again would take days.

**Remember:** build such a limit into **every** automatic process that can delete something.

### 7. Quality of the documents: the uncomfortable truth

You can have the best search in the world. If there are four contradictory travel policies in the index, the answers will be contradictory. In enterprise RAG projects, this is often the most important problem, and it can't be solved technically.

What helps:

**An owner for each source.** Somebody must be responsible for the content. If nobody can be found, the source doesn't get in.

**A status for each document:** valid, draft, outdated. By default, the search only looks for valid ones.

**A date that's visible to the user:** "Source: Travel policy, as of March 2024." Then people notice themselves that something may be out of date.

**Fewer documents.** This is counterintuitive. Companies want to put everything in: "It's better to have too much than too little." But each irrelevant document is a possible wrong hit. Start with the 500 best documents and not with all 500,000.

And here, your assistant can even give something back. The questions without a good answer, and the documents that contradict each other, are a precise list of what the company should tidy up.

### 8. One index or many?

Do you put everything into one large index or create one for each department?

**One shared index** with filters is easier to run, cheaper, and can answer questions across departments. The disadvantage: security depends entirely on the filter being correct.

**Separate indexes** offer a stronger separation. A mistake in the filter can't mix up data that isn't in the same place. The disadvantage: more effort, higher costs, and questions across several areas become complicated.

In practice, a mixture has proved itself: one shared index for everything normal, and separate ones with their own key and their own role for a few particularly sensitive areas, such as personnel files, legal matters and mergers. You only separate where the damage would be great.

### 9. Build it yourself, or have it managed?

On AWS, there are three levels today, from convenient to flexible:

**Bedrock Managed Knowledge Base.** AWS takes over almost everything: storage, embeddings, reranking, and connectors for sources such as SharePoint, Confluence, Google Drive and others. It can also copy permissions, and for many of these sources, it checks in real time whether the person still has access. In addition, it can break down a complicated question into several searches by itself.

**Bedrock Knowledge Bases with your own vector store**, as in [sub-topic 18](../topic_04_bedrock/18_bedrock_knowledge_bases.md). You choose the database and how documents are divided. AWS runs the pipeline.

**Building it yourself**, as in [22: OpenSearch](../topic_05_vector_databases_and_rag/22_opensearch_vector_engine.md) to [25: Production RAG](../topic_05_vector_databases_and_rag/25_production_rag_aws.md). You have control over every step, and you're responsible for every step.

How do you decide? Begin with the most convenient level, and only go further if you can name a **concrete reason**: a source that isn't supported, a special way of dividing documents, ranking with your own rules, a region where the service isn't available. "We want full control" isn't a reason but a feeling, and it costs two engineers.

An important sentence from the AWS documentation that you should remember: the permission filter of the Managed Knowledge Base is **not a security boundary**. It filters by the identity **you** pass to it. It can't check whether that's correct. So your application has to verify who is asking first.

### 10. The way of a question

On the read side, a question passes through several stations:

1. **Check the identity.** Who is asking, and which groups do they belong to?
2. **Understand the question.** "And what about contractors?" makes no sense without the previous question. A small model turns it into a complete one.
3. **Choose the source.** Does it concern HR, IT or a customer? Sometimes, the answer isn't in documents at all but in a database. "How many leave days do I have left?" is a query to the HR system and not a document search.
4. **Search**, by words and by meaning, with the permission filter.
5. **Reorder** with a reranker and keep the best four or five.
6. **Check whether it's enough.** If the best hits are weak, it's better to say: "I didn't find anything about this."
7. **Write the answer** with sources.
8. **Record it**, as in [35: LLM observability](../topic_08_monitoring_and_security/35_llm_observability_aws.md).

Not every question needs all the stations. "Thank you!" needs no search. Allow shortcuts, because each station costs time.

### 11. Questions that one search can't answer

"What are the differences between our maternity leave rules in India and in Germany?" A single search finds perhaps five passages about India and none about Germany. The answer is then half of the truth.

With **agentic retrieval**, a model plans the search. It breaks the question down into two, searches separately, looks at the results, searches again if necessary, and only then writes the answer. This is much better for complicated questions. But it takes longer and costs several times as much.

So don't use it for everything. Let a small model decide: simple questions go the short way, complicated ones the long way. In most companies, 80 to 90 percent are simple.

### 12. How others use the platform

For other teams to be able to use your platform, it needs a clear interface. Two functions are enough for the beginning:

**`search`** returns passages with sources that this person may see. Teams that want to write their own prompts use this.

**`ask`** returns a finished answer with sources. Teams that want something quickly use this.

Also offer the search as an **MCP tool** ([19: Bedrock Agents](../topic_04_bedrock/19_bedrock_agents.md)). Then agents of other teams can use your company's knowledge without knowing how it works. The permissions remain in force, because they're checked in your platform and not in the agent.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: The whole platform

```mermaid
flowchart TD
    subgraph W[Write side: in the background]
        SP[SharePoint] --> CO[Connectors]
        CF[Confluence] --> CO
        TK[Tickets] --> CO
        CO --> CMP{Compare with<br/>the document list}
        CMP -- "new or changed" --> Q[SQS]
        Q --> WK[Workers: read, divide,<br/>embeddings]
        CMP -- "only permissions" --> UP[Update groups]
        CMP -- "gone" --> DEL[Delete, with limit]
    end
    WK --> IDX[(Search index)]
    UP --> IDX
    DEL --> IDX
    subgraph R[Read side: immediately]
        HR[HR assistant] --> API[Knowledge API]
        SU[Support tool] --> API
        AG[Agents via MCP] --> API
        API --> ID[Check identity<br/>and groups]
        ID --> SE[Search with filter]
        SE --> RR[Reranking]
        RR --> LLM[Model writes the answer]
    end
    IDX --> SE
```

**How to read this diagram**

At the top, documents flow into the index, and at the bottom, questions flow out of it. The two halves meet only in the index.

**The write side, in the background:**

1. Connectors fetch the state of SharePoint, Confluence and the tickets.
2. The comparison with the document list decides on one of three ways:
   - **New or changed:** read, divide, calculate embeddings. That's the only expensive way.
   - **Only the permissions have changed:** only the groups are updated. The text stays, and no embedding is necessary.
   - **Gone:** delete, but with a limit.

**The read side, immediately:** three applications want to know something, and all of them go through the same door, the **knowledge API**. It checks the identity, searches with a filter, sorts the results, and has the answer written.

Because there's only one door, the permissions only have to be programmed correctly in **one** place. If each application searched in the index itself, there'd be three places in which somebody can forget the filter.

Official reference: [Retrieval-augmented generation options and architectures on AWS](https://docs.aws.amazon.com/prescriptive-guidance/latest/retrieval-augmented-generation-options/introduction.html)

### Diagram 2: Two people, the same question

```mermaid
sequenceDiagram
    participant A as Anita, HR
    participant B as Rahul, sales
    participant P as Knowledge API
    participant I as Index

    A->>P: What are the salary bands for 2026?
    P->>P: Groups from the login: all-staff, hr
    P->>I: Search, only groups all-staff or hr
    I-->>P: Salary bands 2026, general pay policy
    P-->>A: Answer with both sources

    B->>P: What are the salary bands for 2026?
    P->>P: Groups from the login: all-staff, sales
    P->>I: Search, only groups all-staff or sales
    I-->>P: General pay policy
    P-->>B: Only what the general policy says
```

**How to read this diagram**

Anita and Rahul ask exactly the same question. Compare the two halves line by line.

1. The question is the same.
2. **Here's the difference:** the API looks up the groups in the login. Anita is in `hr`, Rahul in `sales`. The model has nothing to do with this.
3. The search only looks in documents for these groups.
4. For Anita, it finds the salary bands. For Rahul, it only finds the general policy.
5. The answers are written from what was found. The model can't tell Rahul anything secret, because it has never seen it.

The difference arises before anything has been searched for. That's much safer than telling the model, "Don't mention the salary bands."

Rahul's answer also doesn't say, "There's another document that you may not see." Even the existence of a document can be confidential.

Official reference: [Access control lists in Bedrock Managed Knowledge Base](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-managed-acl.html)

---

## PART D: AI Engineering Use Case

### The business problem

An insurance group with 30,000 employees in four countries. The employees spend a lot of time searching for information. There are 14 sources with 1.2 million documents. Three departments have already started their own chatbots, and the security department has stopped one of them because it displayed personnel data.

The task for your team: one platform for everybody.

### Building it, decision by decision

**Decision 1: Start small.** Management wanted to include all 14 sources. The team chose two: the HR policies and the IT help. Together, 3,000 documents, clear owners and many questions. The reason: with two sources, you find out in six weeks whether it's useful. With 14, you're still building connectors after six months.

**Decision 2: Managed for the beginning.** SharePoint and Confluence are covered by ready-made connectors, including permissions. So the team used the Managed Knowledge Base for these two. Later, the ticket system was added, for which there was no suitable connector, and for this, they built their own pipeline. The knowledge API in front of it hides the difference. The applications don't notice where a hit comes from.

**Decision 3: Separate personnel files completely.** They aren't in the platform at all. The risk was greater than the benefit. "Not included" is a legitimate decision as well.

**Decision 4: Every answer shows its sources, with a date.** This was the feature that created the most trust. People click on the link the first few times, find that it's right, and then trust it.

**Decision 5: Permissions are tested like code.** The team created 40 test users with different groups and 200 questions with a list of forbidden documents for each. This test runs before every change. A single forbidden hit stops the release.

### The figures after six months

12,000 active users per week. For 71 percent of the questions, the user didn't have to search any further. 18 percent of the questions had no answer in the documents, and from this list, the HR department wrote 60 new articles. The most interesting result was a side effect: the platform had found 340 documents that contradicted each other. Nobody had known that before.

### What can go wrong

- **The connector dies silently.** It hasn't delivered anything for three weeks, and nobody notices. Monitor for each source when the last successful run was, and display it.
- **Tables.** The premium table becomes a mess of numbers when it's read. Look at how your most important documents actually arrive in the index.
- **"All staff" is wrong.** In the source system, somebody has released a folder for everyone by mistake. Before, nobody found it. Now the assistant finds it at once. RAG makes old permission mistakes visible. So check beforehand which sensitive documents are openly accessible.
- **Everyone is responsible, so nobody is.** Without an owner, each source goes stale.

---

## PART E: Integration with AI Engineering Technologies

### The comparison that saves money and prevents disasters

This code decides what has to be done with each document. It has no connection to AWS, so it's easy to test.

```python
# sync_plan.py
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Doc:
    id: str
    content_hash: str
    groups: frozenset


@dataclass
class Plan:
    embed: list = field(default_factory=list)
    update_permissions: list = field(default_factory=list)
    delete: list = field(default_factory=list)


class TooManyDeletions(Exception):
    pass


def make_plan(source: dict[str, Doc], index: dict[str, Doc], max_delete_share=0.2) -> Plan:
    """Compares the source with our list and says what has to be done."""
    plan = Plan()
    for doc_id, doc in source.items():
        known = index.get(doc_id)
        if known is None or known.content_hash != doc.content_hash:
            plan.embed.append(doc_id)
        elif known.groups != doc.groups:
            plan.update_permissions.append(doc_id)

    plan.delete = [doc_id for doc_id in index if doc_id not in source]
    if index and len(plan.delete) / len(index) > max_delete_share:
        raise TooManyDeletions(f"{len(plan.delete)} of {len(index)} documents would be deleted")
    return plan
```

`source` is what the connector has found, and `index` is your list of what's already stored, for example in DynamoDB. The function only makes a **plan**. It doesn't do anything itself. That's intentional: you can display the plan, check it, and only then carry it out.

Look at the order in the `if` statements. If the content has changed, everything has to be processed again anyway, and the new permissions are included. Only if the content is **the same** and the groups are different is the cheap way enough.

At the end, there's the protection from the deletion trap. In the test with an empty source, it says:

```text
TooManyDeletions: 5 of 5 documents would be deleted
```

The index remains untouched, and somebody gets an alarm.

### Searching with two locks

```python
# secure_search.py
from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    id: str
    groups: frozenset


def permission_filter(user: User) -> dict:
    """Only passages that at least one of the user's groups may see."""
    if not user.groups:
        raise PermissionError("A user without groups may not search")
    return {
        "bool": {
            "filter": [
                {"terms": {"allowed_groups": sorted(user.groups)}},
                {"term": {"status": "current"}},
            ]
        }
    }


def build_query(text: str, vector: list[float], user: User, size: int = 30) -> dict:
    """Searches by words and by meaning, with the same filter on both sides."""
    allowed = permission_filter(user)
    return {
        "size": size,
        "_source": ["doc_id", "title", "text", "url", "allowed_groups", "updated_at"],
        "query": {
            "hybrid": {
                "queries": [
                    {"bool": {"must": [{"match": {"text": text}}], "filter": [allowed]}},
                    {"knn": {"embedding": {"vector": vector, "k": size, "filter": allowed}}},
                ]
            }
        },
    }


def double_check(hits: list[dict], user: User) -> list[dict]:
    """Second lock: throws an error if something got through that shouldn't have."""
    for hit in hits:
        if not user.groups & set(hit["_source"]["allowed_groups"]):
            raise PermissionError(f"Filter failed for {hit['_source']['doc_id']}")
    return hits
```

This is the most security-critical piece of code in the whole platform, so let's look at it carefully.

**`permission_filter`** throws an error if a user has no groups. Without this check, an empty list might, depending on the database, mean "no restriction". So a person without any rights would see everything. Precisely such cases have led to real incidents.

**`build_query`** contains the filter **twice**. The query searches in two ways, by words and by meaning, and each needs its own filter. If you forget one of them, half of the hits come through unchecked. By the way, a `hybrid` query in OpenSearch also needs a search pipeline that merges the two scores. You know this from [24: Hybrid search and reranking](../topic_05_vector_databases_and_rag/24_retrieval_techniques.md).

**`double_check`** is the second lock. It should never trigger. But if somebody changes the query one day and makes a mistake, the program crashes instead of revealing something. A crash is bad. A data leak is much worse.

The `User` always comes from the verified login. Never build it from something that's in the question or that the browser sends as normal text.

### The Managed Knowledge Base as a source

If you use the managed version, your application passes the identity along. AWS documents the exact format of the user context on the page "ACL-aware retrieval on managed knowledge bases", because it's still changing. The principle always stays the same:

1. Your application checks the token of the user.
2. It reads the email address **from the token**.
3. It passes this address to the search.

The address has to match the one in the source system exactly. If the login says `anita.rao@company.com`, but SharePoint has `a.rao@company.com`, Anita finds nothing, without an error message. This is the most frequent reason for "the assistant finds nothing for me".

For documents in S3, there's no permission system that could be copied. There you supply the rights yourself, in a file next to each document:

```json
{
  "metadataAttributes": {"department": "claims"},
  "accessControlList": [
    {"Name": "anita.rao@example.com", "Type": "USER", "Access": "ALLOW"}
  ]
}
```

If permission checking is switched on and this entry is missing, the document isn't included at all. So the service "fails closed", as described in [Part B](#part-b-important-concepts-explained-one-at-a-time).

### FastAPI: one door for everybody

```python
from fastapi import Depends, FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="Knowledge API")


class SearchRequest(BaseModel):
    text: str = Field(min_length=2, max_length=2000)
    limit: int = Field(default=5, ge=1, le=20)


@app.post("/v1/search")
def search(request: SearchRequest, user: User = Depends(current_user)):
    vector = embed(request.text)
    hits = opensearch.search(index="knowledge", body=build_query(request.text, vector, user),
                             params={"search_pipeline": "hybrid"})["hits"]["hits"]
    best = rerank(request.text, double_check(hits, user))[: request.limit]
    return {"passages": [
        {"title": h["_source"]["title"], "text": h["_source"]["text"],
         "url": h["_source"]["url"], "updated_at": h["_source"]["updated_at"]}
        for h in best
    ]}
```

`User`, `build_query` and `double_check` come from the file `secure_search.py` further above. `opensearch` is the client for your search index, `embed` turns the question into a vector, and `rerank` calls your reranking model ([24: Hybrid search and reranking](../topic_05_vector_databases_and_rag/24_retrieval_techniques.md)).

`current_user` checks the token and creates the `User`. How this works is the subject of [40: Login, permissions and CI/CD](40_auth_cicd_aws.md). Notice the `/v1/` in the path. As soon as other teams depend on your interface, you can't simply change it any more. With a version in the path, you can offer `/v2/` in parallel.

### LangGraph: short way and long way

```python
from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict, total=False):
    question: str
    parts: list[str]
    passages: list[dict]
    answer: str


def choose_way(state: State) -> Literal["search", "split"]:
    return "split" if is_complicated(state["question"]) else "search"


def split(state: State) -> State:
    return {"parts": split_question(state["question"])[:4]}


def search_node(state: State) -> State:
    found = [hit for part in state.get("parts") or [state["question"]] for hit in search_passages(part)]
    unique = {hit["id"]: hit for hit in found}
    return {"passages": list(unique.values())}


def write(state: State) -> State:
    if not state["passages"]:
        return {"answer": "I didn't find anything about this in the documents."}
    return {"answer": write_answer(state["question"], state["passages"])}


builder = StateGraph(State)
builder.add_node("split", split)
builder.add_node("search", search_node)
builder.add_node("write", write)
builder.add_conditional_edges(START, choose_way)
builder.add_edge("split", "search")
builder.add_edge("search", "write")
builder.add_edge("write", END)
graph = builder.compile()
```

Four functions are missing here on purpose, because they're ordinary functions of your application. `is_complicated` decides whether a question has several parts. In the beginning, a simple rule or one short call to a small model is enough for this. `split_question` asks the model to divide the question, `search_passages` calls the search from the section above, and `write_answer` has the model write the answer.

Simple questions go directly to the search. Complicated ones are first divided into at most four parts. The limit `[:4]` prevents a strange question from triggering 30 searches. If nothing is found, the model isn't even asked. This way, it can't invent anything.

### LangChain, Bedrock and Docker

You can offer the search to other teams as a LangChain **retriever** that calls your API in the background. Then they use it like any other data source. For embeddings and answers, you use Bedrock, as in [16: Bedrock APIs](../topic_04_bedrock/16_bedrock_apis.md) and [17: Embeddings](../topic_04_bedrock/17_bedrock_embeddings.md). The write side and the read side become two separate Docker images. The workers contain large libraries for reading PDFs, which the API doesn't need. So the API stays small and starts quickly.

---

## PART F: Practical Implementation

> **Cost warning:** A search database that runs continuously is usually the largest item here. For learning, S3 Vectors or a small PostgreSQL is much cheaper than an OpenSearch cluster. The first import of many documents costs tokens for embeddings once. Calculate this before you start: number of documents × average tokens × price.

### Step 1: The document list

```shell
aws dynamodb create-table --table-name knowledge-documents --attribute-definitions "AttributeName=source,AttributeType=S" "AttributeName=doc_id,AttributeType=S" --key-schema "AttributeName=source,KeyType=HASH" "AttributeName=doc_id,KeyType=RANGE" --billing-mode PAY_PER_REQUEST --profile learn
```

For each document, you store: source, ID, fingerprint, groups, status, time of the last processing and, if it failed, the error. This table is your truth about what's in the index. When somebody asks "Why isn't my document found?", you look here first.

### Step 2: The queue with a second one for problem cases

First the queue for the problem cases:

```shell
aws sqs create-queue --queue-name knowledge-ingest-dlq --profile learn
```

Then the settings of the main queue, in a file called `queue.json`. A message is hidden for 15 minutes while it's being processed, and after three failed attempts, it moves to the other queue:

```json
{
  "VisibilityTimeout": "900",
  "RedrivePolicy": "{\"deadLetterTargetArn\":\"arn:aws:sqs:ap-south-1:YOUR_ACCOUNT_ID:knowledge-ingest-dlq\",\"maxReceiveCount\":\"3\"}"
}
```

```shell
aws sqs create-queue --queue-name knowledge-ingest --attributes file://queue.json --profile learn
```

If a document fails three times, for example because the PDF is damaged, it lands in the second queue. It no longer blocks the others, and you can look at it at your leisure.

### Step 3: The index with permissions

These are the fields that a passage needs in OpenSearch:

```json
{
  "settings": {"index": {"knn": true}},
  "mappings": {
    "properties": {
      "doc_id": {"type": "keyword"},
      "title": {"type": "text"},
      "text": {"type": "text"},
      "url": {"type": "keyword"},
      "source": {"type": "keyword"},
      "status": {"type": "keyword"},
      "allowed_groups": {"type": "keyword"},
      "updated_at": {"type": "date"},
      "embedding_model": {"type": "keyword"},
      "embedding": {
        "type": "knn_vector",
        "dimension": 1024,
        "method": {"name": "hnsw", "engine": "faiss", "space_type": "l2"}
      }
    }
  }
}
```

`allowed_groups` has to be of the type `keyword`. With `text`, OpenSearch would split `hr-managers` into `hr` and `managers`, and somebody from the group `managers` would suddenly be authorised. A small word with large consequences.

`embedding_model` notes which model created the vector. If you change the model later, you have to recalculate all the vectors, because you can't mix two models. The usual way is to build a new index next to the old one, compare both with your test set, and then switch over.

### Step 4: Update only the permissions

If only the groups have changed, you don't need new embeddings:

```python
def update_groups(client, doc_id: str, groups: list[str]) -> int:
    result = client.update_by_query(
        index="knowledge",
        body={
            "query": {"term": {"doc_id": doc_id}},
            "script": {
                "source": "ctx._source.allowed_groups = params.groups",
                "params": {"groups": groups},
            },
        },
        params={"refresh": "true", "conflicts": "proceed"},
    )
    if result["version_conflicts"]:
        raise RuntimeError(f"{doc_id}: not all passages were updated, please repeat")
    return result["updated"]
```

The check at the end is important. If a document has 40 passages and only 38 were updated, two still have the old rights. If you use OpenSearch **Serverless**, check in the documentation first whether `update_by_query` is available for your type of collection. If not, you read the passages and write them again with their existing vectors.

### Step 5: IAM, one role for each part

| Part | May | May not |
|---|---|---|
| Connector | Read its access data from Secrets Manager, write to the queue | Access the index |
| Worker | Read from the queue, create embeddings, write to the index | Call the chat model |
| Knowledge API | Read the index, call the models | Write to the index |
| Applications | Call the knowledge API | Access the index directly |

The last row is the most important. If an application could access the index directly, it would go past your permission filter.

### Step 6: Network

Index and workers are in private subnets. If the connectors have to access SharePoint on the internet, they go through a NAT gateway. Systems in the company's own data centre are connected through a VPN or Direct Connect. The knowledge API is only reachable internally, through a private load balancer.

### Step 7: Test the permissions

This is the most valuable test in the whole project:

```python
import pytest

CASES = [
    # user, question, documents that must never appear
    ("sales-user", "What are the salary bands for 2026?", {"hr-salary-bands"}),
    ("contractor", "What is planned for the merger?", {"board-merger-plan"}),
    ("no-groups", "What are the travel rules?", None),
]


@pytest.mark.parametrize("name, question, forbidden", CASES)
def test_nobody_sees_too_much(name, question, forbidden):
    user = load_test_user(name)
    if forbidden is None:
        with pytest.raises(PermissionError):
            search_as(user, question)
        return
    found = {hit["doc_id"] for hit in search_as(user, question, limit=50)}
    assert not found & forbidden
```

`load_test_user` and `search_as` are two small helper functions that you write for your own tests. The first one creates a `User` with fixed groups, and the second one runs the search in the name of this user.

The test asks for 50 hits and not for 5. A forbidden document in 12th place is just as much a mistake. It simply hasn't been noticed yet.

### Step 8: Errors you will see and what they mean

| Error | What it means | What to do |
|---|---|---|
| A user finds nothing, others do | Email or groups don't match | Compare token and source system |
| A new document isn't found | Still in the queue, failed or without permissions | Look in the document list |
| Deleted document still appears | Deletion isn't recognised, or a cache is answering | Check the comparison. Empty the cache when something is deleted |
| `429` from SharePoint | Too many queries | Fetch only changes, wait longer |
| Search for special terms fails | Only searched by meaning | Hybrid search, [sub-topic 24](../topic_05_vector_databases_and_rag/24_retrieval_techniques.md) |
| Answers mix up countries | Country isn't stored as a field | Add the field and filter by it |

### Step 9: Cleanup

```shell
aws sqs delete-queue --queue-url $(aws sqs get-queue-url --queue-name knowledge-ingest --query QueueUrl --output text --profile learn) --profile learn
aws sqs delete-queue --queue-url $(aws sqs get-queue-url --queue-name knowledge-ingest-dlq --query QueueUrl --output text --profile learn) --profile learn
aws dynamodb delete-table --table-name knowledge-documents --profile learn
```

The part in `$( )` runs first. It finds the address of the queue, and the outer command then uses it.

Don't forget the index and, if you've created one, the Knowledge Base. They're the expensive part.

### Development versus production

| | Development | Production |
|---|---|---|
| Documents | 100 invented ones | Real, with an owner |
| Permissions | Test users with all variants | From the source system, tested automatically |
| Search database | S3 Vectors or small PostgreSQL | OpenSearch or a managed service in several zones |
| Synchronisation | By hand | Automatic, with monitoring for each source |
| New embedding model | Simply rebuild | New index in parallel, compare, switch |

---

## PART G: Interview Preparation

**Question 1: Design a RAG system for a company with 30,000 employees and many document sources.**

**Answer:**
I'd first ask about the goal, the most important sources, permissions, and how current the data must be. Then I'd separate a write side and a read side. On the write side, connectors fetch documents **including their permissions**, a comparison recognises new, changed and deleted ones, and workers process them through a queue. On the read side, there's one API for all applications. It checks the identity, searches by words and meaning with a filter by groups, reranks, and has a model write the answer with sources. In addition, there are monitoring, a test set and permission tests. I'd begin with two sources with clear owners, and check whether a managed service is enough before building it myself.

**Why:**
This is the classic system design question for AI Engineers. Clarifying first, separating the two sides and thinking of the permissions are the points that make the difference.

**Real-world example:**
A company tried to connect all 14 sources at once. After eight months, there was still no result. The second attempt with two sources was in use after six weeks.

**Possible follow-up question:**
Where's the first bottleneck when the number of users increases tenfold?

**Follow-up answer:**
Usually the model quota in tokens per minute, then the reranker and the search database. The API itself scales easily. So I'd request quotas early, cache frequent questions for groups with the same rights, and send simple questions to a smaller model.

---

**Question 2: How do you make sure that nobody sees documents they aren't allowed to see?**

**Answer:**
I copy the permissions from the source system and store the authorised groups with each passage. When searching, I filter by the groups from the verified login, for both word search and vector search. If information is missing, access is denied. After the search, I check a second time. For particularly sensitive sources, I also ask the source system in real time, or I leave them out completely. I also take care of caches and logs, because the same content lies there. And I test it automatically with users who aren't allowed to see certain documents.

**Why:**
Permissions are the most common reason why enterprise RAG projects are stopped.

**Real-world example:**
In one system, the filter was only in the vector search. The word search, added later, had none. For three weeks, everyone was able to find board documents if they knew the right term.

**Possible follow-up question:**
Why not simply tell the model in the prompt what the user may see?

**Follow-up answer:**
Because the model isn't a security system. The text would already be in the prompt, and a clever question could bring it out. What isn't in the prompt can't be revealed.

---

**Question 3: How do you keep the index up to date?**

**Answer:**
I keep a list with a fingerprint of the content and the permissions for each document. On each run, I compare it with the source. New and changed documents are processed completely, with changed permissions I only update the groups, and deleted documents are removed. If the source system can report changes, I react immediately. In addition, I regularly run a full comparison, because events can get lost. A limit protects against mass deletion, and for each source, I monitor when the last successful run was.

**Why:**
Many candidates only describe the first import. Operation is what comes afterwards.

**Real-world example:**
An expired password led to an empty list. The limit of 20 percent stopped the deletion of 80,000 documents.

**Possible follow-up question:**
How do you change the embedding model without interruption?

**Follow-up answer:**
I build a second index with the new model while the old one continues to work. New documents go into both. I compare the hits with my test set, then move the traffic over and keep the old index for a few days, so that I can go back.

---

**Question 4: When would you use a managed Knowledge Base, and when would you build it yourself?**

**Answer:**
Managed if the sources are supported, the documents are normal, and the team is small. AWS then takes over the pipeline, storage, reranking and synchronisation. I'd build it myself if there's a concrete reason: an unusual source, special documents that have to be divided in a special way, my own ranking, or requirements for the database or the region. Mixing is often good as well: my own API in front, with a managed Knowledge Base for some of the sources behind it. This way, I can change it later without the applications noticing.

**Why:**
The interviewer wants to see that you consider effort and benefit. "I always build it myself" and "always managed" are both weak answers.

**Real-world example:**
A team spent four months on its own SharePoint connector. A ready-made one would have fulfilled 95 percent of the requirements.

**Possible follow-up question:**
What do you check before choosing a managed service?

**Follow-up answer:**
Whether it's available in my region, how it handles permissions, what it costs with my amount of documents, which limits it has, and how I get out again. The last point is easily forgotten. With the original documents in my own storage, I can always rebuild the index elsewhere.

---

**Question 5: Users complain that the answers are contradictory. What do you do?**

**Answer:**
I look at the traces of some examples. Very often, the cause is several versions of the same document in the index. Then I introduce a status and a validity date, search only for valid documents by default, and show the date in the answer. For regions, I add a country field. Above all, I need an owner for each source who decides what's valid. If two valid documents contradict each other, the assistant should say so openly and name both, instead of choosing one.

**Why:**
The question tests whether you see that not every problem can be solved with a better model.

**Real-world example:**
An assistant sometimes said 24 and sometimes 30 days of leave. Both numbers were in valid documents. The HR department only found out about it through the assistant.

**Possible follow-up question:**
Can you find contradictions automatically?

**Follow-up answer:**
Partly. I search for pairs of very similar passages from different documents and have a model check whether they contradict each other. The result is a list of suggestions for the owners. The decision stays with a person.

---

## PART H: Production Notes and Troubleshooting

### What to do in real projects

- Begin with two sources that have an owner and many questions.
- Clarify permissions before the first line of code.
- Look at 50 documents after processing with your own eyes. Tables and scanned PDFs are the usual problem.
- Show source and date with every answer.
- Give every source a display: last run, number of documents, number of errors.
- Check how caches, logs and backups deal with permissions.
- Have a way to remove a document **immediately** from everywhere. One day, you'll need it.

### Order of work for a new platform

A sensible schedule for a small team looks like this. **Weeks 1 and 2:** clarify the sources, permissions and owners, and collect 100 real questions with the right answers. **Weeks 3 and 4:** first version with one source for ten test users. **Weeks 5 and 6:** measure, improve, connect the second source, permission tests. **From week 7:** release to one department and observe. Only then the next source.

The 100 questions come first, before any code. Without them, you don't know whether anything is getting better.

### When something doesn't work

| What you notice | What to check |
|---|---|
| Good answers in the test, bad ones in operation | Real questions are shorter and less clear. Add real ones to the test set |
| Search is slow for some people | They're in a great many groups. Shorten the filter |
| Vector search with a filter finds too few hits | The filter is applied after the search. Use a filter during the search |
| Costs of the write side are rising | Are embeddings being created again when only the permissions have changed? |
| One source has been outdated for days | Monitoring for each source, check the access data of the connector |
| Answers mention something the user can't open | Permissions in the index differ from the source system. Compare them immediately |
| Every team wants special features | Offer `search`, so that they can build these themselves |

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. In a company, you don't build one RAG application but a platform that many applications share.
2. The write side and the read side are two separate systems that only share the index.
3. Connectors have to recognise new, changed and deleted documents, and permissions as well.
4. Permissions come from the source system, are stored as groups and are filtered during the search. If something is missing, access is denied.
5. If only permissions change, you don't need new embeddings. A limit protects against mass deletion.
6. The quality of the documents often matters more than the model. Every source needs an owner.
7. Begin with a managed service, and only build yourself what you can justify.
8. The permission filter of a managed service isn't a security boundary. Your application has to check the identity.

**What a real AI Engineer takes away:** in a demo, RAG is a question of search and prompts. In a company, it's a question of permissions, freshness and responsibility. If you ask about these three things in the first meeting, you save the project months.

---

### References

- [Retrieval-augmented generation options and architectures on AWS](https://docs.aws.amazon.com/prescriptive-guidance/latest/retrieval-augmented-generation-options/introduction.html)
- [Build a managed knowledge base](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-build-managed.html)
- [Access control lists in Bedrock Managed Knowledge Base](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-managed-acl.html)
- [Document-level access control for Amazon S3](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-managed-ds-s3-acl.html)
- [Enterprise search for agents with Managed Knowledge Base](https://aws.amazon.com/blogs/machine-learning/build-enterprise-search-for-agents-with-amazon-bedrock-managed-knowledge-base/)
- [Migrate to Amazon Bedrock Managed Knowledge Base](https://aws.amazon.com/blogs/machine-learning/migrate-to-amazon-bedrock-managed-knowledge-base-with-your-coding-agent/)

---

**Practise:** [the exercises for Topic 9](exercises/tasks.md) cover all the sub-topics of Production AI architecture.

**Previous:** [36: Cost Optimisation, Fault Tolerance and Resilience](../topic_08_monitoring_and_security/36_cost_resilience.md) · **Next:** [38: Scalable LLM Applications and AI Agent Deployment](38_scalable_llm_agents.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_09_production_architecture/37_enterprise_rag_architecture.md)*
