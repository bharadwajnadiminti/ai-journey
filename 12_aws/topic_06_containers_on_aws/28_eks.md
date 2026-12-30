# 28: Amazon EKS

**[Topic 6: Containers on AWS](../README.md#topic-6-containers-on-aws)** · **Sub-topic 28 of 43** · [All topics](../README.md) · [Exercises for Topic 6](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [27: Amazon ECS and AWS Fargate](27_ecs_fargate.md) · **Next:** [29: Application Load Balancer and Auto Scaling](29_load_balancing_scaling.md)

---

## PART A: Topic Overview

### Another way to run containers

In [27: ECS and Fargate](27_ecs_fargate.md), ECS kept your containers running, replaced crashed ones and organised updates. There's another system that does the same and more. It's called **Kubernetes**, and you'll meet it in a great many job advertisements for AI Engineers.

Kubernetes was started at Google and is open source. It doesn't belong to any cloud provider. It runs on AWS, on Azure, on Google Cloud, in a company's own data centre and even on your laptop. If you can use it in one place, you can use it everywhere, because the commands and files are the same.

**Amazon EKS** (Elastic Kubernetes Service) is Kubernetes that AWS runs for you. This matters because Kubernetes itself consists of several programs that have to run reliably, be backed up and be updated. EKS takes over this central part.

You'll often see Kubernetes written as **K8s**. The 8 stands for the eight letters between K and s.

### If ECS can do this, why learn EKS?

That's the right question, and in an interview you should be able to answer it honestly.

ECS is simpler. There are fewer terms, less to maintain and no fee for the cluster. For a team that builds an LLM application and calls Bedrock, ECS is usually completely sufficient.

EKS becomes interesting for these reasons:

**The company already uses Kubernetes.** This is by far the most common reason. If 40 teams work with it and a platform team looks after it, your AI service will run there too.

**You run your own models on GPUs.** A large part of the open tools for this were built for Kubernetes first: model servers, tools for sharing GPUs, and systems for distributed training.

**You want to use the same setup in different places,** for example on AWS and in your own data centre.

**You need special tools** that only exist for Kubernetes.

The price is complexity. There's much more to learn, the cluster has to be updated several times during its life, and somebody has to understand it when it fails at night. A small team without experience can easily lose weeks to this.

### What does an AI Engineer need to know?

You probably won't build clusters. There are platform engineers for that. But you'll have to bring **your** application into an existing cluster. For this, you must understand what a pod, a deployment and a service are, write a few YAML files, look at logs and find out why something isn't running. That's exactly what this topic aims at.

If you've understood [27: ECS and Fargate](27_ecs_fargate.md), you already know most of the ideas. Only the names are different.

---

## PART B: Important Concepts, Explained One at a Time

### 1. The basic idea: describe the target, not the way

With normal scripts, you give orders: "Start a container. Now start a second one." With Kubernetes, you write in a file **how it should be**: "There should be three copies of this image." You hand over this file. Kubernetes compares it with reality and does what's necessary.

If someone deletes one of the three, only two are left. That doesn't match the description, so a new one is started. This comparison never stops.

You know this idea from the ECS service. Kubernetes uses it for absolutely everything: containers, network, settings, storage. Each thing is described in a **YAML** file. YAML is a way of writing down structured data, similar to JSON but with indentation instead of brackets.

### 2. The cluster has two parts

**The control plane** is the central office of the cluster. It stores the descriptions, decides on which machine something runs, and notices if something is missing. With EKS, AWS runs this part for you across several Availability Zones.

**The nodes** are the machines on which your containers actually run. On AWS, these are EC2 servers.

Who takes care of the nodes? There are several options in EKS, and they differ in how much AWS does:

- **EKS Auto Mode:** AWS chooses suitable machines, starts them when needed, updates them and removes them. You practically only deal with your application. For new clusters, this is a good starting point.
- **Managed node groups:** you choose the type and number of machines, and AWS helps with starting and updating them.
- **Fargate:** each pod gets its own small environment without a visible machine, as in [27: ECS and Fargate](27_ecs_fargate.md). There are no GPUs here either.

### 3. The pod: the smallest unit

In Kubernetes, you don't start a container directly but a **pod**. It's a wrapper around one container or several that belong closely together. It corresponds to the **task** in ECS.

A pod has its own IP address in the cluster. And it can disappear at any time, for example because its machine is replaced. The new pod then has a **different** address. So never write down the address of a pod anywhere.

You hardly ever create pods by hand. If you did, nobody would replace them.

### 4. The deployment: keeps enough pods running

A **deployment** says: "I want three pods with this image." It replaces missing ones and organises updates, step by step, new ones first. It corresponds to the service in ECS.

If the new version doesn't work, you go back with a single command: `kubectl rollout undo`.

For other kinds of work, there are other objects. A **Job** runs once until it's finished, for example an evaluation. A **CronJob** does this according to a timetable, for example every night at two. A **StatefulSet** is for programs that need a fixed name and their own storage, such as databases. For your own LLM application, you mostly need deployments, jobs and cron jobs.

### 5. The service: a fixed address for changing pods

Be careful, the same word means something different here. In ECS, a service keeps tasks running. In Kubernetes, a **Service** is a **fixed address in front of a group of pods**.

You've seen why this is needed: pods come and go and have changing addresses. Your chat API wants to call the embedding service. So it calls `http://embeddings:8080`. This name stays the same, and the Kubernetes Service sends the request to one of the pods that are available at that moment.

How does it know which pods belong to it? Through **labels**. These are small notes on the pods, such as `app: embeddings`. The Service says: "I send to everyone with this label." If the label is misspelled, the Service finds nobody and your request goes nowhere. This is a classic beginner's mistake.

### 6. Ingress: the way in from the internet

A normal Service can be reached only from inside the cluster. To let users in, you create an **Ingress**. It contains rules: "Requests to `/api` go to the Service `rag-api`."

On EKS, an AWS Application Load Balancer is created from this. With Auto Mode, this ability is already built in. In other clusters, an additional program, the AWS Load Balancer Controller, has to be installed.

You may also come across the newer **Gateway API**, which does the same in a more flexible way. For the beginning, Ingress is enough.

### 7. ConfigMap and Secret: settings from outside

You know the principle from [14: Step Functions and AppConfig](../topic_03_serverless_applications/14_step_functions_appconfig.md): settings don't belong in the image. A **ConfigMap** contains harmless ones, such as the model ID. A **Secret** contains confidential ones.

There's something important to know about Secrets. If you look at one, you see unreadable text such as `cGFzc3dvcmQ=`. It looks encrypted but isn't. It's only written differently (Base64), and anyone can convert it back. So never put a Secret file in Git.

In practice, teams keep the real passwords in AWS Secrets Manager and use an additional tool that brings them into the cluster.

### 8. Namespaces: order within the cluster

A cluster is often shared by many teams. A **namespace** is a separate area within it, similar to a folder. In the namespace `ai-dev`, there can be a deployment called `rag-api`, and in `ai-prod` there can be another with the same name.

You can set permissions and limits per namespace: "This team may use at most four GPUs." If you type a command and see nothing, you're often just looking in the wrong namespace. Add `-n ai-dev`.

### 9. Requests and limits: how much does a pod need?

For each container, you specify two values.

The **request** is what it needs at least. With it, Kubernetes looks for a machine with enough free space. If you request 2 GB and no machine has that much, the pod waits.

The **limit** is what it may use at most. If a container uses more memory than its limit, it's stopped. The reason is then `OOMKilled`, for "out of memory". If it wants more processor time than allowed, it isn't stopped, only slowed down.

Many problems come from missing or made-up numbers here. Without a request, Kubernetes places too many pods on one machine, and they take each other's memory away. Set the memory request and the limit to the same value, and base it on what you've measured.

### 10. Probes: are you alive, and are you ready?

Kubernetes regularly asks each container how it is. There are three questions, and the difference between them is important for AI applications:

**Startup probe: "Have you finished starting?"** As long as the answer is no, the other questions aren't asked. If your container first loads a 10 GB model for three minutes, you need this one. Otherwise, it's considered dead and restarted before it's finished, again and again.

**Readiness probe: "Can you accept requests at the moment?"** If not, the pod gets no traffic but continues to run.

**Liveness probe: "Are you still working at all?"** If not, the container is restarted.

A dangerous mistake is to check in the liveness probe whether **Bedrock** or the database can be reached. If Bedrock is unavailable for a minute, Kubernetes restarts all your pods, although nothing is wrong with them. A small disruption becomes a big one. The liveness probe may only test the process itself.

```text
startup       still loading the model?     ->  wait, don't judge yet
readiness     no                           ->  no more requests, the pod lives on
liveness      no                           ->  restart the pod
```

**How to read this diagram**

Each line is a question that Kubernetes asks the container regularly. In the middle is the answer, and on the right is what Kubernetes does then.

1. **startup:** "Are you still starting?" If the model is still being loaded, Kubernetes waits. The other two questions aren't asked yet.
2. **readiness:** "Can you take requests right now?" With a no, the pod gets no requests, but it **goes on living**. For example, because its waiting list is full. When it says yes again, it gets requests again.
3. **liveness:** "Are you still working at all?" With a no, the pod is **restarted**.

The difference between 2 and 3 is important. A restart throws away all the running answers, and the model has to be loaded again. So only use liveness for "the program is stuck".

**The dangerous mistake:** checking in liveness whether Bedrock can be reached. If Bedrock is away for a minute, Kubernetes restarts all your pods, although nothing is wrong with them.

### 11. Access to AWS: EKS Pod Identity

Your pod wants to call Bedrock. It needs an IAM role for that but no access keys. In ECS, this was the task role.

In EKS, you use **Pod Identity**. It works in two steps. In Kubernetes, there's an identity for pods, the **service account**. You link this service account with an IAM role in EKS. Every pod that uses it gets short-lived credentials for this role, and boto3 finds them by itself.

In older clusters, you'll find a predecessor called **IRSA** (IAM roles for service accounts). It does the same thing but is more laborious to set up. For new ones, use Pod Identity.

What you shouldn't do is give the permission to the role of the **machine**. Then all pods on it could use Bedrock, including those of other teams.

### 12. GPUs in the cluster

If you run an open model yourself, the pod requests a GPU: `nvidia.com/gpu: 1`. Kubernetes places it only on a machine with a free GPU.

As such machines are expensive, you want two things. First, normal pods mustn't take up space there. For this, the machines get a **taint**, a kind of mark that says "only for those who explicitly accept it". GPU pods get the matching **toleration**. Second, the machines should disappear if nobody needs them.

EKS Auto Mode is good for this. It starts a suitable GPU machine when a pod needs one, brings the necessary drivers with it, and removes the machine again. Without Auto Mode, a tool called **Karpenter** does the starting and stopping, and you install the drivers for the GPUs yourself.

### 13. Scaling on two levels

In Kubernetes, there are two separate questions:

**How many pods?** The **Horizontal Pod Autoscaler** watches the processor load, for example, and changes the number of pods in a deployment. If you want to scale according to the length of a queue, many teams use the additional tool **KEDA**, which can even go down to zero.

**How many machines?** If there's no space for new pods, new machines have to be added. Auto Mode or Karpenter does this.

You need both. If you only increase the pods, they wait in line for a machine.

```mermaid
flowchart LR
    A["more requests"] --> B["level 1: more pods"] --> C{"is there room<br/>on the machines?"}
    C -->|"yes"| D["they start in seconds"]
    C -->|"no"| E["level 2: a new machine<br/>takes a minute or more"] --> D
```

**How to read this diagram**

There are two levels: pods (your containers) and machines (the computers that they run on).

1. More requests arrive. The Horizontal Pod Autoscaler wants more pods. That's **level 1**.
2. **Is there still room on the machines?** If yes, the pods start in a few seconds.
3. If no, the pods have to wait. Now **level 2** starts: a new machine is ordered. That takes a minute or more.
4. When the machine is there, the pods start on it.

So sometimes scaling is very quick and sometimes slow, and the reason is always the diamond in the middle.

**With GPUs**, it's even slower, because after the machine starts, the image and the model still have to be loaded. That's why you usually keep one machine more than necessary running if the users mustn't wait.

### 14. Helm: installing larger things

A real application quickly consists of ten YAML files. **Helm** packs them into a bundle, a **chart**, in which you can fill in values such as the image version or the number of pods. You use the same chart for development and production, with different values.

Many finished tools are also installed this way, much as you install Python packages with pip.

### 15. Versions and updates

New Kubernetes versions appear several times a year. EKS supports each one for 14 months in standard support and then for another 12 months in extended support. During the second phase, the cluster fee is six times as high. After that, the cluster is updated automatically.

So a cluster is nothing you set up once and then forget. Someone has to update it at least once a year and check beforehand whether all the tools still work. EKS now allows you to go back to the previous version within seven days. This effort belongs in the calculation when you compare EKS and ECS.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: What's inside a cluster

```mermaid
flowchart TB
    DEV["You: kubectl apply"] --> CP["Control plane<br/>run by AWS"]
    CP --> N1
    CP --> N2
    subgraph N1["Node 1 (EC2)"]
        P1["Pod rag-api"]
        P2["Pod rag-api"]
    end
    subgraph N2["Node 2 (EC2 with GPU)"]
        P3["Pod with your own<br/>embedding model"]
    end
    U["User"] --> ALB["Load balancer<br/>(from the Ingress)"] --> P1
    ALB --> P2
    P1 -->|"http://embeddings:8080"| P3
```

**How to read this diagram**

There are two separate ways into this picture, one for you and one for the users.

**Your way (top):** with `kubectl apply`, you send a description to the **control plane**: "2 pods of rag-api, 1 of the embedding model". The control plane is run by AWS. It distributes the pods to the machines (nodes) and watches over them.

**The users' way (bottom):** they reach the load balancer, and it passes the requests on to the `rag-api` pods. They never touch the control plane. Even if it had a problem, the running pods would go on answering.

Now look at the machines. Node 1 is a normal one, node 2 has a GPU. The pod with your own embedding model is on node 2, because it needs the GPU.

**The last arrow:** a `rag-api` pod calls the embedding pod by the name `http://embeddings:8080`. It's a fixed name. The address behind it may change when the pod is restarted, and your code doesn't have to know.

Official reference: [What is Amazon EKS?](https://docs.aws.amazon.com/eks/latest/userguide/what-is-eks.html)

### Diagram 2: What happens when a GPU pod needs a machine

```mermaid
sequenceDiagram
    participant Y as You
    participant K as Kubernetes
    participant A as EKS Auto Mode
    participant E as EC2
    Y->>K: 1 pod with 1 GPU, please
    K->>K: No free GPU. The pod waits (Pending)
    A->>K: Sees the waiting pod
    A->>E: Starts a suitable GPU machine
    E-->>K: New node is ready
    K->>E: Pod is started there
    Note over E: Image and model are loaded, this can take minutes
    A->>E: Later: nothing is running any more, machine is removed
```

**How to read this diagram**

Time runs from top to bottom.

1. You order one pod that needs a GPU.
2. Kubernetes doesn't find a free GPU. The pod gets the state **Pending**. It's waiting.
3. EKS Auto Mode sees the waiting pod and starts a suitable GPU machine.
4. The new machine reports to Kubernetes, and the pod is started there.
5. The image and the model still have to be loaded. With large models, this takes minutes.
6. Later, when nothing is running on it any more, Auto Mode removes the machine again, and you stop paying.

"Pending" isn't an error at first. But if it stays like this for ten minutes, something is wrong, for example your account's limit for GPU machines is at zero, which is normal for new accounts. `kubectl describe pod` tells you the reason.

Official reference: [Deploy an accelerated workload with EKS Auto Mode](https://docs.aws.amazon.com/eks/latest/userguide/auto-accelerated.html)

---

## PART D: AI Engineering Use Case

### The business problem

A large insurance company has used Kubernetes for years. Now it wants to answer questions about damage reports. The reports contain health data. The legal department has decided that they may be processed only by a model that the company runs itself. Every day, 60,000 reports arrive, mostly between 8 AM and 6 PM. In addition, 400 employees should be able to ask questions in a chat.

### The design

```mermaid
flowchart LR
    E["Employee"] --> ALB["Load balancer"] --> API["Deployment: chat API<br/>normal machines"]
    API --> GW["Service: llm"]
    subgraph G["GPU machines"]
        GW --> M1["Pod: model server"]
        GW --> M2["Pod: model server"]
    end
    Q["Queue with reports"] --> W["Deployment: worker<br/>0 to 30 pods"]
    W --> GW
    S3["Model files in S3"] -.-> M1
    S3 -.-> M2
```

**How to read this diagram**

There are two applications that use the same model. Begin with the employee.

1. The employee's question goes through the load balancer to the chat API. It runs on normal, cheap machines.
2. The chat API calls the service `llm`. This is one fixed address for all the model servers behind it.
3. Behind it are two pods on GPU machines. The service distributes the requests to them.
4. **At the bottom:** reports are waiting in a queue. A worker with 0 to 30 pods processes them and uses the **same** service `llm`.
5. The dotted arrows: when they start, the model servers load the model files from S3.

The expensive part is the box "GPU machines", and both applications share it. That's the advantage. The danger: at night, 30 workers could take up all the GPUs. So give the worker an upper limit, so that there's always something left for the chat.

### Building it, decision by decision

**First: is EKS right here?** Two reasons from [Part A](#part-a-topic-overview) apply. The company already has clusters and a platform team, and it runs its own model on GPUs. A single reason would be worth discussing, but together the decision is clear. If the company had no Kubernetes, the team would look at SageMaker endpoints first ([sub-topic 31](../topic_07_sagemaker/31_sagemaker_workloads.md)).

**Second: how is the model provided?** The team doesn't write its own server for this. It uses vLLM, an open-source program that loads a model and processes many requests on one GPU at the same time. It offers an interface like the one from OpenAI, so LangChain can use it directly. It runs in its own deployment. The chat API knows only the address `http://llm:8000`.

**Third: where do the 16 GB of model files come from?** If they were in the image, every update would take forever. So they're in S3 and are loaded when the pod starts. This takes about three minutes. The startup probe therefore allows ten minutes.

**Fourth: how many GPU pods?** Starting one takes minutes, because a machine has to be started, the image loaded and the model read. If the team waited until the load is there, the employees would wait too. So during office hours, at least two pods always run. At night, there's one. The workers scale with the length of the queue. The number of simultaneous requests they send is limited, so they don't take the GPU away from the chat.

**Fifth: who may do what?** The chat API may read the reports table but not write to it. The model server may only read the model files from S3 and has **no** access to the internet. Each deployment has its own service account with its own IAM role.

**Sixth: how do they save money?** GPU machines have a taint, so no normal pods land there. Workers for old reports that aren't urgent run at night on Spot machines. And they check each month whether the GPUs are really being used. An idle one costs as much as a busy one.

### What can go wrong

**After an update, all model pods restart endlessly.** The new model is larger and takes twelve minutes to load. The startup probe gives up after ten. The team increases the limit. In the meantime, the old pods continued to run, because the new ones never became ready.

**The pods stay on "Pending" on Monday morning.** There are currently no machines of the desired type in this zone. The team had allowed only one type. Now four are allowed in three zones, and it finds one almost always.

**The chat becomes slow as soon as many reports arrive.** Both use the same model pods. The team gives the workers their own model deployment, so the chat always has free capacity.

---

## PART E: Integration with AI Engineering Technologies

### The RAG API as a deployment

You take the same image as in [27: ECS and Fargate](27_ecs_fargate.md). Only the description is different:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: rag-api
  namespace: ai-dev
spec:
  replicas: 3
  selector:
    matchLabels:
      app: rag-api
  template:
    metadata:
      labels:
        app: rag-api
    spec:
      serviceAccountName: rag-api          # linked to an IAM role by Pod Identity
      terminationGracePeriodSeconds: 120   # lets long answers finish
      containers:
        - name: api
          image: <account-id>.dkr.ecr.ap-south-1.amazonaws.com/rag-api:9f31c2a
          ports:
            - containerPort: 8080
          envFrom:
            - configMapRef:
                name: rag-api-config
          resources:
            requests: {cpu: 500m, memory: 1Gi}
            limits: {memory: 1Gi}
          readinessProbe:
            httpGet: {path: /health, port: 8080}
            periodSeconds: 10
          livenessProbe:
            httpGet: {path: /health, port: 8080}
            periodSeconds: 20
            failureThreshold: 3
```

Compare it with the task definition in [27: ECS and Fargate](27_ecs_fargate.md). You'll find almost everything again: image, port, settings, role, size and stop time. `500m` means 500 thousandths of a processor, so half of one.

The label `app: rag-api` appears twice, and both must be the same. The deployment uses it to recognise its own pods.

### Service, ConfigMap and Ingress

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: rag-api-config
  namespace: ai-dev
data:
  MODEL_ID: "in.anthropic.claude-haiku-5-5"
  AWS_REGION: "ap-south-1"
---
apiVersion: v1
kind: Service
metadata:
  name: rag-api
  namespace: ai-dev
spec:
  selector:
    app: rag-api          # sends to all pods with this label
  ports:
    - port: 80
      targetPort: 8080
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: rag-api
  namespace: ai-dev
spec:
  ingressClassName: alb   # the platform team has created this class
  rules:
    - http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: rag-api
                port:
                  number: 80
```

The line `---` separates several objects in one file.

### Running your own model with vLLM

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: llm
  namespace: ai-dev
spec:
  replicas: 1
  selector:
    matchLabels: {app: llm}
  template:
    metadata:
      labels: {app: llm}
    spec:
      tolerations:
        - key: nvidia.com/gpu      # may use the machines reserved for GPUs
          operator: Exists
          effect: NoSchedule
      containers:
        - name: vllm
          image: vllm/vllm-openai:<fixed-version>
          args: ["--model", "<model-name-or-path>", "--max-model-len", "8192"]
          ports:
            - containerPort: 8000
          resources:
            limits: {nvidia.com/gpu: 1, memory: 30Gi}
            requests: {nvidia.com/gpu: 1, cpu: "3", memory: 30Gi}
          startupProbe:
            httpGet: {path: /health, port: 8000}
            periodSeconds: 10
            failureThreshold: 60   # 60 x 10 seconds = up to 10 minutes for loading
```

And this is how your Python code uses it:

```python
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    base_url="http://llm:8000/v1",   # the name of the Kubernetes Service
    api_key="not-needed",
    model="<model-name-or-path>",
    max_tokens=500,
)
print(llm.invoke("Summarise this damage report in two sentences: ...").content)
```

For this, there also has to be a Service named `llm` with port 8000, built like the one above. As vLLM offers the interface of OpenAI, you can switch between your own model and a hosted one by changing an address. That's a real advantage in practice.

### LangGraph and boto3

With Pod Identity, boto3 finds the credentials by itself, exactly as on ECS. Your code doesn't change. And here too: the state of a LangGraph agent doesn't belong in the pod but in a database.

### Evaluation as a CronJob

```yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: rag-eval
  namespace: ai-dev
spec:
  schedule: "0 2 * * *"            # every night at 2 AM
  timeZone: "Asia/Kolkata"
  concurrencyPolicy: Forbid        # don't start a second one if the first is still running
  jobTemplate:
    spec:
      backoffLimit: 1
      template:
        spec:
          serviceAccountName: rag-eval
          restartPolicy: Never
          containers:
            - name: eval
              image: <account-id>.dkr.ecr.ap-south-1.amazonaws.com/rag-api:9f31c2a
              command: ["python", "-m", "app.evaluate"]
```

---

## PART F: Practical Implementation

> **This costs money per hour.** An EKS cluster costs 0.10 US dollars per hour in standard support, about 73 dollars per month, even if nothing runs on it. In addition, there are the machines, the load balancer and the NAT gateway. **For learning, use the free way on your laptop first.** You practise the same commands and files there.

### Way 1: Free on your laptop

Docker Desktop has Kubernetes built in. Open the settings, go to **Kubernetes** and switch it on. After a few minutes, you have a real little cluster.

```shell
kubectl config use-context docker-desktop
kubectl get nodes
kubectl create namespace ai-dev
```

**`kubectl`** is the command with which you talk to every Kubernetes cluster. Many people pronounce it "kube control".

Start a simple application:

```shell
kubectl create deployment web --image=nginx --replicas=2 -n ai-dev
kubectl get pods -n ai-dev
```

You see two pods. Now delete one of them and look again immediately:

```shell
kubectl delete pod NAME_OF_A_POD -n ai-dev
kubectl get pods -n ai-dev
```

There are two again. The deployment has replaced the missing one. If you understand this experiment, you've understood the heart of Kubernetes.

Then try your own image from [26: Docker and ECR](26_docker_ecr.md). Replace the image name in the deployment file by `rag-api:dev`, remove the lines `serviceAccountName`, and apply it:

```shell
kubectl apply -f k8s/ -n ai-dev
kubectl port-forward service/rag-api 8080:80 -n ai-dev
```

`port-forward` makes a connection from your laptop to the service in the cluster. Open `http://localhost:8080/health`. Depending on the version of Docker Desktop, the cluster may not find images that exist only locally. Then push it to ECR or Docker Hub, or look into the settings for the local cluster.

### The seven commands you need every day

| Command | The question it answers |
|---|---|
| `kubectl get pods -n ai-dev` | What's running? |
| `kubectl describe pod POD -n ai-dev` | What are its details and events? With errors, this is the most important one |
| `kubectl logs POD -n ai-dev` | What did the program print? |
| `kubectl logs POD --previous -n ai-dev` | What did it print before the last crash? |
| `kubectl exec -it POD -n ai-dev -- sh` | How does it look inside? This opens a shell in the container |
| `kubectl rollout status deployment/rag-api -n ai-dev` | How far is the update? |
| `kubectl rollout undo deployment/rag-api -n ai-dev` | How do I get back to the previous version? |

Instead of `POD`, write the name that `kubectl get pods` shows you.

### Way 2: A real EKS cluster for one or two hours

Install `eksctl` and create a cluster with Auto Mode:

```shell
eksctl create cluster --name ai-learn --enable-auto-mode --region ap-south-1 --profile learn
aws eks update-kubeconfig --name ai-learn --region ap-south-1 --profile learn
kubectl get pods -A
```

This takes around 15 minutes. `update-kubeconfig` tells `kubectl` where your cluster is and how to log in. Don't be surprised if `kubectl get nodes` shows few or no machines. With Auto Mode, they come when a pod needs them.

### Give the pod access to Bedrock

First, create an IAM role `rag-api-pod` with the Bedrock permission from [27: ECS and Fargate](27_ecs_fargate.md). The trust document looks like this:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": {"Service": "pods.eks.amazonaws.com"},
    "Action": ["sts:AssumeRole", "sts:TagSession"]
  }]
}
```

Then link the role to the service account:

```shell
kubectl create namespace ai-dev
kubectl create serviceaccount rag-api -n ai-dev
aws eks create-pod-identity-association --cluster-name ai-learn --namespace ai-dev --service-account rag-api --role-arn arn:aws:iam::YOUR_ACCOUNT_ID:role/rag-api-pod --profile learn
```

With Auto Mode, the necessary agent is already there. In other clusters, you first install the add-on `eks-pod-identity-agent`. If the pod was already running, it has to be restarted.

### Checking with boto3

```python
import boto3

