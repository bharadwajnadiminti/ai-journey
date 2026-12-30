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

### boto3 and endpoints

With **private DNS enabled**, you change nothing in code: `boto3.client("bedrock-runtime", region_name="ap-south-1")` resolves to the endpoint's private IPs automatically. Without private DNS, pass `endpoint_url="https://vpce-xxxx.bedrock-runtime.ap-south-1.vpce.amazonaws.com"`.

### Discover your network with boto3

```python
import boto3

ec2 = boto3.Session(profile_name="learn", region_name="ap-south-1").client("ec2")
for vpc in ec2.describe_vpcs()["Vpcs"]:
    print("VPC", vpc["VpcId"], vpc["CidrBlock"], "default" if vpc.get("IsDefault") else "")
for sn in ec2.describe_subnets()["Subnets"]:
    print("  subnet", sn["SubnetId"], sn["CidrBlock"], sn["AvailabilityZone"],
          "public-ip-on-launch" if sn["MapPublicIpOnLaunch"] else "")
for ep in ec2.describe_vpc_endpoints()["VpcEndpoints"]:
    print("  endpoint", ep["ServiceName"], ep["VpcEndpointType"], ep["State"])
```

### FastAPI / LangChain / LangGraph

Application code is network-agnostic; what matters is that the runtime (ECS task, Lambda, EC2) sits in subnets with routes or endpoints to every dependency: the vector DB, Bedrock, Secrets Manager, and any third-party API (which needs NAT). LangGraph agents with web-search tools need **outbound internet** (NAT) or a proxy; plan this explicitly and restrict with egress controls.

### Docker / ECS

Fargate tasks in private subnets pull images from ECR via NAT or via `ecr.api`, `ecr.dkr` and the S3 gateway endpoint, and send logs via `logs` endpoint or NAT.

### Lambda

```python
# Lambda VPC config (boto3)
lam = boto3.client("lambda", region_name="ap-south-1")
lam.update_function_configuration(
    FunctionName="rag-query",
    VpcConfig={"SubnetIds": ["subnet-aaa", "subnet-bbb"], "SecurityGroupIds": ["sg-lambda"]},
)
```

The execution role needs `AWSLambdaVPCAccessExecutionRole` (ENI management permissions).

---

## PART F: Practical Implementation

> **Cost warning:** VPCs, subnets, route tables and gateway endpoints are free. **NAT gateways and interface endpoints are billed hourly** even with no traffic. This lab creates **no NAT gateway** by default. If you add one, delete it the same day.

### 1. Prerequisites

SSO profile `learn`; boto3.

### 2. Console: create a VPC with "VPC and more"

1. VPC console > **Create VPC** > **VPC and more**.
2. Name `rag-lab`, IPv4 CIDR `10.0.0.0/16`.
3. Number of AZs: **2**; public subnets: **2**; private subnets: **2**.
4. NAT gateways: **None** (to stay free). VPC endpoints: **S3 Gateway**.
5. DNS hostnames and resolution: enabled. Then choose **Create VPC**.
6. Open the **Resource map** tab: see subnets, route tables, IGW and endpoint wired together.
7. Inspect each route table: the public one sends `0.0.0.0/0` to the `igw`, and the private one sends the S3 prefix list to the `vpce`.

### 3. CLI (core pieces by hand)

```powershell
$VPC = aws ec2 create-vpc --cidr-block 10.1.0.0/16 --query Vpc.VpcId --output text --profile learn --region ap-south-1
aws ec2 modify-vpc-attribute --vpc-id $VPC --enable-dns-hostnames --profile learn --region ap-south-1

$SUB = aws ec2 create-subnet --vpc-id $VPC --cidr-block 10.1.1.0/24 --availability-zone ap-south-1a `
       --query Subnet.SubnetId --output text --profile learn --region ap-south-1

$IGW = aws ec2 create-internet-gateway --query InternetGateway.InternetGatewayId --output text --profile learn --region ap-south-1
aws ec2 attach-internet-gateway --internet-gateway-id $IGW --vpc-id $VPC --profile learn --region ap-south-1

$RT = aws ec2 create-route-table --vpc-id $VPC --query RouteTable.RouteTableId --output text --profile learn --region ap-south-1
aws ec2 create-route --route-table-id $RT --destination-cidr-block 0.0.0.0/0 --gateway-id $IGW --profile learn --region ap-south-1
aws ec2 associate-route-table --route-table-id $RT --subnet-id $SUB --profile learn --region ap-south-1

aws ec2 create-vpc-endpoint --vpc-id $VPC --service-name com.amazonaws.ap-south-1.s3 `
    --vpc-endpoint-type Gateway --route-table-ids $RT --profile learn --region ap-south-1
```

