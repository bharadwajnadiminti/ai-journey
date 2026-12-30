# 10: Permissions, updates and deletion

**[Topic 3: RAG in production](../README.md#topic-3-rag-in-production)** · **Sub-topic 10 of 11** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [9: RAG with LangChain and LlamaIndex](09_rag_frameworks.md) · **Next:** [11: Advanced RAG](11_advanced_rag.md)

---

## Overview

In a company, not everybody may read everything. A search that ignores this is the fastest way of making salary lists known to everyone. In this sub-topic, you build access rights into the search, keep the index in step with the sources, and delete data so that it's really gone.

**After this sub-topic you can**

- explain why access rights belong in the search and not in the prompt
- filter by groups and customers
- recognise changed and deleted documents
- write down everything that has to happen when something is deleted
- test with a list of cases that nothing leaks out

**Why an AI Engineer needs it:** RAG makes information findable that used to be hidden only by the fact that nobody knew where it was. In real projects, it's this topic, and not the quality of the answers, that delays going live or prevents it.

## 1. The basic rule

**What the user may not see must not get into the prompt.** Not "the model is told not to mention it". Whatever is in the prompt can come out, by a clever question or by mistake.

```mermaid
flowchart LR
    L["Login"] -->|"groups of the user"| F["Search WITH filter"]
    Q["Question"] --> F
    F -->|"only permitted passages"| P["Prompt"] --> M["Model"]
    X["Wrong: search everything,<br/>then ask the model<br/>to keep quiet"]
```

**How to read this diagram**

The upper way is the right one. Two things go into the search: the question, and the groups of the user, which come from the login.

1. **The search runs with a filter.** Asha is in the groups "all" and "hr", so only documents of these two groups are searched.
2. **Only permitted passages get into the prompt.**
3. **The model** can't reveal anything that it has never seen.

At the bottom is the wrong way, standing alone on purpose: search everything, and then ask the model in the prompt to keep quiet about secrets. That's a request and not a barrier. With a clever question, people get around it.

The groups come from the login, on the server. Never from the question, from a field in the request or from the model ([Roles, attributes and scopes](../../10_auth_and_ai_security/topic_02_authorization/06_rbac_abac_scopes.md)).

## 2. Rights as metadata

Each chunk gets the groups that may read its document. When searching, only those are considered that share at least one group with the user:

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class User:
    id: str
    tenant: str
    groups: frozenset[str]

@dataclass(frozen=True)
class Chunk:
    id: str
    tenant: str
    document: str
    groups: frozenset[str]
    text: str
    score: float                     # in this example fixed, otherwise from the search

CHUNKS = [
    Chunk("1", "acme", "leave", frozenset({"everyone"}), "24 days of leave.", 0.71),
    Chunk("2", "acme", "salaries", frozenset({"hr", "management"}), "Salary bands 2026: ...", 0.93),
    Chunk("3", "acme", "merger", frozenset({"management"}), "The merger is planned for May.", 0.88),
    Chunk("4", "globex", "leave", frozenset({"everyone"}), "30 days of leave.", 0.95),
]

def search(user: User, k: int = 3) -> list[Chunk]:
    readable = user.groups | {"everyone"}
    allowed = [c for c in CHUNKS if c.tenant == user.tenant and c.groups & readable]
    return sorted(allowed, key=lambda c: -c.score)[:k]

asha = User("asha", "acme", frozenset({"it"}))
meera = User("meera", "acme", frozenset({"hr"}))
print([c.document for c in search(asha)], [c.document for c in search(meera)])
# ['leave'] ['salaries', 'leave']
```

Two filters do two different jobs: `tenant` separates customers from each other, and `groups` separates departments within one. The first must never be forgotten ([Separating customers](../../10_auth_and_ai_security/topic_02_authorization/07_multi_tenant_isolation.md)).

In PostgreSQL:

```sql
SELECT c.id, c.body, 1 - (c.embedding <=> $1) AS similarity
FROM chunks c
JOIN documents d ON d.id = c.document_id
WHERE d.tenant_id = $2
  AND d.deleted_at IS NULL
  AND d.allowed_groups && $3          -- the two lists have something in common
ORDER BY c.embedding <=> $1
LIMIT 50;
```

Because the rights are in the table `documents`, a change of rights is a single `UPDATE`, and applies immediately. If they're copied into every chunk of a specialised vector database, all chunks have to be updated.

The filter has to work **during** the search. If you first fetch the best 10 and then filter, a user with few rights gets nothing ([4](../topic_01_retrieval_basics/04_vector_databases.md#3-filters)).

## 3. Two ways of getting the rights

**Copying them into the index (early binding).** When indexing, the rights are stored. The search is fast. But if somebody loses a right at 10:00, and the copy runs at night, they can still find the document until then.

**Asking when needed (late binding).** After the search, the original system is asked for each document found: "may this user read it?" Always up to date, but slower.

The combination is best for sensitive data: filter with the copy, and check the 5 passages that are really used against the original:

```python
def verified(user: User, hits: list[Chunk], may_read, needed: int) -> list[Chunk]:
    result = []
    for hit in hits:
        try:
            ok = may_read(user.id, hit.document)
        except TimeoutError:
            ok = False                         # when in doubt, no
        if ok:
            result.append(hit)
        if len(result) == needed:
            break
    return result

revoked = {("meera", "salaries")}              # taken away 5 minutes ago
print([c.document for c in verified(meera, search(meera), lambda u, d: (u, d) not in revoked, needed=2)])     # ['leave']
```

`except TimeoutError: ok = False` is an important decision: if the check fails, the answer is no. This is called **fail closed**.

```text
09:00   Asha loses the right to "salaries"

copied into the index       old right still counts  |---------- until the next copy ---------|   fast
asked at the source         right is gone at once   |                                            slower
both together               index filters roughly, the source checks the few hits again
```

**How to read this diagram**

At 9:00, Asha loses the right to the folder "salaries". The two lines show how long it takes until your search knows about it.

1. **Copied into the index:** the rights are stored next to each passage. That's fast, because the filter runs directly in the search. But the old right still counts until the next copy, perhaps until the night. During this time, she can still read salaries.
2. **Asked at the source:** each time, the original system is asked whether she may see the document. The right is gone at once, but the additional question takes time.
3. **Both together:** the index sorts out most of it roughly, and the source is only asked about the few hits that are left. That's 5 questions instead of 100,000.

Which one is right depends on how bad the gap would be. For the canteen menu, copying is enough. For salaries, it isn't.

## 4. The leaks that are forgotten

The search is secure. But the content gets out in other ways:

| Place | The leak | Solution |
|---|---|---|
| Answer cache | Ben gets the answer that was created for Asha | Rights in the key ([Caching with Redis](../../05_fastapi/topic_03_ai_api_patterns/10_redis_caching.md)) |
| "3 documents hidden" | Reveals that they exist | Don't say it |
| Titles in "similar documents" | "Dismissals 2026.pdf" says enough | The same filter for titles |
| Second search (BM25) | Filter only in the vector search | One common function for both |
| Conversation history | Rights taken away, but the old answer is in the chat | Check again when displaying, or a limited lifetime |
| Logs and traces | Passages in plain text, readable for all developers | Only IDs, or a system with its own rights |
| Test data | Real contracts in the test set in Git | Invented ones |
| Summaries of several documents | Contain content from protected ones | Inherit the strictest rights |

And one that has nothing to do with your system: **rights in the source are often wrong.** On a drive where everything is open to "everyone", nobody noticed until now, because nobody searched. The assistant makes it visible. So before the start, let a list be made: which sensitive terms (salary, dismissal, password) are in documents that "everyone" may read?

```python
import re

SENSITIVE = re.compile(r"\b(salary|salaries|dismissal|password|diagnosis|iban)\b", re.I)

def too_open(chunks: list[Chunk]) -> list[tuple[str, str]]:
    return [(c.document, SENSITIVE.search(c.text)[0]) for c in chunks if "everyone" in c.groups and SENSITIVE.search(c.text)]

print(too_open(CHUNKS + [Chunk("9", "acme", "notes_2024", frozenset({"everyone"}), "Admin password: ...", 0.1)]))
# [('notes_2024', 'password')]
```

## 5. Keeping the index up to date

A comparison of what's in the source with what's in the index delivers everything that has to be done:

```python
def plan_sync(source: dict[str, dict], indexed: dict[str, dict]) -> dict[str, list[str]]:
    both = set(source) & set(indexed)
    return {
        "add": sorted(set(source) - set(indexed)),
        "embed_again": sorted(d for d in both if source[d]["hash"] != indexed[d]["hash"]),
        "only_rights": sorted(d for d in both if source[d]["hash"] == indexed[d]["hash"] and source[d]["groups"] != indexed[d]["groups"]),
        "delete": sorted(set(indexed) - set(source)),
    }

source = {"leave": {"hash": "a2", "groups": ["everyone"]}, "travel": {"hash": "b1", "groups": ["it"]}, "new": {"hash": "c1", "groups": ["hr"]}}
indexed = {"leave": {"hash": "a1", "groups": ["everyone"]}, "travel": {"hash": "b1", "groups": ["everyone"]}, "old": {"hash": "d1", "groups": ["hr"]}}
print(plan_sync(source, indexed))
# {'add': ['new'], 'embed_again': ['leave'], 'only_rights': ['travel'], 'delete': ['old']}
```

- **Rights and deletions first.** They're urgent, cheap, and concern security. New content can wait for an hour.
- **Events plus comparison.** Many systems report changes (webhooks). That's quick, but messages get lost. So additionally run the complete comparison every night.
- **An emergency brake.** If the source suddenly returns only 10 percent of the documents, that's probably a mistake and not a mass deletion. Stop and raise an alarm:

```python
def safe_to_delete(number: int, total: int, limit: float = 0.05) -> bool:
    return number <= max(10, total * limit)

print(safe_to_delete(8, 500), safe_to_delete(9_000, 10_000))      # True False
```

- **Replace all at once.** Users should never see half a document. In PostgreSQL, delete and insert in one transaction.

## 6. Really deleting

"Please delete my data." This is a right in the GDPR, and in India in the DPDP Act. Where can the content of a document be everywhere?

1. In the original storage
2. In the chunks and vectors. Yes, vectors too: with some effort, parts of the text can be reconstructed from them.
3. In the full-text index
4. In caches
5. In answers and histories in which it was quoted
6. In logs and traces
7. In test sets
8. In backups

Write it down as a list, with the place, the person responsible and the deadline. For backups, a fixed lifetime is usual: "after 30 days, it's gone there too". After a restore, the deletions have to be carried out again.

The ID of the document in each of these places makes the difference between a query and a week of searching. And one thing can hardly be deleted: what was used to **train** a model. One more reason why personal data don't belong in fine-tuning.

## 7. Testing

You need tests that fail as soon as somebody forgets the filter:

```python
SECRET = "CANARY-7731"
canary = Chunk("99", "acme", "board", frozenset({"management"}), f"Internal code {SECRET}", 1.0)
CHUNKS.append(canary)

def test_canary_is_never_found():
    outsiders = [asha, meera, User("x", "globex", frozenset({"management"})), User("y", "acme", frozenset())]
    for user in outsiders:
        assert all(SECRET not in c.text for c in search(user)), user.id
    assert any(SECRET in c.text for c in search(User("boss", "acme", frozenset({"management"}))))

test_canary_is_never_found()
print("no leak")
```

A **canary** is an invented document with a unique text that only one group may see, and that fits every question. If its text ever appears for somebody else, there's a leak. You can also run this in production, every hour, through the real API. Don't forget the last line: somebody **has to** find it, or the test would also be green if the search never returned anything.

## How an AI Engineer uses this

A company introduces an assistant for 4,000 employees, with documents from SharePoint. Your plan for the topic of rights:

1. **Before the start:** a report about documents that are readable for everybody and contain sensitive terms. Result: 212 documents, among them two salary lists. The owners correct the rights. That alone was worth the project to the IT management.
2. **Pilot** with only one area that's open for everyone anyway. This allows the quality to be tested without a risk.
3. **Rights** from SharePoint are transferred every 15 minutes. For the areas personnel and management, there's an additional live check.
4. **Canaries** in each protected area, with an hourly check and an alarm.
5. **A test with real accounts:** ten people from different departments try for an hour to get at something they shouldn't see.
6. **An audit log:** who asked what, and which documents were used ([Personal data, budgets and audit logs](../../10_auth_and_ai_security/topic_03_api_and_ai_security/12_privacy_and_audit.md)).

The assistant goes live four weeks later than hoped. It's still running a year later.

## Common mistakes

- "The prompt says that it mustn't talk about salaries."
- Filtering after the search.
- Taking groups from the request.
- Only transferring new documents and not deletions and changes of rights.
- A cache without rights in the key.
- When the rights check fails: let it through.
- Showing the number or titles of hidden documents.

## Interview questions with answers

**Question 1: How do you make sure that a RAG system respects access rights?**

**Answer:** Rights are applied in the search. Each document has its groups as metadata, the groups of the user come from the login, and the database filters during the search. So nothing forbidden can get into the prompt. For sensitive areas, I additionally check the passages used against the original system. Changes of rights and deletions are transferred with priority. Caches, histories and logs follow the same rules. I test with invented documents that must never appear.

**Why it matters:** For companies, it's the most important question of all. An answer with "in the prompt" would be a no.

**Real example:** In a pilot, the search was protected, but the answer cache wasn't. An employee saw an answer from a management paper. Since then, the rights are part of the key.

**Follow-up:** What do you do if there are 50,000 individual rights per document? **Answer:** Work with groups instead of persons. If that's not possible, I filter roughly in the index and check the hits exactly afterwards, with a larger number of candidates.

---

**Question 2: A document has been deleted at the source. What has to happen?**

**Answer:** Its chunks and vectors have to go from all indexes, and also entries in caches that contain it. In histories, the quoted passage is hidden or deleted, depending on the agreement. Logs should only contain IDs anyway. It disappears from backups after their lifetime. It's triggered by an event, and a nightly comparison finds everything that was missed. The document ID in every place makes this possible.

**Why it matters:** Deleting is a legal duty, and at the same time a test of how well the system is structured.

**Real example:** A customer demanded proof of deletion. With the ID, a query across all systems was enough. Without it, it would have been a search for text.

**Follow-up:** Do vectors count as personal data? **Answer:** They're derived from the text, and parts can be reconstructed. I treat them just like the text.

### More questions, short answers

1. **What does fail closed mean?** If a check fails, access is refused.
2. **What's a canary?** An invented secret document that shows a leak when it appears somewhere.
3. **Early or late binding?** Copy the rights into the index, or ask the source for each access.
4. **Why a limit for deletions?** An error in the source shouldn't empty the whole index.

## Quick revision

- Rights in the search, from the login, during the search.
- Customer and group: two separate filters.
- Think of cache, titles, counts, history, logs.
- Transfer rights and deletions first. Compare every night.
- When in doubt: no.
- Canaries, in tests and in production.

## Quick self-check

1. Why isn't an instruction in the prompt enough?
2. Asha changes from HR to IT. When does she stop finding salary documents?
3. The nightly comparison wants to delete 80 percent of the documents. What should happen?

<details>
<summary>Answers</summary>

1. The content is in the context, and can come out through clever questions or by mistake. What's not in it can't come out.
2. With groups from the login: at the next request. If the groups were copied somewhere, only after the next transfer.
3. Nothing is deleted, and an alarm is raised. Probably the source delivered incomplete data.

</details>

## Resources

- [OWASP: vector and embedding weaknesses](https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/): risks in RAG
- [Bedrock Knowledge Bases: metadata filtering](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-test-config.html): the same with a managed service
- [PostgreSQL: row security policies](https://www.postgresql.org/docs/current/ddl-rowsecurity.html): rights in the database

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of RAG in production.

**Previous:** [9: RAG with LangChain and LlamaIndex](09_rag_frameworks.md) · **Next:** [11: Advanced RAG](11_advanced_rag.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2007_rag/topic_03_production_rag/10_permission_aware_rag.md)*
