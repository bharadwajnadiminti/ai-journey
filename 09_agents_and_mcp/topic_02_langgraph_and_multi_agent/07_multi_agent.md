# 7: Several agents

**[Topic 2: LangGraph and several agents](../README.md#topic-2-langgraph-and-several-agents)** · **Sub-topic 7 of 10** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [6: Human approval and guardrails](06_human_in_the_loop.md) · **Next:** [8: Model Context Protocol](../topic_03_mcp_and_production/08_mcp.md)

---

## Overview

If one agent is good, are five better? Sometimes. Several agents help when a task can be divided into independent parts, or when each part needs its own large context. In all other cases, they make the system slower, more expensive and harder to understand. In this sub-topic, you learn the usual structures, and above all how to recognise when you need them.

**After this sub-topic you can**

- explain the three good reasons for several agents
- build an orchestrator with workers
- hand over a conversation from one agent to another
- give a sub-agent a task that it can solve on its own
- classify A2A and distinguish it from MCP

**Why an AI Engineer needs it:** "multi-agent" is in every second job advertisement. In the interview, it makes an impression if you can say when you'd **not** do it.

## 1. When it helps

**A context of its own.** An agent looks through 80 files to find a place. If it does this itself, its context is full afterwards. A sub-agent does it with an empty context and only returns: "It's in `billing/tax.py`, line 40."

**At the same time.** Ten sources for a piece of research can be read by ten workers simultaneously.

**Different rights or tools.** The agent that reads foreign websites has no access to customer data. The one with access never sees the websites. This separation is a real gain in security.

And not a good reason: "One is the boss, one the programmer and one the tester." Role plays like this look nice in a demo. A single agent with a good description usually does the same thing better, because it knows everything and nothing gets lost in passing it on.

What it costs: with several agents, 5 to 15 times as many tokens as with a single call are quite normal. The result has to be worth it.

## 2. Orchestrator and workers

```mermaid
flowchart TD
    U["Task"] --> O["Orchestrator<br/>divides, combines"]
    O -->|"assignment 1"| W1["Worker<br/>own context"]
    O -->|"assignment 2"| W2["Worker"]
    O -->|"assignment 3"| W3["Worker"]
    W1 -->|"short result"| O
    W2 -->|"short result"| O
    W3 -->|"short result"| O
    O --> R["Answer"]
```

**How to read this diagram**

At the top is a large task. The orchestrator divides it up and gives an assignment to each worker.

1. **Each worker has its own context.** It only knows its assignment, and not the whole conversation. So it isn't distracted, and it can read 50,000 tokens without filling up anybody else's window.
2. **It only returns a short result,** perhaps 500 tokens.
3. **The orchestrator combines the results** and writes the answer.

That's the real advantage: the large amounts of text stay with the workers, and the orchestrator keeps an overview.

The weak point is the assignment. The worker doesn't know what you've discussed with the orchestrator. If something is missing in it, the worker guesses.

The most frequent structure. A sub-agent is, for the orchestrator, simply a **tool**:

```python
import asyncio
from dataclasses import dataclass

@dataclass(frozen=True)
class Assignment:
    goal: str
    context: str                  # everything the worker has to know
    returns: str                  # the form of the result
    not_included: str = ""        # what others are doing

def render(a: Assignment) -> str:
    text = f"<goal>\n{a.goal}\n</goal>\n<context>\n{a.context}\n</context>\n<result>\n{a.returns}\n</result>"
    return text + (f"\n<not_your_task>\n{a.not_included}\n</not_your_task>" if a.not_included else "")

async def run_workers(assignments: list[Assignment], worker, at_once: int = 4, timeout: float = 60) -> list[dict]:
    limit = asyncio.Semaphore(at_once)
    async def one(a: Assignment) -> dict:
        async with limit:
            try:
                return {"goal": a.goal, "result": await asyncio.wait_for(worker(render(a)), timeout), "ok": True}
            except Exception as error:
                return {"goal": a.goal, "result": f"failed: {type(error).__name__}", "ok": False}
    return await asyncio.gather(*(one(a) for a in assignments))

async def worker(prompt: str) -> str:                         # a real agent with its own loop, in reality
    if "Globex" in prompt:
        raise TimeoutError
    return "Revenue 2025: 4.2 million. Source: annual report, p. 12"

common = "We compare suppliers for a purchase of 200 monitors. Only data from 2025 counts."
assignments = [Assignment(f"Find the revenue of {c}", common, "One sentence with a number and source", "Prices are done by somebody else")
               for c in ("Acme", "Globex")]
for r in asyncio.run(run_workers(assignments, worker)):
    print(r)
```

```text
{'goal': 'Find the revenue of Acme', 'result': 'Revenue 2025: 4.2 million. Source: annual report, p. 12', 'ok': True}
{'goal': 'Find the revenue of Globex', 'result': 'failed: TimeoutError', 'ok': False}
```

A failed worker doesn't destroy the others. The orchestrator sees which part is missing and says so in the answer, instead of silently leaving it out.

## 3. The assignment decides

The most frequent mistake in multi-agent systems is an assignment that's too short. The orchestrator has followed the whole conversation and writes: "Research Globex." The worker knows nothing of this and researches something.

A good assignment contains, as with a colleague who's just come into the room:

- the **goal**, and what it's needed for
- the **facts** that are already known, and what was already tried
- the **limits**: period, sources, number of steps
- the **form** of the result
- what **isn't** part of it, so that two don't do the same thing

And the way back: a **short** result with sources, not the complete course. For large results, the worker writes a file and returns the path.

## 4. Handing over

Here, the conversation itself changes from one agent to another: from reception to invoices, for example. After the handover, the new one talks to the user directly.

```python
AGENTS = {
    "reception": {"tools": ["hand_over"], "prompt": "Find out what it's about, then hand over."},
    "invoices": {"tools": ["find_invoice", "hand_over"], "prompt": "You answer questions about invoices."},
    "technical": {"tools": ["search_docs", "hand_over"], "prompt": "You solve technical problems."},
}

class Conversation:
    def __init__(self):
        self.active, self.history, self.handovers = "reception", [], []

    def hand_over(self, to: str, summary: str) -> str:
        if to not in AGENTS:
            return f"There's no {to}. Available: {', '.join(AGENTS)}"
        if len(self.handovers) >= 3:
            return "Too many handovers. Offer the customer a person."
        self.handovers.append((self.active, to))
        self.active = to
        self.history.append({"role": "note", "content": f"Handover: {summary}"})
        return "ok"

c = Conversation()
print(c.hand_over("sales", "wants a discount"))
print(c.hand_over("invoices", "Priya, order A-1, was charged twice"), c.active)
```

```text
There's no sales. Available: reception, invoices, technical
ok invoices
```

Without the limit, two agents could pass the user back and forth endlessly, exactly as on a bad hotline.

Is it worth it compared with a single agent with all tools? Only if the areas are really different and large: own rules over several pages, own tools, own rights. Otherwise, a router or a single agent is better ([1: Agents and workflows](../topic_01_agent_foundations/01_what_agents_are.md)).

```mermaid
flowchart LR
    subgraph O["orchestrator: stays in charge"]
        U1["user"] --- A1["orchestrator"] -->|"task"| W1["worker"]
        W1 -->|"result"| A1
    end
    subgraph H["handover: the conversation moves"]
        U2["user"] --> R["reception"] -->|"hands over"| I["invoices"]
        I -->|"answers directly"| U2
    end
```

**How to read this diagram**

In both boxes, there are several agents, but it's a different one that talks to the user.

1. **Orchestrator:** the user only ever talks to it. The worker gets a task and returns the result. The user doesn't know that the worker exists.
2. **Handover:** the reception finds out what it's about, and then passes the whole conversation on. From then on, "invoices" answers the user directly.

It's like on the phone: either somebody says "I'll find out for you", or "I'll put you through".

Take the first one if several subjects are needed for one answer. Take the second one if a specialist should take over a longer conversation. With a handover, think about the way back: what happens if the user suddenly asks about something else?

## 5. Other structures

- **One writes, another checks.** The checker has a fresh view, because it doesn't know the way there. Very useful for code and texts.
- **Pipeline:** the result of one is the input of the next. That's a workflow, and usually a good one.
- **Several suggestions, one chooses.** For difficult tasks with a checkable result, for example "three solutions, the one that passes the tests".
- **Everybody talks to everybody.** Hard to control, expensive, and in practice hardly ever better.

A rule that has proved itself: **several may read at the same time, but only one writes.** If three agents change the same document or the same code at the same time, their decisions contradict each other. If they have to, everyone gets their own copy, as with Git worktrees ([Working with coding agents](../../02_git_and_command_line/topic_03_working_like_a_team/08_coding_agents.md)).

## 6. A2A and MCP

Two open standards that are often confused:

| | MCP | A2A (Agent2Agent) |
|---|---|---|
| Connects | An agent with **tools and data** | An agent with **another agent** |
| Example | Agent reads from the calendar | Your travel agent asks the agent of an airline |
| The other side | A function with clear inputs | An independent agent with a task that may take time |
| Describes itself with | List of tools | An **Agent Card**: abilities, address, login |

A2A was started by Google in 2025 and is now looked after by the Linux Foundation. It's interesting when agents of different companies or departments work together. Within your own application, you don't need it: an ordinary function call is simpler. MCP comes in the next sub-topic: [8: Model Context Protocol](../topic_03_mcp_and_production/08_mcp.md).

## 7. Finding mistakes

- **One trace for everything.** Sub-agents hang below the orchestrator as spans, or you'll never find the cause ([Tracing and monitoring](../../08_evals_and_observability/topic_03_evals_in_production/08_tracing_and_monitoring.md)).
- **Budgets together.** 4 workers with a limit of 1 dollar each are 4 dollars. Set the limit for the whole.
- **Test each worker alone**, with fixed assignments. Then the whole.
- **Compare with one agent.** Always. If the single one achieves the same, you've saved yourself a lot.

```python
def worth_it(single: dict, multi: dict, value_per_point: float) -> str:
    gain = (multi["success"] - single["success"]) * 100 * value_per_point
    extra = multi["cost"] - single["cost"]
    return f"{multi['success'] - single['success']:+.0%} success, {extra:+.2f} $ per task, {'worth it' if gain > extra else 'not worth it'}"

print(worth_it({"success": 0.81, "cost": 0.20}, {"success": 0.84, "cost": 1.90}, value_per_point=0.05))   # +3% success, +1.70 $ per task, not worth it
print(worth_it({"success": 0.55, "cost": 0.60}, {"success": 0.88, "cost": 3.10}, value_per_point=0.50))   # +33% success, +2.50 $ per task, worth it
```

## How an AI Engineer uses this

A bank wants market reports. The first version: five agents called "analyst", "critic", "editor", "fact checker" and "boss" talk to each other. It takes 14 minutes, costs 9 dollars, and nobody can say why a sentence is in the report.

You begin again with one agent. It creates good reports for one sector. With ten sectors, its context overflows, and the last three become superficial. There it is, the real reason for a division:

- The orchestrator makes a list of the sectors with precise assignments.
- Ten workers do research at the same time, each with its own context. Each returns half a page with sources.
- The orchestrator writes the report **alone**, so that it's from one piece.
- One separate check compares every number with its source.

It takes 4 minutes and costs 2.80 dollars. And for each sentence, there's a trace that leads to the source.

## Common mistakes

- Roles instead of reasons.
- Assignments with one sentence.
- Several write to the same thing.
- The complete course as the result instead of a summary.
- No common budget.
- Never having compared with a single agent.
- Sub-agents that start sub-agents that start sub-agents.

## Interview questions with answers

**Question 1: When would you use several agents?**

**Answer:** For three reasons. When parts can be done at the same time and independently of each other, as in research. When a part would fill the context with a lot of material, of which only the result is needed. And when parts need different rights, for example foreign content separated from internal data. I always begin with one agent and measure. The division has to justify its additional costs, which are often several times as high.

**Why it matters:** Restraint shows more experience here than enthusiasm.

**Real example:** We replaced five role-playing agents with one plus parallel researchers. A third of the time, a third of the costs, and better traceable.

**Follow-up:** What do you do if two workers deliver contradicting results? **Answer:** Both have to give sources. The orchestrator compares them by the quality of the source and date, and if it remains unclear, mentions the contradiction in the answer.

---

**Question 2: What are typical mistakes in multi-agent systems?**

**Answer:** Most of them arise when information is passed on. The assignment is too short, so the worker doesn't know what it's about. Results are too long and fill up the context of the orchestrator. Two do the same thing, or nobody does a part. Several write at the same time and contradict each other. And costs get out of control because each has its own limit. That's why I use structured assignments, short results with sources, one writer, a common budget and a common trace.

**Why it matters:** These are the experiences from real systems.

**Real example:** Three of our researchers read the same article because no assignment said what the others were doing.

**Follow-up:** How do you prevent endless handovers? **Answer:** A counter in the code. After three, the conversation goes to a person.

### More questions, short answers

1. **What's a sub-agent for the orchestrator?** A tool with a text as input and output.
2. **MCP or A2A?** MCP connects with tools and data, A2A connects independent agents.
3. **Why only one writer?** Decisions taken at the same time contradict each other.
4. **What does the worker return for large results?** A file and a short summary with its path.

## Quick revision

- Reasons: own context, at the same time, separated rights.
- First one agent, then measure, then divide.
- Assignment: goal, context, limits, form, not included.
- Short results with sources.
- Many read, one writes.
- One budget, one trace.

## Quick self-check

1. Your orchestrator writes "Check the contract". What's missing?
2. An agent reads emails from outside and has access to the database. Which structure is safer?
3. Three workers, a limit of 0.50 dollars each, orchestrator 0.50. How much can a task cost?

<details>
<summary>Answers</summary>

1. What for, according to which rules, which contract, in what form the result should be, and what isn't part of it.
2. Separate them: one reads the emails without access and only returns fixed fields; another works with the database.
3. 2 dollars. If each worker may start others, even more.

</details>

## Resources

- [Anthropic: how we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system): benefit, costs, mistakes
- [Cognition: don't build multi-agents](https://cognition.com/blog/dont-build-multi-agents): the opposite position, worth reading
- [A2A protocol](https://a2a-protocol.org/latest/): the standard for agents among each other

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of LangGraph and several agents.

**Previous:** [6: Human approval and guardrails](06_human_in_the_loop.md) · **Next:** [8: Model Context Protocol](../topic_03_mcp_and_production/08_mcp.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2009_agents_and_mcp/topic_02_langgraph_and_multi_agent/07_multi_agent.md)*
