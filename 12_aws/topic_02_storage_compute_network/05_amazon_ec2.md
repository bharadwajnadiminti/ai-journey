# 5: Amazon EC2

**[Topic 2: Storage, compute and network](../README.md#topic-2-storage-compute-and-network)** · **Sub-topic 5 of 42** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [4: Amazon S3](04_amazon_s3.md) · **Next:** [6: Amazon VPC](06_amazon_vpc.md)

---

## PART A: Topic Overview

### What EC2 is, explained from scratch

Your laptop has a processor, memory, a disk and an operating system. **Amazon EC2** (Elastic Compute Cloud) gives you the same thing in an AWS data centre. You choose how strong it should be, click a button, and about a minute later you have a computer that you can use over the network.

Such a rented computer is called an **instance**. It's a **virtual machine**: one large physical server is divided so that several customers can use parts of it, without seeing each other. To you, it looks like your own computer. You can install Python, start programs and restart it.

You pay for as long as it runs, counted in seconds. When you don't need it any more, you delete it, and the costs for the computer end.

### Do you need this if there's Bedrock and Lambda?

It's a fair question. If you call an LLM through Bedrock and run your code in Lambda or containers, you may never start an EC2 instance yourself. Many AI applications work completely without it.

But there are situations in which an AI Engineer needs a real server:

**You want to run an open model yourself.** Your company fine-tuned a Qwen or Llama model, or its data may not be sent to any model service. Then you need a machine with a graphics card (GPU) on which you start the model with software such as vLLM.

**You need to process very large amounts at a low price.** Ten million documents need embeddings. A GPU that runs for one night can be cheaper than ten million API calls.

**You're training a model** and need full control over drivers and libraries.

**A program must run for a very long time** or keep a lot of data in memory.

There's one more reason, even if none of these apply. Containers, SageMaker and Kubernetes often use EC2 instances in the background. If you know what an instance type or a disk is, these services are much easier to understand.

### What it replaces

Earlier, a team that needed a GPU server had to order one. That took weeks and a large budget. If the project ended after three months, the server stayed in the cellar. If the project was a success, one server wasn't enough.

With EC2, you rent a GPU for an afternoon, compare two models and delete it again. The experiment costs a few hundred or a few thousand rupees instead of several lakhs.

### The price of freedom

On EC2, **you're the administrator**. AWS takes care of the building, the power and the hardware. Everything from the operating system upwards is your job: installing security updates, starting the program again after a crash, adding machines when more users come.

With Lambda, you do none of that. So the honest advice is: use EC2 when you need the control, and not because it feels familiar.

| Your task | Usually the better choice |
|---|---|
| A short Python function that reacts to an event | Lambda ([sub-topic 10](../topic_03_serverless_applications/10_lambda.md)) |
| A FastAPI application in a container | ECS with Fargate ([sub-topic 27](../topic_06_containers_on_aws/27_ecs_fargate.md)) |
| Calling an LLM that Bedrock offers | Bedrock ([sub-topic 15](../topic_04_bedrock/15_bedrock_architecture.md)) |
| Training or serving a model without managing servers | SageMaker AI ([sub-topic 30](../topic_07_sagemaker/30_sagemaker_overview.md)) |
| Your own model on a GPU with full control over the software | **EC2** |

---

## PART B: Important Concepts, Explained One at a Time

### 1. What you decide when you start an instance

When you click **Launch instance**, a long form appears. It looks complicated, but it asks only six questions:

1. **Which software should be on it at the start?** This is the AMI.
2. **How strong should it be?** This is the instance type.
3. **How large should its disk be?** This is the EBS volume.
4. **Where in the network should it be?** This is the subnet.
5. **Who may connect to it?** This is the security group.
6. **What may it do in AWS?** This is the IAM role.

The next sections go through them one by one.

### 2. The AMI: the starting point

An **AMI** (Amazon Machine Image) is a template of a complete disk with an operating system and programs. You choose one, and your new instance starts as a copy of it.

There are simple ones with only Linux or Windows. For AI, the **AWS Deep Learning AMIs** are interesting. The GPU driver, CUDA and often PyTorch are already installed on them. Anyone who has installed GPU drivers by hand knows how many hours this saves, because the versions of driver, CUDA and PyTorch must fit together exactly.

You can also create your own AMI. You set up one instance as you need it, save it as an AMI, and then start ten identical ones.

### 3. The instance type: how strong the computer is

A name such as `g6.xlarge` looks cryptic, but follows a pattern:

- `g` is the **family**. It tells you what the machine is good at.
- `6` is the **generation**. A higher number means newer, and often better value for money.
- `xlarge` is the **size**. Each step up roughly doubles memory and processor power.

These are the families you should recognise:

**`t`** is small and cheap. It suits learning and small test servers. It can work fast for a short time but not permanently.

**`m`** is balanced and suits normal applications, such as an API. **`c`** has a strong processor, for example for splitting many PDFs. **`r`** has a lot of memory, for example for a large search index.

**`g`** has a graphics card and is the usual choice when you want to **run** a model. A `g6` has an NVIDIA L4 card with 24 GB of memory.

**`p`** has the largest graphics cards, such as the H100, often eight of them in one machine. It's for **training** large models and is extremely expensive.

**`inf` and `trn`** contain AI chips that AWS developed itself: Inferentia for running models, Trainium for training them. They can be cheaper, but your model must be prepared for them.

### 4. How to find out which GPU you need

It isn't the speed that decides first, but the **memory of the graphics card**. The whole model must fit in it. If it doesn't, it won't start.

You can estimate it. A model with 8 billion parameters normally uses 2 bytes for each. That's about 16 GB for the model itself. In addition, each running conversation needs space for its text. This memory is called the **KV cache**, and it grows with the number of users and the length of the texts.

So on a card with 24 GB, an 8B model fits, with several gigabytes left for conversations. A 70B model needs about 140 GB. That doesn't fit on this card, so you need several cards or a compressed version.

Compression is called **quantisation**. Each number is stored with fewer bits, for example with 4 instead of 16. The model needs only about a quarter of the space and loses a little quality. That's why quantised versions of open models are so popular.

```text
GPU with 24 GB

8B, 16 bit         [ model 16 GB ################ | free for conversations 8 GB ]     fits
8B, 4 bit          [ model 4 GB #### | free for conversations 20 GB             ]     fits, many users
70B, 16 bit        [ model 140 GB ###############################################################...    doesn't fit
```

**How to read this diagram**

Each line is one attempt to load a model onto the same card with 24 GB. The `#` signs show the memory that the model itself takes up, and to the right of it is what remains for the conversations (the KV cache).

1. **8B with 16 bit:** the model needs 16 GB. 8 GB remain. That works.
2. **8B with 4 bit:** each number takes up only a quarter of the space, so the model needs 4 GB. 20 GB remain. So many more users can talk to it at the same time.
3. **70B with 16 bit:** 140 GB. The line is longer than the card. The model doesn't start at all.

So you calculate in two steps. First: does the model fit? (Billions of parameters x 2 = GB with 16 bit.) Then: is there enough left for the number of conversations that I expect?

### 5. The disk: EBS

The disk of an instance is called an **EBS volume**. It isn't inside the machine but connected through the network. You don't notice this, but it has a practical result: the disk can exist without the instance. You can switch the machine off, start it tomorrow, and your files are still there.

A volume is always in one Availability Zone, and only an instance in the same zone can use it. To move it, you create a **snapshot**, a backup that's stored in S3, and make a new disk from it in another zone.

The usual type is **gp3**. An advantage is that you can order more speed without buying more space. This is useful for AI, because a 30 GB model that's loaded from a slow disk takes several minutes to start.

### 6. The fast disk that forgets everything

Some instances have an additional disk directly inside the server, called **instance store**. It's extremely fast. But when you **stop** the instance, everything on it is gone for good.

It's perfect for things that you can get again, such as a downloaded model or temporary training data. It's a disaster for results. People have trained for twelve hours, saved the model there, stopped the machine to save money and lost everything. Save results in S3.

### 7. Running, stopped, terminated

An instance can be in three states that you must be able to tell apart, because they decide what you pay:

**Running:** you pay for the computer and the disk.

**Stopped:** the computer is off. You no longer pay for it, but you still pay for the disk. You can start it again later. The normal disk keeps its data.

**Terminated:** the instance has been deleted for ever. The main disk is normally deleted too. Additional disks may remain, and they continue to cost money until you delete them.

For learning, this means: if you stop, you save most of the money. Only if you terminate and check the disks is everything over.

### 8. Four ways to pay

The same machine can have very different prices, depending on what you agree to.

**On-Demand** is the normal price. You start and stop when you like. It's right for tests.

**Savings Plans** are a contract for one or three years. You promise to use a certain amount per hour, and get a clearly lower price. This is worth it for something that runs all day, every day.

**Spot** uses machines that AWS currently has left over. They can be up to 90 percent cheaper. The condition: AWS can take them back with a warning of only two minutes. This is ideal for work that you can interrupt, such as creating embeddings for a million documents. If you note which documents are finished, a new machine continues where the old one stopped. It's not suitable for a chatbot that your customers are using at the moment.

**Capacity Blocks** let you reserve GPUs for a certain time in the future, for example for five days of training in March. Large GPUs are often sold out, so without a reservation, you may not get any on that day.

```mermaid
flowchart TB
    A{"What kind of work?"} -->|"a short test"| B["On-Demand"]
    A -->|"runs day and night<br/>for a year"| C["Savings Plan"]
    A -->|"may be interrupted"| D["Spot"]
    A -->|"large GPUs<br/>on fixed days"| E["Capacity Blocks"]
```

**How to read this diagram**

Begin at the question at the top, and follow the arrow that describes your work.

1. **A short test:** On-Demand. You pay the normal price per second and can stop at any time. For learning, this is always right.
2. **Runs day and night for a year:** a Savings Plan. You promise to use a certain amount per hour, and in return you pay clearly less. If you use less, you pay nevertheless.
3. **May be interrupted:** Spot. You get unused servers with a large discount, but AWS can take them back with two minutes' notice. This suits embedding a million documents, but not a chatbot.
4. **Large GPUs on fixed days:** Capacity Blocks. You reserve them like a hotel room, for example for a training run of three days.

In a real system, you mix them: the basic load with a Savings Plan, the peaks On-Demand, and the nightly jobs on Spot.

### 9. Giving the server permissions

Your program on the server should read files from S3. You already know from [2: IAM](../topic_01_foundations_and_iam/02_iam_fundamentals.md) that you don't put an access key there. You give the instance an IAM role. For EC2, it's wrapped in an **instance profile**.

Where does the program get the credentials? Every instance can ask a special address, `169.254.169.254`. It's available only from inside the instance and answers with information about it, including the temporary credentials of the role. This service is called **IMDS**, and boto3 uses it by itself.

There's a security problem you should know. Suppose your application can open web pages: a user enters an address, and your AI agent reads it. An attacker enters `http://169.254.169.254/...`, and your own program politely returns the credentials. This kind of attack is called **SSRF**.

The new version, **IMDSv2**, makes this much harder, because it first requires a special request to get a token, and such a simple trick can't do that. Always require IMDSv2. For an AI Engineer with agents that open web pages, this isn't a theoretical detail.

### 10. Connecting to the server

The old way is **SSH**: you create a key file, open port 22 and connect. The key can be lost, and an open port 22 is attacked by automated programs all day long.

The better way is **Session Manager**. You give the instance a role with the policy `AmazonSSMManagedInstanceCore`, and then you open a terminal in the browser or with the AWS CLI. There's no key and no open port. IAM decides who may connect, and the sessions can be recorded.

### 11. Preparing the server automatically

You could install everything by hand after each start. With ten servers, nobody wants to do that. So you can give an instance a script that runs on the first start. It's called **user data**. It can install packages, load the model from S3 and start your program.

One warning: never write passwords in this script. Anyone who has access to the instance can read it.

If you save all settings, from the AMI to the script, you get a **launch template**. From it, you can create the same server again and again.

### 12. More servers when there's more work

One server isn't enough, and you don't want to start new ones by hand at night. An **Auto Scaling group** does it for you. You say: "At least two, at most ten, spread over two zones." It then does two things:

- If a server breaks, it starts a new one.
- If there's more work, it starts additional ones, and it removes them again later.

How does it know that there's more work? You tell it which number to watch. For a normal API, this is often the processor load. **For an LLM server, that's the wrong number.** The GPU does the work, and the processor is bored. The group would never start new machines, although users wait for a long time. Use the number of waiting requests instead.

### 13. Why GPU servers start slowly

A Lambda function is ready in about a second. A GPU server needs several minutes: the machine starts, the driver is loaded, 16 GB of model are copied from S3, and then the model is loaded into the GPU.

This has a consequence for your design. If 500 users arrive at 9 o'clock, and you only start new servers then, the first users wait for minutes. So keep a minimum number of servers running, start additional ones before the rush, and reduce the start time by putting the model into the AMI.

### 14. What EC2 costs you

You pay for the running time, the disks (also for stopped instances), backups, public IPv4 addresses and data that goes out to the internet.

The most expensive beginner's mistake in all of AWS is a **forgotten GPU server**. You test on Friday afternoon, close the laptop and remember on Monday. The machine has run for more than 60 hours. Set a budget alarm, and terminate the instance on the same day.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: The parts of an instance

```mermaid
flowchart TB
    AMI["AMI<br/>operating system and programs"] --> I["EC2 instance<br/>type g6.xlarge<br/>in zone ap-south-1a"]
    UD["User data<br/>script for the first start"] --> I
    I --- EBS["EBS disk<br/>stays when you stop"]
    I --- IS["Instance store<br/>fast, lost when you stop"]
    SG["Security group<br/>who may connect"] --- I
    R["IAM role<br/>what it may do in AWS"] --- I
```

**How to read this diagram**

The instance is in the middle. Everything around it is one decision that you make in the launch form.

**Above it is what's used when it starts:**

1. The **AMI** is the template for the disk: operating system and installed programs.
2. The **user data** are your script. It runs once, at the first start, for example to install packages.

**Around it is what belongs to it while it runs:**

3. The **EBS disk** keeps its contents when you stop the instance.
4. The **instance store** is very fast, but it's empty after stopping. Only put things there that you can create again, such as a downloaded model.
5. The **security group** decides who may connect to it.
6. The **IAM role** decides what the programs on it may do in AWS.

The last two are often confused. The security group is about the network **into** the server, and the role is about the calls **from** the server to AWS.

Official reference: [What is Amazon EC2?](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/concepts.html)

### Diagram 2: The states of an instance

```mermaid
stateDiagram-v2
    [*] --> pending: launch
    pending --> running
    running --> stopping: stop
    stopping --> stopped
    stopped --> pending: start again
    running --> shutting_down: terminate
    stopped --> shutting_down: terminate
    shutting_down --> terminated
    terminated --> [*]
```

**How to read this diagram**

The boxes are the states of an instance, and the words on the arrows are what triggers the change. The black dot at the top is the beginning.

1. After **launch**, it's `pending` for a moment and then `running`. From now on, you pay.
2. **Stop** leads through `stopping` to `stopped`. You no longer pay for the server, but still for the EBS disk.
3. From `stopped`, an arrow leads back: **start again**. The disk is as you left it.
4. **Terminate** is possible from `running` and from `stopped`. After that, the instance is gone.

Now look at `terminated`: no arrow leads back from there. That's the difference that you have to know. Stop is "switch off", terminate is "throw away". By default, the root disk is deleted along with it.

Official page: [Amazon EC2 instance state changes](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-lifecycle.html)

### Diagram 3: A group of servers that adjusts itself

```mermaid
flowchart TB
    ALB["Load balancer<br/>distributes requests"] --> I1["Server in zone a"]
    ALB --> I2["Server in zone b"]
    ALB --> I3["Server in zone c"]
    CW["CloudWatch<br/>how many requests are waiting?"] --> ASG["Auto Scaling group<br/>at least 2, at most 10"]
    ASG -.->|"starts and removes"| I1
    ASG -.-> I2
    ASG -.-> I3
```

**How to read this diagram**

There are two kinds of lines, and each kind tells its own story.

**Solid lines at the top, the way of the requests:** a user's request arrives at the load balancer. It sends it to one of the three servers, each in a different zone.

**Solid and dotted lines at the bottom, the management:** CloudWatch measures how many requests are waiting. The Auto Scaling group reads this value and decides. Too many are waiting? It starts another server. Hardly anybody? It removes one. It always stays between 2 and 10.

The two don't do each other's work. The load balancer doesn't start any servers, and the Auto Scaling group doesn't distribute any requests. But they work together: a new server is automatically registered with the load balancer.

**Why at least 2?** So that one remains when the other one, or its whole zone, fails.

Official reference: [What is Amazon EC2 Auto Scaling?](https://docs.aws.amazon.com/autoscaling/ec2/userguide/what-is-amazon-ec2-auto-scaling.html)

---

## PART D: AI Engineering Use Case

### The business problem

A company in the healthcare sector wants to summarise doctors' notes with an LLM. By contract, the notes may be processed only on servers that the company controls. It wants to run an open model with 8 billion parameters in its own network. The system must continue to work when a server fails.

### The design

```mermaid
flowchart LR
    APP["FastAPI application"] --> ALB["Internal load balancer"]
    ALB --> G1["g6.xlarge with vLLM<br/>zone a"]
    ALB --> G2["g6.xlarge with vLLM<br/>zone b"]
    S3["S3: model files"] -->|"loaded at the start"| G1
    S3 --> G2
    G1 -->|"waiting requests"| CW["CloudWatch"]
    G2 --> CW
    CW --> ASG["Auto Scaling"]
```

**How to read this diagram**

Read the upper way first, from left to right, and then what happens underneath.

1. The FastAPI application sends the prompt to an **internal** load balancer. It can't be reached from the internet.
2. The load balancer distributes the requests to two GPU servers in two zones. vLLM runs on both, with the same model.
3. The arrows from **S3** are only used at the start: a new server loads the model files from there. It's several gigabytes, so it takes minutes and not seconds.
4. Both servers report to **CloudWatch** how many requests are waiting. If the number rises, Auto Scaling starts another server.

**Remember:** because the start takes minutes, scaling has to begin early, before the users notice anything. That's why the number of waiting requests is measured and not the processor load, which says little with a GPU model.

### Building it, decision by decision

**Which machine?** The model needs about 16 GB. The L4 card in a `g6.xlarge` has 24 GB. This leaves space for several notes at a time. The team doesn't rely on the calculation. It rents one machine for a day, sends real, anonymised notes with 1, 5, 10 and 20 requests at the same time, and measures how long the answers take.

**Which software?** They choose the Deep Learning AMI so that the driver and CUDA fit together, and **vLLM** to run the model. vLLM has an important ability: it doesn't work through the requests one after the other, but handles many at the same time and puts new ones in as soon as others are finished. This is called **continuous batching**. The same GPU can serve many times more users this way. vLLM also offers the same interface as the OpenAI API, so the application hardly needs to be changed.

**How does the model get onto the server?** The files are in S3. A script loads them when the server starts. The server gets a role that may read exactly this folder and nothing else.

**How many servers?** At least two, in two zones. Not because the traffic requires it, but because one can fail at any time.

**Who can reach them?** The servers have no public address. Their security group accepts connections on port 8000 only from the load balancer. Engineers connect through Session Manager.

### Following one request

A doctor presses "Summarise". The FastAPI application sends the text to the load balancer. This chooses a server that has reported itself as healthy. vLLM adds the request to those it's already processing and returns the text piece by piece. The note never left the company's network in AWS.

### What can go wrong

**A server crashes.** The load balancer notices this because `/health` no longer answers, and sends all requests to the second one. The Auto Scaling group starts a replacement. This takes some minutes, during which the second one works alone.

**The new server receives requests too early.** The machine is running, but the model isn't loaded yet. So `/health` may answer "OK" only when the model is ready.

**There are no GPUs available.** AWS answers with `InsufficientInstanceCapacity`. The team therefore allows several types, for example `g6` and `g5`, in several zones.

**It's too expensive.** Two servers run at night although nobody works. The team moves the summaries that aren't urgent to a second group with Spot machines, and reduces the main group in the evening.

### The question you should ask first

Would Bedrock have been enough? With Bedrock, your data also isn't used to train the models, and it can be reached without using the public internet. It requires no servers, and you pay only for what you use. In this case, the contract required the company's own servers. If there's no such reason, calculate honestly: a GPU costs money for 24 hours, even if only ten people ask something. Running your own model usually pays off only with constant, high usage or a special model.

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

Run containers directly (`docker run --gpus all ...` with the NVIDIA container toolkit on GPU AMIs), or let ECS/EKS schedule containers onto EC2 instances ([27: ECS and Fargate](../topic_06_containers_on_aws/27_ecs_fargate.md) and [28: EKS](../topic_06_containers_on_aws/28_eks.md)).

---

## PART F: Practical Implementation

> **Cost warning:** launching an instance is **billable** (a `t3.micro`/`t4g.micro` may be covered by free credits/allowances on new accounts; GPUs are not cheap). Public IPv4 addresses are billed hourly. **Terminate everything at the end.**

### 1. Prerequisites

SSO profile `learn`; a default VPC in `ap-south-1` (new accounts have one); an IAM role for SSM.

### 2. Create the SSM role (console)

Open **IAM > Roles > Create role**, choose **AWS service** and **EC2**, attach `AmazonSSMManagedInstanceCore`, and name the role `lab-ssm-role`. (The console automatically creates an instance profile with the same name.)

### 3. Launch an instance (console)

1. EC2 > **Launch instance** > Name `lab-box`.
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

8. Launch. After a couple of minutes: select the instance and choose **Connect > Session Manager > Connect**.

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

Default VPC public subnet for this lab. Production: private subnets + SSM VPC interface endpoints (`ssm`, `ssmmessages`, `ec2messages`) or NAT ([6: Amazon VPC](06_amazon_vpc.md)).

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
| Manual setup | Launch templates, golden AMIs, infrastructure as code |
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

### What to do in real projects

**Treat servers as replaceable.** Don't log in to a server to repair something by hand. Nobody will know what you did, and the next new server won't have the change. Change the AMI or the template, and replace the server.

**Place servers in private subnets** ([6: Amazon VPC](06_amazon_vpc.md)) with a load balancer in front.

**Encrypt all disks.** There's one setting for this for the whole account in each Region.

**Label everything** with the owner, project and environment. When you find a GPU server in the bill, you want to know whom to ask.

**Switch off test machines automatically** in the evening.

### How servers are attacked

Three doors are most often open. An open port 22: use Session Manager. An old operating system with known weaknesses: replace the AMI regularly, and let Amazon Inspector search for them. And credentials that are stolen through IMDS: require IMDSv2 and give the role few permissions.

For AI Engineers, there's a fourth: a Jupyter notebook or a model server that listens on a public address without a password. Automated programs find such ports quickly. Then someone else uses your GPU or reads your data.

### Making it faster and cheaper

Measure before you choose a larger machine. If the GPU is hardly busy, look for the problem in the CPU, in splitting the text or in the settings of vLLM. For normal applications without a GPU, look at the types with **Graviton** processors, recognisable by the `g` after the number, as in `m7g`. They're often cheaper for the same performance, but your Docker image must be built for ARM.

### When something doesn't work

| What you notice | What to check |
|---|---|
| The application can't be reached | The security group, and whether the program listens on `0.0.0.0` and not on `127.0.0.1` |
| `InsufficientInstanceCapacity` | AWS has no free machine of this type. Try another zone or type |
| `VcpuLimitExceeded` | Your account's limit. For GPUs it's often 0 at first. Request an increase early |
| `CUDA out of memory` | The model or the conversations need more than the card has. Use a smaller or quantised model, or allow shorter texts |
| Session Manager can't connect | The role is missing `AmazonSSMManagedInstanceCore`, or the server has no path to the service |
| The script didn't run at the start | Read `/var/log/cloud-init-output.log` on the server |
| Costs although everything is stopped | Disks, backups, public IP addresses, and machines in other Regions |

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. EC2 gives you a virtual computer. AWS takes care of the hardware, and you take care of everything from the operating system upwards.
2. For running a model, the memory of the graphics card comes first. About 2 GB per billion parameters, plus space for the conversations.
3. A stopped instance still costs money for its disk. Data on the instance store is lost when you stop.
4. Spot machines are very cheap and can disappear after two minutes' warning, so use them for work that can be interrupted.
5. The server gets its permissions from a role, and IMDSv2 protects these credentials.
6. An LLM server should grow according to the number of waiting requests, not according to the processor load.
7. GPU servers need minutes to start. Plan for this.

**What a real AI Engineer takes away:** running your own model means running servers, day and night. Do it when data rules, a special model or constant high usage really require it. Otherwise, Bedrock saves you this work.

---

### References

- [What is Amazon EC2?](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/concepts.html)
- [Instance lifecycle](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-lifecycle.html)
- [Instance types](https://aws.amazon.com/ec2/instance-types/)
- [Use IMDSv2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-IMDS-existing-instances.html)
- [EC2 Auto Scaling](https://docs.aws.amazon.com/autoscaling/ec2/userguide/what-is-amazon-ec2-auto-scaling.html)
- [Spot Instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-spot-instances.html)
- [AWS Systems Manager Session Manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html)

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Storage, compute and network.

**Previous:** [4: Amazon S3](04_amazon_s3.md) · **Next:** [6: Amazon VPC](06_amazon_vpc.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_02_storage_compute_network/05_amazon_ec2.md)*
