# 5: Deployment and releases

**[Topic 2: CI/CD and Kubernetes](../README.md#topic-2-cicd-and-kubernetes)** · **Sub-topic 5 of 6** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [4: CI with GitHub Actions](04_github_actions.md) · **Next:** [6: Kubernetes concepts](06_kubernetes_concepts.md)

---

## Overview

A new version has passed all the tests. How does it get to the users without an interruption, and what happens if it's bad after all? In this sub-topic, you learn the common strategies, why databases need particular care, and what's different with prompts and models.

**After this sub-topic you can**

- compare rolling, blue-green and canary
- end a service properly, without cutting off answers
- build health checks that say something
- change a database without an interruption
- roll out prompts and models gradually, and go back in seconds

**Why an AI Engineer needs it:** with AI, "it works" isn't a yes or no. A new prompt can be better on average and terrible for one group. You only find out with real users, so you begin with a few of them.

## 1. Deploying isn't releasing

Two terms that are worth separating:

- **Deploy**: the new code runs on the servers.
- **Release**: users see it.

If both happen at the same time, each deployment is exciting. With a **feature flag**, you separate them: the code is there, but switched off. Then you switch it on for 1% ([A/B tests and user feedback](../../08_evals_and_observability/topic_03_evals_in_production/09_ab_tests_and_feedback.md)). And if something's wrong, you switch it off, without a new deployment.

```text
Monday      deploy      new code runs on the servers, flag OFF        users notice nothing
Tuesday     release     flag ON for 5 percent                         a few users see it
Wednesday   release     flag ON for everybody
problem?                flag OFF                                      back within seconds, no new deployment
```

**How to read this diagram**

Each line is a day. The important thing is that the code arrives on Monday, but the users only notice something on Tuesday.

1. **Monday, deploy:** the new code is running on the servers, but a switch (feature flag) is off. Everybody still sees the old behaviour.
2. **Tuesday, release:** the switch is on for 5 percent. You watch the numbers.
3. **Wednesday:** on for everybody.
4. **If there's a problem:** the switch goes off. That takes seconds, because no new version has to be built and rolled out.

For AI applications, this is especially useful. You can put a new prompt behind a switch and first show it to your own team. If the answers are strange, the old prompt is back immediately.

Afterwards, remove the switch from the code. Otherwise, you'll have 40 of them in a year, and nobody knows what they do.

## 2. The strategies

```mermaid
flowchart TD
    subgraph R["Rolling"]
        R1["v1 v1 v1 v1"] --> R2["v2 v1 v1 v1"] --> R3["v2 v2 v2 v2"]
    end
    subgraph B["Blue-green"]
        B1["blue v1: 100%<br/>green v2: 0%"] --> B2["blue v1: 0%<br/>green v2: 100%"]
    end
    subgraph C["Canary"]
        C1["v2: 1%"] --> C2["v2: 10%"] --> C3["v2: 50%"] --> C4["v2: 100%"]
    end
```

**How to read this diagram**

There are three ways from version 1 to version 2. Read each box from left to right.

1. **Rolling:** the servers are exchanged one by one. For a while, both versions are running at the same time. You don't need any additional servers.
2. **Blue-green:** a complete second set with v2 is built next to the old one. Then all the traffic is switched over at once. The way back is just as fast, but for a while you pay for twice as many servers.
3. **Canary:** v2 first gets 1 percent of the traffic, then 10, then 50. If something is wrong, it only affects a few.

For a new prompt or a new model, canary fits best, because you only notice bad answers with real questions. For a change that has to happen everywhere at once, blue-green is better.

| | How | Way back | Additional costs | Risk |
|---|---|---|---|---|
| **Recreate** | Stop old, start new | Same again | None | Interruption |
| **Rolling** | Replace one after the other | Slow, all of it back again | Small | All users after a few minutes |
| **Blue-green** | Two complete environments, switch over | Seconds | Double for a short time | All at once |
| **Canary** | First a small part, then more | Seconds | Small | Only a few affected |

For an API, rolling is the normal case. For risky changes, canary. Blue-green if you want to test the new environment completely before anyone gets there.

**With all of them, old and new run at the same time** for some time. So both must be able to work with the same database, the same cache and the same messages. This is the point that's most often forgotten.

## 3. Ending properly

When a container is replaced, the platform sends the signal `SIGTERM`. After a period of grace (often 30 seconds), it kills with `SIGKILL`. A streaming answer from a model takes 20 seconds. If your program ends immediately, it's cut off in the middle of a sentence.

The right order: accept nothing new, finish what's running, then end.

```python
import asyncio

class Server:
    def __init__(self):
        self.ready, self.active, self.log = True, set(), []

    async def handle(self, name: str, seconds: float) -> str:
        if not self.ready:
            return f"{name}: 503, please go to another server"
        task = asyncio.current_task()
        self.active.add(task)
        try:
            await asyncio.sleep(seconds)
            return f"{name}: complete answer"
        finally:
            self.active.discard(task)

    async def shutdown(self, grace: float) -> int:
        self.ready = False                                  # 1. the load balancer sends nothing more
        _, unfinished = await asyncio.wait(self.active, timeout=grace) if self.active else (0, set())   # 2. let it finish
        for t in unfinished:                                # 3. only then cut off
            t.cancel()
        return len(unfinished)

async def main():
    server = Server()
    running = [asyncio.create_task(server.handle("short", 0.05)), asyncio.create_task(server.handle("long", 5))]
    await asyncio.sleep(0.01)
    stop = asyncio.create_task(server.shutdown(grace=0.2))
    await asyncio.sleep(0.01)
    print(await server.handle("late", 0.01))
    print("cut off:", await stop)
    print([r if isinstance(r, str) else type(r).__name__ for r in await asyncio.gather(*running, return_exceptions=True)])

asyncio.run(main())
```

```text
late: 503, please go to another server
cut off: 1
['short: complete answer', 'CancelledError']
```

Uvicorn does this for you (`--timeout-graceful-shutdown 60`), provided that it gets the signal at all ([2](../topic_01_docker/02_dockerfile_for_ai_apps.md#3-the-good-version)). Set the period on the platform higher than your longest answer. Long tasks don't belong in the request anyway but in a queue ([Background jobs and queues](../../05_fastapi/topic_03_ai_api_patterns/09_background_jobs_and_queues.md)).

## 4. Health checks

Two questions that shouldn't be mixed up:

- **Liveness**: "Is the process alive, or does it have to be restarted?" Only checks itself: `return {"status": "ok"}`.
- **Readiness**: "May it receive requests?" Checks whether the model is loaded and the database can be reached.

The classic mistake: liveness checks the database. If it's gone for 30 seconds, the platform restarts **all** servers at the same time. A small disturbance becomes a big one. A restart doesn't repair a database.

The model provider doesn't belong in either. If it's down, your server should give a friendly message, and not disappear itself.

## 5. A canary with rules

"Look at it for a while" isn't a rule. Decide beforehand what's compared, and let the program decide:

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Stats:
    requests: int
    errors: int
    p95_seconds: float
    thumbs_down: int
    cost_cents: float

def verdict(old: Stats, new: Stats, minimum: int = 500) -> tuple[str, list[str]]:
    if new.requests < minimum:
        return "wait", [f"only {new.requests} of {minimum} requests"]
    rate = lambda s, field: getattr(s, field) / s.requests
    reasons = []
    if rate(new, "errors") > rate(old, "errors") + 0.01: reasons.append("errors")
    if new.p95_seconds > old.p95_seconds * 1.3: reasons.append("latency")
    if rate(new, "thumbs_down") > rate(old, "thumbs_down") * 1.5 + 0.005: reasons.append("feedback")
    if rate(new, "cost_cents") > rate(old, "cost_cents") * 1.5: reasons.append("costs")
    return ("back", reasons) if reasons else ("continue", [])

old = Stats(20_000, 60, 4.1, 400, 9_000)
print(verdict(old, Stats(180, 0, 3.9, 2, 80)))
print(verdict(old, Stats(1_000, 4, 4.4, 24, 470)))
print(verdict(old, Stats(1_000, 5, 4.0, 61, 900)))
```

```text
('wait', ['only 180 of 500 requests'])
('continue', [])
('back', ['feedback', 'costs'])
```

In the third case, there are no more errors than before. A classic monitoring system would be satisfied. But users are giving a thumbs down three times as often, and each answer costs twice as much. With AI, **quality and costs belong in the canary**.

Distribute the users by ID and not by request. Otherwise, somebody gets the old version in one answer and the new one in the next.

```python
import hashlib

def gets_new(user_id: str, percent: float, salt: str = "prompt-v7") -> bool:
    return int(hashlib.sha256(f"{salt}:{user_id}".encode()).hexdigest(), 16) % 10_000 < percent * 100

users = [f"u{n}" for n in range(20_000)]
at5 = {u for u in users if gets_new(u, 5)}
at20 = {u for u in users if gets_new(u, 20)}
print(len(at5) / len(users), len(at20) / len(users), at5 <= at20)
```

```text
0.0503 0.1995 True
```

`at5 <= at20`: whoever was in at 5% stays in at 20%.

## 6. Changing the database

You'd like to rename the column `text` to `content`. If you do it in one step, the old version crashes, which is still running. The pattern **expand, migrate, contract**:

```text
Release 1  add the new column, write to both, read the old one
           background job: copy the old rows, in small portions
Release 2  read the new one, still write to both
Release 3  only write the new one
Release 4  remove the old column
```

**How to read this diagram**

You want to rename a column, for example `name` to `full_name`. During a deployment, the old and the new version of your program run at the same time, and both must be able to work. That's why there are four releases.

1. **Release 1:** the new column is added. The program writes to both but still reads the old one. In the background, the old rows are copied.
2. **Release 2:** it now reads the new one. It still writes to both, so that you can go back.
3. **Release 3:** it only writes to the new one.
4. **Release 4:** the old column is removed.

If you renamed it in one step, the old version of the program would look for a column that no longer exists, for as long as it's still running, and every request to it would fail.

After each step, you can go back by one. It's more effort, and with a table of 10 million rows in operation, there's no other way. Often there's a simpler one: leave the name as it is.

The same rule applies to migrations that take a long time: create an index with `CONCURRENTLY`, and a new column without a rewrite ([Transactions and locks](../../04_sql_and_data/topic_02_postgres_for_applications/05_transactions_and_locks.md)).

**Embeddings** are a special case of it. A new embedding model isn't compatible with the old vectors ([Embeddings](../../07_rag/topic_01_retrieval_basics/02_embeddings.md)). So: a new column or collection beside the old one, compute everything in the background, compare the search with evals, then switch over, and delete the old one after two weeks.

```mermaid
flowchart LR
    A["1. expand<br/>add the new column"] --> B["2. write to both,<br/>read the old one"] --> C["3. migrate<br/>copy old rows"] --> D["4. read the<br/>new one"] --> E["5. contract<br/>remove the old column"]
```

**How to read this diagram**

This is the same sequence as a picture, with the names under which you'll find it: expand, migrate, contract. Expand means making room, and contract means tidying up.

1. **Expand:** something is only added. No existing program is disturbed by this.
2. **Write to both, read the old one:** from now on, new rows are complete.
3. **Migrate:** the old rows are copied, in small portions.
4. **Read the new one:** now it's shown whether everything is right.
5. **Contract:** only when nobody needs the old column any more is it removed.

The only step without a way back is the last one. So wait with it for a few days. It costs nothing to leave a column for a week longer, but getting it back from a backup is hard work.

## 7. Prompts and models

Prompts are changed more often than code. Three rules:

1. **Versions.** Each prompt has a version, and each answer records which one it came from.
2. **Settings, not code.** The active version is in the configuration, so that a change doesn't need a deployment. The check with evals is nevertheless a condition.
3. **Pin models.** Use exact names of models, and change on purpose. A new model is a release: evals, canary, observing.

```python
CONFIG = {"answer": {"stable": ("claude-sonnet-5-6", "answer-v6"), "canary": ("claude-opus-5-6", "answer-v7"), "percent": 5}}

def choose(task: str, user_id: str) -> tuple[str, str]:
    c = CONFIG[task]
    return c["canary"] if gets_new(user_id, c["percent"], salt=c["canary"][1]) else c["stable"]

print(sum(choose("answer", u)[1] == "answer-v7" for u in users) / len(users))
CONFIG["answer"]["percent"] = 0                       # back, in a second
print(sum(choose("answer", u)[1] == "answer-v7" for u in users))
```

```text
0.05035
0
```

On AWS, AppConfig does this, with a gradual rollout and an automatic way back ([AWS Step Functions and AWS AppConfig](../../12_aws/topic_03_serverless_applications/14_step_functions_appconfig.md)).

A **shadow test** is even more careful: the new version gets a copy of real requests, nobody sees its answer, and you compare afterwards. It costs twice as much for the calls, but has no risk. Only without tools that change something.

## 8. Going back

**Rolling back is the first reaction, not the last.** First back, then investigate. For this, it has to be simple:

- The previous image still exists in the registry.
- The database still fits the previous version (section 6).
- One command or one click, that everybody in the team knows and that has been practised.

Measure four values from the well-known DORA research: how often you deploy, how long a change takes to reach production, how many cause problems, and how quickly you're back. Good teams are quick **and** stable, because small changes are easier to understand than large ones.

## How an AI Engineer uses this

A new, better model has come out. Your colleague changes the name in the code and deploys it on Friday at 4 p.m.

You suggest another way:

1. **Evals:** 200 cases. Quality +4 points, costs +60%, answers 30% longer.
2. You adjust the prompt ("at most five sentences"). Costs now +15%.
3. **Shadow test** for a day with 2,000 real questions: for questions in Hindi, the new one answers in English in 11% of cases. That wasn't in the dataset at all. You add 30 Hindi cases and correct the prompt.
4. **Canary** from Monday: 5%, 25%, 100%, one day each. Feedback is a little better, and no errors.
5. The old version remains selectable for two weeks.

It took five days. With the Friday plan, a few hundred users would have received answers in the wrong language over the weekend.

## Common mistakes

- Renaming a column in one step.
- Liveness checks the database.
- A period of grace shorter than the longest answer.
- A canary without previously determined rules.
- Only observing errors, not quality and costs.
- Several large changes in one release.
- A rollback that nobody has ever tried.

## Interview questions with answers

**Question 1: How would you put a new prompt or a new model into production?**

**Answer:** Like a release. First evals against the current version, with quality, latency and costs, also per language and per group. Then, for large changes, a shadow test with real requests. Then a canary with 5% of users, distributed by ID, with limits determined beforehand for errors, feedback, costs and duration, and automatically back if they're exceeded. The version is in every trace. Going back is a change of configuration and takes seconds.

**Why it matters:** The interviewer wants to know whether you treat AI changes with the same care as code.

**Real example:** The shadow test showed that the new model often answered Hindi questions in English. It wasn't in our eval dataset.

**Follow-up:** What do you do if the evals get better but the feedback worse? **Answer:** I believe the users, stop, and look at the bad cases. Usually, the dataset doesn't represent something. They become new test cases.

---

**Question 2: How do you change a database schema without an interruption?**

**Answer:** In steps that are compatible in both directions: first expand, so that the old and new versions both work, then fill the data in the background in small portions, then change reading, and only at the end remove the old one. In between, there's one release each, because both versions run at the same time during a rolling deployment. Changes that lock the table I avoid, or do them with `CONCURRENTLY` and a short lock timeout.

**Why it matters:** Whoever has never done it says "a migration at night".

**Real example:** We changed the embedding model for 8 million sections in this way. The change of the search was one switch, and after an hour we had to go back once. It took two seconds.

**Follow-up:** How do you go back if new data are already in the new column? **Answer:** That's why we write into both until it's certain.

### More questions, short answers

1. **Blue-green or canary?** Everything at once with a quick way back, or gradually with few affected.
2. **Deploy or release?** Code is on the server, or users see it.
3. **What happens with `SIGTERM`?** The program should finish cleanly before it's killed.
4. **What's a shadow test?** The new version answers copies of real requests, and nobody sees it.

## Quick revision

- Rolling by default, canary for risks.
- Old and new run at the same time: be compatible.
- SIGTERM: not ready, finish, end.
- Liveness only itself, readiness with dependencies.
- Expand, migrate, contract.
- Prompts and models are releases. Back in seconds.

## Quick self-check

1. Why do we distribute the canary by user ID?
2. Your liveness check asks the database. What happens if it's gone for a minute?
3. The new version deletes the column `text`. What happens during the rolling deployment?

<details>
<summary>Answers</summary>

1. So that one person always sees the same version, and feedback can be assigned.
2. All servers are restarted at the same time, although they're healthy.
3. The old version that's still running fails with every query that uses `text`. And going back is no longer possible.

</details>

## Resources

- [Martin Fowler: parallel change](https://martinfowler.com/bliki/ParallelChange.html): expand, migrate, contract
- [Google SRE workbook: canarying releases](https://sre.google/workbook/canarying-releases/): how to do it properly
- [DORA](https://dora.dev/): the research on quick and stable teams

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of CI/CD and Kubernetes.

**Previous:** [4: CI with GitHub Actions](04_github_actions.md) · **Next:** [6: Kubernetes concepts](06_kubernetes_concepts.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2011_docker_and_cicd/topic_02_cicd_and_kubernetes/05_deployment_strategies.md)*
