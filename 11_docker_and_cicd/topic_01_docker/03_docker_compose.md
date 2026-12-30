# 3: Docker Compose

**[Topic 1: Docker](../README.md#topic-1-docker)** · **Sub-topic 3 of 6** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [2: A good Dockerfile for an AI application](02_dockerfile_for_ai_apps.md) · **Next:** [4: CI with GitHub Actions](../topic_02_cicd_and_kubernetes/04_github_actions.md)

---

## Overview

Your AI application consists of several parts: API, worker, PostgreSQL, Redis, perhaps a tracing service. Starting each one by hand with a long command is tedious and prone to mistakes. **Docker Compose** describes everything in one file, and `docker compose up` starts it. A new colleague is ready to work in ten minutes instead of two days.

**After this sub-topic you can**

- describe an application with several services in one file
- make sure that the API waits until the database is ready
- develop with live updates
- keep different settings for development, tests and CI
- say where Compose ends and what comes after it

**Why an AI Engineer needs it:** RAG and agents always need several services. With Compose, you have the same environment locally, in tests and in CI. And whoever looks at your portfolio project can start it with one command.

## 1. The example

```mermaid
flowchart LR
    B["Browser"] -->|"8000"| A["api"]
    A --> P[("db: PostgreSQL + pgvector")]
    A --> R[("redis")]
    R -->|"jobs"| W["worker"]
    W --> P
    M["migrate<br/>(runs once)"] --> P
```

**How to read this diagram**

These are the five parts of a small AI application, all started with a single command. Follow the arrows.

1. **The browser** reaches the `api` on port 8000. It's the only part that can be reached from outside.
2. **The `api`** uses the database `db` and `redis`.
3. **Long jobs go through `redis`** to the `worker`. It works on them in the background, for example reading in documents.
4. **The worker writes its results** into the same database.
5. **`migrate`** runs once at the beginning, creates the tables, and then ends.

A stopped `migrate` is therefore not an error. That's how it's meant to be.

A new colleague only has to type `docker compose up` and has everything running, without installing PostgreSQL or Redis.

```yaml
# compose.yaml
name: chat

services:
  db:
    image: pgvector/pgvector:pg18
    environment:
      POSTGRES_USER: bot
      POSTGRES_PASSWORD: ${DB_PASSWORD:-dev}
      POSTGRES_DB: bot
    volumes:
      - pgdata:/var/lib/postgresql
    ports:
      - "127.0.0.1:5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U bot -d bot"]
      interval: 5s
      timeout: 3s
      retries: 10

  redis:
    image: redis:8-alpine
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      retries: 10

  migrate:
    build: .
    command: ["alembic", "upgrade", "head"]
    environment: &app-env
      DATABASE_URL: postgresql+psycopg://bot:${DB_PASSWORD:-dev}@db:5432/bot
      REDIS_URL: redis://redis:6379/0
      ANTHROPIC_API_KEY: ${ANTHROPIC_API_KEY:?please set it in .env}
    depends_on:
      db: {condition: service_healthy}

  api:
    build: .
    environment: *app-env
    ports:
      - "127.0.0.1:8000:8000"
    depends_on:
      migrate: {condition: service_completed_successfully}
      redis: {condition: service_healthy}
    develop:
      watch:
        - {action: sync+restart, path: ./src, target: /app/src}
        - {action: rebuild, path: ./uv.lock}

  worker:
    build: .
    command: ["arq", "chat_api.worker.WorkerSettings"]
    environment: *app-env
    depends_on:
      migrate: {condition: service_completed_successfully}
      redis: {condition: service_healthy}
    deploy:
      replicas: 2
      resources:
        limits: {memory: 512M}

volumes:
  pgdata:
```

## 2. Reading it line by line

- **`services`**: each part is a service. Its name is also its address: `db`, `redis`. Compose creates a network in which they find each other.
- **`image` or `build`**: finished image, or built from your Dockerfile.
- **`command`** replaces the `CMD` of the image. API, worker and migration use **the same image** with another command.
- **`${DB_PASSWORD:-dev}`**: from `.env` or the environment, otherwise `dev`. **`:?`** ends with the message if it's missing.
- **`&app-env` and `*app-env`**: a YAML anchor. Written once, used three times.
- **`ports`** only for what you want to reach from your computer. Redis has none: the services reach it through the internal network.
- **`volumes`** at the end: the named storage for the database.

## 3. Waiting until it's ready

"Started" isn't "ready". PostgreSQL needs a few seconds until it accepts connections. Without waiting, the API crashes at the first start, and at the second one it works, because by then the database is running. Such mistakes that come and go cost hours.

```text
condition: service_started                  the container is running (default, usually too early)
condition: service_healthy                  the healthcheck is successful
condition: service_completed_successfully   it ran through without an error (migrations)
```

You can calculate the order from the dependencies. This is what Compose does inside:

```python
from graphlib import TopologicalSorter

DEPENDS = {"db": [], "redis": [], "migrate": ["db"], "api": ["migrate", "redis"], "worker": ["migrate", "redis"]}
order = TopologicalSorter(DEPENDS)
order.prepare()
wave = 1
while order.is_active():
    ready = sorted(order.get_ready())
    print(f"wave {wave}: {', '.join(ready)}")
    order.done(*ready)
    wave += 1
# wave 1: db, redis
# wave 2: migrate
# wave 3: api, worker
```

Nevertheless, your program should be able to handle a database that's briefly gone. In production, there's no Compose that waits. Repeat the connection a few times with pauses ([Reliability and errors](../../06_llm_engineering/topic_03_llm_applications/08_reliability_and_errors.md)).

```mermaid
sequenceDiagram
    participant C as Compose
    participant D as db
    participant A as api
    C->>D: start
    C->>D: healthy? no
    C->>D: healthy? no
    C->>D: healthy? yes
    C->>A: now start
    A->>D: connect, works at once
```

**How to read this diagram**

Time runs from top to bottom. The `api` depends on the `db`.

1. **Compose starts the database.**
2. **It asks: are you healthy?** No. A database needs a few seconds until it accepts connections.
3. **It asks again,** at regular intervals, until the answer is yes.
4. **Only now does the `api` start,** and its first connection works immediately.

Without the healthcheck, Compose would only wait until the container has been **started**. The program inside isn't ready then. The `api` would try to connect, get an error and crash. With the second attempt it would perhaps work, and you'd have a mistake that only shows up sometimes.

In the Compose file, this is `condition: service_healthy`.

## 4. The commands for every day

| Command | What it does |
|---|---|
| `docker compose up -d` | Starts everything in the background |
| `docker compose up --watch` | Starts everything with live updates |
| `docker compose ps` | Shows the status, including `healthy` |
| `docker compose logs -f api worker` | Follows the logs of two services |
| `docker compose exec db psql -U bot` | Opens the database |
| `docker compose run --rm api pytest` | Runs a single command in a new container |
| `docker compose up -d --build api` | Rebuilds only the API |
| `docker compose down` | Removes everything, but the data remain |
| `docker compose down -v` | Removes everything, including the data |

`down -v` deletes the volumes. For a fresh start, that's exactly right. On a server with real data, it's a disaster.

## 5. Developing with live updates

Building the image again after each change would be tedious. There are three ways:

1. **Compose Watch** (as above): changes in `src` are copied into the container and it's restarted. A change in the lock file triggers a rebuild.
2. **A bind mount** plus `uvicorn --reload`: `volumes: ["./src:/app/src"]`. Simple, but slow on Windows and macOS with many files.
3. **Only the dependencies in containers**: database and Redis in Compose, and your API directly on your computer with `uv run`. Quickest, and the debugger works without detours ([Debugging](../../01_python_basics/topic_05_environments_and_debugging/19_debugging.md)).

Many teams use way 3 every day and way 1 before a pull request. For watch to work, the code must be in the image as source files (so not installed with `--no-editable`). For this, one adds a stage of its own for development in the Dockerfile, and selects it with `build: {context: ., target: dev}`.

## 6. Several environments

**Overrides:** `compose.override.yaml` is loaded automatically and adds to the main file. For other cases, you name the files:

```yaml
# compose.test.yaml
services:
  db:
    volumes: !reset []            # no permanent data
    tmpfs: [/var/lib/postgresql]  # in memory: quicker, and always empty
    ports: !reset []
  api:
    environment:
      ANTHROPIC_API_KEY: test
      ANTHROPIC_BASE_URL: http://fake-llm:8080
```

```shell
docker compose -f compose.yaml -f compose.test.yaml up -d --wait
docker compose config
```

The second line shows the finished, merged file. It's the first thing to look at with every puzzle.

**Profiles** for services that you don't always need:

```yaml
services:
  tracing:
    image: jaegertracing/jaeger:2.11.0
    profiles: ["observe"]
    ports: ["127.0.0.1:16686:16686"]
```

```shell
docker compose --profile observe up -d
```

## 7. Model servers in Compose

For a local model, for example for tests without API costs:

```yaml
services:
  llm:
    image: ollama/ollama
    volumes: ["models:/root/.ollama"]
    deploy:
      resources:
        reservations:
          devices:
            - {driver: nvidia, count: 1, capabilities: [gpu]}
```

Your API then only needs another address ([Open models](../../06_llm_engineering/topic_03_llm_applications/11_open_models.md)). The volume is important: otherwise, the model of several gigabytes is downloaded again each time. On a Mac, containers have no access to the graphics chip, so there Ollama runs better directly on the computer, reachable at `host.docker.internal:11434`.

## 8. In production?

Compose runs on **one** computer. For an internal tool with 20 users on one server, that's perfectly fine: `restart: unless-stopped`, backups, monitoring, done.

It ends when you need: several computers, automatic growth, updates without an interruption, or replacement when a machine fails. Then ECS ([Amazon ECS and AWS Fargate](../../12_aws/topic_06_containers_on_aws/27_ecs_fargate.md)) or Kubernetes ([6: Kubernetes concepts](../topic_02_cicd_and_kubernetes/06_kubernetes_concepts.md)) is next. Your images stay the same. Only the description around them changes.

## How an AI Engineer uses this

Your portfolio project is a RAG assistant ([RAG built without a framework](../../07_rag/topic_03_production_rag/08_rag_from_scratch.md)). A recruiter forwards it to a senior engineer, who has 15 minutes.

Without Compose, the README has 14 steps, and at step 6 (install pgvector), they give up. With Compose:

```text
## Start
1. cp .env.example .env     and enter your key (without a key: LLM=fake)
2. docker compose up
3. http://localhost:8000    20 sample documents are already loaded
```

You put in two extra details that are noticed. The service `seed` loads sample documents, so that there's something to see. And with `LLM=fake`, everything runs without a key, with prepared answers. The engineer has it running in three minutes, and the remaining twelve they look at your code.

## Common mistakes

- `localhost` instead of the service name in `DATABASE_URL`.
- `depends_on` without `condition`, and errors at the first start.
- `docker compose down -v` on the wrong computer.
- Passwords directly in the file.
- Opening the database port to the whole network.
- Images without a version, so that it looks different for everybody.
- Compose with several containers of the API and a fixed port: the second can't get it.

## Interview questions with answers

**Question 1: What do you use Docker Compose for, and what not for?**

**Answer:** For development, tests and small installations on one computer. One file describes all services, networks and volumes, and one command starts the same environment for everybody. In CI, I start the database with it for integration tests. I don't use it for systems that have to survive the failure of a machine or grow by themselves. There, I take ECS or Kubernetes, with the same images.

**Why it matters:** You know the limits of the tool.

**Real example:** For an internal assistant with 30 users, Compose has been running on one machine for a year. Kubernetes would have been more work than the assistant itself.

**Follow-up:** How do you do updates without an interruption there? **Answer:** Not completely. For internal tools, ten seconds are acceptable. If not, that's the moment for another platform.

---

**Question 2: The API crashes at the first start because the database isn't ready. What do you do?**

**Answer:** Two things. In Compose, a healthcheck for the database and `depends_on` with `service_healthy`, and migrations as a service of their own that has to run through first. And in the program, repeated connection attempts with pauses, because even in production, the database can be briefly unreachable. A `sleep 10` in the start command isn't a solution: sometimes too short, otherwise too long.

**Why it matters:** The second half shows that you think beyond your own computer.

**Real example:** Our CI failed in one of five runs until we replaced the `sleep 5` with a healthcheck.

**Follow-up:** Why migrations not in the start of the API? **Answer:** With several copies, they'd run at the same time and get in each other's way.

### More questions, short answers

1. **What's the address of service `db` for the API?** `db:5432`.
2. **What does `docker compose config` show?** The finished file with all variables and overrides.
3. **`down` or `down -v`?** `-v` also deletes the data.
4. **Why do the API and worker use the same image?** The same code, tested once. Only the command is different.

## Quick revision

```text
services, image/build, command, environment, ports, volumes, depends_on, healthcheck
up -d, ps, logs -f, exec, run --rm, down, config
```

- Service name = address.
- Ready isn't started: healthcheck.
- Only publish the ports that you need, on 127.0.0.1.
- One computer. Beyond that: ECS or Kubernetes.

## Quick self-check

1. Why does Redis in the example have no `ports`?
2. What does `${ANTHROPIC_API_KEY:?please set it in .env}` do?
3. The worker should run with 4 copies. What do you change?

<details>
<summary>Answers</summary>

1. Only the other services use it, through the internal network.
2. It stops with this message if the variable is missing.
3. `replicas: 4`, or `docker compose up -d --scale worker=4`.

</details>

## Resources

- [Compose file reference](https://docs.docker.com/reference/compose-file/): each key explained
- [Compose Watch](https://docs.docker.com/compose/how-tos/file-watch/): live updates
- [Awesome Compose](https://github.com/docker/awesome-compose): examples for many combinations

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Docker.

**Previous:** [2: A good Dockerfile for an AI application](02_dockerfile_for_ai_apps.md) · **Next:** [4: CI with GitHub Actions](../topic_02_cicd_and_kubernetes/04_github_actions.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2011_docker_and_cicd/topic_01_docker/03_docker_compose.md)*
