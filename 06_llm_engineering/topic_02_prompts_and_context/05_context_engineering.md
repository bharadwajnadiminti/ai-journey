# 5: Context engineering

**[Topic 2: Prompts, context and output](../README.md#topic-2-prompts-context-and-output)** · **Sub-topic 5 of 12** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [4: Prompting](04_prompting.md) · **Next:** [6: Structured output](06_structured_output.md)

---

## Overview

A prompt is the wording of the task. **Context** is everything the model sees: instructions, documents, history, results of tools, examples. Context engineering means choosing, for every call, the right things from all that you could send. For real applications, this is the more important skill, because most wrong answers come from missing, outdated or superfluous context, and not from a bad wording.

**After this sub-topic you can**

- list what's in the window, and give each part a budget
- shorten a history without losing what's important
- say in which order things should stand
- explain why more context can make the answer worse
- keep the context small in long-running agents

**Why an AI Engineer needs it:** the model gets exactly what you put in, and nothing else. When an answer is wrong, "what did it see?" is the first question, and in most cases the answer to it already explains the mistake.

## 1. What's in the window

```mermaid
flowchart TD
    subgraph W["Context window"]
        S["System prompt: 800"]
        T["Descriptions of the tools: 1,200"]
        D["Passages from documents: 2,500"]
        H["History: 1,500"]
        Q["Question: 50"]
        R["Room for the answer: 1,000"]
    end
```

**How to read this diagram**

The large box is the context window, that is, everything that the model sees in one call. The numbers are tokens.

1. **System prompt:** 800.
2. **Descriptions of the tools:** 1,200. These are easily forgotten, but they're sent along every time, even if no tool is used.
3. **Passages from documents:** 2,500. Usually the largest part.
4. **History:** 1,500.
5. **The question:** 50. The actual question is the smallest part of all.
6. **Room for the answer:** 1,000. The answer has to fit into the same window.

Together, that's about 7,000 tokens for a question with 50. If you want to save something, don't begin with the question. Look at the documents and the tools first. Print these numbers once for your own application. Nearly everybody is surprised.

The window of a current model is large. Still, treat it as if it were scarce, for three reasons:

- **Cost and time** grow with every token.
- **Attention is spread out.** With more content, models overlook details more easily. This is sometimes called **context rot**. If 5 of 60 passages are important, finding them is part of the task that the model has to solve on top.
- **Contradictions.** If both the old and the new version of a rule are in it, the model has to guess which one counts.

The goal: the smallest amount of context with which the task can be solved well.

## 2. A budget

Give each part a maximum, so that a long history doesn't push out the documents:

```python
from dataclasses import dataclass

def tokens(text: str) -> int:
    return max(1, len(text) // 4)          # rough; in real life, the counter of the provider

@dataclass
class Part:
    name: str
    items: list[str]          # the most important first
    budget: int

def fill(part: Part) -> tuple[list[str], int]:
    chosen, used = [], 0
    for item in part.items:
        size = tokens(item)
        if used + size > part.budget:
            break
        chosen.append(item)
        used += size
    return chosen, used

passages = Part("passages", ["Leave: 24 days per year. " * 10, "Carrying over: until March. " * 10,
                             "Special leave for weddings. " * 10, "History of the company. " * 40], budget=200)
chosen, used = fill(passages)
print(len(chosen), "of", len(passages.items), "passages,", used, "tokens")     # 2 of 4 passages, 132 tokens
```

Whole items or none: half a passage or half a message often does more harm than none.

Log which parts were used and how many were left out. If the answer is wrong, you'll see at once that the decisive passage was number 5 and there was only room for 4.

## 3. The history

A conversation of 60 messages doesn't have to be sent completely each time. There are four ways:

**a) The last N messages.** Simple, and enough for many cases. Make sure that you don't begin with an answer whose question is missing, and don't separate tool calls from their results. If your history contains the complete answers with their blocks, as in [2: Calling LLM APIs](../topic_01_llm_foundations/02_calling_llm_apis.md), keep only the text of the older ones. Current Claude models refuse a block with thinking if something in front of it has been removed.

**b) As many as fit in the budget**, counted from the newest one backwards.

**c) Summarise the old part**, and keep the new part word for word:

