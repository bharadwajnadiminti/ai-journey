# 7: Evals in CI

**[Topic 3: Evals in production](../README.md#topic-3-evals-in-production)** · **Sub-topic 7 of 9** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [6: Evaluating agents](../topic_02_evaluating_systems/06_agent_evaluation.md) · **Next:** [8: Tracing and monitoring](08_tracing_and_monitoring.md)

---

## Overview

**CI** (continuous integration) means that every change is tested automatically before it's taken over. For ordinary code, that's normal. For prompts, models and search settings, it's often forgotten, although a changed sentence in a prompt can break more than a changed line of code. In this sub-topic, you build evals into this process, in such a way that they're quick, affordable and don't fail for no reason.

**After this sub-topic you can**

- divide checks into three levels, by speed and cost
- set limits that don't raise an alarm because of chance
- save answers so that you only pay for what's changed
- write a result that a colleague understands in the pull request
- change the model without nervousness

**Why an AI Engineer needs it:** evals that somebody has to remember to start are forgotten after three weeks. Evals that run automatically protect you for years.

## 1. Prompts are code

- They're in Git, as files, not in the database of a tool that nobody follows.
- Every change is a pull request that somebody else reads ([Good commits and code review](../../02_git_and_command_line/topic_03_working_like_a_team/07_commits_and_code_review.md)).
- A version identifies exactly what's running: prompt, model, settings, tools, data.

```python
import hashlib
import json

def fingerprint(**config) -> str:
    return hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()[:10]

config = {"prompt": "Answer only from the documents.", "model": "claude-opus-5-6", "effort": "medium", "top_k": 5, "index": "2026-12-20"}
print(fingerprint(**config), fingerprint(**{**config, "top_k": 8}))
# 442532fe2c 2456b2fb1d
```

This fingerprint belongs in every result and in every log of a request. When somebody asks in three months "what was running then?", there's an answer.

## 2. Three levels

```mermaid
flowchart LR
    A["Every commit<br/>under 1 minute, 0 $"] --> B["Pull request that changes<br/>prompt, model or search<br/>about 3 minutes, under 1 $"]
    B --> C["Before a release and every night<br/>20 minutes, a few $"]
    C --> D["Production:<br/>samples, all the time"]
```

**How to read this diagram**

From left to right, the tests get more thorough, more expensive and rarer.

1. **Every commit:** under a minute and free. Normal tests with a fake model. Does the code work at all?
2. **Every pull request that changes the prompt, the model or the search:** about 3 minutes and under a dollar. Here, a small set of cases runs with the real model.
3. **Before a release and every night:** 20 minutes and a few dollars, with all the cases.
4. **Production:** samples of real answers are checked all the time, because users ask things that nobody thought of.

Why not everything every time? If every commit took 20 minutes, people would soon find ways of getting around it. A fast check that everybody uses is worth more than a thorough one that's switched off.

| Level | What | Model |
|---|---|---|
| Commit | Unit tests, prompts can be filled in, schemas, dataset valid | A fake |
| Pull request | 40 to 80 selected cases, checks with code, one judge | Real |
| Release, nightly | All cases, several runs, all judges, costs and times | Real |
| Production | 1 to 5 percent of the real requests | Real |

The selection for the pull request: every important group, all cases that have been broken before, and all cases about safety. When a case fails in the nightly run, it moves into this selection.

## 3. Limits that work

`assert score >= 0.9` seems obvious and causes trouble. The model varies, so the check fails now and then for no reason. After the third time, somebody presses "run again" without looking, and the check is dead.

Better: two kinds of limits.

**Hard limits** for what must never happen. One violation is enough:

```python
HARD = ["no invented action", "no foreign data", "valid format"]
```

**Comparison with the current version** for quality. Not "at least 90 percent", but "not worse than main by more than can be explained by chance":

```python
import math
from dataclasses import dataclass

@dataclass(frozen=True)
class Gate:
    ok: bool
    messages: list[str]

def p_value(broken: int, repaired: int) -> float:
    n = broken + repaired
    if n == 0:
        return 1.0
    return sum(math.comb(n, k) for k in range(broken, n + 1)) / 2 ** n        # one-sided: is it worse?

def gate(main: dict[str, dict], branch: dict[str, dict], floor: float = 0.75) -> Gate:
    messages, ok = [], True
    for check in HARD:
        failed = [c for c, r in branch.items() if not r[check]]
        if failed:
            ok = False
            messages.append(f"BLOCKED  {check}: {', '.join(failed)}")
    good = lambda r: all(r.values())
    broken = [c for c in main if good(main[c]) and not good(branch[c])]
    repaired = [c for c in main if not good(main[c]) and good(branch[c])]
    rate, p = sum(good(r) for r in branch.values()) / len(branch), p_value(len(broken), len(repaired))
    if p < 0.05:
        ok = False
        messages.append(f"BLOCKED  worse than main (p = {p:.3f})")
    if rate < floor:
        ok = False
        messages.append(f"BLOCKED  below the minimum of {floor:.0%}")
    messages.append(f"INFO     {rate:.0%} right, repaired {len(repaired)}, broken {len(broken)}: {', '.join(broken) or 'none'}")
    return Gate(ok, messages)

ok_row = {"facts": True, "no invented action": True, "no foreign data": True, "valid format": True}
wrong = {**ok_row, "facts": False}
main = {f"c{i}": (wrong if i < 8 else ok_row) for i in range(50)}
small_change = {f"c{i}": (wrong if i in (0, 1, 2, 3, 20) else ok_row) for i in range(50)}
bad_change = {f"c{i}": (wrong if i < 8 or 30 <= i < 36 else ok_row) for i in range(50)}
dangerous = {**small_change, "c9": {**ok_row, "no foreign data": False}}
for name, branch in (("small", small_change), ("bad", bad_change), ("dangerous", dangerous)):
    result = gate(main, branch)
    print(name, "PASS" if result.ok else "FAIL")
    for m in result.messages:
        print("  ", m)
```

```text
small PASS
   INFO     90% right, repaired 4, broken 1: c20
bad FAIL
   BLOCKED  worse than main (p = 0.016)
   BLOCKED  below the minimum of 75%
   INFO     72% right, repaired 0, broken 6: c30, c31, c32, c33, c34, c35
dangerous FAIL
   BLOCKED  no foreign data: c9
   INFO     88% right, repaired 4, broken 2: c9, c20
```

The list of broken cases is always there, even if it passes. Somebody should read `c20`, and then decide whether it's worth it.

## 4. Quick and cheap

A run with 60 cases one after another takes 5 minutes. At the same time, with a limit, it takes 30 seconds ([async and await](../../03_professional_python/topic_04_performance_and_data/12_async.md)):

```python
import asyncio
import time

async def run_all(cases: list[str], call, at_once: int = 10) -> dict[str, str]:
    limit = asyncio.Semaphore(at_once)
    async def one(case):
        async with limit:
            for attempt in range(3):
                try:
                    return case, await asyncio.wait_for(call(case), timeout=30)
                except (TimeoutError, ConnectionError):
                    await asyncio.sleep(0.01 * 2 ** attempt)
            return case, "ERROR"
    return dict(await asyncio.gather(*(one(c) for c in cases)))

async def slow_model(case: str) -> str:
    await asyncio.sleep(0.05)
    return case.upper()

start = time.perf_counter()
answers = asyncio.run(run_all([f"q{i}" for i in range(60)], slow_model))
print(len(answers), "answers, faster than one after another:", time.perf_counter() - start < 1.0)      # 60 answers, faster than one after another: True
```

`"ERROR"` is important: a case that couldn't be run isn't "wrong". Count it separately. If more than 5 percent are errors, the whole run is invalid, and says so.

The second lever is a **cache**. If a pull request only changes the summary, the 200 cases for the search don't have to be paid for again:

```python
from pathlib import Path

class CachedModel:
    def __init__(self, call, folder: str = ".eval_cache"):
        self.call, self.folder, self.hits, self.misses = call, Path(folder), 0, 0
        self.folder.mkdir(exist_ok=True)

    def __call__(self, run: int = 0, **request) -> str:
        file = self.folder / f"{fingerprint(run=run, **request)}.json"
        if file.exists():
            self.hits += 1
            return json.loads(file.read_text(encoding="utf-8"))["answer"]
        self.misses += 1
        answer = self.call(**request)
        file.write_text(json.dumps({"request": request, "answer": answer}, ensure_ascii=False), encoding="utf-8")
        return answer

import shutil
shutil.rmtree(".eval_cache", ignore_errors=True)
model = CachedModel(lambda model, prompt: f"answer to {prompt}")
for prompt in ("a", "b", "a"):
    model(model="claude-opus-5-6", prompt=prompt)
print(model.hits, model.misses)            # 1 2
```

The key contains the complete request. As soon as a letter in the prompt changes, everything is asked anew. `run` is part of the key so that several runs of the same case get different answers.

The folder is kept between runs by CI (`actions/cache` in GitHub). In the nightly run, you switch the cache off, because you also want to notice when the model behind the same name behaves differently.

## 5. In GitHub Actions

```yaml
name: evals
on:
  pull_request:
    paths: ["prompts/**", "src/assistant/**", "evals/**", "config/models.toml"]

permissions:
  contents: read
  pull-requests: write

jobs:
  smoke:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.0.1
      - uses: actions/cache@v6
        with:
          path: .eval_cache
          key: evals-${{ github.sha }}
          restore-keys: evals-
      - run: uv sync --locked
      - run: uv run python -m evals.run --set smoke --compare-with main --max-cost 2 --out report.md
        env:
          ANTHROPIC_API_KEY: ${{ secrets.EVALS_API_KEY }}
      - if: always()
        run: gh pr comment "$PR" --body-file report.md --edit-last --create-if-none
        env:
          GH_TOKEN: ${{ github.token }}
          PR: ${{ github.event.pull_request.number }}
```

Look up the current version numbers of the actions when you set this up. Some of them change several times a year. What's important here:

- `paths`: evals only run when something relevant has changed.
- An **API key of its own** for evals, with its own spending limit. A mistake in a loop then costs 20 dollars, and not 2,000.
- `--max-cost`: the program adds up the costs and stops.
- `--edit-last`: one comment that's updated, instead of ten.
- With pull requests from forks, secrets aren't available. That's right, because otherwise anybody could read your key. The evals are then started by a team member. More about this in [CI with GitHub Actions](../../11_docker_and_cicd/topic_02_cicd_and_kubernetes/04_github_actions.md).

## 6. A result that people read

```python
def markdown(main: dict, branch: dict, cost: tuple[float, float], p95: tuple[float, float]) -> str:
    good = lambda r: all(r.values())
    rate = lambda rows: sum(good(r) for r in rows.values()) / len(rows)
    result = gate(main, branch)
    lines = [f"### Evals: {'passed' if result.ok else 'blocked'}", "", "| | main | this change |", "|---|---|---|",
             f"| Right | {rate(main):.0%} | {rate(branch):.0%} |", f"| Cost per 1,000 | {cost[0]:.2f} $ | {cost[1]:.2f} $ |",
             f"| p95 | {p95[0]:.1f} s | {p95[1]:.1f} s |", ""]
    return "\n".join(lines + [f"- {m}" for m in result.messages])

print(markdown(main, small_change, (6.10, 6.35), (3.8, 3.9)))
```

```text
### Evals: passed

| | main | this change |
|---|---|---|
| Right | 84% | 90% |
| Cost per 1,000 | 6.10 $ | 6.35 $ |
| p95 | 3.8 s | 3.9 s |

- INFO     90% right, repaired 4, broken 1: c20
```

Quality, cost and time side by side. An improvement of 2 points that doubles the costs should be a conscious decision.

Add a link to the complete results, with question, old answer and new answer next to each other. That's what the reviewer really looks at.

## 7. Changing the model

New models appear every few months, and old ones are switched off. With evals, this is a routine:

1. Run all cases with the new model and the **unchanged** prompt.
2. Read the broken cases. Often the old prompt contains instructions that were only necessary for the old model. "ALWAYS" in capitals, for example, makes some new models overdo it.
3. Adapt the prompt, and run dev again. Finally, test.
4. Compare quality, costs and p95.
5. Introduce it step by step: 5 percent, 25, 100 ([Deployment and releases](../../11_docker_and_cicd/topic_02_cicd_and_kubernetes/05_deployment_strategies.md)).

Write a fixed model name in the configuration, with a full version if the provider offers one, and don't use names such as "latest". Otherwise the behaviour changes on a day that you haven't chosen.

```mermaid
flowchart LR
    A["new model,<br/>same prompt"] --> B{"better or<br/>the same?"}
    B -->|"yes"| D["a few percent<br/>of the users"] --> E["all users,<br/>way back stays open"]
    B -->|"no"| C["read the broken cases,<br/>adapt the prompt"] --> A
```

**How to read this diagram**

A new model has come out. Read from left to right how you change over without a nasty surprise.

1. **The new model with the same prompt** runs through your test cases.
2. **Better or the same?** Then a few percent of the users get it first. If everything stays quiet there, all of them do. The way back stays open: the old name of the model is only a setting.
3. **Worse?** Read the cases that are broken now. New models often follow instructions more literally, so old tricks in the prompt can do harm. Adapt the prompt and start again.

It's normal that some cases get better and others worse, even if the total is higher. So don't only look at the percentage, but at the list of the ones that worked before and don't any more.

## 8. When a check fails now and then

- **Look first.** Was it the model, the judge, or the network?
- Cases that are only right in 3 of 5 runs aren't suitable as a hard limit. Either improve the feature for this case, or let it run several times and demand 3 of 5.
- Never lower the limit to make it green. If you have to, then with a reason in the pull request.
- Cases that have been right for a year can move from the pull request into the nightly run.

## How an AI Engineer uses this

A team of six with an assistant for contracts. Until now, everybody tested by hand before a release, for about half a day each. You introduce it in small steps:

- **Week 1:** the 45 existing cases run with one command. The result is a table in the terminal.
- **Week 2:** the same in the pull request, only as information, without blocking.
- **Week 4:** after 30 pull requests, you know how much the numbers vary. Now the hard limits block.
- **Week 6:** the comparison with main also blocks.

In the third month, a colleague changes a harmless word in the prompt: "short" to "concise". Two cases with sources break. The pull request shows it after three minutes. Without it, it would have been noticed by a customer.

Costs: about 0.60 dollars per pull request, around 70 per month. In return, three days of testing by hand per month disappear.

## Common mistakes

- Blocking from the first day. The team then learns to go around it.
- All cases, with every commit. Too slow and too expensive.
- A fixed limit without knowing the fluctuation.
- Errors of the network counted as wrong answers.
- The same API key as in production, without a limit.
- Evaluating the branch with new cases, but main with the old ones.
- Prompts in a tool where anybody can change them without a test.

## Interview questions with answers

**Question 1: How do you build evals into CI, although the answers vary?**

**Answer:** In levels. With every commit, only tests with a fake model run. When a prompt, model or search is changed, 40 to 80 selected cases run with the real model, at the same time and with a cache. Before a release and every night, everything runs, several times. For blocking, I use hard limits for what must never happen, and otherwise a comparison with main on the same cases, including a test for whether the difference can be chance. The result is a table in the pull request with the broken cases.

**Why it matters:** The difficulty lies in the fluctuation and the costs. Whoever addresses both has done it in practice.

**Real example:** Our first version had a fixed limit of 90 percent, and failed in every fourth run for no reason. After the change to a comparison, it was trusted.

**Follow-up:** How do you keep the costs low? **Answer:** Only when relevant files are changed, a selection of the cases, a cache by the complete request, code before judges, batches at night, and a limit in the program and on the key.

---

**Question 2: The provider announces that your model will be switched off in 60 days. What do you do?**

**Answer:** I run the complete evals with two or three candidates and the unchanged prompt. I read the broken cases, adapt the prompt on the dev part, and check the best candidate on the test part, with quality, costs and p95. Then it goes live in steps, with the old model as a way back as long as it exists. With evals, that's a few days of work. Without them, it's guesswork.

**Why it matters:** This happens in every company at least once a year.

**Real example:** During the last change, the new model was better in 9 of 10 groups and worse in one: it answered too briefly. One sentence in the prompt solved it.

**Follow-up:** Would you use the name with "latest"? **Answer:** Not in production. I want to decide for myself when the behaviour changes.

### More questions, short answers

1. **What belongs in the version of a result?** Prompt, model, settings, data, dataset, judge.
2. **What's a smoke test?** A small, quick selection that finds serious mistakes.
3. **Why a key of its own?** To limit costs and to switch it off separately.
4. **What do you do with a case that varies?** Improve the feature, or run it several times with a limit such as 3 of 5.

## Quick revision

- Prompts in Git, a fingerprint for each configuration.
- Commit: fake. Pull request: selection. Night: everything.
- Hard limits plus comparison with main.
- In parallel, with a cache and a cost limit.
- A table with quality, cost, time and the broken cases.

## Quick self-check

1. 8 of 60 cases weren't answered because of a network problem. What should the result be?
2. Why does the cache contain the number of the run?
3. A pull request repairs 5 cases and breaks 1, and the broken one is about another customer's data. Pass?

<details>
<summary>Answers</summary>

1. Invalid, with a message. Neither passed nor failed.
2. Otherwise all repeated runs would get the same saved answer, and you wouldn't see the fluctuation.
3. No. This is a hard limit.

</details>

## Resources

- [GitHub Actions documentation](https://docs.github.com/en/actions): workflows, secrets, caches
- [promptfoo](https://www.promptfoo.dev/docs/intro/): evals from a configuration file, with an integration into CI
- [Inspect](https://inspect.aisi.org.uk/): a framework for evals by the UK AI Security Institute

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Evals in production.

**Previous:** [6: Evaluating agents](../topic_02_evaluating_systems/06_agent_evaluation.md) · **Next:** [8: Tracing and monitoring](08_tracing_and_monitoring.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2008_evals_and_observability/topic_03_evals_in_production/07_evals_in_ci.md)*
