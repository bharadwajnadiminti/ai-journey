# Topic 6: Amazon VPC

**Level 1: AWS Core Fundamentals** · Topic 6 of 42 · Previous: [Topic 5: Amazon EC2](05-amazon-ec2.md) · Next: [Topic 7: Security Groups](07-security-groups.md)

---

## PART A: Topic Overview

### 1. What is Amazon VPC?

**Amazon Virtual Private Cloud (VPC)** is your own logically isolated private network inside AWS. You choose its IP address range, split it into **subnets**, and control how traffic flows in, out and between them with **route tables**, **gateways**, **security groups** and **network ACLs**.

Analogy: a gated residential society.

| Gated society | VPC |
|---|---|
| The whole society with its boundary wall | VPC (e.g. `10.0.0.0/16`) |
| Blocks/towers | Subnets (each in one AZ) |
| Main gate to the public road | Internet gateway |
| A one-way exit: residents can go out, strangers can't come in | NAT gateway |
| Signboards telling you which road leads where | Route tables |
| Security guard at each flat's door | Security groups (stateful) |
| Guard at each block's entrance checking a list both ways | Network ACLs (stateless) |
| A private tunnel straight to the shopping mall | VPC endpoints (private access to AWS services) |
| A bridge to the neighbouring society | VPC peering / Transit Gateway |

### 2. Why is VPC important for an AI engineer?

- Production AI services (ECS tasks, EC2 GPU servers, OpenSearch, Aurora pgvector, SageMaker endpoints) run **inside VPCs**.
- Enterprises require that prompts and documents **don't traverse the public internet**: you call Bedrock, S3 and Secrets Manager through **VPC endpoints (AWS PrivateLink)**.
- Lambda functions that query a vector DB in a VPC must be **attached to the VPC**, and then need a path (endpoint or NAT) to reach Bedrock.
- **NAT gateway** charges are one of the most common surprise costs in AI pipelines that pull large data through private subnets.
- "Why can't my Lambda reach Bedrock?" is a networking interview classic.

### 3. What problem does it solve?

| Problem | VPC solution |
|---|---|
| Servers exposed directly on the internet | Private subnets with no inbound route from the internet |
| Need outbound internet (pip install, third-party APIs) from private servers | NAT gateway |
| Sensitive traffic to AWS services shouldn't use the internet | Gateway and interface VPC endpoints |
| Separate environments/teams | Separate VPCs, subnets, security groups |
| Connect to on-premises data centres | Site-to-Site VPN, Direct Connect |
| Connect many VPCs | Transit Gateway, peering |
| Audit network traffic | VPC Flow Logs |

### 4. Where is it used in real AI applications?

- A RAG API on ECS Fargate in private subnets, behind an internet-facing ALB in public subnets.
- Aurora PostgreSQL with pgvector in isolated subnets with no internet route at all.
- An interface endpoint for `bedrock-runtime` so model calls stay on the AWS network.
- A gateway endpoint for S3 so a training job reads terabytes without NAT processing charges.
- SageMaker Studio in VPC-only mode for regulated data science teams.

### 5. Why do organisations choose VPC designs carefully?

Security (network isolation), compliance (private connectivity), cost (NAT and data transfer), and connectivity to corporate networks.

### 6. Advantages and limitations

| Advantages | Limitations |
|---|---|
| Strong isolation, you control IP ranges and routing | Complex: many moving parts to get right |
| Private access to AWS services via endpoints | NAT gateways and interface endpoints cost money hourly + per GB |
| Multi-AZ subnets for resilience | CIDR ranges are hard to change later; overlapping CIDRs block peering |
| Flow logs for visibility | Lambda in a VPC needs extra setup to reach the internet/services |
| Connects to on-prem networks | Debugging connectivity requires checking several layers |

### 7. When to choose which networking option