```python
def compress(history: list[dict], keep: int, summarise) -> list[dict]:
    if len(history) <= keep:
        return history
    start = len(history) - keep
    while start < len(history) and history[start]["role"] != "user":
        start += 1                                        # begin with a question
    old, recent = history[:start], history[start:]
    summary = summarise("\n".join(f"{m['role']}: {m['content']}" for m in old))
    first = {"role": "user", "content": f"<summary_of_earlier_conversation>\n{summary}\n</summary_of_earlier_conversation>\n\n{recent[0]['content']}"}
    return [first] + recent[1:]

history = [{"role": r, "content": f"{r} message {n}"} for n in range(1, 6) for r in ("user", "assistant")]
short = compress(history, keep=3, summarise=lambda text: f"({len(text.splitlines())} messages about leave)")
for message in short:
    print(message["role"], "|", message["content"].replace("\n", " ")[:90])
```

```text
user | <summary_of_earlier_conversation> (8 messages about leave) </summary_of_earlier_conversati
assistant | assistant message 5
```

What belongs in such a summary? Not a nice text, but what's needed to continue: the goal, decisions, facts such as numbers and names, what's been tried, and what's open. Write this into the prompt for summarising. "Summarise the conversation" gives you a retelling in which exactly the order number is missing.

**d) Look it up when needed.** Store the history in the database, and search in it when something from earlier is asked for. This is the way for conversations over weeks ([Memory and planning](../../09_agents_and_mcp/topic_01_agent_foundations/04_memory_and_planning.md)).

Some providers offer the summarising as a function of their API (**compaction**). It's convenient, but you have less influence on what's kept.

```text
a) last N        [ 1  2  3  4  5 | 6  7  8 ]          only 6 to 8 are sent
b) budget        [ 1  2  3 | 4  5  6  7  8 ]          as many as fit, counted from the back
c) summary       [ (1 to 5 in short) | 6  7  8 ]      old things in short form, new ones word for word
d) look it up    [ 2 | 6  7  8 ]                      2 was fetched because the question needs it
```

**How to read this diagram**

A conversation has 8 messages, and not all of them should be sent. In the square brackets are the four ways of dealing with this. What's to the right of the line goes to the model.

1. **a) The last N:** only 6, 7 and 8. Simple, but if the name of the customer was in message 2, it's gone.
2. **b) Budget:** you count from the back until, for example, 2,000 tokens are reached. With short messages, more of them fit.
3. **c) Summary:** a small model shortens 1 to 5 to a few sentences. The newest ones stay word for word. The name survives, but details can get lost, and it costs an additional call.
4. **d) Look it up:** only what fits the current question is fetched from the old messages. Here, it's number 2.

Start with b). It's easy to build and never goes over the limit. Only change to c) or d) when real conversations show that something is missing.

## 4. The order

- **What never changes at the beginning**: rules, tools, fixed documents. This makes prompt caching possible.
- **Long documents before the question.** With long inputs, answers are often better if the question comes at the end, directly before the answer.
- **The most important passages at the edges.** In long texts, models tend to pay more attention to the beginning and end than to the middle (**lost in the middle**). With newer models, this is weaker but still measurable. With 5 passages, it hardly matters. With 50, it does.

```python
def build_context(passages: list[dict], question: str) -> str:
    blocks = "\n".join(
        f'<document id="{n}" title="{p["title"]}" updated="{p["updated"]}">\n{p["text"]}\n</document>'
        for n, p in enumerate(passages, start=1)
    )
    return f"<documents>\n{blocks}\n</documents>\n\nQuestion: {question}"

print(build_context([{"title": "Leave policy", "updated": "2026-05-01", "text": "24 days per year."}],
                    "How many days of leave do I get?"))
```

```text
<documents>
<document id="1" title="Leave policy" updated="2026-05-01">
24 days per year.
</document>
</documents>

Question: How many days of leave do I get?
```

The title and the date are no decoration. Without a date, the model can't decide which of two versions is newer. Without a title, "it applies to all employees" is meaningless, because nobody knows what "it" is.

## 5. What the model can't know

Some things seem obvious to you, and the model doesn't know them:

- **Today's date.** "Is my trial period over?" can't be answered without it.
- Who's asking: role, department, country, language.
- Which product or which page the user is on at the moment.
- Abbreviations of your company.

