# 5: LangGraph basics

**[Topic 2: LangGraph and several agents](../README.md#topic-2-langgraph-and-several-agents)** · **Sub-topic 5 of 12** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [4: Memory and planning](../topic_01_agent_foundations/04_memory_and_planning.md) · **Next:** [6: Human approval and guardrails](06_human_in_the_loop.md)

---

## Overview

**LangGraph** describes an application as a graph: **nodes** do something, **edges** say what comes next, and a **state** is passed from node to node. That sounds like more effort than a loop, and for simple agents it is. It pays off when a run has to be interrupted, saved, continued tomorrow or shown step by step. This is exactly what LangGraph is made for.

**After this sub-topic you can**

- define state, nodes and edges
- explain how several nodes write into the same field
- build branches, loops and parallel steps
- save the state and continue later
- decide when LangGraph is worth it

**Why an AI Engineer needs it:** LangGraph is currently the most frequently demanded agent framework in job advertisements. The ideas behind it (state, saving, continuing) are also found in every other system for long-running processes.

Version in these notes: LangGraph 1.3 (December 2026).

## 1. The first graph

```shell
uv add langgraph
```

A support message is classified and then handled in two different ways:

```python
from typing import Annotated, Literal, TypedDict
from operator import add
from langgraph.graph import END, START, StateGraph

class State(TypedDict):
    message: str
    kind: str
    answer: str
    log: Annotated[list[str], add]              # new entries are appended

def classify(state: State) -> dict:
    kind = "refund" if "money back" in state["message"].lower() else "question"
    return {"kind": kind, "log": [f"classified as {kind}"]}

def refund(state: State) -> dict:
    return {"answer": "I've passed this on to the team for refunds.", "log": ["refund handled"]}

def question(state: State) -> dict:
    return {"answer": "You'll find this in the help under Settings.", "log": ["question answered"]}

def choose(state: State) -> Literal["refund", "question"]:
    return state["kind"]

builder = StateGraph(State)
builder.add_node("classify", classify)
builder.add_node("refund", refund)
builder.add_node("question", question)
builder.add_edge(START, "classify")
builder.add_conditional_edges("classify", choose)
builder.add_edge("refund", END)
builder.add_edge("question", END)
graph = builder.compile()

result = graph.invoke({"message": "I want my money back!", "log": []})
print(result["answer"], result["log"])
# I've passed this on to the team for refunds. ['classified as refund', 'refund handled']
```

```mermaid
flowchart LR
    S(["START"]) --> C["classify"]
    C -.->|"refund"| R["refund"]
    C -.->|"question"| Q["question"]
    R --> E(["END"])
    Q --> E
```

**How to read this diagram**

The boxes are nodes, that is, functions that you've written. The arrows show what comes after what.

1. **START** is the entrance.
2. **`classify`** looks at the request and decides what it's about.
3. **The two dotted arrows are conditional.** Only one of them is used: with "refund", it goes to the upper node, and with "question" to the lower one.
4. **Both ways lead to END.**

A solid arrow always applies, and a dotted one only under a condition. When you have LangGraph draw your own graph, you'll see the same two kinds. Use this drawing: a forgotten connection can be seen at once in the picture, and hardly in the code.

Three things to understand:

- A node is an ordinary function. It gets the state and returns **only what changes**.
- `choose` is a function that returns the name of the next node. That's a **conditional edge**.
- `compile` checks the structure. If an edge leads to a node that doesn't exist, you'll find out here and not in production.

`graph.get_graph().draw_mermaid()` gives you the diagram of your graph as text. This documentation never becomes outdated.

## 2. The state and reducers

What happens when a node returns `{"answer": "..."}`? The old value is **replaced**. And with `log`? It says `Annotated[list[str], add]` there. `add` is a **reducer**: a function that connects the old and the new value. With lists, that means appending.

You need reducers as soon as several nodes write into the same field, especially at the same time. For message histories, there's a finished one, `add_messages`, and a finished state with it:

```python
from langgraph.graph import MessagesState
from langchain.messages import AIMessage, HumanMessage

def reply(state: MessagesState) -> dict:
    return {"messages": [AIMessage(f"You've sent {sum(m.type == 'human' for m in state['messages'])} messages.")]}

b = StateGraph(MessagesState)
b.add_node(reply)
b.add_edge(START, "reply")
print(b.compile().invoke({"messages": [HumanMessage("Hi")]})["messages"][-1].text)       # You've sent 1 messages.
```

Keep the state small and simple: texts, numbers, lists, IDs. No open connections and no clients, because the state is saved. A document of 5 MB belongs in a storage, and only its address in the state.

```text
state before              node returns                      state after

answer: "old"             {"answer": "new"}                 answer: "new"            replaced
log: ["start"]            {"log": ["searched"]}             log: ["start", "searched"]   added, because of the reducer
```

**How to read this diagram**

On the left is the state before a node runs, in the middle what the node returns, and on the right the state after it.

1. **`answer` has no reducer:** the new value replaces the old one. "old" is gone.
2. **`log` has a reducer** that joins lists. The new entry is added at the end, and the old one stays.

The node only returns what it wants to change, and not the whole state. LangGraph does the merging.

**The typical mistake:** you have a list of messages without a reducer. Each node replaces the whole list with its one new message, and the model suddenly no longer knows what was said before. So for every list in the state, ask yourself: should it be replaced or extended?

## 3. The agent loop as a graph

```python
from langchain.messages import ToolMessage

STOCK = {"keyboard": 12, "monitor": 0}

def model_node(state: MessagesState) -> dict:                 # here a script instead of a real model
    last = state["messages"][-1]
    if last.type == "human":
        return {"messages": [AIMessage("", tool_calls=[{"name": "stock", "args": {"item": "monitor"}, "id": "1"}])]}
    return {"messages": [AIMessage("The monitor is sold out." if last.text == "0" else f"There are {last.text}.")]}

def tool_node(state: MessagesState) -> dict:
    calls = state["messages"][-1].tool_calls
    return {"messages": [ToolMessage(str(STOCK.get(c["args"]["item"], "unknown")), tool_call_id=c["id"]) for c in calls]}

def more(state: MessagesState) -> Literal["tools", "__end__"]:
    return "tools" if state["messages"][-1].tool_calls else END

b = StateGraph(MessagesState)
b.add_node("model", model_node)
b.add_node("tools", tool_node)
b.add_edge(START, "model")
b.add_conditional_edges("model", more)
b.add_edge("tools", "model")                                   # back: that's the loop
agent = b.compile()
for m in agent.invoke({"messages": [HumanMessage("Is there a monitor left?")]}, {"recursion_limit": 10})["messages"]:
    print(m.type, "|", m.text or m.tool_calls[0]["args"])
```

```text
human | Is there a monitor left?
ai | {'item': 'monitor'}
tool | 0
ai | The monitor is sold out.
```

That's exactly the loop from [2: An agent without a framework](../topic_01_agent_foundations/02_agent_from_scratch.md), drawn as a circle with two nodes. `recursion_limit` is the limit for the steps.

You don't have to write this every time: `create_agent` from LangChain builds this graph for you ([RAG with LangChain and LlamaIndex](../../07_rag/topic_03_production_rag/09_rag_frameworks.md#3-a-fixed-sequence-or-an-agent)). You write your own graph when you need more than a loop.

## 4. Several at once

If two edges lead away from one node, both targets run **at the same time**. If the number is only known at runtime, you use `Send`:

```python
from langgraph.types import Send

class Report(TypedDict):
    chapters: list[str]
    summaries: Annotated[list[str], add]
    report: str

def distribute(state: Report) -> list[Send]:
    return [Send("summarise", {"chapter": c}) for c in state["chapters"]]

def summarise(state: dict) -> dict:
    return {"summaries": [state["chapter"].upper()]}

def combine(state: Report) -> dict:
    return {"report": " + ".join(state["summaries"])}

b = StateGraph(Report)
b.add_node("summarise", summarise)
b.add_node("combine", combine)
b.add_conditional_edges(START, distribute, ["summarise"])
b.add_edge("summarise", "combine")
b.add_edge("combine", END)
print(b.compile().invoke({"chapters": ["market", "costs", "risks"], "summaries": []})["report"])      # MARKET + COSTS + RISKS
```

`combine` waits until all have finished. The reducer `add` collects the results. Without it, there would be an error here, because three nodes want to write into the same field at once.

```mermaid
flowchart LR
    A["split"] --> B1["part 1"] --> C["combine<br/>waits for all of them"]
    A --> B2["part 2"] --> C
    A --> B3["part 3"] --> C
```

**How to read this diagram**

From one node, three arrows go off at the same time.

1. **`split`** divides the work, for example a document with three chapters.
2. **Parts 1, 2 and 3** run at the same time. If each takes 5 seconds, it's 5 seconds in total and not 15.
3. **`combine` waits** until all three are finished. Only then does it start.

Because all three write into the same state, you need a reducer for the field with the results. Without it, LangGraph reports an error, because it can't know which of the three values should be kept.

## 5. Checkpoints: saving and continuing

This is the main reason for LangGraph. With a **checkpointer**, the state is saved after every step. Each course has a `thread_id`:

```python
from langgraph.checkpoint.memory import InMemorySaver

b = StateGraph(MessagesState)
b.add_node(reply)
b.add_edge(START, "reply")
chat = b.compile(checkpointer=InMemorySaver())

asha, ben = {"configurable": {"thread_id": "asha-1"}}, {"configurable": {"thread_id": "ben-1"}}
chat.invoke({"messages": [HumanMessage("Hi")]}, asha)
print(chat.invoke({"messages": [HumanMessage("Me again")]}, asha)["messages"][-1].text)       # You've sent 2 messages.
print(chat.invoke({"messages": [HumanMessage("Hi")]}, ben)["messages"][-1].text)              # You've sent 1 messages.
print(len(list(chat.get_state_history(asha))), "saved states")                               # 6 saved states
```

What this gives you:

- **Conversations** continue without you having to manage the history yourself.
- **After a crash**, you call `invoke(None, config)`, and it goes on from the last saved step.
- **Waiting for a person** for hours or days ([6: Human approval and guardrails](06_human_in_the_loop.md)).
- **Travelling back:** you can continue from any earlier state with a changed value. Very useful when looking for mistakes.

`InMemorySaver` is only for tests. In production, you take `PostgresSaver` from `langgraph-checkpoint-postgres`. Think about two things: old states have to be deleted at some point, and the `thread_id` has to belong to the user. Check on the server that somebody doesn't open another person's thread.

For memories across several conversations, there's a **store** in addition (`InMemoryStore`, `PostgresStore`), with entries per user ([4](../topic_01_agent_foundations/04_memory_and_planning.md#4-long-term-memory)).

One thing you have to know: when continuing, the interrupted node is executed **from its beginning** again. So steps with effects (sending an email) belong in nodes of their own and must be able to cope with a repetition.

```mermaid
flowchart LR
    A["step 1"] -->|"saved"| B["step 2"] -->|"saved"| C["step 3"]
    C --> X["crash, or waiting<br/>for a person"]
    X -->|"same thread_id:<br/>load the last state"| D["step 3 again,<br/>not from the beginning"]
```

**How to read this diagram**

After every step, LangGraph saves the state. Read it from left to right.

1. **Step 1 is finished,** and the state is saved.
2. **Step 2 is finished,** saved again.
3. **Step 3 is interrupted:** by a crash, or because a person should decide.
4. **You call the graph again with the same `thread_id`.** It loads the last saved state and begins with step 3.

Steps 1 and 2 don't run again. If they contained expensive model calls, you don't pay twice for them.

Step 3 begins from **its** start, though, and not in the middle. If it had already sent an email before the interruption, it would send it again. So put something like that in a step of its own.

## 6. Watching it work

```python
for step in graph.stream({"message": "Where are my settings?", "log": []}, stream_mode="updates"):
    print(step)
```

```text
{'classify': {'kind': 'question', 'log': ['classified as question']}}
{'question': {'answer': "You'll find this in the help under Settings.", 'log': ['question answered']}}
```

`updates` shows what each node changed, `values` the complete state after each step, and `messages` the tokens of the model as they arrive. You can use this for an interface that says "Searching...", "Reading 3 documents...".

For individual nodes, there are repetitions and time limits: `add_node("search", search, retry_policy=RetryPolicy(max_attempts=3))`.

## 7. When it's worth it

| Situation | Recommendation |
|---|---|
| One or two calls in a fixed order | Ordinary Python |
| One agent, a few tools, answers within a minute | Your own loop, `create_agent`, or the tool runner of the SDK |
| Waits for people, runs for hours, must survive a restart | LangGraph |
| Many branches that others have to understand too | LangGraph |
| Business processes over days with many systems | Also look at Temporal or AWS Step Functions ([AWS Step Functions and AWS AppConfig](../../12_aws/topic_03_serverless_applications/14_step_functions_appconfig.md)) |

Alternatives in the same field: the **OpenAI Agents SDK**, the **Claude Agent SDK**, **Pydantic AI**, **CrewAI**, **Google ADK**, **Strands** from AWS. They differ in how much they prescribe. Whoever has understood state, loop, saving and approval in one of them learns the others in a day.

## How an AI Engineer uses this

A company checks contracts: extract data, compare with the rules, in case of deviations ask the legal department, then write a report. The first version is a Python script with 400 lines. Problem: the legal department takes two days, and if the server is restarted in between, everything is lost.

You draw the process as a graph with six nodes. The script already contained the functions, and they become nodes with hardly any changes. New are the state (the ID of the contract, the data found, the deviations, the decision) and a checkpointer in the PostgreSQL that already exists.

Now a case can wait for a week. The page in the intranet shows for each contract at which node it is. And when there's an error in the report, you repair the function and continue from the state before it, without paying again for the extraction.

## Common mistakes

- LangGraph for two calls.
- Large objects or connections in the state.
- Forgetting the reducer with parallel nodes.
- `InMemorySaver` in production.
- Sending an email in the same node in which something is waited for.
- 25 nodes in one graph. Divide it: a compiled graph can be a node in another one.
- Accepting the `thread_id` from the browser without checking whose it is.

## Interview questions with answers

**Question 1: What's the use of LangGraph compared with a simple loop?**

**Answer:** The loop itself isn't the point; I can write that in 50 lines. LangGraph saves the state after each step. That allows continuing after a crash, waiting for an approval for days, conversations with a history, and going back when looking for mistakes. In addition, branches and parallel steps are described explicitly and can be displayed. For a simple agent without these requirements, I use my own loop.

**Why it matters:** The interviewer wants to know whether you know the reason and not just the syntax.

**Real example:** Our contract check had to wait for the legal department. With checkpoints in PostgreSQL, a restart of the server no longer mattered.

**Follow-up:** What's a reducer? **Answer:** A function that says how a new value is connected with the existing one, for example append instead of replace. It's necessary when several nodes write into the same field at the same time.

---

**Question 2: What do you have to consider when a run is continued after an interruption?**

**Answer:** The interrupted node starts again from its beginning. So everything that has an effect outside belongs in a node of its own, after the interruption, and has to be idempotent. The state has to be serialisable and should be small. If I change the code while runs are waiting, the old states must still fit. So I give the state a version, or let old runs finish with the old code.

**Why it matters:** That's the experience with real operation that examples don't show.

**Real example:** One of our nodes first sent an email and then waited for a confirmation. After continuing, the customer received it twice.

**Follow-up:** How do you prevent this? **Answer:** By separating the nodes, and with a key for each email that's checked before sending.

### More questions, short answers

1. **What does a node return?** Only the fields that change.
2. **What's a conditional edge?** A function decides on the next node based on the state.
3. **What's `thread_id`?** The name of a course whose states belong together.
4. **What's `Send` for?** Parallel steps whose number is only known at runtime.

## Quick revision

```text
StateGraph(State) -> add_node -> add_edge / add_conditional_edges -> compile(checkpointer) -> invoke(input, config)
```

- State small and serialisable.
- Reducer for shared fields.
- Checkpointer + thread_id: continue, wait, travel back.
- An interrupted node begins from the start.

## Quick self-check

1. Three parallel nodes write into `results`, and there's an error. What's missing?
2. You restart the program, and all conversations are gone. Why?
3. What does `invoke(None, config)` do?

<details>
<summary>Answers</summary>

1. A reducer, for example `Annotated[list, add]`.
2. `InMemorySaver` only keeps the states in memory. Use a database.
3. It continues the course with this `thread_id` from the last saved state.

</details>

## Resources

- [LangGraph: overview](https://docs.langchain.com/oss/python/langgraph/overview): the official documentation
- [LangChain Academy: introduction to LangGraph](https://academy.langchain.com/): a free course
- [Persistence](https://docs.langchain.com/oss/python/langgraph/persistence): checkpoints and stores in detail

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of LangGraph and several agents.

**Previous:** [4: Memory and planning](../topic_01_agent_foundations/04_memory_and_planning.md) · **Next:** [6: Human approval and guardrails](06_human_in_the_loop.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2009_agents_and_mcp/topic_02_langgraph_and_multi_agent/05_langgraph_basics.md)*