| Need | Choose |
|---|---|
| Private servers need to download packages | NAT gateway (one per AZ in production) |
| Private access to S3 or DynamoDB | **Gateway endpoint** (free) |
| Private access to Bedrock, Secrets Manager, ECR, SQS, CloudWatch... | **Interface endpoint** (PrivateLink) |
| Connect 2-3 VPCs | VPC peering |
| Connect many VPCs and on-prem | Transit Gateway |
| Expose your service privately to other accounts | PrivateLink endpoint service (NLB-backed) |
| Simple experiments | Default VPC |

---

## PART B: Important Concepts

### 1. CIDR blocks and IP addressing

A VPC has an IPv4 **CIDR block** between `/16` (65,536 addresses) and `/28` (16 addresses), usually from private ranges: `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`. You can add secondary CIDRs and IPv6.

| CIDR | Addresses | Typical use |
|---|---|---|
| `10.0.0.0/16` | 65,536 | A whole VPC |
| `10.0.1.0/24` | 256 | One subnet |
| `10.0.1.0/28` | 16 | Tiny subnet |

AWS reserves **5 IP addresses in every subnet** (first four and the last), so a `/24` gives 251 usable addresses.

Plan CIDRs so VPCs **don't overlap** with each other or your corporate network, or you can't peer/route between them.

### 2. Subnets

A **subnet** is a range of the VPC's IPs **in exactly one AZ**.

| Subnet type | Route to internet | Typical contents |
|---|---|---|
| **Public** | `0.0.0.0/0 → internet gateway` | Load balancers, NAT gateways, bastion (avoid) |
| **Private** | `0.0.0.0/0 → NAT gateway` (outbound only) | App servers, ECS tasks, Lambda ENIs, GPU instances |
| **Isolated** (private, no NAT) | None | Databases, vector stores |

"Public" is purely about the route table, not a checkbox.

### 3. Route tables

Each subnet is associated with one route table. Every route table has a `local` route for the VPC CIDR (all subnets can reach each other). Most specific route wins.

Public subnet route table:

| Destination | Target |
|---|---|
| `10.0.0.0/16` | local |
| `0.0.0.0/0` | `igw-...` |

Private subnet route table:

| Destination | Target |
|---|---|
| `10.0.0.0/16` | local |
| `0.0.0.0/0` | `nat-...` (in the same AZ) |
| S3 prefix list `pl-...` | `vpce-...` (gateway endpoint) |

### 4. Gateways

| Component | Purpose | Cost |
|---|---|---|
| **Internet gateway (IGW)** | Two-way internet access for resources with public IPs | Free (data transfer charges apply) |
| **NAT gateway** | Outbound-only IPv4 internet for private subnets; lives in a public subnet, zonal | **Hourly + per GB processed** |
| **Egress-only internet gateway** | Outbound-only for IPv6 | Free |
| **Virtual private gateway / Transit Gateway** | VPN / multi-VPC connectivity | Hourly + data |

Production pattern: **one NAT gateway per AZ**, with each private subnet routing to the NAT in its own AZ, so an AZ failure doesn't cut off the others (and to avoid cross-AZ data charges). (AWS also offers a Regional NAT gateway option that spans AZs; check current docs when designing.)

### 5. VPC endpoints

| | Gateway endpoint | Interface endpoint (PrivateLink) |
|---|---|---|
| Services | **S3 and DynamoDB only** | Most AWS services: `bedrock-runtime`, `bedrock-agent-runtime`, `secretsmanager`, `ecr.api`, `ecr.dkr`, `logs`, `sqs`, `sts`, `kms`, `ssm`, ... |
| How | Route table entry to a prefix list | ENIs with private IPs in your subnets; private DNS overrides the public hostname |
| Cost | **Free** | Hourly per AZ + per GB |
| Security | Endpoint policy | Endpoint policy + security group |

Endpoint policies can restrict which resources are reachable (e.g. only your buckets), which helps prevent data exfiltration.

### 6. Security groups vs network ACLs

