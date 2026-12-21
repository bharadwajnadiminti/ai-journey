# AWS for AI Engineering: Topic 1 of 14

**Level 1: AWS Fundamentals** · Beginner to industry level

# Topic 1: Cloud Computing Fundamentals and AWS Global Infrastructure

**Files in this folder:** `notes.md` (this), `exercises.md` (4 exercises + bonus), `ex5_whoami.py` (the Python exercise).

**How to study this topic:** three sittings.

| Sitting | Read | Do |
|---|---|---|
| 1 | Warm-up quiz, Part 1 sections 1 to 6 | Nothing yet, just understand |
| 2 | Part 1 sections 7 to 12 | Practical 1 (create and secure the account) |
| 3 | Part 2 rest, Part 3 | Practicals 2 to 4, exercises, then Part 5 interview question |

> **Safety rule for the whole track:** never paste passwords, MFA codes, access keys or card details anywhere. Not in chat, not in code, not in Git, not in screenshots. Account IDs are not passwords, but they're private, so mask them (`1234XXXXXXXX`) when you share output.

---

## Warm-up quiz (Python you'll use with AWS)

AWS answers every request with JSON, which boto3 turns into Python dicts and lists. So these three come straight back.

1. `resp = {"Account": "123456789012"}`. What's the difference between `resp["Arn"]` and `resp.get("Arn")`?
2. `arn = "arn:aws:sts::1234:assumed-role/AdminRole/bharadwaj"`. What does `arn.split("/")[-1]` give you?
3. You wrap a call in `try/except` and catch `Exception`. Why is that worse than catching a specific error?

<details>
<summary>Answers</summary>

1. `resp["Arn"]` raises `KeyError` because the key isn't there. `resp.get("Arn")` returns `None` and doesn't change the dict.
2. `"bharadwaj"`. `split("/")` gives `["arn:aws:sts::1234:assumed-role", "AdminRole", "bharadwaj"]` and `[-1]` is the last item.
3. It hides bugs you didn't expect (typos, wrong keys) and you can't give a helpful message. Catch the errors you know how to handle, and let the rest crash loudly.

</details>

---

## What you should be able to do after this topic

When an interviewer says "design an AI application on AWS", you should be able to explain:

- Where your application runs.
- Where your data is stored.
- How your application talks to AWS services.
- How AWS handles infrastructure failures, and what *you* still have to handle.
- How to choose a geographic location (Region).
- How to keep it scalable, secure and cheap.

And practically: you'll have a secure AWS account, the AWS CLI logged in with temporary credentials, and a Python script that talks to AWS.

---

# Part 1: Topic Explanation

## 1. What is cloud computing?

**Cloud computing is renting computing resources over the internet instead of buying, running and maintaining your own physical machines.**

Those resources include:

- Servers and computing power (CPUs, GPUs)
- Storage (files, disks, backups)
- Databases
- Networking
- Security tools
- Machine learning infrastructure
- Ready-made AI and generative AI services (hosted LLMs)

### The electricity analogy

You don't build a power plant at home. You plug into the grid, use what you need and pay for what you used. Nobody asks you to maintain the turbines.

AWS is a giant grid of computers, storage and ready-made services. You plug in through the internet (a website, a command, or Python code), use what you need, and pay per use.

### A concrete AI example

Say you build a Python RAG app: users upload PDFs and ask questions, and an LLM answers using those PDFs. What does it need?

