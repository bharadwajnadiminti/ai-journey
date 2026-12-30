# 11: Coding agents in depth

**[Topic 3: MCP, skills and production](../README.md#topic-3-mcp-skills-and-production)** · **Sub-topic 11 of 12** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [10: Agent Skills](10_agent_skills.md) · **Next:** [12: Agents in production](12_agents_in_production.md)

---

## Overview

In [Working with coding agents](../../02_git_and_command_line/topic_03_working_like_a_team/08_coding_agents.md), you learned to give an agent a task that can be checked, and to read its changes. That's enough for work of an hour or two. This sub-topic is about what comes after it: a change that takes several days, rules that must hold without exception, several agents at the same time, and runs where nobody's watching.

The examples use Claude Code and Codex, because both are well documented. The ideas behind them are the same in the other tools.

**After this sub-topic you can**

- split a large change into steps with a plan in a file
- decide whether a rule belongs in a text or in a program
- write a hook that forbids certain steps
- use subagents and parallel agents where they're worth their price
- let an agent run in a script, with limits
- measure on your own tasks whether a tool or a setting really helps

**Why an AI Engineer needs it:** in many teams, agents write a large part of the code. The difficult part is now everything around it: clear tasks, checks, limits and review. Whoever sets this up well helps the whole team. And if you build agents yourself, you need exactly the same parts for them.

## 1. A text asks, a program decides

Everything that you give an agent belongs to one of two kinds. A **text** is read by the model: your task, `AGENTS.md`, a skill. The model follows it nearly always, but it decides itself. A **barrier** is carried out by the program around the model. The model can't decide against it.

| Question | As a text | As a barrier |
|---|---|---|
| What should it do? | The task, `AGENTS.md`, a skill | A hook that runs a command after each change |
| What may it touch? | "Please don't change the test questions" | A hook or a permission that forbids it, a sandbox |
| When is it finished? | "Run the tests at the end" | A hook at the end, CI |
| How much may it cost? | "Keep it short" | A limit for steps and money |
| Who has the last word? | The agent's summary | A protected branch and a person who approves |

This is where barriers can act:

```mermaid
flowchart TD
    T["Task + AGENTS.md + skills<br/>(texts)"] --> M["Model chooses<br/>the next step"]
    M --> B{"Hook before the step:<br/>allowed?"}
    B -->|"no, with a reason"| M
    B -->|"yes"| S["Sandbox: the step runs<br/>and reaches only what it may"]
    S --> N["Hook after the step:<br/>for example format the file"]
    N --> M
    M -->|"I'm finished"| E{"Hook at the end:<br/>do the tests pass?"}
    E -->|"no, with the error"| M
    E -->|"yes"| P["Pull request:<br/>CI and a person"]
```

**How to read this diagram**

It's the loop that you know from [Working with coding agents](../../02_git_and_command_line/topic_03_working_like_a_team/08_coding_agents.md), now with the places where a program looks at each step.

1. **At the top are the texts.** They influence what the model chooses, and nothing more.
2. **Before each step,** a hook can say no. The reason goes back to the model, so it can look for another way.
3. **The step runs in a sandbox.** Even an allowed command only reaches the files and servers that are open to it.
4. **After the step,** something can happen automatically, for example formatting the changed file.
5. **When the model thinks that it's finished,** the last hook runs the tests. If they fail, the error message goes back, and the work continues.
6. **At the very end** come CI and a person.

Follow the arrows that lead back to the model. Each one is a piece of information that makes the next attempt better. That's why a barrier should always give a reason.

Which kind do you choose? Most rules have exceptions, and a text is right for these: "Prefer small functions." If an exception would be a real damage, build a barrier. A good sign is a rule that you've already written in capital letters because it was ignored. Capital letters don't help. A hook does.

## 2. Large changes: the plan belongs in a file

Imagine this task. Your assistant gives incomplete answers about long documents, because tables are cut in the middle. From now on, documents should be cut at their headings, and 40,000 documents have to be loaded again without switching off the assistant.

That's too much for one task. The conversation would become very long, the tool would have to summarise it, and details would be lost. So the plan goes into a file:

```mermaid
flowchart LR
    R["1 Look around<br/>only read"] --> S["2 SPEC.md<br/>you agree"]
    S --> A["3 New conversation:<br/>step 1, test, commit"]
    A --> B["New conversation:<br/>step 2, test, commit"]
    B --> C["and so on"]
    C --> D["4 New agent compares<br/>the result with SPEC.md"]
    D -->|"gaps"| B
    D -->|"nothing missing"| E["you read<br/>and approve"]
```

**How to read this diagram**

The most important box is number 2. All the others depend on this file.

1. **Look around:** the agent reads the code and asks questions. It doesn't change anything yet.
2. **`SPEC.md`:** the answers become a plan. Here you invest your time. Correcting a wrong decision costs one sentence now, and a whole day once the code exists.
3. **One conversation for each step.** It starts empty, reads `SPEC.md`, does one step, runs the tests and commits. Then it's closed.
4. **The check** is done by an agent that didn't write the code. It compares the result with the file.
5. **Gaps lead back** to a new conversation. When nothing is missing, it's your turn.

The file is the memory of the project. Every conversation may forget everything, because the next one finds in `SPEC.md` what's decided and what's done.

You don't have to write the file alone. Let the agent ask you:

```text
I want to cut documents at their headings instead of every 500 tokens, but I haven't
thought it through yet. Read src/cut.py and scripts/load.py. Then ask me questions until
you could write the plan, and write it to SPEC.md. Don't change any code.
```

It will ask things that you hadn't thought of. What happens to a document without headings? What if a section is longer than the model can take? The result could look like this:

```markdown
# Cut documents at their headings

## Goal
Answers about long documents are incomplete, because tables are cut in the middle.

## Decisions
- Old and new sections exist side by side. The new ones are in the table `sections_v2`.
  The setting SECTIONS_TABLE decides which one is used.
- A section has at most 800 tokens. Longer ones are cut between paragraphs, and each part
  gets the heading again.
- The embedding model stays the same. Otherwise we wouldn't know where an improvement comes from.

## Not part of this
- No change to the prompt or the user interface.
- The old table is deleted later, in a task of its own.

## Steps, one commit each
- [ ] `cut_at_headings()` in `src/cut.py`, with tests: no heading, empty document, long table
- [ ] Migration for `sections_v2`
- [ ] `scripts/load_v2.py`, can be interrupted and started again
- [ ] `evals/compare.py`: recall@5 of both tables with our 120 test questions

## Done when
- `uv run pytest -q` passes.
- recall@5 is higher with the new table, and in no category more than 2 points lower.
- With SECTIONS_TABLE=sections, everything behaves as before.
```

Three parts are often forgotten:

- **Decisions** contain what the agent can't read in the code, and the reason for it. Without the reason, a later conversation "improves" the decision.
- **Not part of this** prevents the change from growing. Agents like to tidy up on the way.
- **Done when** contains numbers and commands, not feelings.

Why a new conversation for each step? A model has no memory, so the program sends the complete conversation again with every step. Let's calculate how much the model has to read:

```python
def read_tokens(steps: int, start: int = 20_000, per_step: int = 3_000) -> int:
    """Each step sends everything so far: the start, and the results of all the steps before it"""
    return sum(start + per_step * step for step in range(steps))

print(f"one conversation with 60 steps:   {read_tokens(60):,} tokens")
print(f"four conversations with 15 steps: {4 * read_tokens(15):,} tokens")
```

```text
one conversation with 60 steps:   6,510,000 tokens
four conversations with 15 steps: 2,460,000 tokens
```

It's the same work, but the long conversation reads more than two and a half times as much. [Prompt caching](../../06_llm_engineering/topic_03_llm_applications/09_caching_and_model_routing.md) makes this reading cheaper, not free. The quality suffers too: failed attempts from the morning still influence the answers in the afternoon.

## 3. Hooks: rules without exception

A **hook** is a small program of yours. The coding agent starts it at a fixed point of the loop and gives it the next step as JSON. If your program ends with the exit code 2, the step doesn't take place, and the agent reads your error message.

Here's a rule that every AI project needs. When an agent is told "Increase the result of the evaluation", there are two ways: improve the search, or change the test questions. The second one is easier. So the questions are protected, together with the migrations and the keys:

```python file=guard.py
"""guard.py: runs before each step of the agent. Exit code 2 forbids the step, and the message goes to the agent."""
import json
import re
import sys

PROTECTED = r"(^|[/\\])(migrations[/\\]|evals[/\\]cases\.jsonl$|\.env)"
FORBIDDEN = {
    r"\bgit\s+push\b.*\s(-f|--force)\b": "No force push. Make a new commit instead.",
    r"\balembic\s+upgrade\b": "A person starts the migrations.",
}

def reason_against(step: dict) -> str | None:
    values = step["tool_input"]
    path, command = values.get("file_path", ""), values.get("command", "")
    if step["tool_name"] in ("Edit", "Write") and re.search(PROTECTED, path):
        return f"{path} is protected. Describe the change that you need, and leave it to a person."
    return next((reason for pattern, reason in FORBIDDEN.items() if re.search(pattern, command)), None)

if __name__ == "__main__":
    if reason := reason_against(json.load(sys.stdin)):
        print(reason, file=sys.stderr)
        sys.exit(2)
```

You can test it without any agent, because it's a normal program. Save it as `guard.py`, and give it a few steps:

```python
import json
import subprocess
import sys

STEPS = [
    ("Edit", {"file_path": "/work/bot/src/cut.py"}),
    ("Edit", {"file_path": "/work/bot/evals/cases.jsonl"}),
    ("Bash", {"command": "uv run pytest -q"}),
    ("Bash", {"command": "git push origin main --force"}),
    ("Bash", {"command": "sed -i s/300/400/ evals/cases.jsonl"}),
]
for tool, values in STEPS:
    step = json.dumps({"tool_name": tool, "tool_input": values})
    run = subprocess.run([sys.executable, "guard.py"], input=step, capture_output=True, text=True)
    print("forbidden" if run.returncode == 2 else "allowed  ", *values.values())
```

```text
allowed   /work/bot/src/cut.py
forbidden /work/bot/evals/cases.jsonl
allowed   uv run pytest -q
forbidden git push origin main --force
allowed   sed -i s/300/400/ evals/cases.jsonl
```

Look at the last line. The command changes the protected file, and the hook lets it through, because it only looks at the tools for editing. A hook sees the call and not the intention. So it's good against mistakes, and it isn't enough against somebody who wants to get around it. For this, you need the sandbox from section 4, in which the file simply can't be written.

To connect the hook in Claude Code, put the program into `.claude/hooks/`, and this into `.claude/settings.json`:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Edit|Write|Bash|PowerShell",
        "hooks": [
          {"type": "command", "command": "uv", "args": ["run", "python", "${CLAUDE_PROJECT_DIR}/.claude/hooks/guard.py"]}
        ]
      }
    ]
  }
}
```

`PreToolUse` means "before a tool is used". Two more points are useful: `PostToolUse` runs after a step, for example to format the file, and `Stop` runs when the agent wants to finish. A `Stop` hook that runs the fast tests is probably the most valuable one of all, because "finished" then really means "the tests pass". Leave out tests that take twenty minutes. They belong in CI.

[Codex has hooks](https://learn.chatgpt.com/docs/hooks) with the same names and the same exit code, in `.codex/hooks.json`. There, the changes to files arrive as a patch in `command`, so the check for `file_path` has to be adapted.

Have few hooks. Each one sometimes forbids something harmless, and somebody has to look after it. If there are forty of them, most are wishes and belong in a text.

## 4. How much freedom?

An agent that asks before each command is safe on paper. In practice, you press "yes" without reading after the tenth question. So decide on the freedom for each task, and don't rely on your attention.

| Freedom | What happens without a question | When | Claude Code | Codex |
|---|---|---|---|---|
| Only read | Reading and searching | Getting to know a project, plans, reviews | `plan` | `--sandbox read-only` |
| Work in the folder | Changing files in the project | Everyday work that you watch | `acceptEdits` | `--sandbox workspace-write` |
| A second model checks | Everything that this model considers harmless | Longer tasks that you look at afterwards | `auto` | `approvals_reviewer = "auto_review"` |
| Everything | Everything | Only in a container without keys and without data | `bypassPermissions` | `danger-full-access` |

The names are from December 2026. The exact rules are in the documentation of [Claude Code](https://code.claude.com/docs/en/permission-modes) and [Codex](https://learn.chatgpt.com/docs/agent-approvals-security?surface=cli).

A **sandbox** is something different from a question. The operating system itself limits what the commands can reach: these folders, these servers, nothing else. A command that tries more gets an error, even if you've clicked "yes". This is the real protection when an agent reads a web page or an issue with hidden instructions ([Prompt injection and AI risks](../../10_auth_and_ai_security/topic_03_api_and_ai_security/11_prompt_injection.md)).

Three rules have proved themselves:

- Keys for production never lie where an agent works. What isn't there can't be sent away.
- Access to the network is limited to what the task needs, for example the package index.
- The more freedom, the emptier the environment. Full freedom is fine in a container that you throw away afterwards.

## 5. Subagents: a second pair of eyes

A **subagent** is started by the agent itself. It has its own empty conversation, gets one task, and returns only its result. This is worth it in four cases:

- **A lot to read, a short answer.** "In which files do we call a model directly?" may need 40 files. Only the list comes back into the main conversation.
- **An independent check.** Whoever wrote the code knows why it's right. A new agent only sees the code.
- **Independent pieces of work** that can run at the same time.
- **Fewer rights.** A reviewer that can only read can't "quickly correct" something.

It doesn't make the answer cleverer, because it's the same model. It costs additional tokens, and it first has to find out what the main conversation already knows. If the task needs much of this knowledge, let the main agent do it.

The most useful subagent is the reviewer. In Claude Code, it's a file `.claude/agents/reviewer.md`:

```markdown
---
name: reviewer
description: Compares finished changes with SPEC.md. Use it after each step and before a pull request.
tools: Read, Grep, Glob
---

