# 2: A good Dockerfile for an AI application

**[Topic 1: Docker](../README.md#topic-1-docker)** · **Sub-topic 2 of 6** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [1: Containers and images](01_docker_basics.md) · **Next:** [3: Docker Compose](03_docker_compose.md)

---

## Overview

A Dockerfile is the recipe for your image. A first version is ten lines long and works. But it's 2 GB in size, needs four minutes after each change, and runs as an administrator. In this sub-topic, you turn it into one that's fit for production, and you learn why every line is there.

**After this sub-topic you can**

- write a Dockerfile for a Python API with uv
- order the layers so that a rebuild takes seconds
- separate building and running (multi-stage)
- use secrets while building, without leaving them behind
- keep images with PyTorch and models under control

**Why an AI Engineer needs it:** AI images quickly become 5 to 15 GB, because of PyTorch, CUDA and models. Every gigabyte costs time with every start, exactly when a new container is urgently needed because of a rush.

## 1. The first version, and what's wrong with it

```dockerfile
FROM python:3.13
COPY . /app
WORKDIR /app
RUN pip install -r requirements.txt
ENV ANTHROPIC_API_KEY=sk-ant-...
CMD uvicorn app.main:app --host 0.0.0.0
```

Seven problems in six lines. Try to find them before you read on:

1. `python:3.13` brings compilers and tools along: about 1 GB. `slim` is enough: about 120 MB.
2. `COPY . /app` before installing: with **each** change of the code, all packages are installed again.
3. `COPY .` also takes along `.env`, `.git` and test data.
4. pip without a lock file: tomorrow, there may be other versions in it.
5. A secret in the image. Everybody who has the image can read it.
6. It runs as root.
7. `CMD` without square brackets starts a shell in between, so the program doesn't get the signal to stop.

## 2. How layers work

Each instruction creates a **layer**, and Docker keeps finished ones in the cache. If an instruction or a file it uses changes, this layer **and all the following ones** are built again.

```mermaid
flowchart TD
    A["FROM: changes every few months"] --> B["System packages: rarely"]
    B --> C["pyproject.toml + uv.lock: every week"]
    C --> D["Install packages: slow"]
    D --> E["COPY your code: every few minutes"]
    E --> F["CMD"]
```

**How to read this diagram**

Each line in the Dockerfile creates a layer, and Docker remembers each of them. From top to bottom, they change more and more often.

1. **`FROM` and system packages:** rarely.
2. **The list of your libraries:** perhaps once a week.
3. **Installing the packages:** this takes the longest, often several minutes.
4. **Your code:** every few minutes.
5. **`CMD`:** how it's started.

The rule for building: if a layer has changed, it **and all the ones below it** are built again. The ones above come from the cache.

If you change a line of code, only step 4 is built again, in seconds. If you copied your code **before** installing, all the packages would be installed again with each typing mistake you correct.

From this follows the most important rule: **at the top, what rarely changes, at the bottom, what often changes.**

A little model for understanding it:

```python
SECONDS = {"base": 5, "system": 20, "lock files": 1, "install packages": 90, "code": 1}

def build(order: list[str], changed: str) -> int:
    rebuild, total = False, 0
    for step in order:
        rebuild = rebuild or step == changed
        total += SECONDS[step] if rebuild else 0
    return total

bad = ["base", "system", "code", "lock files", "install packages"]
good = ["base", "system", "lock files", "install packages", "code"]
print("code changed:", build(bad, "code"), "s instead of", build(good, "code"), "s")
print("package added:", build(good, "lock files"), "s")
# code changed: 92 s instead of 1 s
# package added: 92 s
```

Twenty builds a day: half an hour of waiting, or 20 seconds.

## 3. The good version

```dockerfile
# syntax=docker/dockerfile:1
FROM python:3.13-slim AS builder
COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=0
WORKDIR /app

# 1. only the packages, from the lock file
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-dev --no-install-project

# 2. now the code
COPY src ./src
COPY README.md ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-dev --no-editable

FROM python:3.13-slim
RUN useradd --create-home --uid 10001 app
COPY --from=builder --chown=app:app /app/.venv /app/.venv
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1
USER 10001
WORKDIR /app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --start-period=20s \
    CMD ["python", "-c", "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/health', timeout=2)"]
CMD ["uvicorn", "chat_api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

The points in detail:

- **`python:3.13-slim`** is the same Python version with which you develop. If the two are different, a program can run on your computer and fail in the container.
- **Two stages.** In the `builder`, everything is that's needed for building. Only the finished `.venv` is taken over. uv, caches and source files stay behind.
- **`--locked`** installs exactly what's in `uv.lock`, and fails if it doesn't match `pyproject.toml` ([Environments, uv and logging](../../01_python_basics/topic_05_environments_and_debugging/18_environments_uv_logging.md)).
- **`--no-install-project`** in the first step: only the foreign packages. So a change in the code doesn't touch this layer.
- **`--no-editable`** in the second step installs your project into the `.venv`, so that the source folder isn't needed any more.
- **`--mount=type=cache`** keeps the downloads between builds, without them landing in the image.
- **`PYTHONUNBUFFERED=1`**: output appears immediately in the logs, and doesn't disappear in a crash.
- **`USER 10001`**: no root. Whoever breaks out of the program has few rights.
- **`CMD [...]`** in square brackets: Uvicorn is process number 1 and gets the signal to stop, so that running answers are finished ([5: Deployment and releases](../topic_02_cicd_and_kubernetes/05_deployment_strategies.md)).

Both stages have to use the same Python version and the same kind of Linux, because `.venv` refers to the Python installation.

```mermaid
flowchart LR
    subgraph B["stage 1: builder, thrown away"]
        U["uv, caches,<br/>compilers"] --> V[".venv"]
    end
    subgraph R["stage 2: what's delivered"]
        S["slim image"] --> F["finished image<br/>small, few weak points"]
        C["your code"] --> F
    end
    V -->|"COPY --from=builder"| F
```

**How to read this diagram**

The image is built in two stages, but only the second one is delivered.

1. **Stage 1, the builder:** here are uv, the caches and perhaps compilers. All of this is needed in order to create the `.venv`, but not in order to run the program.
2. **Stage 2 starts again from a slim, empty image.**
3. **`COPY --from=builder`** only fetches the finished `.venv` from the first stage.
4. **Your code** is added.

Everything else from stage 1 is thrown away. The result is much smaller, so it's faster on the server. And it's safer: a compiler that isn't there can't be used by an attacker.

It's like when you build something in a workshop: you deliver the finished device, and not the workshop.

## 4. `.dockerignore`

What isn't sent along can't get into the image by mistake:

```text
.git
.venv
__pycache__
.env
.env.*
!.env.example
*.ipynb
data/
models/
tests/
node_modules/
```

Also makes the build quicker: without it, Docker first copies 3 GB of `data/` each time.

## 5. Secrets while building

You need access to a private package source? The tempting ways leave traces: `ARG TOKEN` can be read with `docker history`, and `COPY .netrc` followed by `RUN rm .netrc` leaves the file in the earlier layer. The right way:

```dockerfile
RUN --mount=type=secret,id=index_token \
    UV_INDEX_PRIVATE_USERNAME=token UV_INDEX_PRIVATE_PASSWORD="$(cat /run/secrets/index_token)" \
    uv sync --locked --no-dev --no-install-project
```

```shell
docker build --secret "id=index_token,env=INDEX_TOKEN" -t chat-api:1.4.0 .
```

The secret is only visible during this one step. Secrets for **running** (model key, database) don't belong in the build at all, but come in as variables when starting.

## 6. Large AI images

**PyTorch.** The usual version for Linux brings CUDA along, several gigabytes. If your service computes on the CPU, for example for a small reranker, take the CPU version:

```text
# pyproject.toml
[tool.uv.sources]
torch = { index = "pytorch-cpu" }

[[tool.uv.index]]
name = "pytorch-cpu"
url = "https://download.pytorch.org/whl/cpu"
explicit = true
```

That often turns 7 GB into 1.5 GB. And ask yourself first whether you need PyTorch at all: whoever only calls APIs doesn't. Some packages pull it in without you noticing. `uv tree --invert --package torch` shows who.

**Models: in the image or not?**

| Way | Good | Bad |
|---|---|---|
| In the image | Starts without a network, version fixed | Huge image, each code change moves gigabytes |
| Load at the start (from S3 or a hub) | Small image | Slow start, dependent on the network |
| A shared drive (EFS, volume) | Loaded once, many containers | One more thing to operate |

Rule of thumb: up to around 500 MB in the image, in a layer of its own **before** the code. Larger from S3 or a drive. And large language models don't run in your API container at all, but in a server of their own ([Serving models with vLLM](../../14_fine_tuning_and_llmops/topic_02_llmops/06_serving_with_vllm.md)).

**Never load from the public hub without a fixed version** (`revision=`), or you'll have another model tomorrow.

**GPU:** base images from NVIDIA or PyTorch fit together with CUDA. The driver comes from the host, and the container only needs `--gpus all`.

## 7. Base images

| Image | Size, about | For |
|---|---|---|
| `python:3.13` | 1 GB | Building, if compilers are necessary |
| `python:3.13-slim` | 120 MB | The normal case |
| `python:3.13-alpine` | 50 MB | Better not: it uses another C library (musl), for which many AI packages have no finished files |
| Distroless, Chainguard and similar | 50 to 80 MB | High security, without a shell. Harder to examine |

If a package needs a system library:

```dockerfile
RUN apt-get update && apt-get install -y --no-install-recommends libpq5 poppler-utils \
    && rm -rf /var/lib/apt/lists/*
```

All in **one** `RUN`. If you delete in a later one, the files are still in the previous layer, and the image doesn't get any smaller.

## 8. Checking

| Command | What you check with it |
|---|---|
| `docker build -t chat-api:dev .` | Builds the image |
| `docker image ls chat-api` | How big is it? |
| `docker history chat-api:dev` | Which layer is how big? |
| `docker run --rm chat-api:dev id` | Which user is it? The answer should be `uid=10001` and not root |
| `docker run --rm --entrypoint sh chat-api:dev -c "ls -la /app; env"` | Is there something in it that doesn't belong there? |
| `docker scout cves chat-api:dev` | Are there known security holes? `trivy image chat-api:dev` does the same |

A small checker for your repositories, which finds the most frequent mistakes:

```python
import re

def lint(dockerfile: str) -> list[str]:
    lines = [l.strip() for l in dockerfile.replace("\\\n", " ").splitlines() if l.strip() and not l.strip().startswith("#")]
    text, found = "\n".join(lines), []
    if re.search(r"^FROM \S+:latest|^FROM [^:@\s]+$", text, re.M): found.append("base image without a fixed version")
    if not re.search(r"^USER (?!root|0)", text, re.M): found.append("runs as root")
    if re.search(r"^(ENV|ARG) \S*(KEY|TOKEN|PASSWORD|SECRET)", text, re.M | re.I): found.append("secret in ENV or ARG")
    if re.search(r"^CMD (?!\[)", text, re.M): found.append("CMD without square brackets")
    copy_all = next((i for i, l in enumerate(lines) if re.match(r"COPY \. ", l)), None)
    install = next((i for i, l in enumerate(lines) if re.search(r"pip install|uv sync", l)), None)
    if copy_all is not None and install is not None and copy_all < install: found.append("code copied before the packages")
    return found

first = """FROM python:3.13
COPY . /app
WORKDIR /app
RUN pip install -r requirements.txt
ENV ANTHROPIC_API_KEY=x
CMD uvicorn app.main:app --host 0.0.0.0"""
print("\n".join(lint(first)))
```

```text
runs as root
secret in ENV or ARG
CMD without square brackets
code copied before the packages
```

In practice, take **hadolint** for this, which knows many more rules.

**Processor type:** if you build on a Mac with an Apple chip, the image is for ARM. On a server with Intel or AMD, you then get `exec format error`. So: `docker build --platform linux/amd64`, or ARM servers (on AWS: Graviton, which are cheaper too).

## How an AI Engineer uses this

You take over a RAG API. The image has 9.4 GB, and a new container needs four minutes until it answers. With every rush, there are errors for four minutes.

`docker history` shows: 6.1 GB of PyTorch with CUDA, 1.3 GB of a reranker model in the same layer as the code, 700 MB of compilers, 400 MB of `.git` and notebooks. The service runs on machines without a GPU.

- PyTorch as the CPU version: minus 5.2 GB
- Multi-stage: minus 700 MB
- `.dockerignore`: minus 400 MB
- The reranker in a layer of its own before the code: stays the same size, but is hardly ever transferred again

Result: 3.1 GB, and with a code change, only 4 MB are transferred. The start takes 35 seconds. In the next step, you replace the reranker with an API, and PyTorch disappears completely: 260 MB, 6 seconds.

## Common mistakes

- `COPY . .` before installing the packages.
- No `.dockerignore`.
- Secrets in `ENV`, `ARG` or a deleted file.
- CUDA in an image for the CPU.
- Deleting in a later `RUN` and wondering about the size.
- Alpine for Python with numpy, and then hours of compiling.
- Different Python versions in the two stages.

## Interview questions with answers

**Question 1: How do you make a Docker image smaller and the build quicker?**

**Answer:** Quicker by order: first the lock files and packages, then the code, plus a cache for downloads. Smaller by multi-stage, a slim base image, a `.dockerignore`, and by checking what's really necessary. With AI projects, it's nearly always PyTorch with CUDA. If the service computes on the CPU, the CPU version saves several gigabytes. Before I change anything, I look at `docker history` to see which layer is large.

**Why it matters:** "First measure" distinguishes you from people who recite a list.

**Real example:** 9.4 GB became 260 MB. A new container is ready in 6 seconds instead of four minutes.

**Follow-up:** Where do you put a model of 4 GB? **Answer:** Not in the image. Into S3 with a fixed version, loaded at the start onto a fast disk, or a shared drive. If the service scales a lot, it gets its own model server.

---

**Question 2: What do you pay attention to for security in an image?**

**Answer:** No root, a small base image with few tools, a fixed version, no secrets in layers, and a scan for known holes in CI, regularly also for images that are already running. Secrets for the build only through `--mount=type=secret`. When running, additionally a read-only file system and no additional rights.

**Why it matters:** Images are copied on, and what's in them once stays in them.

**Real example:** In an old image, we found an `.npmrc` with a token in a layer in which it had supposedly been deleted.

**Follow-up:** Why isn't root in a container harmless? **Answer:** With a hole in the kernel or a wrongly mounted folder, you're also root on the host.

### More questions, short answers

1. **What does a multi-stage build do?** Separates tools for building from the finished image.
2. **Why does deleting in a later layer not save any space?** The earlier layer still contains the file.
3. **`CMD` in brackets or without?** With, so that the program gets the signals directly.
4. **What does `exec format error` mean?** The image was built for another type of processor.

## Quick revision

- Rarely changed at the top, code at the bottom.
- Lock files, install, code, install the project.
- Two stages, slim, no root, `CMD [...]`.
- `.dockerignore`, `--mount=type=secret`.
- PyTorch for the CPU, models not in the code layer.

## Quick self-check

1. You change one line in `main.py`. Which layers are built again in the good version?
2. Why is there `COPY pyproject.toml uv.lock ./` on its own?
3. A colleague writes `RUN rm .env` after `COPY . .`. Is the secret safe?

<details>
<summary>Answers</summary>

1. `COPY src`, the second `uv sync`, and in the final stage the copy of the `.venv`. Not the installation of the packages.
2. So that the layer with the packages only depends on these two files.
3. No, it's still in the previous layer.

</details>

## Resources

- [uv: using uv in Docker](https://docs.astral.sh/uv/guides/integration/docker/): the official recommendations
- [Docker: build best practices](https://docs.docker.com/build/building/best-practices/): layers, stages, secrets
- [hadolint](https://github.com/hadolint/hadolint): the checker for Dockerfiles

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Docker.

**Previous:** [1: Containers and images](01_docker_basics.md) · **Next:** [3: Docker Compose](03_docker_compose.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2011_docker_and_cicd/topic_01_docker/02_dockerfile_for_ai_apps.md)*
