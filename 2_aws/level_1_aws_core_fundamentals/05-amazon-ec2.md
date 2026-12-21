# Topic 5: Amazon EC2

**Level 1: AWS Core Fundamentals** · Topic 5 of 42 · Previous: [Topic 4: Amazon S3](04-amazon-s3.md) · Next: [Topic 6: Amazon VPC](06-amazon-vpc.md)

---

## PART A: Topic Overview

### 1. What is Amazon EC2?

**Amazon Elastic Compute Cloud (EC2)** gives you **virtual machines** ("instances") in the cloud. You choose the CPU/GPU, memory, operating system, disk and network, start it in about a minute, and pay per second while it runs.

Analogy: renting a fully furnished flat versus building a house.

| Renting a flat | EC2 |
|---|---|
| Choose size: 1BHK, 3BHK | Instance type: `t3.micro`, `g6.xlarge` |
| Choose furnishing package | AMI (the OS and preinstalled software) |
| Storage room attached to the flat | EBS volume |
| The society's gate and your door lock | Security groups (Topic 7) |
| Pay rent monthly, leave when you want | Pay per second, terminate when done |
| Long-term lease discount | Savings Plans / Reserved Instances |
| A cheap flat the owner can reclaim with 2 minutes' notice | Spot Instances |

### 2. Why is EC2 important for an AI engineer?

Even though you'll use serverless and managed services a lot, EC2 is what everything else runs on, and it's the go-to when you need control:

- **Self-hosting open-source LLMs** (Llama, Mistral, Qwen) on GPU instances with vLLM or TGI.
- **GPU training or fine-tuning** when SageMaker or Bedrock customisation doesn't fit.
- Running **long-lived services** that don't fit Lambda (websocket servers, heavy dependencies).
- **Batch embedding jobs** on Spot GPUs for low cost.
- Understanding EC2 explains ECS, EKS, SageMaker endpoints and Auto Scaling, which use EC2 underneath.

### 3. What problem does it solve?

| Problem | EC2's answer |
|---|---|
| Buying servers takes weeks and lakhs | Launch in minutes, pay per second |
| Need a specific GPU, OS or driver version | Hundreds of instance types; full OS control |
| Traffic varies through the day | Auto Scaling groups add/remove instances |
| Costs too high for steady workloads | Savings Plans and Reserved Instances |
| Cheap compute for interruptible jobs | Spot Instances (large discounts) |

### 4. Where is EC2 used in real AI applications?

- A `g6.xlarge` (NVIDIA L4) running vLLM to serve a 7-8B model behind an internal API.
- `p5` (H100) clusters for large-scale training.
- `inf2` (AWS Inferentia2) instances for cost-efficient inference, `trn1`/`trn2` (Trainium) for training.
- CPU instances running FastAPI + LangGraph services in an Auto Scaling group behind an ALB.
- Spot instances running nightly batch embedding of millions of documents.
- A bastion-free admin host accessed through **Systems Manager Session Manager**.

### 5. Why do organisations choose EC2?

Maximum flexibility (any OS, any software), the widest choice of hardware including GPUs and AWS AI chips, predictable performance, and cost options (On-Demand, Savings Plans, Spot).

### 6. Advantages and limitations

| Advantages | Limitations |
|---|---|
| Full control of OS, runtime, drivers | You patch, secure and scale it (IaaS responsibility) |
| Widest hardware choice including GPUs | Idle instances still cost money |
| Per-second billing | GPU capacity can be scarce; quotas must be requested |
| Can run anything, any duration | Slower to scale than Lambda (minutes vs milliseconds) |
| Spot for big savings | Spot can be interrupted with 2 minutes' notice |

### 7. When to choose EC2 over alternatives

| Situation | Better choice |
|---|---|
| Short, event-driven Python functions | Lambda (Topic 21) |
| Containerised web API without managing servers | ECS on Fargate (Topic 27) |
| Calling hosted foundation models | Bedrock (Topic 10) |
| Managed model training/hosting with MLOps features | SageMaker AI (Topic 30) |
| Custom GPU serving with full control (vLLM, special drivers), or long-running stateful processes | **EC2** (or ECS/EKS on EC2) |

---

