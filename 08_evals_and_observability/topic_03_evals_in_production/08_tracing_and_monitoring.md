# 8: Tracing and monitoring

**[Topic 3: Evals in production](../README.md#topic-3-evals-in-production)** · **Sub-topic 8 of 9** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [7: Evals in CI](07_evals_in_ci.md) · **Next:** [9: A/B tests and user feedback](09_ab_tests_and_feedback.md)

---

## Overview

In production, you can't stop the program and look inside. You need recordings that you make beforehand. For AI applications, a normal log isn't enough, because one request consists of many steps: search, reranker, three calls to the model, two tools. A **trace** records all of these steps as a tree. **Monitoring** watches the numbers that result, and raises an alarm.

**After this sub-topic you can**

- explain trace, span and attributes
- record your own application, without a library and with OpenTelemetry
- use Langfuse and know the alternatives
- decide what to record and what not, because of personal data
- set up alarms that show real problems

**Why an AI Engineer needs it:** "Yesterday the assistant told a customer something wrong." With a trace, you see in one minute which document was at fault. Without one, you guess.

## 1. Trace and span

- A **span** is one step with a name, a beginning, an end, and details (**attributes**).
- Spans have a parent. So a tree arises.
- A **trace** is the whole tree for one request, with one ID.

```text
trace 7f3a                                                    3,412 ms   0.021 $
└─ answer_question                                            3,412 ms
   ├─ rewrite_question     claude-haiku-5-5   210 -> 24 tok     410 ms
   ├─ search               8 hits, best 0.61                     95 ms
   ├─ rerank               8 -> 4                               180 ms
   └─ generate             claude-opus-5-6  3,900 -> 210 tok  2,690 ms   stop: end_turn
```

At one glance: where the time goes, what the search found, what it cost. A small recorder shows how it works:

```python
import contextvars
import time
import uuid
from contextlib import contextmanager

current = contextvars.ContextVar("current", default=None)
SPANS = []

@contextmanager
def span(name: str, **attributes):
    parent = current.get()
    s = {"trace": parent["trace"] if parent else uuid.uuid4().hex[:8], "id": uuid.uuid4().hex[:8],
         "parent": parent["id"] if parent else None, "name": name, "attributes": attributes, "error": None}
    token, start = current.set(s), time.perf_counter()
    try:
        yield s
    except Exception as error:
        s["error"] = f"{type(error).__name__}: {error}"
        raise
    finally:
        s["ms"] = round((time.perf_counter() - start) * 1000)
        current.reset(token)
        SPANS.append(s)

with span("answer_question", user="u-17"):
    with span("search", query="vacation interns") as s:
        s["attributes"]["hits"] = ["leave#1", "leave#0"]
    with span("generate", model="claude-opus-5-6") as s:
        s["attributes"].update(input_tokens=812, output_tokens=64)

def show(parent=None, depth=0):
    for s in [s for s in SPANS if s["parent"] == parent]:
        print("  " * depth + s["name"], s["attributes"])
        show(s["id"], depth + 1)

show()
print(len({s["trace"] for s in SPANS}), "trace,", len(SPANS), "spans")
```

```text
answer_question {'user': 'u-17'}
  search {'query': 'vacation interns', 'hits': ['leave#1', 'leave#0']}
  generate {'model': 'claude-opus-5-6', 'input_tokens': 812, 'output_tokens': 64}
1 trace, 3 spans
```

`contextvars` remembers which span is open at the moment, also with `async` ([async and await](../../03_professional_python/topic_04_performance_and_data/12_async.md)). So the functions don't have to pass the trace on to each other. The large libraries work in exactly the same way.

**The same trace as a time line.** You see at a glance where the time goes:

```text
0 s          1 s          2 s          3 s
|------------ answer question -----------|      the whole trace
|-- search --|                                  span
             |-| rerank                         span
               |------- model call ------|      span: the longest one, begin here
```

**How to read this diagram**

The time is at the top, from 0 to 3 seconds. Each line is a section of work and is as long as its duration.

1. **The longest line** at the top is the **trace**: the whole request from beginning to end.
2. **Below it are the spans,** the single steps. First the search, then the reranking, then the call to the model.
3. **Each one begins where the previous one ends.** So they run one after the other. If two bars lay on top of each other, they'd be running at the same time.

Now you see at once where the time goes: the call to the model takes by far the longest. If you made the search twice as fast, the user would hardly notice.

So begin with the longest bar. And look for gaps between the bars. There, your program is doing something that nobody has written down.

## 2. OpenTelemetry, the common standard

**OpenTelemetry** (OTel) is the standard for this, with libraries for all languages. The advantage: you record once, and can send it to nearly every system: Grafana, Datadog, AWS X-Ray, Langfuse.

```shell
uv add opentelemetry-sdk opentelemetry-exporter-otlp-proto-http
```

```python
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

memory = InMemorySpanExporter()                                  # for real: OTLPSpanExporter() in a BatchSpanProcessor
provider = TracerProvider(resource=Resource.create({"service.name": "assistant", "service.version": "442532fe2c"}))
provider.add_span_processor(SimpleSpanProcessor(memory))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer("assistant")

with tracer.start_as_current_span("answer_question"):
    with tracer.start_as_current_span("chat claude-opus-5-6", kind=trace.SpanKind.CLIENT) as s:
        s.set_attributes({
            "gen_ai.operation.name": "chat", "gen_ai.provider.name": "anthropic",
            "gen_ai.request.model": "claude-opus-5-6", "gen_ai.usage.input_tokens": 812,
            "gen_ai.usage.output_tokens": 64, "gen_ai.response.finish_reasons": ["end_turn"]})

for s in memory.get_finished_spans():
    print(s.name, "| parent:", s.parent is not None, "|", dict(s.attributes or {}).get("gen_ai.usage.input_tokens"))
# chat claude-opus-5-6 | parent: True | 812
# answer_question | parent: False | None
```

The names `gen_ai...` aren't chosen freely. They come from the **semantic conventions** for generative AI, so that every tool recognises them. State in December 2026: these names are still marked as "in development" and have their own repository since the summer. So they can still change. Keep them in **one** place in your code.

You don't have to write everything by hand. For FastAPI, httpx, databases and the SDKs of the large providers, there are finished **instrumentations** that create the spans themselves.

## 3. Langfuse and the alternatives

General systems show times and errors well. For AI applications, you also want to read prompts, compare versions, give marks and create test cases from traces. For this, there are specialised tools:

| Tool | Special feature |
|---|---|
| **Langfuse** | Open source, can be run on your own servers, based on OpenTelemetry |
| **LangSmith** | From the makers of LangChain, closely connected with LangGraph |
| **Arize Phoenix** | Open source, strong with evaluations, runs in a notebook |
| **Braintrust** | Focus on evals and comparing experiments |
| **CloudWatch** | Already there if everything runs on AWS ([LLM Observability, Logging and Monitoring](../../12_aws/topic_08_monitoring_and_security/35_llm_observability_aws.md)) |

With Langfuse (version 5 of the Python library), a decorator is enough in the simplest case:

```python
import os
os.environ.setdefault("LANGFUSE_TRACING_ENABLED", "false")        # only so that this example runs without an account
os.environ.setdefault("LANGFUSE_PUBLIC_KEY", "pk-lf-example")     # for real: from the settings of your project
os.environ.setdefault("LANGFUSE_SECRET_KEY", "sk-lf-example")

from langfuse import get_client, observe, propagate_attributes

langfuse = get_client()

@observe()
def search(question: str) -> list[str]:
    return ["leave#1", "leave#0"]

@observe(as_type="generation", name="generate")
def generate(question: str, passages: list[str]) -> str:
    langfuse.update_current_generation(model="claude-opus-5-6", usage_details={"input": 812, "output": 64})
    return "Interns get 12 days [1]."

@observe()
def answer_question(question: str) -> str:
    return generate(question, search(question))

with propagate_attributes(user_id="u-17", session_id="chat-42", tags=["prod"], version="442532fe2c"):
    print(answer_question("How many days do interns get?"))       # Interns get 12 days [1].
langfuse.flush()                                                  # in short scripts, or the last spans are lost
```

Inputs, results, times and errors are recorded automatically. With `user_id` and `session_id`, you later find all conversations of a user, and with `version`, you compare before and after.

Choose one tool and begin. Because Langfuse, Phoenix and others are based on OpenTelemetry, changing later isn't a disaster.

## 4. What belongs in a trace

- **IDs:** trace, session, user (as an internal number, not an email).
- **Version:** the fingerprint of prompt, model and settings ([7: Evals in CI](07_evals_in_ci.md)).
- **For each call to a model:** model, tokens in, out and from the cache, duration, time to the first token, stop reason, costs.
- **For each search:** the question sent, IDs and scores of the hits.
- **For each tool:** arguments, result (shortened), error.
- **Afterwards:** feedback, marks from judges.

And the contents, that is, prompts and answers? They help the most with looking for mistakes, and they're the most delicate. Think about it consciously:

- Who may read them? A trace with contents contains everything that users write.
- Remove personal data before sending ([Personal data, budgets and audit logs](../../10_auth_and_ai_security/topic_03_api_and_ai_security/12_privacy_and_audit.md)).
- Delete after a fixed time, for example 30 days.
- For especially sensitive applications: only IDs and numbers, and contents only with consent.
- Never: passwords, keys, authorisation headers.

```python
import re

def safe(value: str, limit: int = 2000) -> str:
    value = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "<EMAIL>", value)
    value = re.sub(r"\b(sk|pk|ghp|AKIA)[-_A-Za-z0-9]{12,}", "<KEY>", value)
    return value if len(value) <= limit else value[:limit] + f"... ({len(value)} characters)"

print(safe("Write to priya@example.com, my key is sk-abcdefghijklmnop"))     # Write to <EMAIL>, my key is <KEY>
```

**Sampling:** with many requests, you don't record everything. A good rule: all errors, all with negative feedback, all that were especially slow or expensive, and in addition 5 to 10 percent at random. This decision is made at the **end** of the request, because only then do you know what happened (**tail sampling**). The numbers for costs and errors are counted for all, of course.

## 5. What to watch

| Area | Measure | Alarm, for example |
|---|---|---|
| Works | Error rate, refusals by the provider (429, 529) | More than 2 % in 10 minutes |
| Fast | p95 of the whole, time to the first token | p95 above 8 s for 15 minutes |
| Costs | Per request, per user, per day | Double the same hour last week |
| Quality | Share without a hit, thumbs down, judge on samples | Outside the usual range on two days |
| Behaviour | Steps per agent, cut-off answers (`max_tokens`), tool errors | Share of cut-offs above 1 % |

A good alarm is one after which somebody **does** something. If nobody reacts to it, delete it. For each alarm, there's a short text: what does it mean, where do I look first, how do I switch it off?

A fixed limit doesn't fit everywhere. At 3 in the morning, there are 5 requests per hour, and 2 bad ones make 40 percent. So demand a minimum number, and compare with the same time last week:

```python
def alarm(bad: int, total: int, usual_rate: float, minimum: int = 50) -> str | None:
    if total < minimum:
        return None                                       # too few to say anything
    rate = bad / total
    fluctuation = (usual_rate * (1 - usual_rate) / total) ** 0.5
    if rate > usual_rate + 3 * fluctuation and rate > 1.5 * usual_rate:
        return f"{rate:.1%} instead of {usual_rate:.1%}"
    return None

print(alarm(2, 5, 0.04), alarm(9, 200, 0.04), alarm(22, 200, 0.04))      # None None 11.0% instead of 4.0%
```

## 6. From a complaint to a repair

```mermaid
flowchart LR
    A["Complaint, thumbs down,<br/>alarm"] --> B["Open the trace"]
    B --> C{"First step<br/>that's wrong?"}
    C -->|"search"| D["Data, dividing, query"]
    C -->|"prompt"| E["Prompt, order"]
    C -->|"tool"| F["Description, error"]
    D & E & F --> G["Turn it into a case"]
    G --> H["Repair, run evals"]
    H --> I["Release, watch"]
```

**How to read this diagram**

A user complains. Read from left to right how this becomes a permanent improvement.

1. **The occasion:** a complaint, a thumbs down or an alarm.
2. **Open the trace** of exactly this answer. You see every step with its input and output.
3. **Look for the first step that's wrong.** Not the last one, because later mistakes are often only consequences.
4. **Depending on the step:** with the search, look at the data and the division. With the prompt, look at the instructions and the order. With a tool, look at its description and its errors.
5. **Turn it into a test case.** This is the step that people skip. With it, this mistake can't come back unnoticed.
6. **Repair it, run all the evals, release it** and keep an eye on it.

So that this works, the trace ID must be reachable for the user or for support, for example under the answer: "Report a problem (7f3a)". With an ID, a complaint is a matter of minutes. Without one, somebody looks through logs by time.

## How an AI Engineer uses this

On Monday morning, the dashboard shows: costs since Saturday have doubled, the number of requests is the same. There were no errors.

You compare the traces of Friday and Sunday. The number of tokens per call is the same, but cached tokens have fallen from 80 percent to 0. The version tells you: on Friday evening, a change was released. In it, somebody had added the current time to the system prompt, "so that the assistant knows what day it is". So the beginning of the prompt is different with every request, and the cache never fits ([Caching and model routing](../../06_llm_engineering/topic_03_llm_applications/09_caching_and_model_routing.md)).

You move the time to the end, and send it to the evals. After two hours, the costs are back to normal. You add an alarm: "share of tokens from the cache below 60 percent". Without the measure in the trace, this would have been noticed with the invoice at the end of the month.

## Common mistakes

- Only logging the final answer.
- `print` instead of structured data ([Environments, uv and logging](../../01_python_basics/topic_05_environments_and_debugging/18_environments_uv_logging.md)).
- Contents with personal data in a system that half the company can read.
- Recording that slows down or breaks the request. It has to run in the background, and its failure mustn't matter.
- 40 alarms per day.
- No version in the trace.
- Averages in the dashboard, and the p95 nowhere.

## Interview questions with answers

**Question 1: What would you record and monitor for an LLM application?**

**Answer:** For each request, a trace with a span for every step: search with IDs and scores, every call to the model with model, tokens, cache, duration, stop reason and costs, every tool with arguments and errors. In addition, user, session and version of the configuration. From this, I calculate error rate, p95 and time to the first token, costs per request, share without hits, refusals and feedback. A judge checks a sample. Contents are cleaned, and deleted after a fixed time. There are alarms only for things that somebody reacts to.

**Why it matters:** Classic monitoring doesn't notice when everything is running quickly and without errors, but the answers are wrong.

**Real example:** Error rate 0, waiting time normal, but the share of answers without a source rose from 6 to 31 percent. The nightly update of the index had deleted half of it.

**Follow-up:** How do you deal with personal data? **Answer:** Only internal IDs, cleaning before sending, restricted access, short storage, and for sensitive areas no contents at all.

---

**Question 2: Why OpenTelemetry and not directly the library of a tool?**

**Answer:** It's a common standard. The recording stays in the code, and where it's sent is configuration. Traces go across several services because the ID is passed on in the header, and AI steps appear next to database and HTTP calls. Many specialised tools accept it directly. The conventions for AI are still in development, so I keep the names in one place.

**Why it matters:** Whoever commits to one provider in a hundred places can't leave any more.

**Real example:** We sent the same spans to the company's Grafana and to Langfuse. The operating team saw times, and we saw prompts.

**Follow-up:** How does a trace get across the boundary of a service? **Answer:** With the header `traceparent`. The instrumentations for HTTP set and read it by themselves.

### More questions, short answers

1. **What's a span?** One step with a beginning, end, attributes and a parent.
2. **What's tail sampling?** Deciding only at the end whether a trace is kept, for example all with errors.
3. **What does `flush` do?** It sends the recordings that are still waiting before the program ends.
4. **What makes a good alarm?** Somebody has to act on it, and knows what to do.

## Quick revision

- Trace = tree of spans for one request.
- OpenTelemetry for the recording, a specialised tool for prompts and evals.
- IDs, version, tokens, cache, times, stop reason, hits.
- Contents: clean, protect, delete.
- Error rate, p95, costs, share without hits, feedback.
- Every serious trace becomes a case.

## Quick self-check

1. Everything is quick and without errors, but users complain. Which measures do you look at?
2. Why does the version belong in every trace?
3. The recording service fails. What should happen to the user's request?

<details>
<summary>Answers</summary>

1. Share without hits, refusals, feedback, judge on samples, and then individual traces.
2. So that you can compare before and after a change, and know which prompt gave a certain answer.
3. Nothing. Recording runs in the background, and its failure mustn't be noticeable.

</details>

## Resources

- [OpenTelemetry for Python](https://opentelemetry.io/docs/languages/python/): first steps
- [Langfuse documentation](https://langfuse.com/docs): tracing, evaluations, prompts
- [Google SRE book: monitoring](https://sre.google/sre-book/monitoring-distributed-systems/): what makes a good alarm

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Evals in production.

**Previous:** [7: Evals in CI](07_evals_in_ci.md) · **Next:** [9: A/B tests and user feedback](09_ab_tests_and_feedback.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2008_evals_and_observability/topic_03_evals_in_production/08_tracing_and_monitoring.md)*
