# 6: Query rewriting

**[Topic 2: Better retrieval](../README.md#topic-2-better-retrieval)** · **Sub-topic 6 of 11** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [5: Hybrid search and reranking](05_hybrid_search_reranking.md) · **Next:** [7: Prompts, sources and refusals](07_rag_answers.md)

---

## Overview

Users don't write questions the way a search would like them. "And for interns?" is only understandable with the history. "It's not working again" contains no usable word. "What's the difference between the old and the new travel policy?" needs two searches. Before searching, you can improve the question: complete it, divide it, or send it to the right source.

**After this sub-topic you can**

- turn a follow-up question into a complete one
- write several variants of a question and combine the results
- divide a complicated question into partial questions
- route questions to the right source
- decide which of these techniques is worth its waiting time

**Why an AI Engineer needs it:** in every chat with documents, the second message is the first test. Without completing the question, the search finds nonsense for "and for interns?", although it works perfectly otherwise.

## 1. Completing follow-up questions

```mermaid
flowchart LR
    H["History:<br/>How many days of leave<br/>do employees get?"] --> R["Small model"]
    Q["And for interns?"] --> R
    R --> S["How many days of leave<br/>do interns get?"] --> V["Search"]
```

**How to read this diagram**

In a chat, somebody asks "And for interns?". On its own, this sentence means nothing, and a search for it finds something at random.

1. **The history and the new question** go to a small model together.
2. **It writes a complete question out of it:** "How many days of leave do interns get?"
3. **Only this question goes to the search.** Now it contains the words that matter.

The user doesn't see the rewritten question. But write it into your log, because if a wrong document is found, this is the first place to look.

A small, fast model is enough for this, because it's an easy task. It should take less than half a second, since the user is waiting and the actual answer hasn't even started yet.

```python
REWRITE = """Rewrite the last question so that it can be understood without the conversation.
Replace words such as "it", "that" and "there" by what they stand for.
Keep names, numbers and codes exactly. Keep the language of the user.
Add nothing that isn't in the conversation. If the question is already complete, return it unchanged.
Return only the question."""

def build_rewrite(history: list[dict], question: str, last: int = 4) -> str:
    talk = "\n".join(f"{m['role']}: {m['content']}" for m in history[-last:])
    return f"<conversation>\n{talk}\n</conversation>\n\n<last_question>\n{question}\n</last_question>"

def needs_rewrite(history: list[dict], question: str) -> bool:
    if not history:
        return False
    text = question.lower()
    refers = {"it", "that", "this", "they", "them", "there", "he", "she", "one", "also", "and", "what about"}
    return len(text.split()) < 6 or any(w in refers for w in text.replace("?", "").split())

history = [{"role": "user", "content": "How many days of leave do employees get?"},
           {"role": "assistant", "content": "24 days per year."}]
print(needs_rewrite([], "And for interns?"), needs_rewrite(history, "And for interns?"),
      needs_rewrite(history, "How do I reset my password in the customer portal?"))
# False True False
```

A small, fast model is enough for the rewriting. The check beforehand saves the call when it isn't needed, for example for the first message.

Three rules from practice:

- **Search with the rewritten question, but answer the original.** Give the model the original wording and the history, so that the tone fits.
- **Show the rewritten question in the log.** When something is found wrongly, this is often the reason.
- **Keep codes and names.** A model likes to correct "E1042" or an unusual name. Check it in the code:

```python
import re

def lost_terms(original: str, rewritten: str) -> list[str]:
    special = re.findall(r"\b(?:[A-Z]+[-_]?\d[\w-]*|\d{3,})\b", original)
    return [t for t in special if t not in rewritten]

print(lost_terms("What about E1042 on SRV-07?", "What does error E1024 on SRV-07 mean?"))     # ['E1042']
```

If a term has been lost, use the original question.

## 2. Several variants

One wording may miss the text by chance. With **multi-query**, a model writes three different versions, you search with all of them and combine the results with RRF ([5: Hybrid search and reranking](05_hybrid_search_reranking.md)):

```python
from collections import Counter

def fuse(rankings: list[list[str]], k: int = 60) -> list[str]:
    scores = Counter()
    for ranking in rankings:
        for position, doc in enumerate(ranking, start=1):
            scores[doc] += 1 / (k + position)
    return [d for d, _ in scores.most_common()]

INDEX = {
    "My laptop is slow": ["d9", "d3"],
    "Improving the performance of a notebook": ["d1", "d3"],
    "Computer reacts slowly after an update": ["d1", "d7"],
}
print(fuse(list(INDEX.values())))        # ['d1', 'd3', 'd9', 'd7']
```

d1 wasn't found by the original question, but by two variants. That's the gain: a better recall. The price: one model call before the search. If you already have a hybrid search and a reranker, multi-query often brings only a little more. Measure it.

## 3. Dividing complicated questions

"Do employees in India get more leave than in Germany, and how much of it can be carried over?" No single passage answers this. **Decomposition** divides the question:

```python
from pydantic import BaseModel, Field

class Plan(BaseModel):
    reason: str = Field(description="One sentence: why is it divided like this?")
    questions: list[str] = Field(description="1 to 4 questions, each can be searched on its own. "
                                             "Only one if the question is simple.")

plan = Plan(reason="Two countries and two properties",
            questions=["How many days of leave do employees in India get?",
                       "How many days of leave do employees in Germany get?",
                       "How much leave can be carried over to the next year?"])

def search_all(plan: Plan, search, per_question: int = 3) -> list[str]:
    chosen = []
    for question in plan.questions:
        chosen += [c for c in search(question)[:per_question] if c not in chosen]
    return chosen

fake = {"India": ["in-1", "in-2"], "Germany": ["de-1"], "carried": ["co-1", "in-2"]}
print(search_all(plan, lambda q: next(v for k, v in fake.items() if k in q)))      # ['in-1', 'in-2', 'de-1', 'co-1']
```

The partial questions can be searched at the same time. The fixed number per question makes sure that both countries appear in the prompt. With a single search, all five passages could be about India.

If the second question depends on the answer to the first ("Who's the manager of the department that wrote the travel policy?"), it only works one after the other. This is called **multi-hop**. There, an agent that searches several times by itself is better suited ([11: Advanced RAG](../topic_03_production_rag/11_advanced_rag.md)).

```mermaid
flowchart LR
    Q["More leave in India than in Germany,<br/>and how much can be carried over?"] --> A["leave in India"]
    Q --> B["leave in Germany"]
    Q --> C["carrying over leave"]
    A --> S["search each one,<br/>at the same time"]
    B --> S
    C --> S
    S --> R["one answer from<br/>all the passages"]
```

**How to read this diagram**

There are really three questions hidden in this one. A single search would find a bit of everything and nothing properly.

1. **The question is divided** into three simple ones: leave in India, leave in Germany, and carrying it over.
2. **Each one is searched separately,** at the same time. So it takes hardly any longer than a single search.
3. **All the passages together** go to the model, which writes one answer from them.

How do you know that you need this? If answers to comparisons are often one-sided, for example if everything about India is right and Germany is missing, then this is usually the reason.

Don't divide every question. For "How many days of leave do I get?", it only costs time and brings nothing.

## 4. HyDE: searching with an invented answer

Questions and answers are worded differently. **HyDE** (hypothetical document embeddings) has the model write an invented answer and searches with it, because it looks more like the document you're looking for:

```text
Question:  Why is my laptop so slow after the update?
Invented:  After an update, the system may be slow for a while, because files are indexed in the
           background. Leave the device connected to the power for an hour ...
           -> embedding of THIS text -> search
```

The facts in it may be wrong. It's only used for searching, and thrown away afterwards. It helps with short questions about long, explanatory texts. It does harm when the model invents a wrong direction, for example for internal abbreviations. Since good embedding models are trained for questions and passages, HyDE is needed less often.

```mermaid
flowchart LR
    Q["question"] --> M["model invents<br/>an answer"] --> E["embed the<br/>invented answer"] --> S["search"] --> D["real passages"] --> A["answer from the<br/>real passages only"]
```

**How to read this diagram**

The idea sounds strange at first: you search with an answer that has been invented. Read it from left to right.

1. **The model invents an answer** to the question, without knowing any documents.
2. **This invented text is turned into a vector.**
3. **The search** looks for real passages that are similar to it.
4. **The final answer is written only from the real passages.**

Why does it help? A short question looks quite different from a long explanation in a handbook. An invented explanation looks much more like a real one, even if the facts in it are wrong. So their vectors lie closer together.

The invented text is only the bait. It never appears in the answer.

## 5. Extracting filters

"What did we agree with Acme in 2025 about payment terms?" contains two filters that a vector search doesn't understand: customer and year. Have them extracted, and use them as real conditions:

```python
from typing import Literal

class SearchRequest(BaseModel):
    text: str = Field(description="What to search for, without the filters")
    customer: str | None = Field(description="Customer name exactly as in the list, null if none is named")
    year: int | None
    kind: Literal["contract", "policy", "ticket"] | None

KNOWN_CUSTOMERS = {"Acme Ltd", "Globex"}

def to_filters(request: SearchRequest) -> dict:
    filters = {}
    if request.customer in KNOWN_CUSTOMERS:              # never trust it without a check
        filters["customer"] = request.customer
    if request.year and 2000 <= request.year <= 2100:
        filters["year"] = request.year
    if request.kind:
        filters["kind"] = request.kind
    return filters

print(to_filters(SearchRequest(text="payment terms", customer="Acme Ltd", year=2025, kind=None)))
# {'customer': 'Acme Ltd', 'year': 2025}
```

If a search with filters finds nothing, search again without them and say so: "I found nothing from 2025, but I did from 2024."

**Access rights must never come from here.** They come from the login, and are always added ([10: Permissions, updates and deletion](../topic_03_production_rag/10_permission_aware_rag.md)).

## 6. Routing: the right source

Not every question belongs in the document search:

| Question | Where to |
|---|---|
| "How many days of leave do I have left?" | HR system, through a tool |
| "What does the travel policy say?" | Documents |
| "How many tickets were there in May?" | Database |
| "Thanks!" | No search, a short answer |
| "Write me a poem" | Politely decline |

```python
def route(question: str) -> str:
    q = question.lower().strip()
    if q.rstrip("!. ") in {"thanks", "thank you", "hi", "hello", "ok"}:
        return "small talk"
    if re.search(r"\bhow many\b.*\b(tickets|orders|contracts)\b", q):
        return "database"
    if re.search(r"\bmy\b.*\b(balance|leave|salary|orders?)\b", q) or "do i have left" in q:
        return "tool"
    return "documents"

for q in ("Thanks!", "How many tickets were there in May?", "How many days of leave do I have left?", "Who approves travel?"):
    print(route(q), "|", q)
```

```text
small talk | Thanks!
database | How many tickets were there in May?
tool | How many days of leave do I have left?
documents | Who approves travel?
```

Rules take you surprisingly far. If they're no longer enough, a small model decides, with a fixed list of targets. Or you give the model the sources as tools and let it choose ([Tool calling](../../06_llm_engineering/topic_02_prompts_and_context/07_tool_calling.md)).

```mermaid
flowchart TB
    Q["question"] --> R{"router"}
    R -->|"my own data"| T["tool"]
    R -->|"rules, how-to"| D["document search"]
    R -->|"numbers, how many"| S["SQL"]
    R -->|"small talk"| M["answer directly"]
```

**How to read this diagram**

Not every question belongs in the document search. The router in the middle decides where it goes.

1. **My own data:** "How many days of leave do I have left?" That's in the HR system, so a tool.
2. **Rules and instructions:** "How do I apply for leave?" That's in the documents.
3. **Numbers:** "How many tickets were there in May?" A document search can't count. The database can, with SQL.
4. **Small talk:** "Thank you!" No search needed at all.

The router can be a small model, or a few simple rules. Test it separately, because a wrong decision here can't be repaired by anything that follows.

If it isn't sure, let it take the document search. That's the safest standard way in most applications.

## 7. Which is worth it?

| Technique | Extra time | When |
|---|---|---|
| Completing the question | 0.3 to 0.8 s | In every chat |
| Extracting filters | 0.3 to 0.8 s | If users name dates, customers, products |
| Routing | 0 to 0.5 s | With several sources |
| Several variants | 0.5 to 1 s | Low recall, vague questions |
| Dividing | 0.5 to 1.5 s | Comparisons, several parts |
| HyDE | 1 to 2 s | Rarely, after a measurement |

You can do several of them **in one** call: complete, filters, route and partial questions in one schema. That costs the waiting time only once.

## How an AI Engineer uses this

In an evaluation, single questions get 90 percent, but in real chats, users are dissatisfied. The test set only contained first questions. You take 40 follow-up questions from the log:

```text
                                   recall@5
first questions                      0.90
follow-up questions, unchanged       0.38
follow-up questions, rewritten       0.84
```

After introducing the rewriting, you look at the remaining mistakes. In six cases, the model had transferred the topic of the previous question to a completely new one: after a talk about leave, "How do I book a flight?" became "How do I book a flight during my leave?". You add a rule and two examples: "If the question begins a new topic, return it unchanged." 0.89.

The lesson: every test set for a chat needs conversations, and not only questions.

## Common mistakes

- Testing without follow-up questions.
- Rewriting every question, including the first one and "thanks".
- Showing the user an answer to the rewritten question that doesn't fit their wording.
- Taking filters from the model without checking.
- All techniques at the same time. The answer then begins after five seconds.
- Not logging the rewritten question.

## Interview questions with answers

**Question 1: How do you deal with follow-up questions in a RAG chat?**

**Answer:** Before the search, a small model turns the question together with the last messages into a question that's understandable alone. I search with it. For the answer, I give the main model the original question and the history. I skip the step if there's no history. I check in the code that numbers and codes are kept. And I measure follow-up questions separately.

**Why it matters:** It's the most common difference between a demo and a real chat.

**Real example:** "And in Germany?" led to general texts about Germany, instead of leave rules in Germany.

**Follow-up:** Couldn't you simply embed the whole history? **Answer:** That blurs the vector. Older topics mix with the current question. For very short histories, it can work, but the rewriting is more reliable.

---

**Question 2: A user asks for a comparison of two documents. What does your system do?**

**Answer:** A single search might deliver passages from only one of them. So I divide the question into partial questions, one per document or aspect, search for each separately, and reserve places in the prompt for each. The model then gets both sides, clearly labelled. For complete comparisons of long documents, I go through a list of criteria and compare each one.

**Why it matters:** Comparisons are common in practice, and simple RAG fails at them.

**Real example:** "What has changed in the new travel policy?" For this, search isn't the right tool at all. We compared the two versions directly, section by section.

**Follow-up:** How do you recognise that a question has to be divided? **Answer:** The model that rewrites the question decides it in the same step, with a schema: one question or up to four.

### More questions, short answers

1. **What's HyDE?** Searching with an invented answer instead of the question.
2. **What does multi-hop mean?** The second search depends on the result of the first.
3. **Why several variants?** One wording can miss the text by chance.
4. **What must never be extracted from the question?** The access rights.

## Quick revision

- Chat: always complete follow-up questions.
- Search with the rewritten one, answer the original one.
- Divide comparisons, with fixed places per part.
- Turn filters into real conditions, after a check.
- Not every question needs the document search.
- Everything in one call, and measure each technique.

## Quick self-check

1. The question is "Does that also apply to part-time?" What has to happen before the search?
2. "Which contracts expire in June?" Is multi-query the right technique?
3. Why do you keep the original question?

<details>
<summary>Answers</summary>

1. "That" has to be replaced by what it stands for, for example "Do 24 days of leave also apply to part-time employees?".
2. No. It's a filter by date, so a query in the database or on the metadata.
3. The answer should fit what the user really wrote. And if the rewriting was wrong, the model can notice it.

</details>

## Resources

- [HyDE paper](https://arxiv.org/abs/2212.10496): searching with an invented document
- [LangChain: query transformations](https://blog.langchain.com/query-transformations/): an overview with pictures
- [LlamaIndex documentation](https://developers.llamaindex.ai/python/framework/): ready-made building blocks for dividing and routing

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Better retrieval.

**Previous:** [5: Hybrid search and reranking](05_hybrid_search_reranking.md) · **Next:** [7: Prompts, sources and refusals](07_rag_answers.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2007_rag/topic_02_better_retrieval/06_query_transformation.md)*