Add what's needed for the task. Not everything you know about the user. That costs tokens and is a question of data protection ([Personal data, budgets and audit logs](../../10_auth_and_ai_security/topic_03_api_and_ai_security/12_privacy_and_audit.md)).

Put changing things such as the date behind the fixed part. A time with seconds at the very beginning makes any caching impossible.

## 6. Long context or search?

With a window of a million tokens, you could simply send all the documents. When is this sensible?

| Situation | Better |
|---|---|
| One contract of 80 pages, several questions about it | Send it completely, with prompt caching |
| 40 pages of handbook that rarely change | Send them completely. A search isn't worth the effort |
| 5,000 documents | Search ([What RAG is and when to use it](../../07_rag/topic_01_retrieval_basics/01_rag_overview.md)) |
| Documents with different access rights | Search with a filter |
| "Compare all contracts with each other" | Work through them one by one, then combine the results |

A good rule: up to about 100 pages, first try it without a search. It's simpler, and nothing can be missed.

```mermaid
flowchart TB
    A{"Does everything fit<br/>into the window?"} -->|"no"| S["search: RAG"]
    A -->|"yes"| B{"many different questions<br/>every day?"}
    B -->|"yes, and little of it<br/>is needed each time"| S
    B -->|"no, or the same<br/>document again and again"| L["send it completely<br/>and cache it"]
```

**How to read this diagram**

You have documents and want to answer questions about them. Answer the questions from top to bottom.

1. **Does everything fit into the window?** If not, you have no choice: you need a search, so RAG.
2. **It does fit. Do many different questions come in every day, and each needs only a little of it?** Then a search is worth it too. Otherwise, you pay for 100,000 tokens each time, although three paragraphs would be enough.
3. **If not,** for example when somebody asks ten questions about the same contract: send it completely and use the cache. That's less work, and the search can't miss anything.

Many people build RAG by reflex. For a single contract of 30 pages, that's effort without a benefit.

## 7. Agents: the context grows by itself

An agent calls tools, and every result ends up in the history. After 30 steps, there are 80,000 tokens, most of them old. What helps:

- **Keep results short.** A tool returns the 10 relevant lines and not the whole file.
- **Drop old results.** What was read 20 steps ago is replaced by "[result removed, can be fetched again]".
- **Write notes.** The agent keeps a file with its goal, plan and findings. This survives every shortening.
- **References instead of contents.** `report_17.csv (12,000 rows)` in the context, and the content only when it's needed. This is called **just in time**.
- **Instructions only when they're needed.** The model sees a list of short descriptions and opens the one that fits. This is what skills are for ([Agent Skills](../../09_agents_and_mcp/topic_03_mcp_and_production/10_agent_skills.md)).
- **Helpers with their own window.** A subordinate agent reads 40 files and returns half a page ([Several agents](../../09_agents_and_mcp/topic_02_langgraph_and_multi_agent/07_multi_agent.md)).

```python
def drop_old_results(messages: list[dict], keep_last: int = 3) -> list[dict]:
    positions = [i for i, m in enumerate(messages) if m["role"] == "tool"]
    old = set(positions[:-keep_last]) if keep_last else set(positions)
    return [{**m, "content": f"[removed: result of {m['name']}, call it again if needed]"} if i in old else m
            for i, m in enumerate(messages)]

log = [{"role": "tool", "name": f"read_file_{n}", "content": "x" * 4_000} for n in range(10)]
print(sum(tokens(m["content"]) for m in log), "->", sum(tokens(m["content"]) for m in drop_old_results(log)))
# 10000 -> 3098
```

There's a catch: every change to the beginning of the history destroys the prompt cache. So don't shorten a little with each step, but rarely and a lot at once.

## 8. Look at it

The most effective tool is simple: print the complete context for a wrong answer and read it, like a person who has to solve the task. In most cases, you'll notice within a minute:

- the passage is missing (a problem of the search)
- it's there, but without the heading, and so not understandable
- there are two contradictory versions
- the instruction is buried under 6,000 tokens of tool output
- the question refers to something that's been cut out

Build this view into your application early: a button "show the context" for developers, or a trace ([Tracing and monitoring](../../08_evals_and_observability/topic_03_evals_in_production/08_tracing_and_monitoring.md)).