## PART B: Important Concepts

### 1. Core components

| Component | What it is |
|---|---|
| **Instance** | A virtual machine |
| **Instance type** | Hardware profile: vCPUs, memory, GPU, network, storage |
| **AMI** (Amazon Machine Image) | Template: OS + software. Amazon Linux 2023, Ubuntu, Windows, **AWS Deep Learning AMIs** (CUDA, PyTorch preinstalled) |
| **EBS volume** | Network-attached block storage disk (root disk and data disks) |
| **Instance store** | Local NVMe disks physically on the host: very fast, **lost on stop/terminate** |
| **Security group** | Stateful virtual firewall (Topic 7) |
| **Key pair** | SSH public/private key (prefer Session Manager) |
| **Instance profile** | Container for an **IAM role** so code on the instance gets temporary credentials |
| **User data** | Script that runs at first boot (install packages, start your app) |
| **IMDS** | Instance Metadata Service at `169.254.169.254`; use **IMDSv2** (session tokens) only |
| **ENI** | Elastic network interface; private IP, optional public IP |
| **Elastic IP** | Static public IPv4 address (public IPv4 addresses are charged hourly) |
| **Launch template** | Saved launch configuration used by Auto Scaling groups |
| **Auto Scaling group (ASG)** | Keeps N healthy instances across AZs, scales on metrics |

### 2. Instance type naming

`g6.xlarge` = family `g` (graphics/GPU) + generation `6` + size `xlarge`. Extra letters indicate options, e.g. `m7g` (`g` = Graviton ARM CPU), `c7i` (Intel), `m7a` (AMD), `d` (local NVMe), `n` (enhanced networking).

| Family | Optimised for | AI use |
|---|---|---|
| `t` (t3, t4g) | Burstable general purpose, cheap | Dev boxes, light APIs |
| `m` | General purpose | FastAPI/LangGraph services |
| `c` | Compute | CPU-heavy preprocessing, tokenisation |
| `r`, `x` | Memory | Large in-memory indexes, caches |
| `g` (g5 A10G, g6 L4, g6e L40S) | GPU inference, smaller training | Serving 7B-70B models (with quantisation/tensor parallelism) |
| `p` (p4d A100, p5 H100, p5e/p5en H200) | Large-scale training and inference | Pretraining, big fine-tunes |
| `inf2` | AWS Inferentia2 | Cost-efficient inference with the Neuron SDK |
| `trn1`, `trn2` | AWS Trainium | Cost-efficient training with the Neuron SDK |

### 3. Instance lifecycle

```mermaid
stateDiagram-v2
    [*] --> pending: RunInstances
    pending --> running
    running --> stopping: StopInstances (EBS-backed)
    stopping --> stopped
    stopped --> pending: StartInstances
    running --> shutting_down: TerminateInstances
    stopped --> shutting_down: TerminateInstances
    shutting_down --> terminated
    terminated --> [*]
```

| State | Compute billed? | EBS billed? | Instance store data |
|---|---|---|---|
| running | Yes | Yes | Kept |
| stopped | **No** | **Yes** | **Lost** |
| terminated | No | Root volume deleted by default; extra volumes may remain and keep billing | Lost |

### 4. Purchasing options

| Option | Discount vs On-Demand | Commitment | Best for |
|---|---|---|---|
| **On-Demand** | 0% | None | Experiments, unpredictable short workloads |
| **Savings Plans** (Compute / EC2 Instance) | Up to ~66-72% | 1 or 3 years of $/hour spend | Steady baseline usage (Compute SP also covers Fargate and Lambda) |
| **Reserved Instances** | Up to ~72% | 1 or 3 years, specific type | Legacy alternative to Savings Plans |
| **Spot** | Up to ~90% | None, but can be **interrupted with a 2-minute warning** | Batch embeddings, training with checkpoints, stateless workers |
| **Capacity Reservations / Capacity Blocks for ML** | None (Capacity Blocks priced separately) | Reserve capacity in an AZ / reserve GPU clusters for a time window | Guaranteed GPU capacity for a training run |
| **Dedicated Hosts/Instances** | Premium | Varies | Licensing or compliance isolation |

### 5. Storage for EC2