| Requirement | What you need | AWS service (you'll learn each one) |
|---|---|---|
| Run the Python code | Compute | Lambda, ECS or EC2 |
| Store the uploaded PDFs | Object storage | S3 |
| Store embeddings for search | A vector database | OpenSearch, S3 Vectors, Aurora pgvector |
| Run the LLM | AI inference | Bedrock |
| Let users reach the app | An API | API Gateway |
| See errors and usage | Logging and monitoring | CloudWatch |
| Control who can do what | Authentication and security | IAM, Cognito |

You *could* buy servers, install everything and run it yourself. Or you can ask AWS for each piece when you need it, and hand it back when you don't.

### Traditional infrastructure vs cloud

```
 TRADITIONAL (on-premises)                     CLOUD
 -------------------------                     -----
 1. Guess how many servers you'll need         1. Ask for a server (click / command / code)
 2. Buy them (lakhs of rupees, weeks wait)     2. Get it in about a minute
 3. Rack them in a room with power, cooling,   3. Use it
    security guards, internet lines            4. Delete it when done
 4. Install OS, patch, replace broken disks    5. Pay only for the time it existed
 5. Too few: site crashes on launch day
    Too many: money wasted forever
```

**Important idea: you are not "renting the internet".** The internet is just the road. You are renting access to computing infrastructure and managed services that a cloud provider (AWS) operates in its own data centres.

## 2. Why cloud matters for an AI engineer

AI apps are hungry. They need GPUs, lots of storage, and services that can scale from 5 users to 50,000 without you rewriting everything.

Picture building an enterprise chatbot *without* the cloud. You'd have to manage:

1. Physical GPU servers (an H100-class GPU costs more than a car)
2. Operating systems and GPU drivers
3. Storage systems for millions of documents
4. Networking and security
5. Model deployment infrastructure
6. Scaling up for traffic and down at night
7. Monitoring, backups and 3 AM hardware failures

AWS gives you managed services that take most of that off your plate:

| AI engineering need | AWS service | Topic |
|---|---|---|
| Run Python applications on a virtual machine | Amazon EC2 | 4 |
| Store documents, datasets, model files | Amazon S3 | 3 |
| Run Python functions without managing servers | AWS Lambda | 5 |
| Expose a public HTTPS API | Amazon API Gateway | 6 |
| Run Docker containers | Amazon ECS / EKS (+ ECR for images) | 9 |
| Call foundation models (LLMs, embeddings) | Amazon Bedrock | 11 |
| Train and host your own ML models | Amazon SageMaker AI | 10 |
| Store and search vectors | Amazon OpenSearch Service, S3 Vectors | 12 |
| Store app data / chat history | DynamoDB, RDS | 7 |
| Queues and workflows | SQS, SNS, Step Functions | 8 |
| Logs, metrics, alarms | Amazon CloudWatch | 5 |
| Who did what in the account (audit) | AWS CloudTrail | 5 |
| Permissions | AWS IAM | 2 |

**Industry view:** companies don't just want someone who can write an LLM app in a notebook. They want someone who can **deploy, secure, scale and maintain** it. That's what this track is for.

## 3. What problem does the cloud solve?

| Problem without cloud | How the cloud solves it | Name you'll hear in interviews |
|---|---|---|
| Huge upfront cost to buy hardware | Pay monthly for what you use | CapEx → OpEx (capital expense to operating expense) |
| Guessing capacity wrong | Scale up and down automatically | Elasticity |
| Weeks to get a new server | Minutes, through an API | Agility / speed |
| Only one data centre, far from users | Deploy in many countries | Global reach |
| One fire takes everything down | Spread across isolated locations | High availability, fault tolerance |
| Your team spends its time patching servers | AWS runs the database / queue / LLM for you | Managed services |
| Can't afford GPUs | Rent GPUs by the hour, or pay per token | Economies of scale |

## 4. Types of cloud service: IaaS, PaaS, SaaS (and serverless)

The difference between them is **how much of the stack you manage yourself**.

### The pizza analogy

| Model | Pizza version | You manage | AWS example |
|---|---|---|---|
| On-premises | Make pizza at home from scratch | Everything: kitchen, oven, dough, toppings | Your own servers |
| **IaaS** (Infrastructure as a Service) | Rent a kitchen with an oven | OS, runtime, app, data | **EC2** (virtual machines) |
| **PaaS** (Platform as a Service) | Take-and-bake pizza | Just your app and data | Elastic Beanstalk, App Runner, RDS (managed database) |
| **Serverless** | Order by the slice, pay per slice | Just your code and config | **Lambda**, API Gateway, DynamoDB, S3 |
| **SaaS** (Software as a Service) | Eat at the restaurant | Nothing, just use it | Gmail, Microsoft 365, Salesforce |

### A. IaaS: maximum control

You rent the raw infrastructure: virtual machines, networks, disks. Example: **Amazon EC2**.

- **You** manage: the operating system (patches!), installed software, the Python runtime, your code, your data.
- **AWS** manages: the physical hardware, the data centre, the virtualisation layer.

Use it when you need full control, e.g. a special GPU driver setup or software that won't run anywhere else.

### B. PaaS: less to manage

You hand over your app (or use a managed component) and the platform handles servers, OS and runtime. Examples: Elastic Beanstalk, App Runner, Amazon RDS (AWS runs the database engine; you design tables and write queries).

### C. SaaS: ready-to-use software

You just use an application over the internet. Gmail, Salesforce, Microsoft 365. You don't write code for it at all.

### D. Serverless: a cloud-native style

"Serverless" does **not** mean there are no servers. It means:

1. You never see or manage the servers.
2. It scales automatically (even down to zero).
3. You pay only when it's actually used (per request, per millisecond, per GB).

Lambda is the classic example: you upload a Python function; AWS runs it when a request arrives and charges for the milliseconds it ran. Most of this track is serverless because it's cheap for learning and very common for AI APIs.

### Who manages what

| Layer | On-prem | IaaS (EC2) | PaaS | Serverless (Lambda) | SaaS |
|---|---|---|---|---|---|
| Physical hardware, data centre | You | AWS | AWS | AWS | Provider |
| Operating system | You | **You** | Provider | AWS | Provider |
| Runtime (Python version etc.) | You | **You** | Provider | AWS (you pick the version) | Provider |
| Scaling | You | **You** (or Auto Scaling you configure) | Mostly provider | AWS | Provider |
| Application code | You | You | You | You | Provider |
| Your data and who can access it | You | You | You | You | **Shared** |

The exact boundary depends on the service, but the trend is clear: going right, you manage less and control less.

### How this applies to deploying a RAG app

| Option | What you do | What AWS does |
|---|---|---|
| **EC2** | Choose the machine, install Python, run your FastAPI app, patch the OS, handle scaling | Hardware, virtualisation |
| **Lambda** | Write the handler function, set memory/timeout and permissions | Servers, OS, runtime, scaling |
| **Bedrock** | Write prompts and app logic, set permissions, govern your data | Hosts and runs the foundation models |

**Key distinction:** Amazon Bedrock is a managed AI service. You don't get a machine with a model on it. You send a request ("here's my prompt") to an API and get tokens back, paying per token. That's very different from running an open-source model yourself on an EC2 GPU instance.

## 5. What is AWS?

**Amazon Web Services (AWS)** is Amazon's cloud platform: 200+ services covering compute, storage, databases, networking, analytics, machine learning and generative AI. It's the largest cloud provider (Microsoft Azure and Google Cloud are the other two big ones; the concepts here transfer to them).

### How AWS charges: pay as you go

You generally pay for what you use, measured differently per service:

| Service | What you pay for |
|---|---|
| EC2 | Every second the machine runs (plus its disk, plus data sent out) |
| S3 | GB stored per month, number of requests, data transferred out |
| Lambda | Number of requests and duration × memory |
| Bedrock | Input and output tokens (price depends on the model) |
| DynamoDB | Reads/writes (or provisioned capacity) and storage |
| Data transfer | Data going **out** of AWS to the internet is charged; data coming **in** is usually free |

**Not everything is free, and some things cost money while sitting idle.** The classic beginner bill shocks:

- An EC2 instance left running for a month
- EBS disks that stay (and bill) after you deleted the instance
- A NAT Gateway (charged hourly plus per GB, even with little traffic)
- An OpenSearch cluster or RDS database left on
- Elastic IP addresses not attached to a running instance

**Rule for the whole track: when a lab is done, delete what you created.**

### The free tier for new accounts (as of December 2026)

AWS changed its free tier in July 2025. When you create a **new** account, you choose a plan:

- **Free plan**
  - You get credits (AWS advertises up to $200: some at sign-up, more for completing starter activities).
  - The account **cannot** be charged.
  - It lasts up to **6 months or until the credits run out**, whichever comes first.
  - After that you must upgrade to the Paid plan. If you don't, the account is suspended and, after a grace period (90 days per the FAQ), **closed and its data deleted**.
  - Some services aren't available on the Free plan.
- **Paid plan**
  - All services, same credits; charges start only once credits are used up.

There are also **"always free"** monthly allowances on 30+ services (for example a number of Lambda requests and some DynamoDB storage each month).

**What to pick:** start on the **Free plan**. You literally can't get a bill while learning. Upgrade to Paid later (around the capstone), with budgets already in place.

Details change, so read the sign-up page carefully on the day and check the [AWS Free Tier FAQ](https://aws.amazon.com/free/faqs/). If you've had an AWS account before with the same details, you may not get the new-customer credits.

## 6. AWS Global Infrastructure (very important interview topic)

This is the foundation of everything about availability and latency on AWS. AWS's physical setup is designed for:

- **High availability:** stay up when parts fail
- **Fault tolerance:** keep working through failures
- **Low latency:** be close to users
- **Disaster recovery:** recover from big failures
- **Data residency:** keep data inside a country when the law or a customer requires it

Four core building blocks:

1. Regions
2. Availability Zones (AZs)
3. Data centres
4. Edge locations

Plus three extensions: Local Zones, Wavelength, Outposts.

### The big picture

```
                         AWS GLOBAL INFRASTRUCTURE
 ┌─────────────────────────────────────────────────────────────────────────┐
 │                                                                         │
 │   REGION: Asia Pacific (Mumbai)  ap-south-1                             │
 │   ┌─────────────────────────────────────────────────────────────────┐   │
 │   │   ┌──────────────┐    ┌──────────────┐    ┌──────────────┐      │   │
 │   │   │    AZ 1      │    │    AZ 2      │    │    AZ 3      │      │   │
 │   │   │ ┌──┐ ┌──┐    │◄──►│ ┌──┐ ┌──┐    │◄──►│ ┌──┐         │      │   │
 │   │   │ │DC│ │DC│    │    │ │DC│ │DC│    │    │ │DC│         │      │   │
 │   │   │ └──┘ └──┘    │    │ └──┘ └──┘    │    │ └──┘         │      │   │
 │   │   │ own power,   │    │ own power,   │    │ own power,   │      │   │
 │   │   │ cooling,     │    │ cooling,     │    │ cooling,     │      │   │
 │   │   │ network      │    │ network      │    │ network      │      │   │
 │   │   └──────────────┘    └──────────────┘    └──────────────┘      │   │
 │   │        fast, private, low-latency fibre links between AZs       │   │
 │   └─────────────────────────────────────────────────────────────────┘   │
 │                                                                         │
 │   REGION: Asia Pacific (Hyderabad) ap-south-2   (same structure)        │
 │   REGION: US East (N. Virginia)    us-east-1    (same structure)        │
 │   ... 30+ more Regions ...                                              │
 │                                                                         │
 │   EDGE LOCATIONS: hundreds of smaller sites in many cities,             │
 │   used by CloudFront / Route 53 to serve content close to users.        │
 │   Part of the global network, NOT inside any one Region.                │
 └─────────────────────────────────────────────────────────────────────────┘
   DC = data centre
```

Official map: [AWS Regions and Availability Zones](https://aws.amazon.com/about-aws/global-infrastructure/regions_az/).

### 6.1 Regions

**A Region is a separate geographic area where AWS runs a cluster of data centres.** Each Region is independent of the others: a problem in Mumbai is designed not to affect Virginia.

| Region name | Location | Region code | Notes |
|---|---|---|---|
| Asia Pacific (Mumbai) | India | `ap-south-1` | Your default in this track |
| Asia Pacific (Hyderabad) | India | `ap-south-2` | **Opt-in**: must be enabled before use |
| Asia Pacific (Singapore) | Singapore | `ap-southeast-1` | |
| US East (N. Virginia) | USA | `us-east-1` | Oldest and largest; new services/models often land here first |
| US West (Oregon) | USA | `us-west-2` | Also popular for new AI features |
| Europe (Ireland) | Ireland | `eu-west-1` | |

**Reading a Region code:** `ap-south-1`

| Part | Meaning |
|---|---|
| `ap` | Asia Pacific (others: `us`, `eu`, `me` Middle East, `sa` South America, `af` Africa, `ca` Canada) |
| `south` | Rough direction inside that area |
| `1` | Number, in order of launch |

It's just an identifier. It doesn't tell you how many AZs or services are inside.

**Opt-in Regions.** Regions launched after 20 March 2019 (Hyderabad included) are switched off by default. You enable them in your account settings before using them. You'll see this in the CLI as `OptInStatus`:

- `opt-in-not-required`: an original Region, always on
- `opted-in`: you enabled it
- `not-opted-in`: exists, but off for your account

**Why Regions matter:**

- **Latency:** Indian users get faster responses from Mumbai than from Virginia (roughly 10-30 ms vs 200+ ms round trip).
- **Data residency and compliance:** a bank or a government customer may require that data stays in India.
- **Service availability:** not every service, feature or Bedrock model exists in every Region. Always check.
- **Price:** the same service can cost slightly different amounts in different Regions.
- **Isolation:** most resources live in exactly one Region.

**The classic beginner confusion:** you create a Lambda function in Mumbai, then open the console a day later and it's "gone". The console's Region selector (top right) is set to N. Virginia. Your function is fine; you're looking in the wrong city. **Switching Region never moves your resources.**

### 6.2 Availability Zones (AZs)

**An Availability Zone is one or more data centres inside a Region, with its own independent power, cooling, networking and physical security.** AZs in a Region are physically separated (kilometres apart, so one flood or fire won't hit two) but connected by fast private fibre, so latency between them is very low (single-digit milliseconds).

Analogy: **a Region is a city; AZs are separate buildings in different parts of that city**, each with its own generator, connected by private high-speed roads.

Mumbai (`ap-south-1`) has three AZs: `ap-south-1a`, `ap-south-1b`, `ap-south-1c`. Newer Regions are built with at least three AZs.

**Why use more than one AZ?**

```
 SINGLE AZ (fragile)                      MULTI-AZ (resilient)

  users                                     users
    │                                         │
    ▼                                         ▼
 ┌────────┐                             ┌──────────────┐
 │  AZ a  │  power cut in AZ a          │ Load balancer│
 │ app    │  ──► whole app DOWN         └──────┬───────┘
 │ db     │                          ┌─────────┼─────────┐
 └────────┘                          ▼         ▼         ▼
                                  ┌──────┐ ┌──────┐ ┌──────┐
                                  │ AZ a │ │ AZ b │ │ AZ c │
                                  │ app  │ │ app  │ │ app  │
                                  └──────┘ └──────┘ └──────┘
                                  AZ a fails ──► traffic goes to b and c
```

Spreading across AZs improves availability, fault tolerance and resilience **within** a Region. But only if *every* part is spread: if three app servers in three AZs all talk to one database in AZ a, AZ a is still a single point of failure. (Managed services like S3 and DynamoDB spread across AZs for you automatically. RDS does it if you turn on Multi-AZ.)

**AZ name vs AZ ID (a nice interview detail).** In older Regions, AWS maps AZ names to physical locations randomly per account, so `ap-south-1a` in your account may be a different building than `ap-south-1a` in your colleague's account. (This spread customers out instead of everyone piling into "a".) The **AZ ID** (like `aps1-az1`) is the same physical location in every account. Use AZ IDs when coordinating across accounts. Source: [AZ IDs](https://docs.aws.amazon.com/global-infrastructure/latest/regions/az-ids.html).

**Region vs AZ in one line:** a Region is a geographic area; an AZ is an isolated location inside it. An AZ is **not** a server or an EC2 instance; it's a whole facility (or several).

### 6.3 Data centres

**A data centre is the physical building** full of servers, storage, networking gear, power systems, cooling and security guards. Each AZ is made of one or more of them.

As an AWS customer you never pick a data centre or even learn its address. You pick a Region (and sometimes an AZ), and AWS places your resource on hardware there.

What happens when you launch an EC2 instance:

1. You choose a Region (say Mumbai).
2. You choose an AZ, or let AWS choose.
3. AWS finds spare capacity on a physical server in a data centre in that AZ.
4. It starts your virtual machine there.
5. You connect to it. You never touched hardware.

### 6.4 Edge locations

**Edge locations are smaller AWS sites in many cities worldwide**, used mainly by **Amazon CloudFront** (the content delivery network, CDN) and **Route 53** (DNS) to get content closer to users.

Example: your AI app's backend runs in Mumbai. Users are in India, London, Singapore and New York. Your frontend files (HTML, JavaScript, CSS, images) can be **cached** at edge locations near each user, so a user in London downloads them from London instead of Mumbai. Faster pages, and fewer requests hitting your backend.

What edge locations are **not**:

- They're not AZs. They don't host your EC2 instances or databases.
- They don't make your backend or your LLM calls faster by themselves. A Bedrock request from London still has to travel to wherever your backend and model are. (CloudFront can still help a little by keeping a fast connection to your origin, but the model's thinking time doesn't change.)

### 6.5 Local Zones, Wavelength, Outposts

You won't use these in this track, but you should recognise them.

- **Local Zones:** a small extension of a Region placed in a big city, for single-digit-millisecond latency to users there (real-time gaming, media editing, some industrial apps). AWS lists Local Zones in Indian cities too; check the current list on the [Local Zones locations page](https://aws.amazon.com/about-aws/global-infrastructure/localzones/locations/).
- **Wavelength:** AWS compute placed inside telecom operators' 5G networks, for ultra-low latency to mobile devices.
- **Outposts:** AWS hardware installed in **your own** data centre, running AWS services with the same APIs. For companies that must keep some workloads on-premises (hybrid cloud).

### 6.6 Comparison table (memorise this)

| Infrastructure | What it is | Main purpose |
|---|---|---|
| Region | Geographic area with multiple AZs | Where you deploy; latency, compliance, isolation |
| Availability Zone | Isolated data centre(s) in a Region | Fault isolation, high availability |
| Data centre | The physical building | Houses the hardware (you never pick it) |
| Edge location | Small site in many cities | CDN caching (CloudFront), DNS (Route 53) |
| Local Zone | Region extension in a metro city | Very low latency for nearby users |
| Wavelength | AWS inside 5G networks | Ultra-low latency for mobile |
| Outposts | AWS racks in your building | Hybrid / on-premises requirements |

## 7. Regional vs global services

Most services are **regional**: the resource lives in one Region. A few are **global**.

| Scope | Services | What it means |
|---|---|---|
| Global | IAM, Route 53, CloudFront, AWS Organizations, billing | Same everywhere; the console says "Global" in the Region selector |
| Regional | Lambda, DynamoDB, Bedrock, SQS, API Gateway, most others | Created in one Region; invisible from others |
| Regional, but in an AZ | EC2 instances, EBS volumes, subnets | Live in one specific AZ |
| Tricky one: S3 | Bucket **names** are globally unique, but each bucket **lives** in one Region | Interviewers love this one |

## 8. How to choose a Region for an AI application

This is a real architectural decision, and a common interview question.

| Factor | What to check |
|---|---|
| Compliance / data residency | Does law or the customer require data to stay in a country? (e.g. Indian banking regulations) |
| Service availability | Is every service you need offered there? |
| Model availability | Is the specific Bedrock model you need offered there, in-Region or via cross-Region inference? |
| Latency | How far are users from the Region? |
| Cost | Prices differ by Region |
| Resilience | Is there a suitable second Region for disaster recovery (e.g. Mumbai + Hyderabad)? |

**Order of thinking:** compliance first (it's a hard rule), then availability of services and models (can it even run?), then latency and cost (optimise).

**Bedrock nuance:** many newer models in Bedrock are reached through **cross-Region inference profiles**. You call Bedrock in your Region, and Bedrock may process the request in another Region within a chosen geography (or globally). That helps availability, but for strict data residency you must check where the prompts can be processed. You'll dig into this in Topic 11.

### Worked example: RAG app for an Indian bank

Requirements: customers' documents must stay in India; users are in India; must survive an AZ failure.

```
   Bank employees (India)
          │  HTTPS
          ▼
   ┌──────────────┐
   │ API Gateway  │   Region: ap-south-1 (Mumbai)
   └──────┬───────┘
          ▼
   ┌──────────────┐         ┌────────────────────┐
   │   Lambda     │────────►│ S3: uploaded PDFs  │  (spread across AZs automatically)
   │ (app logic)  │         └────────────────────┘
   │              │         ┌────────────────────┐
   │              │────────►│ OpenSearch: vectors│  (deployed across 2-3 AZs)
   │              │         └────────────────────┘
   │              │         ┌────────────────────┐
   │              │────────►│ Bedrock: LLM +     │  (model chosen for India
   └──────┬───────┘         │ embeddings         │   availability/residency)
          │                 └────────────────────┘
          ▼
   ┌──────────────┐
   │ CloudWatch   │   logs, metrics, alarms
   └──────────────┘

   Disaster recovery plan: copies of documents and config in ap-south-2 (Hyderabad)
```

Flow:

1. Users call the API.
2. API Gateway receives the request.
3. Lambda runs the app logic.
4. S3 stores the original PDFs.
5. OpenSearch stores and searches embeddings.
6. Bedrock creates embeddings and generates answers.
7. CloudWatch records logs and metrics.

Every service here is regional, so before committing you'd verify each one (and the exact model) is available in Mumbai.

## 9. High availability vs fault tolerance vs disaster recovery

Three terms interviewers use a lot, and people mix them up.

| Concept | Meaning | Example |
|---|---|---|
| High availability (HA) | Minimise downtime; brief blips are acceptable | App across 2-3 AZs behind a load balancer |
| Fault tolerance (FT) | Keep working through a failure with no noticeable interruption | Fully redundant components with automatic failover |
| Disaster recovery (DR) | Restore service after a major event (even a whole Region) | Rebuild in a second Region from replicated data |

Analogy with a car:

- **HA:** you carry a spare tyre. A puncture costs you 10 minutes, then you're moving again.
- **FT:** a truck with extra wheels. One tyre bursts and you keep driving.
- **DR:** the car is wrecked; you have insurance and a plan to get another car by tomorrow.

### RTO and RPO

- **RTO (Recovery Time Objective):** the maximum acceptable time the service can be down. "How long until we're back?"
- **RPO (Recovery Point Objective):** the maximum acceptable data loss, measured in time. "How much recent data can we afford to lose?"

Example: RTO = 2 hours, RPO = 15 minutes means "be back within 2 hours, and lose at most the last 15 minutes of data".

These are **business** targets. AWS doesn't guarantee them for you; you design for them.

```
   last good backup         disaster           service restored
        │                      │                       │
 ───────●──────────────────────✖───────────────────────●──────► time
        │◄──── RPO ───────────►│◄──────── RTO ────────►│
          (data you can lose)     (time you can be down)
```

### The four DR strategies (cheapest/slowest to priciest/fastest)

| Strategy | What runs in the second Region | Typical RTO / RPO | Cost |
|---|---|---|---|
| Backup and restore | Only backups (data copied there) | Hours / hours | Lowest |
| Pilot light | Core data replicated, infrastructure defined but switched off | Tens of minutes / minutes | Low |
| Warm standby | A smaller but working copy of production, already serving | Minutes / seconds-minutes | Medium |
| Multi-site active/active | Full production in both Regions, both serving users | Near zero / near zero | Highest |

Pilot light vs warm standby (a favourite trick question): a pilot light environment **can't serve requests** until you turn things on; a warm standby **can serve traffic immediately**, just at reduced capacity. Source: [Disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html).

## 10. The shared responsibility model (frequently asked)

Security is split between AWS and you.

- **AWS: security OF the cloud.** Physical data centres, hardware, the global network, and the software that runs the managed services.
- **You: security IN the cloud.** Who can log in, what permissions they have, whether your bucket is public, whether data is encrypted, whether your keys leak, your application code.

Analogy: renting a flat in a gated society. Security guards at the gate and the building structure are the society's job. Locking your own door, not giving your key to strangers, and not leaving valuables on the balcony are yours.

How the split shifts by service:

| Service | Your responsibility |
|---|---|
| EC2 | OS patching, installed software, app security, IAM, network rules (security groups), data encryption |
| S3 | Bucket policies, blocking public access, encryption settings, who can read/write |
| Lambda | Function code, its dependencies, its IAM permissions, secrets handling |
| Bedrock | Who can call which models, what data you send in prompts, guardrails, logging and data governance |

Almost every famous "cloud data leak" in the news was a customer mistake (a public bucket, a leaked key, an over-permissive role), not AWS being hacked.

**Interview tip:** never say "AWS handles all the security". It's the fastest way to sound junior. Read more: [Shared responsibility model](https://aws.amazon.com/compliance/shared-responsibility-model/).

## 11. How you talk to AWS: console, CLI, SDK

**Everything in AWS is an API call.** Clicking a button in the console, running a CLI command, and calling a boto3 function all end up as the same HTTPS request to AWS.

| Way | What it is | Good for |
|---|---|---|
| Console | The website at console.aws.amazon.com | Exploring, learning, one-off tasks |
| CLI | The `aws` command in your terminal | Quick commands, scripts |
| SDK | A library for your language; Python's is **boto3** | Real applications |
| Infrastructure as Code | CloudFormation, CDK, Terraform | Repeatable production setups (later topics) |

```
   Console click ──┐
   aws CLI ────────┼──►  signed HTTPS request  ──►  AWS service API  ──► JSON response
   boto3 (Python) ─┘     (credentials prove
                          who you are)
```

Three identifiers you'll see constantly:

- **Account ID:** 12 digits identifying your AWS account.
- **ARN (Amazon Resource Name):** the unique ID of anything in AWS. Format: `arn:aws:<service>:<region>:<account-id>:<resource>`. Example: `arn:aws:lambda:ap-south-1:123456789012:function:ask-docs`. Global services like IAM leave the Region empty: `arn:aws:iam::123456789012:role/MyRole`.
- **Region code:** `ap-south-1` etc.

## 12. How this connects to the rest of the track

```
                    ┌──────────────── IAM (Topic 2): who can do what ────────────────┐
                    │                                                                │
  Users ──► CloudFront (edge) ──► API Gateway (6) ──► Lambda (5) / ECS (9) / EC2 (4)  │
                                                       │                             │
                         ┌─────────────────────────────┼──────────────────────┐      │
                         ▼                             ▼                      ▼      │
                    S3 docs (3)              DynamoDB / RDS (7)       Bedrock (11)   │
                         │                                            Knowledge      │
                         └──► SQS / Step Functions (8) ──► embeddings ─► Bases (12)  │
                                                                                     │
                    CloudWatch + CloudTrail (5): logs, metrics, audit ───────────────┘
              All of it: inside Regions and AZs (Topic 1), inside a VPC where needed (4)
```

Topic 1 is the ground everything stands on: every later resource is created in a Region, in an account you secure today, through the same API you'll call from Python today.

---

# Part 2: Practical Implementation

We won't create anything that costs money in this topic. Everything here is account setup and read-only API calls.

## 13. Prerequisites

| You need | Why | Done in |
|---|---|---|
| An AWS account, secured | Everything else runs in it | Practical 1 |
| IAM Identity Center user | Safe daily login with temporary credentials | Practical 1 |
| AWS CLI v2 | Command-line access | Practical 3 |
| Python 3.13 + venv + boto3 | Python access | Practical 4 |
| VS Code + PowerShell | You already have these | |

## 14. Practical 1: create and secure your account

Do these steps in order. Each one closes a real risk.

### Step 1: create the account

1. Go to aws.amazon.com → **Create an AWS account**.
2. Use an email you'll control long-term. This email + password becomes the **root user**.
3. Use a strong, unique password stored in a password manager.
4. Choose the **Free plan**.
5. Complete the identity/payment verification. **You enter card details yourself, on AWS's own page.** Never share them with anyone, me included.
6. Pick **Basic (free) support** if asked.

### Step 2: understand the root user (then stop using it)

The **root user** can do everything, including closing the account and changing payment details, and its permissions **can't be restricted**.

Analogy: root is the master key to the whole building. You lock it in a safe and carry a normal key card day to day.

Use root only for the few tasks that need it (some account and billing settings, closing the account). See [root user best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/root-user-best-practices.html).

### Step 3: turn on MFA for root (the most important step)

MFA means a login needs your password **plus** a code from your phone (or a passkey). A stolen password alone becomes useless.

1. Sign in as root.
2. Top right, click your account name → **Security credentials**.
3. **Multi-factor authentication (MFA)** → **Assign MFA device**.
4. Choose **Authenticator app** (Google Authenticator, Microsoft Authenticator, Authy) or a passkey/security key.
5. Scan the QR code, enter two consecutive codes.
6. Sign out and back in to check it asks for the code.

### Step 4: account alias (optional)

IAM console → **Dashboard** → **AWS account** → create an alias (e.g. `bharadwaj-learning`) for a readable sign-in URL. Aliases are globally unique.

### Step 5: cost alarms

1. Console → **Billing and Cost Management** → **Budgets** → **Create budget** → **Use a template** → **Zero spend budget**.
2. Enter your email, create it. It emails you as soon as anything costs even a cent.
3. Optional: a **Monthly cost budget** of $5 with alerts at 80% and 100%.
4. Open **Cost Explorer** once to turn it on (data can take up to a day to appear).
5. While still signed in as root: **Account** settings → turn on **IAM user and role access to billing information**, so your admin user can see billing.

### Step 6: create your everyday admin user with IAM Identity Center

AWS recommends **IAM Identity Center** for humans: you log in through a portal and get **temporary** credentials that expire automatically. No long-lived keys sitting on your laptop.

1. Console → search **IAM Identity Center** → **Enable**. If it offers to create an **AWS Organization**, accept (free; for one account it's just a wrapper).
2. Note the **AWS access portal URL** (like `https://d-xxxxxxxxxx.awsapps.com/start`) and the **Region** it's enabled in.
3. **Users** → **Add user**: username (e.g. `bharadwaj-admin`), your email. You'll get an email to set a password.
4. **Permission sets** → **Create permission set** → **Predefined** → **AdministratorAccess**.
5. **AWS accounts** → select your account → **Assign users or groups** → your user → the `AdministratorAccess` permission set.
6. Open the portal URL, accept the invite, set a password, **set up MFA for this user too**.
7. In the portal: your account → **AdministratorAccess** → **Management console**. From now on this is how you log in.

Admin is a lot of power, but normal for a personal learning account. Topic 2 teaches narrower permissions, which real apps must use. Docs: [What is IAM Identity Center?](https://docs.aws.amazon.com/singlesignon/latest/userguide/what-is.html)

## 15. Practical 2: explore Regions and AZs in the console

1. Log in through the access portal.
2. Search **EC2** and open the EC2 dashboard.
3. Find the **Region selector** at the top right. Select **Asia Pacific (Mumbai)**. Note the code `ap-south-1` next to it.
4. On the EC2 dashboard, find the **Service health** panel (it lists the Zones). Note the **zone names** (`ap-south-1a`...) and **zone IDs** (`aps1-az1`...).
5. Switch the Region to **Asia Pacific (Singapore)**. Notice the whole console now shows Singapore. Anything you created in Mumbai is not listed here.
6. Open the **IAM** console. The Region selector now says **Global**. That's the regional vs global difference, live.
7. Account menu (top right) → **Account** → scroll to **AWS Regions**. Find **Asia Pacific (Hyderabad)** and see that it's **Disabled** by default (opt-in). Don't enable it yet.
8. Switch back to Mumbai before leaving.

## 16. Practical 3: the AWS CLI

### Install (Windows)

1. Download the **AWS CLI v2 MSI installer for Windows** from the official page: [Installing the AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html).
2. Run it with the defaults.
3. **Close and reopen PowerShell**, then:

```powershell
aws --version
# aws-cli/2.x.x Python/3.x.x Windows/11 ...
```

### Connect it to your Identity Center user

```powershell
aws configure sso
```

It asks:

```
SSO session name (Recommended): my-sso
SSO start URL [None]: https://d-xxxxxxxxxx.awsapps.com/start     <- your portal URL
SSO region [None]: ap-south-1                                      <- where Identity Center is enabled
SSO registration scopes [sso:account:access]:                      <- press Enter
```

A browser opens; approve it. Then:

```
The only AWS account available to you is: 1234XXXXXXXX
The only role available to you is: AdministratorAccess
Default client Region [None]: ap-south-1
CLI default output format [None]: json
Profile name [...]: learn
```

This writes a **profile** called `learn` to `C:\Users\bhara\.aws\config`. That file has your portal URL, account ID and role name, but **no secrets**. The temporary token is cached in `C:\Users\bhara\.aws\sso\cache` and expires on its own. Docs: [Configure the CLI with IAM Identity Center](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sso.html).

### Step 1: log in (roughly once a day)

```powershell
aws sso login --profile learn
```

### Step 2: who am I?

```powershell
aws sts get-caller-identity --profile learn
```

```json
{
    "UserId": "AROAXXXXXXXXXXXXXXXX:bharadwaj-admin",
    "Account": "1234XXXXXXXX",
    "Arn": "arn:aws:sts::1234XXXXXXXX:assumed-role/AWSReservedSSO_AdministratorAccess_abc123/bharadwaj-admin"
}
```

- `Account`: your 12-digit account ID.
- `Arn`: note `assumed-role`. You're using a **temporary role**, exactly as intended. STS (Security Token Service) is the service that hands out temporary credentials.

### Step 3: list Regions and their opt-in status

```powershell
aws ec2 describe-regions --all-regions --profile learn `
    --query "Regions[*].[RegionName,OptInStatus]" --output table
```

(In PowerShell the line-continuation character is the backtick `` ` ``. On Mac/Linux it's `\`.)

- `--all-regions` includes Regions you haven't enabled. Without it you only see enabled ones.
- `--query` filters the JSON using a small language called **JMESPath**. `Regions[*].[RegionName,OptInStatus]` means "for every item in `Regions`, take these two fields".
- `--output table` prints a table instead of JSON.

### Step 4: list the AZs in Mumbai

```powershell
aws ec2 describe-availability-zones --region ap-south-1 --profile learn `
    --query "AvailabilityZones[*].[ZoneName,ZoneId,State]" --output table
```

You should see three rows like `ap-south-1a | aps1-az1 | available`. Remember: your `ap-south-1a` might map to a different AZ ID than someone else's.

### Save typing

```powershell
$env:AWS_PROFILE = "learn"      # for this PowerShell window only
aws sts get-caller-identity
```

## 17. Practical 4: the same thing from Python with boto3

### Project structure

Inside this repo you already have a venv. Install boto3 there:

```powershell
.venv\Scripts\activate
pip install boto3
```

For a standalone project the layout would be:

```
aws-fundamentals/
├── main.py
├── requirements.txt      <- one line: boto3
└── README.md
```

### Building block 1: a Session and a client

```python
import boto3

# A Session holds WHO you are (credentials from the "learn" profile)
# and WHERE you're working (the default Region).
session = boto3.Session(profile_name="learn", region_name="ap-south-1")

# A client talks to ONE service.
sts = session.client("sts")

identity = sts.get_caller_identity()   # same as: aws sts get-caller-identity
print(identity["Account"])
print(identity["Arn"])
```

- CLI `get-caller-identity` ↔ boto3 `get_caller_identity()`. Dashes become underscores.
- The response is a plain Python **dict**. Everything from Python lessons 2 and 4 applies.
- Other clients you'll create later: `session.client("s3")`, `session.client("lambda")`, `session.client("bedrock-runtime")`.

### Building block 2: listing Regions

```python
ec2 = session.client("ec2")
response = ec2.describe_regions(AllRegions=True)

for region in response["Regions"]:
    print(region["RegionName"], region["OptInStatus"])
```

`response["Regions"]` is a list of dicts like `{"RegionName": "ap-south-1", "OptInStatus": "opt-in-not-required", "Endpoint": "..."}`.

### Building block 3: listing AZs

```python
# The EC2 client uses the Session's Region (ap-south-1), so this lists Mumbai's AZs.
az_response = ec2.describe_availability_zones()

for az in az_response["AvailabilityZones"]:
    print(az["ZoneName"], az["ZoneId"], az["State"])
```

### Building block 4: errors from AWS

```python
import boto3
from botocore.exceptions import (
    ClientError,
    NoCredentialsError,
    SSOTokenLoadError,
    TokenRetrievalError,
    UnauthorizedSSOTokenError,
)

try:
    session = boto3.Session(profile_name="learn")
    identity = session.client("sts").get_caller_identity()
    print(f"Logged in to account {identity['Account']}")
except (TokenRetrievalError, UnauthorizedSSOTokenError, SSOTokenLoadError):
    print("Your SSO login expired. Run: aws sso login --profile learn")
except NoCredentialsError:
    print("No credentials found. Did you run aws configure sso?")
except ClientError as e:
    code = e.response["Error"]["Code"]          # e.g. "AccessDenied"
    print(f"AWS refused the request: {code}")
```

- `ClientError` covers anything AWS itself rejects: access denied, not found, throttling. `e.response["Error"]["Code"]` tells you which.
- An expired or missing SSO login shows up as one of the three SSO errors (which one depends on the situation), so they're caught together in a tuple.

### What the code deliberately does NOT contain

No access keys. No secret keys. boto3 finds credentials itself using the **credential provider chain**: environment variables → the profile in `~/.aws/config` (your SSO login) → and, when deployed, the IAM role attached to the Lambda/EC2/ECS task. Your code stays the same everywhere and never holds a secret.

### Permissions this needs

Your identity must be allowed to call `sts:GetCallerIdentity` (always allowed), `ec2:DescribeRegions` and `ec2:DescribeAvailabilityZones`. These are read-only. You'll write exactly this kind of narrow policy in Topic 2.

Now go and write the full script yourself: `ex5_whoami.py` (Exercise 4).

## 18. Security best practices (build these habits from day one)

1. Root: MFA on, then stay out.
2. Daily work through Identity Center with MFA.
3. **Never** create access keys for root. Avoid long-lived access keys entirely; use temporary credentials (SSO locally, IAM roles when deployed).
4. **Never** put keys, passwords or tokens in code, `.env` files that get committed, chat or screenshots. Bots scan GitHub for leaked AWS keys and abuse them within minutes (usually for crypto-mining, on your bill).
5. Least privilege: give each person and app only the permissions it needs (Topic 2).
6. CloudTrail records API activity in your account; it's on by default for 90 days of management events (Topic 5).
7. Budgets and alerts before you build anything.
8. Delete what you create when a lab is done.

Further reading: [Well-Architected Security Pillar](https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/welcome.html).

## 19. Common errors and how to fix them

| Error you see | Likely reason | Fix |
|---|---|---|
| `'aws' is not recognized...` | CLI not installed, or PowerShell opened before install | Install, then close and reopen PowerShell |
| `Unable to locate credentials` / `NoCredentialsError` | No profile configured, or you forgot `--profile` | `aws configure sso`, or set `$env:AWS_PROFILE` |
| `The config profile (learn) could not be found` | Typo in the profile name | Check `~/.aws/config` for `[profile learn]` |
| `Token has expired and refresh failed` / `TokenRetrievalError` / `UnauthorizedSSOTokenError` | SSO session expired | `aws sso login --profile learn` |
| `AccessDenied` / `UnauthorizedOperation` | Your role lacks that permission | Check permission set (Topic 2) |
| `ExpiredToken` | Temporary credentials expired | Log in again |
| `InvalidClientTokenId` | Old or wrong credentials set in environment variables | Remove `AWS_ACCESS_KEY_ID` etc. from your environment |
| `Could not connect to the endpoint URL` | Region code typo (e.g. `ap-south1`) | Use the exact code `ap-south-1` |
| `OptInRequired` / `AuthFailure` in a new Region | Region not enabled for your account | Enable the Region (only if you actually need it) |
| "My resource disappeared" | Console set to another Region | Check the Region selector |

**Debugging habit:** when the CLI misbehaves, add `--debug` to see every step (credential lookup, the request, the response). In Python, read the traceback bottom-up, as in Python Lesson 4.

## 20. Cost considerations for this topic

Everything here is free: account setup, IAM Identity Center, budgets, and read-only `Describe*`/`GetCallerIdentity` calls.

Things that **will** cost money later, so you recognise them now: running EC2 instances, EBS volumes (even detached ones), NAT Gateways, OpenSearch domains, RDS databases, and Bedrock tokens. Your zero-spend budget will warn you. Docs: [Managing costs with AWS Budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html).

---

# Part 3: Interview Preparation

Questions at the level asked for 3-5 years of experience. Read the answer, then close the file and say it out loud in your own words. That's the actual practice.

## 21. Basic questions

### Q1. What is AWS, and why would you use it for an AI application?

**Answer:** AWS is a cloud platform that gives on-demand compute, storage, databases, networking, security and managed AI services, paid per use. For an AI app it means I don't buy or run hardware. For a RAG application, for example, I'd use S3 for documents, Lambda or ECS for the application code, Bedrock for the LLM and embeddings, OpenSearch or another vector store for retrieval, API Gateway to expose the API, IAM for permissions and CloudWatch for monitoring. The main benefits are that it scales with demand, I pay only for what's used, and managed services let a small team ship and operate something production-grade.

**Why:** it shows you see AWS as a platform for building and running applications, not a list of service names.

**Real-world example:** an internal "ask our policies" assistant: PDFs in S3, embeddings in OpenSearch, answers from a Bedrock model, served through API Gateway and Lambda.

**Follow-up:** "Why would you use Bedrock instead of hosting an open-source LLM on EC2?" (Hint: no GPU servers to run, pay per token, managed scaling and security; but less control, and per-token cost can exceed a self-hosted GPU at very high, steady volume.)

### Q2. What's the difference between a Region and an Availability Zone?

**Answer:** A Region is a separate geographic area where AWS runs infrastructure, like Mumbai (`ap-south-1`). Each Region contains multiple Availability Zones, which are isolated locations made of one or more data centres with independent power, cooling and networking, connected by low-latency links. I pick a Region for latency, compliance, service availability and cost; I spread resources across AZs so that one AZ failing doesn't take my application down.

**Why:** this distinction is the basis of every high-availability design.

**Real-world example:** two application instances in `ap-south-1a` and `ap-south-1b` behind an Application Load Balancer.

**Follow-up:** "Can multiple AZs in one Region protect you against a full Regional outage?" (No. That needs a multi-Region DR strategy.)

### Q3. Explain IaaS, PaaS, SaaS and serverless with AWS examples.

**Answer:** They differ by how much of the stack I manage. With IaaS, like EC2, I get a virtual machine and manage the OS, runtime and app. With PaaS, like Elastic Beanstalk or RDS, the provider manages the platform and I manage my app or data. SaaS is finished software like Gmail. Serverless, like Lambda, means I provide only code and configuration, it scales automatically, and I pay per request and duration. For an AI API with spiky traffic, I'd lean serverless; for a GPU-heavy self-hosted model I might need EC2 or SageMaker.

**Why:** shows you can connect the model to a real choice.

**Real-world example:** a document-summarisation API on Lambda (spiky, cheap at low volume) vs a fine-tuned Llama model on a GPU EC2 instance (needs specific hardware and drivers).

**Follow-up:** "When would serverless be a bad choice?" (Long-running jobs over Lambda's 15-minute limit, very steady high traffic where always-on is cheaper, GPU needs, cold-start sensitive workloads.)

## 22. Intermediate questions

### Q4. Why deploy across multiple Availability Zones?

**Answer:** To remove single points of failure. Each AZ has independent infrastructure, so if one has a power or network problem, instances in other AZs keep serving. In practice I'd run application instances or containers in at least two AZs behind a load balancer that health-checks them and routes only to healthy ones. But the app tier isn't enough: the database, cache, queues and vector store must also be multi-AZ, otherwise the shared dependency becomes the single point of failure. Managed services like S3 and DynamoDB are multi-AZ by default; RDS needs Multi-AZ turned on; OpenSearch needs to be configured across zones.

**Why:** it shows you think end-to-end, not just about compute.

**Real-world example:** an AI chatbot on ECS Fargate with tasks in three AZs behind an ALB, RDS Multi-AZ for user data, and S3 for documents.

**Follow-up:** "How would you handle a database failure in this design?"

### Q5. What's the difference between high availability and disaster recovery?

**Answer:** High availability reduces downtime from common failures through redundancy and automatic failover, usually across AZs within a Region. Disaster recovery is about restoring service after a major event, potentially losing a whole Region, usually by having data and infrastructure ready in a second Region. DR is measured by RTO, the maximum acceptable downtime, and RPO, the maximum acceptable data loss in time. Strategies go from backup-and-restore (cheapest, slowest) through pilot light and warm standby to multi-site active/active (most expensive, fastest), and you pick based on the business's RTO and RPO.

**Why:** shows you can turn business requirements into architecture.

**Real-world example:** a bank's AI assistant runs multi-AZ in Mumbai (HA) and keeps replicated documents and infrastructure templates in Hyderabad (DR), subject to service and model availability there.

**Follow-up:** "Design for an RTO of 30 minutes and an RPO of 5 minutes." (Hint: at least warm standby, continuous replication, automated failover.)

### Q6. What is the shared responsibility model? Give an AI example.

**Answer:** AWS is responsible for security *of* the cloud: data centres, hardware, network and the managed service software. The customer is responsible for security *in* the cloud: identities and permissions, data protection, network configuration, application code. The line moves by service: on EC2 I patch the OS; on Lambda AWS does. For a Bedrock app, AWS secures the model infrastructure, but I'm responsible for which roles can invoke which models, what sensitive data goes into prompts, guardrails against harmful output, logging, and keeping my S3 documents private.

**Why:** "AWS handles security" is a red flag; this answer shows ownership.

**Real-world example:** a public S3 bucket leaking customer PDFs used for RAG is entirely the customer's fault, not AWS's.

**Follow-up:** "On Lambda, who's responsible for a vulnerable Python library in your code?" (You are.)

## 23. Advanced questions

### Q7. How would you choose a Region for a production generative AI application?

**Answer:** I'd go in order of hard constraints to optimisations. First, compliance and data residency: where is the data allowed to be stored and processed? Second, availability: does the Region offer every service I need, and the specific foundation model, either in-Region or through a cross-Region inference profile whose routing fits the residency rules? Third, latency to users. Fourth, cost, since pricing differs by Region. Fifth, resilience: is there a suitable second Region for DR? For an Indian financial-services RAG app, I'd start with Mumbai, confirm Bedrock model availability and how inference requests are routed, check S3, OpenSearch and Lambda support, and consider Hyderabad for DR.

**Why:** Region choice is a system design decision covering compliance, availability, performance and cost.

**Real-world example:** a team discovers its preferred model is only available via a cross-Region profile that routes outside India, which conflicts with the bank's policy, so they pick a model served in-Region.

**Follow-up:** "What would you do if the model you need isn't available in your primary Region?"

### Q8. What's the difference between regional and global services? Why does S3 confuse people?

**Answer:** Most services are regional: a Lambda function or DynamoDB table exists in one Region and isn't visible from others. Some are global: IAM, Route 53, CloudFront, Organizations. Some resources are zonal, like EC2 instances and EBS volumes, which live in one AZ. S3 is confusing because bucket names share one global namespace, so no two accounts can have the same bucket name, but each bucket and its data physically live in the single Region you choose.

**Why:** it shows precise understanding, and it affects design (e.g. an EBS volume can only attach to an instance in the same AZ).

**Real-world example:** a team creates a bucket in us-east-1 by accident (the old default), then pays extra cross-Region data transfer and adds latency every time their Mumbai Lambda reads documents.

**Follow-up:** "Can you attach an EBS volume from AZ a to an instance in AZ b?" (No. Snapshot it and create a new volume in AZ b.)

## 24. Scenario questions

### Q9. Your AI app runs in Mumbai and the whole Region has a major outage. What do you do?

**Answer:** What I can do during the outage depends on what I prepared before it, so I'd answer with the design. Based on the business RTO and RPO, I'd have a DR Region, for example Hyderabad, with: documents replicated with S3 Cross-Region Replication; database replicas or backups copied there; vector indexes either replicated or rebuildable from the replicated documents; infrastructure defined as code so the stack can be created quickly; container images and Lambda code available there; confirmed availability of the same or an approved substitute model in Bedrock; and DNS failover with Route 53 health checks. I'd also make sure the DR Region meets the same compliance requirements, and I'd test the failover regularly, because an untested DR plan usually fails.

**Why:** an AI app has many dependencies; restoring just the app server isn't recovery.

**Real-world example:** recovering an enterprise RAG platform: S3 replicated documents, re-indexed vectors, redeployed Lambda from CI/CD, Bedrock model available in the DR Region, Route 53 switching traffic.

**Follow-up:** "Does replicating S3 automatically replicate your OpenSearch vector index?" (No. It's a separate system; you replicate it or rebuild it from the source documents, which affects RTO.)

### Q10. Users are in India, Europe and the US, and the app is only in Mumbai. How do you improve performance?

**Answer:** First I'd measure where the time goes, rather than guess. If static frontend files are slow, CloudFront caches them at edge locations near users. If API round trips are the problem, I'd consider regional deployments of the API with latency-based routing in Route 53, keeping data residency in mind. For LLM calls I'd measure network time, retrieval time, time to first token and generation time separately; streaming responses improves perceived latency a lot, and a smaller or regionally available model may help. I wouldn't deploy everything globally by default because it multiplies cost, operational work and data governance concerns.

**Why:** shows you optimise based on measurement, not by adding infrastructure blindly.

**Real-world example:** CloudFront for the React frontend worldwide, the API and model in Mumbai and in a European Region for EU users whose data must stay in the EU.

**Follow-up:** "Would CloudFront alone fix the latency of a Bedrock call?" (No. Most of that time is model generation and the trip to the backend.)

## 25. Architecture and troubleshooting questions

### Q11. Your app runs in three AZs but users still see downtime. What do you check?

**Answer:** I'd follow the request path end to end instead of assuming multi-AZ means available:

1. DNS and routing: is the domain resolving to the right load balancer?
2. Load balancer health checks: are targets marked healthy? Is the health check path itself correct?
3. Instance/container health: crashes, out of memory, failed deployments.
4. CloudWatch logs and metrics: error rates, latency, which requests fail.
5. Network rules: security groups, network ACLs.
6. Shared dependencies: database availability and connection limits, the vector store, S3, Bedrock throttling or quotas, any third-party API.
7. Application errors and timeouts.

I'd also check whether failures are isolated to one AZ (infrastructure) or affect all (a shared dependency or a bad deployment). A recent deployment is the most common cause.

**Why:** availability is an end-to-end property; one shared dependency can take down a perfectly multi-AZ app.

**Real-world example:** all three AZs are healthy, but every request fails because Bedrock is throttling the account after a traffic spike, and the code has no retry with backoff.

**Follow-up:** "How would you tell network latency from LLM inference latency?" (Timestamps/traces around each step: CloudWatch metrics, X-Ray traces, logging time to first token.)

### Q12. A teammate's script works on their laptop but fails on yours with `AccessDenied`. How do you debug it?

**Answer:** Run `aws sts get-caller-identity` with the same profile on both machines to compare *which* identity each is using; often it's a different profile, account or role. Then check the error message, which names the action and resource being denied, and compare that against the permissions attached to my role. Also check the Region, since some resources only exist in one Region. Finally check for stale credentials in environment variables overriding the profile.

**Why:** most AWS permission problems are "you're not who you think you are" or "you're in the wrong Region".

**Real-world example:** a teammate has an old `AWS_ACCESS_KEY_ID` in their environment that silently overrides SSO, so the script runs as a different, more powerful user.

**Follow-up:** "What's the order in which boto3 looks for credentials?"

## 26. Quick-fire questions you should recognise

| Question | Key idea | Covered in |
|---|---|---|
| What is an ARN? | Unique resource identifier | Topic 1 |
| Edge location vs AZ? | CDN cache vs isolated data centre group | Topic 1 |
| What are Local Zones / Wavelength / Outposts? | Metro low latency / 5G edge / on-prem AWS | Topic 1 |
| What are RTO and RPO? | Max downtime / max data loss | Topic 1 |
| Pilot light vs warm standby? | Off until needed vs small but serving | Topic 1 |
| What are opt-in Regions? | Post-2019 Regions, disabled by default | Topic 1 |
| What is an IAM role and why prefer it over keys? | Temporary, assumable credentials | Topic 2 |
| What is least privilege? | Only the permissions needed | Topic 2 |
| What is a VPC? | Your private network in AWS | Topic 4 |
| What is CloudTrail vs CloudWatch? | Who did what vs metrics and logs | Topic 5 |

---

# Part 4: Hands-on Assignment

Full instructions in [`exercises.md`](exercises.md). Checklist:

- [ ] Understand Region vs AZ vs data centre vs edge location (Exercise 1)
- [ ] Account created on the Free plan, root MFA on, zero-spend budget set (Exercise 2)
- [ ] IAM Identity Center admin user with MFA (Exercise 2)
- [ ] AWS CLI v2 installed and `aws configure sso` done with profile `learn` (Exercise 3)
- [ ] `aws sts get-caller-identity` works (Exercise 3)
- [ ] Regions listed with opt-in status (Exercise 3)
- [ ] Mumbai AZs listed with zone IDs (Exercise 3)
- [ ] `ex5_whoami.py` written and running (Exercise 4)
- [ ] Bonus: read your `~/.aws/config`

---

# Part 5: Interview Mode

Now I'm the interviewer. Answer in the thread, in your own words, as if speaking to a real interviewer. Don't re-read the notes while answering; mistakes are fine, that's what this is for.

**How it's scored (out of 10):**

| Area | Points |
|---|---|
| Technical accuracy | 4 |
| Conceptual understanding | 2 |
| Practical knowledge | 2 |
| Communication and structure | 2 |

After you answer I'll give your score, what you got right, what's missing, corrections, an ideal answer, and a follow-up question.

### Interview Question 1

> **Explain AWS global infrastructure. What's the difference between a Region, an Availability Zone, a data centre and an edge location?**
>
> **Then:** a bank in India asks you to deploy their RAG chatbot. Right now it runs on one server in one AZ in Mumbai. How would you use Regions and AZs to make it highly available, and what would you add so it can recover if the whole Mumbai Region goes down? They say they can be down for at most 1 hour and lose at most 15 minutes of data.

**Rule:** we move to Topic 2 (IAM) only after Topic 1's exercises are reviewed and this question is answered and discussed.

---

## Mistakes beginners make (don't be one)

- Using the root user for everything.
- Skipping MFA.
- Creating access keys and pasting them into code or a `.env` file that gets committed.
- No budget, then leaving something running.
- Looking at the wrong Region and thinking a resource vanished.
- Saying "AWS handles security" in an interview.
- Saying "multi-AZ" protects against a Region outage. It doesn't.
- Confusing edge locations with AZs.

## Self-check

1. Is IAM regional or global?
2. Your Lambda function "disappeared" from the console. First thing to check?
3. Root user vs Identity Center admin user?
4. What does `OptInStatus: not-opted-in` mean?
5. Why might `ap-south-1a` be a different building for you and your colleague? What identifier is the same for both?
6. Pilot light vs warm standby?
7. RTO 4 hours, RPO 24 hours. Which DR strategy is probably enough?
8. In boto3, Session vs client?
9. Where do AWS access keys go in your code?

<details>
<summary>Answers</summary>

1. Global.
2. The Region selector (top right).
3. Root is the sign-up email: unlimited, unrestrictable, use rarely with MFA. The admin user logs in via Identity Center with temporary credentials for daily work.
4. The Region exists but isn't enabled for your account (an opt-in Region).
5. AWS maps AZ names to physical AZs randomly per account in older Regions. The AZ ID (e.g. `aps1-az1`) is consistent across accounts.
6. Pilot light can't serve traffic until you turn things on; warm standby serves immediately at reduced capacity.
7. Backup and restore.
8. A Session holds credentials and default Region; a client calls one specific service.
9. Nowhere. Locally they come from your SSO profile; deployed, from the IAM role.

</details>

## Resources

| What | Link |
|---|---|
| Regions and AZs map | https://aws.amazon.com/about-aws/global-infrastructure/regions_az/ |
| AZ IDs explained | https://docs.aws.amazon.com/global-infrastructure/latest/regions/az-ids.html |
| Shared responsibility model | https://aws.amazon.com/compliance/shared-responsibility-model/ |
| DR strategies whitepaper | https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html |
| Free Tier FAQ | https://aws.amazon.com/free/faqs/ |
| Root user best practices | https://docs.aws.amazon.com/IAM/latest/UserGuide/root-user-best-practices.html |
| IAM Identity Center | https://docs.aws.amazon.com/singlesignon/latest/userguide/what-is.html |
| Install AWS CLI | https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html |
| CLI with SSO | https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sso.html |
| boto3 docs | https://boto3.amazonaws.com/v1/documentation/api/latest/index.html |
| AWS Budgets | https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html |
| Well-Architected Security Pillar | https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/welcome.html |
| Free hands-on courses | https://skillbuilder.aws/ |

**Next topic:** Topic 2, AWS accounts, IAM, roles, policies and security, after this one is done.