| Step | Meaning |
|---|---|
| `create-vpc` | The private network |
| `create-subnet` | A range in one AZ |
| `create/attach-internet-gateway` | The door to the internet |
| `create-route` 0.0.0.0/0 to the IGW | Makes the subnet public |
| `associate-route-table` | Applies routes to the subnet |
| `create-vpc-endpoint` Gateway | Free private path to S3 |

### 4. Python/boto3: audit which subnets are public

```python
"""vpc_audit.py - classify subnets as public/private by their route tables."""
import boto3

ec2 = boto3.Session(profile_name="learn", region_name="ap-south-1").client("ec2")
tables = ec2.describe_route_tables()["RouteTables"]

def table_for(subnet_id: str, vpc_id: str) -> dict:
    for t in tables:
        if any(a.get("SubnetId") == subnet_id for a in t.get("Associations", [])):
            return t
    return next(t for t in tables if t["VpcId"] == vpc_id
                and any(a.get("Main") for a in t.get("Associations", [])))

for sn in ec2.describe_subnets()["Subnets"]:
    routes = table_for(sn["SubnetId"], sn["VpcId"])["Routes"]
    default = next((r for r in routes if r.get("DestinationCidrBlock") == "0.0.0.0/0"), None)
    target = (default or {}).get("GatewayId") or (default or {}).get("NatGatewayId") or "none"
    kind = "public" if target.startswith("igw-") else "private (NAT)" if target.startswith("nat-") else "isolated"
    print(f'{sn["SubnetId"]} {sn["CidrBlock"]:15} {sn["AvailabilityZone"]} -> {kind}')
```

### 5. Project structure

```
vpc-lab/
├── vpc_audit.py
└── requirements.txt
```

### 6. IAM permissions

`ec2:CreateVpc`, `ec2:CreateSubnet`, `ec2:CreateInternetGateway`, `ec2:AttachInternetGateway`, `ec2:CreateRouteTable`, `ec2:CreateRoute`, `ec2:AssociateRouteTable`, `ec2:CreateVpcEndpoint`, `ec2:Describe*`, and the matching `Delete*`/`Detach*` actions.

### 7. Network setup notes

- Use at least 2 AZs (3 for production).
- Size subnets generously: EKS pods and Lambda ENIs consume IPs.
- Reserve non-overlapping address ranges (CIDRs) per environment (for example dev `10.10.0.0/16`, prod `10.20.0.0/16`).

### 8. Security best practices

1. Workloads in private subnets; only load balancers in public subnets.
2. Databases and vector stores in isolated subnets.
3. VPC endpoints with restrictive endpoint policies for sensitive services.
4. Flow logs on; GuardDuty on.
5. Security groups referencing each other instead of address ranges (CIDRs).
6. No `0.0.0.0/0` inbound except on public load balancers (ports 80/443).

### 9. Common errors

| Symptom | Cause | Fix |
|---|---|---|
| Lambda in VPC times out calling Bedrock/S3 | No NAT or endpoint | Add interface endpoint (Bedrock) / gateway endpoint (S3) or NAT |
| Instance in "public" subnet can't reach internet | No public IP, or route table missing IGW route | Enable public IP; fix route |
| Private instance can't `pip install` | No NAT gateway | Add NAT (per AZ) or use a package mirror/CodeArtifact |
| Interface endpoint not used | Private DNS off or VPC DNS attributes disabled | Enable both |
| `DependencyViolation` deleting VPC | ENIs, endpoints, gateways still exist | Delete dependents first (Lambda ENIs can take time to release) |
| Peering doesn't work | Overlapping address ranges (CIDRs), missing routes in both VPCs, SGs | Non-overlapping address ranges (CIDRs); routes both ways |

### 10. Debugging techniques

- **VPC Reachability Analyzer:** checks a path between two resources and tells you which component blocks it.
- **Flow logs:** `REJECT` entries reveal SG/NACL blocks.
- From an instance: `nslookup bedrock-runtime.ap-south-1.amazonaws.com` (private IP = endpoint working), `curl -v https://...` for TLS/connectivity.
- Check in this order: route table, NACL, security group, DNS, endpoint policy.

### 11. Cost considerations

NAT gateways (hourly + per GB) and interface endpoints (hourly per AZ + per GB) are the main costs. Use gateway endpoints for S3/DynamoDB; share interface endpoints centrally in larger organisations; avoid cross-AZ NAT routing.

### 12. Cleanup

In the console, open **VPC**, select `rag-lab`, and choose **Delete VPC** (it deletes subnets, route tables, IGW, endpoints with it after you confirm). If deletion fails, delete NAT gateways, endpoints, ENIs and load balancers first. Release unused Elastic IPs.

### Development vs production

| Development | Production |
|---|---|
| Default VPC, public subnets | Custom VPC, 3 AZs, public/private/isolated tiers |
| No NAT, no endpoints | NAT per AZ (if internet needed) + endpoints for AWS services |
| Manual console setup | infrastructure as code (CDK/Terraform), CIDR plan, flow logs, Reachability Analyzer in reviews |