| | EBS | Instance store | EFS | S3 |
|---|---|---|---|---|
| Persistence | Independent of instance | Lost on stop/terminate | Persistent, shared | Persistent |
| Scope | One AZ | That host | Region | Region |
| Typical use | Root disk, databases, model cache | Scratch, temp shards | Shared model weights | Datasets, artifacts |

EBS volume types: **gp3** (general SSD, default; baseline 3,000 IOPS and 125 MB/s, configurable independently of size), **io2 Block Express** (high IOPS, low latency), **st1** (throughput HDD), **sc1** (cold HDD). **Snapshots** back up EBS to S3 (incremental) and can be copied across Regions.

### 6. Networking basics on EC2

- Every instance lives in a **subnet** (one AZ) of a **VPC** (Topic 6).
- Private IP always; public IP only if in a public subnet and enabled.
- **Placement groups:** *cluster* (low-latency, same rack area; distributed training), *spread* (separate hardware; critical small fleets), *partition* (large distributed systems).
- **EFA** (Elastic Fabric Adapter) for high-throughput low-latency GPU-to-GPU networking in distributed training.

### 7. Access without SSH keys: Session Manager

Attach a role with `AmazonSSMManagedInstanceCore`, run the SSM Agent (preinstalled on Amazon Linux and many AMIs), and connect from the console or `aws ssm start-session`. Benefits: no open port 22, no keys to manage, IAM-controlled, sessions logged.

### 8. Auto Scaling

An **Auto Scaling group** uses a launch template to keep a desired number of instances across multiple AZs, replaces unhealthy ones, and scales with policies:

- **Target tracking:** keep average CPU at 50%, or ALB requests per target at N.
- **Step scaling / simple scaling:** add/remove based on alarm thresholds.
- **Scheduled scaling:** more capacity at 9 AM IST.
- **Predictive scaling:** forecasts from history.

For GPU inference, scale on custom metrics such as queue depth, GPU utilisation or in-flight requests (published to CloudWatch).

### 9. Security considerations

- Least-privilege instance role; never store keys on the instance.
- **IMDSv2 required** (blocks a class of SSRF credential-theft attacks).
- Security groups: only necessary ports, from specific sources.
- Private subnets for app/GPU servers; expose through a load balancer.
- Patch with Systems Manager Patch Manager; scan with Amazon Inspector.
- Encrypt EBS volumes by default (account setting) with KMS.

### 10. Performance considerations

- Choose GPU memory to fit model weights + KV cache (rough FP16 rule: ~2 GB per billion parameters for weights alone).
- Use instance families with enough network bandwidth for model downloads and distributed training.
- Load model weights from a fast source (local NVMe cache, EBS gp3 with provisioned throughput, or S3 with parallel download) to cut startup time.
- Graviton (ARM) instances often give better price-performance for CPU services.

### 11. Cost implications

Instances bill per second (Linux, 60-second minimum) while running. Also billed: EBS volumes (even when stopped), snapshots, public IPv4 addresses, data transfer out, Elastic IPs. GPUs are expensive: a forgotten GPU instance is the most common big surprise bill.

### 12. EC2 vs other compute

| | EC2 | Lambda | ECS Fargate | SageMaker endpoint | Bedrock |
|---|---|---|---|---|---|
| You manage | OS + app | Code | Container | Model container/config | Prompt + app |
| GPUs | Yes | No | No (Fargate) | Yes | Managed by AWS |
| Scale speed | Minutes | Milliseconds | ~1 minute | Minutes | Instant (quotas) |
| Max duration | Unlimited | 15 min | Unlimited | Unlimited | Per request |
| Pay when idle | Yes | No | Yes (running tasks) | Yes (real-time) | No (on-demand tokens) |

---

## PART C: Visual Learning

> Official AWS diagrams are on the linked pages. Diagrams here are Mermaid.

### Diagram 1: What makes up an EC2 instance