| | Security group | Network ACL |
|---|---|---|
| Level | ENI/instance | Subnet |
| Stateful? | **Yes** (return traffic auto-allowed) | **No** (must allow return traffic, ephemeral ports 1024-65535) |
| Rules | Allow only | Allow and deny, numbered, evaluated in order |
| Default | Inbound: none (except from same SG in the default SG); outbound: all | Default NACL allows all |
| Typical use | Primary control | Coarse subnet-level blocks (e.g. deny a malicious IP range) |

Details in [Topic 7](07-security-groups.md).

### 7. Connectivity options

| Option | Use |
|---|---|
| **VPC peering** | Private routing between two VPCs (same or different account/Region); not transitive |
| **Transit Gateway** | Hub-and-spoke for many VPCs and on-prem; transitive |
| **Site-to-Site VPN** | Encrypted tunnel to on-prem over the internet |
| **Direct Connect** | Dedicated private line to AWS |
| **PrivateLink endpoint service** | Publish your service (behind NLB) to consumers in other VPCs without exposing networks |
| **VPC Lattice** | Service-to-service connectivity and auth across VPCs/accounts at the application layer |

### 8. DNS

VPCs have the Amazon-provided DNS resolver (at VPC base + 2). Enable **DNS hostnames** and **DNS resolution** for interface endpoint private DNS to work. Route 53 private hosted zones give internal names (e.g. `llm.internal`).

### 9. VPC Flow Logs

Capture metadata about IP traffic (source, destination, port, accept/reject) at VPC, subnet or ENI level into CloudWatch Logs or S3. Essential for debugging "connection timed out" and for security forensics. They don't capture packet contents.

### 10. Lambda and VPCs

- By default, Lambda runs in an AWS-managed VPC with internet access and can call Bedrock directly.
- When you attach Lambda to **your** VPC (to reach RDS/OpenSearch in private subnets), it gets ENIs in your subnets and **loses default internet access**. It then needs a **NAT gateway** or **VPC endpoints** to reach Bedrock, S3, Secrets Manager, etc.
- Lambda never gets a public IP, so putting it in a public subnet doesn't give internet access.

### 11. Quotas (defaults)

| Item | Default |
|---|---|
| VPCs per Region | 5 (adjustable) |
| Subnets per VPC | 200 |
| Route tables per VPC | 200 |
| Security groups per VPC | 2,500 |
| Interface endpoints per VPC | 50 (adjustable) |
| NAT gateways per AZ | 5 |

### 12. Cost implications

| Item | Cost |
|---|---|
| VPC, subnets, route tables, IGW, security groups, NACLs | Free |
| NAT gateway | Hourly per gateway + per GB processed |
| Interface endpoints | Hourly per AZ + per GB |
| Gateway endpoints | Free |
| Public IPv4 addresses | Hourly per address |
| Cross-AZ traffic | Per GB |
| Flow logs | Log ingestion/storage |

**Big lesson:** private subnets pulling large data from S3 through a NAT gateway pay NAT processing on every GB. A free S3 gateway endpoint removes that.

---

## PART C: Visual Learning

> Official AWS diagrams are linked; diagrams here are Mermaid.

### Diagram 1: A production VPC across two AZs

```mermaid
flowchart TB
    INET["Internet"] --> IGW["Internet gateway"]
    subgraph VPC["VPC 10.0.0.0/16 (ap-south-1)"]
        subgraph AZA["AZ a"]
            PUBA["Public subnet 10.0.0.0/24<br/>ALB node, NAT gateway A"]
            PRIA["Private subnet 10.0.10.0/24<br/>ECS tasks / EC2"]
            DBA["Isolated subnet 10.0.20.0/24<br/>Aurora / OpenSearch"]
        end
        subgraph AZB["AZ b"]
            PUBB["Public subnet 10.0.1.0/24<br/>ALB node, NAT gateway B"]
            PRIB["Private subnet 10.0.11.0/24<br/>ECS tasks / EC2"]
            DBB["Isolated subnet 10.0.21.0/24<br/>Aurora / OpenSearch"]
        end
        S3EP["S3 gateway endpoint"]
        BREP["Interface endpoint: bedrock-runtime"]
    end
    IGW --> PUBA
    IGW --> PUBB
    PUBA --> PRIA
    PUBB --> PRIB
    PRIA -->|"0.0.0.0/0"| PUBA
    PRIB -->|"0.0.0.0/0"| PUBB
    PRIA --> DBA
    PRIB --> DBB
    PRIA --> S3EP
    PRIA --> BREP
```

