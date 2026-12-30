# 2: Scaling and load balancing

**[Topic 1: Building blocks](../README.md#topic-1-building-blocks)** · **Sub-topic 2 of 11** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [1: A method for design questions](01_design_method.md) · **Next:** [3: Databases at scale](03_databases_at_scale.md)

---

## Overview

One server manages 200 requests per second. Tomorrow, 2,000 come. Do you buy a bigger one or more of them? In this sub-topic, you learn the two kinds of scaling, why your service has to be stateless for one of them, how a load balancer distributes, and what's different when an LLM is involved.

**After this sub-topic you can**

- choose between vertical and horizontal scaling
- make a service stateless
- explain and simulate methods of distribution
- calculate with queues why 90% utilisation is dangerous
- know what CDNs and autoscaling do, and where they don't help

**Why an AI Engineer needs it:** AI requests take seconds, not milliseconds. This makes the ordinary rules of thumb wrong. Whoever knows this doesn't build a service that comes to a standstill with 50 users.

## 1. Bigger or more?

| | Vertical (bigger) | Horizontal (more) |
|---|---|---|
| How | 4 cores become 32 | 1 server becomes 8 |
| Advantage | No change to the program | Practically no upper limit, a failure doesn't matter |
| Disadvantage | Upper limit, one failure hits everything | Program has to fit, more parts |
| Typical for | Databases, one GPU | API servers, workers |

The usual order: first **make it more efficient** (a missing index costs more than ten servers), then bigger, then more. For reliability, you want at least two of everything that's important, no matter how small the load.

## 2. Stateless

Request 1 lands on server A, request 2 on server B. If A has remembered something in its memory (login, chat history, uploaded file), B doesn't know it.

**Stateless** means: a server may be switched off at any time without anything being lost. So the state goes elsewhere:

| State | Where to |
|---|---|
| Login | Signed token or session in Redis ([Passwords, sessions and cookies](../../10_auth_and_ai_security/topic_01_authentication/02_passwords_sessions_cookies.md)) |
| Chat history | Database |
| Files | S3 |
| Jobs in progress | Queue and database |
| Counters for limits | Redis |
| Local cache | Allowed, if its loss only costs time |

In your programs, watch out for global dictionaries like `sessions = {}`. They work in development with one process, and fail as soon as there are two workers.

```mermaid
flowchart LR
    subgraph X["with state"]
        R1["request 2"] --> B1["server B<br/>doesn't know you"]
        A1["server A<br/>has your login"]
    end
    subgraph Y["stateless"]
        R2["request 2"] --> B2["any server"] --> S[("Redis, database:<br/>the state")]
    end
```

**How to read this diagram**

You're logged in, and your next request happens to land on a different server.

1. **Upper box, with state:** server A has stored your login in its own memory. Request 2 arrives at server B, and it doesn't know you. You suddenly have to log in again.
2. **Lower box, stateless:** no server stores anything itself. The login is in Redis, and the histories are in the database. Any server can deal with any request.

Only the second one lets you add a server when a lot is going on, and remove one when it's quiet. A crash isn't a problem either, because nothing is lost with it.

A quick test: could you switch off any one of your servers right now without a user losing something? Look for global variables and files on the local disk. That's where state likes to hide.

## 3. The load balancer

```mermaid
flowchart LR
    U["Users"] --> LB["Load balancer<br/>HTTPS, health checks"]
    LB --> A["Server A"]
    LB --> B["Server B"]
    LB -.->|"not healthy:<br/>gets nothing"| C["Server C"]
    A --> S[("Redis, database, S3")]
    B --> S
```

**How to read this diagram**

All the users only know one address, that of the load balancer. Read it from left to right.

1. **The load balancer** accepts the requests and distributes them among the servers.
2. **It regularly asks each server** whether it's healthy. Server C doesn't answer, so it gets nothing any more. That's the dotted arrow. The users don't notice anything.
3. **Servers A and B** share the same Redis and the same database. So it doesn't matter who gets which request.

It distributes requests, regularly checks whether the servers are healthy, takes over the encryption, and makes updates without interruption possible ([Deployment and releases](../../11_docker_and_cicd/topic_02_cicd_and_kubernetes/05_deployment_strategies.md)).

**Methods of distribution:**

- **Round robin**: in turn. Good if all requests take about the same time.
- **Least connections**: to the one with the fewest running requests. Better if they differ in length, so with LLMs.
- **Two random ones**: choose two at random and take the emptier one. Nearly as good, without knowing all of them.
- **By a key** (hash): the same customer always to the same server. For local caches, for example the prefix cache of a GPU.

Let's measure the difference with LLM-like requests, of which some take very long:

```python
import heapq
import random

def simulate(strategy, servers=8, places=4, rate=6.0, n=6000, seed=0):
    rng, now, waits = random.Random(seed), 0.0, []
    free = [[0.0] * places for _ in range(servers)]                         # when does each place become free?
    for i in range(n):
        now += rng.expovariate(rate)
        load = lambda s: sum(max(0.0, t - now) > 0 for t in free[s]) + sum(max(0.0, t - now) for t in free[s]) * 1e-6
        if strategy == "round robin": s = i % servers
        elif strategy == "random": s = rng.randrange(servers)
        elif strategy == "two random": s = min(rng.sample(range(servers), 2), key=load)
        else: s = min(range(servers), key=load)
        start = max(now, min(free[s]))
        free[s][free[s].index(min(free[s]))] = start + (rng.uniform(1, 4) if rng.random() < 0.9 else rng.uniform(15, 30))
        waits.append(start - now)
    waits.sort()
    return sum(w > 0 for w in waits) / n, waits[int(n * 0.95)], waits[int(n * 0.99)]

for strategy in ("random", "round robin", "two random", "least busy"):
    waiting, p95, p99 = simulate(strategy)
    print(f"{strategy:12} {waiting:4.0%} have to wait, p95 {p95:4.1f} s, p99 {p99:4.1f} s")
```

```text
random        72% have to wait, p95 32.3 s, p99 49.2 s
round robin   57% have to wait, p95 16.4 s, p99 24.6 s
two random    36% have to wait, p95  3.6 s, p99  6.6 s
least busy    20% have to wait, p95  3.1 s, p99  4.8 s
```

The same servers and the same load. Only the distribution differs.

**Streaming** requests need special attention: timeouts of the load balancer have to be longer than the longest answer (60 seconds is the usual default), and nothing may collect the answer in between ([async endpoints and streaming](../../05_fastapi/topic_03_ai_api_patterns/08_async_and_streaming.md)).

## 4. Why 90% utilisation is dangerous

Requests come irregularly. The fuller a server is, the more likely it is that a new one has to wait. This rises not evenly, but steeply:

```python
from math import factorial

def waiting_time(utilisation, places, service_seconds):
    """Erlang C: average waiting time with random arrivals."""
    a = utilisation * places
    top = a ** places / factorial(places) / (1 - utilisation)
    p_wait = top / (sum(a ** k / factorial(k) for k in range(places)) + top)
    return p_wait * service_seconds / (places * (1 - utilisation))

print("utilisation" + "".join(f"{u:>8.0%}" for u in (0.5, 0.7, 0.8, 0.9, 0.95, 0.99)))
for places in (4, 32):
    print(f"{places:2} places  " + "".join(f"{waiting_time(u, places, 4.0):7.1f}s" for u in (0.5, 0.7, 0.8, 0.9, 0.95, 0.99)))
```

```text
utilisation     50%     70%     80%     90%     95%     99%
 4 places      0.3s    1.4s    3.0s    7.9s   17.8s   97.8s
32 places      0.0s    0.0s    0.1s    0.6s    1.7s   11.7s
```

From 80% on, the curve goes up. That's why one plans for around 60 to 70% at the peak. And: a **large** common pool is much better than many small ones. 32 common places at 90% have less waiting than 4 at 80%.

```text
waiting time
  |                                            |
  |                                           /
  |                                          /
  |                                       _/
  |                                 ___--'
  |  _____________________-------'''
  +------------------|--------|------|-----|--> utilisation
                    50%      70%    90%   99%
         plan for this area  |      | one small peak is enough
```

**How to read this diagram**

To the right is how busy your server is, and upwards is how long a request has to wait.

1. **Up to 70 percent,** the curve is nearly flat. There's hardly any waiting.
2. **From 80 percent on,** it goes up.
3. **At 90 percent,** it's steep, and at 99 percent it shoots up.

Why? Requests don't come evenly. Sometimes there are five at once, and then nothing for a while. If there's a lot of room, this isn't noticeable. If the server is nearly full, each small peak makes a queue, and it hardly gets shorter again.

It's like on a road: at 70 percent the traffic flows, and at 95 percent it stands still, although there's theoretically still room.

So 90 percent isn't "well used". It's just before a traffic jam. Plan for 60 to 70 percent.

## 5. How many do I need?

**Little's law**: simultaneous requests = arrivals per second x duration in seconds.

```python
from math import ceil

def servers(per_second, seconds, places_per_server, target=0.7):
    at_once = per_second * seconds
    return at_once, max(2, ceil(at_once / (places_per_server * target)))

print("ordinary API, 0.05 s :", servers(100, 0.05, 40))
print("chat, 8 s, async     :", servers(100, 8, 1000))
print("chat, 8 s, 40 threads:", servers(100, 8, 40))
```

```text
ordinary API, 0.05 s : (5.0, 2)
chat, 8 s, async     : (800, 2)
chat, 8 s, 40 threads: (800, 29)
```

100 requests per second are nothing for an ordinary API: 5 at the same time. For chat, there are 800! With threads, you'd need 29 servers. With `async`, each one can hold thousands of waiting connections, because it's only waiting ([async and await](../../03_professional_python/topic_04_performance_and_data/12_async.md)). Two are enough.

But that only moves the problem: 800 simultaneous requests go to the **model provider**, who has a limit. In AI systems, it's usually this limit that's the bottleneck, and not your server. So: request a higher limit, distribute across regions, use a queue for everything that isn't urgent, and refuse politely.

## 6. Autoscaling

More servers when it gets full, fewer when it's quiet. The question is: by **which** number?

- **CPU**: right for calculating services. Useless for an LLM gateway that has 3% CPU at full load.
- **Simultaneous requests per server**: right for chat.
- **Length or age of the queue**: right for workers.

And it takes time: 1 to 3 minutes for a container, 5 to 15 for a GPU with a model. A sudden peak is over by then. So keep a reserve, scale by the clock if it's known (Monday, 9 a.m.), and take the surplus with a queue. Scale up quickly, scale down slowly, or it'll swing back and forth.

## 7. CDN

A **content delivery network** has servers in hundreds of cities. Static files (images, JavaScript, PDFs) are fetched there instead of from your server: 20 instead of 200 milliseconds, and no load for you.

For AI answers, it hardly helps: they're individual and are streamed. What does help: a server near the user terminates the encryption, and the rest goes over a fast network. And the location of the **model** matters most ([AWS Global Infrastructure: Regions, Availability Zones and Edge Locations](../../12_aws/topic_01_foundations_and_iam/01_global_infrastructure.md)).

## 8. Rate limits and load shedding

Without a limit, one customer with a loop brings everything to a standstill. So: a limit per customer ([API security and OWASP](../../10_auth_and_ai_security/topic_03_api_and_ai_security/09_api_security.md)), and an upper limit for the whole service. If it's full, a quick `503` with `Retry-After` is better than 60 seconds of waiting and then a timeout.

Whose request is refused first? Think about it beforehand: nightly jobs before free users before paying customers.

```mermaid
flowchart LR
    R["request"] --> A{"customer over<br/>their own limit?"}
    A -->|"yes"| X["429"]
    A -->|"no"| B{"whole service<br/>full?"}
    B -->|"no"| Y["process it"]
    B -->|"yes"| Z["503 with Retry-After<br/>1. nightly jobs, 2. free users,<br/>last: paying customers"]
```

**How to read this diagram**

There are two different questions here, and they're asked one after the other.

1. **Has this customer used up their own limit?** Then they get a 429. It's about them alone, and the service is fine.
2. **Is the whole service full?** If not, the request is processed.
3. **If yes,** somebody has to be turned away, although they've done nothing wrong. They get a 503 with a hint about when it's worth trying again.

Who's turned away first is determined beforehand: first the nightly jobs, because they have time. Then the free users. And last the paying customers.

If you haven't decided this, chance decides. Then the most important customer gets an error, while a nightly job goes on running undisturbed.

## How an AI Engineer uses this

Your chat service is going to be announced at the company's meeting: 5,000 people, and probably 1,500 will try it out in the first ten minutes.

You calculate: 1,500 people x 3 questions / 600 seconds = 7.5 per second. With 10 seconds each: 75 at the same time. Your two containers with `async` can hold that. But: 7.5 x 4,000 tokens x 60 = 1.8 million input tokens per minute. Your limit with the provider: 1 million.

What you do in the days before:

1. Request a higher limit, granted: 2 million.
2. Prompt caching: 2,500 of the 4,000 tokens are the same. With this provider, cache reads don't count towards the limit.
3. The five suggested questions on the start page are answered from the cache.
4. A setting: at over 80% of the limit, simple questions go to the small model ([Caching and model routing](../../06_llm_engineering/topic_03_llm_applications/09_caching_and_model_routing.md)).
5. Load test with 100 at the same time, against a stand-in for the model.
6. Four containers instead of two for this day.

In the meeting: a peak of 11 per second, p95 for the first token 1.4 seconds. 38% of the questions came from the start page. The load test had found the connection limit of the database three days earlier: 20 per container ([PostgreSQL from Python](../../04_sql_and_data/topic_02_postgres_for_applications/06_postgres_from_python.md)).

## Common mistakes

- State in the memory of the process.
- Scaling servers although the database or the provider is the bottleneck.
- Autoscaling by CPU for services that mostly wait.
- Timeouts of the load balancer shorter than the answer.
- Planning with averages instead of peaks.
- Only one instance of something important.

## Interview questions with answers

**Question 1: Your API has to cope with ten times the load. How do you proceed?**

**Answer:** First, I measure where the bottleneck is: CPU, database, connections or an external service. Then the cheap things: indexes, caching, fewer calls, async. If the API itself is full, I make it stateless and run several instances behind a load balancer, with autoscaling by simultaneous requests. Then the next bottleneck comes, mostly the database: read replicas, connection pool. What doesn't have to be immediate goes into a queue. For AI, I check the provider's limit first. And I confirm it with a load test, because the next bottleneck is rarely where one expects it.

**Why it matters:** "More servers" is the beginner's answer. Measuring first is the right one.

**Real example:** We had doubled the containers and nothing improved. The database had 100 connections and all were taken.

**Follow-up:** What's the limit of horizontal scaling? **Answer:** Shared state, so usually the writing database, and the coordination between the parts.

---

**Question 2: Which method of load balancing do you take for LLM requests?**

**Answer:** Not round robin, because the requests differ in length from one to thirty seconds. Least running requests, or two random ones, of which the emptier one is taken. For your own GPUs, I'd additionally pay attention to the prefix cache: requests with the same beginning to the same machine, as long as it isn't overloaded. In addition, long timeouts, no buffering for streaming, and health checks that really detect a hanging process.

**Why it matters:** Shows that you don't transfer rules from ordinary web services unchecked.

**Real example:** Just by changing the method, the p99 of the waiting time fell to a fraction in our simulation, with the same servers.

**Follow-up:** What are sticky sessions? **Answer:** A user always gets to the same server. Useful for caches, dangerous as a crutch for state in memory.

### More questions, short answers

1. **What does stateless mean?** Any server can answer any request.
2. **What's Little's law?** Simultaneous = arrival rate x duration.
3. **Which utilisation do you plan for?** 60 to 70% at the peak.
4. **What does a CDN bring for chat answers?** Little, because they're individual. It helps with static files.

## Quick revision

- More efficient, bigger, more, in this order.
- State in Redis, database, S3. Not in the process.
- Least busy instead of round robin for different durations.
- From 80% on, waiting times explode.
- With AI, the provider's limit is often the bottleneck.

## Quick self-check

1. 50 requests per second, each takes 6 seconds. How many are running at the same time?
2. Your chat gateway has 5% CPU and refuses requests. By what do you scale?
3. After a second container, half the users are suddenly logged out. Why?

<details>
<summary>Answers</summary>

1. 300.
2. By simultaneous requests or connections.
3. The session is in the memory of one process. It belongs into Redis or into a signed token.

</details>

## Resources

- [AWS: Elastic Load Balancing](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/what-is-load-balancing.html): the building block in the cloud
- [Google SRE book: handling overload](https://sre.google/sre-book/handling-overload/): how large services deal with it
- [Load balancing, explained visually](https://samwho.dev/load-balancing/): interactive pictures of the methods

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Building blocks.

**Previous:** [1: A method for design questions](01_design_method.md) · **Next:** [3: Databases at scale](03_databases_at_scale.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2015_system_design/topic_01_building_blocks/02_scaling_and_load_balancing.md)*