```mermaid
flowchart TB
    AMI["AMI<br/>(OS + software template)"] --> I["EC2 instance<br/>type g6.xlarge<br/>subnet in ap-south-1a"]
    LT["Launch template / user data"] --> I
    I --- EBS["EBS gp3 root volume<br/>(persists independently)"]
    I --- IS["Instance store NVMe<br/>(temporary)"]
    I --- ENI["ENI: private IP<br/>(+ optional public IP)"]
    SG["Security group"] --- ENI
    IP["Instance profile -> IAM role"] --- I
    I -->|"IMDSv2"| MD["Metadata + temporary credentials"]
```

Official reference: [What is Amazon EC2?](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/concepts.html)

**Explanation:** the AMI defines what boots; the instance type defines hardware; EBS gives durable disks; instance store gives fast scratch; the ENI connects it to the VPC with a security group; the instance profile gives temporary role credentials through IMDSv2.

### Diagram 2: Instance lifecycle

The state diagram in Part B section 3. Official page with AWS's diagram: [Amazon EC2 instance state changes](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-lifecycle.html)

### Diagram 3: Auto Scaling group across AZs

```mermaid
flowchart TB
    ALB["Application Load Balancer"] --> I1["Instance (AZ a)"]
    ALB --> I2["Instance (AZ b)"]
    ALB --> I3["Instance (AZ c)"]
    ASG["Auto Scaling group<br/>min 2, desired 3, max 10<br/>target: 60% CPU"] -.manages.-> I1
    ASG -.manages.-> I2
    ASG -.manages.-> I3
    CW["CloudWatch metrics/alarms"] --> ASG
```

