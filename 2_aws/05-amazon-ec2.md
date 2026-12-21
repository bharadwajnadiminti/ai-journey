# 05 — Amazon EC2: Virtual Machines and AI Workloads

![EC2 application hosting](assets/05-amazon-ec2.svg)


**Level:** 1 — AWS Core Fundamentals

## A. Topic overview

Amazon Elastic Compute Cloud (EC2) provides resizable virtual servers called instances. Engineers choose the operating system, compute family, storage and network configuration.

EC2 can host Python services, FastAPI APIs, LangChain/LangGraph workflows, custom inference servers and processing workers.

## B. Important concepts

| Concept | Meaning |
|---|---|
| Instance | Running virtual machine |
| AMI | Image/template used to launch an instance |
| Instance family | CPU, memory or accelerator profile |
| EBS | Persistent block storage |
| User data | Bootstrap script executed during launch |
| Key pair | SSH key configuration for supported login |
| Security Group | Stateful virtual firewall |
| Auto Scaling Group | Maintains desired instance capacity |

### Instance families

- **T:** burstable general-purpose; development and low/variable workloads.
- **M:** balanced compute and memory; common application servers.
- **C:** compute-intensive workloads.
- **R/X:** memory-heavy workloads.
- **G/P:** GPU-accelerated workloads; choose according to model and framework needs.

A Bedrock client generally does not need an EC2 GPU because managed inference runs in Bedrock. The API/orchestration server may need only CPU and memory.

### EC2-hosted RAG architecture

```mermaid
flowchart TD
  U[Users] --> ALB[Application Load Balancer]
  ALB --> EC2[EC2: FastAPI + LangChain]
  EC2 --> OS[(OpenSearch vector index)]
  EC2 --> BR[Amazon Bedrock API]
  EC2 --> S3[(S3 source documents)]
  EC2 --- EBS[(EBS volume)]
```

## C. AI Engineering use case

A team deploys a FastAPI and LangChain RAG service on EC2 in a private subnet. An internet-facing load balancer receives HTTPS traffic and forwards it to the instance. The instance role provides AWS access. OpenSearch and S3 remain separate services.

For production, add health checks, process supervision or containers, patching, monitoring, backups and multi-AZ capacity. EC2 gives flexibility but creates operating-system and capacity-management responsibilities.

## D. Integration

- **Python/FastAPI:** run API and worker processes.
- **LangChain/LangGraph:** host application orchestration.
- **Boto3:** call S3, Bedrock and other AWS APIs using an instance profile role.
- **Docker/ECS:** move to container orchestration when appropriate.
- **CloudWatch:** collect logs, metrics and alarms.
- **VPC/Security Groups:** control network reachability.

Illustrative commands (not a full production deployment):

```bash
ssh -i developer-key.pem ubuntu@<EC2_PUBLIC_IP>
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

Do not expose a development server directly to the internet. Use a production server configuration behind a load balancer and TLS.

## E. Interview questions and answers

### Question 1: What is EC2 and how is it used in AI applications?

**Answer:** EC2 provides virtual machines for application and processing workloads. It can host Python APIs, RAG orchestration, custom inference servers and background workers. Engineers manage the OS, runtime, sizing and patching.

### Question 2: What is the difference between an AMI and an EC2 instance?

**Answer:** An AMI is a template containing the operating system and launch baseline. An EC2 instance is the running virtual machine launched from that image.

### Question 3: Which EC2 family would you choose for a Bedrock-based RAG API?

**Answer:** I would benchmark a general-purpose instance first because the server mainly handles HTTP requests, retrieval orchestration and network calls. A GPU is generally unnecessary when Bedrock performs inference. Final sizing should follow load tests and CPU/memory metrics.

### Question 4: What is the difference between EC2 and Lambda?

**Answer:** EC2 provides a persistent virtual machine with control over the OS and runtime. Lambda executes event-driven functions on managed infrastructure. EC2 suits long-running or highly customised workloads; Lambda suits bounded event-driven tasks, subject to service limits.

### Question 5: How would you secure an EC2-hosted FastAPI service?

**Answer:** Use private subnets, a load balancer with TLS, restrictive Security Groups, an instance role, Systems Manager Session Manager where possible, patched images, encrypted EBS, Secrets Manager and CloudWatch monitoring. Avoid public SSH and hardcoded credentials.

## F. Quick revision

- EC2 = virtual server.
- AMI = launch image.
- EBS = persistent block storage.
- Instance family determines compute/memory/GPU characteristics.
- Roles provide AWS API credentials to workloads.
- **Takeaway:** EC2 runs the AI application; managed AI and data services can handle inference and storage separately.

**Next:** [06 — Amazon VPC](06-amazon-vpc.md)

## References

- [Amazon EC2 User Guide](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/concepts.html)
- [EC2 instance types](https://aws.amazon.com/ec2/instance-types/)
- [EC2 IAM roles](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html)

## G. Production EC2 design and operational choices

### 1. Build repeatable instances

Avoid manually configuring every server. Use a launch template and a controlled AMI or bootstrapping process. Keep application configuration outside the AMI where possible, and deploy versioned artefacts so a replacement instance can be created consistently.

### 2. Scale horizontally

A stateless FastAPI tier can run multiple EC2 instances in an Auto Scaling Group behind an Application Load Balancer. Health checks should test whether the service can actually receive traffic, not only whether the operating system is running.

Store sessions, job state and user history in managed services rather than local instance memory so another instance can serve the next request.

### 3. Protect the host

- Use an instance profile role with least privilege.
- Prefer Systems Manager Session Manager for administrative access when configured.
- Restrict inbound access; avoid exposing SSH to the world.
- Patch the OS and application dependencies.
- Encrypt EBS volumes and snapshots.
- Send logs and metrics to CloudWatch.
- Use IMDSv2 where required by your security baseline.

### 4. Choose compute for the actual bottleneck

For a Bedrock-backed service, EC2 may spend most of its time waiting on network calls and orchestrating requests. General-purpose CPU may be enough. For self-hosted inference, GPU memory, model size, quantisation, sequence length and concurrency drive the instance choice.

### 5. EC2 vs managed alternatives

| Choice | Use when |
|---|---|
| EC2 | Need OS control, special drivers, persistent processes or custom host configuration |
| ECS on Fargate | Need containers without managing EC2 hosts |
| ECS on EC2 | Need container orchestration and control over underlying instance capacity |
| Lambda | Event-driven processing fits function limits |
| SageMaker | Need managed ML training and inference lifecycle |
| Bedrock | A supported foundation model can be consumed as a managed API |

## H. EC2 troubleshooting and common mistakes

- **Unhealthy target:** inspect process status, target port, health check path, Security Groups and app startup logs.
- **No outbound connectivity:** inspect route table, NAT Gateway, DNS and egress rules.
- **AWS API denied:** verify instance profile association and STS caller identity.
- **Unexpected costs:** check idle instances, unattached EBS volumes, snapshots, public IPv4, load balancers and data transfer.
- **Instance replacement loses state:** move durable files to S3/EBS or managed databases; do not rely on ephemeral instance storage.
- **GPU underutilised:** profile actual inference workload and consider Bedrock or managed serving before paying for a GPU instance.

### Mini scenario: scale a RAG API

Traffic increases from 20 to 200 concurrent requests. First determine whether the bottleneck is CPU, memory, connection pool, OpenSearch latency, Bedrock throttling or request queueing. Add instances only when application compute is the constraint. Otherwise scaling EC2 may increase cost without improving end-to-end latency.