eks = boto3.Session(profile_name="learn", region_name="ap-south-1").client("eks")
cluster = eks.describe_cluster(name="ai-learn")["cluster"]
print(cluster["version"], cluster["status"], cluster["endpoint"])
```

boto3 is for the cluster itself. For the things **inside** the cluster, there's `kubectl` or the Python package `kubernetes`.

### Network setup

Pods get addresses from your VPC. In a busy cluster, this can be several hundred, so the subnets must be large enough. Machines belong in private subnets. The access to the control plane can be public or private. In companies, it's usually private or limited to certain addresses.

### Errors you will see and what they mean

| Status or error | What it means | What to do |
|---|---|---|
| `Pending` | No suitable machine found | `kubectl describe pod`, and read the events at the bottom |
| `ImagePullBackOff` | The image can't be loaded | Check name, tag and permission |
| `CrashLoopBackOff` | The program starts and crashes again and again | `kubectl logs --previous` |
| `OOMKilled` | More memory used than allowed | Increase the limit or find the cause |
| `CreateContainerConfigError` | A ConfigMap or Secret is missing | Check name and namespace |
| The Service doesn't answer | It finds no pods | `kubectl get endpointslices -n ai-dev`, compare the labels |
| `You must be logged in to the server` | No access to the cluster | Check your login and the access entry in EKS |
| `AccessDeniedException` in the application | The pod has no or the wrong role | Check the association and the service account, and restart the pod |

### Cleanup

First delete the applications, so the load balancer disappears, and then the cluster:

```shell
kubectl delete namespace ai-dev
eksctl delete cluster --name ai-learn --region ap-south-1 --profile learn
```

Then check in the console whether any load balancers, EC2 machines, volumes or NAT gateways remain. Do this on the same day.

### Development versus production

| In development | In production |
|---|---|
| Docker Desktop or a small cluster | Several clusters, looked after by a platform team |
| `kubectl apply` by hand | GitOps: the cluster fetches the state from Git, for example with Argo CD |
| No limits | Requests, limits and quotas per namespace |
| Everyone may do everything | Roles per team and separate access for people and programs |
| Update whenever you like | Planned, tested updates once or twice a year |

---

## PART G: Interview Preparation

**Question 1: When would you choose EKS and when ECS for an AI application?**

**Answer:**
For an application that calls Bedrock, I'd start with ECS on Fargate, because it's simpler and there's no cluster to maintain. I'd choose EKS if the company already uses Kubernetes, if we run our own models on GPUs with tools from the Kubernetes world, or if the same setup has to run outside AWS. I'd also ask who will look after the cluster. Without someone with experience, EKS is a risk.

**Why:**
Many candidates choose Kubernetes because it sounds more professional. Someone with experience names the price as well.

**Real-world example:**
A team of three builds a chatbot and spends six weeks on the cluster. With ECS, the first version would have been online after a few days.

**Possible follow-up question:**
What does EKS cost compared with ECS?

**Follow-up answer:**
ECS has no cluster fee. EKS costs 10 cents per hour for each cluster, and 60 cents for old versions in extended support. In both cases, I pay for the computing power. The larger difference is usually the working time of the people.

---

**Question 2: Explain pod, deployment and service in Kubernetes.**

**Answer:**
A pod is the smallest unit and contains one or more containers. A deployment makes sure that the desired number of pods is running, and it carries out updates. A service gives a group of pods a fixed name and address, because pods come and go and their addresses change. It finds its pods through labels.

**Why:**
Without these three, you can't talk about Kubernetes.

**Real-world example:**
The chat API calls `http://llm:8000`. Behind it, the pods with the model are replaced twice during the day. The chat API doesn't notice.

