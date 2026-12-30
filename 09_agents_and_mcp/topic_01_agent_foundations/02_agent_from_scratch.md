# 2: An agent without a framework

**[Topic 1: Agent foundations](../README.md#topic-1-agent-foundations)** · **Sub-topic 2 of 12** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [1: Agents and workflows](01_what_agents_are.md) · **Next:** [3: Designing good tools](03_tools_design.md)

---

## Overview

You've already seen the loop in [Tool calling](../../06_llm_engineering/topic_02_prompts_and_context/07_tool_calling.md). Now it becomes a real agent: with limits, with errors that it can deal with, with a record of every step, with a history that doesn't grow endlessly, and with tests. About 150 lines, without a framework. After that, LangGraph and others are no longer a mystery, but a convenience.

**After this sub-topic you can**

- divide an agent into model, tools, loop and record
- treat errors so that the agent can continue
- recognise when it runs in circles
- shorten the history without breaking it
- test the whole thing without a model

**Why an AI Engineer needs it:** when an agent in a framework does something strange, you have to know what's really being sent. And "write a simple agent loop" is by now a usual task in interviews.

## 1. The parts

```mermaid
flowchart TD
    A["Task"] --> B{"Budget left?"}
    B -->|"no"| Z["Stop with a reason"]
    B -->|"yes"| C["Ask the model"]
    C --> D{"Wants tools?"}
    D -->|"no"| E["Answer"]
    D -->|"yes"| F["Check and run"]
    F --> G["Results into<br/>the history"]
    G --> H["Shorten if<br/>too long"]
    H --> B
    C & F -.-> R["Record"]
```

**How to read this diagram**

This is the complete agent that you're going to build. Start at the top and follow one round.

1. **Budget left?** Before every round, it checks whether there are still steps, dollars and seconds left. If not, it stops and says why.
2. **Ask the model.**
3. **Does it want tools?** If not, its text is the answer, and it's finished.
4. **If yes: check and run.** Do the arguments fit? May this user do this?
5. **The results go into the history,** so that the model sees them in the next round.
6. **Shorten if it's too long.** Old, large results are taken out.
7. **Back to the budget question.** That's the loop.

The dotted lines lead to the record. Every call to the model and every tool is written down there. You don't need it for the agent to work, but without it you can't explain afterwards why it did something.

## 2. Tools from ordinary functions

You don't want to write the JSON schema by hand for each function. Pydantic can create it from the type hints ([Type hints](../../03_professional_python/topic_01_advanced_python/04_type_hints.md), [Pydantic](../../03_professional_python/topic_03_testing_and_design/09_pydantic.md)):

```python
import inspect
import json
from collections.abc import Callable
from dataclasses import dataclass, field
from pydantic import ValidationError, create_model

class ToolError(Exception):
    """An error with a message that's meant for the model."""

@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    function: Callable
    arguments: type

    def spec(self) -> dict:
        schema = self.arguments.model_json_schema()
        schema.pop("title", None)
        return {"name": self.name, "description": self.description, "input_schema": schema}

def tool(function: Callable) -> Tool:
    fields = {n: (p.annotation, ... if p.default is inspect.Parameter.empty else p.default)
              for n, p in inspect.signature(function).parameters.items()}
    return Tool(function.__name__, inspect.cleandoc(function.__doc__), function, create_model(function.__name__, **fields))

ORDERS = {"A-1": {"item": "Keyboard", "status": "delivered", "days": 5}, "A-2": {"item": "Monitor", "status": "shipped", "days": 1}}

@tool
def find_order(order_id: str) -> dict:
    """Returns item, status and days since then for an order. order_id looks like A-1."""
    if order_id not in ORDERS:
        raise ToolError(f"There's no order {order_id}. IDs look like A-1. Use list_orders to see all of them.")
    return ORDERS[order_id]

@tool
def list_orders(status: str = "all") -> list[str]:
    """Lists the IDs of the customer's orders. status: all, shipped or delivered."""
    return [i for i, o in ORDERS.items() if status in ("all", o["status"])]

print(json.dumps(find_order.spec()))
```

```text
{"name": "find_order", "description": "Returns item, status and days since then for an order. order_id looks like A-1.", "input_schema": {"properties": {"order_id": {"title": "Order Id", "type": "string"}}, "required": ["order_id"], "type": "object"}}
```

## 3. Running a tool safely

Three kinds of errors, three different treatments:

- **Wrong arguments:** tell the model what's wrong. It corrects itself.
- **An expected error** (`ToolError`): the message goes to the model.
- **An unexpected error:** the details go into your log, and the model only gets a short message. Otherwise internal paths, SQL or keys end up in the answer.

```python
import logging
logger = logging.getLogger("agent")

def execute(tools: dict[str, Tool], name: str, raw: dict, limit: int = 4000) -> tuple[str, bool]:
    """Returns (text for the model, is it an error)."""
    if name not in tools:
        return f"There's no tool {name}. Available: {', '.join(tools)}", True
    t = tools[name]
    try:
        arguments = t.arguments(**raw)
        result = t.function(**{k: getattr(arguments, k) for k in t.arguments.model_fields})
    except ValidationError as error:
        return "Wrong arguments: " + "; ".join(f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in error.errors()), True
    except ToolError as error:
        return str(error), True
    except Exception:
        logger.debug("tool %s failed", name, exc_info=True)
        return "The tool failed because of an internal error. Try once more, or continue without it.", True
    text = result if isinstance(result, str) else json.dumps(result, ensure_ascii=False)
    return (text if len(text) <= limit else text[:limit] + f"\n... shortened, {len(text)} characters in total"), False

tools = {t.name: t for t in (find_order, list_orders)}
print(execute(tools, "find_order", {"order_id": "A-1"}))
print(execute(tools, "find_order", {"order_id": "17"}))
print(execute(tools, "find_order", {"id": "A-1"}))
```

```text
('{"item": "Keyboard", "status": "delivered", "days": 5}', False)
("There's no order 17. IDs look like A-1. Use list_orders to see all of them.", True)
('Wrong arguments: order_id: Field required', True)
```

The limit for the length is important too. A tool that returns 2 MB would fill the whole context at once.

```mermaid
flowchart TB
    A["model asks for a tool"] --> B{"arguments right?"}
    B -->|"no"| E1["say what's wrong<br/>the model corrects itself"]
    B -->|"yes"| C["run it"]
    C -->|"expected error"| E2["give the message<br/>to the model"]
    C -->|"unexpected error"| E3["log the details,<br/>tell the model only<br/>that it didn't work"]
    C -->|"ok"| R["result"]
```

**How to read this diagram**

The model asks for a tool. Read from top to bottom what can happen, and what the model gets to see in each case.

1. **The arguments are wrong,** for example a text instead of a number. The model is told exactly what's wrong, and it usually corrects itself in the next round.
2. **The tool runs, and an expected error occurs,** for example "order not found". The model gets this message as well, because it can do something with it, such as asking the user for the number.
3. **An unexpected error,** for example the database is down. You write the details into the log. The model is only told that it didn't work. Otherwise, names of servers or passwords from the error text could end up in an answer.
4. **ok:** the result goes to the model.

In none of the four cases does your program crash. For an agent, an error is simply another result.

## 4. The loop

```python
@dataclass
class Run:
    answer: str = ""
    status: str = "running"                       # finished, or the reason for stopping
    steps: list[dict] = field(default_factory=list)
    dollars: float = 0.0

@dataclass
class Agent:
    model: Callable                                # (system, messages, tool specs) -> response
    tools: dict[str, Tool]
    system: str
    max_steps: int = 12
    max_dollars: float = 0.50
    price: tuple[float, float] = (4.0, 20.0)       # per million tokens

    def run(self, task: str) -> Run:
        run, messages, seen = Run(), [{"role": "user", "content": task}], {}
        specs = [t.spec() for t in self.tools.values()]
        for _ in range(self.max_steps):
            response = self.model(self.system, messages, specs)
            run.dollars += (response.usage.input_tokens * self.price[0] + response.usage.output_tokens * self.price[1]) / 1e6
            messages.append({"role": "assistant", "content": response.content})
            if response.stop_reason != "tool_use":
                run.answer = "".join(b.text for b in response.content if b.type == "text")
                run.status = "finished" if response.stop_reason == "end_turn" else response.stop_reason
                return run
            results = []
            for block in (b for b in response.content if b.type == "tool_use"):
                key = (block.name, json.dumps(block.input, sort_keys=True))
                seen[key] = seen.get(key, 0) + 1
                if seen[key] > 2:
                    text, failed = "You've already made exactly this call twice. The result won't change. Do something else, or finish.", True
                else:
                    text, failed = execute(self.tools, block.name, block.input)
                run.steps.append({"tool": block.name, "input": block.input, "result": text[:80], "error": failed})
                results.append({"type": "tool_result", "tool_use_id": block.id, "content": text, "is_error": failed})
            messages.append({"role": "user", "content": results})
            if run.dollars >= self.max_dollars:
                run.status = "stopped: too expensive"
                return run
        run.status = "stopped: too many steps"
        return run
```

Read through it slowly once. Four points deserve attention:

- **Every `tool_use` gets a `tool_result`**, even in the case of an error. If one is missing, the next call is rejected.
- **The recognition of loops** tells the model that it's going in circles, instead of stopping immediately. This often helps it out.
- **`status`** is never forgotten. Whoever calls the agent has to be able to distinguish "finished" from "stopped".
- **`max_tokens` or `refusal`** as a stop reason isn't "finished".

## 5. Trying it out without a key

A model that follows a script, as in the tests:

```python
from types import SimpleNamespace as NS

def call(name: str, **arguments):
    return NS(type="tool_use", id=f"t{id(arguments)}", name=name, input=arguments)

def scripted(*turns):
    turns = iter(turns)
    def model(system, messages, tools):
        content = next(turns)
        wants_tool = any(b.type == "tool_use" for b in content)
        return NS(content=content, stop_reason="tool_use" if wants_tool else "end_turn", usage=NS(input_tokens=1500, output_tokens=80))
    return model

model = scripted([call("find_order", order_id="1")],
                 [call("list_orders", status="shipped")],
                 [call("find_order", order_id="A-2")],
                 [NS(type="text", text="Your monitor was sent yesterday.")])
run = Agent(model, tools, "You help customers with their orders.").run("Where's my monitor?")
for step in run.steps:
    print("!" if step["error"] else " ", step["tool"], step["input"], "->", step["result"])
print(run.status, "|", run.answer, "|", round(run.dollars, 4), "$")
```

```text
! find_order {'order_id': '1'} -> There's no order 1. IDs look like A-1. Use list_orders to see all of them.
  list_orders {'status': 'shipped'} -> ["A-2"]
  find_order {'order_id': 'A-2'} -> {"item": "Monitor", "status": "shipped", "days": 1}
finished | Your monitor was sent yesterday. | 0.0304 $
```

The first call was wrong, and the error message showed the way. That's the real strength of agents: they can correct themselves, if they're told what was wrong.

With the real model, you exchange one function:

```python
import anthropic

client = anthropic.Anthropic(timeout=60, max_retries=3)

def claude(system, messages, specs):
    return client.messages.create(model="claude-opus-5-6", max_tokens=8000, system=system, messages=messages, tools=specs,
                                  cache_control={"type": "ephemeral"})

print(Agent(claude, tools, "You help customers with their orders.").run("Where's my monitor?").status)      # finished
```

`cache_control` at the top level lets the unchanged beginning of the history be read from the cache. With agents, that's the simplest way of saving 80 percent of the input costs.

The SDK also contains such a loop ready-made, called the **tool runner**. It takes functions with a decorator, and does everything from sections 2 to 4 for you. For your own limits, records and approvals, your own loop remains the clearest way.

## 6. When the history gets too long

After 30 steps, there are perhaps 100,000 tokens in the history, most of them old results of tools. Three ways, from simple to complicated:

1. **Shorten the results** right when they arrive (we already do this).
2. **Clear old results:** the call remains, and the content is replaced by a note.
3. **Summarise** the older part with a model ([4: Memory and planning](04_memory_and_planning.md)).

```python
def clear_old_results(messages: list[dict], keep: int = 3) -> list[dict]:
    positions = [i for i, m in enumerate(messages) if m["role"] == "user" and isinstance(m["content"], list)]
    old = set(positions[:-keep]) if keep else set(positions)
    return [{**m, "content": [{**r, "content": "[cleared; call the tool again if you need it]"} for r in m["content"]]} if i in old else m
            for i, m in enumerate(messages)]

history = [{"role": "user", "content": "task"}] + [m for n in range(5) for m in (
    {"role": "assistant", "content": f"call {n}"}, {"role": "user", "content": [{"type": "tool_result", "tool_use_id": n, "content": f"long result {n}"}]})]
print([m["content"][0]["content"][:13] for m in clear_old_results(history) if isinstance(m["content"], list)])
# ['[cleared; cal', '[cleared; cal', 'long result 2', 'long result 3', 'long result 4']
```

Two things to be careful about. Never remove a `tool_use` without its `tool_result`; they belong together. And every change at the front makes the cache invalid, so clear rarely and a lot at once, not a little in each step. Current Claude models also check that their thinking blocks are only sent back in an unchanged history. So with these, don't rewrite the history yourself, but use the functions of the API for this (**context editing** and **compaction**).

```text
before     [task] [result 1: 8,000] [result 2: 9,000] ... [result 29] [result 30]

after      [task] [result 1: removed] [result 2: removed] ... [result 29] [result 30]
                  |---- can be fetched again if needed ----|  |-- word for word --|
```

**How to read this diagram**

After 30 steps, the history contains 30 results, and some of them are huge. Everything is sent along with every round.

1. **Before:** result 1 with 8,000 tokens and result 2 with 9,000 are still there word for word, although the agent finished with them long ago.
2. **After:** the old ones have been replaced by a short note, "removed". The task at the front and the newest results at the back stay as they are.

The note matters. The model sees that there was something, and it can call the tool again if it needs it after all. If you deleted the whole message, the order of calls and results would no longer be right, and the API would return an error.

This saves money, and the answers often get better too, because the model isn't distracted by old things.

## 7. Tests

```python
def test_stops_when_it_runs_in_circles():
    model = scripted(*[[call("list_orders")] for _ in range(20)])
    run = Agent(model, tools, "", max_steps=5).run("x")
    assert run.status == "stopped: too many steps" and len(run.steps) == 5
    assert "already made exactly this call" in run.steps[2]["result"]

def test_stops_when_too_expensive():
    model = scripted(*[[call("find_order", order_id=f"B-{n}")] for n in range(20)])
    assert Agent(model, tools, "", max_dollars=0.02).run("x").status == "stopped: too expensive"

def test_internal_errors_stay_internal():
    def broken() -> str:
        """Always fails."""
        raise RuntimeError("password=secret123")
    text, failed = execute({"broken": tool(broken)}, "broken", {})
    assert failed and "secret123" not in text

for test in (test_stops_when_it_runs_in_circles, test_stops_when_too_expensive, test_internal_errors_stay_internal):
    test()
print("all tests passed")
```

None of these tests needs a model, and all of them check things that go wrong in reality.

## How an AI Engineer uses this

An internal agent that answers questions about servers has been running for a month. One morning, the costs for one single request are 38 dollars. You open the record: 410 steps. The tool `get_logs` returned an empty list for a server with a typing error in its name. The agent tried it again and again, with other periods of time.

Three changes, in the order of their benefit:

1. The tool now says: "There's no server `web-pord-1`. Similar: `web-prod-1`." Before, "nothing found" and "doesn't exist" looked the same.
2. A limit of 25 steps and 1 dollar per request.
3. An alarm if more than 2 percent of the runs reach the limit.

The limit would have prevented the damage. The better message prevents the cause.

## Common mistakes

- A loop with `while True` and no limit.
- Returning exceptions unfiltered to the model.
- "Error" as a message, without saying what would be right.
- Forgetting a `tool_result`.
- Not distinguishing stopped from finished.
- Clearing the history a little in every step, and losing the cache each time.

## Interview questions with answers

**Question 1: Describe the loop of an agent. What do you have to pay attention to?**

**Answer:** The history and the tool descriptions go to the model. If it wants tools, I check the arguments, run them, attach the results with the matching ID, and ask again. If it wants none, that's the answer. What matters: limits for steps, costs and time. Errors as understandable results, but internal details only in the log. Recognising repeated calls. Limiting long results. A status that distinguishes finished from stopped. And a record of every step.

**Why it matters:** Everybody knows the simple loop. The additions show experience.

**Real example:** Our most expensive run had 410 steps because "nothing found" and "doesn't exist" looked the same.

**Follow-up:** How do you test it? **Answer:** With a model that follows a script. This way, I can test loops, errors and limits exactly and without costs. The quality of the decisions is measured by evals with the real model.

---

**Question 2: Why build it yourself when there are frameworks?**

**Answer:** For understanding, always. For production, it depends. My own loop is 150 lines that everybody in the team can read, and I control limits and records exactly. I take a framework such as LangGraph when I need saved states, interruptions for approvals, complicated sequences or continuing after a crash. I'd have to build and maintain that myself otherwise.

**Why it matters:** Both extremes, "always a framework" and "never a framework", are bad signs.

**Real example:** We started with our own loop, and changed to LangGraph after five months, when a case had to wait for an approval for several days.

**Follow-up:** How do you make the change easy? **Answer:** By keeping the tools as ordinary functions, and the prompts and evals independent of the loop.

### More questions, short answers

1. **What does an unknown tool return?** An error with the list of available tools.
2. **Why limit the length of results?** One large result can fill the whole context and is paid for again in each step.
3. **What does the model get in the case of an internal error?** A neutral message without details.
4. **How do you recognise a loop?** The same tool with the same arguments several times.

## Quick revision

```text
ask -> tool_use? -> check, run -> tool_result for each -> ask again
stop: end_turn, steps, dollars, seconds
```

- Schema from type hints.
- Wrong argument, expected error, internal error: three treatments.
- Error messages show the way.
- Status, record, tests with a script.

## Quick self-check

1. The model asks for three tools, and one fails. How many results do you send back?
2. The stop reason is `max_tokens`. Is the run finished?
3. Why is "no result" a bad message for a server that doesn't exist?

<details>
<summary>Answers</summary>

1. Three. The failed one as an error.
2. No. The answer was cut off.
3. The model believes that the server exists, and tries other parameters instead of correcting the name.

</details>

## Resources

- [Anthropic: how tool use works](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview): messages, results, errors
- [Anthropic cookbook: agent patterns](https://github.com/anthropics/claude-cookbooks): small, readable examples
- [12-factor agents](https://github.com/humanlayer/12-factor-agents): principles for agents in production

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Agent foundations.

**Previous:** [1: Agents and workflows](01_what_agents_are.md) · **Next:** [3: Designing good tools](03_tools_design.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2009_agents_and_mcp/topic_01_agent_foundations/02_agent_from_scratch.md)*
