# Topic 7: AWS Security Groups

**Level 1: AWS Core Fundamentals** · Topic 7 of 42 · Previous: [Topic 6: Amazon VPC](06-amazon-vpc.md) · Next: [Topic 8: AWS Secrets Manager](08-secrets-manager.md)

---

## PART A: Topic Overview

### 1. What is a security group?

A **security group (SG)** is a **stateful virtual firewall** attached to a network interface (ENI). It controls which traffic may reach a resource (inbound rules) and which traffic it may send (outbound rules). Every EC2 instance, ECS task (awsvpc mode), Lambda in a VPC, RDS/Aurora database, OpenSearch domain in a VPC, load balancer and interface endpoint has at least one.

Analogy: a guard at each flat's door with an **allow list**.

- The guard only has a list of who **may** come in. Anyone not on the list is turned away. (Allow rules only; no deny rules.)
- If you go out to buy something, the guard lets you back in without checking the list. (**Stateful**: replies to allowed traffic are allowed automatically.)
- The list can say "anyone wearing the *App Team* badge" instead of naming people. (Reference another security group instead of IP addresses.)

### 2. Why are security groups important for an AI engineer?

- Your RAG API, vector database, model server and endpoints only work if SG rules allow the right paths, and are only safe if they allow **nothing else**.
- Misconfigured SGs are the #1 reason for "connection timed out" between an app and Aurora/OpenSearch/Redis.
- Open SGs (`0.0.0.0/0` on database or model-server ports) are a common real-world breach cause: exposed Jupyter notebooks, Elasticsearch/OpenSearch clusters and unauthenticated model servers have leaked data and been hijacked.
- Interviewers ask "security group vs NACL" in almost every AWS round.

### 3. What problem does it solve?

| Problem | Security group answer |
|---|---|
| Servers reachable by anyone on the internet | Only explicitly allowed sources/ports |
| IPs change constantly with autoscaling | Rules can reference other SGs, not IPs |
| Need different rules for each tier | Separate SG per tier: ALB, app, DB |
| Must allow responses without opening every port | Stateful tracking handles return traffic |

### 4. Where are they used in AI applications?