**Possible follow-up question:**
The service exists and the pods are running, but requests don't arrive. What do you check?

**Follow-up answer:**
Whether the labels match the selector of the service, whether the pods are ready, and whether `targetPort` is the port on which the application listens. With `kubectl get endpointslices`, I see whether the service has found any pods.

---

**Question 3: A pod is in `CrashLoopBackOff`. What do you do?**

**Answer:**
This means that the program starts and ends again and again, and Kubernetes waits longer each time. First, I look with `kubectl logs --previous` at what the last attempt printed. Then `kubectl describe pod` shows me the exit code and the events. Frequent causes are a missing setting, an import error, too little memory, or a liveness probe that's too strict. If the container needs long to load a model, a startup probe is often missing.

**Why:**
A daily problem. The interviewer wants to hear a sequence and not guesses.

**Real-world example:**
A pod with an embedding model restarts every 90 seconds. There's no error in the log. The liveness probe stops it before the model has been loaded.

**Possible follow-up question:**
What's the difference between liveness and readiness?

**Follow-up answer:**
If readiness fails, the pod gets no more traffic but keeps running. If liveness fails, the container is restarted. So I never check external services in the liveness probe.

---

**Question 4: How does a pod get secure access to Bedrock?**

**Answer:**
Through EKS Pod Identity. I create an IAM role with only the necessary permissions and link it to a Kubernetes service account in a namespace. Pods with this service account get short-lived credentials, and boto3 finds them by itself. I don't store access keys as a Kubernetes Secret, and I don't give the permission to the role of the machine, because then all the pods on it would have it.