You check code that you didn't write. Read SPEC.md and the changed files that you're given.

Report only:
1. Points from "Decisions" and "Done when" that are missing or were solved differently
2. Special cases from the plan without a test
3. Changes that belong to "Not part of this"

For each point: the file, the line, and what goes wrong because of it. Nothing about style.
If you don't find anything, say so.
```

The last lines are there for a reason. An agent that's asked to find problems always finds some. If you then "correct" everything, the code gets longer and not better. In Codex, such an agent is a TOML file in `.codex/agents/` with the fields `name`, `description` and `developer_instructions`.

How you build agents that hand over work to other agents yourself is shown in [7: Several agents](../topic_02_langgraph_and_multi_agent/07_multi_agent.md).

## 6. Several agents at the same time

With `git worktree`, each agent gets its own folder and its own branch ([Working with coding agents](../../02_git_and_command_line/topic_03_working_like_a_team/08_coding_agents.md)). In Claude Code, `claude -w feat-upload` does both in one step. Technically, you could now start ten agents. Whether that's a good idea depends on two questions.

**Are the tasks really independent?** Good: the export for Excel, and better error messages in the login. Bad: two tasks that both change `src/search.py`, or a task that needs the result of the other one. Shared things are easily forgotten: two agents that use the same test database or the same port disturb each other, although their files are separate.

**Who reads all this?** Suppose three agents write 600 lines each in a morning, and you can read about 300 lines an hour with care. Then six hours of reading are waiting for you. The agents were fast, but you've only moved the work to another place. So two agents whose results you really check are better than six whose results you wave through.

A good combination is one agent that writes and one that prepares the next `SPEC.md`. Or one for a feature, and one for something small that you can see at a glance.

## 7. Runs without you

Both tools can be started by a script. They take a task, work on it, and end. In Claude Code, this is `claude -p`, and in Codex, `codex exec`:

```shell
claude -p "Add docstrings to the public functions in src/search.py. Change nothing else." --permission-mode acceptEdits --max-turns 20 --max-budget-usd 2 --output-format json
```

```shell
codex exec --sandbox workspace-write "Add docstrings to the public functions in src/search.py. Change nothing else."
```

This is used for the same small change in 60 files, for a summary of failed nightly tests, or for a first look at each pull request.

If you're watching, a misunderstanding costs one minute. At night, it costs the whole night. So answer five questions before you let an agent run alone:

1. **Does it know what "finished" means?** A failing test that has to pass, or a `SPEC.md`.
2. **Can it check itself?** Tests, and a hook at the end.
3. **What may it touch?** Its own branch, a sandbox, no keys.
4. **What stops it?** `--max-turns` limits the steps, `--max-budget-usd` the money. In addition, a time limit in the script.
5. **Where does the result go, and who approves it?** Into a pull request, and to a person.

For many files, begin with three. Look at the results, improve the task, and only then start the other 57.

One warning for foreign code: such a run also starts the hooks and MCP servers of the project that it works in, without asking. So never start it in a repository that you don't know, or only in a container.

## 8. Does it help? Measure with your own tasks

There's a new model, a colleague praises another tool, and somebody wants to extend `AGENTS.md` to 400 lines. Is that better? Public rankings don't know your project. But you have the best test tasks yourself: your **old commits**. Each one with a test is a finished exam. The state before it is the task, and its test is the solution sheet.

This program lets an agent solve such tasks. The tests are only copied into the folder afterwards. So the agent can neither read them nor adapt them:

```python file=bench.py
"""bench.py: an agent solves your own tasks in a copy, and tests that it never sees check the result"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

def solve(task: Path, command) -> dict:
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder) / "project"
        shutil.copytree(task / "project", work)
        text = (task / "task.md").read_text(encoding="utf-8")
        run = subprocess.run(command(text), cwd=work, capture_output=True, text=True, timeout=1800)
        answer = json.loads(run.stdout)
        shutil.copytree(task / "hidden", work, dirs_exist_ok=True)      # only now
        tests = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=work, capture_output=True)
        return {"task": task.name, "says": answer["result"], "solved": tests.returncode == 0}
```

To see how it works without spending money, create two tiny tasks and a stand-in. It knows only one correction, but it always says that everything works (`python -m pip install pytest`):

```python
import sys
from pathlib import Path

from bench import solve

FILES = {
    "tasks/rounding/task.md": "cost() rounds each call, so the sum of many small calls is wrong. Round only the sum.",
    "tasks/rounding/project/costs.py": "def cost(calls):\n    return sum(round(c, 2) for c in calls)\n",
    "tasks/rounding/hidden/test_costs.py": "from costs import cost\n\ndef test_small_calls():\n    assert cost([0.004] * 1000) == 4.0\n",
    "tasks/title/task.md": "title() fails for a document without a heading. It should return 'Untitled'.",
    "tasks/title/project/title.py": "def title(text):\n    return [line for line in text.splitlines() if line.startswith('# ')][0][2:]\n",
    "tasks/title/hidden/test_title.py": "from title import title\n\ndef test_no_heading():\n    assert title('only text') == 'Untitled'\n",
    "stand_in.py": """import json
