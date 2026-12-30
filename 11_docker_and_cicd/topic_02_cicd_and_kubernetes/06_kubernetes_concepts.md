# 6: Kubernetes concepts

**[Topic 2: CI/CD and Kubernetes](../README.md#topic-2-cicd-and-kubernetes)** · **Sub-topic 6 of 6** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [5: Deployment and releases](05_deployment_strategies.md) · **Next:** [Set up your AWS account (AWS for AI engineering)](../../12_aws/topic_01_foundations_and_iam/00_set_up_aws.md)

---

## Overview

**Kubernetes** (K8s for short) operates containers on many computers: it distributes them, restarts them, scales them and replaces them. As an AI Engineer, you don't have to be able to run a cluster. But you should understand the words, be able to read a description, and find a mistake, because in many companies, your services and nearly all model servers run on it.

**After this sub-topic you can**

- explain pods, deployments, services and the principle of the desired state
- read and write the YAML for an AI API
- set requests, limits, and probes sensibly
- find the reason why a pod doesn't run
- decide whether you need Kubernetes at all

**Why an AI Engineer needs it:** vLLM, Ray, Kubeflow and many vector databases are offered first for Kubernetes. In job advertisements, it's often listed as "nice to have", and in interviews, they ask about the concepts.

## 1. The principle: desired state

You don't say "start a container". You describe: "There should be three copies of this version." Kubernetes compares desired and actual continuously, and corrects the difference:

```python
def reconcile(desired: dict[str, int], actual: dict[str, int]) -> list[str]:
    actions = []
    for name in sorted(desired | actual):
        difference = desired.get(name, 0) - actual.get(name, 0)
        if difference:
            actions.append(f"{'start' if difference > 0 else 'stop'} {abs(difference)} x {name}")
    return actions

print(reconcile({"api": 3, "worker": 2}, {"api": 3, "worker": 2}))       # everything's fine
print(reconcile({"api": 3, "worker": 2}, {"api": 1, "worker": 2}))       # a machine has failed
print(reconcile({"api": 5, "worker": 0}, {"api": 3, "worker": 2}))       # you changed the description
```

```text
[]
['start 2 x api']
['start 2 x api', 'stop 2 x worker']
```

This loop is the whole idea. If a machine fails at night, nobody wakes up, because the difference is corrected automatically.

```mermaid
flowchart LR
    A["desired: 3 copies"] --> C{"compare,<br/>again and again"}
    B["actual: 2 copies,<br/>one has crashed"] --> C
    C -->|"different"| D["start one more"] --> B
    C -->|"the same"| E["nothing to do"]
```

**How to read this diagram**

You tell Kubernetes what you want to **have**, and not what it should **do**. The diamond is a loop that never stops.

1. **Desired:** 3 copies. This is in your file.
2. **Actual:** 2 copies, because one has crashed.
3. **Compare:** that's different, so one more is started. The arrow leads back to "actual".
4. **The next comparison:** 3 and 3, so nothing to do.

It happens the same way in every other case. If a whole server fails, copies are missing, and they're started somewhere else. If you change the 3 to a 5, two are missing. If you enter a new version, the old ones no longer fit and are replaced.

This also explains something that confuses beginners: if you delete a pod by hand, a new one appears immediately. To get rid of it, you have to change what's desired.

## 2. The most important objects

```mermaid
flowchart TD
    I["Gateway / Ingress<br/>chat.example.com"] --> S["Service<br/>fixed address, distributes"]
    S --> P1["Pod"]
    S --> P2["Pod"]
    S --> P3["Pod"]
    D["Deployment<br/>'3 copies of v1.4'"] -.-> P1
    D -.-> P2
    D -.-> P3
    C["ConfigMap, Secret"] -.-> P1
    H["HorizontalPodAutoscaler"] -.->|"3 to 20"| D
```

**How to read this diagram**

There are two groups of arrows. The solid ones show the way of a request, and the dotted ones show who looks after whom.

1. **The way of a request:** it comes in at the Ingress under your domain. The Service has a fixed address and distributes the requests to the pods.
2. **The pods** are where your program is running. They come and go, and each new one has a different address. That's why the Service is needed in front of them.
3. **The Deployment** makes sure that there are always 3 copies of version 1.4.
4. **ConfigMap and Secret** give the pods their settings and keys.
5. **The HorizontalPodAutoscaler** changes the number in the Deployment, between 3 and 20, depending on the load.

If something doesn't work, follow the solid arrows from top to bottom: does the domain lead to the right Service? Does the Service find any pods? Is the program running in the pod?

| Object | In simple words |
|---|---|
| **Pod** | The smallest unit: one container (sometimes with helpers). Comes and goes, with a new address each time |
| **Deployment** | "I'd like N copies of this version." Takes care of rolling updates |
| **Service** | A fixed name and address in front of changing pods |
| **Gateway, Ingress** | The way in from outside: domain, path, TLS |
| **ConfigMap, Secret** | Settings and secrets, as variables or files |
| **Job, CronJob** | Something that runs once or on a schedule, for example indexing |
| **StatefulSet** | For services with fixed storage, for example databases |
| **Namespace** | A department in the cluster: separate names, rights, limits |
| **Node** | A computer in the cluster |

About the way in: **Ingress** is the older object, and the widely used ingress-nginx was retired in March 2026. For new things, the **Gateway API** is recommended. Your platform team decides which one is used.

## 3. A description for an AI API

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: chat-api
  labels: {app: chat-api}
spec:
  replicas: 3
  selector:
    matchLabels: {app: chat-api}
  strategy:
    rollingUpdate: {maxSurge: 1, maxUnavailable: 0}
  template:
    metadata:
      labels: {app: chat-api}
    spec:
      terminationGracePeriodSeconds: 90
      securityContext: {runAsNonRoot: true, runAsUser: 10001}
      containers:
        - name: api
          image: 111122223333.dkr.ecr.ap-south-1.amazonaws.com/chat-api:1.4.0
          ports: [{containerPort: 8000}]
          envFrom:
            - configMapRef: {name: chat-config}
            - secretRef: {name: chat-secrets}
          resources:
            requests: {cpu: 250m, memory: 512Mi}
            limits: {memory: 1Gi}
          startupProbe:
            httpGet: {path: /health, port: 8000}
            periodSeconds: 2
            failureThreshold: 60
          readinessProbe:
            httpGet: {path: /ready, port: 8000}
            periodSeconds: 5
          livenessProbe:
            httpGet: {path: /health, port: 8000}
            periodSeconds: 10
          lifecycle:
            preStop: {sleep: {seconds: 10}}
---
apiVersion: v1
kind: Service
metadata:
  name: chat-api
spec:
  selector: {app: chat-api}
  ports: [{port: 80, targetPort: 8000}]
```

**Labels** hold everything together: the Service finds its pods through `app: chat-api`. If the label doesn't match, the Service exists, but nobody answers. That's one of the most frequent mistakes.

**`maxUnavailable: 0`**: during an update, there's never less than the full number. **`preStop` with sleep** gives the load balancer time to notice that this pod is leaving ([5](05_deployment_strategies.md#3-ending-properly)).

**A Kubernetes Secret is only encoded, not encrypted** (Base64). Whoever may read it has it. In practice, one gets the values from a real secret store, for example with the External Secrets Operator ([Managing secrets](../../10_auth_and_ai_security/topic_03_api_and_ai_security/10_secrets_management.md)).

## 4. Requests and limits

- **Request**: "I need this much." The scheduler looks for a node with that much free.
- **Limit**: "No more than this."

| | Exceeded | Recommendation |
|---|---|---|
| Memory | The pod is killed (`OOMKilled`, 137) | Always set a limit. Requests near the real need |
| CPU | It's slowed down | Set requests. Limits are often left out, because they create puzzling delays |
| GPU | Can't be shared simply | Whole ones: `nvidia.com/gpu: 1` |

Requests that are too high are the most frequent reason for an expensive, empty cluster:

```python
def nodes_needed(pods: int, request_gb: float, node_gb: float = 14) -> int:
    per_node = int(node_gb // request_gb)
    return -(-pods // per_node)

for request in (4, 1, 0.5):
    print(f"40 pods with a request of {request} GB: {nodes_needed(40, request)} nodes")
```

```text
40 pods with a request of 4 GB: 14 nodes
40 pods with a request of 1 GB: 3 nodes
40 pods with a request of 0.5 GB: 2 nodes
```

The pods really use 400 MB. Somebody wrote 4 GB "to be on the safe side", and pays for 11 machines that do nothing.

## 5. Three probes

- **startupProbe**: only applies at the start. While it's running, the others wait. Important if a model takes two minutes to load.
- **readinessProbe**: if it fails, no more requests come, but the pod lives on.
- **livenessProbe**: if it fails, the pod is restarted.

Without a startupProbe, the livenessProbe kills the pod before the model is loaded, again and again. In the display: `CrashLoopBackOff`, and nothing about it in your log.

```mermaid
flowchart LR
    A["pod starts"] --> S{"startupProbe<br/>finished loading?"}
    S -->|"yes"| R{"readinessProbe<br/>can it work now?"}
    S -->|"never"| K["restart"]
    R -->|"yes"| T["gets requests"]
    R -->|"no"| W["gets none,<br/>but lives on"]
    T --> L{"livenessProbe<br/>still alive?"}
    L -->|"no"| K
```

**How to read this diagram**

Kubernetes regularly asks your program three questions. Read it from left to right.

1. **`startupProbe`, finished loading?** If your program first has to load a large model, this can take minutes. Until the answer is yes, the other two aren't asked. If yes never comes, the pod is restarted.
2. **`readinessProbe`, can it work now?** If not, it gets no requests, but it isn't stopped. Example: the database can't be reached for a moment.
3. **`livenessProbe`, still alive?** If not, it's restarted. Example: the program is stuck.

The most dangerous mistake is to check the database in the livenessProbe. If the database fails for a minute, Kubernetes restarts **all** the pods, although nothing is wrong with them. A small disturbance turns into a complete outage. So the database belongs in the readinessProbe at most.

## 6. Scaling

The **HorizontalPodAutoscaler** (HPA) changes the number of copies:

```python
import math

def desired_replicas(current: int, metric: float, target: float, low: int = 3, high: int = 20) -> int:
    ratio = metric / target
    if abs(ratio - 1) <= 0.1:                    # within 10%: leave it alone
        return current
    return max(low, min(high, math.ceil(current * ratio)))

print(desired_replicas(4, metric=90, target=60), desired_replicas(4, metric=63, target=60), desired_replicas(4, metric=10, target=60))
# 6 4 3
```

**For AI APIs, CPU is the wrong measure.** Your server mostly waits for the model provider: CPU 5%, but 200 open connections. Better are open requests per pod or the length of the queue. For this, there's **KEDA**, which scales by queues and many other sources, even down to zero.

Below that, there's the scaling of the machines: if there's no room for pods, the **Cluster Autoscaler** or **Karpenter** adds nodes. That takes one to several minutes, and for GPUs longer, because the images are large.

## 7. Finding a mistake

| Command | What it does |
|---|---|
| `kubectl get pods` | Shows the status of all pods |
| `kubectl describe pod chat-api-7d9f-x2k4` | Shows the events at the end. The answer is usually here |
| `kubectl logs chat-api-7d9f-x2k4 --previous` | Shows the log of the predecessor that crashed |
| `kubectl get events --sort-by=.lastTimestamp` | Shows what happened last in the whole namespace |
| `kubectl exec -it chat-api-7d9f-x2k4 -- sh` | Opens a terminal in the running container |
| `kubectl port-forward svc/chat-api 8080:80` | Lets you test the service directly, without the way in |
| `kubectl rollout undo deployment/chat-api` | Goes back to the previous version |

| Status | Meaning | Where to look |
|---|---|---|
| `Pending` | No node fits | `describe`: too little CPU, memory or GPU? |
| `ImagePullBackOff` | The image can't be loaded | Typing mistake, or rights for the registry |
| `CrashLoopBackOff` | It starts and crashes, again and again | `logs --previous`, probes |
| `OOMKilled` | Too little memory | Limit, or the program |
| `Running`, but not `Ready` | Readiness fails | What does `/ready` check? |
| All green, nobody answers | Labels of the Service don't match | `kubectl get endpointslices` |

## 8. Helm, Kustomize, GitOps

YAML for three environments isn't copied by hand. **Kustomize** (built into kubectl) takes a base and changes details. **Helm** is a package manager with templates: `helm install` for finished software. With **GitOps** (Argo CD, Flux), the desired state is in Git, and a program in the cluster fetches it. Nobody runs `kubectl apply` by hand any more, and each change is a pull request.

## 9. AI on Kubernetes

- **GPU nodes** are expensive, so they get a **taint**: only pods that expressly tolerate it go there. Otherwise, your little API occupies a GPU machine.
- **Model servers** such as vLLM run as a Deployment with a GPU ([Serving models with vLLM](../../14_fine_tuning_and_llmops/topic_02_llmops/06_serving_with_vllm.md)). There are special layers for this, for example KServe or llm-d, which distribute requests in such a way that the cache of the model is used.
- **Training** needs several pods at the same time or none. For this, there are schedulers such as **Kueue**.
- **Dynamic Resource Allocation** (DRA) is the newer way of requesting GPUs more precisely than "one whole one".

## 10. Do you need it?

| Situation | Take |
|---|---|
| One server, internal tool | Compose ([3: Docker Compose](../topic_01_docker/03_docker_compose.md)) |
| A few services on AWS, small team | ECS with Fargate ([Amazon ECS and AWS Fargate](../../12_aws/topic_06_containers_on_aws/27_ecs_fargate.md)) |
| Tasks that run rarely | Lambda ([AWS Lambda](../../12_aws/topic_03_serverless_applications/10_lambda.md)) |
| Many teams, own GPUs, several clouds, a platform team | Kubernetes ([Amazon EKS](../../12_aws/topic_06_containers_on_aws/28_eks.md)) |

Kubernetes solves the problems of companies with many services. It brings along its own: updates several times a year, networks, rights, monitoring. As a rule of thumb: if nobody in the team would operate it as a main task, take something managed.

## How an AI Engineer uses this

Your company uses EKS. You hand in the image and a description. After the deployment: `CrashLoopBackOff`. In the log of your app: nothing, it just ends in the middle of loading.

You go through it: in `kubectl describe pod`, the events say "Liveness probe failed: connection refused", and after that "Container will be restarted". Your service loads a reranker of 1.3 GB at the start, which takes 70 seconds. The livenessProbe gives up after 30.

The solution: a `startupProbe` that allows two minutes. A second look at `describe` shows "OOMKilled" from an earlier attempt: the memory briefly rises to 2.6 GB during loading, and the limit was 2 GB.

After ten minutes, it's running. The platform team only has to look at your pull request, instead of searching themselves. This is the level that's expected of an AI Engineer.

## Common mistakes

- No requests: the scheduler distributes blindly.
- Liveness without a startupProbe with slow starts.
- Labels of Service and pods don't match.
- `kubectl edit` in production. With the next deployment, it's gone.
- Scaling by CPU when the service only waits.
- Thinking Secrets are encrypted.
- Kubernetes for one service with 50 users.

## Interview questions with answers

**Question 1: Explain a pod, deployment and service.**

**Answer:** A pod is the smallest unit, usually one container, and it's replaceable: a new one has a new address. A deployment describes how many copies of which version should exist, replaces failed ones, and rolls out new versions gradually. A service gives the changing pods a fixed name and distributes requests to those that are ready. It finds them through labels. Behind it all is the comparison of the desired and actual state.

**Why it matters:** The basic vocabulary. Whoever mentions the principle behind it is noticed.

**Real example:** After a change of a label, all pods were green, but the service had no endpoints. `kubectl get endpointslices` showed it immediately.

**Follow-up:** Why don't you start pods directly? **Answer:** Nobody would replace them if the node fails.

---

**Question 2: Your AI API has to be scaled on Kubernetes. By what?**

**Answer:** Not by CPU, because the service spends its time waiting for the model. I take open requests per pod, or for workers the length of the queue, for example with KEDA. A minimum of two or three copies because of failures. The upper limit follows from the limits of the model provider and the connections to the database, because 50 pods with 20 connections each would overwhelm PostgreSQL. In addition, scaling down slowly, so that running streams can finish.

**Why it matters:** The interviewer checks whether you understand the behaviour of AI services.

**Real example:** Our HPA was set to 70% CPU, and never scaled. At 5% CPU, the waiting time was 40 seconds.

**Follow-up:** And for a vLLM server? **Answer:** By the number of waiting requests or the use of the KV cache, which vLLM delivers as metrics.

### More questions, short answers

1. **Request or limit?** Reserved, or the upper limit.
2. **What does `CrashLoopBackOff` mean?** The container keeps crashing, and Kubernetes waits longer each time.
3. **What's GitOps?** The desired state is in Git, and a program brings the cluster into line with it.
4. **What's a taint for?** It keeps pods away from a node that don't expressly tolerate it.

## Quick revision

- Desired state, compared continuously.
- Pod, Deployment, Service, Gateway, ConfigMap, Secret, Job.
- Requests honest, memory limit always.
- startup, readiness, liveness.
- `describe`, `logs --previous`, `events`.
- Scale by open requests, not by CPU.

## Quick self-check

1. The pod is `Pending`. Which command, and what do you look for?
2. Which probe needs a pod that loads a model for 90 seconds?
3. Five users, one service, no platform team: Kubernetes?

<details>
<summary>Answers</summary>

1. `kubectl describe pod`. In the events, it says what's missing: CPU, memory, GPU, or a tolerance.
2. A startupProbe with at least two minutes.
3. No. Compose on one server, or ECS with Fargate.

</details>

## Resources

- [Kubernetes: concepts](https://kubernetes.io/docs/concepts/): the official explanations
- [kind](https://kind.sigs.k8s.io/): a cluster on your own computer, in Docker
- [Kubernetes the Hard Way](https://github.com/kelseyhightower/kubernetes-the-hard-way): if you'd really like to know how it works inside

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of CI/CD and Kubernetes.

**Previous:** [5: Deployment and releases](05_deployment_strategies.md) · **Next:** [Set up your AWS account (AWS for AI engineering)](../../12_aws/topic_01_foundations_and_iam/00_set_up_aws.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2011_docker_and_cicd/topic_02_cicd_and_kubernetes/06_kubernetes_concepts.md)*