**Why:**
It tests whether you apply least privilege in a shared cluster too.

**Real-world example:**
In a cluster with 20 teams, only the chat team's pods may call the expensive model. The others get an access error.

**Possible follow-up question:**
Are Kubernetes Secrets encrypted?

**Follow-up answer:**
What you see is only Base64, which isn't encryption. Anyone who may read the Secret can read the value. So I limit the permissions, keep Secrets out of Git, and store the real values in AWS Secrets Manager.

---

**Question 5: How do you run your own LLM on EKS without wasting money on GPUs?**

**Answer:**
I use a model server such as vLLM, because it processes many requests on one GPU together. I reserve the GPU machines with taints, so no other pods run there. EKS Auto Mode or Karpenter starts machines only when needed and removes empty ones. As starting takes minutes, I keep a small minimum number during office hours. For work that isn't urgent, I use Spot. And above all, I measure the usage and compare the costs with Bedrock. If the GPU is mostly idle, paying per token is cheaper.

**Why:**
GPU costs are often the largest item in AI projects, and the honest comparison shows maturity.

**Real-world example:**
A team pays for two GPU machines around the clock but has 3,000 requests a day. With a hosted model, this would cost a fraction.

**Possible follow-up question:**
Why does it take so long until a new model pod is ready?

**Follow-up answer:**
A machine has to be started, the large image loaded, the model files read and brought onto the GPU. I shorten this with small images, model files in fast storage near the cluster, and a minimum number of pods that are already running.

