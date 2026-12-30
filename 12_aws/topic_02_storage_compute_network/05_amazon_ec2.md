# 5: Amazon EC2

**[Topic 2: Storage, compute and network](../README.md#topic-2-storage-compute-and-network)** · **Sub-topic 5 of 43** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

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

### boto3: start a server with a few lines of code

This program answers the six questions from [Part B](#1-what-you-decide-when-you-start-an-instance) in code instead of in a form. Starting an instance costs money, so read it first, and only run it if you want to do the lab in Part F this way:

```python
import boto3

ec2 = boto3.Session(profile_name="learn", region_name="ap-south-1").client("ec2")

response = ec2.run_instances(
    ImageId="resolve:ssm:/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64",
    InstanceType="t3.micro",
    MinCount=1, MaxCount=1,
    IamInstanceProfile={"Name": "lab-ssm-role"},
    MetadataOptions={"HttpTokens": "required"},   # only IMDSv2
    TagSpecifications=[{"ResourceType": "instance",
                        "Tags": [{"Key": "Name", "Value": "lab-box"}, {"Key": "env", "Value": "dev"}]}],
)
instance_id = response["Instances"][0]["InstanceId"]
ec2.get_waiter("instance_running").wait(InstanceIds=[instance_id])
print("running:", instance_id)
```

- **`ImageId`** is the AMI. Every AMI has its own ID in each Region, and AWS publishes a new one with every update. So instead of copying an ID that's outdated next month, this line says "take the newest Amazon Linux 2023". AWS keeps the current ID under this long name in a service called Parameter Store.
- **`MinCount` and `MaxCount`** say how many instances you want. With 5 and 10, AWS would start up to ten, and refuse the order if it can't start at least five.
- **`IamInstanceProfile`** is the role for the server. You'll create it in Part F.
- **`HttpTokens="required"`** switches off the old, insecure version of the metadata service.
- **The tags** are labels. They cost nothing, and in half a year, they'll tell you who started this server and why.

The **waiter** at the end asks AWS every few seconds until the instance is running. "Running" only means that the machine is switched on. Your own program on it may still need a few minutes.

### FastAPI and LangChain: use a model that runs on your own server

If you run an open model yourself, you usually take **vLLM**, a program that makes a model available on a server for many users at once. It speaks the same language as the API of OpenAI. So you use the class for OpenAI in LangChain, and only change the address:

```python
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    base_url="http://internal-llm-alb.example.internal/v1",
    api_key="not-needed",
    model="meta-llama/Llama-3.1-8B-Instruct",
)
print(llm.invoke("Summarise this ticket in one sentence: ...").content)
```

`base_url` is the address of the load balancer in front of your GPU servers. It's only reachable inside your own network. The class insists on an `api_key`, so you give it any text. If other teams can reach this address too, set a real key in vLLM.

In LangGraph, you use this `llm` exactly like a model from Bedrock. So you can mix them in one graph: a small model of your own sorts the requests, and only the difficult ones go to a large model in Bedrock.

### Credentials: the server already has them

Code on the instance simply writes `boto3.client("s3")`, without a key and without a profile. boto3 fetches the temporary credentials of the role from the metadata service and renews them in time. Never copy the folder `.aws` from your laptop to a server. Everybody who can log in to this server could then work with your personal rights.

### Docker on a server with a GPU

You can start your containers directly on the instance with `docker run --gpus all`. For this, the machine needs the **NVIDIA Container Toolkit**, which connects the containers with the graphics card. On the Deep Learning AMIs, it's already installed. With one server, this is enough. As soon as you have several, you'd have to decide yourself which container runs where, and restart it when it crashes. That's the job of ECS or EKS, and both can use your EC2 instances ([27: ECS and Fargate](../topic_06_containers_on_aws/27_ecs_fargate.md) and [28: EKS](../topic_06_containers_on_aws/28_eks.md)).

---

## PART F: Practical Implementation

> **Cost warning:** a running instance costs money for every second. A `t3.micro` is very cheap, and on the Free plan, your credits cover it. The public IPv4 address also costs a little per hour. Large machines, above all those with a GPU, cost many dollars per hour. **Terminate the instance at the end of the lab, and not tomorrow.**

You'll start a small Linux server, connect to it without a key and without an open port, look at how it gets its credentials, and delete it again.

### Step 1: What you need

You need the profile `learn` from [0: Set up your AWS account](../topic_01_foundations_and_iam/00_set_up_aws.md) and the **default VPC**, a ready-made network that every new account has in each Region. To connect from your own terminal, you also need the [Session Manager plugin](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-working-with-install-plugin.html) for the AWS CLI. If you'd rather connect in the browser, you can do without it.

### Step 2: Create the role for the server

1. Open **IAM**, then **Roles**, and choose **Create role**.
2. Choose **AWS service** and, as the use case, **EC2**.
3. Search for the policy `AmazonSSMManagedInstanceCore`, and tick it. It allows the server to talk to Session Manager, and nothing more.
4. Name the role `lab-ssm-role`, and create it.

The console does something else in the background: it creates an **instance profile** with the same name. That's the wrapper with which a role is attached to a server. If you create roles with the command line, you have to create this wrapper yourself.

### Step 3: Start the instance

1. Open **EC2**, and choose **Launch instance**. Name it `lab-box`.
2. As the AMI, take **Amazon Linux 2023**, and as the type **t3.micro**. (`t4g.micro` is a little cheaper. It has an ARM processor, and then the AMI must also be the one for ARM.)
3. Under **Key pair**, choose **Proceed without a key pair**. You'll connect with Session Manager, and it doesn't need one.
4. Under **Network settings**, leave the default VPC, and make sure that the instance gets a public IP address. The server needs it to reach Session Manager on the internet. Create a security group **without any inbound rule**. Remove the rule for SSH, which the form suggests. Nobody from outside can then open a connection to your server.
5. As the disk, 8 GiB of the type gp3 are enough. Switch on the encryption.
6. Open **Advanced details**. As the **IAM instance profile**, choose `lab-ssm-role`. For **Metadata version**, choose **V2 only**.
7. At the bottom of the same section, there's the field **User data**. Paste this script. The server runs it once, at its first start:

```bash
#!/bin/bash
dnf install -y python3-pip
pip3 install fastapi uvicorn
```

8. Choose **Launch instance**.

### Step 4: Connect, and look around

Wait for two or three minutes. Then select the instance and choose **Connect**, then **Session Manager**, and **Connect** again. A terminal opens in your browser. Now you're working on the server. These three commands are worth trying there:

```bash
aws sts get-caller-identity
curl -s -o /dev/null -w "%{http_code}\n" http://169.254.169.254/latest/meta-data/
sudo tail -n 5 /var/log/cloud-init-output.log
```

1. The first one shows who the server is. In the answer, you find `assumed-role/lab-ssm-role`. You didn't log in and didn't copy any key. The credentials come from the role.
2. The second one asks the metadata service in the old way, without a token. You get the number `401`, which means "not permitted". This is the protection from [Part B](#9-giving-the-server-permissions). A tricked application that simply opens this address gets nothing.
3. The third one shows the last lines of the log of your user data script. You can see whether the packages were installed. If something is missing on a server later, look here first.

### Step 5: The same from your own terminal

**Find the current AMI.** This command asks for the ID of the newest Amazon Linux 2023 in your Region:

```shell
aws ssm get-parameter --name /aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 --query "Parameter.Value" --output text --profile learn
```

**Find your instance.** The filter looks for the tag with the name, and the query picks four columns:

```shell
aws ec2 describe-instances --filters "Name=tag:Name,Values=lab-box" --query "Reservations[].Instances[].[InstanceId,State.Name,InstanceType,Placement.AvailabilityZone]" --output table --profile learn
```

The first column is the ID, for example `i-0123456789abcdef0`. Write it instead of `YOUR_INSTANCE_ID` in the next commands.

**Open a terminal on the server.** This needs the Session Manager plugin from Step 1. With `exit`, you leave the server:

```shell
aws ssm start-session --target YOUR_INSTANCE_ID --profile learn
```

**Switch the server off and on again:**

```shell
aws ec2 stop-instances --instance-ids YOUR_INSTANCE_ID --profile learn
aws ec2 start-instances --instance-ids YOUR_INSTANCE_ID --profile learn
```

While it's stopped, you no longer pay for the computer, but still for the disk. After the start, it has a new public IP address, because the old one was only borrowed.

### Step 6: A program that finds forgotten servers

Save this as `ec2_audit.py`. It lists everything that's running at the moment:

```python
"""ec2_audit.py: shows all running instances, so that none is forgotten"""
import boto3

ec2 = boto3.Session(profile_name="learn", region_name="ap-south-1").client("ec2")
running = [{"Name": "instance-state-name", "Values": ["running"]}]

for page in ec2.get_paginator("describe_instances").paginate(Filters=running):
    for reservation in page["Reservations"]:
        for instance in reservation["Instances"]:
            tags = {tag["Key"]: tag["Value"] for tag in instance.get("Tags", [])}
            started = instance["LaunchTime"].strftime("%d %b %H:%M")
            metadata = instance["MetadataOptions"]["HttpTokens"]
            print(f'{instance["InstanceId"]} {instance["InstanceType"]:12} {tags.get("Name", "-"):15} since {started} IMDSv2 {metadata}')
```

For each server, you see the type, the name, since when it's been running, and whether IMDSv2 is `required` or only `optional`. Many teams run such a script every evening and send the result to a chat channel. A name that nobody recognises is worth a question.

Remember that this program only looks at one Region. To be sure, run it for every Region in which you've ever tried something.

The folder of this lab:

```text
ec2-lab/
├── user-data.sh
├── ec2_audit.py
└── requirements.txt     contains one line: boto3[crt]
```

### Step 7: Which permissions does this lab need?

There are two sides here, and it's important not to confuse them.

**You**, the person who starts the server, need `ec2:RunInstances`, `ec2:Describe*`, `ec2:StopInstances`, `ec2:StartInstances`, `ec2:TerminateInstances` and `ec2:CreateTags`, and `ssm:StartSession` to connect. You also need `iam:PassRole` for exactly the role `lab-ssm-role`. This is the permission to hand a role over to a server. If somebody could hand over any role, they could start a server with the rights of an administrator and work from there.

**The server** only has what's in `AmazonSSMManagedInstanceCore`. If your program on it should read from S3, you add this permission to the role of the server, and not to your own user.

### Step 8: How the network differs in production

In this lab, the server is in a public subnet, because this is the simplest way to reach Session Manager. In production, servers are in private subnets, without a public address. For Session Manager, they then need either a NAT gateway or three VPC endpoints (`ssm`, `ssmmessages` and `ec2messages`). [6: Amazon VPC](06_amazon_vpc.md) explains both.

### Step 9: The security rules that matter most

- **Demand IMDSv2 on every instance.** You can also set this as the default for the whole account.
- **Open no port for SSH.** With Session Manager, you don't need one, and every session can be recorded.
- **Encrypt all disks.** It costs nothing extra, and you can set it as the default too.
- **Give the server a small role.** Whoever takes over the server has the rights of this role.
- **Install updates.** For the server, you're responsible, and not AWS. **Amazon Inspector** tells you which installed packages have known security holes.
- **Put servers into private subnets,** with a load balancer in front of them.
- **Give every server a tag with an owner.** Otherwise, nobody will dare to delete it later.

### Step 10: Errors you'll see and what they mean

| Error message | What it means | What to do |
|---|---|---|
| `UnauthorizedOperation`, followed by a very long, unreadable text | You're missing a permission, often `iam:PassRole`. The long text is an encoded explanation | Decode it with `aws sts decode-authorization-message --encoded-message` and the text |
| `InsufficientInstanceCapacity` | AWS has no free machine of this type in this zone at the moment. With GPUs, this happens often | Try another zone or a similar type, or reserve capacity in advance |
| `VcpuLimitExceeded` or `MaxSpotInstanceCountExceeded` | Your account may not start so many processors of this family. For GPU families, a new account often has the limit 0 | Ask for a higher limit under **Service Quotas**. This can take a few days |
| Session Manager stays grey | The server has no role, or it can't reach Session Manager | Check the instance profile, the public IP address or the endpoints, and wait for five minutes after the start |
| Your program is running, but you can't reach it from outside | The security group doesn't allow the port, or the program only listens to `127.0.0.1`, so only to the server itself | Open the port for the right source, and start the program with `--host 0.0.0.0` |
| `InvalidAMIID.NotFound` | The ID of the AMI is from another Region | Ask for the ID in the Region in which you're working |

### Step 11: How to find the cause

**The status checks** show two results for each instance. The **system check** concerns the hardware of AWS. If it fails, stop the instance and start it again, and it usually moves to another machine. The **instance check** concerns your operating system. If it fails, the reason is inside, for example a full disk.

**The system log** (under **Actions > Monitor and troubleshoot > Get system log**) shows what the server printed when it started. You need this if you can't connect at all. The **EC2 serial console** is a terminal that works even when the network of the server is broken.

**The log of your user data script** is in `/var/log/cloud-init-output.log`, as in Step 4.

**The memory isn't measured at first.** CloudWatch shows the load of the processor by itself, but not how full the memory and the disk are. For this, you install the **CloudWatch agent**. For AI servers, it's important, because a full memory is the most common reason why a program suddenly disappears.

### Step 12: Keeping the costs under control

- **Find out what you need permanently, and what you don't.** The part that runs day and night belongs in a Savings Plan. Jobs that can be interrupted run on Spot.
- **Choose the right size.** AWS Compute Optimizer looks at the last weeks and tells you when a machine is too large.
- **Switch off development servers at night.** A server that only runs during working hours costs about a quarter. AWS has a ready-made solution for this, the Instance Scheduler.
- **Set an alarm for GPUs.** A budget with a small amount only for this kind of machine warns you earlier than the one for the whole account.
- **Don't forget the small items:** disks of stopped servers, old snapshots, public IPv4 addresses, and data that go out to the internet.

### Step 13: Clean-up

This command deletes the server and its main disk for ever:

```shell
aws ec2 terminate-instances --instance-ids YOUR_INSTANCE_ID --profile learn
```

Then check whether a disk was left over. The list should be empty:

```shell
aws ec2 describe-volumes --filters "Name=status,Values=available" --query "Volumes[].[VolumeId,Size,CreateTime]" --output table --profile learn
```

If you've reserved a fixed address (an **Elastic IP**) or created snapshots or AMIs, delete these too. The role `lab-ssm-role` costs nothing. You can keep it for the next lab, or delete it.

### Development versus production

| While you're learning or developing | In production |
|---|---|
| One instance in the default VPC | An Auto Scaling group in private subnets, spread over several zones, behind a load balancer |
| You install everything by hand | A launch template and an AMI of your own that contains everything, described as code |
| You pay the On-Demand price | A mix of Savings Plans and Spot |
| You connect through the console | Session Manager with a record of all sessions, and as rarely as possible |

---

## PART G: Interview Preparation

**Question 1: When would you run a language model on EC2 yourself instead of using Bedrock?**

**Answer:**
I begin with Bedrock, because I don't have to take care of any servers there, I pay per token, and I can choose between many models. I think about running a model myself in four cases. First, if I need a model that Bedrock doesn't offer, for example an open model that we've fine-tuned and that needs special software. Second, if I have to control how the model is served, for example with special settings in vLLM, or with several LoRA adapters that are exchanged while it's running. Third, if we have so many requests, evenly over the whole day, that a well-used graphics card is cheaper than the price per token. And fourth, if the rules demand that nobody else is involved. In return, I take over a lot of work: getting GPUs at all, scaling, updates, monitoring, and paying for GPUs that are waiting for work.

**Why:**
The interviewer wants to know whether you can weigh up a finished service against your own work, and whether you count the operation as part of the costs.

**Real-world example:**
A company sorts several million short texts every day with a small model of its own with 8 billion parameters. The servers of the type `g6` with vLLM are busy around the clock, and their number follows the length of the queue. Here, running it themselves pays off.

**Possible follow-up question:**
How would you find out which of the two is cheaper?

**Follow-up answer:**
I calculate the price for one million tokens for both. For EC2, I measure how many tokens the server really creates per hour with our texts, and divide the hourly price by it. I use the real load and not the maximum, so I also include the nights and the second server that's only there in case the first one fails. For Bedrock, I take the prices for input and output and the average length of our prompts and answers. Then I add the working time of the people who operate the servers. In most cases, running a model yourself only wins if the load is high and steady.

---

**Question 2: In which ways can you pay for EC2, and how would you use them for an AI platform?**

**Answer:**
On-Demand is the normal price per second, without any obligation. I use it for tests and for peaks that I can't predict. With a Savings Plan, I promise a certain amount per hour for one or three years, and get a clearly lower price. This suits everything that always runs. Spot is unused capacity of AWS with a large discount, but AWS can take the machine back with two minutes' notice. This suits work that can be interrupted. And with Capacity Reservations or Capacity Blocks, I reserve GPUs, so that they're really there on the day of the training. On an AI platform, I'd mix them: the basic load of the API under a Savings Plan, embeddings and training with intermediate saves on Spot, with several types of machines, and the peaks On-Demand.

**Why:**
On a platform with GPUs, the way of paying often makes a larger difference than any technical optimisation.

**Real-world example:**
Every night, a company creates new embeddings for 50 million chunks of text on Spot machines of the types `g5` and `g6`. The tasks are in an SQS queue. If a machine is taken away, its unfinished task becomes visible again in the queue, and another machine takes it over.

**Possible follow-up question:**
What do you do so that an interruption of Spot does no harm?

**Follow-up answer:**
I design the work so that it can be repeated and continued. Each machine fetches a small task from a queue and only deletes it when the result is stored. A training saves its state to S3 every few minutes. The program also listens for the warning, which arrives two minutes in advance through the metadata service or EventBridge, and then finishes the current task or gives it back. And I allow several types and zones, because then not all machines are taken away at the same time.

---

**Question 3: What's IMDSv2, and why is it important?**

**Answer:**
Every EC2 instance can ask the address `169.254.169.254` for information about itself. This service is called IMDS, and among other things, it gives out the temporary credentials of the server's role. In the first version, a simple request was enough. This became dangerous when an application could be tricked into opening an address for somebody else. This attack is called SSRF, and the attacker got the credentials as an answer. In version 2, you first have to request a token with a `PUT` request, and then send it along in a header. With a simple trick, an attacker can't do this. The token also normally doesn't get further than the server itself. I make version 2 mandatory with `HttpTokens=required`, on each instance, in the launch templates and as the default of the account.

**Why:**
Large real data thefts happened in exactly this way. The question shows whether you think of security when you start a server.

**Real-world example:**
An AI application has a tool that summarises web pages. A user enters the address of the metadata service instead of a web page. With the old version, the credentials of the server would appear in the summary. With IMDSv2, the tool only gets an error.

**Possible follow-up question:**
What else would you do for such a tool that opens web pages?

**Follow-up answer:**
I'd only permit `http` and `https`, and check the address after the name has been resolved, so that nobody gets to private addresses in our own network. If the tool only needs a few websites, I'd permit exactly these. The program that fetches the pages runs separately from the rest, with a role that may do nothing, and in a part of the network from which it can reach the internet but not our databases.

---

**Question 4: Your GPU servers need ten minutes until they can answer. How do you improve this?**

**Answer:**
I work on two sides: the start should become faster, and I should begin earlier. For a faster start, I put the driver, the libraries and the model into an AMI of my own, so that nothing has to be downloaded. If the model is too large for this, I load it from a disk that's created from a snapshot, or from S3 with many connections at the same time. An Auto Scaling group can also have a **warm pool**, in which prepared servers are waiting in a stopped state. For the second side, I keep more servers running during working hours with a schedule. I also scale by the number of waiting requests and not by the processor load, because the processor hardly has any work with an LLM. And I set the waiting time for the health check long enough, so that the group doesn't kill a server that's still loading its model.

**Why:**
This problem appears in every company that runs its own models. A good answer names several causes and doesn't just say "more servers".

**Real-world example:**
A team reduced the time from 9 minutes to less than 2. The model was now part of the AMI, and three prepared servers were always waiting in a warm pool.

**Possible follow-up question:**
What happens to the requests until the new servers are ready?

**Follow-up answer:**
They mustn't simply disappear or wait for ever. For a chat, I limit how many requests may wait, and answer the others honestly with status 429 and the time after which they can try again. Work that nobody is waiting for goes into a queue and is done later. And for important requests, I can plan an alternative, for example a model in Bedrock that takes over until our own servers are ready.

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