- ALB SG: allow 443 from the internet (or from the corporate CIDR).
- App SG (FastAPI/LangGraph on ECS): allow 8000 **from the ALB SG only**.
- Vector DB SG (Aurora pgvector 5432, OpenSearch 443): allow **from the app SG only**.
- GPU model server SG (vLLM 8000): allow from the app SG only.
- Interface endpoint SG (Bedrock, Secrets Manager): allow 443 from app and Lambda SGs.
- Lambda SG: usually no inbound rules (Lambda isn't called over its ENI), outbound to the DB and endpoints.

### 5. Why do organisations rely on them?

They're free, simple, stateful, integrated with every VPC resource, and support identity-like rules (SG references), which matches how microservices scale.

### 6. Advantages and limitations

| Advantages | Limitations |
|---|---|
| Free | Allow-only: can't explicitly block a specific IP (use NACLs or AWS WAF/Network Firewall) |
| Stateful: simpler rules | Layer 3/4 only: ports and IPs, no URL/HTTP inspection |
| SG references survive IP changes | Quotas (default 60 inbound + 60 outbound rules per SG, 5 SGs per ENI) |
| Changes apply immediately to existing connections' future packets | Large rule sets get hard to audit |
| Multiple SGs per ENI (rules are combined) | Region/VPC scoped (cross-VPC references only with peering in same Region) |

### 7. When to use security groups vs alternatives

| Need | Use |
|---|---|
| Control which sources reach a resource on which ports | **Security group** |
| Block a known bad IP range at subnet level | Network ACL |
| HTTP-layer protection (SQL injection, bots, rate limits) | AWS WAF (Topic 34) |
| Centralised stateful inspection, domain-based egress filtering | AWS Network Firewall |
| Service-to-service auth across VPCs at app layer | VPC Lattice |

---

## PART B: Important Concepts

### 1. How a security group behaves

| Property | Behaviour |
|---|---|
| Attached to | ENIs (so effectively instances, tasks, DBs, load balancers, endpoints) |
| Rule type | **Allow only** |
| Evaluation | All rules from all attached SGs are combined; if any rule allows, traffic is allowed |
| State | **Stateful**: if inbound is allowed, the response goes out automatically (and vice versa) |
| Default for new SG | **No inbound rules**, **all outbound allowed** |
| Default SG of a VPC | Allows inbound from members of the same SG, all outbound (best practice: don't use it; restrict it) |
| Scope | One VPC |

### 2. Rule components

| Field | Examples |
|---|---|
| Type / protocol | TCP, UDP, ICMP, All |
| Port range | `443`, `5432`, `8000-8001` |
| Source (inbound) / destination (outbound) | CIDR (`10.0.0.0/16`, `203.0.113.10/32`), **security group ID** (`sg-app`), **prefix list** (`pl-...` for S3 or your own list) |
| Description | "From ALB" (always fill this in) |

### 3. Tiered pattern (SG chaining)

```mermaid
flowchart LR
    I["Internet"] -->|"443"| ALBSG["sg-alb<br/>inbound 443 from 0.0.0.0/0"]
    ALBSG -->|"8000"| APPSG["sg-app<br/>inbound 8000 from sg-alb"]
    APPSG -->|"5432"| DBSG["sg-db<br/>inbound 5432 from sg-app"]
    APPSG -->|"443"| EPSG["sg-endpoints<br/>inbound 443 from sg-app"]
```

Each tier accepts traffic **only from the tier in front of it**. No IP addresses needed; new tasks automatically fit.

### 4. Security groups vs network ACLs

| | Security group | Network ACL |
|---|---|---|
| Applies to | ENI | Subnet |
| Stateful | **Yes** | **No** |
| Rules | Allow only | Allow **and** Deny |
| Order | All evaluated, any allow wins | Numbered, lowest number first, first match wins |
| Return traffic | Automatic | Must allow ephemeral ports (1024-65535) explicitly |
| Default | Deny all inbound, allow all outbound | Default NACL allows all both ways |
| Use | Primary, fine-grained control | Coarse subnet guardrail, explicit IP blocks |

Traffic must pass **both** the NACL (subnet boundary) and the SG (ENI) to arrive.

### 5. Stateful explained with an example

The app task (sg-app) opens a connection to Aurora on 5432:

1. Outbound from sg-app: allowed (default all outbound, or explicit rule to sg-db on 5432).
2. Inbound to sg-db on 5432 from sg-app: allowed by rule.
3. Aurora's response back to the app's ephemeral port: **allowed automatically** (connection tracked). No inbound rule on sg-app is needed for responses.

With NACLs, step 3 would need an explicit rule for ephemeral ports.

### 6. Outbound rules matter too

The default "allow all outbound" is convenient but permissive. In sensitive environments, restrict outbound: app SG may only reach sg-db (5432), sg-endpoints (443), and specific prefix lists. This limits damage if a container is compromised (e.g. via a malicious package or a prompt-injected tool that tries to call an attacker's server).

### 7. Quotas (defaults, adjustable)

| Item | Default |
|---|---|
| Security groups per VPC | 2,500 |
| Inbound rules per SG | 60 (IPv4 and IPv6 counted separately) |
| Outbound rules per SG | 60 |
| SGs per network interface | 5 (max 16) |

Rules per ENI = SGs per ENI × rules per SG, which has an overall cap; use **managed prefix lists** to group CIDRs.

### 8. Special cases

- **Lambda:** SG on its ENIs controls outbound from the function to VPC resources; inbound rules are rarely needed.
- **Interface endpoints:** need an SG allowing 443 from callers.
- **ALB:** SG on the ALB itself; targets' SG references the ALB SG. Health checks also come from the ALB.
- **RDS/Aurora:** SG on the DB instances.
- **EKS:** node SGs, plus "security groups for pods" if enabled.

### 9. Security considerations

- Never `0.0.0.0/0` on admin/database/model ports (22, 3389, 5432, 6379, 9200, 8000, 8888...).
- Prefer Session Manager over port 22.
- Use SG references and prefix lists, not wide CIDRs.
- Describe every rule; tag SGs with owner/app.
- Detect open SGs with AWS Config rules, Security Hub and Trusted Advisor.

### 10. Performance and cost

Security groups have no performance cost you need to plan for and are **free**. Connection tracking has limits on very high-connection workloads (rarely an issue for typical AI APIs).

### 11. Comparison with other firewalls

| Control | Layer | Stateful | Where |
|---|---|---|---|
| Security group | L3/L4 | Yes | ENI |
| Network ACL | L3/L4 | No | Subnet |
| AWS Network Firewall | L3-L7 (domains, IPS) | Yes | VPC routing path |
| AWS WAF | L7 HTTP | n/a | ALB, API Gateway, CloudFront |

---

## PART C: Visual Learning

> Official AWS diagrams are on the linked pages; Mermaid diagrams render on GitHub.

### Diagram 1: Security groups vs NACLs in a VPC

```mermaid
flowchart TB
    subgraph VPC["VPC"]
        subgraph SUBNET["Subnet (protected by Network ACL: stateless, allow + deny)"]
            I1["Instance A<br/>SG: web (stateful, allow only)"]
            I2["Instance B<br/>SG: app"]
        end
    end
    T["Traffic from internet"] -->|"1. NACL inbound rules"| SUBNET
    SUBNET -->|"2. SG inbound rules"| I1
```

Official comparison with AWS's diagram: [Control traffic to your AWS resources using security groups](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html) and [Network ACLs](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html)

**Explanation:** traffic entering a subnet passes the NACL first, then the security group of the target ENI. Responses to allowed SG traffic are automatic; NACLs must explicitly allow return traffic.

### Diagram 2: Three-tier SG chaining

The flowchart in Part B section 3. AWS's own example rules for this pattern: [Security group rules for different use cases](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/security-group-rules-reference.html)

### Diagram 3: Stateful return traffic

```mermaid
sequenceDiagram
    participant App as ECS task (sg-app)
    participant DB as Aurora (sg-db)
    App->>DB: TCP SYN to 5432 (sg-db allows 5432 from sg-app)
    DB-->>App: Response to ephemeral port 49152 (allowed automatically: tracked connection)
```

---

## PART D: AI Engineering Use Case

### Business problem

A startup runs a customer-support AI: a FastAPI + LangGraph service on ECS, a self-hosted reranker model on a GPU EC2 instance, Aurora pgvector, Redis for semantic caching, and Bedrock via interface endpoint. A pentest found the reranker port open to the VPC CIDR and Redis reachable from every subnet. Fix it with least-privilege security groups.

### Services involved

ALB, ECS Fargate, EC2 GPU, Aurora PostgreSQL, ElastiCache Redis, interface endpoints, security groups.

### Architecture with SG rules

```mermaid
flowchart LR
    NET["Internet"] -->|"443"| ALB["ALB<br/>sg-alb: in 443 from 0.0.0.0/0"]
    ALB -->|"8000"| API["ECS API tasks<br/>sg-api: in 8000 from sg-alb"]
    API -->|"8080"| RR["GPU reranker EC2<br/>sg-reranker: in 8080 from sg-api"]
    API -->|"5432"| PG["Aurora pgvector<br/>sg-db: in 5432 from sg-api"]
    API -->|"6379"| RD["Redis cache<br/>sg-cache: in 6379 from sg-api"]
    API -->|"443"| EP["Bedrock endpoint<br/>sg-vpce: in 443 from sg-api"]
```

### Rules table

| SG | Inbound | Outbound |
|---|---|---|
| sg-alb | 443 from `0.0.0.0/0` | 8000 to sg-api |
| sg-api | 8000 from sg-alb | 8080 to sg-reranker, 5432 to sg-db, 6379 to sg-cache, 443 to sg-vpce, 443 to S3 prefix list |
| sg-reranker | 8080 from sg-api | 443 to S3 prefix list (model weights) |
| sg-db | 5432 from sg-api | none needed (stateful) |
| sg-cache | 6379 from sg-api | none needed |
| sg-vpce | 443 from sg-api | none needed |

### Flow

1. User → ALB (443) → API task (8000).
2. API checks Redis for a cached answer (6379).
3. On miss: embed via Bedrock (443 to endpoint), retrieve from pgvector (5432), rerank on GPU (8080), generate via Bedrock, cache the result.

### Why designed this way

- Each tier reachable only from the tier that needs it.
- Restricted outbound limits exfiltration if the API container is compromised.
- SG references make autoscaling seamless.

### Failure handling

| Change | Symptom | Fix |
|---|---|---|
| New batch-ingest service added | Can't write to pgvector (timeout) | Add inbound 5432 from sg-ingest to sg-db |
| Restricted outbound forgot S3 | Reranker can't download weights | Add 443 to S3 prefix list |
| ALB health checks fail | Targets unhealthy | Ensure sg-api allows health check port from sg-alb |

### Security and performance

Use AWS Config rules (`restricted-ssh`, `vpc-sg-open-only-to-authorized-ports`) and Security Hub to catch regressions; no performance impact.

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

1. EC2 → **Security Groups** → **Create security group**: `lab-app-sg`, VPC default, no inbound rules → Create.
2. Create `lab-db-sg` → **Inbound rules** → Add rule: Type **PostgreSQL** (5432), Source: **Custom** → select `lab-app-sg` → Description "From app" → Save.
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

See Part E (create, reference, audit).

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
| Console edits | IaC with policy checks |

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

### Production recommendations

- SG per tier/workload, defined in IaC with reviewed changes.
- SG references and managed prefix lists instead of CIDRs.
- Restrict outbound for sensitive workloads.
- AWS Config + Security Hub + Firewall Manager for detection and enforcement.
- Remove unused SGs periodically.

### Vulnerabilities and prevention

| Vulnerability | Prevention |
|---|---|
| World-open DB/vector store/notebook ports | Config rules, Security Hub controls, SG chaining |
| SSH open to world | Session Manager; remove port 22 |
| Overly broad VPC-CIDR rules | SG references |
| Unrestricted egress enabling exfiltration | Outbound restrictions, Network Firewall |

### Common mistakes

Using the default SG; forgetting health check ports; rules without descriptions; assuming SGs can deny.

### Troubleshooting table

| Symptom | Likely cause |
|---|---|
| Timeout | SG/NACL/route |
| Connection refused | Service not listening / wrong port |
| Works from one service, not another | Target SG references only the first service's SG |
| Intermittent after changes | Tracked connections vs new connections behaviour |

### Cost and fault tolerance

Free and highly available; nothing to scale.

---

## PART I: Quick Revision

**Important points**

1. SGs are stateful, allow-only firewalls on ENIs.
2. New SG: no inbound, all outbound.
3. Chain tiers by SG references.
4. NACLs: stateless, subnet-level, allow + deny, ordered.
5. Timeouts usually mean SG/NACL/route problems.

**Key terminology:** security group, ENI, inbound/outbound rule, stateful, SG reference, prefix list, NACL, ephemeral ports, Reachability Analyzer.

**Interview concepts:** SG vs NACL; tier design; blocking IPs (NACL/WAF); troubleshooting connectivity vs authorisation.

**Real-world takeaway:** the safest AI stack exposes only the load balancer; every other component accepts traffic only from the tier that needs it.

**Common mistakes:** world-open data ports, default SG use, missing health-check rules, VPC-wide CIDR rules.

**Production considerations:** IaC, outbound restrictions, continuous compliance checks.

**Next topic:** [Topic 8: AWS Secrets Manager](08-secrets-manager.md)

---

### References

- [Security groups](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)
- [Security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html)
- [Security group rules for different use cases](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/security-group-rules-reference.html)
- [Network ACLs](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html)
- [Amazon VPC quotas](https://docs.aws.amazon.com/vpc/latest/userguide/amazon-vpc-limits.html)
