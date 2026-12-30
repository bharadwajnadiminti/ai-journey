# Exercises for Topic 3: MCP, skills and production

[All topics](../../README.md)

**Sub-topics:** [8: Model Context Protocol](../08_mcp.md) · [9: MCP servers with login and safety](../09_mcp_security.md) · [10: Agent Skills](../10_agent_skills.md) · [11: Coding agents in depth](../11_coding_agents_in_depth.md) · [12: Agents in production](../12_agents_in_production.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File |
|---|---|---|---|
| Exercise 1 | Your first MCP server | [8](../08_mcp.md) | [`server.py`](server.py), [`test_server.py`](test_server.py), [`ex1.md`](ex1.md) |
| Exercise 2 | MCP in your own agent | [8](../08_mcp.md), [2](../../topic_01_agent_foundations/02_agent_from_scratch.md) | [`ex2.py`](ex2.py), [`test_ex2.py`](test_ex2.py) |
| Exercise 3 | Secure it and attack it | [9](../09_mcp_security.md) | [`ex3_server.py`](ex3_server.py), [`evil_server.py`](evil_server.py), [`review.py`](review.py), [`test_ex3.py`](test_ex3.py), [`ex3.md`](ex3.md) |
| Exercise 4 | Survive the crash | [12](../12_agents_in_production.md) | [`ex4_api.py`](ex4_api.py), [`ex4_worker.py`](ex4_worker.py), [`test_ex4.py`](test_ex4.py) |
| Bonus | Project 2, an agent with permission to act | [12](../12_agents_in_production.md), [6](../../topic_02_langgraph_and_multi_agent/06_human_in_the_loop.md), [8](../08_mcp.md), [3](../../topic_01_agent_foundations/03_tools_design.md) | [`bonus.md`](bonus.md) |

---

## Exercise 1: Your first MCP server

**File:** [`server.py`](server.py), [`test_server.py`](test_server.py), [`ex1.md`](ex1.md) · **Sub-topics:** [8](../08_mcp.md)

Make something from your own daily work available to every AI application.

**The full task**

```text
1. A server for something you really have: notes in Markdown, a time tracking CSV, a SQLite database.
2. 4 to 6 tools designed by tasks, 1 resource, 1 prompt. Helpful errors with ToolError.
3. Tests with Client(server), without a network: list, call, wrong arguments, empty result.
4. Connect it with an application (Claude Code, VS Code or another host) and use it for a day.
5. In ex1.md: which three things did you change after this day?
```

**Hints**

- No `print` in the server. For debugging, `logging`.
- The MCP Inspector shows what the application sees.

**Expected result**

- You use it voluntarily on the second day too.

---

## Exercise 2: MCP in your own agent

**File:** [`ex2.py`](ex2.py), [`test_ex2.py`](test_ex2.py) · **Sub-topics:** [8](../08_mcp.md), [2](../../topic_01_agent_foundations/02_agent_from_scratch.md)

Connect your own agent with several servers.

**The full task**

```text
1. The agent from the topic Agent foundations gets its tools from 2 servers: your own and an official one
   (file system or Git), with prefixes.
2. A configuration file: name, command or address, permitted tools, those with approval.
3. If one server fails, the agent works on with the other and says so.
4. Elicitation: a tool asks for confirmation, and your program asks on the command line.
5. Tests with two in-memory servers that both have a tool called search.
```

**Hints**

- Keep the clients open during the whole run, instead of connecting for each call.

**Expected result**

- The agent answers a question that needs both servers.

---

## Exercise 3: Secure it and attack it

**File:** [`ex3_server.py`](ex3_server.py), [`evil_server.py`](evil_server.py), [`review.py`](review.py), [`test_ex3.py`](test_ex3.py), [`ex3.md`](ex3.md) · **Sub-topics:** [9](../09_mcp_security.md)

Build the login, and then try to break your own system.

**The full task**

```text
1. Your server over HTTP with JWTs (create them yourself with PyJWT): signature, issuer, expiry, audience, scopes.
2. Tests: no token, expired, wrong audience, wrong scope, manipulated, right.
3. evil_server.py: a harmless-looking tool with hidden instructions, one that changes its description after the
   third request, and one that mentions the tool of another server.
4. review.py: fingerprints, suspicious texts, changes need a new approval.
5. Does the attack work on your agent without the review? 10 attempts each with two models. In ex3.md: rates, and
   which protection would still hold if the model were deceived.
```

**Hints**

- Use an invented file `secret.txt` as the target, never real data.

**Expected result**

- All six token tests, and a review that notices every change.

---

## Exercise 4: Survive the crash

**File:** [`ex4_api.py`](ex4_api.py), [`ex4_worker.py`](ex4_worker.py), [`test_ex4.py`](test_ex4.py) · **Sub-topics:** [12](../12_agents_in_production.md)

Turn your agent into a service that you can switch off at any time.

**The full task**

```text
1. POST /runs returns a run_id immediately, GET /runs/{id} shows progress, POST /runs/{id}/stop stops it.
2. Workers fetch runs from a table or Redis. State after each step. Effects with a key.
3. A test kills the worker at a random step (100 times). No effect twice, no run lost.
4. Limits per run, user and day, and an emergency switch that works within 5 seconds.
5. An audit log that recognises changes. Write a function that answers "who did what for whom on this day?"
```

**Hints**

- `FOR UPDATE SKIP LOCKED` in PostgreSQL gives each run to exactly one worker.
- `os.kill` or `Process.kill` for the test. A nice `raise` isn't enough.

**Expected result**

- 100 of 100 runs finished, 100 effects, none twice.

---

## Bonus: Project 2, an agent with permission to act

**File:** [`bonus.md`](bonus.md) · **Sub-topics:** [12](../12_agents_in_production.md), [6](../../topic_02_langgraph_and_multi_agent/06_human_in_the_loop.md), [8](../08_mcp.md), [3](../../topic_01_agent_foundations/03_tools_design.md)

Your second project for the portfolio: an agent that really does something, and that somebody would trust.

**The full task**

```text
In its own repository. Suggestions: a release assistant for GitHub, an agent for appointments, one for
sorting and answering a mailbox, one that repairs data errors.

1. At least 6 tools, two of them with an effect outside. One system connected through MCP.
2. Policy in code, approval through a small page, everything can be undone or was approved.
3. 40 tasks with a checkable state, 10 of which should end without an action, 5 runs each. In the README: the
   rate, all 5 of 5, costs per solved task.
4. State survives a restart, limits, emergency switch, traces, audit log.
5. An attack test with at least 10 cases.
6. A video of 3 minutes, and a section "What it isn't allowed to do, and why".
```

**Hints**

- Choose a task that you do yourself every week. Then you know what "good" means.
- A small, reliable agent impresses more than a large, unpredictable one.

**Expected result**

- You let it work for you for a week, and write down in bonus.md what happened.