---

## PART G: Interview Preparation

**Question 1: What's the difference between a public and a private subnet?**

**Answer:**
It's defined by the subnet's route table. A public subnet has a route `0.0.0.0/0` to an internet gateway, so resources with public IPs can send and receive internet traffic. A private subnet has no route to the internet gateway; for outbound internet it routes `0.0.0.0/0` to a NAT gateway in a public subnet, which allows outbound connections but not inbound ones. An isolated subnet has no internet route at all. In production, only load balancers and NAT gateways go in public subnets; application servers go in private subnets and databases in isolated ones.

**Why:**
It's the core of VPC design and a frequent opener.

**Real-world example:**
A RAG API: ALB in public subnets, Fargate tasks in private subnets, Aurora pgvector in isolated subnets.

**Possible follow-up question:**
If I put an EC2 instance in a public subnet without a public IP, can it reach the internet?

**Follow-up answer:**
No. Traffic through an internet gateway requires a public IPv4 address (or Elastic IP) on the instance. Without it, the route exists but the instance can't communicate with the internet.

---

**Question 2: Your Lambda function was moved into a VPC to query OpenSearch, and now its Bedrock calls time out. Why and how do you fix it?**

**Answer:**
When a Lambda function is attached to a VPC, its traffic goes through ENIs in the chosen subnets and it no longer has the default internet access it had outside the VPC. Bedrock's public endpoint is unreachable unless there's a path. Fix options: create an interface VPC endpoint for `bedrock-runtime` with private DNS enabled and a security group allowing 443 from the Lambda's security group, which keeps traffic private; or route the private subnets' `0.0.0.0/0` to a NAT gateway. I'd prefer the endpoint for privacy, and also add endpoints for any other AWS services it calls (Secrets Manager, S3 via gateway endpoint, logs if needed).

**Why:**
A very common real-world issue that tests VPC + Lambda knowledge together.

**Real-world example:**
A RAG query Lambda that worked in testing outside the VPC failed in production after VPC attachment for the vector DB.

**Possible follow-up question:**
Why not put the Lambda in a public subnet instead?

**Follow-up answer:**
Lambda ENIs never get public IP addresses, so a public subnet doesn't give the function internet access. You need NAT or endpoints.

---

**Question 3: Explain gateway endpoints vs interface endpoints.**

**Answer:**
Gateway endpoints exist only for S3 and DynamoDB. They work by adding a route to the service's prefix list in your route tables, cost nothing, and are controlled with endpoint policies. Interface endpoints, powered by AWS PrivateLink, create elastic network interfaces with private IPs in your subnets for a specific service such as Bedrock, Secrets Manager, ECR or SQS. With private DNS, the service's normal hostname resolves to those private IPs. They cost per hour per AZ plus per GB, and are protected by security groups and endpoint policies.

**Why:**
Shows you can design private connectivity and control cost.

**Real-world example:**
A training pipeline reading terabytes from S3 through a free gateway endpoint instead of a NAT gateway, saving significant data processing charges, while Bedrock calls use an interface endpoint.

**Possible follow-up question:**
How would you prevent data exfiltration to someone else's S3 bucket from inside your VPC?

**Follow-up answer:**
Attach an endpoint policy to the S3 gateway endpoint allowing access only to buckets in our organisation (using `aws:ResourceOrgID` or explicit bucket ARNs), remove direct internet egress (no NAT, or restrict egress with Network Firewall/proxy), and combine with bucket policies requiring access via our endpoint.

---

**Question 4: How would you troubleshoot "connection timed out" from an ECS task to Aurora?**

**Answer:**
I'd check layer by layer:
1. DNS: is the task resolving the correct cluster endpoint?
2. Route tables: are the task's and database's subnets in the same VPC (local route) or connected via peering/TGW with routes both ways?
3. Security groups: the database SG must allow 5432 inbound **from the task's SG**; the task SG must allow outbound.
4. NACLs: if customised, both directions and ephemeral ports must be allowed.
5. Database status and whether it's in the expected subnets/AZs.
Tools: VPC Reachability Analyzer between the task ENI and the DB, and Flow Logs to see REJECTs. A timeout usually means network blocking (SG/NACL/route); "connection refused" or auth errors mean the network path works.

**Why:**
Structured network troubleshooting is a must-have skill.

**Real-world example:**
A new Fargate service couldn't reach pgvector because the DB security group allowed the old EC2 security group but not the new task security group.

**Possible follow-up question:**
Why reference security groups instead of CIDR ranges?

**Follow-up answer:**
Security group references allow traffic from any resource with that SG regardless of IP, so autoscaled tasks with changing IPs are covered automatically and the rule expresses intent ("app tier can reach DB tier") instead of brittle IP ranges.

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