---

## PART H: Production Notes and Troubleshooting

### What to do in real projects

- Set requests and memory limits for each container, based on measurements.
- Spread the pods across several zones, so a failed zone doesn't take all of them with it.
- Set a **PodDisruptionBudget**. It says how many pods must at least remain when machines are replaced.
- Keep all YAML files in Git. Nobody should change production by hand.
- Use fixed image versions, never `latest`.
- Allow several machine types for GPUs. A single one is often sold out.
- Plan updates of the cluster, and watch the end of standard support.

### Finding a problem: always in this order

1. `kubectl get pods`: what's the status?
2. `kubectl describe pod`: what do the **events** at the bottom say? Here is the answer to most start problems.
3. `kubectl logs`, and after crashes `--previous`.
4. If the pod runs but can't be reached: test from the inside to the outside. First the pod itself with `port-forward`, then the Service, then the Ingress. Where it stops working, that's where the error is.

### Agents and code from outside

If your AI application runs code that a **model** has written, for example for data analysis, you need special protection. Containers on the same machine share the core of the operating system and aren't a complete border. Run such code in a strongly isolated environment, for example in the AgentCore Code Interpreter ([sub-topic 19](../topic_04_bedrock/19_bedrock_agents.md)) or in pods with sandbox isolation, without access to the internet or to AWS permissions.