Official reference: [What is Amazon EC2 Auto Scaling?](https://docs.aws.amazon.com/autoscaling/ec2/userguide/what-is-amazon-ec2-auto-scaling.html)

---

## PART D: AI Engineering Use Case

### Business problem

A healthcare analytics company can't send patient notes to third-party model APIs. They want to self-host an open-source 8B instruction model for summarisation, inside their own VPC, with predictable cost and resilience.

### Services involved

EC2 GPU instances (`g6.xlarge`, NVIDIA L4 24 GB) with a Deep Learning AMI, Auto Scaling group across 2 AZs, internal Application Load Balancer, S3 (model weights), EBS gp3, CloudWatch, Systems Manager, IAM, KMS.

### Architecture

```mermaid
flowchart LR
    APP["Internal FastAPI service<br/>(ECS)"] --> ALB["Internal ALB<br/>(private subnets)"]
    ALB --> G1["g6.xlarge vLLM<br/>AZ a"]
    ALB --> G2["g6.xlarge vLLM<br/>AZ b"]
    G1 -->|"download weights at boot<br/>via S3 gateway endpoint"| S3["S3: model-weights (SSE-KMS)"]
    G2 --> S3
    G1 --> CW["CloudWatch: GPU util, latency,<br/>queue depth (custom metrics)"]
    G2 --> CW
    CW --> ASG["Auto Scaling policy"]
    SSM["Session Manager<br/>(no SSH)"] -.admin.-> G1
```

### Flow

1. The ASG launches instances from a launch template: Deep Learning AMI, instance profile, IMDSv2 required, user data that downloads weights from S3 and starts vLLM's OpenAI-compatible server on port 8000.
2. The ALB health-checks `/health` and routes only to ready instances.
3. The app service sends summarisation requests to the ALB; vLLM batches them on the GPU.
4. Instances publish custom metrics (requests waiting, GPU utilisation); target tracking adds instances when waiting requests rise.
5. Engineers connect via Session Manager for debugging.

### Why this design

- Data never leaves the VPC; no internet needed (S3 gateway endpoint for weights).
- Two AZs for availability; ASG replaces failed instances.
- vLLM's continuous batching maximises GPU throughput.
- Savings Plans can cover the baseline; Spot could serve non-urgent batch traffic in a separate ASG.

### Failure handling

| Failure | Behaviour |
|---|---|
| GPU instance crashes | ALB marks unhealthy; ASG replaces it; other AZ serves meanwhile |
| Slow cold start (weights download) | Health check grace period; keep minimum capacity warm; cache weights on EBS snapshot-based AMI |
| GPU capacity unavailable in an AZ | ASG tries other AZs; use multiple instance types (e.g. g6 and g5) in the ASG |
| Traffic spike | Scale-out takes minutes; app should queue/retry and return 429 instead of timing out |

### Security and performance

- Private subnets, security group allowing port 8000 only from the ALB's security group.
- EBS encrypted with KMS; role allows only `s3:GetObject` on the weights prefix.
- Inspector scanning, Patch Manager baselines.
- Quantisation (AWQ/GPTQ, FP8 on supported GPUs) to fit larger models or more concurrent requests.

---

## PART E: Integration with AI Engineering Technologies

### boto3: launch and manage instances

```python
import boto3

ec2 = boto3.Session(profile_name="learn", region_name="ap-south-1").client("ec2")

resp = ec2.run_instances(
    ImageId="ami-xxxxxxxx",                 # look up the current Amazon Linux 2023 AMI (see Part F)
    InstanceType="t3.micro",
    MinCount=1, MaxCount=1,
    IamInstanceProfile={"Name": "lab-ssm-profile"},
    MetadataOptions={"HttpTokens": "required"},   # IMDSv2 only
    TagSpecifications=[{"ResourceType": "instance",
                        "Tags": [{"Key": "Name", "Value": "lab-box"}, {"Key": "env", "Value": "dev"}]}],
)
instance_id = resp["Instances"][0]["InstanceId"]
ec2.get_waiter("instance_running").wait(InstanceIds=[instance_id])
print("running:", instance_id)
```

### Calling a self-hosted model from FastAPI/LangChain

vLLM exposes an OpenAI-compatible API, so LangChain's OpenAI chat class can point at it:

```python
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    base_url="http://internal-llm-alb.example.internal/v1",   # internal ALB DNS
    api_key="not-needed",                                     # vLLM can be configured without a key inside the VPC
    model="meta-llama/Llama-3.1-8B-Instruct",
)
print(llm.invoke("Summarise: ...").content)
```

In LangGraph, this `llm` is used inside nodes exactly like a Bedrock model, which lets you mix self-hosted and Bedrock models in one graph.

### Credentials on EC2

Code on the instance uses `boto3.client("s3")` with no keys: the instance profile provides them through IMDSv2. Never copy `~/.aws/credentials` onto an instance.

### Docker on EC2

Run containers directly (`docker run --gpus all ...` with the NVIDIA container toolkit on GPU AMIs), or let ECS/EKS schedule containers onto EC2 instances (Topics 27-28).

---

## PART F: Practical Implementation

> **Cost warning:** launching an instance is **billable** (a `t3.micro`/`t4g.micro` may be covered by free credits/allowances on new accounts; GPUs are not cheap). Public IPv4 addresses are billed hourly. **Terminate everything at the end.**

### 1. Prerequisites

SSO profile `learn`; a default VPC in `ap-south-1` (new accounts have one); an IAM role for SSM.

### 2. Create the SSM role (console)

IAM → Roles → Create role → AWS service → **EC2** → attach `AmazonSSMManagedInstanceCore` → name `lab-ssm-role`. (The console automatically creates an instance profile with the same name.)

### 3. Launch an instance (console)

1. EC2 → **Launch instance** → Name `lab-box`.
2. AMI: **Amazon Linux 2023**. Instance type: **t3.micro** (or t4g.micro for ARM).
3. Key pair: **Proceed without a key pair** (we'll use Session Manager).
4. Network: default VPC, a subnet, auto-assign public IP enabled (needed for SSM without VPC endpoints), security group with **no inbound rules**.
5. Storage: 8 GiB gp3, encrypted.
6. Advanced details: IAM instance profile `lab-ssm-role`; **Metadata version: V2 only**.
7. User data:

```bash
#!/bin/bash
dnf install -y python3-pip
pip3 install fastapi uvicorn
```

8. Launch. After a couple of minutes: select instance → **Connect** → **Session Manager** → Connect.

### 4. CLI

```powershell
# Find the latest Amazon Linux 2023 AMI via the public SSM parameter
aws ssm get-parameter --region ap-south-1 --profile learn `
  --name /aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 `
  --query "Parameter.Value" --output text

aws ec2 describe-instances --profile learn --region ap-south-1 `
  --filters "Name=tag:Name,Values=lab-box" `
  --query "Reservations[].Instances[].[InstanceId,State.Name,InstanceType,Placement.AvailabilityZone]" --output table

aws ssm start-session --target i-0123456789abcdef0 --profile learn --region ap-south-1   # needs the Session Manager plugin

aws ec2 stop-instances --instance-ids i-0123456789abcdef0 --profile learn --region ap-south-1
aws ec2 terminate-instances --instance-ids i-0123456789abcdef0 --profile learn --region ap-south-1
```

| Command | What it does |
|---|---|
| `ssm get-parameter .../al2023-ami...` | Returns the current AMI ID (AMI IDs differ per Region and change over time) |
| `describe-instances` | Lists instances; filters + query narrow the output |
| `ssm start-session` | Shell access without SSH |
| `stop-instances` | Stops compute billing (EBS still billed) |
| `terminate-instances` | Deletes the instance |

### 5. Python/boto3: list running instances and their monthly-cost risk

```python
"""ec2_audit.py - find running instances so nothing is forgotten."""
import boto3

ec2 = boto3.Session(profile_name="learn", region_name="ap-south-1").client("ec2")
paginator = ec2.get_paginator("describe_instances")
for page in paginator.paginate(Filters=[{"Name": "instance-state-name", "Values": ["running"]}]):
    for res in page["Reservations"]:
        for inst in res["Instances"]:
            name = next((t["Value"] for t in inst.get("Tags", []) if t["Key"] == "Name"), "-")
            imds = inst["MetadataOptions"]["HttpTokens"]
            print(f'{inst["InstanceId"]} {inst["InstanceType"]:12} {name:15} IMDS={imds}')
```

### 6. Project structure

```
ec2-lab/
├── user-data.sh
├── ec2_audit.py
└── requirements.txt
```

### 7. IAM permissions

For you: `ec2:RunInstances`, `ec2:Describe*`, `ec2:StopInstances`, `ec2:TerminateInstances`, `ec2:CreateTags`, `iam:PassRole` (on `lab-ssm-role` only), `ssm:StartSession`. For the instance: `AmazonSSMManagedInstanceCore`.

### 8. Network setup

Default VPC public subnet for this lab. Production: private subnets + SSM VPC interface endpoints (`ssm`, `ssmmessages`, `ec2messages`) or NAT (Topic 6).

### 9. Security best practices

IMDSv2 required, no inbound SSH, Session Manager, encrypted EBS, least-privilege role, patching, Inspector, private subnets, tagging for ownership.

### 10. Common errors

| Error | Cause | Fix |
|---|---|---|
| `UnauthorizedOperation` with an encoded message | Missing permission (often `iam:PassRole`) | Decode with `aws sts decode-authorization-message` |
| `InsufficientInstanceCapacity` | No capacity for that type in that AZ | Try another AZ/type, or Capacity Reservations |
| `VcpuLimitExceeded` / `MaxSpotInstanceCountExceeded` | Account vCPU quota (common for GPUs) | Request a quota increase in Service Quotas |
| Session Manager not available | No role/agent, no route to SSM endpoints | Attach role, public IP/NAT or VPC endpoints, wait a few minutes |
| Can't reach app on port | Security group or app bound to 127.0.0.1 | Fix SG; bind to `0.0.0.0` |
| `InvalidAMIID.NotFound` | AMI from another Region | Look up per Region |

### 11. Debugging

- **Instance status checks** (system vs instance).
- **Get system log** / **EC2 serial console** for boot problems.
- `/var/log/cloud-init-output.log` for user-data output.
- CloudWatch agent for memory/disk metrics (not collected by default).

### 12. Cost considerations

Per-second compute, EBS, snapshots, public IPv4, data transfer. Use Savings Plans for baseline, Spot for interruptible jobs, right-size with Compute Optimizer, stop dev instances at night (Instance Scheduler), and alarm on GPU spend.

### 13. Cleanup

Terminate the instance; check **Volumes** for leftover unattached EBS volumes; release any Elastic IPs; delete snapshots/AMIs you created; delete the role if no longer needed.

### Development vs production

| Development | Production |
|---|---|
| Single instance in default VPC | ASG across AZs in private subnets behind ALB |
| Manual setup | Launch templates, golden AMIs, IaC |
| On-Demand | Savings Plans + Spot mix |
| Console access | Session Manager with logging, no SSH |

---

## PART G: Interview Preparation

**Question 1: When would you self-host an LLM on EC2 instead of using Bedrock?**

**Answer:**
Bedrock is my default: no infrastructure, pay per token, managed scaling and security, and many models. I'd consider EC2 (or SageMaker/EKS on GPU instances) when: I need a model Bedrock doesn't offer, including my own fine-tuned open-weights model with a specific serving stack; I need full control of the inference engine (vLLM settings, custom decoding, LoRA adapters swapping); usage is very high and steady so a well-utilised GPU fleet is cheaper per token than on-demand pricing; or there are strict isolation requirements. The trade-off is that I own capacity planning, GPU availability, scaling, patching, monitoring and the cost of idle GPUs.

**Why:**
Interviewers test whether you can weigh managed vs self-managed with cost and operations in mind.

**Real-world example:**
A company serving millions of daily classification requests with a fine-tuned 8B model on an auto-scaled `g6` fleet with vLLM.

**Possible follow-up question:**
How would you estimate which is cheaper?

**Follow-up answer:**
Compute cost per million tokens for both: for EC2, instance hourly cost divided by measured tokens per hour at realistic utilisation (including idle time and redundancy across AZs); for Bedrock, the model's input/output token prices for my average prompt and response sizes. Include engineering and operations time. Self-hosting usually only wins with high, steady utilisation.

---

**Question 2: What are the EC2 purchasing options and how would you use them for an AI platform?**

**Answer:**
On-Demand for experiments and unpredictable workloads; Savings Plans (or Reserved Instances) for steady baseline usage with 1- or 3-year commitments; Spot for interruptible work at large discounts with a two-minute interruption notice; Capacity Reservations or Capacity Blocks for ML to guarantee GPU capacity for planned training runs. For an AI platform I'd put the always-on API baseline under a Compute Savings Plan, run batch embedding and checkpointed training on Spot with multiple instance types, and use On-Demand for burst capacity.

**Why:**
Cost optimisation is a core expectation at 3-5 years.

**Real-world example:**
Nightly re-embedding of a 50-million-chunk corpus on Spot `g5`/`g6` instances, processing from an SQS queue so interrupted work is retried.

**Possible follow-up question:**
How do you handle Spot interruptions?

**Follow-up answer:**
Design work to be idempotent and resumable: pull tasks from a queue, checkpoint training to S3 regularly, listen for the interruption notice (via instance metadata or EventBridge) to finish or hand back the current task, and diversify across instance types and AZs to reduce interruption likelihood.

---

**Question 3: What is IMDSv2 and why does it matter?**

**Answer:**
The Instance Metadata Service provides instance information and the temporary credentials of the instance role at `169.254.169.254`. IMDSv1 answered simple GET requests, which allowed server-side request forgery (SSRF) bugs in an application to steal role credentials. IMDSv2 requires a session token obtained with a PUT request and sent in a header, and limits hops, which blocks most SSRF attacks. You enforce it with `HttpTokens=required` on instances and launch templates, and can enforce it account-wide.

**Why:**
A real breach pattern; shows security awareness.

**Real-world example:**
An AI app that fetches user-supplied URLs (a "summarise this web page" tool) is a classic SSRF risk; IMDSv2 prevents it from leaking the instance role credentials.

**Possible follow-up question:**
What else would you do for that URL-fetching tool?

**Follow-up answer:**
Validate and allow-list URL schemes and hosts, block private and link-local IP ranges after DNS resolution, run the fetcher with a minimal role (or none), and put it in an isolated subnet with egress controls.

---

**Question 4: Your GPU instances in an Auto Scaling group take 10 minutes to become healthy. How do you improve scaling?**

**Answer:**
Reduce startup time and avoid scaling too late: bake dependencies and drivers into a custom AMI; cache model weights on the AMI or an EBS volume created from a snapshot, or download them in parallel from S3; use warm pools in the ASG so pre-initialised stopped instances can start quickly; keep a higher minimum capacity during business hours with scheduled scaling; scale on leading indicators such as queue depth or pending requests instead of CPU; and set the health check grace period correctly so instances aren't killed while loading.

**Why:**
GPU cold starts are a real production pain point.

**Real-world example:**
A team cut instance readiness from 9 minutes to under 2 by baking the model into the AMI and using an ASG warm pool.

**Possible follow-up question:**
What happens to user requests during the scale-out gap?

**Follow-up answer:**
They should be queued or rejected gracefully: apply backpressure (429 with retry-after), use an async job queue for non-interactive work, and possibly route overflow to a managed fallback such as a Bedrock model.

---

## PART H: Production Notes and Troubleshooting

### Production recommendations

- Immutable infrastructure: golden AMIs + launch templates, replace instead of patching by hand.
- ASGs across ≥2 AZs, multiple instance types for capacity resilience.
- Private subnets, ALB in front, Session Manager for access.
- Tags for owner, cost centre, environment; automated stop schedules for dev.
- Encrypted EBS by default; regular snapshots via AWS Backup or Data Lifecycle Manager.

### Security vulnerabilities and prevention

| Vulnerability | Prevention |
|---|---|
| SSRF stealing role credentials | IMDSv2 required |
| Open SSH to the world | No port 22; Session Manager |
| Unpatched OS | Patch Manager, Inspector, golden AMI pipeline |
| Over-privileged instance role | Least privilege; separate roles per app |
| Secrets in user data | Use Secrets Manager (user data is readable from metadata) |

### Performance and scalability

Right-size via Compute Optimizer; scale on meaningful metrics; for GPU inference, measure tokens/sec and latency percentiles under load; use placement groups and EFA for distributed training.

### Common mistakes

Forgetting to terminate GPU instances; leaving unattached EBS volumes; storing data on instance store and stopping the instance; hard-coding AMI IDs; scaling on CPU for GPU-bound workloads.

### Troubleshooting table

| Symptom | Check |
|---|---|
| Instance fails status check | System log, serial console, recent user data |
| App unreachable | SG inbound, NACLs, route tables, app bind address, target group health |
| High latency on GPU | GPU memory saturation, batch sizes, KV cache, CPU bottleneck in tokenisation |
| Unexpected bill | Running instances in other Regions, EBS, IPv4 addresses, snapshots |

### Cost optimisation and fault tolerance

Savings Plans + Spot + right-sizing; multi-AZ ASGs; health checks replacing failed instances automatically.

---

## PART I: Quick Revision

**Important points**

1. EC2 = virtual machines; you manage the OS (IaaS).
2. Instance type = hardware; AMI = software template; EBS = durable disk; instance store = temporary.
3. Stopped instances don't pay compute but EBS still bills.
4. On-Demand, Savings Plans, Spot (2-minute interruption), Capacity Reservations/Blocks.
5. Roles via instance profiles + IMDSv2; access via Session Manager.
6. GPU families: g (inference), p (training), inf (Inferentia), trn (Trainium).

**Key terminology:** instance type, AMI, EBS, gp3, instance store, snapshot, security group, key pair, instance profile, IMDSv2, user data, launch template, Auto Scaling group, Spot, Savings Plans, placement group, EFA, Session Manager.

**Interview concepts:** EC2 vs Bedrock for LLMs; purchasing options; IMDSv2/SSRF; GPU scaling and cold starts.

**Real-world takeaway:** self-host models on EC2 only when control, model choice or steady high volume justify owning GPU operations.

**Common mistakes:** forgotten GPU instances, unattached volumes, scaling on the wrong metric, secrets in user data.

**Production considerations:** golden AMIs, multi-AZ ASGs, private subnets, Spot for batch, Savings Plans for baseline.

**Next topic:** [Topic 6: Amazon VPC](06-amazon-vpc.md)

---

### References

- [What is Amazon EC2?](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/concepts.html)
- [Instance lifecycle](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-lifecycle.html)
- [Instance types](https://aws.amazon.com/ec2/instance-types/)
- [Use IMDSv2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-IMDS-existing-instances.html)
- [EC2 Auto Scaling](https://docs.aws.amazon.com/autoscaling/ec2/userguide/what-is-amazon-ec2-auto-scaling.html)
- [Spot Instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-spot-instances.html)
- [AWS Systems Manager Session Manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html)
