# 1: Containers and images

**[Topic 1: Docker](../README.md#topic-1-docker)** · **Sub-topic 1 of 6** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [Personal data, budgets and audit logs (Authentication, authorisation and AI security)](../../10_auth_and_ai_security/topic_03_api_and_ai_security/12_privacy_and_audit.md) · **Next:** [2: A good Dockerfile for an AI application](02_dockerfile_for_ai_apps.md)

---

## Overview

"It works on my computer" is no help if it has to run on a server. **Docker** packs your program together with Python, all packages and system libraries into one unit that runs in the same way everywhere. In this sub-topic, you learn the terms, the commands for every day, and how to find out why a container doesn't do what it should.

**After this sub-topic you can**

- explain the difference between an image, a container and a virtual machine
- start, look into, stop and clean up containers
- connect a container with the outside through ports, volumes and variables
- say why data disappear and how to keep them
- find a mistake systematically

**Why an AI Engineer needs it:** nearly everything runs in containers: your API, vector databases, model servers, training jobs. On AWS, you hand in an image, and the platform does the rest ([Docker and Amazon ECR](../../12_aws/topic_06_containers_on_aws/26_docker_ecr.md), [Amazon ECS and AWS Fargate](../../12_aws/topic_06_containers_on_aws/27_ecs_fargate.md)).

## 1. The terms

```mermaid
flowchart LR
    D["Dockerfile<br/>(recipe)"] -->|"docker build"| I["Image<br/>(finished package)"]
    I -->|"docker push"| R["Registry<br/>(storage, for example ECR)"]
    R -->|"docker pull"| I2["Image on the server"]
    I2 -->|"docker run"| C1["Container 1"]
    I2 -->|"docker run"| C2["Container 2"]
```

**How to read this diagram**

Read it from left to right, from the text file to the running program.

1. **The Dockerfile** is a text file with instructions, a recipe.
2. **`docker build`** makes an image out of it. It contains your code, Python and all the libraries. It never changes after that.
3. **`docker push`** uploads it to a registry, a store for images.
4. **`docker pull`** fetches it from there to the server.
5. **`docker run`** starts a container from it. That's the running program. You can start as many as you like from one image.

If you know classes: the image is the class, and the containers are the objects.

Because the server gets the finished image and doesn't install anything itself, exactly what you tested is running there. "It works on my computer" is no longer an excuse.

- An **image** is a finished package that never changes. Compare it with a class, or with an installer.
- A **container** is a running copy of it. Compare it with an object. You can have ten from the same image.
- A **registry** is the place where images are stored: Docker Hub, GitHub Container Registry, Amazon ECR.
- A **Dockerfile** is the recipe for building the image ([2: A good Dockerfile for an AI application](02_dockerfile_for_ai_apps.md)).

**A container isn't a small virtual machine.** A virtual machine simulates a whole computer with its own operating system. A container is an ordinary process on the host's Linux kernel that has been put into a box: it sees its own files, its own network and its own process list. That's why it starts in less than a second and needs hardly any extra memory.

| | Virtual machine | Container |
|---|---|---|
| Own kernel | Yes | No, shares that of the host |
| Start | Up to minutes | Under a second |
| Size | Gigabytes | From about 10 MB |
| Separation | Very strong | Good, but weaker |

On Windows and macOS, Docker Desktop starts a small Linux machine in the background, in which the containers run.

## 2. The first container

```shell
docker run hello-world
docker run --rm -it python:3.14-slim python
docker run --rm python:3.14-slim python -c "import sys; print(sys.version)"
```

The first line downloads a tiny image and runs it. The second one gives you an interactive Python 3.14, although you have another version on your computer. The third one runs a single line of Python and is finished.

What do the options mean?

- `--rm`: remove the container when it's finished
- `-it`: interactive, with keyboard and terminal
- `python:3.14-slim`: name and **tag** of the image
- everything after it: the command that runs in it

A longer-running service in the background:

```shell
docker run -d --name db -p 5432:5432 -e POSTGRES_PASSWORD=dev -v pgdata:/var/lib/postgresql pgvector/pgvector:pg18
```

And this is how you work with it:

| Command | What it does |
|---|---|
| `docker ps` | Shows what's running |
| `docker logs -f db` | Follows the output |
| `docker exec -it db psql -U postgres` | Runs a command in the running container |
| `docker stop db` | Stops it |
| `docker rm db` | Removes it |

The `docker run` line gives you a PostgreSQL with pgvector ([JSONB and pgvector](../../04_sql_and_data/topic_02_postgres_for_applications/07_jsonb_and_pgvector.md)), without installing anything. (Up to version 17 of the image, the volume belongs to `/var/lib/postgresql/data`.)

## 3. Ports: from the outside in

A container has its own network. Without `-p`, nobody gets in from outside.

```text
-p 8080:8000
   |    |
   |    port in the container (on which your program listens)
   port on your computer
```

`curl localhost:8080` reaches port 8000 in the container.

**The most frequent mistake of beginners:** the program listens on `127.0.0.1`. In the container, that means "only for me in the container", and nothing gets through from outside. It has to listen on `0.0.0.0`:

```shell
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

By the way: `-p 5432:5432` opens the port to your whole network. For databases in development, `-p 127.0.0.1:5432:5432` is better.

```mermaid
flowchart LR
    U["you<br/>localhost:8080"] -->|"-p 8080:8000"| P["container<br/>port 8000"]
    P --> A["program listens on 0.0.0.0<br/>gets the request"]
    P -.->|"program listens on 127.0.0.1"| X["nobody answers"]
```

**How to read this diagram**

You open `localhost:8080` in your browser. Follow the request from left to right.

1. **`-p 8080:8000`** forwards it: from port 8080 on your computer to port 8000 in the container.
2. **Solid arrow:** the program in the container listens on `0.0.0.0`. That means "accept requests from everywhere". It gets the request.
3. **Dotted arrow:** the program only listens on `127.0.0.1`. In a container, this means "only from inside this container". The request comes from outside, and nobody answers.

This is one of the most common problems with the first container: in the log, everything looks fine, and yet the browser shows nothing. With Uvicorn, the solution is `--host 0.0.0.0`.

**Remember the order:** first outside, then inside.

## 4. Volumes: what remains

If you remove a container, everything that it has written is gone. That's intended: a container should be replaceable at any time. Data that should remain belong outside:

| Kind | Example | For what |
|---|---|---|
| **Named volume** | `-v pgdata:/var/lib/postgresql` | Data of databases. Docker manages the place |
| **Bind mount** | `-v ./src:/app/src` | Your code during development: changes are visible immediately |
| **Nothing** | | Everything that may be lost |

In production, containers preferably keep nothing at all: data are in the database, files in S3, sessions in Redis. Then you can replace or multiply each container at any time.

```mermaid
flowchart LR
    A["container 1"] -->|"writes"| V[("volume<br/>stays")]
    A -->|"writes"| F["its own files<br/>gone with the container"]
    B["container 2<br/>the new version"] -->|"finds the data again"| V
```

**How to read this diagram**

Container 1 writes data in two places. Look at what's left when it's replaced by container 2.

1. **Upper way, into the volume:** a volume is a storage area outside the container. It stays, even if the container is deleted.
2. **Lower way, into its own files:** these belong to the container. When it's gone, they're gone too.
3. **Container 2 is the new version.** It's connected to the same volume and finds the data there.

With every update, the old container is thrown away. So a database without a volume loses everything with the next update.

For your own API, ask it the other way round: does it store anything in its own files? If so, that belongs in a volume, in S3 or in a database. Then you can replace the container at any time.

## 5. Variables and settings

One image for all environments, and the settings come from outside:

```shell
docker run --rm -e LOG_LEVEL=debug --env-file .env -p 8000:8000 chat-api:1.4.0
```

So the image that you tested is **exactly the same** one that runs in production. Only the variables are different. Secrets never go into the image ([Managing secrets](../../10_auth_and_ai_security/topic_03_api_and_ai_security/10_secrets_management.md)).

## 6. Containers among themselves

Containers in the same network find each other by name:

```shell
docker network create chat
docker run -d --name db --network chat -e POSTGRES_PASSWORD=dev pgvector/pgvector:pg18
docker run --rm --network chat -e DATABASE_URL=postgresql://postgres:dev@db:5432/postgres chat-api:1.4.0
```

Look at the address: `@db:5432`, not `@localhost:5432`. **In a container, `localhost` is the container itself.** That's the second most frequent mistake. For several containers, take Compose, which does all this for you ([3: Docker Compose](03_docker_compose.md)).

If the container is supposed to reach something on your computer itself (for example a local model with Ollama), the address is `host.docker.internal`.

```mermaid
flowchart LR
    subgraph N["one network"]
        A["api"] -->|"db:5432 works"| D["db"]
        A -->|"localhost:5432"| S["api itself:<br/>no database here"]
    end
```

**How to read this diagram**

The box is a network in which two containers are running: `api` and `db`.

1. **`db:5432` works:** inside the network, the containers find each other by their names. `db` is an address there.
2. **`localhost:5432` doesn't work:** `localhost` always means "myself". From the point of view of the `api` container, that's the container itself, and no database is running there.

On your laptop, without Docker, `localhost` was right, because everything ran on the same computer. When you put it into containers, exactly this address has to change. So don't write it into the code, but read it from an environment variable such as `DATABASE_URL`.

If you see "connection refused" with `localhost` in the message, this is nearly always the reason.

## 7. Limits for memory and CPU

```shell
docker run --memory 512m --cpus 1 chat-api:1.4.0
```

Without limits, a container can take everything that the host has. If it exceeds its memory, the kernel ends it: **exit code 137**, "OOMKilled". With AI programs, that's a daily occurrence, because somebody loads a model of 2 GB into a container with 1 GB.

The codes that you should know:

```python
import signal

def explain(code: int) -> str:
    if code == 0:
        return "finished without an error"
    if code > 128:
        name = signal.Signals(code - 128).name
        hint = {"SIGKILL": "killed, usually too little memory", "SIGTERM": "asked to stop, for example docker stop",
                "SIGSEGV": "crash in a C library"}.get(name, "ended by a signal")
        return f"{name}: {hint}"
    return {125: "docker itself had an error", 126: "command not executable", 127: "command not found"}.get(code, "error in your program, see the logs")

for code in (0, 1, 127, 137, 139, 143):
    print(code, explain(code))
```

```text
0 finished without an error
1 error in your program, see the logs
127 command not found
137 SIGKILL: killed, usually too little memory
139 SIGSEGV: crash in a C library
143 SIGTERM: asked to stop, for example docker stop
```

## 8. Finding a mistake

"The container ends immediately." Go through it in this order:

| Command | What you find out |
|---|---|
| `docker ps -a` | Is it there, and with which exit code? |
| `docker logs chat` | What did it say last? |
| `docker inspect chat --format "{{.State.OOMKilled}} {{.State.ExitCode}}"` | Did it run out of memory, and with which exit code did it end? |
| `docker run --rm -it --entrypoint sh chat-api:1.4.0` | Look inside the image instead of starting the program |
| `docker exec -it chat sh` | Look inside the container that's running |
| `docker stats` | Memory and CPU, live |

In the container, you then check: are the files there (`ls -la /app`)? Are the variables set (`env | sort`)? Does the import work (`python -c "import app.main"`)? As which user (`id`)?

**A container lives exactly as long as its main process.** If the program ends, the container ends. That's not a mistake, but often misunderstood: `docker run -d python:3.14-slim` ends immediately, because nobody has anything to do in it.

**Cleaning up:** after a few weeks, Docker often takes up 50 GB:

| Command | What it does |
|---|---|
| `docker system df` | Shows what takes up space |
| `docker image prune` | Deletes images without a name |
| `docker system prune` | Deletes stopped containers, networks, unnamed images and the build cache |

`docker system prune --volumes` also deletes unused volumes, so perhaps your database. Look first.

## 9. Tags and digests

`python:3.14-slim` is a **tag**, so a name that can point to something new tomorrow. The **digest** is a fingerprint of the contents and never changes:

```text
python:latest              today 3.15, next year 3.16: never in production
python:3.14-slim           gets security updates, small differences possible
python:3.14.2-slim-trixie  more precise
python@sha256:9f8e...      exactly this image, always
```

For your own images, use the version or the Git commit: `chat-api:1.4.0`, `chat-api:git-3f9a1c2`. If something goes wrong in production, you then know exactly which code is running.

## How an AI Engineer uses this

You'd like to compare three vector databases for a project ([Vector databases](../../07_rag/topic_01_retrieval_basics/04_vector_databases.md)). Without Docker, it's a day of installing and a computer full of remnants. With Docker:

```shell
docker run -d --rm --name qdrant  -p 127.0.0.1:6333:6333 qdrant/qdrant
docker run -d --rm --name pg      -p 127.0.0.1:5432:5432 -e POSTGRES_PASSWORD=dev pgvector/pgvector:pg18
docker run -d --rm --name search  -p 127.0.0.1:9200:9200 -e discovery.type=single-node -e DISABLE_SECURITY_PLUGIN=true opensearchproject/opensearch:3
```

In five minutes, all three are running. Your comparison script talks to three ports. In the evening, `docker stop qdrant pg search`, and there's nothing left of it. The result table is in the repository, along with these three lines. Your colleague can repeat the measurement tomorrow with exactly the same versions, if you pin the tags.

## Common mistakes

- The program listens on `127.0.0.1` in the container.
- `localhost` as the address of another container.
- Important data without a volume.
- `latest` in production.
- Changing something with `docker exec` in the running container. After the next start, it's gone. Change the Dockerfile.
- Several programs in one container.
- `docker system prune --volumes` without looking.

## Interview questions with answers

**Question 1: What's the difference between a container and a virtual machine?**

**Answer:** A virtual machine simulates hardware and brings a complete operating system with its own kernel. A container is an isolated process on the kernel of the host, with its own view of files, network and processes, and with limits for CPU and memory. That makes containers small and quick to start, so that you can replace them all the time. The separation is weaker, because the kernel is shared. For foreign code, such as code that a model has written, I therefore take an additional layer, for example gVisor or small virtual machines such as Firecracker.

**Why it matters:** The basic question. The last sentence shows a good candidate.

**Real example:** AWS Fargate runs each task in its own small virtual machine, so that customers are separated.

**Follow-up:** What does a container use for isolation in Linux? **Answer:** Namespaces for the view and cgroups for the limits.

---

**Question 2: Your container runs, but you can't reach the API. How do you proceed?**

**Answer:** First: is it still running, `docker ps`, and what do the logs say? Then the port: was it published with `-p`, and in the right order? Then: does the program listen on `0.0.0.0` or only on `127.0.0.1`? I check with `docker exec` whether it answers inside. If it answers inside and not outside, it's the port or the address. If it doesn't answer inside, it's the program.

**Why it matters:** You're showing a method that halves the search area each time.

**Real example:** For a new colleague, it was `127.0.0.1` in the Uvicorn command. It works locally, so it's hard to spot.

**Follow-up:** The container ends with 137. **Answer:** It was killed, usually because of memory. I check `OOMKilled`, measure the actual need, and give it more, or load less at once.

### More questions, short answers

1. **Image or container?** Package or running copy.
2. **What happens to files in the container when it's removed?** They're gone, unless they're in a volume.
3. **How do two containers find each other?** By name in a common network.
4. **Why no `latest`?** It changes, and nobody knows what's running.

## Quick revision

```text
run -d --name x -p host:container -e KEY=v -v vol:/path image:tag
ps -a, logs -f, exec -it, inspect, stats, system df
```

- An image never changes. Containers are replaceable.
- `0.0.0.0` inside, name instead of `localhost` between containers.
- 137 = memory.

## Quick self-check

1. `-p 9000:8000`: which address do you open in the browser?
2. Your PostgreSQL container is gone, and so are the data. What was missing?
3. Why does `docker run -d ubuntu` end immediately?

<details>
<summary>Answers</summary>

1. `localhost:9000`.
2. A volume for the data directory.
3. The main process has nothing to do and ends. The container ends with it.

</details>

## Resources

- [Docker: get started](https://docs.docker.com/get-started/): the official introduction with exercises
- [Docker CLI reference](https://docs.docker.com/reference/cli/docker/): all commands
- [Play with Docker](https://labs.play-with-docker.com/): try it out in the browser without an installation

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Docker.

**Previous:** [Personal data, budgets and audit logs (Authentication, authorisation and AI security)](../../10_auth_and_ai_security/topic_03_api_and_ai_security/12_privacy_and_audit.md) · **Next:** [2: A good Dockerfile for an AI application](02_dockerfile_for_ai_apps.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2011_docker_and_cicd/topic_01_docker/01_docker_basics.md)*
