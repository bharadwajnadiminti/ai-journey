# 7: AWS Security Groups

**[Topic 2: Storage, compute and network](../README.md#topic-2-storage-compute-and-network)** · **Sub-topic 7 of 43** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [6: Amazon VPC](06_amazon_vpc.md) · **Next:** [8: AWS Secrets Manager](08_secrets_manager.md)

---

## PART A: Topic Overview

### What a security group is, explained from scratch

A program that waits for connections listens on a **port**. That's simply a number. Your FastAPI application listens on 8000, PostgreSQL on 5432, a secure website on 443. If you know the address of a server and the port, you can try to connect.

"Anyone can try" is a problem. Your database should talk to your application and to nobody else. You need something that stands in front of the database and rejects all other connections before they reach the program. Such a thing is called a **firewall**.

In AWS, this firewall is called a **security group**. It's a short list of rules. Each says: "This source may connect on this port." Everything that isn't on the list is rejected.

You attach a security group to a server, a container, a database, a load balancer or a VPC endpoint. All of these have a network connection, and the security group sits exactly there.

### Why you'll need it every week

Remember the network from [6: Amazon VPC](06_amazon_vpc.md). A subnet decides whether there's **a way**. A security group decides **who may use this way**. Even in a private subnet, all servers in the VPC can reach each other as far as the routes are concerned. Without security groups, a small test server could open a connection to the production database.

In an AI system, there are many such connections. The load balancer talks to the API. The API talks to the vector database, the cache, a model server and the Bedrock endpoint. Each of them needs one rule. If one is missing, your application hangs until a timeout. If one is too wide, someone else can get in.

Both happen all the time. "My container can't reach the database" is a classic question in every team chat, and the answer is nearly always a missing rule.

### What happens when it's too open

You want to try something quickly and start a Jupyter notebook on a GPU server. The connection doesn't work, so you allow access from everywhere. In AWS, "everywhere" is written `0.0.0.0/0`. Now it works.

But "everywhere" really means everywhere. Automated programs constantly search the entire internet for open ports. A notebook without a password lets a stranger run any code on your server, with the permissions of its IAM role. Vector databases, model servers and caches are found in the same way. Some of them have no password at all in their default settings, because their developers assumed that they'd never be reachable from outside.

One wrong line in a security group can therefore make the difference between a private system and a data leak.

### What it can't do

A security group sees addresses and ports. It doesn't look into the content. It can't recognise a malicious prompt or distinguish a normal user from an attacker if both come over port 443. For that, there are other tools: a login ([40: Login, permissions and CI/CD](../topic_09_production_architecture/40_auth_cicd_aws.md)), AWS WAF ([sub-topic 34](../topic_08_monitoring_and_security/34_security_hardening.md)) and Guardrails ([sub-topic 20](../topic_04_bedrock/20_bedrock_guardrails.md)).

And it can only allow, not forbid. You can't write "everyone except this address". For this, you need a network ACL or WAF.

Security groups are free. There's no reason to save on them.

---

## PART B: Important Concepts, Explained One at a Time

### 1. The three parts of a rule

Every rule answers three questions:

- **Which protocol?** Almost always TCP.
- **Which port?** For example 5432.
- **From where?** For example from a certain address or from another security group.

Read aloud, a rule sounds like this: "Allow TCP connections on port 5432 from the security group of the API."

There are two separate lists. **Inbound** rules say who may connect to this resource. **Outbound** rules say where this resource may connect to itself.

A new security group has no inbound rules, so nobody can come in. Its outbound list allows everything. For beginners, this is a good starting position: you open only what you need.

### 2. Giving access to a group instead of an address

Now comes the idea that makes security groups really useful.

Your API runs in containers. Today there are three, with the addresses `10.0.1.12`, `10.0.1.47` and `10.0.2.9`. In an hour, there are eight because many users came, and all of them have new addresses. If you wrote addresses into the rules of the database, you'd have to change them all day.

Instead, you write: "Allow port 5432 from **sg-api**." `sg-api` is the security group that all API containers have. Every new container gets it automatically, and so it may connect immediately. When a container disappears, its access disappears with it.

So don't think in addresses, think in **roles**: "the API may talk to the database". This is a sentence that you can also explain to a colleague.

### 3. A chain from the internet to the database

If you use this idea for the whole system, you get a chain:

- The load balancer accepts port 443 from the internet.
- The API accepts port 8000 only from the load balancer.
- The database accepts port 5432 only from the API.

What does an attacker see from the internet? Only the load balancer. They can't even try to connect to the API directly, and certainly not to the database. They'd first have to take over each link in the chain.

This is a very common interview task: "Draw the security groups for a web application with a database." The chain is the answer.

### 4. It remembers connections

Suppose the API asks the database something. The question goes in on port 5432, and there's a rule for this. The answer goes back to the API. Do you need another rule for it?

No. The security group **remembers** that this connection was allowed, and lets the answers through automatically. This is called **stateful**.

It also explains something that puzzles many people: the security group of the API doesn't need an inbound rule for answers from the database or from Bedrock. The API started the connection. An inbound rule is needed only by those who are **called**.

### 5. The difference to a network ACL

A network ACL belongs to a subnet and forgets everything immediately. This is called **stateless**. Even if the question was allowed, you need a separate rule for the answer.

And the answer goes to an unexpected port. When a program opens a connection, its computer chooses a random high port number for itself, for example 49152. The answer comes back there. That's why you must allow a large range, 1024 to 65535, in a network ACL. If you forget this, the question arrives, and the answer is lost.

| | Security group | Network ACL |
|---|---|---|
| Protects | a single resource | an entire subnet |
| Remembers connections | yes | no |
| Can forbid something | no, only allow | yes |
| Order of the rules | doesn't matter, all are read | from the smallest number, the first match counts |
| How often you'll use it | always | rarely, for example to block an address range |

A packet from outside must pass both.

### 6. Several groups on one resource

A resource can have several security groups, normally up to five. Their rules are **added together**. If one of them allows something, it's allowed.

It follows that you can't make a second group stricter to take something away from the first. When you want to forbid something, you must delete the rule that allows it. If something is open and you don't know why, look at **all** the groups on this resource.

### 7. Outbound rules: where may your program go?

Most tutorials ignore outbound rules, because everything is allowed by default. For AI systems, they deserve a second look.

Think of an agent that runs tools. Through a manipulated document, someone gets it to send a request to a stranger's server, with customer data in it. Or a Python package you installed contains malicious code that wants to send your environment variables home.

If your container may connect only to the database, the cache and the Bedrock endpoint, these attempts simply fail. The attacker is inside but can't get anything out.

For learning, leave the outbound rules open. For a system with sensitive data, limit them.

### 8. The most important special cases

**Lambda in a VPC.** Nobody connects to a Lambda function over the network. It's called through the AWS API. So its security group needs no inbound rules. But the group is important as a **source**: the database allows `sg-lambda`.

**Interface endpoints.** The endpoint for Bedrock is also a destination in your network and has a security group. It must allow port 443 from your application. This is often forgotten: the endpoint exists, everything looks right, and every call ends in a timeout.

**Load balancer.** It regularly checks whether your containers are healthy. This check also needs to get through. If the health check uses another port than the application, this port must be allowed too.

**ECS containers.** Each has its own network connection, and therefore its own security group.

**Services without a VPC.** For S3, DynamoDB or Bedrock itself, there's no security group. Access to them is controlled by IAM.

```mermaid
flowchart LR
    L["Lambda<br/>sg-lambda<br/>needs no inbound rule"] -->|"5432"| D["database<br/>allows sg-lambda"]
    L -->|"443"| E["endpoint for Bedrock<br/>must allow 443 from sg-lambda<br/>often forgotten"]
```

**How to read this diagram**

The Lambda function is on the left, and it makes two connections. Look at each one: which side needs a rule?

1. **The function itself needs no inbound rule.** Nobody opens a connection **to** a function. It's started by the Lambda service, not through the network.
2. **Upper arrow, database on port 5432:** the rule belongs to the database. Its group must allow `sg-lambda` on 5432.
3. **Lower arrow, Bedrock endpoint on port 443:** the endpoint has a security group too! It must allow `sg-lambda` on 443.

The third point is the one that's often forgotten, because an endpoint doesn't look like a server. The result is a timeout when calling Bedrock, although the role and the endpoint are right.

**Remember:** always look for the rule at the **destination** of the arrow.

### 9. The "default" group

Every VPC has a group with the name `default`. It allows all connections between its members. If you don't choose any group when creating a server, it gets this one.

This is how, over time, many unrelated things end up in the same group and can all reach each other. Create your own group for each part, and don't use `default` for anything.

### 10. When does a change take effect?

Immediately. You don't need to restart anything.

There's one small exception. If a connection already exists and you delete the rule that allowed it, the connection may continue for a while. If you test whether something is really blocked, open a **new** connection.

### 11. How many rules are possible?

By default, 60 inbound and 60 outbound rules per group. If you ever get near that number, you're probably maintaining long lists of addresses. For this, there are **prefix lists**: you put the addresses in one list with a name and use this name in a rule. AWS also provides such lists, for example for the addresses of S3 or CloudFront.

### 12. Security group or IAM?

These two are confused surprisingly often. They check completely different things:

A security group asks: "May this **connection** be opened?" It knows nothing about users or actions. IAM asks: "May this **identity** perform this **action**?" It doesn't care about ports.

A call to Bedrock through an endpoint must pass both. If the security group blocks it, you wait until the timeout. If IAM refuses it, you immediately get `AccessDenied`. So the way in which something fails already tells you where to look.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: The chain

```mermaid
flowchart LR
    I["Internet"] -->|"443"| ALB["Load balancer<br/>sg-alb: allows 443 from everywhere"]
    ALB -->|"8000"| API["API containers<br/>sg-api: allows 8000 from sg-alb"]
    API -->|"5432"| DB["Database<br/>sg-db: allows 5432 from sg-api"]
    I -.->|"no rule: rejected"| DB
```

**How to read this diagram**

Read it from left to right. On the arrows is the port, and in each box is the rule of this group.

1. The internet reaches the **load balancer** on port 443. It's the only part that allows "from everywhere".
2. The load balancer reaches the **containers** on port 8000. Their rule doesn't name an address but the group `sg-alb`.
3. The containers reach the **database** on port 5432. Its rule names the group `sg-api`.
4. **The dotted arrow:** if somebody tries to go from the internet directly to the database, no rule fits. The connection is rejected.

Look at the source in each box. Except for the first, it's always the name of the group before it. That's the chain. No IP address appears after the load balancer. So when a new container starts with a new address, it's in `sg-api` and can reach the database immediately. You don't have to change anything.

AWS's own example rules for this pattern: [Security group rules for different use cases](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/security-group-rules-reference.html)

### Diagram 2: Two controls on the way

```mermaid
flowchart LR
    T["Connection from outside"] --> N{"Network ACL<br/>of the subnet"}
    N -->|"forbidden"| X["Rejected"]
    N -->|"allowed"| S{"Security group<br/>of the server"}
    S -->|"no rule fits"| X
    S -->|"a rule fits"| OK["Reaches the program"]
```

**How to read this diagram**

A connection from outside has to pass two controls, one after the other. The diamonds are the controls.

1. **Network ACL:** it stands at the border of the **subnet** and applies to everything in it. If it forbids the connection, that's the end.
2. **Security group:** it stands directly in front of the **server**. If one of its rules fits, the connection reaches the program. If none fits, it's rejected.

There's a small difference in the arrows. The network ACL can say "forbidden", because it knows rules with Allow and Deny. The security group can't forbid anything. It only knows "a rule fits" or "no rule fits".

In practice, the network ACL is normally left as it is and allows everything. So when something doesn't work, look at the security group first. It's almost always the one that decides.

Official comparison with AWS's diagram: [Control traffic to your AWS resources using security groups](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html) and [Network ACLs](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html)

### Diagram 3: Why the answer needs no rule

```mermaid
sequenceDiagram
    participant App as API container (sg-api)
    participant DB as Database (sg-db)
    App->>DB: Opens a connection to port 5432
    Note over DB: Rule in sg-db: 5432 from sg-api. Allowed and remembered.
    DB-->>App: Answer to port 49152
    Note over App: No rule needed. The connection is known.
```

**How to read this diagram**

Time runs from top to bottom. The container is on the left, the database on the right.

1. The container opens a connection to port 5432. The rule in `sg-db` allows this, because it comes from `sg-api`.
2. The security group **remembers** this connection. That's what "stateful" means.
3. The database answers, and the answer goes to port 49152 of the container.
4. There's no rule for port 49152 in `sg-api`, and none is needed. The group sees that this is the answer to a connection that it already knows.

Port 49152 is a random number that the container chose for this connection. With the next connection, it's a different one. You never have to write it in a security group.

**Remember:** you only write a rule for the side that **receives** the first message. The way back is free.

---

## PART D: AI Engineering Use Case

### The business problem

A startup runs an AI assistant for customer service. It consists of an API with FastAPI and LangGraph in containers, a database with embeddings, a Redis cache for repeated questions, a GPU server that sorts search results by relevance (a reranker), and a private endpoint to Bedrock.

A security company tested the system and found two problems. The reranker could be reached from **every** server in the network, and so could the cache. The reason: during development, someone had allowed `10.0.0.0/16`, the whole VPC, because it was quicker.

### Why is that a problem, if nobody can get in from outside?

Because "nobody from outside" is only the first line of defence. In the same network, there's also an old test server with an unpatched program. If someone takes it over, they're inside. From there, they could read the cache, which contains real customer questions and answers, or write false answers into it, which would then be shown to other customers.

The internal rules decide whether a small incident stays small.

### The new design

```mermaid
flowchart LR
    NET["Internet"] -->|"443"| ALB["Load balancer<br/>sg-alb"]
    ALB -->|"8000"| API["API containers<br/>sg-api"]
    API -->|"8080"| RR["Reranker on GPU<br/>sg-reranker"]
    API -->|"5432"| PG["Vector database<br/>sg-db"]
    API -->|"6379"| RD["Redis cache<br/>sg-cache"]
    API -->|"443"| EP["Bedrock endpoint<br/>sg-vpce"]
```

**How to read this diagram**

This is the chain from Diagram 1, but now the API has several neighbours. Begin on the left.

1. Internet to the load balancer: port 443.
2. Load balancer to the API: port 8000.
3. From the API, **four arrows** go out, each to its own part with its own port: the reranker on 8080, the vector database on 5432, the Redis cache on 6379, and the Bedrock endpoint on 443.

Each of the four boxes has its **own** group, and each allows exactly one source: `sg-api`. So the reranker can't reach the database, and the cache can't reach the reranker. There are no arrows between them.

**How to turn this into rules:** each arrow is exactly one inbound rule, at the end where the arrowhead is. Six arrows, six rules. If you add a new part, draw its arrow first, and then you know which rule is missing.

### Building it, step by step

**Step 1: write down who really talks to whom.** The team draws the diagram above. Each arrow is one connection. This is the actual work. The rules then follow almost by themselves.

**Step 2: one group for each part.** Six parts, six groups, with names that say what they are.

**Step 3: turn each arrow into an inbound rule at its tip:**

| Group | Who may come in |
|---|---|
| `sg-alb` | everyone, on port 443 |
| `sg-api` | only `sg-alb`, on port 8000 |
| `sg-reranker` | only `sg-api`, on port 8080 |
| `sg-db` | only `sg-api`, on port 5432 |
| `sg-cache` | only `sg-api`, on port 6379 |
| `sg-vpce` | only `sg-api`, on port 443 |

**Step 4: replace the old rules without an outage.** Here, the order counts. First they add the new rules. Then they check in the Flow Logs whether anything still uses the old wide rule. Only then do they delete it. If they did it the other way round, the assistant would be offline until the last rule is right.

In doing so, they make a discovery: a forgotten nightly script writes new embeddings directly into the database. It isn't in the diagram. Without the check, it would have failed silently the next night.

**Step 5: limit the way out.** The API may now connect only to the four destinations in the diagram and to S3. For a system in which an LLM selects tools, this is an effective additional protection.

### What happens the next time something is added

The team builds a separate process for reading documents. The first test ends in a timeout when writing into the database. That's correct! The new process has its own group, `sg-ingest`, and the database doesn't know it yet. They add one rule: 5432 from `sg-ingest`. It takes a minute, and it's a conscious decision, visible in the pull request.

---

## PART E: Integration with AI Engineering Technologies

### boto3: create two groups, where one refers to the other

This program builds the most important link of the chain from [Part B](#3-a-chain-from-the-internet-to-the-database): the database lets in only the application. Save it as `create_groups.py`. It uses the default VPC of your account, so you don't have to look up an ID:

```python
"""create_groups.py: one group for the application, one for the database"""
import boto3

ec2 = boto3.Session(profile_name="learn", region_name="ap-south-1").client("ec2")
vpc = ec2.describe_vpcs(Filters=[{"Name": "is-default", "Values": ["true"]}])["Vpcs"][0]["VpcId"]

app = ec2.create_security_group(
    GroupName="py-app-sg", Description="containers of the RAG API", VpcId=vpc)["GroupId"]
db = ec2.create_security_group(
    GroupName="py-db-sg", Description="database with the vectors", VpcId=vpc)["GroupId"]

ec2.authorize_security_group_ingress(
    GroupId=db,
    IpPermissions=[{
        "IpProtocol": "tcp", "FromPort": 5432, "ToPort": 5432,
        "UserIdGroupPairs": [{"GroupId": app, "Description": "questions from the RAG API"}],
    }],
)
print("application:", app)
print("database:   ", db)
```

First, look at which group gets the rule: it's `db`, because the rule always belongs to the side that's **called**. `ingress` means incoming. `FromPort` and `ToPort` are the beginning and the end of a range, and with the same number twice, it's exactly one port. `UserIdGroupPairs` is a strange name for "the source is another security group". If you wanted to permit an address instead, you'd write `IpRanges` there.

The application gets no incoming rule here. In a complete system, the group of the load balancer would come next: the application allows its port only from there.

### boto3: find dangerous rules

Over the years, rules collect that somebody opened "just for a moment". This program finds the ones that are open to the whole world on a port that should never be:

```python
"""audit_groups.py: finds sensitive ports that are open to everyone"""
import boto3

RISKY = {22: "SSH", 3389: "Windows", 5432: "PostgreSQL", 6379: "Redis",
         8000: "model server", 8888: "Jupyter", 9200: "OpenSearch"}

ec2 = boto3.Session(profile_name="learn", region_name="ap-south-1").client("ec2")

for page in ec2.get_paginator("describe_security_groups").paginate():
    for group in page["SecurityGroups"]:
        for rule in group["IpPermissions"]:
            open_v4 = any(r["CidrIp"] == "0.0.0.0/0" for r in rule["IpRanges"])
            open_v6 = any(r["CidrIpv6"] == "::/0" for r in rule["Ipv6Ranges"])
            if not (open_v4 or open_v6):
                continue
            first, last = rule.get("FromPort", 0), rule.get("ToPort", 65535)
            for port, name in RISKY.items():
                if first <= port <= last:
                    print(f'{group["GroupId"]} {group["GroupName"]}: {name} (port {port}) is open to everyone')
```

Three details make the difference between a check that looks good and one that really finds something:

- **IPv6:** `::/0` means "the whole world" for the newer kind of addresses. Many people close `0.0.0.0/0` and forget the second one.
- **Ranges:** a rule for the ports 5000 to 6000 contains 5432 too. That's why the program asks whether the port lies **within** the range.
- **"All traffic":** such a rule has no ports at all. Then `.get()` returns 0 and 65535, so every port counts as open.

If the program prints nothing, that's the result you want.

### FastAPI, LangChain and LangGraph: nothing to change, but good to know

Security groups don't appear in the code of your application. But they decide whether `psycopg` gets a connection to the database, whether the vector store of LangChain can be reached, and whether a tool of your agent finds an internal service. Remember the typical picture: a tool of the agent doesn't report an error, but **hangs**. The first thing you should then think of is a security group, not your prompt.

That's also why every tool that opens a connection needs a time limit of its own, for example 5 seconds. Otherwise, the user waits for a minute until they hear that something is wrong.

### Docker and ECS: every container has its own group

On Fargate, each task has a network connection of its own, and therefore also a security group of its own. You choose it in the network settings of the service. So two containers on the same service from AWS can have completely different rights in the network.

On your own laptop, this is different. There, `docker compose` puts all containers into one network, and they can all reach each other. An application that works there can therefore still end in a timeout on AWS. On EKS, all pods of a server share the group of this server at first. If you need a group for each pod, you have to switch on **security groups for pods**.

### Bedrock: which side needs which rule?

It depends on the way that your calls take:

- **Through an interface endpoint:** the group of the **endpoint** has to let in port 443 from your application.
- **Through a NAT gateway:** then the outgoing rules of your **application** have to permit port 443. By default, everything is permitted there. Only if somebody has limited them do you have to think of it.

---

## PART F: Practical Implementation

> **Cost:** security groups are free. If you start servers to try out the rules, terminate them afterwards.

You'll create two groups by clicking, look closely at the source of a rule, and then do the same with commands. At the end, you check your account with the program from above.

### Step 1: What you need

You need the profile `learn` from [0: Set up your AWS account](../topic_01_foundations_and_iam/00_set_up_aws.md), and Python with boto3. The default VPC of your account is enough as a network.

### Step 2: Create two groups in the console

1. Open **EC2**, choose **Security Groups** on the left, and then **Create security group**.
2. Name the first one `lab-app-sg`, and as the description, write "containers of the RAG API". Choose the default VPC. Don't add any incoming rule, and create the group. So nobody can open a connection to the application at first.
3. Create a second group with the name `lab-db-sg`. Under **Inbound rules**, choose **Add rule** and the type **PostgreSQL**. The console then fills in port 5432 by itself.
4. As the source, choose **Custom**. Begin to type `lab-app-sg` in the field beside it, and select the group from the list. As the description, write "questions from the RAG API". Create the group.
5. Open the group again and look at the rule. In the column for the source, there's no address, but the ID of the other group. This is the idea from Part B, section 2, in a real rule.
6. Now look at the tab **Outbound rules** of both groups. You haven't written anything there, and still there's a rule: all traffic to all destinations. This comes with every new group.

### Step 3: The same with commands

The following commands create a second pair with other names, so that they don't get in the way of the first one. First you need the ID of your default VPC. Write the answer instead of `YOUR_VPC_ID`:

```shell
aws ec2 describe-vpcs --filters "Name=is-default,Values=true" --query "Vpcs[0].VpcId" --output text --profile learn
aws ec2 create-security-group --group-name cli-app-sg --description "containers of the RAG API" --vpc-id YOUR_VPC_ID --query GroupId --output text --profile learn
aws ec2 create-security-group --group-name cli-db-sg --description "database with the vectors" --vpc-id YOUR_VPC_ID --query GroupId --output text --profile learn
```

The last two commands answer with an ID each. Write the first one instead of `YOUR_APP_GROUP`, and the second one instead of `YOUR_DB_GROUP`. Then add the rule to the group of the database:

```shell
aws ec2 authorize-security-group-ingress --group-id YOUR_DB_GROUP --protocol tcp --port 5432 --source-group YOUR_APP_GROUP --profile learn
aws ec2 describe-security-group-rules --filters "Name=group-id,Values=YOUR_DB_GROUP" --output table --profile learn
```

The second command shows all rules of the group, one after the other. There are two of them: yours, and the outgoing one for all traffic. The field `IsEgress` tells you the direction: `False` is incoming and `True` is outgoing. Each rule also has an ID of its own that begins with `sgr-`. In a change log, you can therefore see exactly which rule somebody has changed.

Now try to run the first command a second time. You get `InvalidPermission.Duplicate`. A program that creates rules has to expect this message, because the rule already existing isn't a problem.

### Step 4: Check your account

Run `audit_groups.py` from Part E. If you did the exercise with an EC2 instance and Jupyter, or if you ever opened something "just for a moment", you'll perhaps see a line. Then delete this rule in the console.

The folder of this lab:

```text
sg-lab/
├── create_groups.py
├── audit_groups.py
└── requirements.txt     contains one line: boto3[crt]
```

### Step 5: Which permissions does this lab need?

To look at the groups, you need `ec2:DescribeSecurityGroups` and `ec2:DescribeSecurityGroupRules`. To create and delete them, `ec2:CreateSecurityGroup` and `ec2:DeleteSecurityGroup`. For the rules, there are two pairs: `ec2:AuthorizeSecurityGroupIngress` and `ec2:RevokeSecurityGroupIngress` for incoming ones, and the same two with `Egress` at the end for outgoing ones. In a company, only few people have the right to change rules, because a single one can open a database to the world.

### Step 6: Where can a group be used?

A security group belongs to one VPC. A rule can therefore refer only to a group in the same network, or in a network in the same Region that's connected with it through VPC peering or a Transit Gateway. For everything that's further away, for example the office of your company, you have to use addresses.

### Step 7: The security rules that matter most

1. **One group for each part of the system**, and rules that refer to each other. So you see the chain, and nobody has to maintain addresses.
2. **Never open a port for administration or for data to the world.** This means SSH, databases, Redis, OpenSearch and notebooks.
3. **Limit the outgoing rules too** if the system works with sensitive data, or if an agent runs tools in it.
4. **Delete the rules of the group `default`** and don't use it. Then a server that gets it by accident can reach nothing, and somebody notices the mistake at once.
5. **Write a description for every rule,** so that somebody dares to delete it in two years.
6. **Let AWS Config or Security Hub check permanently** whether somebody has opened a sensitive port. In a large organisation, **Firewall Manager** takes care that the same rules apply in all accounts.

### Step 8: Errors you'll probably meet

| Error message | What it means | What to do |
|---|---|---|
| Your program hangs, then a timeout | At the destination, there's no rule for the group of the caller | Add it there, and don't forget the network ACL if somebody has changed it |
| `InvalidPermission.Duplicate` | Exactly this rule already exists | Nothing. A program should catch this message and go on |
| `DependencyViolation` when deleting | The group is still used by something, or another group refers to it | First remove it there, then delete it |
| `RulesPerSecurityGroupLimitExceeded` | There are too many rules in this group | Put long lists of addresses into a prefix list, and combine rules |
| The load balancer says that the containers are "unhealthy" | The group of the containers doesn't let the load balancer in on the port of the health check | Add this port with the group of the load balancer as the source |

### Step 9: How to find the cause

**Watch how it fails.** If it takes long and ends in a timeout, the connection is blocked. If "connection refused" comes immediately, it has arrived, but no program is listening there. In this case, the security group is innocent.

**Ask the Reachability Analyzer.** You name the start and the destination, and it tells you which rule in which group blocks the way.

**Look into the Flow Logs** for lines with `REJECT`.

**Check which groups are really attached.** You're perhaps changing the right rule in the wrong group. In the console, open the server, the task or the database, and look at the list of its groups there. With the command `aws ec2 describe-network-interfaces`, you see it for every network connection.

### Step 10: Clean-up

A group can't be deleted while another one refers to it. So the order matters: first the rule, then the group of the database, then the group of the application:

```shell
aws ec2 revoke-security-group-ingress --group-id YOUR_DB_GROUP --protocol tcp --port 5432 --source-group YOUR_APP_GROUP --profile learn
aws ec2 delete-security-group --group-id YOUR_DB_GROUP --profile learn
aws ec2 delete-security-group --group-id YOUR_APP_GROUP --profile learn
```

Delete the groups `lab-db-sg` and `lab-app-sg` in the console, and in the same order the two from the Python program, `py-db-sg` and `py-app-sg`. They don't cost anything, but in a tidy account you'll later see at a glance what's important.

### Development versus production

| While you're learning or developing | In production |
|---|---|
| You permit your own address with `/32` for a test | Only groups that refer to each other. Nobody connects directly from their laptop |
| Everything may go out | Outgoing rules are limited where data are sensitive |
| You click rules together in the console | The rules are code, and a check in the pipeline refuses dangerous ones |

---

## PART G: Interview Preparation

**Question 1: What's the difference between a security group and a network ACL?**

**Answer:**
A security group protects a single resource, for example a container or a database. It contains only rules that allow something. All of them are read, and if one fits, the connection is allowed. It remembers connections, so the answer may go back without a rule of its own. This is called stateful. A network ACL protects a whole subnet. It can allow and forbid, and its rules have numbers. The first one that fits decides, beginning with the smallest number. It doesn't remember anything, so I have to allow the answers separately, on the high ports. I do my daily work with security groups. I use a network ACL only for something rough, for example to block a range of addresses for a whole subnet.

**Why:**
This question comes in almost every interview about AWS. Whoever really understands "remembers" and "doesn't remember" can also explain many timeouts.

**Real-world example:**
In a RAG system, the security groups of the load balancer, the API and the database refer to each other. In addition, a network ACL blocks a range of addresses in all public subnets from which attacks had come.

**Possible follow-up question:**
You added an incoming rule for port 443 to a network ACL, but the users still can't connect. Why?

**Follow-up answer:**
The network ACL doesn't remember that it let the request in. So it also needs an outgoing rule for the answers. They go to the port that the user's computer chose at random, so I have to allow the range from 1024 to 65535. If that's right too, I check the security group of the destination.

---

**Question 2: How do you design the security groups for an AI application with a load balancer, an API and a database?**

**Answer:**
I give each part a group of its own and connect them to a chain. The load balancer lets in port 443, from the internet or, for an internal tool, only from the network of the company. The API lets in its port only from the group of the load balancer. The database lets in its port only from the group of the API. If there's an endpoint for Bedrock, it lets in port 443 from the API, and a model server on a GPU also lets in only the API. If the data are sensitive, I also limit where the API may connect to, to exactly these destinations. I don't need a single IP address for all this. When new containers start, they get the group and may connect immediately.

**Why:**
The answer shows two things: that you give each part only what it needs, and that you've understood why groups are better than addresses.

**Real-world example:**
FastAPI runs on Fargate, the vectors are in Aurora, and Bedrock is reached through an endpoint. Each part can be reached only from the one before it.

**Possible follow-up question:**
Why don't you simply allow the whole address range of the VPC at the database?

**Follow-up answer:**
Because then everything in the network could reach it: a forgotten test server, a tool of another team, or a container that somebody has taken over. With the group of the API as the source, only the API gets in. If an attacker gets into another part, they can't simply move on to the database.

---

**Question 3: Can you block a certain IP address with a security group?**

**Answer:**
No. A security group can only allow. What isn't allowed is refused, but I can't write "everybody except this one". If I want to block an address, I have three possibilities. For a website or an API, I use WAF on the load balancer, on API Gateway or on CloudFront. For a whole subnet, I use a rule in the network ACL that forbids it. And if a company needs more complex rules for its whole network, there's AWS Network Firewall.

**Why:**
A trick question. It checks whether you know that security groups only contain rules that allow.

**Real-world example:**
A bot sends thousands of questions to a public chatbot, and each one costs money because a model answers it. The team blocks its addresses in WAF, and in addition sets a limit for the number of requests per address.

**Possible follow-up question:**
What happens with open connections when you delete a rule?

**Follow-up answer:**
New connections are refused immediately. A connection that's already open may continue for a while, because the security group remembers it. If I have to cut it off at once, I use a rule in the network ACL. It looks at every single packet and doesn't care whether the connection is old or new.

---

**Question 4: A new service on Fargate can't connect to OpenSearch in the same VPC. What do you check?**

**Answer:**
I go along the way of the connection:

1. Does the name of the OpenSearch domain lead to a private address?
2. Does the security group of OpenSearch let in port 443 from the group of the **new** service? That's probably the reason, because until now, only the old service was in the rule.
3. Are the outgoing rules of the new service limited, and is port 443 to OpenSearch missing there?
4. Has somebody changed the network ACLs of the two subnets?
5. If the connection works but the answer is 403, the network is fine. Then OpenSearch itself doesn't know the role of the new service, and I have to add it in the access policy or in the user administration of OpenSearch.

To be sure, I use the Reachability Analyzer and look into the Flow Logs.

**Why:**
Many people mix up two completely different problems: "the connection doesn't come through" and "I'm not allowed to do this". The interviewer wants to see that you keep them apart.

**Real-world example:**
A new service for importing documents ended in a timeout. After its group had been added at the vector store, the answer was suddenly 403. This wasn't a step back, but progress: the network was right now, and only the role had to be registered in OpenSearch.

**Possible follow-up question:**
How do you quickly see whether it's the network or the permissions?

**Follow-up answer:**
By the way it fails. If I wait for a long time and then get a timeout, the network is the problem. If I quickly get an answer such as 401, 403 or `AccessDenied`, then something has answered. So the way is free, and the permissions are missing.

---

## PART H: Production Notes and Troubleshooting

### What to do in real projects

**One group per part of the system**, with a clear name. Not one large group for everything.

**Fill in the description of every rule.** "Reranker calls from the API" helps the colleague who asks in two years whether the rule can be deleted. Without a description, nobody dares to touch it, and the list only grows.

**Never open these ports to the world:** 22 (SSH), 3389 (Windows), 5432 and 3306 (databases), 6379 (Redis), 9200 (OpenSearch), 8888 (Jupyter), and 8000 or 8080 for model servers. In a normal web application, only the load balancer is open to everyone, and only on 443 (and perhaps on 80, to redirect to 443).

**Let tools check it.** AWS Config and Security Hub report automatically when someone opens a sensitive port. People forget, especially on a Friday evening.

**Manage the rules as code.** Then every change is visible in a pull request, and you can undo it.

### "Just open it to test" and how to do it better

You'll be tempted to allow `0.0.0.0/0` for a test. There are better ways that take the same amount of time:

- Allow only **your own** address, followed by `/32`. The console offers "My IP" for this.
- For a server without a public address, use Session Manager with **port forwarding**. The notebook then appears at `localhost:8888` on your laptop, and no port is open.
- If you don't know whether the security group is the problem, use the Reachability Analyzer. It tells you the reason and changes nothing.

### Finding the mistake

Look first at **how** it fails:

| What you see | What it means |
|---|---|
| It hangs and ends in a timeout | The connection is blocked: security group, network ACL or route |
| "Connection refused" immediately | The connection arrived. The program isn't running, or uses another port |
| "Password authentication failed" | The network is fine. Check the login |
| `AccessDenied` | The network is fine. Check IAM |

If it's a timeout, check these things in this order:

1. Which group does the **destination** have? Is there an inbound rule for the right port?
2. Is the **source** in this rule really the group that the caller has? It's often the group of another service or an old one.
3. Do both belong to the same VPC?
4. Has someone limited the outbound rules of the caller?

Another typical case: the load balancer reports your containers as "unhealthy", although the application runs. Then `sg-api` probably doesn't allow the health check port from `sg-alb`.

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. A security group is a list that says who may connect to a resource and on which port. Everything else is rejected.
2. As a source, use another security group and not an address. Then the rules still fit when containers come and go.
3. The chain is: internet to load balancer, load balancer to API, API to database. Only the first is public.
4. A security group remembers connections, so answers need no rule. A network ACL forgets, so answers need one.
5. A security group can only allow. To block a certain address, you need a network ACL or WAF.
6. A timeout means the connection was blocked. "Refused" means it arrived, but nobody was listening.
7. Limited outbound rules make it harder to steal data, which matters especially for agents that use tools.

**What a real AI Engineer takes away:** draw the parts of your system with an arrow for each connection. Each arrow is exactly one rule. If a rule doesn't belong to any arrow, delete it. If an arrow has no rule, you'll soon see a timeout.

---

### References

- [Security groups](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)
- [Security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html)
- [Security group rules for different use cases](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/security-group-rules-reference.html)
- [Network ACLs](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html)
- [Amazon VPC quotas](https://docs.aws.amazon.com/vpc/latest/userguide/amazon-vpc-limits.html)

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Storage, compute and network.

**Previous:** [6: Amazon VPC](06_amazon_vpc.md) · **Next:** [8: AWS Secrets Manager](08_secrets_manager.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_02_storage_compute_network/07_security_groups.md)*
