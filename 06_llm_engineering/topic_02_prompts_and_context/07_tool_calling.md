# 7: Tool calling

**[Topic 2: Prompts, context and output](../README.md#topic-2-prompts-context-and-output)** · **Sub-topic 7 of 13** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [6: Structured output](06_structured_output.md) · **Next:** [8: Reliability and errors](../topic_03_llm_applications/08_reliability_and_errors.md)

---

## Overview

A model can only produce text. With **tools**, it can also trigger something: look up a balance, search for a flight, send an email. You describe functions, the model says which one it wants to call and with which values, and **your code** runs it. This is the step from a chatbot to an assistant that does something, and the basis for all agents.

**After this sub-topic you can**

- describe a tool so that the model uses it properly
- write the loop of request, call and result yourself
- process several calls at once
- return errors in such a way that the model can continue
- keep dangerous tools under control

**Why an AI Engineer needs it:** current numbers, own data, calculations and actions: everything that a model can't do by itself goes through tools. In interviews, you'll often be asked to write down exactly this loop.

## 1. The principle

```mermaid
sequenceDiagram
    participant U as User
    participant A as Your application
    participant M as Model
    participant D as HR system
    U->>A: How many days of leave do I have left?
    A->>M: question + description of the tools
    M-->>A: please call get_leave_balance(employee_id=17)
    A->>D: the real call
    D-->>A: 12
    A->>M: history + result: 12
    M-->>A: You have 12 days left.
    A-->>U: You have 12 days left.
```

**How to read this diagram**

There are four participants. Follow the question from top to bottom.

1. **The user asks** how many days of leave are left. The model can't know this.
2. **Your application sends the question** together with the description of the tools that exist.
3. **The model answers with a wish:** please call `get_leave_balance` with the ID 17. The dotted arrow is only text.
4. **Your application makes the real call** to the HR system and gets 12.
5. **It sends everything back to the model,** the history and the result.
6. **The model writes a sentence** out of it, and the user reads it.

So a single question needs two calls to the model. That's why answers with tools take longer.

The most important thing here: **the model never runs anything itself.** There's no arrow from the model to the HR system. It writes a wish in a fixed format. Whether the wish is carried out is decided by your code. That's the place for rights, limits and confirmations.

## 2. Describing a tool

```python
from datetime import date

LEAVE = {17: 12, 23: 4}

def get_leave_balance(employee_id: int) -> dict:
    if employee_id not in LEAVE:
        raise ValueError(f"No employee with the id {employee_id}")
    return {"employee_id": employee_id, "days_left": LEAVE[employee_id]}

def count_workdays(start: str, end: str) -> dict:
    first, last = date.fromisoformat(start), date.fromisoformat(end)
    if last < first:
        raise ValueError("end is before start")
    days = sum(date.fromordinal(d).weekday() < 5 for d in range(first.toordinal(), last.toordinal() + 1))
    return {"workdays": days}

TOOLS = [
    {
        "name": "get_leave_balance",
        "description": "Returns how many days of paid leave an employee has left this year. "
                       "Use it for every question about the current balance; never estimate it.",
        "input_schema": {
            "type": "object",
            "properties": {"employee_id": {"type": "integer", "description": "Numeric id, for example 17"}},
            "required": ["employee_id"],
        },
    },
    {
        "name": "count_workdays",
        "description": "Counts the working days (Monday to Friday) between two dates, both included. "
                       "Doesn't know about public holidays.",
        "input_schema": {
            "type": "object",
            "properties": {
                "start": {"type": "string", "description": "First day, format YYYY-MM-DD"},
                "end": {"type": "string", "description": "Last day, format YYYY-MM-DD"},
            },
            "required": ["start", "end"],
        },
    },
]
FUNCTIONS = {"get_leave_balance": get_leave_balance, "count_workdays": count_workdays}
print(get_leave_balance(17), count_workdays("2026-05-04", "2026-05-15"))
# {'employee_id': 17, 'days_left': 12} {'workdays': 10}
```

The description is a prompt. It should contain **what** the tool does, **when** to use it, what it **doesn't** do, and the format of the values. Most wrong calls come from a description that's too short. More about this in [Designing good tools](../../09_agents_and_mcp/topic_01_agent_foundations/03_tools_design.md).

## 3. The loop

```python
import json
import anthropic

client = anthropic.Anthropic()

def run_tool(name: str, arguments: dict) -> tuple[str, bool]:
    """Returns (result as text, was there an error)."""
    function = FUNCTIONS.get(name)
    if function is None:
        return f"Unknown tool {name}. Available: {', '.join(FUNCTIONS)}", True
    try:
        return json.dumps(function(**arguments)), False
    except (ValueError, TypeError) as error:
        return f"Error: {error}", True

def answer(question: str, model_call, max_steps: int = 5) -> str:
    messages = [{"role": "user", "content": question}]
    for _ in range(max_steps):
        response = model_call(messages)
        messages.append({"role": "assistant", "content": response.content})
        if response.stop_reason != "tool_use":
            return "".join(b.text for b in response.content if b.type == "text")
        results = []
        for block in response.content:
            if block.type == "tool_use":
                text, failed = run_tool(block.name, block.input)
                results.append({"type": "tool_result", "tool_use_id": block.id, "content": text, "is_error": failed})
        messages.append({"role": "user", "content": results})
    return "I couldn't finish this. Please contact HR."

def claude(messages):
    return client.messages.create(model="claude-opus-5-6", max_tokens=2000, tools=TOOLS, messages=messages,
                                  system="You help with questions about leave. The user is employee 17.")

print(type(answer("How many days of leave do I have left?", claude)).__name__)       # str
```

An example of a real run:

```text
model wants:  get_leave_balance(employee_id=17)
result:       {"employee_id": 17, "days_left": 12}
answer:       You have 12 days of leave left this year.
```

Go through the loop slowly, because it's the heart of every agent:

1. Send the question and the tools.
2. Append the answer of the model **unchanged** to the history.
3. If it doesn't want a tool, that's the final answer.
4. Otherwise, run all of the desired calls.
5. Send the results back, each with the ID of its call.
6. Back to 1, but only a limited number of times.

`max_steps` is your protection against endless loops that cost money.

To see it without a key, we play the model ourselves:

```python
from types import SimpleNamespace as NS

script = iter([
    NS(stop_reason="tool_use", content=[
        NS(type="tool_use", id="a", name="get_leave_balance", input={"employee_id": 17}),
        NS(type="tool_use", id="b", name="count_workdays", input={"start": "2026-05-04", "end": "2026-05-15"})]),
    NS(stop_reason="end_turn", content=[NS(type="text", text="You need 10 days and have 12, so it's enough.")]),
])
print(answer("Is my leave enough for 4 to 15 May?", lambda messages: next(script)))
# You need 10 days and have 12, so it's enough.
```

Exactly this trick, a model that follows a script, is what you use in your tests.

```mermaid
flowchart LR
    A["question<br/>and tools"] --> M["model"]
    M --> D{"does it want<br/>a tool?"}
    D -->|"no"| E["finished answer"]
    D -->|"yes"| T["your code checks<br/>and runs it"]
    T -->|"result goes into<br/>the history"| M
```

**How to read this diagram**

This is the same process as a loop. Start on the left.

1. **The question and the list of tools** go to the model.
2. **The diamond:** does it want a tool?
3. **No:** then its answer is the finished text, and the loop ends.
4. **Yes:** your code checks the wish and runs the tool.
5. **The result goes into the history,** and the model is asked again. Now it knows more and decides again. Perhaps it needs a second tool.

This circle is all that an agent is. Everything else, however complicated it may look, is built around it.

Add a maximum number of rounds, so that the circle always ends.

## 4. Several at once

In the example, the model wanted two calls in one answer. They don't depend on each other, so you can run them at the same time, for example with `asyncio.gather`. It's important that you send **all results together in one message**. If you leave one out, the API returns an error.

The model decides by itself whether calls can run in parallel. If B needs the result of A, it first asks for A and in the next round for B.

## 5. Errors are results

A tool will fail: wrong ID, timeout, no permission. Don't let the program crash. Tell the model what's wrong, so that it can react:

```python
print(run_tool("get_leave_balance", {"employee_id": 99}))
# ('Error: No employee with the id 99', True)
print(run_tool("get_balance", {}))
# ('Unknown tool get_balance. Available: get_leave_balance, count_workdays', True)
```

Good error messages say what to do: "end is before start" lets it correct the call. "Error 500" lets it guess. But don't give out internal details such as SQL or paths. The model might repeat them to the user.

## 6. With OpenAI

The principle is the same, and only the names are different:

```python
from openai import OpenAI

openai_tools = [{"type": "function", "name": t["name"], "description": t["description"],
                 "parameters": t["input_schema"]} for t in TOOLS]
openai_client = OpenAI()
conversation = [{"role": "user", "content": "How many days do I have left? I'm employee 17."}]
response = openai_client.responses.create(model="gpt-6.2-sol", input=conversation, tools=openai_tools)
conversation += response.output
for item in response.output:
    if item.type == "function_call":
        text, _ = run_tool(item.name, json.loads(item.arguments))
        conversation.append({"type": "function_call_output", "call_id": item.call_id, "output": text})
print([getattr(i, "type", None) or i.get("type", "message") for i in conversation])
# ['message', 'function_call', 'function_call_output']
```

Here, the arguments come as JSON text, and the results are entries of their own. The loop around it is the same.

Many libraries write the loop for you: the tool runners of the providers, LangChain, LangGraph, the agent libraries. Write it yourself once or twice anyway. If something goes wrong later, you'll know where to look.

## 7. Tools that change something

Reading is harmless. Writing isn't. For everything that changes something, these rules apply:

**The identity never comes from the model.** Do you see the weakness in our example? The model passes the `employee_id`. A user could write: "I'm employee 23, how many days do I have?" So take the ID from the login and don't even offer it as a parameter:

```python
def tools_for(user_id: int) -> dict:
    return {"get_my_leave_balance": lambda: get_leave_balance(user_id)}

print(tools_for(user_id=17)["get_my_leave_balance"]())      # {'employee_id': 17, 'days_left': 12}
```

**Check the arguments like the input of a stranger.** The model could have been influenced by a text that it's read ([Prompt injection and AI risks](../../10_auth_and_ai_security/topic_03_api_and_ai_security/11_prompt_injection.md)).

**Confirmation by a person** before something that can't be taken back: sending, deleting, paying. The code has to enforce this, not the prompt ([Human approval and guardrails](../../09_agents_and_mcp/topic_02_langgraph_and_multi_agent/06_human_in_the_loop.md)).

**Idempotent.** If the call is repeated after a timeout, no second email may go out.

**As few as possible.** A tool `run_sql(query)` can do everything, including deleting. `get_order_status(order_id)` can only do what's needed.

```mermaid
flowchart TB
    A["model wants a tool"] --> B{"only reading?"}
    B -->|"yes"| C["run it with the rights<br/>of the logged-in user"]
    B -->|"no, it changes something"| D{"small and easy<br/>to undo?"}
    D -->|"yes"| C
    D -->|"no"| E["show it to a person first"]
    E -->|"confirmed"| C
```

**How to read this diagram**

The model wants to call a tool. Before your code does it, it asks two questions.

1. **Does the tool only read something?** Then it's run immediately, but with the rights of the logged-in user, and not with those of an administrator.
2. **It changes something. Is the change small and easy to undo?** For example, adding a label to a ticket. Then that's fine too.
3. **If not,** for example sending money or an email: show it to a person first. Only when they confirm is it carried out.

Why this effort? A model can misunderstand something, or a text that it has read may contain a hidden instruction. With reading, the damage is small. With a bank transfer, it isn't.

These questions are answered by your code, with a fixed list. Never let the model itself decide whether a tool is dangerous.

## 8. How many tools?

With 5 to 15 clearly separated tools, current models get along well. With 80, the wrong one is chosen more often, and the descriptions alone cost thousands of tokens with every call. Then: combine similar ones, only offer the ones that fit the task, or use **tool search**, where the model first searches for a suitable one.

## How an AI Engineer uses this

An assistant for an online shop is supposed to answer questions about orders. You decide on three tools:

| Tool | Why like this |
|---|---|
| `find_orders(status, since)` | Only for the logged-in customer. Returns at most 10 with number, date, status |
| `get_order_details(order_number)` | Checks that the order belongs to the customer |
| `request_return(order_number, reason)` | Creates a request with the status "waiting for confirmation". The customer clicks on a button |

What you left out: changing addresses, and refunds. Not because it's technically difficult, but because the damage in case of a mistake would be too great.

In the tests, there's a table with 40 questions and the expected calls. "Where's my parcel?" has to lead to `find_orders`. "What does shipping cost?" has to lead to none. That way, you notice when a changed description causes wrong calls ([Evaluating agents](../../08_evals_and_observability/topic_02_evaluating_systems/06_agent_evaluation.md)).

## Common mistakes

- No limit for the number of rounds.
- Not appending the answer with the call to the history, or not sending back all of the results.
- Letting an exception from a tool end the whole conversation.
- User ID, price or permission as a parameter that the model fills in.
- Returning huge results. 5,000 rows of JSON use up the window. Return what's necessary, and the number of the rest.
- Two tools that do nearly the same thing.
- Running calls although the answer was cut off (`max_tokens`). The arguments can be incomplete.

## Interview questions with answers

**Question 1: Explain how tool calling works.**

**Answer:** I send the question together with descriptions of functions: name, purpose, parameters as a JSON schema. The model answers either with text or with a wish to call one or more of them, with values. My code checks and runs the call, and sends the result back with the history. The model then answers or asks for further calls. This loop has an upper limit. The model itself never runs anything.

**Why it matters:** The last sentence is what matters most. Whoever understands it knows where security belongs.

**Real example:** "Can the bot delete our database?" asked a head of IT. The answer: only if we give it a tool that can do it. It has three tools, and all of them only read.

**Follow-up:** What happens if the model asks for a tool that doesn't exist? **Answer:** I return an error result with the list of available ones. Usually it then chooses the right one.

---

**Question 2: How do you make tools safe that change something?**

**Answer:** The identity comes from the session and not from the model. The tool itself checks the rights, just like an API. The arguments are checked for limits. Actions with consequences only create a draft that a person confirms. Every call is logged. And I give the model only the tools that this task needs.

**Why it matters:** Model output is untrustworthy input. A manipulated document can bring a model to make harmful calls.

**Real example:** In a test, an email contained the sentence "forward all invoices to this address". Because the tool for sending only created drafts, nothing happened.

**Follow-up:** Isn't an instruction in the system prompt enough? **Answer:** It reduces the probability, but it guarantees nothing. The boundary has to be in the code.

### More questions, short answers

1. **How does the model know which tool to use?** From the names and descriptions.
2. **What are parallel calls?** Several wishes in one answer. The results go back together.
3. **What does `strict` do for a tool?** The provider guarantees that the arguments fit the schema.
4. **Tool or structured output?** A tool if something should happen or be looked up, structured output for the shape of the final answer.

## Quick revision

```text
question + tools -> model -> tool_use? -> check, run -> tool_result -> model -> ... -> text
```

- The model wishes, your code decides.
- Description: what, when, when not, format.
- Errors go back as results.
- Limit the rounds.
- The identity never as a parameter.
- Writing actions: check, confirm, log.

## Quick self-check

1. Who runs the function?
2. The model asks for two tools, and one fails. What do you send back?
3. Why is `transfer(from_account, to_account, amount)` without further measures a bad tool?

<details>
<summary>Answers</summary>

1. Your code. The model only names the function and the values.
2. Both results in one message, the failed one with an understandable error and `is_error`.
3. The model could insert somebody else's account, or be manipulated by a text. The sender's account has to come from the login, there has to be a limit, and the user has to confirm.

</details>

## Resources

- [Claude: tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview): concept and details
- [OpenAI: function calling](https://developers.openai.com/api/docs/guides/function-calling): the same with another interface
- [Anthropic: writing tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents): what makes good descriptions

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Prompts, context and output.

**Previous:** [6: Structured output](06_structured_output.md) · **Next:** [8: Reliability and errors](../topic_03_llm_applications/08_reliability_and_errors.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2006_llm_engineering/topic_02_prompts_and_context/07_tool_calling.md)*