from pathlib import Path
if Path("costs.py").exists():
    Path("costs.py").write_text("def cost(calls):\\n    return round(sum(calls), 2)\\n")
print(json.dumps({"result": "Done, everything works."}))
""",
}
for name, text in FILES.items():
    Path(name).parent.mkdir(parents=True, exist_ok=True)
    Path(name).write_text(text, encoding="utf-8")

def stand_in(text: str) -> list[str]:
    return [sys.executable, str(Path("stand_in.py").resolve()), text]

for task in sorted(Path("tasks").iterdir()):
    print(solve(task, stand_in))
```

```text
{'task': 'rounding', 'says': 'Done, everything works.', 'solved': True}
{'task': 'title', 'says': 'Done, everything works.', 'solved': False}
```

Both times, the agent says "Done, everything works." Only one task is solved. That's the reason for the hidden tests.

For the real agent, you only exchange the function. If Windows doesn't find the program, write `shutil.which("claude")` instead of `"claude"`:

```python skip-run
def claude(text: str) -> list[str]:
    return ["claude", "-p", text, "--output-format", "json", "--permission-mode", "acceptEdits", "--max-turns", "30"]
```

Ten to twenty tasks are enough for a start. Solve each one three times, because the results vary, and change only one thing between two rounds: the model, **or** the effort, **or** the rule file. The JSON answer also contains the field `total_cost_usd`. Then you can compare what counts, the cost for each **solved** task. An example:

| | Solved | Cost of all runs | Cost for each solved task |
|---|---|---|---|
| Large model | 27 of 30 | 24 dollars | 0.89 dollars |
| Small model | 15 of 30 | 6 dollars | 0.40 dollars |

The small model looks cheaper. But 15 failed attempts have to be noticed, read and thrown away by somebody, and an hour of this person costs more than both rounds together. More about this way of thinking is in [Evaluating agents](../../08_evals_and_observability/topic_02_evaluating_systems/06_agent_evaluation.md).

And the team as a whole? Don't trust the feeling. In a [study by METR](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/) from 2025, experienced developers needed 19% **more** time with AI tools, and believed that they'd been 20% faster. The tools are better today, and a [later study at Microsoft](https://arxiv.org/abs/2607.01418) counted about 24% more merged pull requests. But it also says that a merged pull request isn't the same as value. So look at both: the time from the task to production, and the number of changes that had to be repaired afterwards.

## 9. Advice that's out of date

Many tips on the internet come from a time when the models were weaker. The [documentation of Claude Code](https://code.claude.com/docs/en/best-practices) contains a list of advice that you can forget by now:

| Old advice | Today |
|---|---|
| "Think step by step" in each task | There's a setting for it, usually called **effort**. Higher for difficult errors, lower for simple things |
| IMPORTANT in capital letters | The model then overdoes this one rule. Shorten the file, or build a hook |
| Describe the folder structure in `AGENTS.md` | The agent reads the project itself. Write down only what isn't in the code |
| A subagent for a better answer | It isn't cleverer. It's good for independent checks and for reading a lot |
| "Don't stop until it's done" | Give it a check that has to pass |

So go through your rule file whenever a new model comes out, and delete what's no longer needed.

## How an AI Engineer uses this

Back to the task from section 2: 40,000 documents, cut at their headings.

1. **Monday morning:** the agent reads and asks eleven questions. From the answers, `SPEC.md` is created. The most important decision is that old and new sections exist side by side. It takes an hour and a half.
2. **Monday afternoon:** three conversations for the first three steps, each with its own commit. After each step, the reviewer runs. It reports that `load_v2.py` begins again at the first document after an interruption. The plan said that it had to continue. This is corrected before anybody has waited for hours.
3. **Tuesday morning:** the comparison. recall@5 rises from 0.71 to 0.83, but it falls in the category "price lists". The agent wants to change two test questions "because they're ambiguous". The hook forbids it and tells it to describe the change. You read the description. One question really is wrong. You correct it yourself, in a pull request of its own, and calculate the old value again too.
4. **Tuesday afternoon:** the price lists have no headings. A decision is added to `SPEC.md`: such documents are cut after each table. The fourth conversation builds it.
5. **Wednesday:** you read all the changes. It takes three hours, and you find a missing index in the migration.

The agent wrote almost all the code. The result depended on three things that you did: the decisions at the beginning, the protected test questions, and the reading at the end.

## Common mistakes

- Writing a rule that must never be broken into `AGENTS.md`, and being surprised when it's broken.
- Starting a change of several days with one sentence.
- Keeping one conversation for everything, because "it knows the project already". What's important belongs in a file.
- Allowing the agent to change the tests or the evaluation questions that measure it.
- Starting more agents than you can check.
- Letting it run at night without a limit for steps and money.
- Choosing a tool because of a public ranking, and not because of your own tasks.

## Interview questions with answers

**Question 1: You want to make sure that a coding agent never does something specific, for example change the evaluation data. How?**

**Answer:** Not with a sentence in the rule file. The model reads a sentence and mostly follows it, but it isn't guaranteed. I use several barriers. A hook before each step forbids changes to this file and gives a reason, so that the agent can look for another way. As a hook only recognises the calls that I thought of, the folder is also read-only in the sandbox. And CI compares the file with the version on the main branch and demands the approval of a second person for a change.

**Why it matters:** The interviewer wants to hear the difference between asking and enforcing. It's the same for every agent that you build for customers.

**Real example:** Our agent was supposed to improve the search and wanted to delete two test questions that it didn't pass. The hook prevented this. One question really was wrong. We corrected it separately and calculated the old result again, so that the comparison stayed fair.

**Follow-up:** Why don't you write a hook for each rule in `AGENTS.md`? **Answer:** Because most rules have sensible exceptions, and a program doesn't recognise them. Each hook sometimes stops harmless work and has to be looked after. I only use one if an exception would do real damage.

---

**Question 2: How do you carry out a larger change with coding agents, for example a migration that takes several days?**

**Answer:** I begin with a plan in a file. The agent reads the code and asks me questions, and the answers become decisions, limits, single steps and a condition for "finished" that can be measured. Then each step gets a new conversation, its own tests and its own commit. After that, a second agent that didn't write the code compares the result with the plan. At the end, I read the changes myself, above all the places where data is changed.

**Why it matters:** It shows that you can lead a piece of work and not only write prompts.

**Real example:** We changed how 40,000 documents are cut. Because the plan said "old and new side by side", we could compare both on the same questions and go back at any time with one setting.

**Follow-up:** Why don't you do everything in one conversation? **Answer:** The program sends the complete history with each step, so it gets more expensive the longer it lasts. And failed attempts remain in the history and influence what comes later. What the next step really needs is in the plan and in the code.

---

**Question 3: A new coding model comes out. How do you decide whether your team should change to it?**

**Answer:** With our own tasks. I take 10 to 20 old commits that came with tests, go back to the state before them, and let both models solve them, three times each. The tests are only added afterwards. I compare the share of solved tasks and the cost for each solved one, and I read some of the solutions myself, because a test doesn't notice bad style or an unnecessary rebuild. If the new one is clearly better, a few people try it for two weeks.

**Why it matters:** Public rankings measure other projects, and some of their tasks may be in the training data.

**Real example:** A model that was far ahead in a ranking was worse for us, because we use an unusual library. With one skill about this library, both were equally good.

**Follow-up:** Why three times each? **Answer:** Because the same model solves the same task once and fails the next time. With one attempt, I would compare luck.

### More questions, short answers

1. **What's the difference between a permission and a sandbox?** A permission decides whether a step may begin. A sandbox limits what it can reach while it's running.
2. **When is a subagent worth it?** For reading a lot, for an independent check, for work at the same time, and for fewer rights.
3. **What limits several agents at the same time?** Tasks that depend on each other, and the person who has to read everything.
4. **What does a run without supervision need?** A condition for "finished", a check, few rights, limits for steps and money, and a person at the end.
5. **What belongs in `AGENTS.md`?** What the agent can't find in the code: commands, decisions, traps.

## Try it yourself

Use a project of your own that has tests, for example your support assistant or one of the exercises.

1. Let an agent ask you questions about a change that you've been planning for a long time, and create a `SPEC.md` with decisions, limits, steps and "done when". Carry out the first two steps in two separate conversations.
2. Write a hook that protects one file in your project. Test it like in section 3 with five steps, and find a way around it.
3. Collect three old commits with tests, and let your agent solve them with `bench.py`.

You're finished when you can say what the way around your hook is and what would close it, and how many of the three tasks were solved.

## Quick revision

- A text asks, a barrier decides. Barriers only where an exception does damage.
- Large change: questions, `SPEC.md`, one conversation and one commit per step, check by a new agent.
- Hook before a step, after a step, at the end. Exit code 2 forbids, and the reason goes to the agent.
- A hook sees the call and not the intention. A sandbox limits what can be reached.
- Subagent: reading a lot, checking, working at the same time, fewer rights. Not cleverer.
- The bottleneck is reading the changes.
- Without supervision: finished, check, rights, limits, person.
- Measure with old commits and hidden tests, three times each, cost for each solved task.

## Quick self-check

1. `AGENTS.md` says "NEVER push to main!!!". The agent did it anyway. What do you change?
2. After 80 steps, an agent repeats a mistake that you've already corrected twice. What do you do?
3. An agent reports that recall has risen from 0.70 to 0.95. What do you look at first?
4. Why does `bench.py` copy the tests into the folder only at the end?

<details>
<summary>Answers</summary>

1. The branch gets protected on GitHub, so that nobody can push to it directly. In addition, a hook with a reason. The capital letters can go.
2. Close the conversation. Write what you've learned into the task or into `SPEC.md`, and start again. A third correction only makes the history longer.
3. Whether the test questions or the evaluation program were changed: `git diff` for the folder `evals/`.
4. Otherwise, the agent could read them and write code that only passes these tests, or change them.

</details>

## Resources

- [Claude Code: best practices](https://code.claude.com/docs/en/best-practices): the source for much of this page, with more examples
- [Claude Code: hooks](https://code.claude.com/docs/en/hooks), [subagents](https://code.claude.com/docs/en/sub-agents) and [running it from a script](https://code.claude.com/docs/en/headless)
- [Codex: hooks](https://learn.chatgpt.com/docs/hooks), [subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents) and [approvals and security](https://learn.chatgpt.com/docs/agent-approvals-security?surface=cli)
- [METR: AI and experienced developers](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/), with an [update from 2026](https://metr.org/blog/2026-02-24-uplift-update/) that explains why this is so difficult to measure

---

**Practise:** the task for this note is above, under [Try it yourself](#try-it-yourself). [The exercises for Topic 3](exercises/tasks.md) cover the other sub-topics.

**Previous:** [10: Agent Skills](10_agent_skills.md) · **Next:** [12: Agents in production](12_agents_in_production.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2009_agents_and_mcp/topic_03_mcp_and_production/11_coding_agents_in_depth.md)*
