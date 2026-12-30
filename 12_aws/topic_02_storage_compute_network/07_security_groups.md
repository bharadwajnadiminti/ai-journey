# 7: AWS Security Groups

**[Topic 2: Storage, compute and network](../README.md#topic-2-storage-compute-and-network)** · **Sub-topic 7 of 42** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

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

### boto3: create SGs with references

```python
import boto3

ec2 = boto3.Session(profile_name="learn", region_name="ap-south-1").client("ec2")
VPC_ID = "vpc-xxxxxxxx"

app_sg = ec2.create_security_group(GroupName="sg-app", Description="RAG API tasks", VpcId=VPC_ID)["GroupId"]
db_sg = ec2.create_security_group(GroupName="sg-db", Description="pgvector DB", VpcId=VPC_ID)["GroupId"]

# Allow Postgres into the DB only from the app SG
ec2.authorize_security_group_ingress(
    GroupId=db_sg,
    IpPermissions=[{
        "IpProtocol": "tcp", "FromPort": 5432, "ToPort": 5432,
        "UserIdGroupPairs": [{"GroupId": app_sg, "Description": "From RAG API"}],
    }],
)
```

### Audit for risky open rules

```python
RISKY_PORTS = {22, 3389, 5432, 6379, 8000, 8888, 9200}
for sg in ec2.describe_security_groups()["SecurityGroups"]:
    for perm in sg["IpPermissions"]:
        open_world = any(r["CidrIp"] == "0.0.0.0/0" for r in perm.get("IpRanges", []))
        port = perm.get("FromPort")
        if open_world and (port in RISKY_PORTS or perm["IpProtocol"] == "-1"):
            print(f'RISK: {sg["GroupId"]} ({sg["GroupName"]}) open to world on {port or "ALL"}')
```

### FastAPI, LangChain, LangGraph

No code changes: SGs decide whether `psycopg` can connect to pgvector, whether LangChain's `PGVector` store works, or whether a LangGraph tool can reach an internal service. When a tool call hangs, think SGs first.

### Docker/ECS

In `awsvpc` mode (required for Fargate), each task gets its own ENI and SGs, specified in the service's network configuration. On EKS, enable security groups for pods for per-pod rules.

### Bedrock

Bedrock calls through an interface endpoint require the endpoint's SG to allow 443 from callers; calls via NAT require outbound 443 on the caller's SG.

---

## PART F: Practical Implementation

> **Cost:** security groups are free. If you launch instances to test, terminate them afterwards.

### 1. Prerequisites

A VPC (default VPC is fine), SSO profile, boto3.

### 2. Console

1. EC2 > **Security Groups** > **Create security group**: `lab-app-sg`, default VPC, no inbound rules. Then create it.
2. Create `lab-db-sg`. Under **Inbound rules**, add a rule with the type **PostgreSQL** (5432). As the source, choose **Custom**, select `lab-app-sg`, and write "From app" as the description. Then save.
3. Observe the source shows `sg-...` rather than an IP.
4. Look at the default **outbound** rule (all traffic) on both.

### 3. CLI

```powershell
$VPC = aws ec2 describe-vpcs --filters Name=isDefault,Values=true --query "Vpcs[0].VpcId" --output text --profile learn --region ap-south-1
$APP = aws ec2 create-security-group --group-name lab-app-sg --description "app tier" --vpc-id $VPC --query GroupId --output text --profile learn --region ap-south-1
$DB  = aws ec2 create-security-group --group-name lab-db-sg --description "db tier" --vpc-id $VPC --query GroupId --output text --profile learn --region ap-south-1

aws ec2 authorize-security-group-ingress --group-id $DB --protocol tcp --port 5432 --source-group $APP --profile learn --region ap-south-1

aws ec2 describe-security-groups --group-ids $DB --profile learn --region ap-south-1 `
  --query "SecurityGroups[0].IpPermissions"

aws ec2 describe-security-group-rules --filters Name=group-id,Values=$DB --profile learn --region ap-south-1
```

### 4. Python/boto3

See [Part E](#part-e-integration-with-ai-engineering-technologies) (create, reference, audit).

### 5. Project structure

```
sg-lab/
├── create_sgs.py
├── audit_sgs.py
└── requirements.txt
```

### 6. IAM permissions

`ec2:CreateSecurityGroup`, `ec2:AuthorizeSecurityGroupIngress/Egress`, `ec2:RevokeSecurityGroupIngress/Egress`, `ec2:DescribeSecurityGroups`, `ec2:DescribeSecurityGroupRules`, `ec2:DeleteSecurityGroup`.

### 7. Network setup

SGs belong to a VPC. Resources must be in the same VPC (or a peered VPC in the same Region) to reference each other's SGs.

### 8. Security best practices

1. One SG per tier/role, chained by SG references.
2. No world-open admin/data ports.
3. Restrict outbound in sensitive environments.
4. Lock down the default SG (remove its rules) and don't use it.
5. Descriptions and tags on every rule/SG.
6. Continuous checks via AWS Config/Security Hub; Firewall Manager for organisations.

### 9. Common errors

| Error/symptom | Cause | Fix |
|---|---|---|
| Connection timed out | Missing inbound rule on target SG (or NACL) | Add rule from caller's SG |
| `InvalidPermission.Duplicate` | Rule already exists | Ignore or check before adding |
| `DependencyViolation` on delete | SG still attached or referenced by another SG | Detach/remove references first |
| `RulesPerSecurityGroupLimitExceeded` | Too many rules | Use prefix lists, consolidate |
| ALB targets unhealthy | Target SG doesn't allow ALB SG on the health check port | Add rule |

### 10. Debugging techniques

- Timeout = blocked (SG/NACL/route). Refused = reached host but nothing listening.
- VPC Reachability Analyzer shows which SG rule blocks a path.
- Flow logs: `REJECT` records.
- `describe-network-interfaces` to see which SGs are actually on an ENI.

### 11. Cost

Free.

### 12. Cleanup

```powershell
aws ec2 revoke-security-group-ingress --group-id $DB --protocol tcp --port 5432 --source-group $APP --profile learn --region ap-south-1
aws ec2 delete-security-group --group-id $DB --profile learn --region ap-south-1
aws ec2 delete-security-group --group-id $APP --profile learn --region ap-south-1
```

### Development vs production

| Development | Production |
|---|---|
| Broad rules from your IP to test | SG chaining only; no direct access |
| Default outbound all | Restricted outbound where sensitive |
| Console edits | infrastructure as code with policy checks |

---

## PART G: Interview Preparation

**Question 1: What's the difference between a security group and a network ACL?**

**Answer:**
A security group is a stateful firewall attached to an ENI with allow-only rules; all rules are evaluated and any match allows traffic, and responses to allowed traffic are automatically allowed. A network ACL is stateless and attached to a subnet, supports allow and deny rules evaluated in number order with first match winning, and needs explicit rules for return traffic on ephemeral ports. Security groups are the primary fine-grained control; NACLs are a coarse subnet guardrail, useful for explicitly blocking IP ranges.

**Why:**
A near-certain interview question; the stateful/stateless distinction explains many debugging cases.

**Real-world example:**
Using SG chaining for a RAG stack while a NACL denies a known malicious CIDR across public subnets.

**Possible follow-up question:**
You added a NACL inbound rule for 443 but users still can't connect. Why?

**Follow-up answer:**
NACLs are stateless, so the outbound NACL must also allow the response traffic to the clients' ephemeral ports (1024-65535). Also check the SG on the target.

---

**Question 2: How would you design security groups for a three-tier AI application?**

**Answer:**
I'd create one SG per tier and chain them by reference: the ALB SG allows 443 from the internet or corporate ranges; the application SG allows the app port only from the ALB SG; the database or vector store SG allows its port only from the application SG; interface endpoint SGs allow 443 from the application SG; a GPU model server SG allows its port only from the app SG. In sensitive environments I'd also restrict outbound rules to exactly those destinations plus required prefix lists. No IP addresses are needed, so autoscaling works automatically.

**Why:**
Shows least privilege and how SG references fit dynamic infrastructure.

**Real-world example:**
FastAPI on Fargate, pgvector on Aurora, Bedrock via endpoint, each tier only reachable from the previous one.

**Possible follow-up question:**
Why not just allow the whole VPC CIDR to the database?

**Follow-up answer:**
It allows every resource in the VPC (including compromised or unrelated ones) to reach the database. SG references allow only members of the app tier, which is least privilege and limits lateral movement.

---

**Question 3: Can you block a specific IP address with a security group?**

**Answer:**
No. Security groups only support allow rules; anything not allowed is implicitly denied, so you can't write "allow everyone except X". To block a specific IP or range, use a network ACL deny rule on the subnet, or AWS WAF on the ALB/API Gateway/CloudFront for HTTP traffic, or AWS Network Firewall for more advanced filtering.

**Why:**
Tests understanding of allow-only semantics.

**Real-world example:**
A bot hammering a public chatbot API is blocked with a WAF IP set and rate-based rule rather than security groups.

**Possible follow-up question:**
What happens when you remove an SG rule while connections are open?

**Follow-up answer:**
Tracked connections may continue until they're closed or time out, depending on how the rule and traffic were tracked; new connections are blocked immediately. For an immediate cut-off of existing flows, NACL changes apply to all packets because NACLs are stateless.

---

**Question 4: A new Fargate service can't connect to OpenSearch in the same VPC. Walk through your checks.**

**Answer:**
1. Confirm DNS resolves the OpenSearch VPC endpoint to private IPs.
2. Check OpenSearch's SG allows 443 from the new service's SG (it likely only allows the old service's SG).
3. Check the Fargate task's SG outbound rules allow 443 to OpenSearch's SG.
4. Check NACLs on both subnets if customised.
5. If the network path works (TLS handshake succeeds) but requests fail with 403, it's authorisation: the OpenSearch domain access policy or fine-grained access control needs the new task role.
Use Reachability Analyzer and Flow Logs to confirm.

**Why:**
Separates network blocking from authorisation errors, which candidates often confuse.

**Real-world example:**
A new ingestion service timed out until its SG was added to the vector store's inbound rule, then got 403 until its role was mapped in OpenSearch fine-grained access control.

**Possible follow-up question:**
How do you tell network failures from authorisation failures quickly?

**Follow-up answer:**
Timeouts indicate network blocking (SG, NACL, route). An HTTP 403/401 or an AWS `AccessDenied` means the network path works and the request was rejected by authentication/authorisation.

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
