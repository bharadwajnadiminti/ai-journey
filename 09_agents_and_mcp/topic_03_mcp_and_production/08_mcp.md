# 8: Model Context Protocol

**[Topic 3: MCP, skills and production](../README.md#topic-3-mcp-skills-and-production)** · **Sub-topic 8 of 12** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [7: Several agents](../topic_02_langgraph_and_multi_agent/07_multi_agent.md) · **Next:** [9: MCP servers with login and safety](09_mcp_security.md)

---

## Overview

Imagine that every AI application needs its own connection to every system: Claude to your calendar, ChatGPT to your calendar, your own agent to your calendar. Three programs for the same thing. The **Model Context Protocol** (MCP) is a common standard for this: whoever writes **one** MCP server for the calendar can use it in all applications that speak MCP. In this sub-topic, you build such a server and a client.

**After this sub-topic you can**

- explain host, client and server
- distinguish tools, resources and prompts
- build an MCP server in Python and test it
- connect it with an application and with your own agent
- decide when MCP is worth it and when a function is enough

**Why an AI Engineer needs it:** since the end of 2024, MCP has become the usual way of connecting AI applications with systems. All large providers support it. In companies, "write an MCP server for our system X" is a typical first task.

State of these notes: specification **2026-07-28**, Python SDK **2.4**. In July 2026, a lot changed. Many articles on the internet still describe the older version, in which the server class was called `FastMCP`.

## 1. Who talks to whom

```mermaid
flowchart LR
    subgraph H["Host: the application, for example Claude Desktop, VS Code, your agent"]
        M["Model"]
        C1["Client 1"]
        C2["Client 2"]
    end
    C1 <-->|"MCP"| S1["Server: calendar"]
    C2 <-->|"MCP"| S2["Server: database"]
    S1 --> K[("Calendar system")]
    S2 --> D[("PostgreSQL")]
```

**How to read this diagram**

The large box on the left is the application that you use. On the right are two servers, and behind them the real systems. Follow a question such as "Am I free on Tuesday?" from left to right.

1. **The model** in the host decides that it needs the calendar.
2. **Client 1** passes this wish on to the calendar server. There's exactly one client for each server.
3. **The server** asks the real calendar system and sends the result back the same way.

The double arrows with "MCP" are the standard. Both sides speak the same language there. So the calendar server that somebody else has written works in each of these applications, without anything being adapted.

Without a standard, 5 applications and 10 systems would need 50 connections. With it, there are 15 parts: 5 clients and 10 servers. Here are the terms once more:

- **Host:** the application with the model. It decides which tools the model gets, and asks the user for permission.
- **Client:** the part of the host that talks to **one** server.
- **Server:** offers abilities. It doesn't know the model and doesn't see the conversation.

A server can offer three things:

| | What | Who decides on the use | Example |
|---|---|---|---|
| **Tools** | Functions that do something | The model | `book_leave(...)` |
| **Resources** | Data for reading, with an address | The application or the user | `policy://leave` |
| **Prompts** | Finished templates | The user, often as a `/command` | "Write a request for leave" |

In practice, 90 percent of all servers only offer tools. Not all hosts support the other two.

## 2. A server in Python

```shell
uv add mcp
```

```python
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

LEAVE = {"u17": {"name": "Asha", "left": 9}, "u18": {"name": "Ben", "left": 0}}

server = MCPServer("leave", instructions="Data about leave. Use find_employee first if you only have a name.")

@server.tool()
def find_employee(name: str) -> list[dict[str, str]]:
    """Finds employees by name (part of it is enough). Returns id and name for each hit."""
    return [{"id": i, "name": e["name"]} for i, e in LEAVE.items() if name.lower() in e["name"].lower()]

@server.tool()
def days_left(employee_id: str) -> dict[str, int]:
    """Returns the days of leave that are left this year. employee_id looks like u17."""
    if employee_id not in LEAVE:
        raise ToolError(f"There's no employee {employee_id}. Use find_employee to get the id.")
    return {"days_left": LEAVE[employee_id]["left"]}

@server.resource("policy://leave")
def leave_policy() -> str:
    """The leave policy as text."""
    return "Every employee gets 24 days of paid leave per year."

@server.prompt()
def leave_request(start: str, days: int) -> str:
    """Write a polite request for leave."""
    return f"Write a short, friendly request for {days} days of leave from {start}."
```

That's a complete server. The name, the docstring and the type hints become the description of the tool, just as in [2: An agent without a framework](../topic_01_agent_foundations/02_agent_from_scratch.md). Everything from [3: Designing good tools](../topic_01_agent_foundations/03_tools_design.md) applies here too.

Notice `ToolError`: its message goes to the model. With every other exception, the SDK only says "Error executing tool", so that no internal details get out.

To start it, you add one line at the end of the file:

```python
if __name__ == "__main__":
    server.run()                                         # stdio, for local use
    # server.run("streamable-http", port=8000)           # over the network, at http://127.0.0.1:8000/mcp
```

## 3. Trying it out with a client

For tests, you connect the client directly with the server object, without a process and without a network:

```python
import asyncio
from mcp import Client

async def main():
    async with Client(server) as client:
        print(client.server_info.name, client.protocol_version)
        for t in (await client.list_tools()).tools:
            print("-", t.name, "|", list(t.input_schema["properties"]))
        good = await client.call_tool("days_left", {"employee_id": "u17"})
        print(good.structured_content, good.is_error)
        bad = await client.call_tool("days_left", {"employee_id": "Asha"})
        print(bad.content[0].text, bad.is_error)
        print((await client.read_resource("policy://leave")).contents[0].text)
        print((await client.get_prompt("leave_request", {"start": "4 May", "days": "5"})).messages[0].content.text)

asyncio.run(main())
```

```text
leave 2026-07-28
- find_employee | ['name']
- days_left | ['employee_id']
{'days_left': 9} False
Error executing tool days_left: There's no employee Asha. Use find_employee to get the id. True
Every employee gets 24 days of paid leave per year.
Write a short, friendly request for 5 days of leave from 4 May.
```

The same `Client` also takes an address (`Client("https://.../mcp")`) or the command for a local process. So your tests and your real use run with the same code.

For looking around by hand, there's the **MCP Inspector**, a web page on which you can call every tool: `npx @modelcontextprotocol/inspector uv run server.py`.

## 4. How it works underneath

The messages are JSON-RPC, so simple JSON objects with `method` and `params`:

```json
{"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "days_left", "arguments": {"employee_id": "u17"}}}
```

There are two ways of transporting them:

| Transport | How | For |
|---|---|---|
| **stdio** | The host starts your program, and they talk through standard input and output | Local tools on your own computer |
| **Streamable HTTP** | Ordinary HTTP POST requests | Servers in the network, for many users |

With stdio, there's a classic trap: never use `print` in the server. Every output on the standard output destroys the messages. Write logs to `stderr`, which `logging` does by default.

Since the version of July 2026, the protocol is **stateless**: each request contains everything that's necessary, including the version. There's no greeting at the beginning any more, and no session. For you, this means that a server in the network can run behind an ordinary load balancer with as many copies as you like, or as a Lambda function. If you need something between two calls, the tool returns an ID, and the next call gets it as an argument (`basket_id`).

The Python SDK also understands clients with the older version, so you don't have to deal with this yourself.

```mermaid
sequenceDiagram
    participant H as host with the model
    participant S as MCP server
    H->>S: initialize (who are you, what can you do?)
    H->>S: tools/list
    S-->>H: names, descriptions, schemas
    Note over H: the model chooses a tool
    H->>S: tools/call with arguments
    S-->>H: result as text
```

**How to read this diagram**

This is the conversation between the host and a server. Time runs from top to bottom.

1. **`initialize`:** the two introduce themselves and agree on what they both can do.
2. **`tools/list`:** the host asks which tools there are.
3. **The server answers** with names, descriptions and schemas. The model chooses later based on exactly these texts, so a good description is important.
4. **The model chooses a tool.** This happens in the host. The server doesn't notice anything.
5. **`tools/call`:** the host calls the tool with the arguments.
6. **The result comes back as text** and goes into the history.

If a tool is never used, check step 3 first. Is it in the list at all? And would you know from its description when it should be used?

## 5. Connecting it

**With a finished application.** In Claude Code, for example:

```shell
claude mcp add leave -- uv run /path/to/server.py
claude mcp add --transport http wiki https://wiki.example.com/mcp
```

The first line connects a server that runs on your own computer. The second one connects a server in the network.

Other hosts use a file with the same information: a command and its arguments, or an address.

**With your own agent.** You read the list of tools and translate it into the format of the model:

```python
async def tools_for_claude(client: Client, prefix: str) -> list[dict]:
    return [{"name": f"{prefix}__{t.name}", "description": t.description or "", "input_schema": t.input_schema}
            for t in (await client.list_tools()).tools]

async def run_mcp_tool(client: Client, prefix: str, name: str, arguments: dict) -> tuple[str, bool]:
    result = await client.call_tool(name.removeprefix(f"{prefix}__"), arguments)
    return "\n".join(c.text for c in result.content if c.type == "text"), bool(result.is_error)

async def demo():
    async with Client(server) as client:
        print([t["name"] for t in await tools_for_claude(client, "leave")])
        print(await run_mcp_tool(client, "leave", "leave__find_employee", {"name": "ash"}))

asyncio.run(demo())
```

```text
['leave__find_employee', 'leave__days_left']
('{"id":"u17","name":"Asha"}', False)
```

The prefix prevents two servers with a tool `search` from getting in each other's way. In the loop of your agent, only one place changes: instead of a function, `run_mcp_tool` is called.

The SDKs of the providers also contain helpers that do this translation for you, and some APIs can call a remote MCP server directly.

## 6. Asking the user

Sometimes a tool notices that something's missing: "Really book, although it's only 2 days before?" With **elicitation**, a server can ask the user through the host. In the SDK, you describe the question as a function, and the answer arrives as an argument that the model doesn't see:

```python
from typing import Annotated
from pydantic import BaseModel
from mcp import types
from mcp.server.mcpserver import AcceptedElicitation, Elicit, ElicitationResult, Resolve

class Confirm(BaseModel):
    ok: bool

async def ask_confirmation() -> Elicit[Confirm]:
    return Elicit("Book the leave now?", Confirm)

@server.tool()
async def book_leave(employee_id: str, start: str, days: int,
                     answer: Annotated[ElicitationResult[Confirm], Resolve(ask_confirmation)]) -> str:
    """Books leave. The user is asked for confirmation before."""
    if not (isinstance(answer, AcceptedElicitation) and answer.data.ok):
        return "Not booked. The user didn't confirm."
    LEAVE[employee_id]["left"] -= days
    return f"Booked: {days} days from {start}."

async def user_says_yes(context, params) -> types.ElicitResult:
    print("question to the user:", params.message)
    return types.ElicitResult(action="accept", content={"ok": True})

async def confirm_demo():
    async with Client(server, elicitation_callback=user_says_yes) as client:
        result = await client.call_tool("book_leave", {"employee_id": "u17", "start": "4 May", "days": 5})
        print(result.content[0].text)

asyncio.run(confirm_demo())
# question to the user: Book the leave now?
# Booked: 5 days from 4 May.
```

Behind the scenes, the server doesn't keep the connection open. It answers "I still need something" (`input_required`), and the client repeats the request with the answer. That's why it also works without a session.

Never ask for passwords this way. The specification forbids it.

## 7. When MCP, and when not?

**MCP is worth it** when several applications should use the same abilities, when the tool belongs to another team or company, or when users should be able to connect it themselves in finished applications.

**An ordinary function is enough** when only your own application needs it. A call within the program is faster, simpler to test, and has no network that can fail. You can always make it an MCP server later, because the function remains the same.

**A skill is better** when the agent isn't missing an ability, but knowledge: how your team answers a ticket, or which steps belong to a release. That's a folder with instructions and needs no server ([10: Agent Skills](10_agent_skills.md)).

Before you write a server, look whether there's already one. For GitHub, Slack, databases, browsers and many others, there are official ones. But read [9: MCP servers with login and safety](09_mcp_security.md) first: an MCP server is foreign code that your agent trusts.

## How an AI Engineer uses this

Your company has three AI applications: a chat in the intranet, an assistant in the development environment and an agent for support. All of them should be able to read from the ticket system. Until now, there have been three implementations, of which one is broken.

You write one MCP server with five tools: `search_tickets`, `get_ticket`, `add_comment`, `create_ticket`, `list_my_tickets`. Not 40 like the API of the system. It runs as a small service in the network, and each user logs in with their company account ([9: MCP servers with login and safety](09_mcp_security.md)).

The three applications enter one address. When the ticket system changes its API in spring, you adapt one place. And colleagues connect the server with their own tools, which nobody had planned.

## Common mistakes

- Turning a whole REST API into 60 tools.
- `print` in a stdio server.
- Bare exceptions, and then wondering why the model only sees "Error executing tool".
- Keeping something in global variables between two calls. With several copies, it's gone.
- Following articles from 2025 with `FastMCP` and sessions, without having looked at the version.
- MCP inside a single application, because it's modern.

## Interview questions with answers

**Question 1: What's MCP, and what problem does it solve?**

**Answer:** An open protocol with which AI applications are connected to tools and data. Without a standard, you need a separate connection for each pair of application and system, so with 5 applications and 10 systems, up to 50. With MCP, each application implements the client once and each system the server once, so 15. A server offers tools that the model calls, resources that are read, and prompts as templates. The messages are JSON-RPC, locally over stdio or in the network over HTTP.

**Why it matters:** You show that you've understood the benefit and not only the abbreviation.

**Real example:** We replaced three different ticket connections with one server. Since then, a change in the ticket system has been half an hour of work.

**Follow-up:** How does it differ from function calling? **Answer:** Function calling is how the model says that it wants to call a function. MCP is how the application finds the function and carries it out, if it's in another program. They complement each other: tools from MCP are given to the model through function calling.

---

**Question 2: What changed with the specification of July 2026?**

**Answer:** The protocol became stateless. The greeting at the beginning and the session disappeared, and every request carries its version and its abilities. So servers run behind an ordinary load balancer. Questions to the user no longer go through an open connection. The server answers that it needs something, and the client repeats the request with the answer. Long-running tasks became an extension. Some functions such as sampling, roots and logging are deprecated.

**Why it matters:** It shows that your knowledge isn't from an old article.

**Real example:** Before the change, we needed sticky sessions on the load balancer. Now, each request can go to any copy.

**Follow-up:** And how do you keep a state then? **Answer:** Explicitly: a tool returns an ID, and it's an argument of the next call. The data are in a database.

### More questions, short answers

1. **Tool or resource?** The model calls a tool itself. A resource is chosen by the application or the user.
2. **Which transport for a local server?** stdio.
3. **Why a prefix for the names?** Several servers can have a tool with the same name.
4. **What does the model see when an ordinary exception occurs?** Only that the tool failed. Use `ToolError` for a helpful message.

## Quick revision

```text
host (application + model) -> client -> MCP -> server -> system
server: tools (model), resources (application), prompts (user)
transport: stdio (local), streamable HTTP (network)
```

- `MCPServer`, `@server.tool()`, `ToolError`, `Client(server)` for tests.
- Stateless: IDs as arguments instead of a session.
- One system, many applications: MCP. One application: a function.

## Quick self-check

1. Your stdio server works in the test, but the application reports invalid messages. What do you look for?
2. The model should always know the company's address. Tool or resource?
3. You run three copies of your server, and a basket is sometimes empty. Why?

<details>
<summary>Answers</summary>

1. A `print` or a library that writes to the standard output.
2. Rather a resource, or directly in the system prompt. The model doesn't have to do anything for it.
3. The basket is in the memory of one copy. Save it in a database and use a `basket_id`.

</details>

## Resources

- [Model Context Protocol](https://modelcontextprotocol.io/): introduction and specification
- [MCP Python SDK](https://py.sdk.modelcontextprotocol.io/): documentation of version 2
- [What changed in the 2026-07-28 version](https://modelcontextprotocol.io/specification/2026-07-28/changelog): the official list

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of MCP, skills and production.

**Previous:** [7: Several agents](../topic_02_langgraph_and_multi_agent/07_multi_agent.md) · **Next:** [9: MCP servers with login and safety](09_mcp_security.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2009_agents_and_mcp/topic_03_mcp_and_production/08_mcp.md)*
