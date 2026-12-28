# Exercises for Topic 2: CI/CD and Kubernetes

[All topics](../../README.md)

**Sub-topics:** [4: CI with GitHub Actions](../04_github_actions.md) · [5: Deployment and releases](../05_deployment_strategies.md) · [6: Kubernetes concepts](../06_kubernetes_concepts.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | The first pipeline | [4](../04_github_actions.md) | [`.github/workflows/ci.yaml`](.github/workflows/ci.yaml), [`ex1.md`](ex1.md) | to do |
| Exercise 2 | From the merge to the server | [4](../04_github_actions.md), [5](../05_deployment_strategies.md) | [`.github/workflows/deploy.yaml`](.github/workflows/deploy.yaml), [`scripts/smoke_test.sh`](scripts/smoke_test.sh), [`ex2.md`](ex2.md) | to do |
| Exercise 3 | Rolling out a prompt | [5](../05_deployment_strategies.md) | [`rollout.py`](rollout.py), [`test_rollout.py`](test_rollout.py), [`ex3.md`](ex3.md) | to do |
| Exercise 4 | Kubernetes on your computer | [6](../06_kubernetes_concepts.md) | [`k8s/deployment.yaml`](k8s/deployment.yaml), [`k8s/service.yaml`](k8s/service.yaml), [`ex4.md`](ex4.md) | to do |
| Bonus | GitOps in miniature | [6](../06_kubernetes_concepts.md), [4](../04_github_actions.md) | [`reconcile.py`](reconcile.py), [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: The first pipeline

**File:** [`.github/workflows/ci.yaml`](.github/workflows/ci.yaml), [`ex1.md`](ex1.md) · **Sub-topics:** [4](../04_github_actions.md)

Give one of your projects an automatic check.

**The full task**

```text
1. With each pull request: format, ruff, mypy, tests with a real PostgreSQL as a service.
2. Smallest rights, timeout, cancel old runs, cache. Under 3 minutes in total.
3. Make the checks a condition for merging.
4. Open four pull requests with one mistake each: format, type, test, migration missing. Does it catch all four?
5. A workflow at night: check packages for known holes, and run the slow tests.
6. In ex1.md: duration per step, before and after the cache.
```

**Hints**

- Check the file locally with actionlint before you push. It saves many "fix ci" commits.

**Expected result**

- Four red pull requests with an understandable message, and one green one.

---

## Exercise 2: From the merge to the server

**File:** [`.github/workflows/deploy.yaml`](.github/workflows/deploy.yaml), [`scripts/smoke_test.sh`](scripts/smoke_test.sh), [`ex2.md`](ex2.md) · **Sub-topics:** [4](../04_github_actions.md), [5](../05_deployment_strategies.md)

Build a delivery that uses the same image everywhere.

**The full task**

```text
1. After a merge: build an image, tag it with the commit, push it to a registry (GHCR is free for public projects).
2. Pass on the digest, not the tag.
3. "staging": start the image in the runner with Compose, and ask three real questions (smoke test).
4. "production": an environment with an approval. For this exercise, a step that only prints is enough.
5. Going back: a workflow with a button that takes an older version as input.
6. Secure it: foreign actions pinned to commits, permissions per job, check with zizmor.
```

**Hints**

- An AWS account isn't needed here. The AWS version comes with the AWS subject.
- `workflow_dispatch` with `inputs` gives you the button.

**Expected result**

- From the merge to the approval: under 10 minutes. Going back: under 2 minutes.

---

## Exercise 3: Rolling out a prompt

**File:** [`rollout.py`](rollout.py), [`test_rollout.py`](test_rollout.py), [`ex3.md`](ex3.md) · **Sub-topics:** [5](../05_deployment_strategies.md)

Build a gradual rollout for prompts and models with an automatic way back.

**The full task**

```text
1. Configuration with stable, canary and percent. Stable distribution by user ID.
2. A simulation: 20,000 requests, each version with its own error rate, duration, feedback and costs.
3. Stages 1, 5, 25, 100%. Between them, the comparison with rules set beforehand: continue, wait, or back.
4. Four scenarios: equally good, clearly worse, only worse for Hindi, only more expensive.
   Does your rule find the third one?
5. How many requests does each stage need until a difference of 2 percentage points is certain? Compute it.
6. Tests: a user never changes back and forth, 0% is really 0, going back works within one request.
```

**Hints**

- For the third scenario, you have to compare per group.
- For point 5, look into the notes on metrics and statistics.

**Expected result**

- Three bad versions are stopped, at the latest at 5%, and the good one gets through.

---

## Exercise 4: Kubernetes on your computer

**File:** [`k8s/deployment.yaml`](k8s/deployment.yaml), [`k8s/service.yaml`](k8s/service.yaml), [`ex4.md`](ex4.md) · **Sub-topics:** [6](../06_kubernetes_concepts.md)

Run your API in a small cluster, and break it.

**The full task**

```text
1. A cluster with kind. Load your image into it.
2. A Deployment with 3 copies, a Service, ConfigMap, Secret, requests, memory limit and three probes.
3. Rolling update to a new version, while a script sends 20 requests per second. How many errors? Aim for 0.
4. Break it on purpose: wrong image, limit too small, wrong label, readiness fails, liveness too strict,
   request larger than the node. Write down status, command and cause.
5. Delete a pod, and stop a node. What happens, and how long does it take?
6. Go back with rollout undo.
```

**Hints**

- `kind load docker-image` brings a local image into the cluster.
- For 0 errors, you need readiness, preStop and a clean ending.

**Expected result**

- An update without a single error, and a table with six kinds of errors.

---

## Bonus: GitOps in miniature

**File:** [`reconcile.py`](reconcile.py), [`bonus.md`](bonus.md) · **Sub-topics:** [6](../06_kubernetes_concepts.md), [4](../04_github_actions.md)

Write your own small controller.

**The full task**

```text
1. A YAML file in a Git repository describes which containers should run: name, image, number, variables.
2. Your program compares it every 10 seconds with docker ps, and corrects the difference.
3. Containers get a hash of their description as a label, so that you recognise changes.
4. Update one after the other, and only continue when the new one is healthy. Otherwise, stop and report.
5. Kill containers at random. Does everything come back?
6. In bonus.md: what's missing compared with Kubernetes? Name at least eight things.
```

**Hints**

- The comparison is a function without side effects: desired and actual in, list of actions out. Test that one well.
- Only touch containers with your own label.

**Expected result**

- A `git push` changes the running containers, without anyone logging in anywhere.
