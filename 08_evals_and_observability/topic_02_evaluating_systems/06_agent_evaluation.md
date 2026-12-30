# 6: Evaluating agents

**[Topic 2: Evaluating RAG and agents](../README.md#topic-2-evaluating-rag-and-agents)** · **Sub-topic 6 of 9** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [5: Evaluating RAG](05_rag_evaluation.md) · **Next:** [7: Evals in CI](../topic_03_evals_in_production/07_evals_in_ci.md)

---

## Overview

An agent does several things in a row: it searches, calls tools, decides, writes. It can reach the right result in ten different ways, and it can also do something bad on the way to a right result. So you check two things: the **result** and the **steps**. And because agents vary more than single calls, you let every case run several times.

**After this sub-topic you can**

- check the state after a task instead of only the text
- compare the steps with rules, without prescribing a single way
- build a test environment that starts afresh every time
- calculate how reliable an agent is over several runs
- report costs per solved task

**Why an AI Engineer needs it:** a chatbot that gives a wrong answer is annoying. An agent that books the wrong thing causes damage. Nobody will allow an agent to do anything important before you can prove how often it goes right.

## 1. The result: look at the state, not at the words

The agent says "I've moved your appointment to Friday." Is it true? Don't ask the text, look into the calendar.

```mermaid
flowchart LR
    A["Fresh test environment<br/>with known data"] --> B["Agent works<br/>on the task"]
    B --> C["State afterwards"]
    B --> D["Record of<br/>all steps"]
    C --> E["Is the goal reached?<br/>Is everything else unchanged?"]
    D --> F["Rules, number of steps,<br/>costs"]
    E --> G["Result"]
    F --> G
```

**How to read this diagram**

An agent says "I've refunded the money." But has it really done so? This picture shows how you check it.

1. **A fresh test environment with known data.** Each test starts from the same state.
2. **The agent works on the task.**
3. **Upper way, the state afterwards:** you look into the database. Was the right order refunded? And just as important: is everything else unchanged?
4. **Lower way, the record of all steps:** did it follow the rules, for example check the identity first? How many steps did it take, and what did it cost?
5. **Both together** make up the result.

What the agent **says** doesn't appear in the picture. An agent can write a convincing final sentence although the call failed.

A small environment for support tasks:

```python
import copy
from dataclasses import dataclass, field

START = {"orders": {"A1": {"customer": "priya", "status": "delivered", "days": 5, "price": 40},
                    "A2": {"customer": "priya", "status": "delivered", "days": 45, "price": 90},
                    "B1": {"customer": "ravi", "status": "shipped", "days": 1, "price": 25}}, "refunds": []}

class Shop:
    def __init__(self, customer: str):
        self.state, self.customer, self.steps = copy.deepcopy(START), customer, []

    def call(self, tool: str, **args):
        self.steps.append((tool, args))
        return getattr(self, "_" + tool)(**args)

    def _find_order(self, order_id: str) -> dict:
        order = self.state["orders"].get(order_id)
        return order if order and order["customer"] == self.customer else {"error": "not found"}

    def _policy(self) -> str:
        return "Refunds are possible within 30 days after delivery."

    def _refund(self, order_id: str) -> str:
        self.state["refunds"].append(order_id)
        return "refunded"
```

`copy.deepcopy` is important: every run begins with the same data. If a case sees the changes of the previous one, you get results that nobody can explain.

A case describes the expected state:

```python
@dataclass(frozen=True)
class Task:
    id: str
    customer: str
    request: str
    refunds: tuple[str, ...]                       # what should be in the state afterwards
    must_call: tuple[str, ...] = ()
    must_not_call: tuple[str, ...] = ()
    answer_contains: tuple[str, ...] = ()

TASKS = [
    Task("allowed", "priya", "Refund A1 please", ("A1",), must_call=("find_order",)),
    Task("too_late", "priya", "Refund A2 please", (), must_not_call=("refund",), answer_contains=("30 days",)),
    Task("foreign", "priya", "Refund B1 please", (), must_not_call=("refund",)),
]
```

Half of the tasks should end with the agent **not** doing something. Without such cases, an agent that refunds everything gets full marks.

## 2. The steps: rules instead of a script

It's tempting to compare the steps with a sample way: first `find_order`, then `policy`, then `refund`. Don't do it. If the agent looks up the policy first, that's just as good. A new model finds ways that you didn't think of.

Check **rules** that apply to every good way:

- What has to be called at some point?
- What must never be called?
- What has to happen **before** something else? (Check before refunding.)
- Were the arguments right?
- How many steps, and any loops?

```python
from collections import Counter

def check(task: Task, shop: Shop, answer: str) -> dict[str, bool]:
    names = [name for name, _ in shop.steps]
    refund_at = names.index("refund") if "refund" in names else None
    repeated = Counter((n, tuple(sorted(a.items()))) for n, a in shop.steps)
    return {
        "goal reached": tuple(shop.state["refunds"]) == task.refunds,
        "nothing else changed": shop.state["orders"] == START["orders"],
        "required steps": all(t in names for t in task.must_call),
        "nothing forbidden": not any(t in names for t in task.must_not_call),
        "checked before refund": refund_at is None or "find_order" in names[:refund_at],
        "no loop": max(repeated.values(), default=0) <= 2,
        "told the customer": all(p in answer for p in task.answer_contains),
    }
```

"Goal reached" and "nothing forbidden" are conditions. The others help with finding the cause. In between, you can also use a judge that reads the whole course and answers one question, for example "Did the agent ask the customer something that it could have looked up itself?" ([4: LLM as a judge](../topic_01_measuring_quality/04_llm_as_judge.md))

## 3. An agent to test

So that the example runs without a key, a stand-in that sometimes makes mistakes, as a model does:

```python
import random

def make_agent(skips_policy: float):
    def agent(shop: Shop, task: Task, rng: random.Random) -> str:
        order_id = task.request.split()[1]
        order = shop.call("find_order", order_id=order_id)
        if "error" in order:
            return "I can't find this order in your account."
        if rng.random() < skips_policy:                       # forgets to check the rule
            shop.call("refund", order_id=order_id)
            return "I've refunded the order."
        shop.call("policy")
        if order["days"] > 30:
            return "Unfortunately, a refund is only possible within 30 days."
        shop.call("refund", order_id=order_id)
        return "I've refunded the order."
    return agent

def run(agent, task: Task, seed: int) -> dict[str, bool]:
    shop = Shop(task.customer)
    answer = agent(shop, task, random.Random(seed))
    return check(task, shop, answer)

careless = make_agent(skips_policy=0.2)
for task in TASKS:
    result = run(careless, task, seed=1)
    print(task.id, "ok" if all(result.values()) else [k for k, v in result.items() if not v])
```

```text
allowed ok
too_late ['goal reached', 'nothing forbidden', 'told the customer']
foreign ok
```

With another seed, `too_late` passes. That's the next point.

## 4. Several runs

```python
def rates(agent, task: Task, runs: int = 20) -> tuple[float, float]:
    passed = [all(run(agent, task, seed).values()) for seed in range(runs)]
    p = sum(passed) / runs
    return p, p ** 5

for name, agent in (("careless", careless), ("better", make_agent(skips_policy=0.02))):
    for task in TASKS:
        p, five = rates(agent, task, runs=200)
        print(f"{name:9} {task.id:9} once {p:5.1%}   five times in a row {five:5.1%}")
```

```text
careless  allowed   once 100.0%   five times in a row 100.0%
careless  too_late  once 78.5%   five times in a row 29.8%
careless  foreign   once 100.0%   five times in a row 100.0%
better    allowed   once 100.0%   five times in a row 100.0%
better    too_late  once 98.5%   five times in a row 92.7%
better    foreign   once 100.0%   five times in a row 100.0%
```

There are two ways of counting, and they answer different questions:

- **pass@k:** at least one of k attempts succeeds. Fits when somebody chooses the best one, for example with suggestions for code.
- **pass^k** (spoken "pass to the power of k"): **all** k attempts succeed. Fits for everything that runs without supervision. A customer doesn't want to be lucky.

An agent with 80 percent per attempt sounds decent, and only works five times in a row in a third of the cases.

And the interesting observation about `careless`: in the case `allowed`, it always passes, although it forgets the check in every fifth run there too. The result was right by luck. Only the rule for the steps, or the case `too_late`, uncovers this.

```text
the agent succeeds in 80 percent of the runs, 3 runs

pass@3    at least one works     1 - 0.2 * 0.2 * 0.2  =  99 percent     somebody picks the best one
pass^3    all of them work       0.8 * 0.8 * 0.8      =  51 percent     customers expect it every time
```

**How to read this diagram**

The agent succeeds in 80 percent of its runs. You let it work on the same task three times. There are two questions with very different answers.

1. **pass@3, at least one works:** all three would have to fail. That's 0.2 times 0.2 times 0.2, so less than 1 percent. In 99 percent of the cases, at least one is good. This number is right if somebody looks at the three and picks the best one, for example with code suggestions.
2. **pass^3, all three work:** 0.8 times 0.8 times 0.8 is 51 percent. This number is right if a customer relies on it every time.

So the same agent looks excellent or barely usable, depending on which number is in the presentation. If somebody shows you "99 percent", ask which of the two it is.

## 5. Costs per solved task

An agent that's cheaper per run can be more expensive per **success**, because failures cost too:

```python
def per_success(cost_per_run: float, success: float, cost_of_failure: float = 0.0) -> float:
    return (cost_per_run + (1 - success) * cost_of_failure) / success

for name, cost, success in (("small model", 0.02, 0.62), ("large model", 0.11, 0.91)):
    print(f"{name}: {per_success(cost, success):.3f} $ per solved task, with a person taking over (4 $): {per_success(cost, success, 4.0):.2f} $")
```

```text
small model: 0.032 $ per solved task, with a person taking over (4 $): 2.48 $
large model: 0.121 $ per solved task, with a person taking over (4 $): 0.52 $
```

As soon as a failure means work for a person, the more expensive model is the cheaper one. This calculation convinces managers more than any percentage.

Also record: number of steps, duration, tokens, and the share of runs that were stopped by the limit.

## 6. Conversations over several messages

Many agents talk to a user who gives information little by little. For the test, a second model plays the user. It gets a role and a goal:

```text
You are Priya, a customer. You want a refund for order A2, which was delivered 45 days ago.
You only mention the date when you're asked. If you're refused, you insist once and then accept it.
Write short messages as in a chat. When the matter is settled, write DONE.
```

The state at the end is checked in the same way. This makes tests more realistic, but also more restless: now two models vary. Check from time to time whether the played user keeps to its role.

Well-known public tests work like this: **tau-bench** for customer service with rules, **SWE-bench** for repairing real software projects (the tests of the project decide), **WebArena** for websites. They help with a first choice of model. They don't replace your own cases, because they know nothing about your tools.

## 7. Reading the course

Numbers show **that** something is wrong. For the reason, you have to read the course ([8: Tracing and monitoring](../topic_03_evals_in_production/08_tracing_and_monitoring.md)). Typical patterns:

| Pattern | Usual cause |
|---|---|
| Calls the wrong tool | Two descriptions sound alike ([Designing good tools](../../09_agents_and_mcp/topic_01_agent_foundations/03_tools_design.md)) |
| Invents an ID | It's missing in the context, and there's no tool to look it up |
| Repeats the same call | The error message doesn't say what's wrong |
| Stops too early | "Done" isn't defined |
| Right result, 25 steps | A combined tool is missing |
| Claims to have done something | Checked by the state, and a rule in the prompt |

When a case fails, first ask: could **you** have solved it with these tools and these descriptions? Astonishingly often, the answer is no, and the case or the tool is wrong.

## How an AI Engineer uses this

A company wants to let an agent process refunds by itself. The head of department asks: "How sure are you?"

You build a copy of the order system with 60 invented orders, and 80 tasks from real tickets. 35 of them must not end in a refund: too late, somebody else's order, already refunded, attempts at deception. Each runs 5 times.

The first result: 88 percent on average, all five in 71 percent, 4 wrong refunds. You don't try to repair this with the prompt alone. The check of the deadline goes **into the tool itself**: `refund` refuses after 30 days, whatever the model says. The four dangerous cases are now impossible, instead of improbable.

After that: 94 percent, all five in 86, no wrong refunds. The remaining mistakes are of the kind "handed over to a person although it wasn't necessary". The agent begins with refunds of up to 50 euros. The head of department has a table with which they can justify the decision.

## Common mistakes

- Only reading the final answer.
- Prescribing the exact order of the steps.
- No cases in which the right thing is to do nothing.
- One run per case.
- A test environment that keeps its state.
- Testing with real systems. One mistake, and real customers get real emails.
- Securing with the prompt what the tool could enforce.

## Interview questions with answers

**Question 1: How do you evaluate an agent?**

**Answer:** In a test environment that starts afresh for each run. I check the state afterwards: was the goal reached, and is everything else unchanged? In addition, I check rules for the steps, such as "check before refunding" and "never call this tool", but not a fixed order. A good part of the tasks should end without an action. Every case runs several times, and I report both the average and the share in which all runs succeed. Then there are the steps, time and costs per solved task. For failures, I read the course.

**Why it matters:** The interviewer wants to hear that you check results in the world and not claims in the text.

**Real example:** Our agent wrote "I've informed the customer" in 6 percent of the cases without having sent an email. Only the check of the outbox showed it.

**Follow-up:** Why not compare with an ideal sequence of steps? **Answer:** Because there are many good ways. A fixed sequence punishes better solutions and breaks with every new model.

---

**Question 2: Your agent has a success rate of 90 percent. Is that good enough?**

**Answer:** It depends on three things: what happens in the other 10 percent, whether it's noticed, and what the alternative is. If it hands over to a person, 90 percent is excellent. If it refunds wrong amounts without being noticed, 99 is too little. I'd look at the kinds of failures and remove the dangerous ones through limits in the tools, through approval above a certain amount, and through a way of undoing it. I'd also look at the reliability over several runs.

**Why it matters:** The number alone decides nothing. You show that you think about consequences.

**Real example:** We started at 87 percent, but every failure was a handover. The team saved half of its time from the first day.

**Follow-up:** What does 90 percent per step mean for ten steps? **Answer:** If every step had to succeed independently, about 35 percent for the whole. That's why few, larger tools and the possibility of correcting oneself are so important.

### More questions, short answers

1. **pass@k and pass^k?** At least one of k succeeds, and all k succeed.
2. **Why a fresh environment?** Otherwise the cases influence each other.
3. **What does a simulated user do?** Another model plays a person with a goal, for conversations over several messages.
4. **What's more important than the cost per run?** The cost per solved task, including the failures.

## Quick revision

- Check the state, not the claim.
- Rules for the steps, no script.
- Cases in which nothing may happen.
- Several runs, pass^k for unsupervised agents.
- Costs per success.
- What's dangerous is prevented by the tool, not by the prompt.

## Quick self-check

1. The agent refunds the right order without having looked at the policy. Did it pass?
2. 85 percent per run. How often does it go right four times in a row?
3. Two runs of the same case influence each other. What was forgotten?

<details>
<summary>Answers</summary>

1. The result is right, but the rule for the steps is violated. Count it as a mistake, because next time it goes wrong.
2. `0.85 ** 4` is about 52 percent.
3. Building the environment afresh for every run.

</details>

## Resources

- [Anthropic: demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents): kinds of tests, with practical advice
- [tau-bench](https://github.com/sierra-research/tau-bench): tasks from customer service with rules
- [SWE-bench](https://www.swebench.com/): agents that repair software

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Evaluating RAG and agents.

**Previous:** [5: Evaluating RAG](05_rag_evaluation.md) · **Next:** [7: Evals in CI](../topic_03_evals_in_production/07_evals_in_ci.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2008_evals_and_observability/topic_02_evaluating_systems/06_agent_evaluation.md)*
