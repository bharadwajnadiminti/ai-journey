# 1: AWS Global Infrastructure: Regions, Availability Zones and Edge Locations

**[Topic 1: Foundations and access](../README.md#topic-1-foundations-and-access)** · **Sub-topic 1 of 42** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [0: Set up your AWS account](00_set_up_aws.md) · **Next:** [2: IAM: Users, Roles, Policies and Permissions](02_iam_fundamentals.md)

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

S3 has a special feature that's often asked in interviews. The **name** of a bucket must normally be unique in the whole world, but the **data** is in one Region. ([Sub-topic 4](../topic_02_storage_compute_network/04_amazon_s3.md) shows a newer kind of name that belongs only to your account.)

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

### Python and boto3: always say which Region you mean

boto3 sends every request to exactly one Region. A client for Mumbai never looks into Hyderabad. So if your system uses two Regions, you create two clients:

```python
import boto3

session = boto3.Session(profile_name="learn", region_name="ap-south-1")
bedrock = session.client("bedrock-runtime")                                # Mumbai
bedrock_dr = session.client("bedrock-runtime", region_name="ap-south-2")   # Hyderabad
```

The first client says nothing about the Region, so it takes the one from the session. The second one names its own Region, and this wins over the session. (`dr` stands for disaster recovery.)

What happens if you don't name a Region at all? Then boto3 takes it from your profile or from an environment variable. On your laptop, that may be Mumbai, and on a server, it may be something else. The code is the same in both places, but on the server, the model suddenly can't be found. A Bedrock client with the wrong Region is the most common cause of the error "model not found".

### Finding out where a service is offered

boto3 has a list of the Regions for each service. It's a quick first look:

```python
regions = boto3.Session().get_available_regions("bedrock-runtime")
print(sorted(regions))
```

This list comes from a file inside boto3 and not from AWS itself. So it can be a little old, and it only tells you something about the **service**. It says nothing about the single models. For these, you ask Bedrock directly, once in each Region:

```python
for region in ["ap-south-1", "ap-south-2"]:
    bedrock_info = session.client("bedrock", region_name=region)
    models = bedrock_info.list_foundation_models(byProvider="anthropic")["modelSummaries"]
    print(region, [model["modelId"] for model in models])
```

Look at the name of the client: here it's `bedrock` and not `bedrock-runtime`. The first one gives you information about models, and the second one lets them work. [Sub-topic 15](../topic_04_bedrock/15_bedrock_architecture.md) explains the difference. For a system in two Regions, run this before you decide on a model. If your model is missing in the second Region, it's better to know it on the first day.

### FastAPI: the Region comes from outside

Imagine that `ap-south-1` is written in your code in many places. Then Mumbai fails, and the same application should run in Hyderabad. You'd have to change the code, build a new image and test it, in the middle of an emergency. So the code asks its surroundings for the Region:

```python
import os

import boto3

REGION = os.environ.get("AWS_REGION", "ap-south-1")
bedrock = boto3.client("bedrock-runtime", region_name=REGION)
```

`AWS_REGION` is an environment variable. Lambda and ECS set it by themselves to the Region in which your code is running. On your laptop, it's usually missing, and then the second value is used. This way, exactly the same container image runs in Mumbai and in Hyderabad, and each copy talks to the Bedrock next to it.

### LangChain and LangGraph

The classes for Bedrock have the same setting. With `REGION` from the last example, it looks like this:

```python
from langchain_aws import BedrockEmbeddings, ChatBedrockConverse

chat = ChatBedrockConverse(model="in.anthropic.claude-haiku-5-5", region_name=REGION)
embeddings = BedrockEmbeddings(model_id="amazon.titan-embed-text-v2:0", region_name=REGION)
```

If the second Region has to take over, the same graph runs there, only with another value for the Region. For the chat model, you could even use a different model in an emergency. For the embeddings, you can't: **both Regions must use the same embedding model.** Two different models turn the same sentence into different numbers, and these can't be compared. The search in the second Region would return nonsense, without an error message.

### Docker: the images must be in the second Region too

You store your container images in Amazon ECR ([26: Docker and Amazon ECR](../topic_06_containers_on_aws/26_docker_ecr.md)). An ECR repository belongs to one Region. If your images are only in Mumbai and Mumbai isn't reachable, Hyderabad has nothing that it could start.

The solution is called **ECR replication**. You switch it on once in the settings and name the target Region. From then on, ECR copies every new image there by itself. So the containers in Hyderabad can start without asking Mumbai.

### Vector databases: nobody copies the index for you

A search index with your vectors lives in one Region, and it isn't copied automatically. There are three ways to have it in the second Region as well:

1. **Create it twice.** S3 copies the documents to the second Region. There, the same process as in the first one splits them, creates the embeddings and fills an index of its own. You pay for the embeddings twice, but both indexes are always up to date, and neither one depends on the other.
2. **Save and restore.** You regularly save a snapshot of the index and copy it to the second Region. In an emergency, you build a new index from it. This is cheap, but it takes time, and the newest documents are missing. Your RTO and RPO tell you whether that's all right.
3. **Take a vector store that can do it itself.** Some have a function for copying between Regions. Then you have less work, but you're tied to this product.

---

## PART F: Practical Implementation

> **Cost:** this lab is free. You only look at things and create nothing.

### Step 1: What you need

You need your AWS account and the profile `learn` from [0: Set up your AWS account](00_set_up_aws.md), and Python with boto3. Log in before you begin, if your last login was yesterday:

```shell
aws login --profile learn
```

### Step 2: Look around in the console

1. Sign in to the console with your daily user, and open **EC2**. You find it with the search field at the top.
2. Look at the top right corner. That's the Region selector. Choose **Asia Pacific (Mumbai)**, and note the code `ap-south-1` next to the name.
3. On the EC2 dashboard, look for the panel **Service health**. It lists the Availability Zones with their names and their IDs. Write down which ID belongs to `ap-south-1a` in your account.
4. Now choose **Singapore** in the Region selector. The page looks the same, but the zones are different, and everything you may have created in Mumbai has disappeared from the lists. Nothing was moved or deleted. You're only looking at another Region.
5. Open **IAM**. The Region selector now says **Global**, because users and roles exist only once for the whole account.
6. Click on the name of your account at the top right, choose **Account**, and scroll down to **AWS Regions**. Hyderabad is listed there as disabled, because it's one of the Regions that you have to switch on. Leave it off as long as you don't need it.

### Step 3: The same from the command line

**All Regions, and whether you can use them:**

```shell
aws ec2 describe-regions --all-regions --query "Regions[*].[RegionName,OptInStatus]" --output table --profile learn
```

Without `--all-regions`, you'd only see the ones that are switched on. The part after `--query` picks two columns from the long answer, and `--output table` draws a table around them. In the second column, `opt-in-not-required` means "always available", and `not-opted-in` means "switched off in your account".

**The Availability Zones of your Region:**

```shell
aws ec2 describe-availability-zones --query "AvailabilityZones[*].[ZoneName,ZoneId,State]" --output table --profile learn
```

You see the name, the ID and the state of each zone. Compare the IDs with what you wrote down in Step 2. For another Region, you add its code to the same command:

```shell
aws ec2 describe-availability-zones --region ap-southeast-1 --query "AvailabilityZones[*].[ZoneName,ZoneId,State]" --output table --profile learn
```

**Local Zones and Wavelength Zones too:**

```shell
aws ec2 describe-availability-zones --all-availability-zones --query "AvailabilityZones[*].[ZoneName,ZoneType,OptInStatus]" --output table --profile learn
```

With `--all-availability-zones`, the list also contains the special locations in cities and in mobile phone networks. The column with the type shows which is which, and the last column shows whether you've switched them on.

**The settings of your account:**

```shell
aws account list-regions --query "Regions[*].[RegionName,RegionOptStatus]" --output table --profile learn
```

This asks a different service, the one that manages your account. It's the list that you saw in the console under **AWS Regions**. With `aws account enable-region`, you could also switch a Region on, but you don't need that now.

### Step 4: The same with Python

Save this program as `infra_explorer.py`:

```python
"""infra_explorer.py: shows the Regions, and the zones of one of them."""
import boto3
from botocore.exceptions import BotoCoreError, ClientError


def main() -> None:
    session = boto3.Session(profile_name="learn", region_name="ap-south-1")
    ec2 = session.client("ec2")

    regions = ec2.describe_regions(AllRegions=True)["Regions"]
    enabled = [r["RegionName"] for r in regions if r["OptInStatus"] != "not-opted-in"]
    print(f"Total Regions: {len(regions)}, enabled for me: {len(enabled)}")

    for zone in ec2.describe_availability_zones()["AvailabilityZones"]:
        print(f'{zone["ZoneName"]:15} {zone["ZoneId"]:10} {zone["State"]}')


if __name__ == "__main__":
    try:
        main()
    except ClientError as error:       # AWS has answered, and the answer is no
        print("AWS says:", error.response["Error"]["Code"])
    except BotoCoreError as error:     # the request didn't even get there
        print("Problem before the request:", error)
        print("Try this first: aws login --profile learn")
```

The program asks for all Regions, counts how many of them you can use, and prints the zones of Mumbai. At the end, it distinguishes two kinds of errors, and this is useful in every program with boto3:

- **`ClientError`** means that AWS has received the request and refused it, for example because a permission is missing. The code of the error says why.
- **`BotoCoreError`** means that the problem is on your side: no login, an expired login, a profile that doesn't exist, or no internet connection.

The folder for this lab contains only two files:

```text
infra-lab/
├── infra_explorer.py
└── requirements.txt     contains one line: boto3[crt]
```

### Step 5: Which permissions does the program need?

Your daily user may do everything, so you don't notice this question. But a program in a company gets only what it needs, and here that's very little: `ec2:DescribeRegions` and `ec2:DescribeAvailabilityZones` for the two calls to EC2, and `account:ListRegions` for the last command of Step 3. All three only read. Nothing can be broken with them.

You don't need any network settings, because the program only talks to the public addresses of AWS.

### Step 6: What to do about security

- **Allow only the Regions that you use.** In a company, a rule for the whole organisation (an SCP, [3: IAM policy types](03_iam_policy_types.md)) can forbid all others. Then nobody can create something in the wrong country by mistake.
- **Leave Regions switched off if you don't need them.** An attacker who gets into your account likes to start servers where nobody looks.
- **Protect every Region in the same way.** Some security services work for one Region only. AWS CloudTrail records who did what in your account, and you can set it up as one trail for all Regions. Amazon GuardDuty looks for suspicious behaviour, and you have to switch it on in each Region separately.

### Step 7: Errors you'll see and what they mean

| Error message | What it means | What to do |
|---|---|---|
| `Could not connect to the endpoint URL` | The code of the Region has a typing error, for example `ap-south1` instead of `ap-south-1`. boto3 builds an address from it that doesn't exist | Write the code exactly as in the list from Step 3 |
| `OptInRequired` or `AuthFailure`, but only in one Region | This Region isn't switched on in your account | Switch it on if you really need it |
| Something that you created isn't in the console | You're looking at another Region | Choose the right Region at the top right |
| Bedrock says `ValidationException`, or that the model can't be found | The model isn't offered in this Region, or the model ID is wrong | Look up which models this Region has, and copy the ID from there |
| A disk (an EBS volume) can't be connected to a server | The disk and the server are in different Availability Zones | Make a snapshot of the disk, and create a new disk from it in the zone of the server |

### Step 8: How to find the cause

**Ask the client which Region it uses.** `print(client.meta.region_name)` shows it. This takes ten seconds and solves many of these cases, because the Region often comes from a place that you didn't think of.

**Look at the address.** If you add `--debug` to a command of the AWS CLI, it prints everything that it does. Among many lines, you find the complete address to which it sends the request, and the Region is part of it.

**Look at the right CloudTrail.** CloudTrail keeps its list of events for each Region separately. If you look for an action in Mumbai that happened in Singapore, you won't find it. A trail for all Regions collects everything in one place.

### Step 9: What costs money in a real system

This lab costs nothing. In a real system with several zones or Regions, three things appear on the bill that beginners don't expect:

- **Data that crosses a border.** Traffic between two zones costs a little, and traffic between two Regions costs more. If a server in zone a reads from a database in zone b all day, it adds up.
- **The second system.** A copy in another Region costs money every hour, even if it never has to help.
- **The copying itself.** You pay for the transfer of each replicated file, and for storing it a second time.

### Step 10: Clean-up

There's nothing to delete, because you didn't create anything.

### Development versus production

| While you're learning or developing | In production |
|---|---|
| One Region and one zone are enough. If it fails, you wait | At least two zones, always. A second Region only if RTO and RPO demand it |
| Take the Region that has the newest models first, so that you can try them | The law and the customer decide first, then the availability of services and models, then speed and price |

---

## PART G: Interview Preparation

**Question 1: Explain the difference between a Region, an Availability Zone, a data centre and an edge location.**

**Answer:**
A Region is a separate geographic area, for example Mumbai with the code `ap-south-1`. It contains several Availability Zones, usually three or more. An Availability Zone consists of one or more data centres with their own power supply, cooling and network. The zones of a Region are far enough apart that a fire or a power failure in one doesn't reach the others. But they're also connected by fast private cables, so a database can write every entry in two zones at the same time, and an application can run in all of them. A data centre is the actual building. As a customer, I never choose one. Edge locations are something different: a worldwide network of small sites that services like CloudFront and Route 53 use, to keep copies of files and to accept connections close to the user. My servers and databases don't run there.

**Why:**
Every discussion about reliability and speed is built on these four words. If you mix them up here, the rest of the answer can't be right either.

**Real-world example:**
A RAG application runs in Mumbai, with containers in three Availability Zones. Its web page is delivered by CloudFront from edge locations in many Indian cities, so it appears quickly everywhere.

**Possible follow-up question:**
You've deployed your application in three Availability Zones. Are you protected if the whole Region fails?

**Follow-up answer:**
No. All three zones are in the same Region. If something affects the Region as a whole, for example a problem in the services that control it, all three are affected. Against this, only a second Region with a plan for the move helps, and how expensive this plan has to be follows from RTO and RPO.

---

**Question 2: How would you choose the Region for a GenAI application in India?**

**Answer:**
I begin with the conditions that can't be negotiated, because they can exclude Regions completely. The first is the law and the contract with the customer: a regulated customer may demand that data is stored and also processed in India. Then I check whether all the services in my design exist in the Region, and above all, whether the exact model does. For the model, I also look at how it's offered: directly in the Region, or through an inference profile that may send my request to other Regions. Every place on that list must be permitted. Only after that do I compare the distance to the users, the price, and the limits, such as tokens per minute and the number of available graphics cards. And at the end, I ask whether there's a second Region that fits as a reserve. For an Indian bank, I'd look at Mumbai as the main Region and Hyderabad as the reserve. I'd check that the model is processed inside India for both, and I'd forbid all other Regions with a rule on `aws:RequestedRegion`, so that nobody can leave this decision by accident.

**Why:**
The interviewer wants to see that you choose a Region with reasons and in a sensible order, and not because you've always used it.

**Real-world example:**
A team found out that its preferred model was only offered through a global profile, which may process requests on any continent. For the bank, this wasn't allowed. The team took a model that's processed inside the permitted area, and it passed the quality tests too.

**Possible follow-up question:**
What do you do if the model you need doesn't exist in your Region at all?

**Follow-up answer:**
I see three possibilities. I can test whether another model that exists there is good enough, which is often the case. I can use a profile that spreads the requests over a larger area, if the people responsible for data protection agree with the list of Regions. Or, if the rules permit it, I call the model in another Region, keep all stored data at home, and send only the few passages that the question needs. All three are also decisions about data protection. So I write down the options with their consequences and get an approval, instead of deciding it alone.

---

**Question 3: What's the difference between high availability and disaster recovery? What do RTO and RPO mean?**

**Answer:**
High availability is about ordinary failures, such as a broken server or a zone without power. I run several copies in several Availability Zones, and when one fails, the others take over automatically. Users notice little or nothing. Disaster recovery is about rare, large events, such as the loss of a whole Region or a deleted database. For this, I need copies of the data in a second Region and a practised plan. Two numbers say how good the plan has to be. RTO is the longest time that the system may be unavailable. RPO is the largest amount of data that may be lost, measured in time. If both are a day, a nightly backup is enough. If it's minutes, I need a small copy of the system that's always running, which is called warm standby. Between them is pilot light, where only the data is kept ready. And if there may be almost no interruption, both Regions have to serve users all the time, which is the most expensive way.

**Why:**
It shows whether you can turn a wish of the business side ("it must always work") into a design with a price.

**Real-world example:**
A chatbot for insurance claims has an RTO of one hour and an RPO of 15 minutes. That leads to a warm standby in Hyderabad, with replication in S3 for the documents and global tables in DynamoDB for the chat history.

**Possible follow-up question:**
What's the difference between pilot light and warm standby?

**Follow-up answer:**
With pilot light, the data is copied all the time, but the application isn't running in the second Region. Before the first user can be served, I have to start the servers and wait until they're ready. With warm standby, a small, complete copy is already running. It could answer a request right now, and it only has to grow. So warm standby is back faster, and it costs more, because this small copy is on the bill every month.

---

**Question 4: Users in Europe say that your chatbot in Mumbai is slow. What do you do?**

**Answer:**
First, I measure where the time goes, because "slow" can have four different causes: loading the web page, the journey of the request to Mumbai and back, the search in the documents, and the model. For the model, I look at two numbers, the time until the first word and the time until the last one. After that, I know what to do. If the page loads slowly, I deliver its files with CloudFront from a place near the users. If the journey takes most of the time, CloudFront or AWS Global Accelerator can also help in front of the API, because the request then travels over AWS's own network for most of the way. If the model takes most of the time, distance isn't the problem at all. Then streaming helps, because the user sees the first words immediately, and so do a smaller model or a shorter prompt. A second system in Europe is the last step. It doubles the costs and the work, and I'd also have to clarify where the data of European users may be processed.

**Why:**
The question tests whether you measure before you build. It also shows whether you know that an edge location doesn't make a language model think faster.

**Real-world example:**
A team measured that 70 percent of the waiting time was spent on generating the answer. They switched on streaming and sent fewer passages to the model. This helped more than a second Region would have done.

**Possible follow-up question:**
Can CloudFront keep the answers of the model, so that the next user gets them faster?

**Follow-up answer:**
In general, that doesn't help. The answers are different for each user, and questions are sent as POST requests, which CloudFront doesn't cache. If many people ask the same things, the right place for it is the application itself. It can store finished answers and look for an earlier question with a similar meaning, by comparing the embeddings. This is called a semantic cache. It has to respect the permissions, so that nobody gets an answer from documents that they're not allowed to see.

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

**Previous:** [0: Set up your AWS account](00_set_up_aws.md) · **Next:** [2: IAM: Users, Roles, Policies and Permissions](02_iam_fundamentals.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_01_foundations_and_iam/01_global_infrastructure.md)*
