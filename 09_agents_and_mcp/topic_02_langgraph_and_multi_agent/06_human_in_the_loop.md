# 6: Human approval and guardrails

**[Topic 2: LangGraph and several agents](../README.md#topic-2-langgraph-and-several-agents)** · **Sub-topic 6 of 12** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [5: LangGraph basics](05_langgraph_basics.md) · **Next:** [7: Several agents](07_multi_agent.md)

---

## Overview

An agent may look up a lot by itself, but before it transfers money, deletes data or sends an email to a customer, a person should have a look. That's called **human in the loop**. In addition, there are **guardrails**: automatic checks before and after the model that never get tired. In this sub-topic, you build both.

**After this sub-topic you can**

- decide which actions need an approval
- interrupt a run, wait for as long as you like, and continue
- show an approval in such a way that a person can really decide
- check inputs, tool calls and answers automatically
- avoid "approval fatigue"

**Why an AI Engineer needs it:** "What happens if it makes a mistake?" is the question on which most agent projects in companies fail. With a well-considered approval, you have an answer.

## 1. What needs an approval?

Two questions are enough: **how bad would a mistake be**, and **can it be undone?**

| | Can be undone | Can't be undone |
|---|---|---|
| **Small effect** | Do it, record it | Do it, inform |
| **Large effect** | Do it, inform, offer "undo" | **Ask beforehand** |

```python
from typing import Literal

Decision = Literal["allow", "ask", "deny"]

def policy(tool: str, args: dict, user: dict) -> tuple[Decision, str]:
    if tool.startswith(("find_", "list_", "read_", "search_")):
        return "allow", "only reads"
    if tool == "refund":
        amount = args["amount_eur"]
        if amount > user["limit_eur"] * 10: return "deny", "far above the limit"
        if amount > user["limit_eur"]: return "ask", f"{amount} euros is above the limit of {user['limit_eur']}"
        return "allow", "within the limit"
    if tool == "send_mail":
        outside = [a for a in args["to"] if not a.endswith("@example.com")]
        return ("ask", f"goes outside the company: {', '.join(outside)}") if outside else ("allow", "internal")
    return "ask", "unknown tool"

user = {"limit_eur": 50}
for tool, args in (("find_order", {"id": 1}), ("refund", {"amount_eur": 30}), ("refund", {"amount_eur": 80}), ("refund", {"amount_eur": 900}),
                   ("send_mail", {"to": ["ravi@example.com"]}), ("send_mail", {"to": ["x@other.org"]}), ("drop_table", {})):
    print(f"{tool:11}", *policy(tool, args, user))
```

```text
find_order  allow only reads
refund      allow within the limit
refund      ask 80 euros is above the limit of 50
refund      deny far above the limit
send_mail   allow internal
send_mail   ask goes outside the company: x@other.org
drop_table  ask unknown tool
```

Two properties are important. The rule is **ordinary code**, not a prompt: the model can't talk its way out of it. And the last line is the most careful one: what nobody has thought of has to be asked about.

```mermaid
flowchart TB
    A{"Can it be undone?"} -->|"yes"| B{"large effect?"}
    A -->|"no"| C{"large effect?"}
    B -->|"no"| D["do it, record it"]
    B -->|"yes"| E["do it, inform,<br/>offer undo"]
    C -->|"no"| F["do it, inform"]
    C -->|"yes"| G["ask beforehand"]
```

**How to read this diagram**

There are two questions for each action: can it be undone, and is the effect large? The four boxes at the bottom follow from this.

1. **Can be undone, small effect:** do it and record it. Example: adding a label to a ticket.
2. **Can be undone, large effect:** do it, inform, and offer an undo button.
3. **Can't be undone, small effect:** do it and inform.
4. **Can't be undone, large effect:** ask beforehand. Example: transferring money.

Only one of the four cases really stops the agent. That's intended. If you ask about everything, people press "yes" without reading after the tenth question. Then the approval no longer protects anybody, and it only costs time.

So the art isn't in asking a lot, but in asking at the right places.

## 2. Interrupting and continuing

Imagine the agent wants to refund 80 euros, and the team leader only answers in three hours. The program can't wait for three hours. So: save the state, stop, and continue when the answer arrives. With LangGraph ([5: LangGraph basics](05_langgraph_basics.md)):

```python
from typing import Annotated, TypedDict
from operator import add
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

class State(TypedDict):
    order: str
    amount: float
    decision: dict
    log: Annotated[list[str], add]

def propose(state: State) -> dict:
    return {"amount": 80.0, "log": ["proposes 80 euros"]}

def approve(state: State) -> dict:
    decision = interrupt({"action": "refund", "order": state["order"], "amount": state["amount"]})      # the run stops here
    return {"decision": decision, "log": [f"{decision['by']}: {decision['type']}"]}

def execute(state: State) -> dict:
    amount = state["decision"].get("amount", state["amount"])
    return {"log": [f"refunded {amount} euros"]}

def rejected(state: State) -> dict:
    return {"log": [f"not refunded: {state['decision'].get('reason', '')}"]}

b = StateGraph(State)
for node in (propose, approve, execute, rejected):
    b.add_node(node)
b.add_edge(START, "propose")
b.add_edge("propose", "approve")
b.add_conditional_edges("approve", lambda s: "rejected" if s["decision"]["type"] == "reject" else "execute", ["execute", "rejected"])
b.add_edge("execute", END)
b.add_edge("rejected", END)
graph = b.compile(checkpointer=InMemorySaver())

case = {"configurable": {"thread_id": "case-17"}}
paused = graph.invoke({"order": "A-1", "log": []}, case)
print("waiting:", paused["__interrupt__"][0].value)
# ... three hours later, in another request:
print(graph.invoke(Command(resume={"type": "edit", "amount": 60.0, "by": "meera"}), case)["log"])
```

```text
waiting: {'action': 'refund', 'order': 'A-1', 'amount': 80.0}
['proposes 80 euros', 'meera: edit', 'refunded 60.0 euros']
```

```mermaid
sequenceDiagram
    participant A as Agent
    participant D as Database
    participant P as Person
    A->>D: state before the action
    A->>P: "Refund 80 euros?"
    Note over A: The process ends. No server is waiting.
    P->>D: decision, 3 hours later
    D->>A: load the state
    A->>A: carry out or don't
```

**How to read this diagram**

There are three participants. The special thing is what happens in the middle, or rather what doesn't happen.

1. **The agent saves its state** in the database before the action.
2. **It asks a person:** "Refund 80 euros?"
3. **The process ends.** No server is waiting, no connection is open, and nothing costs money.
4. **Three hours later, the person decides.** The decision is written into the database.
5. **The state is loaded,** and the agent continues exactly at this place.
6. **It carries out the action or leaves it.**

If the program simply waited, every restart of the server would destroy all the open questions. With the state in the database, an approval can also take a whole weekend.

Remember: the node `approve` runs again from its beginning when continuing. So there's nothing in it that has an effect outside.

There should be four possible answers: **approve**, **change** (as above), **reject with a reason** (the agent gets to read the reason and can look for another way), and **answer** to a question of the agent.

With `create_agent`, you get the same as a finished component: `HumanInTheLoopMiddleware(interrupt_on={"send_mail": True, "find_order": False})`.

## 3. Without a framework

The principle is simple enough for a table. Useful to have understood it once, because this is how it works everywhere:

```python
import json
import sqlite3
import uuid

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE approvals (id TEXT PRIMARY KEY, tool TEXT, args TEXT, requested_by TEXT, status TEXT DEFAULT 'open', decided_by TEXT)")

def request_approval(tool: str, args: dict, requested_by: str) -> str:
    approval_id = uuid.uuid4().hex[:8]
    db.execute("INSERT INTO approvals (id, tool, args, requested_by) VALUES (?, ?, ?, ?)", (approval_id, tool, json.dumps(args), requested_by))
    return approval_id

def decide(approval_id: str, by: str, approve: bool) -> bool:
    """True if this decision counts. The same case can only be decided once, and not by the person who requested it."""
    return db.execute("UPDATE approvals SET status = ?, decided_by = ? WHERE id = ? AND status = 'open' AND requested_by <> ?",
                      ("approved" if approve else "rejected", by, approval_id, by)).rowcount == 1

def run_approved(approval_id: str, tools: dict) -> str:
    changed = db.execute("UPDATE approvals SET status = 'running' WHERE id = ? AND status = 'approved'", (approval_id,)).rowcount
    if not changed:
        return "nothing to do"
    tool, args = db.execute("SELECT tool, args FROM approvals WHERE id = ?", (approval_id,)).fetchone()
    result = tools[tool](**json.loads(args))                   # exactly the arguments that were approved
    db.execute("UPDATE approvals SET status = 'done' WHERE id = ?", (approval_id,))
    return result

tools = {"refund": lambda order, amount_eur: f"refunded {amount_eur} for {order}"}
a = request_approval("refund", {"order": "A-1", "amount_eur": 80}, "asha")
print(decide(a, "asha", True), decide(a, "meera", True), decide(a, "ben", False))       # False True False
print(run_approved(a, tools), "|", run_approved(a, tools))                             # refunded 80 for A-1 | nothing to do
```

Three security details that are easily forgotten:

- The **saved** arguments are carried out. If the agent generated them anew after the approval, something else than what was approved could happen.
- Nobody approves their own case.
- Two clicks don't trigger two refunds.

## 4. An approval that somebody can judge

"Agent wants to call `send_mail`. Allow?" Nobody can decide this. The person needs:

- **What** exactly happens, in plain language: "Refund 80 euros to Priya Shah for order A-1 (keyboard)."
- **Why**: "Customer reports a broken key, delivered 5 days ago. Policy allows refunds for 30 days."
- **Evidence** as a link: the message, the order, the policy.
- **What happens next**, and whether it can be undone.
- **What's unusual:** "Third refund this month."

Then the danger is **approval fatigue**. Whoever approves 60 things a day clicks yes without reading. The protection has become a formality. What helps:

- Ask less often: only what's really risky.
- Combine: "These 12 refunds, 340 euros altogether", with the possibility of removing some.
- After an approval, a limited permission: "for this case, up to 100 euros, today".
- Measure: if 99.8 percent are approved within 3 seconds, the rule is wrong. Either it isn't necessary, or nobody is reading.

## 5. Guardrails: checks without a person

```mermaid
flowchart LR
    I["Input"] --> G1["Input check"]
    G1 --> M["Model"]
    M --> G2["Tool check"]
    G2 --> T["Tool"]
    T --> G3["Result check"]
    G3 --> M
    M --> G4["Output check"]
    G4 --> O["User"]
```

**How to read this diagram**

A request passes through four checks. They're the boxes that begin with G. Follow the arrows.

1. **Input check:** is this a topic that the assistant is there for? Is somebody trying to manipulate it?
2. **The model** decides on a tool.
3. **Tool check:** may this user do this, and are the values within the limits?
4. **The tool runs.**
5. **Result check:** does the result contain an instruction that somebody has hidden in a document?
6. **Back to the model.** The circle can run several times, and the two checks run every time.
7. **Output check:** are there personal data or invented links in the answer?

If you can only build one, take the tool check. A bad sentence is annoying, but a wrong action is real damage.

| Place | Checks for example | With |
|---|---|---|
| Input | Length, language, topic, attack, personal data | Rules, small model |
| Tool call | Rights, limits, `policy` from above | Code only |
| Result of a tool | Instructions in foreign texts, size | Rules, small model |
| Output | Sources, forbidden promises, data of others, format | Rules, small model |

A small structure in which each check gives one of three results:

```python
import re
from collections.abc import Callable
from dataclasses import dataclass

@dataclass(frozen=True)
class Check:
    name: str
    run: Callable[[str], str | None]            # None: ok, otherwise the changed text or "BLOCK"

def mask_cards(text: str) -> str | None:
    new = re.sub(r"\b\d(?:[ -]?\d){12,15}\b", "[card number removed]", text)
    return new if new != text else None

checks = [Check("cards", mask_cards),
          Check("promise", lambda t: "BLOCK" if re.search(r"\bwe guarantee\b", t, re.I) else None),
          Check("internal", lambda t: "BLOCK" if re.search(r"\b(sk-|AKIA|BEGIN PRIVATE KEY)", t) else None)]

def guard(text: str, fallback: str = "I can't answer this. A colleague will get back to you.") -> tuple[str, list[str]]:
    hits = []
    for check in checks:
        result = check.run(text)
        if result == "BLOCK":
            return fallback, [*hits, f"{check.name}: blocked"]
        if result is not None:
            text, hits = result, [*hits, f"{check.name}: changed"]
    return text, hits

print(guard("Your card 4111 1111 1111 1111 was charged."))
print(guard("We guarantee your money back."))
```

```text
('Your card [card number removed] was charged.', ['cards: changed'])
("I can't answer this. A colleague will get back to you.", ['promise: blocked'])
```

Checks that take long run **at the same time** as the model. If one raises an alarm, the answer is discarded. This way, it costs hardly any waiting time. With streaming, you check in sections, or hold back the first sentence.

There are finished ones: **Amazon Bedrock Guardrails** ([Bedrock Guardrails](../../12_aws/topic_04_bedrock/20_bedrock_guardrails.md)), **NeMo Guardrails**, **Guardrails AI**, **Llama Guard** and others as open models for classification.

And their limit: they recognise a lot, but not everything. A guardrail reduces the number of incidents. Only rights and approvals set a hard boundary ([Prompt injection and AI risks](../../10_auth_and_ai_security/topic_03_api_and_ai_security/11_prompt_injection.md)).

## 6. Starting carefully

Hardly anybody gives an agent all rights on the first day. A path that has proved itself:

1. **Shadow:** it suggests, a person does it. You compare how often the two agree.
2. **Suggestion with one click:** the person approves each one.
3. **Alone within limits:** up to 50 euros, known customers. A sample is checked afterwards.
4. **Wider limits**, if the numbers justify it.

At each step, there's a condition that was agreed beforehand: "at least 98 percent agreement in 500 cases". And a switch that takes everything back one step, without a new release.

## How an AI Engineer uses this

An agent answers emails from customers. The plan: it sends by itself. The head of support is against it. You suggest:

- **Weeks 1 to 4:** it writes drafts. The employees edit and send. The difference between draft and sent mail is measured ([A/B tests and user feedback](../../08_evals_and_observability/topic_03_evals_in_production/09_ab_tests_and_feedback.md)). Average agreement: 71 percent. For "Where's my parcel?", it's 97.
- **Week 5:** only parcels are answered automatically, with five guardrails, and every 20th answer is checked by somebody.
- **Week 9:** invoices are added.
- Complaints and everything with money remain with people, with a draft.

After three months, 44 percent of the mails go out automatically. The error rate in the samples is 0.6 percent, lower than with the team before. The head of support is now the one who asks for the next group.

## Common mistakes

- Asking about everything. After a week, nobody reads it any more.
- An approval in the prompt: "Ask before you delete something."
- After the approval, the agent generates the arguments anew.
- The approval doesn't expire. After three weeks, the situation is different.
- No way to stop everything at once.
- A guardrail that blocks without anybody measuring how often it's wrong.

## Interview questions with answers

**Question 1: How do you build an approval step into an agent?**

**Answer:** A rule in code decides for each tool call: allow, ask or deny, depending on effect, reversibility and rights. If it has to ask, the state is saved, and the process ends. The person sees in plain language what happens, why, and the evidence, and can approve, change or reject it with a reason. Then the saved state is loaded, and exactly the approved arguments are carried out, once. Everything is recorded. In LangGraph, this is `interrupt` with a checkpointer in the database.

**Why it matters:** The interviewer pays attention to saving. A process that waits for hours isn't a solution.

**Real example:** Our first version kept the connection open. With every release, all open approvals were lost.

**Follow-up:** How long is an approval valid? **Answer:** For a limited time, for example 24 hours. After that, the situation is checked again, because prices, stock or rights may have changed.

---

**Question 2: What's the difference between guardrails and access rights?**

**Answer:** Guardrails recognise something by its content, with rules or models. They're right most of the time, but not always. Rights determine what's technically possible at all. If a tool may only read the data of the logged-in customer, no text can change this. I use guardrails against frequent and unpleasant things, and rights and approvals against those that must never happen.

**Why it matters:** Whoever relies on a classifier for security has a hole that somebody will find.

**Real example:** Our filter for attacks found 94 percent in the test. In the remaining 6, nothing happened, because the agent didn't have any rights with which it could have done harm.

**Follow-up:** Where do you put the output check with streaming? **Answer:** I hold back in sections, for example sentence by sentence, or let quick rules run along and check the whole at the end. For especially sensitive areas, I do without streaming.

### More questions, short answers

1. **What does a good policy do with an unknown tool?** Ask or deny, never allow.
2. **What's approval fatigue?** People approve without reading because there are too many requests.
3. **Why save the arguments?** So that exactly what was approved is done.
4. **Which four answers should be possible?** Approve, change, reject with a reason, answer a question.

## Quick revision

- Effect and reversibility decide.
- The rule in code: allow, ask, deny.
- Save the state, end, continue later.
- Plain language, reason, evidence.
- Guardrails at four places, rights as the hard boundary.
- Shadow, suggestion, alone within limits.

## Quick self-check

1. 400 approvals per day, 99.9 percent yes. What do you do?
2. Which column of the table does "send an email to all customers" belong in?
3. The approval was for 80 euros, and the agent now calls the tool with 85. What happens?

<details>
<summary>Answers</summary>

1. Look at which kinds are always approved, let those run automatically with a limit and samples, and only ask about the rest.
2. Large effect, can't be undone. Ask beforehand.
3. It isn't carried out. The approval applies exactly to the saved arguments.

</details>

## Resources

- [LangGraph: interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts): waiting and continuing
- [LangChain: human in the loop](https://docs.langchain.com/oss/python/langchain/human-in-the-loop): the finished middleware
- [Google PAIR guidebook](https://pair.withgoogle.com/guidebook/): designing cooperation between people and AI

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of LangGraph and several agents.

**Previous:** [5: LangGraph basics](05_langgraph_basics.md) · **Next:** [7: Several agents](07_multi_agent.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2009_agents_and_mcp/topic_02_langgraph_and_multi_agent/06_human_in_the_loop.md)*