## How an AI Engineer uses this

An assistant for sales answers worse and worse in long conversations. The first idea in the team: a larger model. You look at the context of ten bad answers:

| Part | Tokens on average | Observation |
|---|---|---|
| System prompt | 900 | fine |
| History | 14,000 | the last 80 messages, with complete tables from the CRM |
| Passages | 6,000 | 15 passages, on average 3 useful |
| Question | 20 | "and for the other customer?" |

Three changes:

1. Tables in old messages are replaced by a reference. History: 2,500 tokens.
2. 5 passages after reranking instead of 15.
3. The question is rewritten into a complete one before the search: "What discount does Acme Ltd get?" ([Query rewriting](../../07_rag/topic_02_better_retrieval/06_query_transformation.md)).

The answers get better, the costs fall by 60 percent, and the model stayed the same.

## Common mistakes

- "The window is large enough, so we send everything."
- Shortening the history in the middle of a tool call. Many APIs then return an error.
- Passages without a title, source or date.
- A summary without the numbers, names and decisions.
- The current time at the beginning of the system prompt.
- Changing the model before looking at what it got.

## Interview questions with answers

**Question 1: What's context engineering, and how does it differ from prompt engineering?**

**Answer:** With prompt engineering, I work on the wording of the instructions. With context engineering, I decide which information the model sees in a certain call: which documents, how much history, which tool results, in what order and with what budget. In a real application, most of the context is created automatically. So it's a piece of software, with rules and tests, and not a text.

**Why it matters:** For RAG and agents, the quality depends mostly on this.

**Real example:** An assistant quoted outdated prices. The prompt was good. The search delivered the old and the new price list, both without a date.

**Follow-up:** How do you test it? **Answer:** I check, for test questions, whether the necessary information was in the context, separately from whether the answer was right. Then I know which part needs work.

---

**Question 2: A conversation gets too long for the window. What are your options?**

**Answer:** Keep the last messages, with a token budget. Summarise older ones, with fixed points: goal, decisions, facts, open items. Remove old tool results. Or put everything in a database and fetch what's needed. Often I combine them: a summary plus the last 10 messages plus a search. I pay attention that calls and results of tools stay together, and that I don't shorten in every step, because of caching.

**Why it matters:** Every chat product runs into this limit.

**Real example:** After a simple cut, a bot asked for the order number for the third time, although it was in the second message. Since then, facts such as numbers are stored in separate fields and always sent along.

**Follow-up:** What's the danger of summaries? **Answer:** Details get lost or changed, and this mistake stays in all the following turns. So I keep the original in the database, and store important facts separately.

### More questions, short answers

1. **What does "lost in the middle" mean?** Content in the middle of long inputs is used less reliably.
2. **Why a date for each document?** So that the model can choose the newer of two versions.
3. **When is it better to send the whole document?** With small amounts of text, and when nothing may be missed.
4. **What does "just in time" mean for agents?** They hold references, and load the content only when they need it.

## Quick revision

- The smallest context with which the task can be solved.
- A budget for each part, whole items only.
- Fixed things first, question last.
- Title, date and source for every passage.
- History: newest word for word, older ones as a summary with facts.
- For a wrong answer: first read what the model saw.

## Quick self-check

1. Why shouldn't the current time be at the very beginning?
2. A colleague wants to use 40 passages instead of 5, "to be safe". What do you say?
3. What has to be in the summary of a support conversation?

<details>
<summary>Answers</summary>

1. The beginning would be different with every call, and prompt caching wouldn't work.
2. It gets more expensive and slower, and the important passage may be overlooked. Measure 5, 10 and 40 with the same questions.
3. The customer's goal, order and customer numbers, what's been tried, decisions and promises, and what's still open.

</details>

## Resources

- [Anthropic: effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents): the reasons and techniques
- [Lost in the Middle](https://arxiv.org/abs/2307.03172): the study on the order
- [Chroma: context rot](https://research.trychroma.com/context-rot): how quality falls with length

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Prompts, context and output.

**Previous:** [4: Prompting](04_prompting.md) · **Next:** [6: Structured output](06_structured_output.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2006_llm_engineering/topic_02_prompts_and_context/05_context_engineering.md)*