### When something doesn't work

| What you notice | What to check |
|---|---|
| Pod with GPU stays `Pending` | Quota for GPU machines in the account, toleration, permitted machine types, availability in the zone |
| All pods restart at the same time | The liveness probe checks an external service |
| Errors during each update | Readiness probe missing, or too short a stop time |
| Pods disappear although nothing crashed | The machine was replaced. With Auto Mode, nodes live 21 days at most. That's normal |
| New pods get no address | The subnets have no more free IP addresses |
| The cluster has become much more expensive | Extended support, empty GPU machines or forgotten load balancers |
| A changed ConfigMap has no effect | Environment variables are read only at the start. Restart the pods with `kubectl rollout restart` |

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. Kubernetes compares constantly what you described with what's really there, and corrects the difference.
2. EKS runs the control plane for you. Auto Mode also takes over the machines.
3. A pod is the running copy, a deployment keeps enough of them there, and a Service gives them a fixed address.
4. The Service finds its pods through labels. If they don't match, nothing arrives.
5. Startup, readiness and liveness are three different questions. A model that loads slowly needs the first one.
6. Pod Identity gives a pod its own IAM role.
7. EKS is worth it if Kubernetes is already there or if you run your own models. Otherwise, ECS is usually the better choice.

**What a real AI Engineer takes away:** you don't have to be able to build a cluster. But you should be able to bring your application into one, set its size, start and stop correctly, and find out within a few minutes why a pod isn't running.

---

### References

- [What is Amazon EKS?](https://docs.aws.amazon.com/eks/latest/userguide/what-is-eks.html)
- [Automate cluster infrastructure with EKS Auto Mode](https://docs.aws.amazon.com/eks/latest/userguide/automode.html)
- [Learn how EKS Pod Identity grants pods access to AWS services](https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html)
- [Deploy an accelerated workload](https://docs.aws.amazon.com/eks/latest/userguide/auto-accelerated.html)
- [Create an EKS Auto Mode cluster with the eksctl CLI](https://docs.aws.amazon.com/eks/latest/userguide/automode-get-started-eksctl.html)

---

**Practise:** [the exercises for Topic 6](exercises/tasks.md) cover all the sub-topics of Containers on AWS.

**Previous:** [27: Amazon ECS and AWS Fargate](27_ecs_fargate.md) · **Next:** [29: Application Load Balancer and Auto Scaling](29_load_balancing_scaling.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_06_containers_on_aws/28_eks.md)*
