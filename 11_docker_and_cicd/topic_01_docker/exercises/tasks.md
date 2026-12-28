# Exercises for Topic 1: Docker

[All topics](../../README.md)

**Sub-topics:** [1: Containers and images](../01_docker_basics.md) · [2: A good Dockerfile for an AI application](../02_dockerfile_for_ai_apps.md) · [3: Docker Compose](../03_docker_compose.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | Finding your way around containers | [1](../01_docker_basics.md) | [`ex1.md`](ex1.md) | to do |
| Exercise 2 | A Dockerfile fit for production | [2](../02_dockerfile_for_ai_apps.md) | [`Dockerfile`](Dockerfile), [`.dockerignore`](.dockerignore), [`ex2.md`](ex2.md) | to do |
| Exercise 3 | The image that's too large | [2](../02_dockerfile_for_ai_apps.md) | [`Dockerfile.before`](Dockerfile.before), [`Dockerfile.after`](Dockerfile.after), [`ex3.md`](ex3.md) | to do |
| Exercise 4 | Everything with one command | [3](../03_docker_compose.md) | [`compose.yaml`](compose.yaml), [`compose.test.yaml`](compose.test.yaml), [`README.md`](README.md) | to do |
| Bonus | Your own little container | [1](../01_docker_basics.md) | [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: Finding your way around containers

**File:** [`ex1.md`](ex1.md) · **Sub-topics:** [1](../01_docker_basics.md)

Get to know Docker by breaking things on purpose, and repairing them.

**The full task**

```text
1. Start PostgreSQL with pgvector in a container. Create a table, remove the container, start again:
   once without and once with a volume. What's the difference?
2. Provoke these six mistakes and write down the exact message and the cause:
   port already in use, program listens on 127.0.0.1, localhost instead of the container name,
   command not found (127), too little memory (137), wrong image name.
3. Look at a running container: processes, files, variables, network, memory. Which command each time?
4. How much space does Docker take up on your computer? Clean up, but without losing the database.
5. In ex1.md: your own cheat sheet with at most 20 commands.
```

**Hints**

- For 137: a Python program that fills a list, and `--memory 100m`.
- `docker inspect` shows everything. With `--format`, you only get the part that you want.

**Expected result**

- Six documented mistakes that you'll recognise immediately from now on.

---

## Exercise 2: A Dockerfile fit for production

**File:** [`Dockerfile`](Dockerfile), [`.dockerignore`](.dockerignore), [`ex2.md`](ex2.md) · **Sub-topics:** [2](../02_dockerfile_for_ai_apps.md)

Pack one of your FastAPI projects, first simply, then properly.

**The full task**

```text
1. Version 1: the simple Dockerfile from the notes. Measure: size, first build, build after a change of code.
2. Improve one point at a time, and measure each time: slim, .dockerignore, order, uv with a cache, two stages.
3. No root, a healthcheck, CMD with square brackets. Prove that streaming answers are finished with docker stop.
4. A build that needs a secret, without the secret being in the image. Prove it with docker history.
5. Scan for known holes with trivy or docker scout. Which ones can you repair?
6. In ex2.md: a table with size and duration after each step.
```

**Hints**

- `docker build --progress=plain --no-cache` shows the real duration of each step.
- For point 3, an endpoint that sends one word per second for 20 seconds helps.

**Expected result**

- Under 300 MB, and under 5 seconds after a change of code.

---

## Exercise 3: The image that's too large

**File:** [`Dockerfile.before`](Dockerfile.before), [`Dockerfile.after`](Dockerfile.after), [`ex3.md`](ex3.md) · **Sub-topics:** [2](../02_dockerfile_for_ai_apps.md)

Slim down an AI image with PyTorch and a model.

**The full task**

```text
1. Before: a service with sentence-transformers that computes embeddings. Install everything as in the simple guide.
2. Find the five largest layers and packages.
3. Take the CPU version of PyTorch. Measure size and duration of a request before and after.
4. The model: three versions (in the image, loaded at the start, on a volume). Measure the size, start time,
   and how much is transferred again after a change of code.
5. Can it do without PyTorch? Try an ONNX version, or an API.
6. In ex3.md: which way would you choose for 1, for 10 and for 100 containers?
```

**Hints**

- `docker run --rm IMAGE du -sh /app/.venv/lib/python3.14/site-packages/* | sort -h | tail`

**Expected result**

- At most half as large as before, with the same embeddings.

---

## Exercise 4: Everything with one command

**File:** [`compose.yaml`](compose.yaml), [`compose.test.yaml`](compose.test.yaml), [`README.md`](README.md) · **Sub-topics:** [3](../03_docker_compose.md)

Describe your RAG application so that a stranger can start it in five minutes.

**The full task**

```text
1. Services: api, worker, db with pgvector, redis, migrate. Healthchecks and the right order.
2. A service "seed" loads 20 sample documents, but only if the database is empty.
3. Without an API key, everything runs with a stand-in for the model.
4. Live updates during development. A profile "observe" with a tracing service.
5. compose.test.yaml: a database in memory, tests with one command, and everything is gone afterwards.
6. Let somebody who doesn't know the project follow the README. Watch without helping. Write down where they get stuck.
```

**Hints**

- Test with `docker compose down -v` before each attempt, or you're testing with old data.

**Expected result**

- On a fresh computer with Docker: clone, one command, an answer with a source.

---

## Bonus: Your own little container

**File:** [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) · **Sub-topics:** [1](../01_docker_basics.md)

Understand what Docker does in Linux by building it yourself in a small way.

**The full task**

```text
1. On Linux (or in WSL 2, or in a virtual machine).
2. Start a process with unshare in its own namespaces: PID, mount, network, hostname. What does it see?
3. Unpack an Alpine file system, and change into it with chroot or pivot_root.
4. Limit the memory with a cgroup, and let a program exceed it.
5. In bonus.md: which Docker option corresponds to which step? What does Docker do beyond it?
```

**Hints**

- `unshare --fork --pid --mount-proc bash` is a good beginning.
- Practise in a virtual machine, not on a computer with important data.

**Expected result**

- You can explain "a container is a process" with your own output.
