# 1: Agents and workflows

**[Topic 1: Agent foundations](../README.md#topic-1-agent-foundations)** · **Sub-topic 1 of 10** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [A/B tests and user feedback (Evals and observability)](../../08_evals_and_observability/topic_03_evals_in_production/09_ab_tests_and_feedback.md) · **Next:** [2: An agent without a framework](02_agent_from_scratch.md)

---

## Overview

The word "agent" is used for nearly everything today. In this sub-topic, you get a clear distinction: in a **workflow**, your code decides which step comes next. In an **agent**, the model decides. Between these two, there are many levels, and most successful AI applications in companies are further to the left than the advertising suggests.

**After this sub-topic you can**

- explain in one sentence what an agent is
- recognise and build five patterns for workflows
- decide between a single call, a workflow and an agent
- estimate what an agent costs and how reliable it is
- say no to an agent, with good reasons

**Why an AI Engineer needs it:** "Build us an agent" is the most frequent request at the moment. Often, a workflow with three steps would be faster, cheaper and more reliable. Whoever recognises this saves the company months.

## 1. The difference

```mermaid
flowchart LR
    subgraph W["Workflow: the code decides"]
        A1["Step 1"] --> A2["Step 2"] --> A3["Step 3"]
    end
    subgraph G["Agent: the model decides"]
        B1["Goal"] --> B2["Model"]
        B2 -->|"calls a tool"| B3["Tool"]
        B3 -->|"result"| B2
        B2 -->|"finished"| B4["Answer"]
    end
```

**How to read this diagram**

Both boxes solve tasks with a model. The difference is who decides what comes next.

1. **Workflow:** step 1, step 2, step 3. You've written the order in the code. It's the same every time.
2. **Agent:** there's a goal and a loop. The model looks at the situation, calls a tool, sees the result and decides again. How many rounds there are is only clear at the end.

A simple definition that's enough for daily work: **an agent is a model that uses tools in a loop until a goal is reached.** You already know the loop from [Tool calling](../../06_llm_engineering/topic_02_prompts_and_context/07_tool_calling.md).

The workflow is predictable, cheap and easy to test. The agent can deal with situations that nobody has foreseen. In practice, you often mix them: a fixed sequence in which one single step is an agent.

- **Model:** decides on the next step.
- **Tools:** search, calculate, write, send.
- **Loop:** the result of a tool goes back to the model.
- **Goal and end:** when is it finished, and when does it stop even if it isn't?

An example of the same task in both ways. The task: answer a complaint.

- Workflow: 1. Recognise the kind of complaint. 2. Look up the order. 3. Write an answer from a template. 4. Check. Always in this order.
- Agent: gets the complaint and the tools `find_order`, `read_policy`, `refund`, `write_mail`. For one complaint, it needs two steps, and for another, nine.

## 2. Levels

| Level | Who decides on the way | Example |
|---|---|---|
| 0. Single call | Nobody, there's only one step | Summarise a text |
| 1. Fixed chain | Code | Extract, check, save |
| 2. Router | The model chooses a branch, the code does the rest | Technical question or invoice? |
| 3. Loop with a few tools | Model, within narrow limits | Support assistant with four tools |
| 4. Open agent | Model, for a long time and with many tools | Coding agent, research |

Rule: **take the lowest level that solves the task.** Every level upwards costs time, money and predictability.

## 3. Five patterns for workflows

These patterns became known through an article by Anthropic, and you'll meet them everywhere. Each is just a few lines of Python. `llm` is a function here: a text in, a text out.

**Prompt chaining.** Divide the task into steps, with a check in between:

```python
def write_article(topic: str, llm) -> str:
    outline = llm(f"Outline with 3 to 5 points for: {topic}")
    points = [line for line in outline.splitlines() if line.strip()]
    if not 3 <= len(points) <= 5:                           # a check in code between two steps
        raise ValueError(f"unusable outline with {len(points)} points")
    return llm(f"Write the article from this outline:\n{outline}")

def fake(prompt: str) -> str:
    return "1. What\n2. Why\n3. How" if prompt.startswith("Outline") else f"Article from {prompt.count('.')} points"

print(write_article("Vector databases", fake))              # Article from 3 points
```

**Routing.** Recognise the kind of task first, then use the right prompt, model or program:

```python
def route(message: str, classify, handlers: dict) -> str:
    kind = classify(message)
    return handlers.get(kind, handlers["other"])(message)

handlers = {"invoice": lambda m: "database, no model needed", "technical": lambda m: "RAG with the large model", "other": lambda m: "small model"}
print(route("My invoice is wrong", lambda m: "invoice" if "invoice" in m else "other", handlers))     # database, no model needed
```

**Parallelisation.** Two kinds. Divide it up (each chapter of a document at the same time), or ask several times and vote:

```python
import asyncio
from collections import Counter

async def vote(question: str, llm, times: int = 3) -> tuple[str, float]:
    answers = await asyncio.gather(*(llm(question) for _ in range(times)))
    answer, n = Counter(answers).most_common(1)[0]
    return answer, n / times

replies = iter(["harmless", "dangerous", "dangerous"])
async def varying(_): return next(replies)
print(asyncio.run(vote("Is this code dangerous?", varying)))          # ('dangerous', 0.6666666666666666)
```

**Orchestrator and workers.** A model divides the task into parts itself, others work on them, and at the end everything is put together. In contrast to parallelisation, the parts aren't known beforehand ([7: Several agents](../topic_02_langgraph_and_multi_agent/07_multi_agent.md)).

**Evaluator and optimiser.** One writes, another judges, and it's improved until it fits:

```python
def improve(task: str, write, judge, rounds: int = 3) -> tuple[str, int]:
    text, feedback = "", ""
    for n in range(1, rounds + 1):
        text = write(task, text, feedback)
        ok, feedback = judge(task, text)
        if ok:
            return text, n
    return text, rounds

drafts = iter(["very long text " * 5, "short text"])
print(improve("Summarise", lambda t, old, f: next(drafts), lambda t, text: (len(text) < 20, "too long")))     # ('short text', 2)
```

This pays off if there are clear criteria, and if the feedback really makes the text better. Without a clear criterion, it runs in circles.

Most real systems combine these: a router, behind it two chains and one agent.

```text
1. chain                  A -> B -> C
2. routing                question -> router -> A, or B, or C
3. in parallel            question -> A + B + C at the same time -> put together
4. orchestrator           a model divides the task -> workers -> a model puts it together
5. writer and checker     write -> check -> not good enough: back to write
```

**How to read this diagram**

Here are five ways of arranging several model calls, without an agent being needed. In each of them, your code determines the sequence.

1. **Chain:** one step after the other. Example: extract the facts, then check, then write.
2. **Routing:** first decide what kind of request it is, then take the matching way.
3. **In parallel:** three calls at once, for example check a text for three different things. This saves time.
4. **Orchestrator:** a model divides the task itself. You need this if it isn't clear beforehand which parts there are.
5. **Writer and checker:** one writes, and another one judges. If it isn't good enough, it goes back.

Most of the "agents" that companies talk about are one of these patterns or a combination. Look through the list first before you build a real agent.

## 4. What an agent costs

Every round sends the whole history again. So the costs grow faster than the number of steps:

```python
def agent_tokens(steps: int, start: int = 3000, per_step: int = 1500, output: int = 200) -> tuple[int, int]:
    total_in = sum(start + n * (per_step + output) for n in range(steps))
    return total_in, steps * output

for steps in (1, 5, 10, 20):
    tokens_in, tokens_out = agent_tokens(steps)
    cost = tokens_in * 4 / 1e6 + tokens_out * 20 / 1e6
    print(f"{steps:2} steps: {tokens_in:7,} tokens in, {cost:.2f} $, about {steps * 4} s")
```

```text
 1 steps:   3,000 tokens in, 0.02 $, about 4 s
 5 steps:  32,000 tokens in, 0.15 $, about 20 s
10 steps: 106,500 tokens in, 0.47 $, about 40 s
20 steps: 383,000 tokens in, 1.61 $, about 80 s
```

Twenty steps cost about a hundred times as much as one. Prompt caching reduces this considerably, because the history always begins in the same way ([Caching and model routing](../../06_llm_engineering/topic_03_llm_applications/09_caching_and_model_routing.md)). But the order of magnitude is clear.

And the reliability: if each of 10 steps is right with 95 percent, and no mistake is corrected, the whole works in `0.95 ** 10`, so 60 percent of the cases. Good agents are better than this calculation, because they notice mistakes and try again. This only works if the tools give clear error messages ([3: Designing good tools](03_tools_design.md)).

## 5. When is an agent right?

Ask four questions:

1. **Is the way unknown beforehand?** If you can draw the steps on a piece of paper, write them as code.
2. **Is it worth it?** A task that saves a person 30 minutes may cost a dollar. One that saves 10 seconds may not.
3. **Can the result be checked?** With code, there are tests. With a flight search, there's a price. Without a check, nobody notices when it goes wrong.
4. **What does a mistake cost, and can it be undone?** Suggesting is harmless. Transferring money isn't.

| Good for agents | Better as a workflow |
|---|---|
| Finding and repairing a bug in a repository | Reading data out of invoices |
| Research over many sources | Daily report from the same numbers |
| Support with very different concerns | Sorting emails |
| Migration of 200 similar files, each a bit different | Translating texts |

```mermaid
flowchart TB
    A{"Can you draw the steps<br/>beforehand?"} -->|"yes"| W["a workflow in code"]
    A -->|"no"| B{"is it worth<br/>the costs?"}
    B -->|"no"| W
    B -->|"yes"| C{"are mistakes noticed<br/>and can be undone?"}
    C -->|"no"| H["an agent that only suggests,<br/>a person decides"]
    C -->|"yes"| G["an agent, with limits"]
```

**How to read this diagram**

Before you build an agent, go through these questions from top to bottom.

1. **Can you draw the steps beforehand?** If yes, build a workflow. It's cheaper, faster and easier to test.
2. **If not: is it worth the costs?** An agent often needs 10 to 30 model calls for one task. For a task worth a few cents, that doesn't pay off.
3. **If yes: are mistakes noticed, and can they be undone?** In programming, there are tests and Git, so both are the case.
4. **If not,** the agent only suggests, and a person decides.
5. **If yes,** let it work, but with limits for steps, time and money.

Only one of the four ways leads to a free agent. That isn't a weakness of the picture but experience: most tasks don't need one.

## 6. The limits every agent needs

Before the first agent runs, these four are in place:

```python
from dataclasses import dataclass, field
import time

@dataclass
class Budget:
    max_steps: int = 15
    max_dollars: float = 0.50
    max_seconds: float = 120
    steps: int = 0
    dollars: float = 0.0
    started: float = field(default_factory=time.monotonic)

    def spend(self, dollars: float) -> None:
        self.steps += 1
        self.dollars += dollars

    def exhausted(self) -> str | None:
        if self.steps >= self.max_steps: return "too many steps"
        if self.dollars >= self.max_dollars: return "too expensive"
        if time.monotonic() - self.started >= self.max_seconds: return "too slow"
        return None

budget = Budget()
while not (reason := budget.exhausted()):
    budget.spend(0.06)
print(reason, "after", budget.steps, "steps")               # too expensive after 9 steps
```

- **An end:** steps, money, time.
- **As few rights as possible:** a tool for reading if it only has to read.
- **A person before risky steps** ([6: Human approval and guardrails](../topic_02_langgraph_and_multi_agent/06_human_in_the_loop.md)).
- **A record** of every step ([Tracing and monitoring](../../08_evals_and_observability/topic_03_evals_in_production/08_tracing_and_monitoring.md)).

## How an AI Engineer uses this

An insurance company wants "an agent for claims". You sit next to a clerk for a day and count. Of 100 cases:

- 60 go in the same way every time: read the form, check the contract, calculate, write a letter.
- 25 are missing a document. Somebody asks for it.
- 15 are really different.

Your suggestion: a workflow with four steps for the 60. A router recognises the 25, and a template asks for the missing document. For the 15, there's an assistant with tools that **prepares** the case for the clerk but decides nothing.

After two months, 70 percent of the cases take 3 instead of 20 minutes. It costs 4 cents per case. An open agent for everything would have cost around 60 cents, would have taken longer, and for each case somebody would have had to understand why it took this way and not another.

## Common mistakes

- An agent for a task with a fixed sequence.
- No limit for steps and costs.
- 40 tools at once.
- Beginning with several agents before one works.
- A framework before you've written the loop yourself once.
- Trusting an agent because the demo worked three times. Measure it ([Evaluating agents](../../08_evals_and_observability/topic_02_evaluating_systems/06_agent_evaluation.md)).

## Interview questions with answers

**Question 1: What's the difference between a workflow and an agent, and when do you use which?**

**Answer:** In a workflow, the code determines the order of the steps, and the model fulfils individual tasks in it. In an agent, the model decides itself which tool it uses next and when it's finished. I use a workflow whenever I can write down the steps beforehand, because it's cheaper, faster and easier to test. An agent is worth it when the way is different for each case, the result can be checked, and the benefit justifies the higher costs.

**Why it matters:** This shows whether you follow a fashion or solve a problem.

**Real example:** We replaced an agent for processing invoices with a chain of three calls. Costs fell by 90 percent, and the accuracy rose, because every step could be checked separately.

**Follow-up:** Can you combine both? **Answer:** Yes, that's the normal case. A router sends the simple cases through a fixed chain, and only the rest to an agent. Or an agent has a tool behind which there's a whole workflow.

---

**Question 2: Your agent has a success rate of 60 percent. How do you improve it?**

**Answer:** First I read 30 failed runs and sort them by the first wrong step. Often, the causes are in the tools: unclear descriptions, too many similar ones, errors without a hint. Then I check whether the task can be made smaller: which part could be done by fixed code? Several steps that always follow each other become one tool. Only then do I change the prompt or the model. After every change, I run the same tasks several times.

**Why it matters:** Beginners immediately take a larger model. Experienced people make the task easier.

**Real example:** The agent called `get_customer`, `get_contracts` and `get_invoices` one after another in every run. One combined tool saved two rounds and brought 12 percentage points.

**Follow-up:** Which success rate do you need? **Answer:** This depends on what happens in the case of a failure. If it hands over to a person, 70 percent can already be useful.

### More questions, short answers

1. **What's prompt chaining?** Several calls one after the other, each with the result of the previous one.
2. **Evaluator and optimiser: when does it pay off?** With clear criteria, and if feedback demonstrably improves the result.
3. **Why do costs grow faster than the steps?** The whole history is sent again with each step.
4. **What limits does an agent need?** Steps, costs, time, rights, approval for risky actions.

## Quick revision

- Workflow: the code decides. Agent: the model decides.
- Agent = model + tools + loop + goal.
- Chain, router, parallel, orchestrator, evaluator.
- The lowest level that's enough.
- Way unknown, worth it, checkable, mistake bearable.

## Quick self-check

1. Every morning, a report should be written from three tables. Agent or workflow?
2. 98 percent per step, 20 steps, no correction. How often does it succeed?
3. Why is a coding agent a particularly good case for an agent?

<details>
<summary>Answers</summary>

1. Workflow. The steps are always the same.
2. `0.98 ** 20` is about 67 percent.
3. The way is different every time, tests check the result, and Git allows everything to be undone.

</details>

## Resources

- [Anthropic: building effective agents](https://www.anthropic.com/engineering/building-effective-agents): the source of the five patterns
- [OpenAI: a practical guide to building agents](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/): when it's worth it
- [Hugging Face: agents course](https://huggingface.co/learn/agents-course): free, with exercises

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Agent foundations.

**Previous:** [A/B tests and user feedback (Evals and observability)](../../08_evals_and_observability/topic_03_evals_in_production/09_ab_tests_and_feedback.md) · **Next:** [2: An agent without a framework](02_agent_from_scratch.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2009_agents_and_mcp/topic_01_agent_foundations/01_what_agents_are.md)*
