# Agents and MCP

**Subject 9 of 17** · [All subjects](../README.md)

Easier to build safely once quality can be measured.

## Topics

| Topic | Sub-topics | Exercises |
|---|---|---|
| [1. Agent foundations](#topic-1-agent-foundations) | 1 to 4 | [5 exercises](topic_01_agent_foundations/exercises/tasks.md) |
| [2. LangGraph and several agents](#topic-2-langgraph-and-several-agents) | 5 to 7 | [5 exercises](topic_02_langgraph_and_multi_agent/exercises/tasks.md) |
| [3. MCP, skills and production](#topic-3-mcp-skills-and-production) | 8 to 12 | [5 exercises](topic_03_mcp_and_production/exercises/tasks.md) |

## Topic 1: Agent foundations

| Sub-topic | What's inside | First round |
|---|---|---|
| [1. Agents and workflows](topic_01_agent_foundations/01_what_agents_are.md) | The agent loop, workflow patterns, when an agent is the wrong choice | core |
| [2. An agent without a framework](topic_01_agent_foundations/02_agent_from_scratch.md) | The loop in Python, step limits, errors, a trace | core |
| [3. Designing good tools](topic_01_agent_foundations/03_tools_design.md) | Names, descriptions, results, errors, least privilege | core |
| [4. Memory and planning](topic_01_agent_foundations/04_memory_and_planning.md) | Short-term and long-term memory, notes, plans, summarising | later |

**Exercises:** [tasks for Agent foundations](topic_01_agent_foundations/exercises/tasks.md)

## Topic 2: LangGraph and several agents

| Sub-topic | What's inside | First round |
|---|---|---|
| [5. LangGraph basics](topic_02_langgraph_and_multi_agent/05_langgraph_basics.md) | State, nodes, edges, conditions, checkpoints | core |
| [6. Human approval and guardrails](topic_02_langgraph_and_multi_agent/06_human_in_the_loop.md) | Interrupts, approval for risky actions, checks before and after | core |
| [7. Several agents](topic_02_langgraph_and_multi_agent/07_multi_agent.md) | Orchestrator and workers, handoffs, A2A, when one agent is enough | later |

**Exercises:** [tasks for LangGraph and several agents](topic_02_langgraph_and_multi_agent/exercises/tasks.md)

## Topic 3: MCP, skills and production

| Sub-topic | What's inside | First round |
|---|---|---|
| [8. Model Context Protocol](topic_03_mcp_and_production/08_mcp.md) | Server, client, tools, resources, prompts, building a server in Python | core |
| [9. MCP servers with login and safety](topic_03_mcp_and_production/09_mcp_security.md) | Transports, authorisation, untrusted servers, tool poisoning | later |
| [10. Agent Skills](topic_03_mcp_and_production/10_agent_skills.md) | Folders with instructions that an agent opens when it needs them, support in your own agent, testing, safety | later |
| [11. Coding agents in depth](topic_03_mcp_and_production/11_coding_agents_in_depth.md) | Plans in a file, hooks, sandbox, subagents, several agents, runs without you, measuring with your own tasks | later |
| [12. Agents in production](topic_03_mcp_and_production/12_agents_in_production.md) | Long runs, state, limits, audit log, cost, a checklist | later |

**Exercises:** [tasks for MCP, skills and production](topic_03_mcp_and_production/exercises/tasks.md)
