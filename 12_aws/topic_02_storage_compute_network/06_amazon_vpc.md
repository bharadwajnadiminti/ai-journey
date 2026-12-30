# 6: Amazon VPC

**[Topic 2: Storage, compute and network](../README.md#topic-2-storage-compute-and-network)** · **Sub-topic 6 of 42** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [5: Amazon EC2](05_amazon_ec2.md) · **Next:** [7: AWS Security Groups](07_security_groups.md)

---

## PART A: Topic Overview

### What a VPC is, explained from scratch

At home, your laptop, phone and printer are in one network. They can talk to each other, and a stranger on the internet can't simply open your printer. Your router stands between your network and the internet.

A **VPC** (Virtual Private Cloud) is the same kind of private network, but inside AWS. You decide which addresses it uses, how it's divided, and which connections to the outside exist. Servers, containers and databases that you put in it can talk to each other. Other AWS customers can't see them.

There's no real cable or router that belongs to you. It's all software. You create a network with a few clicks or a file, and AWS makes it behave like a real one.

### Why an AI Engineer can't avoid it

For your first experiments, you don't need a VPC. A Lambda function calls Bedrock, and it works. The moment you add a database, it changes. Let's look at a very typical story.

You have a Lambda function that calls Bedrock. Now it should also search in a PostgreSQL database with embeddings. The database is in a private network, for good reason, because it contains company documents. So you connect the function to this network. The database query works immediately. But suddenly the call to **Bedrock** no longer works. It doesn't return an error. It waits and waits, and then it's aborted because time is up.

You didn't change a single line of the Bedrock code. The reason is the network: your function is now inside the private network, and this network has no way out to Bedrock.

After this topic, you'll understand this problem and know two solutions. It's one of the most common questions in AWS interviews for AI roles.

### What companies want to achieve with it

**Nobody from outside should reach the database.** The best protection is that there's no way at all from the internet to the database. A password that nobody can try can't be guessed.

**Prompts shouldn't travel over the public internet.** Banks and hospitals often require this. With a private connection, a request to Bedrock stays in the AWS network.

**A hacked program shouldn't be able to send data anywhere.** If your container has no way to the internet, it can't send documents to a stranger's server, even if it contains malicious code.

### What makes it difficult

Networks punish small mistakes in an unpleasant way: you usually don't get a helpful error message, but only a timeout. There are also several places that can block a connection. That's why [Part H](#part-h-production-notes-and-troubleshooting) contains a fixed order for searching.

And there are costs. The VPC itself is free. But two of its parts, the NAT gateway and the interface endpoints, cost money for every hour that they exist. In small projects, they can be more expensive than the LLM.

---

## PART B: Important Concepts, Explained One at a Time

### 1. Addresses, and what `10.0.0.0/16` means

Every device in a network has an IP address, for example `10.0.1.25`. When you create a VPC, you decide which addresses it may use. You write this as `10.0.0.0/16`. This notation is called **CIDR**.

You don't need to calculate in binary. The number after the slash tells you how much of the address is fixed:

- `/16`: the first two numbers are fixed. All addresses begin with `10.0.`, and there are about 65,000 of them.
- `/24`: the first three numbers are fixed. All addresses begin with, for example, `10.0.1.`, and there are 256 of them.
- `/32`: everything is fixed. It's exactly one address.

So **the larger the number, the smaller the network**. And `0.0.0.0/0` means: any address in the world.

Choose addresses that start with `10.`, `172.16.` to `172.31.` or `192.168.`. These are reserved for private networks. If your company has several networks, they must not use the same addresses. Two networks with `10.0.0.0/16` can't be connected later, just as two houses with the same address confuse any navigation system. Ask your network team before you choose.

```text
10.0.0.0/16     10 . 0 | *  . *        65,000 addresses     the whole VPC
10.0.1.0/24     10 . 0 . 1  | *        256 addresses        one subnet in it
10.0.1.25/32    10 . 0 . 1  . 25 |     1 address            one device
                 fixed | free
```

**How to read this diagram**

Each line is a network address followed by a slash and a number. The number says how much of the address is **fixed**, counted from the left. The vertical line `|` shows where the free part begins.

1. **`/16`:** the first two numbers (`10.0`) are fixed, the last two are free. This gives about 65,000 addresses, `10.0.0.0` to `10.0.255.255`.
2. **`/24`:** the first three numbers are fixed, only the last one is free. This gives 256 addresses, `10.0.1.0` to `10.0.1.255`.
3. **`/32`:** everything is fixed. This is exactly one device.

So a **larger** number after the slash means a **smaller** network. This is what confuses everybody at the beginning.

You can also see that the second line lies within the first: `10.0.1.x` begins with `10.0`. That's how a subnet fits into the VPC.

### 2. Subnets: dividing the network

You divide the VPC into smaller parts called **subnets**, for example `10.0.1.0/24` and `10.0.2.0/24`. There are two reasons.

First, **each subnet is in exactly one Availability Zone**. If your application should run in two zones, you need at least two subnets.

Second, different subnets can have different rules. One may be reachable from the internet, and another may not.

A detail for planning: AWS keeps five addresses in each subnet for itself. From 256, you can use 251. Don't make subnets too small. Each container and many Lambda connections need their own address, and when no more are left, new ones can't start.

### 3. Route tables: the way of a packet

When a server wants to send something, the network must decide where to send it. This is written in the **route table** of its subnet. It's a list with two columns: "for this destination, take this way".

| Destination | Way |
|---|---|
| `10.0.0.0/16` | local (stays in the VPC) |
| `0.0.0.0/0` | internet gateway |

Read it like this: "Addresses that start with 10.0 are here in our network. For everything else, use the internet gateway." If several lines fit, the most precise one wins.

The first line is always there. So by default, all subnets of a VPC can reach each other.

### 4. Public and private: only one line is different

You often hear "put the database in a private subnet". You might look for a switch called "private". It doesn't exist. The difference is only in the route table:

**A public subnet** has a route to the **internet gateway**. This is the connection between your VPC and the internet, in both directions. Load balancers belong here.

**A private subnet** has no such route. Nobody from the internet can reach a server there directly. Your application servers and containers belong here.

**An isolated subnet** has no way to the internet at all, not even outwards. Databases belong here.

### 5. NAT gateway: out yes, in no

Your container in a private subnet needs to download a Python package or call an external API. It should be able to reach the outside, but nobody should reach it.

This is what a **NAT gateway** does. It's in the public subnet. Your container sends its request to it, and it forwards it with its own public address. When the answer comes, it knows who asked and passes it on. A stranger who wants to start a connection from outside has no chance.

Two things matter in practice:

**It costs money, all the time.** You pay for each hour and additionally for each gigabyte that passes through. For a learning project, delete it immediately after the exercise.

**It's normally in one zone.** If this zone fails, all others that use it also lose their connection. In production, companies therefore place one in each zone. AWS now also offers a regional variant that covers several zones by itself.

```mermaid
flowchart LR
    subgraph P["private subnet"]
        C["your container"]
    end
    subgraph O["public subnet"]
        N["NAT gateway"]
    end
    C -->|"download a package"| N --> I["internet"]
    I -->|"the answer"| N -->|"passes it on"| C
    X["a stranger"] -.->|"new connection: refused"| N
```

**How to read this diagram**

There are two stories in this picture. First, follow the solid arrows.

1. Your container is in the private subnet. It has no public address. It would like to download a package.
2. It sends the request to the **NAT gateway** in the public subnet.
3. The NAT gateway passes it on to the internet, with its own public address.
4. The answer comes back to the NAT gateway. It remembers who had asked, and passes it on to the container.

Now the **dotted arrow**: a stranger on the internet wants to open a connection by themselves. The NAT gateway hasn't got a matching request, so it refuses. There's no way to the container.

**Remember:** what counts is who **begins** the conversation. From inside to outside is possible, and the answer may come back. From outside to inside isn't.

### 6. VPC endpoints: a private way to AWS services

Here's a fact that surprises many: **Bedrock, S3 and Secrets Manager aren't in your VPC.** They have public addresses. From the point of view of your private subnet, Bedrock is "outside", like any website.

You could go there through the NAT gateway. But there's a better way: a **VPC endpoint**, a private connection directly from your network to a particular AWS service. There are two kinds.

**The gateway endpoint** exists only for S3 and DynamoDB. It's an entry in the route table: "S3 is this way." **It's free.** There's almost no reason not to have it.

**The interface endpoint** exists for most other services: Bedrock, Secrets Manager, SQS, CloudWatch Logs, ECR and many more. AWS places a network connection with a private address in your subnet. Your code still calls the normal Bedrock address, but the name now leads to this private address. You don't need to change your code. It costs money per hour, per zone and per gigabyte.

An endpoint can have its own policy. With it, you can say, for example: "Through this connection, only buckets of our company can be reached." This prevents a hacked program from copying documents to a stranger's bucket.

### 7. Why your Lambda function suddenly can't reach Bedrock

Now you can solve the riddle from [Part A](#part-a-topic-overview).

**Without a VPC**, a Lambda function runs in a network that belongs to AWS. From there, it can reach the internet and all public AWS addresses. That's why Bedrock worked.

**With a VPC**, it gets a connection in your private subnet. From now on, the route table of this subnet applies. It says how to get to the database, but not how to get to Bedrock. The packets have no way, and the function waits until it's aborted.

There are two solutions:

1. An interface endpoint for `bedrock-runtime`. The traffic stays private.
2. A NAT gateway. The function can then reach everything on the internet.

Many people first try a third one: they put the function into the **public** subnet. That doesn't work, because a Lambda function never gets a public address there. This is a popular trick question in interviews.

And the best question at the end: does the function need the VPC at all? If it only uses S3, DynamoDB and Bedrock, leave it out. That's faster, cheaper and simpler.

### 8. DNS: from the name to the address

Your code calls `bedrock-runtime.ap-south-1.amazonaws.com`. The network must first translate this name into an address. For an interface endpoint, it has to return the **private** address.

For this, three settings must be right: "DNS resolution" and "DNS hostnames" must be switched on in the VPC, and "private DNS" must be active on the endpoint. If one is missing, your code gets the public address and ends in a timeout, although the endpoint exists and looks right. Remember this when everything else seems correct.

### 9. Two kinds of protection: security groups and network ACLs

Even if there's a way, a connection can be forbidden. There are two controls:

A **security group** sits directly on a server, a container or a database, and says who may connect. It remembers connections: if a request was allowed in, the answer may go out automatically. You'll work with it every day, and the whole of [7: Security groups](07_security_groups.md) is about it.

A **network ACL** applies to an entire subnet. It can also forbid, for example a certain address range. But it doesn't remember anything, so you must allow the answers separately. By default, it allows everything, and most teams leave it that way.

### 10. Connecting networks with each other

You'll read these names in architecture diagrams, so you should know what they mean:

**VPC peering** connects two VPCs directly. If A is connected with B, and B with C, then A still can't reach C. **Transit Gateway** is a central hub for many networks. **Site-to-Site VPN** connects your office with AWS through an encrypted tunnel over the internet. **Direct Connect** is a private line between them. **PrivateLink** makes a single service from one network available in another, without connecting the networks completely.

As an AI Engineer, you'll rarely set these up. But you'll need to know why an internal chatbot is reachable only through the company's network.

### 11. Flow Logs: seeing what the network does

**VPC Flow Logs** record which connections were attempted: from which address, to which address, on which port, and whether they were accepted or rejected. The content isn't recorded.

If a connection fails and you see `REJECT`, a security group or a network ACL has blocked it. If you see `ACCEPT` and it still doesn't work, the network is probably fine, and you should look at the application. If you see nothing, the packet perhaps never got there.

### 12. The bill

The VPC, subnets, route tables, internet gateway, security groups and gateway endpoints are free. You pay for:

- NAT gateways, per hour and per gigabyte
- Interface endpoints, per hour, per zone and per gigabyte
- Public IPv4 addresses, per hour
- Traffic between zones, per gigabyte

Here's a real pattern of an unpleasant surprise. A process in a private subnet reads 5 TB of training data from S3 each night. Nobody thought about the way. The data passes through the NAT gateway, and each gigabyte is charged. A gateway endpoint for S3 takes two minutes to create and reduces these costs to zero.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: A typical network for an AI application

```mermaid
flowchart TB
    INET["Internet"] <--> IGW["Internet gateway"]
    subgraph VPC["VPC 10.0.0.0/16"]
        subgraph AZA["Zone a"]
            PUBA["Public subnet<br/>load balancer, NAT gateway"]
            PRIA["Private subnet<br/>application containers"]
            DBA["Isolated subnet<br/>database"]
        end
        subgraph AZB["Zone b"]
            PUBB["Public subnet<br/>load balancer, NAT gateway"]
            PRIB["Private subnet<br/>application containers"]
            DBB["Isolated subnet<br/>copy of the database"]
        end
        EP["Endpoints<br/>for S3 and Bedrock"]
    end
    IGW <--> PUBA
    IGW <--> PUBB
    PUBA --> PRIA
    PUBB --> PRIB
    PRIA --> DBA
    PRIB --> DBB
    PRIA --> EP
    PRIB --> EP
```

**How to read this diagram**

Go from top to bottom. With each level, it gets harder to reach.

1. **The internet** comes in through the internet gateway, the only door of the VPC.
2. **Public subnet:** only the load balancer and the NAT gateway are here. Nothing that belongs to your application.
3. **Private subnet:** your containers. The load balancer reaches them, the internet doesn't.
4. **Isolated subnet:** the database. Only the containers reach it, and it has no way to the internet at all, not even outwards.

**The left and right halves are the same.** They're two Availability Zones. If zone a fails, everything is still there in zone b.

**The box "Endpoints"** is the private way to S3 and Bedrock. The containers use it instead of going through the internet.

When you design a network yourself, ask for each part: who has to reach it? Then put it on the lowest level at which this still works.

Official example with AWS's own diagram: [VPC with servers in private subnets and NAT](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-example-private-subnets-nat.html)

### Diagram 2: Lambda in a VPC

```mermaid
flowchart LR
    L["Lambda function<br/>in the private subnet"] -->|"works"| DB["Database<br/>in the same VPC"]
    L -->|"works"| EP["Interface endpoint"]
    EP --> BR["Bedrock"]
    L -.->|"without endpoint and NAT:<br/>timeout"| X["Public address of Bedrock"]
```

**How to read this diagram**

The function is on the left. It's in a private subnet and has three possible destinations.

1. **The upper arrow, database:** it's in the same VPC. This works immediately.
2. **The middle arrow, interface endpoint:** this is an entrance to Bedrock with an address **within** your network. The function reaches it, and from there it goes on to Bedrock over AWS's network.
3. **The dotted arrow, the public address of Bedrock:** it lies outside. Without an endpoint and without a NAT gateway, there's no route. The packets go nowhere.

Both of the lower ways want to go to the same Bedrock. The code is even the same. What decides is only whether the network has a way there.

**How you recognise this mistake:** no error message, only a timeout after a long wait. `AccessDenied` is a problem with permissions. A timeout is nearly always a problem with the network.

Official reference: [Access Amazon Bedrock using an interface VPC endpoint](https://docs.aws.amazon.com/bedrock/latest/userguide/vpc-interface-endpoints.html)

### Diagram 3: Which way for which destination?

```mermaid
flowchart TB
    Q{"Where does your program<br/>need to go?"}
    Q -->|"S3 or DynamoDB"| G["Gateway endpoint<br/>free"]
    Q -->|"Bedrock, Secrets Manager,<br/>ECR, CloudWatch"| I["Interface endpoint<br/>paid per hour"]
    Q -->|"another company's API"| N["NAT gateway<br/>paid per hour and GB"]
    Q -->|"another server in the VPC"| L["nothing needed"]
```

**How to read this diagram**

Make a list of everything your program calls, and answer the question at the top for each entry.

1. **S3 or DynamoDB:** gateway endpoint. It's free, so there's no reason not to use it.
2. **Bedrock, Secrets Manager, ECR, CloudWatch:** interface endpoint. You pay per hour for each one and each zone.
3. **Another company's API**, such as an external LLM provider: this is only possible through the internet, so through a NAT gateway. You pay per hour and per gigabyte.
4. **Another server in the VPC:** nothing is needed. They can already reach each other, if the security groups permit it.

**Example:** a RAG container reads files from S3, asks Bedrock, and writes logs. So you need one gateway endpoint and two interface endpoints, and no NAT gateway at all. The result of the list is your network design.

Official overview: [AWS PrivateLink and VPC endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/what-is-privatelink.html) and [Gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html)

---

## PART D: AI Engineering Use Case

### The business problem

A bank is building an assistant for its employees. The security department has two rules. No question, no document and no answer may travel over the public internet. And the database with the embeddings must not be reachable from the internet in any way.

### The design

```mermaid
flowchart TB
    U["Employees in the bank's network"] -->|"private line"| ALB["Internal load balancer"]
    ALB --> ECS["Containers with FastAPI and LangGraph<br/>private subnets in 3 zones"]
    ECS --> AUR["Aurora PostgreSQL with pgvector<br/>isolated subnets"]
    ECS --> E1["Endpoint: Bedrock"]
    ECS --> E2["Endpoint: Secrets Manager"]
    ECS --> E3["Endpoint: CloudWatch Logs"]
    ECS --> E4["Endpoints: ECR"]
    ECS --> E5["Gateway endpoint: S3"]
```

**How to read this diagram**

Follow the request from top to bottom, and then look at the row at the bottom.

1. The employees come through a **private line** from the bank's network. There's no internet in this picture at all, and that's intentional.
2. They reach the **internal** load balancer, which passes the request on to containers in three zones.
3. The containers search in Aurora. It's in isolated subnets and is only reachable from the containers.
4. **The five endpoints** at the bottom are the only ways out of the network. Each is for one AWS service: Bedrock for the model, Secrets Manager for passwords, CloudWatch for logs, ECR for downloading the container image, and S3 for files.

There's no NAT gateway. So even if somebody managed to run their own program in a container, it couldn't send data to a server on the internet. That's what a bank wants to be able to prove.

### Building it, decision by decision

**First: does the network need internet access at all?** The team lists everything the application calls: Bedrock, S3, Secrets Manager, CloudWatch and ECR for the container images. Everything is AWS. No external API is needed. So they leave out the internet gateway and the NAT gateway. A network without an exit is easier to defend than one with a guarded exit.

**Second: which endpoints?** One for each service on the list. This is where the typical mistake happens. They remember Bedrock and S3, because these appear in the code. They forget the services that the **container platform** needs. The first start fails with an error message about downloading the image. They need two endpoints for ECR, and the one for S3, because ECR stores the parts of the images there. Then the container starts, but there are no logs, because the endpoint for CloudWatch Logs is missing.

**Third: how many zones?** Three for the containers. So the interface endpoints must also be in all three. If they were only in zone a and this zone failed, the containers in b and c would still be running but couldn't reach Bedrock.

**Fourth: who may talk to whom?** The database accepts connections only from the containers. The endpoints accept connections on port 443, also only from the containers. The endpoint for S3 gets a policy that allows only the bank's buckets.

### Following one question

An employee opens the internal website. The request arrives over the bank's private line at the internal load balancer, which has no public address. It goes to a container in zone b. The container gets the database password through the endpoint for Secrets Manager. It sends the question through the Bedrock endpoint and gets an embedding back. It searches in Aurora for matching passages, and sends them with the question to the LLM, again through the endpoint. The answer goes back the same way. No step used the public internet.

### Is it worth the effort?

For this bank, yes. But look at the price: six interface endpoints in three zones make 18 connections that are charged for each hour, whether or not someone asks a question. For a small internal tool without sensitive data, Lambda without a VPC would do the same job for almost nothing. A good engineer builds the secure network when the requirement exists, and not out of habit.

### What can go wrong later

A developer adds a tool that calls a weather API. It works on their laptop. In production, it ends in a timeout. That isn't a bug. The network does exactly what it should. Now a conscious decision is needed: is there a controlled way out for this one address, or does the tool stay out?

---

## PART E: Integration with AI Engineering Technologies

### boto3: your code doesn't notice the private way

Suppose there's an interface endpoint for Bedrock in your network, and **private DNS** is switched on. Then you don't change a single line. `boto3.client("bedrock-runtime", region_name="ap-south-1")` calls the same name as always, but inside your network, this name now leads to the private address of the endpoint. The same container runs on your laptop over the internet, and in AWS over the private way.

Only if private DNS is switched off do you have to tell boto3 the way yourself, with the address of the endpoint:

```python
import boto3

bedrock = boto3.client(
    "bedrock-runtime",
    region_name="ap-south-1",
    endpoint_url="https://vpce-0123456789abcdef0.bedrock-runtime.ap-south-1.vpce.amazonaws.com",
)
```

Avoid this if you can. The address then has to be in the configuration of every application, and it's different in every environment.

### boto3: look at your network

This program lists your networks, their subnets and the endpoints. It only reads, so you can try it right away. You'll see the default VPC that every new account has:

```python
import boto3

ec2 = boto3.Session(profile_name="learn", region_name="ap-south-1").client("ec2")
for vpc in ec2.describe_vpcs()["Vpcs"]:
    print("VPC", vpc["VpcId"], vpc["CidrBlock"], "default" if vpc.get("IsDefault") else "")
for subnet in ec2.describe_subnets()["Subnets"]:
    print("  subnet", subnet["SubnetId"], subnet["CidrBlock"], subnet["AvailabilityZone"],
          "gives public addresses" if subnet["MapPublicIpOnLaunch"] else "")
for endpoint in ec2.describe_vpc_endpoints()["VpcEndpoints"]:
    print("  endpoint", endpoint["ServiceName"], endpoint["VpcEndpointType"], endpoint["State"])
```

"Gives public addresses" means that every server you start in this subnet gets a public address automatically. In the default VPC, that's the case for all subnets, and that's practical for learning. In a network for production, this should appear at most for the subnets of the load balancers.

### FastAPI, LangChain and LangGraph: make a list of what your application talks to

The code of an application doesn't know anything about networks. What matters is that there's a way from the place where it runs to everything that it needs. So before you move an application into a private subnet, write down every address that it calls. For a typical RAG service, this list contains the vector database, Bedrock, Secrets Manager, and perhaps S3 and the logs. For each entry, you then decide how it's reached: inside the network, through an endpoint, or through the internet.

**Agents need special attention here.** A tool for searching the web can't work through an endpoint. It needs a way to the internet, so a NAT gateway or a proxy. At the same time, an agent with free access to the internet is a risk, because a manipulated document could persuade it to send data somewhere. So plan this on purpose: let only this one tool go out, and only to the addresses that it needs.

### Docker and ECS: even the start needs a way out

A container on Fargate in a private subnet can fail before your code has even started. ECS first has to fetch the image from ECR, and later send the logs to CloudWatch. For this, there are two ways:

- Through a **NAT gateway**. Then everything works without further settings.
- Through **endpoints**. Then you need four: `ecr.api` for the login at the registry, `ecr.dkr` for the image, the gateway endpoint for S3, because ECR stores the layers of the images there, and `logs` for CloudWatch.

The endpoint for S3 is the one that's usually forgotten. The error message then says that the image can't be loaded, and nobody thinks of S3.

### Lambda: connect a function with your network

If a function has to reach a database in a private subnet, you tell it which subnets and which security group it should use:

```python
import boto3

lambda_client = boto3.client("lambda", region_name="ap-south-1")
lambda_client.update_function_configuration(
    FunctionName="rag-query",
    VpcConfig={
        "SubnetIds": ["subnet-0aaaaaaaaaaaaaaaa", "subnet-0bbbbbbbbbbbbbbbb"],
        "SecurityGroupIds": ["sg-0cccccccccccccccc"],
    },
)
```

Take two subnets in different zones, so that the function still works when one zone fails. Lambda then creates network connections in your subnets. For this, the role of the function needs an additional permission, which is in the ready-made policy `AWSLambdaVPCAccessExecutionRole`. Remember the riddle from [Part B](#7-why-your-lambda-function-suddenly-cant-reach-bedrock): from this moment on, the function can only reach what your subnets can reach.

---

## PART F: Practical Implementation

> **Cost warning:** a VPC, subnets, route tables, an internet gateway and gateway endpoints are free. **NAT gateways and interface endpoints cost money for every hour, even if nobody uses them.** This lab creates neither of the two. If you add one to try it out, delete it on the same day.

You'll build a network with public and private subnets by clicking, then build a small one by hand to see what the console did for you, and at the end check with a program which of your subnets are public.

### Step 1: What you need

You need the profile `learn` from [0: Set up your AWS account](../topic_01_foundations_and_iam/00_set_up_aws.md), and Python with boto3.

### Step 2: Build a network in the console

1. Open **VPC**, choose **Create VPC**, and then **VPC and more**. With "VPC only", you'd get an empty network, and you'd have to create everything else one by one.
2. Name it `rag-lab`, and leave `10.0.0.0/16` as the address range.
3. Choose **2 Availability Zones**, **2 public subnets** and **2 private subnets**. So each zone gets one of each kind.
4. For **NAT gateways**, choose **None**, so that this lab stays free. For **VPC endpoints**, choose **S3 Gateway**.
5. Leave the two settings for DNS switched on. You know from Part B, section 8 that private endpoints don't work without them.
6. On the right, you see a preview of the whole network. Look at it for a minute before you choose **Create VPC**, and compare it with [Diagram 1](#diagram-1-a-typical-network-for-an-ai-application).
7. When it's finished, open the tab **Resource map** of the new VPC. Click on one of the public subnets. A line shows which route table belongs to it, and that this table leads to the internet gateway.
8. Now open the route tables one by one. The public one contains the line `0.0.0.0/0` with a destination that begins with `igw-`. In the private ones, this line is missing. Instead, there's a line whose destination begins with `vpce-`. That's the endpoint for S3.

This is the most important moment of the lab. There's no switch anywhere that says "private". The difference really is just this one line.

### Step 3: The same by hand

With **VPC and more**, the console did about 15 steps for you. Do the most important ones yourself once, with a second, small network. Each command answers with an ID, and you need it in the next ones.

**1. The network.** Write the answer, for example `vpc-0123456789abcdef0`, instead of `YOUR_VPC_ID` in the following commands:

```shell
aws ec2 create-vpc --cidr-block 10.1.0.0/16 --tag-specifications "ResourceType=vpc,Tags=[{Key=Name,Value=rag-lab-by-hand}]" --query Vpc.VpcId --output text --profile learn
aws ec2 modify-vpc-attribute --vpc-id YOUR_VPC_ID --enable-dns-hostnames --profile learn
```

The second command switches on the names for the addresses. In a network that you create with a command, this is off at first.

**2. A subnet in one zone.** The answer is `YOUR_SUBNET_ID`:

```shell
aws ec2 create-subnet --vpc-id YOUR_VPC_ID --cidr-block 10.1.1.0/24 --availability-zone ap-south-1a --query Subnet.SubnetId --output text --profile learn
```

**3. The door to the internet.** First you create it, and the answer is `YOUR_GATEWAY_ID`. Then you attach it to your network. Without the second command, it stands around without any use:

```shell
aws ec2 create-internet-gateway --query InternetGateway.InternetGatewayId --output text --profile learn
aws ec2 attach-internet-gateway --internet-gateway-id YOUR_GATEWAY_ID --vpc-id YOUR_VPC_ID --profile learn
```

**4. The route table.** The first command creates it, and the answer is `YOUR_ROUTE_TABLE_ID`. The second one adds the famous line: everything that isn't in our network goes to the internet gateway. The third one says for which subnet this table applies:

```shell
aws ec2 create-route-table --vpc-id YOUR_VPC_ID --query RouteTable.RouteTableId --output text --profile learn
aws ec2 create-route --route-table-id YOUR_ROUTE_TABLE_ID --destination-cidr-block 0.0.0.0/0 --gateway-id YOUR_GATEWAY_ID --profile learn
aws ec2 associate-route-table --route-table-id YOUR_ROUTE_TABLE_ID --subnet-id YOUR_SUBNET_ID --profile learn
```

After the second command, nothing has changed yet for your subnet. Only the third one turns it into a public subnet.

**5. The private way to S3.** This gateway endpoint adds one more line to the route table:

```shell
aws ec2 create-vpc-endpoint --vpc-id YOUR_VPC_ID --service-name com.amazonaws.ap-south-1.s3 --vpc-endpoint-type Gateway --route-table-ids YOUR_ROUTE_TABLE_ID --profile learn
```

In real projects, nobody types these commands. The network is described as code, and a tool creates it ([sub-topic 41](../topic_09_production_architecture/41_iac_ha_dr.md)). But once you've done it by hand, you understand what's written in such a file.

### Step 4: Which of my subnets are really public?

A subnet with the name `private-1` isn't necessarily private. Only its route table counts. This program looks at it. Save it as `vpc_audit.py`:

```python
"""vpc_audit.py: finds out from the route tables whether a subnet is public"""
import boto3

ec2 = boto3.Session(profile_name="learn", region_name="ap-south-1").client("ec2")
tables = ec2.describe_route_tables()["RouteTables"]


def table_for(subnet_id: str, vpc_id: str) -> dict:
    for table in tables:
        if any(a.get("SubnetId") == subnet_id for a in table["Associations"]):
            return table
    # without a table of its own, a subnet uses the main table of the network
    return next(table for table in tables
                if table["VpcId"] == vpc_id and any(a.get("Main") for a in table["Associations"]))


def kind_of(table: dict) -> str:
    for route in table["Routes"]:
        if route.get("DestinationCidrBlock") == "0.0.0.0/0":
            if route.get("GatewayId", "").startswith("igw-"):
                return "public"
            if "NatGatewayId" in route:
                return "private, with a way out through NAT"
            return "has another way out"
    return "isolated, no way to the internet"


for subnet in ec2.describe_subnets()["Subnets"]:
    table = table_for(subnet["SubnetId"], subnet["VpcId"])
    print(f'{subnet["SubnetId"]} {subnet["CidrBlock"]:15} {subnet["AvailabilityZone"]}  {kind_of(table)}')
```

The program needs two steps for each subnet. First, it looks for the right table. A subnet can have one of its own, and if it doesn't, the **main table** of the network applies. This is a trap in real life too: somebody adds the line for the internet to the main table, and suddenly, all subnets without a table of their own are public. In the second step, the program looks for the line `0.0.0.0/0` and at where it leads.

You should see `isolated` for the private subnets of `rag-lab`, because you didn't create a NAT gateway, and `public` for the others.

The folder of this lab:

```text
vpc-lab/
├── vpc_audit.py
└── requirements.txt     contains one line: boto3[crt]
```

### Step 5: Which permissions does this lab need?

To look at networks, `ec2:Describe*` is enough. To build one, you need the action for each step: `ec2:CreateVpc`, `ec2:CreateSubnet`, `ec2:CreateInternetGateway`, `ec2:AttachInternetGateway`, `ec2:CreateRouteTable`, `ec2:CreateRoute`, `ec2:AssociateRouteTable` and `ec2:CreateVpcEndpoint`. To clean up, you need the matching ones that begin with `Delete` and `Detach`. In companies, only a small team has these permissions, because a wrong route can cut off a whole application.

### Step 6: Three things to plan before you build a real network

- **How many zones?** At least two, and three for production. Many services, for example load balancers and Aurora, demand at least two.
- **How large are the subnets?** Choose them larger than you think you need. Every container on Fargate, every pod on EKS and many Lambda connections take an address of their own. When they run out, nothing new can start, and you can't simply make a subnet larger later.
- **Which addresses?** Give every environment its own range, for example `10.10.0.0/16` for development and `10.20.0.0/16` for production. Networks with the same addresses can never be connected with each other later.

### Step 7: The security rules that matter most

1. **Put your applications into private subnets.** In the public ones, there are only load balancers and NAT gateways.
2. **Put databases and vector stores into isolated subnets,** without any way to the internet.
3. **Give endpoints a policy** that only permits what you need, for example only the buckets of your own organisation.
4. **Switch on Flow Logs** for important networks, and **GuardDuty** for the account. It looks for suspicious patterns in them.
5. **Let security groups refer to each other** instead of to lists of addresses ([sub-topic 7](07_security_groups.md)).
6. **Permit `0.0.0.0/0` for incoming connections only at the public load balancer,** and there only on the ports 80 and 443.

### Step 8: What you'll notice, and what's behind it

| What you notice | What's behind it | What to do |
|---|---|---|
| A Lambda function in the VPC waits for Bedrock or S3 until it's aborted | Its subnet has no way to this service | An interface endpoint for Bedrock and a gateway endpoint for S3, or a NAT gateway |
| A server in a "public" subnet can't reach the internet | It has no public address, or the route to the internet gateway is missing | Give it a public address, and look at the route table |
| On a private server, `pip install` doesn't work | There's no NAT gateway | Create one in each zone, or fetch the packages from a mirror in AWS, for example CodeArtifact |
| You've created an interface endpoint, but the traffic doesn't use it | Private DNS is off, or one of the two DNS settings of the network | Switch on all three |
| The VPC can't be deleted, `DependencyViolation` | Something is still in it: network connections, endpoints or gateways | Delete these first. The connections of a Lambda function disappear only some minutes after you've deleted it |
| Two connected networks can't reach each other | They use the same addresses, the route is missing on one of the two sides, or a security group blocks it | Different address ranges, and routes in **both** networks |

### Step 9: How to find the cause

**Let AWS search.** The **VPC Reachability Analyzer** checks the way between two things, for example from your container to the database. It doesn't send a real packet, but calculates the way from all settings. If something blocks it, it names exactly the component. Each check costs a small amount, and it saves you an hour of clicking.

**Look into the Flow Logs.** The word `REJECT` means that a security group or a network ACL has refused the connection.

**Ask for the name.** If you can open a terminal on a server or container in the network, try `nslookup bedrock-runtime.ap-south-1.amazonaws.com`. If the answer is a private address, such as `10.0.1.77`, the endpoint is being used. If it's a public one, private DNS isn't working. With `curl -v` and the address, you then see how far the connection gets.

**Keep to an order.** First the route table, then the network ACL, then the security group, then DNS, and at the end the policy of the endpoint. If you jump back and forth, you change three things at once, and in the end, you don't know which one helped.

### Step 10: What costs money

Two things make up most of the bill: NAT gateways, per hour and per gigabyte, and interface endpoints, per hour, per zone and per gigabyte. You keep this small like this:

- Create the free gateway endpoints for S3 and DynamoDB in every network.
- In a large organisation, many networks can share the same interface endpoints in one central network.
- Send the traffic of each zone through the NAT gateway in the same zone. Otherwise, you also pay for the way between the zones.

### Step 11: Clean-up

Open **VPC** in the console, select `rag-lab`, and choose **Actions**, then **Delete VPC**. The console shows a list of everything that's deleted with it: the subnets, the route tables, the internet gateway and the endpoint. Confirm it, and do the same with `rag-lab-by-hand`.

If it doesn't work, there's still something in the network. Look for NAT gateways, interface endpoints, load balancers and servers, and delete them first. Then look under **Elastic IPs** for addresses that are no longer used, because they cost money too.

### Development versus production

| While you're learning or developing | In production |
|---|---|
| The default VPC, where everything is public | A network of your own over three zones, with public, private and isolated subnets |
| No NAT gateway and no interface endpoints | Endpoints for the services of AWS, and one NAT gateway per zone if something really needs the internet |
| You click it together in the console | The network is described as code, the address ranges are written down in a plan, Flow Logs are on |

---

## PART G: Interview Preparation

**Question 1: What's the difference between a public and a private subnet?**

**Answer:**
Only the route table. In a public subnet, there's a line that sends everything outside the network, `0.0.0.0/0`, to an internet gateway. So a server with a public address there can reach the internet and can be reached from it. In a private subnet, this line is missing. If something in it needs to go out, the line leads to a NAT gateway instead. It lets connections out, but nobody in. And if there's no such line at all, we call the subnet isolated. In production, I only put load balancers and NAT gateways into the public subnets, applications into the private ones, and databases into the isolated ones.

**Why:**
This is where most conversations about networks begin. The interviewer wants to hear the word "route table" and not "there's a setting for it".

**Real-world example:**
In a RAG application, the load balancer is in the public subnets, the containers on Fargate are in the private ones, and the Aurora database with the vectors is in the isolated ones.

**Possible follow-up question:**
You start an EC2 instance in a public subnet, but without a public IP address. Can it reach the internet?

**Follow-up answer:**
No. The route to the internet gateway exists, but the gateway only passes on traffic from machines that have a public address. Without one, no answer could find its way back. The instance needs a public address or an Elastic IP, or it has to go through a NAT gateway.

---

**Question 2: You connected a Lambda function to a VPC so that it can query OpenSearch. Now its calls to Bedrock end in a timeout. Why, and what do you do?**

**Answer:**
Without a VPC, the function uses a network of AWS that can reach all public addresses. As soon as I connect it to my VPC, its traffic goes through my subnets, and only their route table counts. This knows the way to OpenSearch, but no way to Bedrock, because Bedrock isn't in my network. So the packets go nowhere, and the function waits until it's aborted. There are two solutions. I can create an interface endpoint for `bedrock-runtime`, with private DNS switched on, and with a security group that lets the function in on port 443. Or I can send the traffic of the private subnets through a NAT gateway. I prefer the endpoint, because the data then don't leave the network of AWS. I also check which other services the function uses, for example Secrets Manager or S3, because they have the same problem.

**Why:**
Nearly every team with a RAG system on Lambda runs into this problem once. It shows whether you really understand how routes work.

**Real-world example:**
A function worked well in all tests. For production, it was connected to the VPC, because the vector database was there. From this moment on, every question ended after 30 seconds without an answer. An endpoint for Bedrock solved it, without any change to the code.

**Possible follow-up question:**
Why don't you simply put the function into a public subnet?

**Follow-up answer:**
Because the connections that Lambda creates in a subnet never get a public address. The route to the internet gateway would be there, but it's of no use without a public address. So it needs an endpoint or a NAT gateway in any case.

---

**Question 3: Explain the difference between gateway endpoints and interface endpoints.**

**Answer:**
Both are private ways to services of AWS. Gateway endpoints exist only for S3 and DynamoDB. They're an entry in the route table and cost nothing. Interface endpoints exist for nearly all other services, for example Bedrock, Secrets Manager, ECR and SQS. Here, AWS places a network connection with a private address into my subnets. The technology behind it is called PrivateLink. With private DNS, the normal name of the service then leads to this private address, and I don't have to change my code. They cost money per hour and zone, and for every gigabyte. I protect an interface endpoint with a security group, and I can give both kinds a policy that limits what may be reached through them.

**Why:**
With this answer, you show that you can build a private connection and also know what it costs.

**Real-world example:**
A training job reads several terabytes from S3 every night. With the free gateway endpoint, this traffic no longer goes through the NAT gateway, and the largest item on the network bill disappears. The calls to Bedrock from the same network go through an interface endpoint.

**Possible follow-up question:**
How do you prevent a program in your network from copying data into the S3 bucket of a stranger?

**Follow-up answer:**
I give the endpoint for S3 a policy that only permits buckets of our own organisation, for example with the condition `aws:ResourceOrgID`. Then I close the way around it: no NAT gateway, or a firewall that only lets known addresses through. In addition, the policies of our own buckets can demand that requests come through our endpoint. Then stolen credentials don't help anybody outside our network either.

---

**Question 4: A container on ECS gets "connection timed out" when it wants to reach the Aurora database. How do you search for the reason?**

**Answer:**
The word "timed out" already tells me something: there's no answer at all. So something on the way swallows the packets. If the message were "connection refused", or if the password were wrong, the way itself would be fine. I then check from the outside to the inside:

1. **The name:** does the container use the right address of the database, and does it lead to a private address?
2. **The way:** are both in the same network? If not, are there routes in both directions?
3. **The security group of the database:** does it allow port 5432, and from the security group of **this** container? This is the reason in most cases.
4. **The network ACLs:** has somebody changed them? Then the answers have to be allowed separately, on the high ports.
5. **The database itself:** is it running, and is it in the subnets that I expect?

To save time, I let the VPC Reachability Analyzer check the way between the two, and I look for `REJECT` in the Flow Logs.

**Why:**
The interviewer wants to see an order. Whoever changes three settings at once and then tries again will find the reason only by accident.

**Real-world example:**
A team moved its service from EC2 to Fargate. The new containers couldn't reach the database, because its security group only allowed the group of the old servers. One new rule solved it.

**Possible follow-up question:**
Why does the rule name a security group and not the addresses of the containers?

**Follow-up answer:**
The containers get new addresses all the time, whenever one is replaced or added. If I permit their security group, the rule applies to every container that belongs to it, now and in the future. It also says what's meant: "the application may talk to the database". A list of addresses would be outdated tomorrow, and nobody would know why an entry is in it.

---

## PART H: Production Notes and Troubleshooting

### What to do in real projects

**Use the same basic structure each time:** public subnets for load balancers, private ones for applications, isolated ones for databases, spread over two or three zones.

**Write down which network uses which addresses.** Do it before you create the second VPC.

**Always create the gateway endpoint for S3.** It costs nothing.

**Describe the network as code.** Nobody can reliably rebuild 40 clicks, and a review in a pull request finds the wrong route.

**Never build in the default VPC in production.** AWS creates one in each Region, and all its subnets are public. It's meant for trying things out.

### The fixed order for "connection timed out"

Don't guess. Follow the packet from the start to the destination:

1. **Is the name right?** Which address does it lead to, a private or a public one? For an endpoint, it must be private.
2. **Is there a way?** Look at the route table of the subnet from which you're calling.
3. **May it leave?** Look at the outbound rules of the caller's security group.
4. **May it enter?** Look at the inbound rules of the destination's security group. This is the most common cause.
5. **Is there a network ACL** that someone changed?
6. **Is the program listening at all**, and on the right port?

The **VPC Reachability Analyzer** does a large part of this for you. You enter the start and destination, and it tells you which part blocks the connection.

Also remember the difference between errors. A **timeout** almost always means a network problem: nobody answered. **Connection refused** means that the packet arrived, but no program is listening on this port. **AccessDenied** means that the network is perfectly fine, and that you should look at IAM.

### Situations you'll meet

| What you notice | The most likely reason |
|---|---|
| Lambda reaches the database but not Bedrock | No endpoint and no NAT gateway |
| Works in one zone, not in another | The endpoint or NAT gateway is missing in that zone |
| A container can't download its image | Endpoints for ECR (two) or the one for S3 are missing |
| The endpoint exists, but there's still a timeout | Private DNS is off, or port 443 is closed on the endpoint |
| New containers don't start, "no free IP addresses" | The subnet is too small |
| The NAT gateway is the largest item on the bill | Traffic to S3 or ECR passes through it. Create endpoints |
| Two VPCs can't be connected | Their address ranges overlap |

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. A VPC is your private network in AWS. You divide it into subnets, and each is in exactly one zone.
2. Whether a subnet is public or private depends only on whether its route table leads to the internet gateway.
3. A NAT gateway lets private servers go out to the internet, without anyone being able to come in. It costs money every hour.
4. Bedrock and S3 aren't inside your VPC. Endpoints create a private way to them. For S3 and DynamoDB, it's free.
5. A Lambda function in a VPC loses its normal way to the internet and therefore to Bedrock.
6. A timeout points to the network. `AccessDenied` points to IAM.
7. If your program doesn't need anything from a private network, leave the VPC out.

**What a real AI Engineer takes away:** make a list of everything your program calls, including the services that start it and write its logs. For each entry, you need a way. This list prevents most network problems before they appear.

---

### References

- [What is Amazon VPC?](https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html)
- [Example: VPC with servers in private subnets and NAT](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-example-private-subnets-nat.html)
- [Subnet CIDR blocks](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html)
- [NAT gateways](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html)
- [AWS PrivateLink](https://docs.aws.amazon.com/vpc/latest/privatelink/what-is-privatelink.html)
- [Gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html)
- [Bedrock interface endpoints](https://docs.aws.amazon.com/bedrock/latest/userguide/vpc-interface-endpoints.html)
- [Giving Lambda functions access to resources in a VPC](https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc.html)
- [VPC Reachability Analyzer](https://docs.aws.amazon.com/vpc/latest/reachability/what-is-reachability-analyzer.html)

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Storage, compute and network.

**Previous:** [5: Amazon EC2](05_amazon_ec2.md) · **Next:** [7: AWS Security Groups](07_security_groups.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_02_storage_compute_network/06_amazon_vpc.md)*