Official example with AWS's diagram and route tables: [VPC with servers in private subnets and NAT](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-example-private-subnets-nat.html)

**Explanation:**

- **Internet gateway:** the VPC's door to the internet; only subnets whose route table points `0.0.0.0/0` to it are public.
- **Public subnets:** hold the ALB nodes and one NAT gateway per AZ.
- **Private subnets:** app servers/tasks; their default route goes to the NAT gateway **in the same AZ** for outbound-only internet.
- **Isolated subnets:** databases with no internet route at all.
- **Endpoints:** S3 traffic goes through the free gateway endpoint; Bedrock calls go through an interface endpoint, never touching the internet.

### Diagram 2: How a private Lambda reaches Bedrock

```mermaid
flowchart LR
    L["Lambda attached to VPC<br/>(ENI in private subnet)"] --> OS["OpenSearch<br/>(same VPC)"]
    L -->|"bedrock-runtime.ap-south-1.amazonaws.com<br/>resolves to private IPs"| EP["Interface endpoint<br/>(ENIs in private subnets)"]
    EP --> BR["Amazon Bedrock"]
    L -.without endpoint or NAT: timeout.-> X["Internet"]
```

Official reference: [Access Amazon Bedrock using an interface VPC endpoint](https://docs.aws.amazon.com/bedrock/latest/userguide/vpc-interface-endpoints.html)

### Diagram 3: Gateway vs interface endpoints

Official overview: [AWS PrivateLink and VPC endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/what-is-privatelink.html) and [Gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html). The comparison table in Part B section 5 summarises them.

---

## PART D: AI Engineering Use Case

### Business problem

A bank's RAG assistant must ensure that **no prompt, document chunk or model response travels over the public internet**, and the vector database must not be reachable from the internet at all.

### Services involved

VPC (public, private, isolated subnets in 3 AZs), ALB, ECS Fargate (FastAPI + LangGraph), Aurora PostgreSQL with pgvector, interface endpoints (`bedrock-runtime`, `secretsmanager`, `ecr.api`, `ecr.dkr`, `logs`, `sts`), S3 gateway endpoint, VPC Flow Logs.

### Architecture

```mermaid
flowchart TB
    U["Employees (corporate network)"] -->|"Direct Connect / VPN"| ALB["Internal ALB<br/>(private subnets)"]
    ALB --> ECS["ECS Fargate tasks<br/>FastAPI + LangGraph<br/>(private subnets, 3 AZs)"]
    ECS -->|"5432"| AUR["Aurora PostgreSQL + pgvector<br/>(isolated subnets)"]
    ECS --> EPB["VPCE: bedrock-runtime"]
    ECS --> EPS["VPCE: secretsmanager"]
    ECS --> EPL["VPCE: logs"]
    ECS --> GW3["Gateway endpoint: S3"]
    TASKPULL["ECS pulls images"] --> EPE["VPCE: ecr.api + ecr.dkr (+ S3 gateway for layers)"]
    FL["VPC Flow Logs -> S3"]
```

### Flow

1. An employee's browser reaches the internal ALB over the corporate connection.
2. The ALB forwards to a Fargate task in a private subnet.
3. The task reads the DB password from Secrets Manager through the interface endpoint.
4. It embeds the question via Bedrock through the `bedrock-runtime` endpoint, queries pgvector in Aurora, and calls the LLM through the same endpoint.
5. Logs go to CloudWatch through the `logs` endpoint.
6. There is **no NAT gateway**: nothing in the VPC can reach the internet.

### Why designed this way

- Interface endpoints keep AWS API traffic on the AWS network; endpoint policies limit which resources can be used (e.g. only approved model ARNs, only company buckets).
- Isolated subnets make the database unreachable from outside.
- No NAT means no path for data exfiltration to arbitrary internet hosts (and no NAT cost).

### Failure handling

| Failure | Effect / mitigation |
|---|---|
| Missing ECR endpoints | Tasks fail to start with image pull errors: add `ecr.api`, `ecr.dkr` and S3 gateway endpoint |
| Endpoint in only one AZ | That AZ failing breaks Bedrock calls from all AZs: deploy endpoints in every AZ used |
| Private DNS disabled | SDK resolves public IPs and times out: enable private DNS + VPC DNS settings |
| Security group on endpoint blocks 443 | Timeouts: allow 443 from the tasks' SG |

### Security and performance

- Endpoint security group: inbound 443 from app SGs only.
- Endpoint policies restricting actions/resources.
- Flow logs for audit; GuardDuty for threat detection.
- Interface endpoints add negligible latency; keep tasks and endpoints in the same AZs.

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

1. VPC console → **Create VPC** → **VPC and more**.
2. Name `rag-lab`, IPv4 CIDR `10.0.0.0/16`.
3. Number of AZs: **2**; public subnets: **2**; private subnets: **2**.
4. NAT gateways: **None** (to stay free). VPC endpoints: **S3 Gateway**.
5. DNS hostnames and resolution: enabled → **Create VPC**.
6. Open the **Resource map** tab: see subnets, route tables, IGW and endpoint wired together.
7. Inspect each route table: public has `0.0.0.0/0 → igw`; private has the S3 prefix list → `vpce`.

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
| `create-route` 0.0.0.0/0 → IGW | Makes the subnet public |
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
- Reserve non-overlapping CIDRs per environment (e.g. dev `10.10.0.0/16`, prod `10.20.0.0/16`).

### 8. Security best practices

1. Workloads in private subnets; only load balancers in public subnets.
2. Databases and vector stores in isolated subnets.
3. VPC endpoints with restrictive endpoint policies for sensitive services.
4. Flow logs on; GuardDuty on.
5. Security groups referencing each other instead of CIDRs.
6. No `0.0.0.0/0` inbound except on public load balancers (ports 80/443).

### 9. Common errors

| Symptom | Cause | Fix |
|---|---|---|
| Lambda in VPC times out calling Bedrock/S3 | No NAT or endpoint | Add interface endpoint (Bedrock) / gateway endpoint (S3) or NAT |
| Instance in "public" subnet can't reach internet | No public IP, or route table missing IGW route | Enable public IP; fix route |
| Private instance can't `pip install` | No NAT gateway | Add NAT (per AZ) or use a package mirror/CodeArtifact |
| Interface endpoint not used | Private DNS off or VPC DNS attributes disabled | Enable both |
| `DependencyViolation` deleting VPC | ENIs, endpoints, gateways still exist | Delete dependents first (Lambda ENIs can take time to release) |
| Peering doesn't work | Overlapping CIDRs, missing routes in both VPCs, SGs | Non-overlapping CIDRs; routes both ways |

### 10. Debugging techniques

- **VPC Reachability Analyzer:** checks a path between two resources and tells you which component blocks it.
- **Flow logs:** `REJECT` entries reveal SG/NACL blocks.
- From an instance: `nslookup bedrock-runtime.ap-south-1.amazonaws.com` (private IP = endpoint working), `curl -v https://...` for TLS/connectivity.
- Check route table → NACL → security group → DNS → endpoint policy, in that order.

### 11. Cost considerations

NAT gateways (hourly + per GB) and interface endpoints (hourly per AZ + per GB) are the main costs. Use gateway endpoints for S3/DynamoDB; share interface endpoints centrally in larger organisations; avoid cross-AZ NAT routing.

### 12. Cleanup

Console: **VPC** → select `rag-lab` → **Delete VPC** (it deletes subnets, route tables, IGW, endpoints with it after you confirm). If deletion fails, delete NAT gateways, endpoints, ENIs and load balancers first. Release unused Elastic IPs.

### Development vs production

| Development | Production |
|---|---|
| Default VPC, public subnets | Custom VPC, 3 AZs, public/private/isolated tiers |
| No NAT, no endpoints | NAT per AZ (if internet needed) + endpoints for AWS services |
| Manual console setup | IaC (CDK/Terraform), CIDR plan, flow logs, Reachability Analyzer in reviews |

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

### Production recommendations

- Standard 3-tier subnet layout across 3 AZs.
- CIDR plan across all accounts and on-prem to avoid overlaps.
- Endpoints for AWS services used by private workloads; centralise interface endpoints in a shared VPC for large orgs.
- NAT per AZ only where internet egress is needed; consider egress filtering (AWS Network Firewall, proxies).
- Flow logs to S3 with lifecycle; Reachability Analyzer in change reviews.

### Security vulnerabilities and prevention

| Risk | Prevention |
|---|---|
| Workloads exposed publicly | Private subnets; only ALBs public |
| Data exfiltration via internet egress | No NAT or filtered egress; endpoint policies |
| Lateral movement | SG-to-SG rules, segmentation, separate VPCs/accounts |
| Untracked traffic | Flow logs, GuardDuty |

### Performance and scalability

- Plan IP space for scaling (EKS pods, Lambda ENIs).
- Keep chatty services in the same AZ when possible.
- NAT gateways scale automatically up to high bandwidth; for extreme throughput, distribute across AZs.

### Common mistakes

Overlapping CIDRs; single NAT gateway for all AZs; forgetting endpoints for ECR/logs in no-NAT VPCs; disabling VPC DNS; tiny subnets that run out of IPs.

### Troubleshooting table

| Symptom | Likely cause |
|---|---|
| Timeout to AWS API from private subnet | No NAT/endpoint, endpoint SG, private DNS |
| Timeout between services | Security group or NACL |
| Works in one AZ only | Endpoint/NAT/subnet missing in other AZ |
| High NAT bill | S3/ECR traffic via NAT: add gateway/interface endpoints |

### Cost optimisation and fault tolerance

Gateway endpoints for S3/DynamoDB, right number of interface endpoints, NAT per AZ for resilience (accept the cost) or none if no internet is needed.

---

## PART I: Quick Revision

**Important points**

1. A VPC is your isolated network; subnets live in one AZ.
2. Public/private is decided by the route table (IGW vs NAT vs none).
3. NAT = outbound-only internet for private subnets; costs per hour + per GB.
4. Gateway endpoints (S3, DynamoDB) are free; interface endpoints (Bedrock, Secrets Manager, ECR...) cost per hour per AZ.
5. Security groups are stateful (instance level); NACLs are stateless (subnet level).
6. Lambda in a VPC needs NAT or endpoints to reach AWS services.

**Key terminology:** CIDR, subnet, route table, IGW, NAT gateway, egress-only IGW, VPC endpoint, PrivateLink, endpoint policy, security group, NACL, peering, Transit Gateway, Direct Connect, Flow Logs, Reachability Analyzer.

**Interview concepts:** public vs private subnets; Lambda-in-VPC connectivity; endpoint types; connection troubleshooting; NAT cost.

**Real-world takeaway:** regulated AI apps keep model and data traffic private with interface endpoints and isolated subnets, and often have no internet egress at all.

**Common mistakes:** single NAT, overlapping CIDRs, missing ECR/logs endpoints, DNS settings off.

**Production considerations:** 3-AZ tiered design, CIDR planning, endpoints, flow logs, IaC.

**Next topic:** [Topic 7: AWS Security Groups](07-security-groups.md)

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
