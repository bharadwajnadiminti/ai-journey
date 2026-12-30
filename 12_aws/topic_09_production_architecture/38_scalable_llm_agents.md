# 38: Scalable LLM Applications and AI Agent Deployment

**[Topic 9: Production AI architecture](../README.md#topic-9-production-ai-architecture)** · **Sub-topic 38 of 43** · [All topics](../README.md) · [Exercises for Topic 9](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [37: Enterprise RAG Architecture](37_enterprise_rag_architecture.md) · **Next:** [39: Multi-Tenant AI Applications and Asynchronous Processing](39_multitenancy_async.md)

---

## PART A: Topic Overview

### Works for 10, fails for 1,000

Your support agent works well. Ten colleagues have been testing it for weeks. Then it's released to all customers. On the first day, 1,000 people come at the same time. The answers take 40 seconds, then a minute, and then only error messages appear.

You look at the containers and expect them to be overloaded. But the processor is at 6 percent. The memory is almost empty. The database is bored. And yet nothing works.

What's going on? The containers aren't working. They're **waiting**. Each request occupies a place while the model writes. And the model doesn't answer faster just because you have more containers. On top of that, your quota at Bedrock is used up.

This is the special thing about scaling LLM applications: the usual means, "more servers", often doesn't help, because the bottleneck is somewhere else.

### The two parts of this topic

**Scalable LLM applications.** How do you build an application so that it grows with the number of users, and what do you do about the limits that you can't simply remove?

**Deploying agents.** An agent makes more demands than a simple chat. It works for minutes instead of seconds. It has a memory. It calls tools and sometimes even runs code. How do you put something like this into production?

### What you'll be able to do afterwards

You'll be able to calculate in advance how many users your application can handle and where it will stop first. You'll know what "stateless" means and why everything depends on it. And you'll be able to take a LangGraph agent, pack it into a container, and run it either on ECS or on AgentCore Runtime, knowing which of the two fits.

---

## PART B: Important Concepts, Explained One at a Time

### 1. Waiting isn't working

A normal web application calculates something, reads from a database, and is finished after 50 milliseconds. An LLM request takes 5 to 20 seconds, and for 99 percent of this time, your program does nothing except wait for the next word from the model.

This has a good side: one container can wait for hundreds of answers at the same time, because waiting costs almost no computing power. But only if it's programmed correctly.

If you write your endpoint in FastAPI with normal `def`, FastAPI uses a thread for each request. There are 40 of them by default. The 41st request has to wait until one becomes free, although your container has nothing to do. If you write it with `async def` and use an **asynchronous** library, a single process can handle hundreds of waiting requests.

But be careful, and this is a mistake that almost everybody makes once: `boto3` isn't asynchronous. If you call `bedrock.converse()` inside an `async def`, it blocks the **whole** process. For the duration of the answer, nobody else is served. Then it's even worse than before. Either you use normal `def`, or an asynchronous library such as `aioboto3`, or you move the call to a thread with `asyncio.to_thread`.

### 2. Calculate how much you need

There's a simple formula that tells you how many requests are running at the same time. It's called **Little's Law**:

```text
Requests at the same time = new requests per second × duration of one request in seconds
```

An example: 1,000 users are active. Each asks one question every 2 minutes. That's about 8 requests per second. One answer takes 12 seconds. So 8 × 12 = **about 100 requests are running at the same time**.

Now you can calculate everything else. If one container manages 50 at the same time, you need 2, and with a reserve, 3 or 4. And for the model: 8 requests per second are 480 per minute. With 6,000 tokens each, that's **2.9 million tokens per minute**. Compare this number with your quota at Bedrock. In most cases, this is where it gets tight, and not with the containers.

Do this calculation **before** the launch. It takes five minutes and prevents the bad first day from the beginning.

### 3. Where it stops first

If an LLM application grows, the limits usually appear in this order:

1. **The model quota.** Tokens per minute. Nothing works without the model, and it can't be bought instantly.
2. **Slow building blocks in the chain,** such as the reranker or a tool of another team.
3. **Connections to the database.** Each container opens several. With 100 containers, PostgreSQL quickly reaches its limit.
4. **Your own containers.** These are the easiest to scale, so you should think about them last.

A chain is only as strong as its weakest link. If you double the containers while the model quota remains the same, you've doubled your costs and not your performance.

### 4. Stateless: the condition for everything

Imagine your container remembers the conversation in a normal Python variable. The user sends the first message, and it lands in container A. The second lands in container B, which knows nothing about it. "Who are you?" asks the assistant.

A container is **stateless** if it doesn't remember anything between two requests. Everything that has to be kept is outside: the conversation in DynamoDB, files in S3, temporary data in Redis. Then it doesn't matter which container answers. You can add ten or remove five at any time, and if one crashes, nobody loses their conversation.

There's a quick test for this: stop any container in the middle of the day. If a user notices more than one interrupted answer, there's still something inside the container that doesn't belong there.

```mermaid
flowchart LR
    subgraph X["state in the container"]
        U1["question 2"] --> C2["container B:<br/>who are you?"]
        H1["conversation is in<br/>container A"]
    end
    subgraph Y["state outside"]
        U2["question 2"] --> D["any container"] --> S[("DynamoDB:<br/>history")]
    end
```

**How to read this diagram**

Compare the two boxes. In both, a user asks their second question.

1. **State in the container (left):** the first question landed in container A, and the conversation is stored there in a Python variable. The load balancer sends the second question to container B. It has never seen this user: "Who are you?"
2. **State outside (right):** the container stores nothing. With each question, it loads the conversation from DynamoDB. So it doesn't matter which one gets the question.

With the right version, you can add ten containers, remove five, or restart one in the middle of the day, and nobody notices.

**On your laptop, you never see this mistake**, because only one container is running there. It appears on the first day with two. The test: start two containers and restart one of them while you're chatting.

### 5. Scale by the right signal

Automatic scaling needs a measured value: "If X is above Y, start another container." Almost all instructions use the processor load. For LLM applications, that's the wrong value. With 100 waiting requests, the load is 6 percent, and the automatic system thinks that everything is fine.

The better value is the **number of requests running at the same time** per container. You've already built this in [29: Load balancing and scaling](../topic_06_containers_on_aws/29_load_balancing_scaling.md). If each container can handle 50, set the target at about 35. Then there's room left while the new one starts.

### 6. A controlled "no" is better than a chaotic "yes"

What should happen when more requests come than you can handle? If you accept everyone, everybody waits longer and longer. In the end, all of them get a timeout, and you've also paid for the model calls. That's the worst result.

A better way has three steps:

1. **A limited number of places** for calls to the model at the same time. For example, 50 per container.
2. **A short waiting list.** The next 20 wait for at most 5 seconds.
3. **Everybody beyond that gets an honest answer straight away:** "There's a lot going on at the moment. Please try again in a minute." Technically, this is status 429 or 503, with a `Retry-After` header.

This is called **backpressure** or load shedding. It feels wrong to turn users away. But in this way, you serve 90 percent well instead of 100 percent badly.

It also helps to distinguish by importance. If it gets tight, first switch off what nobody will miss, such as automatic suggestions, and keep the chat running.

```mermaid
flowchart LR
    R["request"] --> A{"one of the 50<br/>places free?"}
    A -->|"yes"| M["model answers"]
    A -->|"no"| B{"room on the<br/>waiting list of 20?"}
    B -->|"yes, at most 5 s"| A
    B -->|"no"| X["429 or 503 at once,<br/>with Retry-After"]
```

**How to read this diagram**

A request arrives, and the container has two questions for it.

1. **Is one of the 50 places free?** A place is a permission to call the model. If yes, the model answers.
2. **No: is there still room on the waiting list?** There are 20 places on it. Whoever waits there gets the next free place, but waits for at most 5 seconds. That's the arrow that leads back.
3. **No room there either:** an honest answer at once, 429 or 503. In the `Retry-After` header, it says when it's worth trying again.

Isn't it unfriendly to refuse somebody? Think of the other possibility: you accept everybody. Then all of them share the model, everything gets slower, and in the end all of them get a timeout. You've paid for the calls nevertheless. It's better that 70 are served well and the others know after a moment where they stand.

### 7. Shorter waiting without a faster model

Streaming is the most effective means and changes nothing about the total duration. The user sees the first word after one second and starts reading.

In addition, much can be done **at the same time**. Many applications work through steps one after the other that don't depend on each other: load the user profile, search in documents, look at recent orders. If each takes 300 milliseconds, that's 900 one after the other and 300 at the same time.

And some answers don't need to be generated at all. If 200 people ask the same thing on Monday morning, one stored answer is enough. But remember the rule from [25: Production RAG](../topic_05_vector_databases_and_rag/25_production_rag_aws.md): a stored answer may only go to people with the same rights.

### 8. What's different about agents

A simple chat makes one call to the model. An agent makes many, and you don't know in advance how many. This changes several things:

**Duration.** A task can take 3 minutes. A load balancer or an API Gateway might cut off the connection before that. So you need a way to work in the background ([39: Multi-tenancy and async work](39_multitenancy_async.md)).

**Consumption.** One agent request can use as many tokens as 20 chat questions. So calculate with **model calls** and not with users.

**State.** After step 6 of 10, the agent has already looked up data and perhaps sent an email. If the container crashes now, it mustn't start again from the beginning.

**Risk.** The agent does something. If it runs code that it wrote itself, this code must not be able to touch anything else.

**Unpredictability.** The same question leads to 3 steps today and 9 tomorrow. So you need limits for steps, time and money.

### 9. Checkpoints: saving after every step

LangGraph can save the state of an agent after every step. This is called a **checkpoint**, and the component that does it is a **checkpointer**. You know the principle from computer games: you don't start again at the beginning but from the last saved point.

For testing, there's `InMemorySaver`, which saves in the memory of the program. This must never go into production, because with it, your container isn't stateless any more. For production, there are versions that save to DynamoDB, PostgreSQL or AgentCore Memory.

This gives you three abilities at once. The conversation continues with the next message, even in a different container. After a crash, the agent carries on. And you can **pause** it: "Should I really cancel the contract?" The state is saved, the container is free for others, and when the person clicks tomorrow, it continues.

One thing remains your job. If the program crashes **during** a step, this step is carried out again. So tools that change something have to be idempotent, as you know from [36: Cost and resilience](../topic_08_monitoring_and_security/36_cost_resilience.md).

### 10. Where does an agent run?

You have three sensible options on AWS.

**ECS on Fargate.** Your agent is a normal container application. You know all of this from [27: ECS and Fargate](../topic_06_containers_on_aws/27_ecs_fargate.md). Many users share one container.

**AgentCore Runtime.** A runtime environment that AWS has built for agents. Each conversation gets its own small virtual machine, a **microVM**, with its own memory and its own files. After the end, it's destroyed. Your container needs exactly two endpoints, `/invocations` for the work and `/ping` for the health check. You don't have to take care of scaling, load balancers or servers.

**Lambda.** For short agents with few steps that are triggered by events. Durable functions can also pause for longer ([10: Lambda](../topic_03_serverless_applications/10_lambda.md)).

| | ECS on Fargate | AgentCore Runtime |
|---|---|---|
| Separation of users | Your code has to do it | One microVM per conversation |
| Duration of a conversation | Unlimited, but you have to handle interruptions | Up to 8 hours, idle for 15 minutes by default |
| Payment | For the running container, even when it's waiting | For the processor time and memory actually used |
| Waiting for the model | Costs the full price | No processor costs during this time |
| Scaling | You set it up | Automatic, down to zero |
| Control over the network, server and other containers | High | Less |

The row "waiting for the model" is more important than it looks. An agent waits most of the time. With Fargate, you pay for this. With AgentCore Runtime, you pay for the processor only while it's working, and for the memory it holds.

### 11. When does the separation of conversations matter?

If your agent only calls fixed tools, such as "read order", a shared container is fine. Your code decides what happens.

But if the agent **runs code**, stores files or controls a browser, it's different. A user could get it to write a program that reads the files of other users. In a shared container, these are only one folder away. In a separate microVM, there's nothing there to find.

As a rule: as soon as an agent runs something that it has thought up itself, it needs its own closed-off environment. AgentCore also offers **Code Interpreter** as a finished tool for this. The code then doesn't even run in your agent's environment but in a separate one.

### 12. New versions of an agent

With agents, a new version is more delicate than with a normal application. A changed sentence in the prompt can lead to the agent using a different tool.

There are three practices for this. **Test first** with a fixed set of tasks, where you don't only check the answer but also which tools were called. **Then move over slowly:** 5 percent of the users first, then 50, then all. **And keep the way back open.** With ECS, you do this using a canary deployment. In AgentCore, each change creates a new, unchangeable **version**, and an **endpoint** such as `prod` points to one of them. Going back means pointing the endpoint to the old version.

There's one trap to know: the automatically created `DEFAULT` endpoint always points to the **latest** version. If your application uses it, every upload goes live immediately. So create your own endpoint for production.

A second trap concerns running conversations. If you rename a tool while saved conversations still contain the old name, these can fail when they continue. So first add the new one, and only remove the old one when all old conversations have expired.

### 13. One agent or several?

It's tempting to build a team: a planner, a researcher, a writer, a reviewer. It looks good in a drawing. In practice, each additional agent costs time and tokens and creates misunderstandings when handing over.

Begin with **one** agent and good tools. Only split it if you have a real reason: if there are so many tools that it chooses the wrong ones (often from about 15 to 20), if parts need different rights, or if different teams are responsible for them. Often, a fixed workflow with one or two model calls is even better than an agent. If you know the steps in advance, you don't need anybody to plan them.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: A stateless application under load

```mermaid
flowchart TD
    U[1,000 users] --> LB[Load balancer]
    LB --> C1[Container 1<br/>50 places + waiting list]
    LB --> C2[Container 2<br/>50 places + waiting list]
    LB --> C3[Container 3<br/>50 places + waiting list]
    C1 --> S[(DynamoDB:<br/>conversations and checkpoints)]
    C2 --> S
    C3 --> S
    C1 --> B[Bedrock<br/>shared quota]
    C2 --> B
    C3 --> B
    C1 -. "requests at the same time" .-> AS[Automatic scaling]
    AS -. "starts another one" .-> LB
```

**How to read this diagram**

Read from top to bottom.

1. 1,000 users reach the load balancer, which distributes them to three containers.
2. The containers are all the same. Each has 50 places and a waiting list. Everything that has to be remembered is in **DynamoDB**, so they're interchangeable.
3. All three call **Bedrock**.
4. **The dotted arrows:** the containers report how many requests are open, and the automatic scaling starts another one if necessary.

You can add as many containers as you like. But look at where all the arrows end: at Bedrock, with **one** quota for everybody. 3 containers with 50 places are 150 requests at the same time. With 10 containers, it would be 500. Can your quota handle that? If not, more containers only produce more errors.

**Remember:** scaling moves the bottleneck. Always ask what comes behind it.

Official reference: [Capacity best practices for Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/scaling-throughput-best-practices.html)

### Diagram 2: An agent with its own microVM for each conversation

```mermaid
sequenceDiagram
    participant A as Your application
    participant R as AgentCore Runtime
    participant V as microVM for conversation 17
    participant M as Memory and tools

    A->>R: Message, session 17
    R->>V: Start (first message)
    V->>M: Load earlier state
    V-->>A: Answer
    A->>R: Next message, session 17
    R->>V: Same microVM, files still there
    V-->>A: Answer
    Note over V: 15 minutes without a message
    R->>V: Destroyed, memory wiped
    A->>R: Message next day, session 17
    R->>V: New microVM
    V->>M: Load the state again
```

**How to read this diagram**

Time runs from top to bottom. A **microVM** is a tiny closed-off computer. Each conversation gets its own.

1. The first message of conversation 17 arrives. A microVM is started, and the agent loads what it knows from outside.
2. The second message goes to the **same** microVM. Files that the agent has created are still there.
3. For 15 minutes, nothing comes. The microVM is destroyed, and its memory is wiped.
4. On the next day, the user carries on writing. A **new** microVM is started. It's empty.
5. That's why the agent loads its state from outside again.

The advantage is safety: two customers never share an environment, and nothing is left behind.

The consequence for your code: what isn't stored outside is gone after the break. The microVM is a workplace and not an archive.

Official reference: [How AgentCore Runtime works](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-how-it-works.html)

---

## PART D: AI Engineering Use Case

### The business problem

An online travel agency wants an agent that rebooks trips. It looks up the booking, searches for alternatives, calculates the price difference and carries out the rebooking after confirmation. On normal days, 2,000 customers use it. When there's a storm and flights are cancelled, **40,000 come within two hours**. And that's exactly when it has to work.

### The calculation

40,000 customers in 2 hours are 5.6 per second. One conversation has on average 4 messages, and for each one, the agent makes 3 model calls. So there are about **67 model calls per second**, or 4,000 per minute. With 4,000 tokens per call, that's **16 million tokens per minute**.

The team's quota was 2 million. So it was clear before the first line of code: without changes, the agent would fail at the moment it was needed most.

### Building it, decision by decision

**Decision 1: Reduce before enlarging.** Prompt caching for the long instructions and tool descriptions reduced the tokens that count towards the quota by more than half, because tokens read from the cache don't count towards it. The simple first step, "What does the customer want?", went to a small model with its own quota. After that, about 5 million were still needed.

**Decision 2: Request the quota early.** For the rest, they applied for a higher quota and used an inference profile over several regions. This took three weeks. During the storm, it would have been too late.

**Decision 3: An emergency mode.** If the load gets too high, the agent switches to a fixed workflow: the customer sees the three best alternatives as buttons. This doesn't need a model at all. For 70 percent of the customers, that's exactly what they want, even without a storm.

**Decision 4: Rebooking is idempotent.** Each rebooking gets an ID made up of the booking number and the chosen flight. If the step is repeated after a crash, the booking system recognises it and doesn't book a second time.

**Decision 5: ECS and not AgentCore.** The agent only calls fixed tools and doesn't run its own code. The team already had ECS, and the load was predictable enough. For a second project, in which an agent analyses customers' Excel files with code it writes itself, they chose AgentCore Runtime because of the separation.

### What happened during the first storm

The waiting list was full for 11 minutes. During this time, about 6 percent of the customers saw the note "There's a lot going on at the moment", with the buttons for the alternatives. Nobody was charged twice. The most interesting observation was a different one: the database of the booking system had been the bottleneck and not the model. The team had tested everything of its own under load, but not the system of the neighbouring team.

### What can go wrong

- **boto3 in `async def`.** It works perfectly with one user, and fails with ten.
- **Load tests without the real model.** A fake model that answers in 10 milliseconds tells you nothing. Let it wait for a realistic 10 seconds.
- **Agents without limits.** One gets caught in a loop and uses up the quota of all the others.
- **Too many agents.** Five agents talk to each other for 90 seconds in order to do what one call would have done.

---

## PART E: Integration with AI Engineering Technologies

### A limited number of places

This small class ensures that your container never starts more model calls at the same time than it can handle.

```python
# capacity.py
import asyncio
from contextlib import asynccontextmanager


class Busy(Exception):
    pass


class Slots:
    """Allows only a fixed number of model calls at once, with a short waiting list."""

    def __init__(self, at_once: int, waiting: int, max_wait: float):
        self._semaphore = asyncio.Semaphore(at_once)
        self._waiting = 0
        self._max_waiting = waiting
        self._max_wait = max_wait

    @asynccontextmanager
    async def slot(self):
        if self._semaphore.locked() and self._waiting >= self._max_waiting:
            raise Busy("The waiting list is full")
        self._waiting += 1
        try:
            await asyncio.wait_for(self._semaphore.acquire(), timeout=self._max_wait)
        except TimeoutError:
            raise Busy("Waited too long") from None
        finally:
            self._waiting -= 1
        try:
            yield
        finally:
            self._semaphore.release()
```

A **semaphore** is like a counter with a fixed number of free places. `acquire` takes one, and `release` gives it back. If none is free, the request waits.

There are two ways to be turned away. If the waiting list is already full, `Busy` comes **immediately**. If there was still room, but it takes longer than `max_wait`, it comes after this time. In the test with 2 places, 1 waiting position and 4 requests at the same time, exactly the expected thing happens:

```text
Request 4: The waiting list is full     (immediately)
Request 3: Waited too long              (after the limit)
Requests 1 and 2: ok
```

`finally` is indispensable here. If the model call fails, the place still has to be given back. Without it, you'd lose one place with every error, until none is left.

### FastAPI: asynchronous and with a polite refusal

```python
import asyncio

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from capacity import Busy, Slots

app = FastAPI()
slots = Slots(at_once=50, waiting=20, max_wait=5)


@app.exception_handler(Busy)
async def busy(request, error):
    return JSONResponse(
        {"message": "There's a lot going on at the moment. Please try again in a minute."},
        status_code=503,
        headers={"Retry-After": "60"},
    )


@app.post("/ask")
async def ask(question: Question, user_id: str):
    profile, passages, orders = await asyncio.gather(
        load_profile(user_id),
        search(question.text),
        recent_orders(user_id),
    )
    async with slots.slot():
        answer = await asyncio.to_thread(call_model, question.text, profile, passages, orders)
    return {"answer": answer}
```

`Question` is a Pydantic model with the field `text`. `load_profile`, `search` and `recent_orders` stand for three queries of your own, for example to DynamoDB, to the vector database and to the order system. They're written with `async def`. `call_model` is a normal function that calls Bedrock with `boto3`.

There are three things in here from [Part B](#part-b-important-concepts-explained-one-at-a-time):

**`asyncio.gather`** starts the three queries at the same time. You only wait for the slowest.

**`slots.slot()`** encloses only the model call and not the search. A place should only be occupied as long as it's really needed.

**`asyncio.to_thread`** moves the blocking `boto3` call into a thread of its own, so that the process remains free. But these threads are limited too. The default is the number of processors plus 4, and at most 32. With 50 places on a small container, you have to provide a larger pool at the start:

```python
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager


@asynccontextmanager
async def lifespan(app):
    asyncio.get_running_loop().set_default_executor(ThreadPoolExecutor(max_workers=60))
    yield


app = FastAPI(lifespan=lifespan)
```

And the connections of `boto3` are limited to 10 by default. If you want to have more calls at the same time, raise this with `Config(max_pool_connections=60)`. This is one of those details that nobody tells you and that cost you an afternoon.

### A LangGraph agent that's ready for AWS

This file contains the complete agent, including the interface that AgentCore Runtime expects. The same container also runs on ECS.

```python
# agent.py
import os

from fastapi import FastAPI, Header
from langchain_core.tools import tool
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition
from pydantic import BaseModel, Field


@tool
def order_status(order_id: str) -> str:
    """Returns the status of an order. The ID has the form A-1234."""
    if not order_id.startswith("A-"):
        return "Invalid order number. Ask the customer for the number in the form A-1234."
    return f"Order {order_id} was sent yesterday."


TOOLS = [order_status]


def build_graph(llm, checkpointer):
    llm_with_tools = llm.bind_tools(TOOLS)

    def think(state: MessagesState):
        return {"messages": [llm_with_tools.invoke(state["messages"])]}

    builder = StateGraph(MessagesState)
    builder.add_node("think", think)
    builder.add_node("tools", ToolNode(TOOLS))
    builder.add_edge(START, "think")
    builder.add_conditional_edges("think", tools_condition, {"tools": "tools", END: END})
    builder.add_edge("tools", "think")
    return builder.compile(checkpointer=checkpointer)


def create_app(graph) -> FastAPI:
    app = FastAPI()

    class Call(BaseModel):
        prompt: str = Field(min_length=1, max_length=8000)

    @app.get("/ping")
    def ping():
        return {"status": "Healthy"}

    @app.post("/invocations")
    def invocations(
        call: Call,
        session_id: str = Header(alias="X-Amzn-Bedrock-AgentCore-Runtime-Session-Id"),
    ):
        result = graph.invoke(
            {"messages": [("user", call.prompt)]},
            config={"configurable": {"thread_id": session_id}, "recursion_limit": 12},
        )
        return {"response": result["messages"][-1].text}

    return app


def production_app() -> FastAPI:
    from langchain_aws import ChatBedrockConverse
    from langgraph_checkpoint_aws import DynamoDBSaver

    region = os.environ["AWS_REGION"]
    llm = ChatBedrockConverse(model=os.environ["MODEL_ID"], max_tokens=800, region_name=region)
    memory = DynamoDBSaver(table_name=os.environ["CHECKPOINT_TABLE"], region_name=region)
    return create_app(build_graph(llm, memory))
```

**`build_graph`** receives the model and the checkpointer from outside. So in a test, you can insert a fake model and `InMemorySaver`, and in production the real ones. This is a small step with a big effect: the logic of your agent can be tested without AWS.

**The loop** goes from `think` to `tools` and back, until the model no longer wants to call a tool. You know it from [19: Bedrock Agents](../topic_04_bedrock/19_bedrock_agents.md). `recursion_limit: 12` is the emergency brake.

**`/ping` and `/invocations`** are the contract with AgentCore. The session ID arrives in a header. It becomes the `thread_id`, under which LangGraph saves the state. So each conversation finds its own past.

**The tool returns a helpful error message**, instead of crashing: "Ask the customer for the number in the form A-1234." The model reads this and can act sensibly. Error messages for agents are instructions.

Tested with a fake model, two messages in the same session give the following. The second one already knows the first:

```text
"my order"  -> Order A-1 was sent yesterday. | 3 messages
"thanks"    -> thanks | 5 messages
```

### Docker

```dockerfile
FROM python:3.13-slim
RUN useradd --create-home --uid 10001 app
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY capacity.py agent.py ./
USER app
EXPOSE 8080
CMD ["uvicorn", "--factory", "agent:production_app", "--host", "0.0.0.0", "--port", "8080"]
```

`--factory` tells uvicorn that `production_app` is a function that **creates** the application. So the connection to AWS is only made at the start and not when a test imports the file.

---

## PART F: Practical Implementation

> **Cost warning:** AgentCore Runtime is billed per second according to processor time and memory used. A small test costs cents. Costs arise if sessions remain open for a long time and hold a lot of memory. The model calls are added in both cases and are usually the larger part. A load test against the real Bedrock can quickly cost several dollars. Limit it.

### Step 1: The table for checkpoints

```shell
aws dynamodb create-table --table-name agent-checkpoints --attribute-definitions "AttributeName=PK,AttributeType=S" "AttributeName=SK,AttributeType=S" --key-schema "AttributeName=PK,KeyType=HASH" "AttributeName=SK,KeyType=RANGE" --billing-mode PAY_PER_REQUEST --profile learn
```

The checkpointer from the package `langgraph-checkpoint-aws` expects exactly these two field names. With the parameter `ttl_seconds`, you can have old conversations deleted automatically. For this, you also have to switch on TTL for the table for the field the package uses.

An entry in DynamoDB can have a maximum of 400 KB. Long conversations with large tool results can exceed that. For this case, the package can store large parts in S3 (`s3_offload_config`).

### Step 2: Build the image

AgentCore Runtime uses ARM processors by default. So build the image for this:

Save the address of your registry in a variable, because you need it several times:

**Windows (PowerShell):**

```powershell
$REGISTRY = "YOUR_ACCOUNT_ID.dkr.ecr.ap-south-1.amazonaws.com"
```

**Mac and Linux:**

```bash
REGISTRY=YOUR_ACCOUNT_ID.dkr.ecr.ap-south-1.amazonaws.com
```

Then create the repository, log in and build:

```shell
aws ecr create-repository --repository-name support-agent --profile learn
aws ecr get-login-password --profile learn | docker login --username AWS --password-stdin $REGISTRY
docker buildx build --platform linux/arm64 -t "$REGISTRY/support-agent:1.0.0" --push .
```

### Step 3: Test the contract locally

The container doesn't know your profile `learn`. So first put temporary login data into environment variables. They're only valid for a few hours:

**Windows (PowerShell):**

```powershell
aws configure export-credentials --profile learn --format powershell | Out-String | Invoke-Expression
```

**Mac and Linux:**

```bash
eval "$(aws configure export-credentials --profile learn --format env)"
```

`docker run -e NAME` without a value takes the value over from your terminal:

```shell
docker run --rm -p 8080:8080 -e AWS_REGION=ap-south-1 -e MODEL_ID=in.anthropic.claude-haiku-5-5 -e CHECKPOINT_TABLE=agent-checkpoints -e AWS_ACCESS_KEY_ID -e AWS_SECRET_ACCESS_KEY -e AWS_SESSION_TOKEN "$REGISTRY/support-agent:1.0.0"
```

Create a file called `prompt.json` with this content: `{"prompt": "Where is my order A-1234?"}`. Then open a second terminal. On Windows, write `curl.exe` instead of `curl`:

```shell
curl localhost:8080/ping
curl -X POST localhost:8080/invocations -H "Content-Type: application/json" -H "X-Amzn-Bedrock-AgentCore-Runtime-Session-Id: local-test-session-0000000000000001" -d "@prompt.json"
```

If both work, most problems on AWS are already ruled out. On a computer with an Intel or AMD processor, an ARM image runs slowly, but it runs if Docker's emulation is switched on.

### Step 4: The role of the agent

The role has to trust `bedrock-agentcore.amazonaws.com`. It needs these permissions:

| Permission | For what |
|---|---|
| `ecr:BatchGetImage`, `ecr:GetDownloadUrlForLayer`, `ecr:GetAuthorizationToken` | Fetch the image |
| `logs:CreateLogGroup`, `logs:CreateLogStream`, `logs:PutLogEvents` | Write logs |
| `bedrock:InvokeModel`, `bedrock:InvokeModelWithResponseStream` | Call your one model |
| `dynamodb:GetItem`, `PutItem`, `Query`, `BatchGetItem`, `BatchWriteItem` | Checkpoints, only for this table |

AWS lists the exact policy in the documentation for AgentCore Runtime permissions. Add only what your tools really need.

### Step 5: Create the runtime

```python
import boto3

control = boto3.client("bedrock-agentcore-control", region_name="ap-south-1")

runtime = control.create_agent_runtime(
    agentRuntimeName="support_agent",
    agentRuntimeArtifact={"containerConfiguration": {"containerUri": "YOUR_ACCOUNT_ID.dkr.ecr.ap-south-1.amazonaws.com/support-agent:1.0.0"}},
    roleArn=ROLE_ARN,
    networkConfiguration={"networkMode": "PUBLIC"},
    environmentVariables={
        "MODEL_ID": "in.anthropic.claude-haiku-5-5",
        "CHECKPOINT_TABLE": "agent-checkpoints",
        "AWS_REGION": "ap-south-1",
    },
    lifecycleConfiguration={"idleRuntimeSessionTimeout": 600, "maxLifetime": 7200},
)
print(runtime["agentRuntimeId"], runtime["agentRuntimeVersion"])
```

`ROLE_ARN` is the ARN of the role from step 4. The two values that are printed at the end are the ID and the version of your runtime. You need the ID in the next step as `RUNTIME_ID`. The answer also contains the ARN, `runtime["agentRuntimeArn"]`, which you need in step 7 as `RUNTIME_ARN`.

`PUBLIC` means that the agent can reach the internet. It doesn't mean that everybody can call it. Calls always need a permission. If your tools are in a private network, you use `VPC` with subnets and security groups.

`idleRuntimeSessionTimeout` ends a session after 10 minutes without a message. Short times save money, and thanks to the checkpoints, nothing is lost.

### Step 6: An endpoint for production

```python
control.create_agent_runtime_endpoint(
    agentRuntimeId=RUNTIME_ID,
    name="prod",
    agentRuntimeVersion="1",
)
```

For a new image, you call `update_agent_runtime`. This creates version 2. `prod` still points to version 1. You test version 2 through `DEFAULT`, and then you switch over:

```python
control.update_agent_runtime_endpoint(
    agentRuntimeId=RUNTIME_ID, endpointName="prod", agentRuntimeVersion="2"
)
```

If something's wrong, enter `"1"` again.

### Step 7: Call the agent from your application

```python
import json

import boto3

agentcore = boto3.client("bedrock-agentcore", region_name="ap-south-1")


def ask_agent(conversation_id: str, prompt: str) -> str:
    response = agentcore.invoke_agent_runtime(
        agentRuntimeArn=RUNTIME_ARN,
        qualifier="prod",
        runtimeSessionId=conversation_id,  # at least 33 characters, so a UUID fits
        contentType="application/json",
        payload=json.dumps({"prompt": prompt}).encode(),
    )
    return json.loads(response["response"].read())["response"]
```

Two notes on security. The conversation ID must be long and random, so that nobody can guess it. And your application has to check whether this conversation belongs to the signed-in user, **before** it calls the agent. Otherwise, somebody could continue another person's conversation.

### Step 8: Run it on ECS instead

The same image also runs on ECS (built for the processor type that you state in the task definition). The health check goes to `/ping`. Your application or the load balancer has to send the session header, because AgentCore isn't there to do it. Everything else is as in [27: ECS and Fargate](../topic_06_containers_on_aws/27_ecs_fargate.md) and [29: Load balancing and scaling](../topic_06_containers_on_aws/29_load_balancing_scaling.md).

### Step 9: The load test

Never test against real customers and never without a limit. A small script is enough for the beginning:

```python
import asyncio
import time

import httpx


async def user(client, number, results):
    start = time.perf_counter()
    try:
        response = await client.post("/ask", params={"user_id": f"test-{number}"},
                                     json={"text": "Where is my order?"})
        results.append((response.status_code, time.perf_counter() - start))
    except httpx.TimeoutException:
        results.append(("timeout", time.perf_counter() - start))


async def main(users: int):
    results = []
    limits = httpx.Limits(max_connections=users)
    async with httpx.AsyncClient(base_url="https://test.example.com", timeout=60, limits=limits) as client:
        await asyncio.gather(*(user(client, n, results) for n in range(users)))
    times = sorted(seconds for status, seconds in results if status == 200)
    print("ok:", len(times), "other:", len(results) - len(times))
    if times:
        print("p50:", round(times[len(times) // 2], 1), "p95:", round(times[int(len(times) * 0.95)], 1))


asyncio.run(main(users=50))
```

Begin with 10 users, then 50, then 100. Write down at which point the times get longer and which measured value moves first. This is your real limit. Use a small, cheap model for it, or a fake one with a realistic waiting time.

### Step 10: Errors you will see and what they mean

| Error | What it means | What to do |
|---|---|---|
| `Runtime initialization time exceeded` (status 424) | The container didn't answer on `/ping` within 120 seconds | Check address `0.0.0.0`, port 8080, processor type and long loading at the start |
| `exec format error` | Image built for the wrong processor | `--platform linux/arm64` |
| `ParamValidationError` for `runtimeSessionId` | ID shorter than 33 characters | Use a UUID |
| `GraphRecursionError` | The agent has reached the limit of steps | Look at the trace. Usually, a tool returns an unhelpful error |
| 503 only under load, processor idle | Places, threads or connections are used up | Check `at_once`, thread pool and `max_pool_connections` |
| The agent has forgotten the conversation | A different `thread_id`, or `InMemorySaver` in production | Check the session ID and the checkpointer |
| `ThrottlingException` | Model quota | Caching, smaller model, higher quota |

### Step 11: Cleanup

```shell
aws bedrock-agentcore-control delete-agent-runtime --agent-runtime-id YOUR_RUNTIME_ID --profile learn
aws dynamodb delete-table --table-name agent-checkpoints --profile learn
aws ecr delete-repository --repository-name support-agent --force --profile learn
```

Your own endpoints, such as `prod`, have to be deleted first, using `delete-agent-runtime-endpoint`.

### Development versus production

| | Development | Production |
|---|---|---|
| Checkpointer | `InMemorySaver` | DynamoDB, PostgreSQL or AgentCore Memory |
| Model in tests | Fake with fixed answers | Real, with a test set |
| Endpoint | `DEFAULT` | Your own, with a fixed version |
| Limits | Low | From the load test, with a reserve |
| Containers | One | At least two, scaled by requests at the same time |

---

## PART G: Interview Preparation

**Question 1: Your LLM application becomes slow with many users, but the processor load is only 5 percent. What's going on?**

**Answer:**
The application isn't calculating, it's waiting for the model. So the processor is the wrong measured value. I'd look at how many requests are running at the same time, whether all threads or connections are occupied, and whether Bedrock is throttling calls. A typical mistake is a blocking `boto3` call in an `async def`, which stops the whole process. I'd correct that, scale by the number of simultaneous requests, limit the places with a short waiting list, and calculate whether the model quota is sufficient at all.

**Why:**
This question comes up often, because it shows whether somebody has understood the difference from normal web applications.

**Real-world example:**
A team tripled its containers without any effect. The Bedrock quota had been reached the whole time.

**Possible follow-up question:**
How do you calculate how many containers you need?

**Follow-up answer:**
With Little's Law. New requests per second times the duration gives the number at the same time. With 8 per second and 12 seconds, that's about 100. If a container manages 50, I need 2 and take 3 or 4 as a reserve. In a load test, I check whether the 50 are realistic.

---

**Question 2: What does "stateless" mean, and why is it important?**

**Answer:**
A stateless container keeps nothing in its own memory that would still be needed after the request. Conversations, checkpoints and files are in external storage such as DynamoDB or S3. Because of this, each request can go to any container. I can scale up and down, install new versions without interruption, and a crash costs at most the running request. A cache in memory is all right as long as it's only for speed and the application also works without it.

**Why:**
It's the basis of every scalable architecture. The remark about the cache shows that you understand the principle and don't only recite it.

**Real-world example:**
An assistant lost the thread of the conversation at random. The conversation was in a Python dictionary, and the load balancer had switched the container.

**Possible follow-up question:**
Couldn't you simply always send a user to the same container?

**Follow-up answer:**
With sticky sessions, that works, but it only hides the problem. If the container disappears during scaling or a deployment, the conversation is gone. And the load becomes uneven. I'd only use it for improving a cache.

---

**Question 3: How do you put an AI agent into production?**

**Answer:**
I pack it into a container with a clear interface. The state goes into a checkpointer in DynamoDB, so that it continues after a crash or a pause. I set limits for steps, time and costs. Tools have their own permissions, check the user and are idempotent. Then I choose the environment: ECS if there are only fixed tools and we already use it, AgentCore Runtime if conversations need to be separated, for example because the agent runs code, or if the load varies a lot. Traces show every step. I release new versions with a test set, first to a small number of users, and with a quick way back.

**Why:**
An agent in a notebook is easy. The question is about everything that comes after that.

**Real-world example:**
A team started its agent with `InMemorySaver`. With every deployment, all running conversations were lost.

**Possible follow-up question:**
Why does AgentCore use a separate microVM for each conversation?

**Follow-up answer:**
Because agents are unpredictable and sometimes run code. In a shared environment, one conversation could reach the files or the memory of another. The microVM separates them at the hardware level and is destroyed afterwards. In addition, I only pay for the processor while it's actually working.

---

**Question 4: What do you do when more requests arrive than you can handle?**

**Answer:**
I decide it consciously instead of letting it happen. A limited number of calls run at the same time, a short waiting list catches small peaks, and everybody else immediately gets a friendly message with `Retry-After`. Before that, I switch off less important functions and offer a simplified mode, for example search results without a written answer. Tasks that nobody is waiting for go into a queue. In parallel, scaling starts. This way, most users have a good experience, instead of everybody having a bad one.

**Why:**
Many people only answer "scale up". But scaling takes minutes and doesn't help with an exhausted quota.

**Real-world example:**
During a storm, a travel agency served 94 percent of its customers normally and showed the others buttons with alternatives. A year earlier, the complete system had failed.

**Possible follow-up question:**
Why not simply put all requests into a queue?

**Follow-up answer:**
For a chat, that doesn't help. If the queue is ten minutes long, people have left, and I'm producing answers that nobody reads any more. Queues are good for tasks whose result is picked up later.

---

**Question 5: When would you use several agents instead of one?**

**Answer:**
Only for a concrete reason: too many tools, so that the agent chooses badly, different permissions that should be separated, parts that can run in parallel, or different teams that develop independently. Otherwise, I stay with one agent, because each handover costs time and tokens and information gets lost. If the steps are known in advance, I don't take an agent at all but a fixed workflow with individual model calls.

**Why:**
The interviewer checks whether you use complexity because it's necessary or because it's fashionable.

**Real-world example:**
A system of five agents took 90 seconds and cost 14 cents per request. A fixed workflow with two model calls achieved the same quality in 8 seconds for 1 cent.

**Possible follow-up question:**
How do several agents communicate with each other?

**Follow-up answer:**
In the simplest case, one main agent calls the others like tools. Across system boundaries, there's the open protocol A2A, which AgentCore supports as well. For tools, MCP is the standard. What's important is that the user's identity is passed along, so that the second agent doesn't suddenly act with more rights.

---

## PART H: Production Notes and Troubleshooting

### What to do in real projects

- Do the calculation from [Part B](#part-b-important-concepts-explained-one-at-a-time) before every launch, and write down the result.
- Request quotas weeks in advance.
- Include neighbouring systems in the load test. Announce it to those responsible beforehand.
- Measure for agents: steps per task, tools per task, success rate, costs per task.
- Build the simplified mode at the beginning and not during the incident.
- Keep the agent and its interface separate, so that you can change the environment later.
- Keep tool results small. An agent that receives 5,000 lines of JSON takes this along through all the following steps.

### Things that make agents faster

Usually, it's not the model but the number of rounds. Look at a trace and ask for each step: was it necessary? Give the agent a tool `order_overview`, which returns the order, delivery and invoice at once, instead of three individual ones. This turns three rounds into one. Load what's almost always needed beforehand, such as the customer's name and last orders. And allow several tools to be called at the same time if they don't depend on each other.

### When something doesn't work

| What you notice | What to check |
|---|---|
| Fast with 1 user, dreadful with 10 | Blocking calls in `async def` |
| Scaling starts far too late | Wrong measured value, or limit too high |
| After a deployment, conversations are missing | State in the container, wrong checkpointer |
| The agent does something twice | A step was repeated. Make the tool idempotent |
| Costs per conversation are rising with its length | The history grows. Summarise it |
| Occasionally, a conversation of another person appears | Stop immediately. Conversation IDs are being mixed up or not checked |
| New sessions start slowly | Large image, or models being loaded at the start |

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. LLM applications mostly wait. So the processor load is the wrong value for scaling.
2. Requests per second times duration gives the number at the same time. Calculate containers and tokens with it.
3. The model quota is usually the first limit, and it can't be raised in a hurry.
4. Containers have to be stateless. Conversations and checkpoints belong outside.
5. With an overload, a quick, friendly "no" is better than a long wait for everybody.
6. `boto3` blocks. Use it in `def` or in a separate thread, and raise the limits for threads and connections.
7. Agents need checkpoints, limits for steps, idempotent tools and slow releases.
8. ECS suits fixed tools and existing knowledge. AgentCore Runtime suits agents that run code or need separate conversations.

**What a real AI Engineer takes away:** scaling isn't a question of more servers but of arithmetic. Find the narrowest point first. Everything you improve elsewhere costs money and changes nothing.

---

### References

- [How AgentCore Runtime works](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-how-it-works.html)
- [HTTP protocol contract](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-http-protocol-contract.html)
- [Get started without the AgentCore CLI](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/getting-started-custom.html)
- [Amazon Bedrock AgentCore FAQs](https://aws.amazon.com/bedrock/agentcore/faqs/)
- [Amazon Bedrock AgentCore pricing](https://aws.amazon.com/bedrock/agentcore/pricing/)
- [Troubleshoot AgentCore Runtime start problems](https://repost.aws/knowledge-center/bedrock-troubleshoot-runtime)
- [Capacity best practices for Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/scaling-throughput-best-practices.html)

---

**Practise:** [the exercises for Topic 9](exercises/tasks.md) cover all the sub-topics of Production AI architecture.

**Previous:** [37: Enterprise RAG Architecture](37_enterprise_rag_architecture.md) · **Next:** [39: Multi-Tenant AI Applications and Asynchronous Processing](39_multitenancy_async.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_09_production_architecture/38_scalable_llm_agents.md)*
