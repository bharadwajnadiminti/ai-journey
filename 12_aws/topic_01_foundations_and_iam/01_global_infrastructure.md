# 1: AWS Global Infrastructure: Regions, Availability Zones and Edge Locations

**[Topic 1: Foundations and access](../README.md#topic-1-foundations-and-access)** · **Sub-topic 1 of 42** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md)

**Previous:** [Kubernetes concepts (Docker and CI/CD)](../../11_docker_and_cicd/topic_02_cicd_and_kubernetes/06_kubernetes_concepts.md) · **Next:** [2: IAM: Users, Roles, Policies and Permissions](02_iam_fundamentals.md)

---

## PART A: Topic Overview

### What "the cloud" is made of

When you call `boto3.client("bedrock-runtime")` and get an answer from an LLM, a real computer in a real building did the work. That building has walls, a power supply and air conditioning. "The cloud" means that the computers belong to someone else and that you rent them.

AWS has such buildings in many countries. **Global infrastructure** is the word for how these buildings are organised. You need to understand three levels:

- A **Region** is a part of the world where AWS has a group of buildings, for example Mumbai.
- An **Availability Zone** (AZ) is one independent group of buildings inside a Region. Mumbai has three.
- An **edge location** is a small site close to users. It keeps copies of files so they load faster. There are hundreds of these around the world.

You'll never see an address or choose a building. You choose a Region, and sometimes an Availability Zone. AWS does the rest.

### Why it matters to you as an AI Engineer

It may sound like something for network specialists. But the choice of Region is one of the first decisions in every AI project, and it's difficult to change later. Here are four situations where it decides whether your project works.

**The model isn't there.** You read about a new model on Bedrock, you write the code for Mumbai, and you get an error that the model can't be found. Models don't appear in all Regions at the same time. New ones often come to the US Regions first.

**The data may not leave the country.** Your customer is an Indian bank. The documents, the questions and the answers must stay in India. That limits you to Mumbai and Hyderabad, and it also limits which models you can use and how you call them.

**A building loses power.** Your chatbot runs on one server in one Availability Zone. The zone has a problem, and the chatbot is gone until it's repaired. If you'd used two zones, your users wouldn't have noticed.

**Users far away complain.** Your API runs in Mumbai, and someone in Germany uses it. Each request travels thousands of kilometres in both directions. You need to know what can be made faster and what can't.

### What problem this structure solves

Before the cloud, a company that wanted a reliable system needed two data centres of its own, far enough apart that one flood couldn't reach both, with fast cables between them. Only large companies could pay for this.

AWS has built this once for everyone. Availability Zones are far enough apart that one local problem doesn't affect them all. They're also close enough that data can be copied between them almost immediately. You use this by choosing two or three zones in a form. You don't build anything.

### What you gain and what it costs

You can start a system in another country in minutes, and you can survive the loss of a whole building without a specialist team. This is an enormous advantage.

But distance has a price. Copying data between zones costs a little, and between Regions it costs more. Running everything twice, in two Regions, can almost double your bill, and it makes the system harder to operate. That's why good engineers don't automatically choose the most secure option. They ask how long the system may be unavailable, and then build exactly what's needed.

---

## PART B: Important Concepts, Explained One at a Time

### 1. A Region

A **Region** is an area with several data centres that work together. Each has a name and a code. You use the code in your programs:

- Mumbai is `ap-south-1`.
- Hyderabad is `ap-south-2`.
- Singapore is `ap-southeast-1`.
- North Virginia in the USA is `us-east-1`, the oldest and one of the largest Regions.
- Oregon in the USA is `us-west-2`.
- Frankfurt is `eu-central-1`.

The code can be read: `ap` stands for Asia Pacific, `south` for the direction, and `1` because it was the first one there.

The most important fact is that **Regions are separate**. If you create an S3 bucket in Mumbai, its data stays in Mumbai. AWS doesn't copy it to another Region unless you ask for it. If the whole Singapore Region has a problem, Mumbai isn't affected.

This also explains a moment of shock that every beginner has. You create something, log in the next day, and it's gone. Usually it isn't gone. The website shows another Region. Look at the top right corner first.

### 2. Regions that must be switched on

Older Regions, like Mumbai, are available immediately. Regions that were opened after March 2019 are switched off at first, and Hyderabad is one of them. You switch them on in your account settings. AWS calls them **opt-in Regions**.

If your code runs in Mumbai but fails in Hyderabad with an authentication error, check this first. And if you don't need a Region, leave it off. Attackers who get into an account like to start servers in Regions that nobody looks at.

### 3. An Availability Zone

Inside a Region there are several **Availability Zones**, usually three or more. Each consists of one or more data centres with its own power, cooling and network. They're physically apart, but no more than about 100 kilometres, and connected by very fast private cables.

Both facts matter:

- **Apart** means that a fire or a power failure in one zone doesn't affect the others.
- **Close** means that a message between zones takes only a few milliseconds or less. A database can write each entry in two zones before it says "saved".

The zones in Mumbai are called `ap-south-1a`, `ap-south-1b` and `ap-south-1c`. When you create a server or a subnet, you choose one of them. When you hear "make it multi-AZ", it means: run it in at least two of these zones at the same time.

### 4. Why "1a" isn't always the same place

In older Regions, AWS distributes the names differently for each account. Your `ap-south-1a` may be another building than your colleague's `ap-south-1a` in another account. AWS does this because most people choose "a" first, and that zone would be full.

If two accounts need to be sure they mean the same place, they use the **AZ ID**, such as `aps1-az1`. It's the same for everyone. For your own account, you don't have to think about it.

### 5. What works in one zone, in one Region or everywhere

Every AWS service belongs to one of three groups. It's worth knowing them, because they tell you what you have to take care of yourself.

**Some things live in one zone.** An EC2 server, its disk and a subnet are in exactly one zone. If this zone fails, they fail. A disk in zone a can't be connected to a server in zone b. For these things, **you** must arrange a second copy.

**Most services live in one Region.** S3, Lambda, DynamoDB, SQS and Bedrock belong here. You only choose the Region, and AWS spreads the service over several zones by itself. This is a big reason why beginners should prefer them. You get protection against the loss of a building without doing anything.

**A few services are global.** IAM, the DNS service Route 53 and the content network CloudFront exist once for your whole account. A role that you create is valid in all Regions.

S3 has a special feature that's often asked in interviews. The **name** of a bucket must normally be unique in the whole world, but the **data** is in one Region.

```mermaid
flowchart TB
    G["global: IAM, Route 53, CloudFront"] --> R["one Region: S3, Lambda, DynamoDB, SQS, Bedrock<br/>AWS spreads them over the zones"]
    R --> A["zone a<br/>server, disk, subnet"]
    R --> B["zone b<br/>YOU arrange the second copy"]
```

**How to read this diagram**

Read it from top to bottom. Each level is smaller than the one above it, and you have more to do yourself.

1. **The top box, global.** IAM users and roles, Route 53 and CloudFront exist once for your whole account. You create a role once, and it's valid in Mumbai and in Virginia.
2. **The middle box, one Region.** You create an S3 bucket or a DynamoDB table in Mumbai, and AWS itself spreads the data over several zones. If one zone fails, you don't have to do anything.
3. **The two boxes at the bottom, one zone each.** An EC2 server or a disk is in exactly one zone. If zone a fails, that server is gone. The second copy in zone b only exists if you've created it.

**Remember:** for each service that you use, ask which of the three levels it's on. For services at the bottom level, protection against a failed zone is your job.

### 6. Edge locations

Your chatbot has a web page with images and JavaScript files. These are the same for all users. It would be a waste to send them from Mumbai to Berlin each time.

**CloudFront** solves this. It keeps copies in **edge locations**, small sites in many cities. The first user in Berlin waits for the files from Mumbai. After that, the copy is in Berlin or nearby, and the next user gets it quickly.

It's important to understand what edge locations **don't** do. They don't run your LLM, and they don't make the model think faster. An answer that's created individually for each question can't be prepared in advance. CloudFront can help the page appear quickly, but the answer still comes from your Region.

### 7. Special locations for special needs

You'll rarely use these, but you should recognise the names:

A **Local Zone** brings some AWS services, mainly servers, into a city that has no Region of its own. It's for applications that need answers in a few milliseconds, such as games. **Wavelength** puts servers into the networks of mobile phone providers. **Outposts** is AWS hardware that's installed in a company's own building, for example because the data isn't allowed to leave a factory.

If you design a normal RAG application, you don't need any of them.

### 8. Protection against small and large problems

Two terms sound similar and mean different things.

**High availability** means that the system continues when something ordinary breaks: a server, a program, one zone. You reach it by running several copies in several zones. A load balancer sends users only to the healthy ones. This happens automatically and within seconds or minutes.

**Disaster recovery** is the plan for a rare, large problem: a whole Region isn't reachable, or someone deleted the database. You reach it with backups and copies in **another** Region.

The most common mistake in interviews is to say "we're in three zones, so we're protected against a disaster". Three zones are still one Region. And if someone deletes a table, it's deleted in all three zones at the same time.

### 9. Two numbers that decide everything: RTO and RPO

How much protection do you need? You answer this with two questions to the business side:

**How long may the system be unavailable?** This is the **RTO**, the recovery time objective. If the answer is one hour, you must be able to have it running again within one hour.

**How much data may be lost?** This is the **RPO**, the recovery point objective. It's measured in time. If you make a backup every night at midnight and the database breaks at 6 PM, you lose 18 hours of data. If the business accepts at most 15 minutes, one backup per night isn't enough.

Take a chatbot for internal documentation. Four hours without it are annoying but not terrible. The documents are also stored elsewhere. RTO four hours, RPO 24 hours. Now take an assistant that helps with payments. Here, 15 minutes may already be too long. The two systems need quite different designs, although both are "RAG chatbots".

```text
last backup              the failure                         running again
midnight                 6 PM                                10 PM
   |------------------------|-----------------------------------|
   |<---- data is lost ---->|<------ nobody can work ---------->|
          18 hours                        4 hours
          RPO: how much may that be?      RTO: how much may that be?
```

**How to read this diagram**

The line is time, from left to right. There are three moments on it.

1. **Midnight:** the last backup was made. Everything up to this point is safe.
2. **6 PM:** the system fails. All the data that was written between midnight and 6 PM isn't in any backup. That's the left arrow: **18 hours of data are lost**.
3. **10 PM:** the system runs again. Between 6 PM and 10 PM, nobody could work. That's the right arrow: **4 hours of interruption**.

RPO looks **back** from the failure (how much data may I lose?), and RTO looks **forward** (how long may I be down?). The two have different solutions. More frequent backups make the left arrow shorter, but they don't help the right one. For that, you need prepared servers or a practised recovery.

### 10. Four ways to prepare a second Region

They're ordered from cheap and slow to expensive and fast:

**Backup and restore.** In the second Region, there are only copies of your data. After a disaster, you build the whole system there first. It takes hours, but costs very little.

**Pilot light.** The data is copied continuously, and the most important parts are prepared but switched off. After a disaster, you switch them on. This takes some tens of minutes.

**Warm standby.** A small but complete copy of the system is running all the time. After a disaster, you send the users there and make it larger. This takes minutes.

**Active in both Regions.** Both systems serve users all the time. If one fails, the other takes over almost at once. It's the most expensive way, and the hardest, because both must always have the same data.

For most AI applications, the first or second is enough. You decide with RTO and RPO, not with a feeling.

### 11. How an AI Engineer chooses a Region

Go through these questions in this order. The order is important, because an answer near the top can exclude a Region completely.

1. **What does the law or the customer demand?** If the data must be stored and processed in India, only Indian Regions remain.
2. **Are all services available there?** Check every service in your design.
3. **Is the model available there, and how?** [Section 12](#12-a-trap-with-bedrock-where-is-the-text-processed) explains why "how" matters.
4. **Where are the users?** Closer is faster.
5. **What does it cost?** Prices differ between Regions.
6. **Are the limits high enough?** Bedrock has limits on the number of tokens per minute, and graphics cards aren't available in the same quantity everywhere.
7. **Is there a second Region that fits?** For Mumbai, Hyderabad is an obvious candidate.

### 12. A trap with Bedrock: where is the text processed?

With Bedrock, you can call a model in three ways:

- **Inside one Region.** The request is processed exactly there.
- **Across Regions in one part of the world.** You call Mumbai, but Bedrock may send the request to another Region in the same geographic area if there's more capacity.
- **Globally.** Bedrock may use any suitable Region worldwide.

The second and third ways are called **cross-Region inference**. They give you more capacity, and some models are only offered this way.

Now think about the bank again. Your code says `ap-south-1`. Your bucket is in Mumbai. Everything looks as if the data stayed in India. But if you use a global inference profile, the prompt, with the customer's text in it, may be processed on another continent. Your code wouldn't show it. So always check **which kind of model ID you're using**, and discuss it with the people responsible for data protection.

### 13. What data transfer costs

Data coming **into** AWS from the internet is free. Data going **out** is charged per gigabyte. Between two zones, there's a small charge in both directions, and between Regions there's a larger one.

For text, this rarely matters. An answer from a chatbot is a few kilobytes. It matters when you move large things: model files with 20 GB, training images or complete backups. A typical expensive mistake is to have the data in one Region and the training server in another. Each training run then pays for the whole transfer again. Keep the data, the computing power and the model in the same Region.

### 14. Forbidding Regions

Companies often allow only a few Regions with a company-wide rule (an SCP, [3: IAM policy types](03_iam_policy_types.md)). It uses the condition `aws:RequestedRegion`. There are two reasons: data can't end up in the wrong country by mistake, and attackers can't start servers in a forgotten corner. If you get "explicit deny in a service control policy" in one Region and not in another, you've found this rule.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. AWS's own maps are on the linked pages.

### Diagram 1: What's inside a Region

```mermaid
flowchart TB
    EDGE["Edge locations in many cities<br/>copies of files, close to users"] -.->|"AWS network"| REGION
    subgraph REGION["Region Mumbai: ap-south-1"]
        subgraph AZ1["Zone ap-south-1a"]
            DC1["Data centres"]
        end
        subgraph AZ2["Zone ap-south-1b"]
            DC2["Data centres"]
        end
        subgraph AZ3["Zone ap-south-1c"]
            DC3["Data centres"]
        end
        AZ1 <-->|"fast private cables"| AZ2
        AZ2 <--> AZ3
    end
```

**How to read this diagram**

Begin with the large box and then look at what's inside and outside it.

1. **The large box is the Region**, here Mumbai. It's what you write in your code: `region_name="ap-south-1"`.
2. **The three boxes in it are the Availability Zones.** Each has its own data centres, power supply and network. So a fire or a power failure in zone a doesn't reach zone b.
3. **The arrows between the zones** are fast private cables. They're so quick that a database in zone a can keep its copy in zone b up to date all the time.
4. **The box at the top, outside the Region**, stands for the edge locations. They're in many cities and hold copies of files close to the users. The dotted line means: when something isn't there, it's fetched from the Region over AWS's own network.

**Example:** a user in Chennai opens your chat page. The page itself comes from an edge location in Chennai. The question goes to your containers in Mumbai, which run in two or three of the zones.

Official interactive map: [AWS Regions and Availability Zones](https://aws.amazon.com/about-aws/global-infrastructure/regions_az/)

### Diagram 2: The same name can mean different places

```mermaid
flowchart LR
    subgraph A["Your account"]
        A1["ap-south-1a"]
        A2["ap-south-1b"]
    end
    subgraph B["Your colleague's account"]
        B1["ap-south-1a"]
        B2["ap-south-1b"]
    end
    A1 --> ID1["real place: aps1-az1"]
    A2 --> ID2["real place: aps1-az2"]
    B1 --> ID2
    B2 --> ID1
```

**How to read this diagram**

On the left are two accounts, and on the right the real places. Follow one arrow at a time.

1. In your account, `ap-south-1a` leads to the real place `aps1-az1`.
2. In your colleague's account, a zone with the **same name** leads to `aps1-az2`, another place.
3. So if you both say "we're using zone 1a", you may be in different data centres.

Why does it matter? Traffic between two zones costs money and takes a little longer. If you want to put your server next to your colleague's, compare the **AZ IDs** (`aps1-az1`), not the names.

This is only an example. Your own mapping may be different, and the lab in [Part F](#part-f-practical-implementation) shows you how to see it. AWS assigns names in this way only in older Regions, opened up to November 2012. In newer Regions, the names are the same for all.

Official explanation: [AZ IDs](https://docs.aws.amazon.com/global-infrastructure/latest/regions/az-ids.html)

### Diagram 3: How much preparation do you need?

```mermaid
flowchart LR
    BR["Backup and restore<br/>back in hours<br/>cheapest"] --> PL["Pilot light<br/>back in tens of minutes"] --> WS["Warm standby<br/>back in minutes"] --> AA["Active in both Regions<br/>almost no interruption<br/>most expensive"]
```

**How to read this diagram**

These are four ways to prepare for the failure of a whole Region. From left to right, you're back faster, and you pay more.

1. **Backup and restore:** in the second Region, there are only copies of the data. When something happens, you first have to build everything. That takes hours.
2. **Pilot light:** the database is already running there and is kept up to date. The servers are prepared but switched off.
3. **Warm standby:** a small version of the complete system is always running. You only have to make it larger and send the users there.
4. **Active in both Regions:** both serve users all the time. If one fails, the other simply carries on.

**How to use it:** begin on the left and ask, "Is this fast enough for my RTO?" If yes, stop there. Only move one step to the right if the answer is no, because each step costs money every month, even if nothing ever happens.

Official whitepaper with AWS's own diagrams: [Disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)

---

## PART D: AI Engineering Use Case

### The business problem

An Indian insurance company wants a chatbot that helps its employees with claims. It answers from the company's policy documents. These are the requirements:

- All data must stay in India.
- If one data centre fails, nobody should notice.
- If the whole Mumbai Region fails, the chatbot must be back within **one hour**, and at most **15 minutes** of data may be lost.
- The web page must load quickly in all parts of the country.

### The design

```mermaid
flowchart TB
    U["Employees across India"] --> CF["CloudFront<br/>web page"]
    U --> R53["Route 53<br/>decides which Region"]
    R53 --> M
    R53 -.->|"only if Mumbai fails"| H
    subgraph M["Mumbai: the main system"]
        ALB1["Load balancer"] --> APP1["FastAPI containers<br/>in three zones"]
        APP1 --> D1["Documents, vectors,<br/>chat history"]
        APP1 --> B1["Bedrock"]
    end
    subgraph H["Hyderabad: a small copy, always running"]
        ALB2["Load balancer"] --> APP2["Few containers"]
        APP2 --> D2["Copied data"]
        APP2 --> B2["Bedrock"]
    end
    D1 -->|"copied continuously"| D2
```

**How to read this diagram**

Begin at the top with the employee, and follow the solid arrows first. That's a normal day.

1. The browser loads the web page from **CloudFront**, from a location close to the employee.
2. **Route 53** answers the question "where's the application?" On a normal day, it always says Mumbai.
3. In **Mumbai**, the load balancer distributes the requests to containers in three zones. They fetch documents and chat history and ask Bedrock.
4. The arrow at the bottom from Mumbai to Hyderabad, "copied continuously", runs all the time, on normal days too. That's why the data in Hyderabad are nearly up to date.

Now the **dotted arrow**: it's only used when Mumbai fails. Then Route 53 sends everybody to Hyderabad. A few containers are already running there, and more are added.

**Remember:** this is the warm standby from the diagram above. The second Region isn't empty, but it's small.

### Building it, decision by decision

**First decision: which Regions?** "All data must stay in India" leaves Mumbai and Hyderabad. Before anything else, the team checks whether the chosen model can be called **inside** both Regions. It finds that its favourite model is offered only through a global profile. That isn't permitted here, so it takes another model that passes its quality tests. It's good that this was discovered on the first day and not a week before the launch.

**Second decision: how to survive the loss of a data centre?** The FastAPI application runs in containers in three zones. A load balancer checks regularly whether they respond. If a zone fails, it sends the users to the other two. S3, DynamoDB and Bedrock use several zones without any work. The vector database needs a setting for this, and the team turns it on.

**Third decision: how to survive the loss of Mumbai?** The limit is one hour. "Backup and restore" would take several hours. "Active in both Regions" would be too expensive. The team chooses warm standby: a small complete system in Hyderabad.

**Fourth decision: how does the data get there?** S3 can copy new documents to another Region automatically, and with an extra option, it's designed to copy nearly all of them within 15 minutes. DynamoDB copies the chat history with a feature called global tables. The vector database doesn't copy itself automatically. So the same process that creates embeddings also runs in Hyderabad and fills the search index there from the copied documents.

### Why not simply copy the vectors by hand each night?

Because then up to 24 hours of new documents would be missing in the search, and the limit is 15 minutes. There's a second trap here: both Regions must use **the same embedding model**. Vectors from two different models can't be compared, and the search in Hyderabad would return nonsense without any error message.

### What happens on a bad day

**One container crashes.** It's replaced automatically. Nobody notices.

**One zone fails.** The load balancer stops using it. The other two zones take over the work. This only goes well if they have enough reserve, so the team always runs more containers than it needs.

**All of Mumbai isn't reachable.** Route 53 notices that the main system doesn't respond and sends users to Hyderabad. The small system starts more containers. For some minutes, answers are slower, and the last few chat messages may be missing. The limits of one hour and 15 minutes are met.

**The team never tested it.** This is the worst case. On the day of the disaster, it turns out that a secret, an image or a permission is missing in Hyderabad. That's why the team moves to Hyderabad on purpose twice a year, on a quiet Sunday.

---

## PART E: Integration with AI Engineering Technologies

### Python/boto3: always set the Region explicitly

```python
import boto3

session = boto3.Session(profile_name="learn", region_name="ap-south-1")
bedrock = session.client("bedrock-runtime")          # Mumbai endpoint
bedrock_dr = session.client("bedrock-runtime", region_name="ap-south-2")  # Hyderabad endpoint
```

A client is bound to one Region. Creating a Bedrock client with the wrong Region is the classic cause of "model not found".

### Listing where a service is offered

```python
regions = boto3.Session().get_available_regions("bedrock-runtime")
print(sorted(regions))     # from the SDK's bundled data: good hint, not a guarantee for every model
```

For models, query Bedrock itself in each Region (`bedrock.list_foundation_models()`), [sub-topic 15](../topic_04_bedrock/15_bedrock_architecture.md).

### FastAPI

Read the Region from configuration (an environment variable such as `AWS_REGION`, which Lambda and ECS set for you) so the same container image runs in Mumbai and Hyderabad.

### LangChain / LangGraph

`ChatBedrockConverse(model=..., region_name="ap-south-1")` and `BedrockEmbeddings(region_name=...)`. In DR, the same graph runs with a different Region setting. Make sure **embeddings use the same model in both Regions**, or the vectors won't be comparable.

### Docker

ECR repositories are regional. Replicate images to the DR Region with **ECR replication** so the DR stack can pull without reaching Mumbai.

### Vector databases

Indexes don't replicate automatically across Regions. Options: run ingestion in both Regions from replicated S3 data, snapshot and restore, or use a vector store with built-in cross-Region features.

---

## PART F: Practical Implementation

> **Cost:** everything here is free (read-only API calls and console browsing).

### 1. Prerequisites

AWS account secured as in [2: IAM](02_iam_fundamentals.md) (root MFA, Identity Center admin), AWS CLI v2 with SSO profile `learn`, Python with boto3.

### 2. Console steps

1. Sign in through your access portal. Open **EC2**.
2. Region selector (top right) > **Asia Pacific (Mumbai)**; note `ap-south-1`.
3. EC2 dashboard > **Service health** panel. Note the names and IDs of the zones.
4. Switch to **Singapore** and see that the console context changes; nothing moves.
5. Open **IAM**: the selector says **Global**.
6. Account menu > **Account** > **AWS Regions**: see Hyderabad listed as disabled by default (opt-in). Don't enable unless needed.

### 3. CLI commands

```powershell
aws sso login --profile learn

aws ec2 describe-regions --all-regions --profile learn `
    --query "Regions[*].[RegionName,OptInStatus]" --output table

aws ec2 describe-availability-zones --region ap-south-1 --profile learn `
    --query "AvailabilityZones[*].[ZoneName,ZoneId,State]" --output table

aws ec2 describe-availability-zones --region ap-south-1 --all-availability-zones --profile learn `
    --query "AvailabilityZones[*].[ZoneName,ZoneType,OptInStatus]" --output table

aws account list-regions --profile learn --query "Regions[*].[RegionName,RegionOptStatus]" --output table
```

| Command | What it does |
|---|---|
| `describe-regions --all-regions` | All Regions, including ones not enabled |
| `describe-availability-zones` | AZs in the Region (names, IDs, state) |
| `--all-availability-zones` | Also lists Local Zones and Wavelength Zones with their opt-in status |
| `account list-regions` | Region opt-in status from the Account Management API |

### 4. Python/boto3

```python
"""infra_explorer.py - print Regions and Mumbai's AZs."""
import boto3
from botocore.exceptions import ClientError, NoCredentialsError

def main() -> None:
    session = boto3.Session(profile_name="learn", region_name="ap-south-1")
    ec2 = session.client("ec2")
    try:
        regions = ec2.describe_regions(AllRegions=True)["Regions"]
        enabled = [r["RegionName"] for r in regions if r["OptInStatus"] != "not-opted-in"]
        print(f"Total Regions: {len(regions)}, enabled for me: {len(enabled)}")

        for az in ec2.describe_availability_zones()["AvailabilityZones"]:
            print(f'{az["ZoneName"]:15} {az["ZoneId"]:10} {az["State"]}')
    except NoCredentialsError:
        print("No credentials. Run: aws sso login --profile learn")
    except ClientError as e:
        print("AWS error:", e.response["Error"]["Code"])

if __name__ == "__main__":
    main()
```

### 5. Project structure

```
infra-lab/
├── infra_explorer.py
└── requirements.txt     # boto3
```

### 6. IAM permissions

`ec2:DescribeRegions`, `ec2:DescribeAvailabilityZones`, `account:ListRegions` (read-only).

### 7. Network setup

None.

### 8. Security best practices

- Restrict Regions with SCPs in organisations.
- Don't enable opt-in Regions you don't use.
- Keep identical security controls in every Region you use (CloudTrail multi-Region trail, GuardDuty per Region).

### 9. Common errors

| Error | Cause | Fix |
|---|---|---|
| `Could not connect to the endpoint URL` | Region typo (`ap-south1`) | Use exact code |
| `OptInRequired` / `AuthFailure` in a Region | Region not enabled | Enable it if needed |
| Resource "missing" in console | Wrong Region selected | Switch Region |
| Bedrock `ValidationException`/model not found | Model not offered in that Region, or wrong model/profile ID | Check model availability per Region |
| EBS volume can't attach | Volume and instance in different AZs | Take a snapshot and create a new volume from it in the correct AZ |

### 10. Debugging techniques

- Print `client.meta.region_name` to confirm the Region a client uses.
- CLI `--debug` shows the endpoint being called.
- CloudTrail is per Region (a multi-Region trail collects all).

### 11. Cost considerations

Free here. In real systems watch cross-AZ and cross-Region transfer, duplicate DR stacks, and replication charges.

### 12. Cleanup

Nothing to clean up.

### Development vs production

| Development | Production |
|---|---|
| Single Region, single AZ is fine | Multi-AZ always; multi-Region if RTO/RPO require it |
| Use whichever Region has the newest models | Region chosen by compliance, availability, latency, cost |

---

## PART G: Interview Preparation

**Question 1: Explain Region vs Availability Zone vs data centre vs edge location.**

**Answer:**
A Region is an isolated geographic area, like Mumbai `ap-south-1`, containing multiple Availability Zones. An AZ is one or more data centres with independent power, cooling and networking, physically separated from the other AZs but connected with low-latency private links, so you can replicate synchronously and spread an app across them for high availability. A data centre is the physical building; customers never choose one. Edge locations are a separate global network of sites used by CloudFront, Route 53 and similar services to cache content and terminate connections close to users. They don't host your compute or databases.

**Why:**
This is the foundation for every availability and latency discussion.

**Real-world example:**
A RAG API in Mumbai across three AZs, with its React frontend served from CloudFront edge locations nationwide.

**Possible follow-up question:**
Does deploying in three AZs protect against a Region outage?

**Follow-up answer:**
No. AZs are inside one Region. A Region-wide problem (or a regional control-plane issue) needs a multi-Region DR strategy based on RTO and RPO.

---

**Question 2: How would you choose a Region for a production GenAI application in India?**

**Answer:**
I'd start with the hard constraints: data residency and compliance, because regulated customers may require data to be stored and processed in India. Next, availability: every service I need, and the specific Bedrock model, must be available in that Region, either in-Region or through an inference profile whose routing stays within approved geographies. Then latency to users, cost, quotas such as model throughput and GPU capacity, and finally whether there's a suitable DR partner Region. For an Indian bank I'd evaluate Mumbai as primary with Hyderabad for DR, verify the model is served in-Region in both, and enforce the choice with an SCP on `aws:RequestedRegion`.

**Why:**
It shows Region choice as a structured system design decision, not habit.

**Real-world example:**
A team found its preferred model was only available via a global cross-Region profile; for the bank they chose a model served in-Region instead.

**Possible follow-up question:**
What if the required model isn't in your primary Region at all?

**Follow-up answer:**
Options: choose an equivalent model that is available; use a geographic cross-Region inference profile if the compliance team approves the routing; or, if residency allows, call a model in another Region while keeping data stores local and sending only the minimum context. Each option is a compliance decision, so I'd document it and get approval rather than decide alone.

---

**Question 3: What's the difference between high availability and disaster recovery? Explain RTO and RPO.**

**Answer:**
High availability minimises downtime from common failures through redundancy and automatic failover, typically across AZs within a Region. Disaster recovery restores service after a major event like losing a Region, using a second Region and replicated data. RTO is the maximum acceptable time to restore service; RPO is the maximum acceptable data loss measured in time. Together they decide the DR strategy: backup and restore (hours), pilot light, warm standby (minutes), or multi-site active/active (near zero, most expensive).

**Why:**
It shows you can map business requirements to architecture and cost.

**Real-world example:**
A claims chatbot has an RTO of 1 hour and an RPO of 15 minutes. That leads to a warm standby in Hyderabad with S3 replication and DynamoDB global tables.

**Possible follow-up question:**
Pilot light vs warm standby?

**Follow-up answer:**
Pilot light keeps data replicated and core infrastructure defined but not serving; you must start and scale resources before taking traffic. Warm standby runs a smaller fully functional copy that can serve traffic immediately and just needs scaling, so its RTO is lower and its cost higher.

---

**Question 4: Users in Europe complain the Mumbai-hosted chatbot is slow. What do you do?**

**Answer:**
Measure first: break latency into frontend asset loading, network round trip to the API, retrieval time, and model time (time to first token, generation time). If static assets are slow, serve them via CloudFront. If round trips dominate, consider CloudFront in front of the API (persistent connections to origin) or Global Accelerator, and only then a European deployment with latency-based routing, which also raises data residency questions for EU users. For model latency, streaming responses improve perceived speed, and a smaller model or shorter prompts reduce generation time. I wouldn't jump to multi-Region without evidence, because it doubles cost and operational effort.

**Why:**
Shows measurement-driven optimisation and awareness that edge caching doesn't speed up LLM inference.

**Real-world example:**
A team found 70% of latency was generation time; enabling streaming and trimming retrieved context helped more than moving Regions.

**Possible follow-up question:**
Can CloudFront cache LLM responses?

**Follow-up answer:**
Generally not usefully: responses are personalised and requests are POSTs. Semantic caching of answers for repeated questions belongs in the application layer (for example a cache keyed on embeddings), not at the CDN.

---

## PART H: Production Notes and Troubleshooting

### What to do in real projects

**Use at least two zones for everything that users depend on.** For services like Lambda or DynamoDB, you don't need to do anything. For servers, containers and databases, you do.

**Ask for RTO and RPO before you design.** If you ask "should it always be available?", everyone says yes. Ask instead: "What does one hour without this system cost?" The answer often shows that a simple backup is enough.

**Describe your infrastructure as code** ([sub-topic 41](../topic_09_production_architecture/41_iac_ha_dr.md)). If the setup exists only as clicks in a website, nobody can build it again in another Region under time pressure.

**Write down everything the second Region needs.** People remember the database. They forget the secrets, the encryption keys, the container images, the prompts, the guardrails, the vector index and the raised Bedrock limits. All of these are separate for each Region.

### Mistakes that happen often

**The application is in three zones, the database is in one.** If that zone fails, all three copies of the application are useless.

**There's no reserve.** Three containers run at 90 percent each. One zone fails, and the remaining two would need 135 percent. They fail too.

**The Region is written in the code.** `ap-south-1` appears in 40 files. In an emergency, nobody can change that quickly. Read it from an environment variable.

**Everything is built for two Regions from the beginning.** A startup with 50 users pays double and has twice the work, although nobody asked for it.

### When something doesn't work

| What you notice | What to check |
|---|---|
| Your resource has disappeared | The Region at the top right of the console |
| It works in the USA but not in Mumbai | Is the service or model offered in Mumbai? Does the IAM policy contain a Region name? |
| `Could not connect to the endpoint URL` | A typing error in the Region code, for example `ap-south1` |
| Hyderabad refuses your login | The Region isn't switched on in your account |
| The bill for data transfer grows | Are the data and the servers in different zones or Regions? |
| The switch to the second Region didn't happen | The health check in Route 53, and how long DNS answers are remembered |

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. A Region is an area with several Availability Zones. A zone is an independent group of data centres. An edge location only keeps copies close to users.
2. Regions are separate. Your data stays where you put it, unless you copy it.
3. Several zones protect you when a building fails. A second Region protects you when the whole Region fails.
4. RTO is how long you may be offline. RPO is how much data you may lose. These two numbers decide how much you need to build.
5. S3, Lambda, DynamoDB and Bedrock use several zones by themselves. For servers and disks, you must arrange it.
6. When you choose a Region, look first at the law, then at services and models, and only then at speed and price.
7. With cross-Region inference, a prompt can be processed in a different Region from the one in your code.

**What a real AI Engineer takes away:** before writing any code, ask where the data may be processed, and check that your exact model can be used in that way. This one question on the first day can save you from rebuilding the system later.

---

### References

- [Regions and Availability Zones](https://aws.amazon.com/about-aws/global-infrastructure/regions_az/)
- [AZ IDs](https://docs.aws.amazon.com/global-infrastructure/latest/regions/az-ids.html)
- [Opt-in Region considerations](https://docs.aws.amazon.com/controltower/latest/userguide/opt-in-region-considerations.html)
- [Disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)
- [Amazon Bedrock cross-Region inference](https://docs.aws.amazon.com/bedrock/latest/userguide/cross-region-inference.html)
- [AWS Local Zones locations](https://aws.amazon.com/about-aws/global-infrastructure/localzones/locations/)

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Foundations and access.

**Previous:** [Kubernetes concepts (Docker and CI/CD)](../../11_docker_and_cicd/topic_02_cicd_and_kubernetes/06_kubernetes_concepts.md) · **Next:** [2: IAM: Users, Roles, Policies and Permissions](02_iam_fundamentals.md)
