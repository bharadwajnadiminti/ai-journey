# Topic 3: AWS Global Infrastructure: Regions, Availability Zones and Edge Locations

**Level 1: AWS Core Fundamentals** · Topic 3 of 42 · Previous: [Topic 2: Policy Types](02-iam-policy-types.md) · Next: [Topic 4: Amazon S3](04-amazon-s3.md)

---

## PART A: Topic Overview

### 1. What is AWS global infrastructure?

It's the physical and network foundation AWS runs on: data centres grouped into **Availability Zones**, AZs grouped into **Regions**, and a worldwide network of **edge locations**, all connected by AWS's private fibre backbone.

Analogy: a national bank.

| Bank | AWS |
|---|---|
| A country's regional head office (Mumbai, Hyderabad) | Region |
| Separate branch buildings in that city, each with its own generator | Availability Zones |
| The building itself | Data centre |
| ATMs everywhere, handing out cash quickly near customers | Edge locations (cache content near users) |
| A mini-branch inside a big mall | Local Zone |
| A bank counter inside a mobile network operator's office | Wavelength Zone |
| Bank equipment installed inside a big customer's own office | Outposts |

### 2. Why is it important for an AI engineer?

Every architecture decision you make in an AI system starts here:

- **Where does my LLM run?** Bedrock models aren't available in every Region, and some are reached through cross-Region inference.
- **Where can my data live?** Indian banking or healthcare data may need to stay in India (`ap-south-1` Mumbai, `ap-south-2` Hyderabad).
- **How do I survive failures?** Multi-AZ for everyday failures; multi-Region for disasters.
- **Why is my chatbot slow for European users?** Distance to the Region, and what edge caching can and can't fix.

### 3. What problem does it solve?

| Problem | How global infrastructure solves it |
|---|---|
| One data centre fire takes everything down | Multiple isolated AZs per Region |
| A whole-region disaster | Many independent Regions; you can replicate between them |
| Users far away get slow responses | Regions on every continent + edge locations |
| Laws require data to stay in a country | Choose a Region inside that country |
| Ultra-low latency for specific cities | Local Zones, Wavelength |
| Some workloads must stay on-premises | Outposts |

### 4. Where is it used in real AI applications?

- Deploying a RAG API in Mumbai across **three AZs** behind a load balancer.
- Choosing **us-east-1** or **us-west-2** for experimentation because new Bedrock models often appear there first.
- Using **Bedrock cross-Region inference profiles** to get more throughput by letting Bedrock route requests across Regions within a geography.
- Serving a chatbot frontend through **CloudFront edge locations** worldwide.
- Replicating documents to a second Region with **S3 Cross-Region Replication** for disaster recovery.

### 5. Why do organisations care?

Availability (SLAs), compliance (data residency), latency (user experience), cost (prices differ by Region), and resilience (business continuity).

### 6. Advantages and limitations

| Advantages | Limitations |
|---|---|
| Global reach in minutes | Not every service/model/instance type exists in every Region |
| Built-in fault isolation (AZs, Regions) | Cross-AZ and cross-Region data transfer costs money |
| Data residency options | Multi-Region architectures are complex and expensive |
| Edge network for fast content delivery | Newer Regions (after March 2019) are opt-in and must be enabled |
| Same APIs everywhere | Resources don't move automatically between Regions |

### 7. When to choose what

| Requirement | Choice |
|---|---|
| Survive a data centre failure | Multi-AZ in one Region |
| Survive a whole Region outage | Multi-Region DR |
| Users worldwide, static content | CloudFront at edge locations |
| Users worldwide, dynamic API with low latency | Multi-Region deployment + latency-based routing (only if justified) |
| Single-digit ms latency in a specific metro | Local Zone |
| Data must stay on company premises | Outposts |

---

## PART B: Important Concepts

### 1. Regions

A **Region** is a separate geographic area containing multiple AZs. Regions are isolated from each other by design.

| Region name | Code | Notes |
|---|---|---|
| Asia Pacific (Mumbai) | `ap-south-1` | Default for Indian workloads |
| Asia Pacific (Hyderabad) | `ap-south-2` | **Opt-in Region**; common DR partner for Mumbai |
| Asia Pacific (Singapore) | `ap-southeast-1` | |
| US East (N. Virginia) | `us-east-1` | Oldest and largest; many new features land here first |
| US West (Oregon) | `us-west-2` | Also popular for new AI features |
| Europe (Frankfurt) | `eu-central-1` | |
| Europe (Ireland) | `eu-west-1` | |

**Reading a code:** `ap-south-1` = area (`ap` Asia Pacific) + direction (`south`) + number (`1`).

**Opt-in Regions:** Regions launched after **20 March 2019** (including Hyderabad) are disabled by default. You enable them in account settings. `describe-regions --all-regions` shows `OptInStatus`: `opt-in-not-required`, `opted-in` or `not-opted-in`.

**Partitions:** Regions are grouped into partitions with separate identities: `aws` (commercial), `aws-cn` (China), `aws-us-gov` (GovCloud). ARNs start with the partition: `arn:aws:...`.

### 2. Availability Zones (AZs)

An **AZ** is one or more discrete data centres with **redundant power, networking and connectivity**, physically separated from other AZs in the Region (meaningful distance, but within about 100 km) and connected to them with high-bandwidth, low-latency private fibre.

- Most Regions have **3 or more AZs**. Mumbai has 3.
- Latency between AZs is typically single-digit milliseconds, so synchronous replication between AZs is practical (that's how RDS Multi-AZ works).

**AZ name vs AZ ID:**

| | AZ name | AZ ID |
|---|---|---|
| Example | `ap-south-1a` | `aps1-az1` |
| Same physical place for every account? | **Not necessarily** in older Regions (mapped per account) | **Yes** |
| Use for | Everyday work in one account | Coordinating across accounts (shared subnets, capacity planning) |

### 3. Data centres

The physical buildings. You never choose one or learn its address. You choose Region (and sometimes AZ); AWS places your resource.

### 4. Edge locations and regional edge caches

- **Edge locations** (points of presence): hundreds of sites in many cities worldwide, used by **CloudFront** (CDN), **Route 53** (DNS), **AWS WAF** and **Shield** at the edge, and **Global Accelerator**.
- **Regional edge caches** sit between edge locations and your origin, holding content that's less popular.
- They cache content and terminate connections close to users. They **don't run your backend or your LLM**.

### 5. Local Zones, Wavelength, Outposts, Dedicated Local Zones

| Option | What it is | Use case |
|---|---|---|
| **Local Zones** | Region extension in a metro area, running a subset of services (EC2, EBS, some others) | Real-time gaming, media rendering, low-latency apps for users in that city |
| **Wavelength Zones** | AWS compute inside telecom 5G networks | Mobile AR/VR, connected vehicles |
| **Outposts** | AWS racks/servers in your own data centre | Data must stay on-premises; low latency to factory systems |
| **Dedicated Local Zones** | Local Zone infrastructure dedicated to one customer/community | Sovereignty requirements (public sector) |

### 6. Regional, zonal and global services

| Scope | Examples | Implication |
|---|---|---|
| **Global** | IAM, Route 53, CloudFront, Organizations, WAF for CloudFront | Same everywhere; console shows "Global" |
| **Regional** | Lambda, S3 buckets, DynamoDB, Bedrock, SQS, API Gateway, ECS clusters, Secrets Manager, KMS keys | Exists in one Region; invisible from others |
| **Zonal** | EC2 instances, EBS volumes, subnets | Lives in one AZ; EBS volume attaches only to instances in the same AZ |
| **Special: S3** | Bucket names globally unique, data stored in one Region | Interview favourite |

**Managed regional services are already multi-AZ:** S3 (except One Zone classes), DynamoDB, SQS, Lambda, API Gateway and Bedrock spread across AZs for you. EC2, RDS (unless Multi-AZ), OpenSearch (unless zone awareness) are your responsibility.

### 7. High availability, fault tolerance, disaster recovery

| Concept | Meaning | Typical AWS design |
|---|---|---|
| **High availability** | Minimise downtime | App across 2-3 AZs behind an ALB, Multi-AZ database |
| **Fault tolerance** | Keep working through failures with no noticeable interruption | Redundant components, automatic failover, enough spare capacity to lose an AZ |
| **Disaster recovery** | Recover after a major event, even a Region loss | Second Region with replicated data, IaC to rebuild |

**RTO** = maximum acceptable downtime. **RPO** = maximum acceptable data loss, in time.

### 8. Disaster recovery strategies

| Strategy | What exists in the DR Region | RTO / RPO | Cost |
|---|---|---|---|
| Backup and restore | Backups only | Hours / hours | $ |
| Pilot light | Data replicated; core infra defined but off | Tens of minutes / minutes | $$ |
| Warm standby | Smaller, fully working copy already serving | Minutes / seconds-minutes | $$$ |
| Multi-site active/active | Full production in both, both serving | Near zero / near zero | $$$$ |

Pilot light **can't serve traffic** until you turn things on; warm standby **can serve immediately** at reduced capacity.

### 9. Choosing a Region

| Factor | Question |
|---|---|
| Compliance / data residency | Where may data be stored *and processed*? (hard rule, check first) |
| Service availability | Are all required services and features offered? |
| Model availability | Is the exact Bedrock model available in-Region, or only via a cross-Region inference profile? Does that profile's routing fit residency rules? |
| Latency | Distance to users |
| Cost | Price differences between Regions |
| DR | Is there a suitable partner Region (e.g. Mumbai ↔ Hyderabad)? |
| Quotas and capacity | GPU instance and model throughput availability |

### 10. Bedrock and geography (preview of Level 2)

- **In-Region inference:** the request is processed in the Region you call.
- **Geographic cross-Region inference profiles** (e.g. US, EU, APAC): Bedrock may route your request to another Region within that geography to increase throughput.
- **Global cross-Region inference:** routes to any supported commercial Region for the best availability and price.
- Data at rest stays in your source Region by default, but prompts and outputs may be processed in another Region during cross-Region inference. For strict residency, choose in-Region or an approved geography.

### 11. Cost implications

| Traffic | Typical charge |
|---|---|
| Data into AWS from internet | Free |
| Data out to internet | Charged per GB (tiered) |
| Between AZs in the same Region | Charged per GB each direction (small but adds up for chatty apps) |
| Between Regions | Charged per GB (higher) |
| Within one AZ using private IPs | Generally free |
| CloudFront to users | Charged per GB, often cheaper than direct egress, with a free monthly allowance |

### 12. Security and performance considerations

- Restrict usable Regions with SCPs (`aws:RequestedRegion`) to meet residency and reduce attack surface.
- Opt-in Regions also need IAM data replicated; they're isolated until enabled.
- Performance: put compute next to data (same Region, ideally same AZ for chatty components) and next to the model endpoint.

---

## PART C: Visual Learning

> AWS's own maps and diagrams are on the linked official pages. Diagrams here are Mermaid so they always render and stay accurate.

### Diagram 1: Region → AZs → data centres, plus the edge

```mermaid
flowchart TB
    subgraph REGION["Region: Asia Pacific (Mumbai) ap-south-1"]
        subgraph AZ1["AZ ap-south-1a"]
            DC1["Data centre"]
            DC2["Data centre"]
        end
        subgraph AZ2["AZ ap-south-1b"]
            DC3["Data centre"]
        end
        subgraph AZ3["AZ ap-south-1c"]
            DC4["Data centre"]
        end
        AZ1 <-->|"low-latency private fibre"| AZ2
        AZ2 <--> AZ3
        AZ1 <--> AZ3
    end
    EDGE["Edge locations worldwide<br/>(CloudFront, Route 53)<br/>not inside any Region"] -.AWS backbone.- REGION
```

Official interactive map: [AWS Regions and Availability Zones](https://aws.amazon.com/about-aws/global-infrastructure/regions_az/)

**Explanation:** a Region is a set of isolated AZs; each AZ is one or more data centres with independent power, cooling and network; AZs link through private fibre. Edge locations sit outside Regions on the global backbone and serve cached content near users.

### Diagram 2: AZ names vs AZ IDs

```mermaid
flowchart LR
    subgraph A["Account A"]
        A1["ap-south-1a"] --> ID1["aps1-az1"]
        A2["ap-south-1b"] --> ID2["aps1-az2"]
    end
    subgraph B["Account B"]
        B1["ap-south-1a"] --> ID2
        B2["ap-south-1b"] --> ID1
    end
```

Official explanation and diagram: [AZ IDs](https://docs.aws.amazon.com/global-infrastructure/latest/regions/az-ids.html)

**Explanation:** in Regions that map names per account, the same name can mean different physical AZs in different accounts. The AZ ID always means the same physical AZ. (Regions introduced after November 2012 use a uniform mapping.)

### Diagram 3: Disaster recovery strategies

```mermaid
flowchart LR
    BR["Backup and restore<br/>RTO/RPO: hours<br/>$"] --> PL["Pilot light<br/>RTO: tens of min<br/>$$"] --> WS["Warm standby<br/>RTO: minutes<br/>$$$"] --> AA["Multi-site active/active<br/>RTO: near zero<br/>$$$$"]
```

Official whitepaper with AWS's diagrams for each strategy: [Disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)

---

## PART D: AI Engineering Use Case

### Business problem

An Indian insurance company wants a claims-assistant chatbot (RAG over policy documents). Requirements: data stays in India, survive an AZ failure with no visible downtime, recover from a Mumbai Region outage within **1 hour** (RTO) losing at most **15 minutes** of data (RPO), and fast page loads for agents across India.

### Services involved

CloudFront, Route 53, Application Load Balancer, ECS Fargate (FastAPI), S3, OpenSearch Service, DynamoDB (chat history), Bedrock, CloudWatch. Primary Region `ap-south-1`, DR Region `ap-south-2`.

### Architecture

```mermaid
flowchart TB
    U["Agents across India"] --> CF["CloudFront<br/>(edge: static frontend)"]
    U --> R53["Route 53<br/>failover routing + health checks"]
    R53 --> ALB1
    R53 -.failover.-> ALB2
    subgraph MUM["Primary: ap-south-1 Mumbai"]
        ALB1["ALB (3 AZs)"] --> ECS1["ECS Fargate tasks<br/>spread over 3 AZs"]
        ECS1 --> OS1["OpenSearch<br/>zone awareness, 3 AZs"]
        ECS1 --> DDB1["DynamoDB global table"]
        ECS1 --> S31["S3 documents"]
        ECS1 --> BR1["Bedrock (in-Region model)"]
    end
    subgraph HYD["DR: ap-south-2 Hyderabad (warm standby)"]
        ALB2["ALB"] --> ECS2["ECS Fargate (small)"]
        ECS2 --> OS2["OpenSearch (smaller)"]
        ECS2 --> DDB2["DynamoDB global table replica"]
        ECS2 --> S32["S3 replica"]
        ECS2 --> BR2["Bedrock (approved model)"]
    end
    S31 -->|"S3 Cross-Region Replication"| S32
    DDB1 <-->|"global table replication"| DDB2
```

### How it works

1. Static frontend files come from CloudFront edge locations (fast everywhere in India).
2. API requests resolve through Route 53 to the Mumbai ALB while health checks pass.
3. The ALB spreads requests across Fargate tasks in three AZs.
4. The FastAPI service retrieves context from OpenSearch (three AZs), stores conversation turns in DynamoDB, and calls Bedrock for the answer.
5. S3 documents replicate to Hyderabad; DynamoDB global tables replicate chat history (typically within about a second).
6. A small but working stack runs in Hyderabad (**warm standby**).

### Why it's designed this way

- **Multi-AZ** handles the common failures (one AZ down) automatically: high availability.
- **Warm standby** meets a 1-hour RTO: the stack already runs; you just scale it up and fail over DNS.
- **RPO 15 minutes:** S3 replication (with Replication Time Control, 99.99% of objects within 15 minutes) and DynamoDB global tables fit easily. The OpenSearch index in Hyderabad is kept current by running the ingestion pipeline in both Regions (or by snapshots + reindexing, which takes longer).
- Both Regions are in India, so residency is preserved. Bedrock model choice is restricted to models available in-Region in both.

### What happens when components fail

| Failure | Result |
|---|---|
| One AZ in Mumbai | ALB stops sending to that AZ; tasks in the other two serve. Users barely notice. |
| One Fargate task crashes | ECS replaces it; ALB health checks remove it meanwhile |
| Bedrock throttling in Mumbai | App retries with backoff; consider provisioned throughput or an approved fallback model |
| Mumbai Region outage | Route 53 health checks fail → DNS fails over to Hyderabad; scale up DR tasks and OpenSearch |
| Replication lag | Up to RPO worth of recent docs/chats may be missing in DR |

### Security and performance

- SCP limiting all accounts to `ap-south-1` and `ap-south-2`.
- Same IAM roles, KMS keys (multi-Region keys or separate keys per Region) and guardrails in both Regions, deployed by IaC.
- Keep chatty components in the same AZ where possible to reduce cross-AZ data charges; let the load balancer spread users.
- Test failover regularly (game days).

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

For models, query Bedrock itself in each Region (`bedrock.list_foundation_models()`), Topic 10.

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

AWS account secured as in Topic 1 (root MFA, Identity Center admin), AWS CLI v2 with SSO profile `learn`, Python with boto3.

### 2. Console steps

1. Sign in through your access portal. Open **EC2**.
2. Region selector (top right) → **Asia Pacific (Mumbai)**; note `ap-south-1`.
3. EC2 dashboard → **Service health** panel → note zone names and zone IDs.
4. Switch to **Singapore** and see that the console context changes; nothing moves.
5. Open **IAM**: the selector says **Global**.
6. Account menu → **Account** → **AWS Regions**: see Hyderabad listed as disabled by default (opt-in). Don't enable unless needed.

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
| EBS volume can't attach | Volume and instance in different AZs | Snapshot → new volume in correct AZ |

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
RTO 1 hour, RPO 15 minutes for a claims chatbot → warm standby in Hyderabad with S3 replication and DynamoDB global tables.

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

### Production recommendations

- Default to multi-AZ for anything user-facing.
- Decide RTO/RPO with the business *before* designing DR.
- Use IaC so a DR Region can be built identically.
- Restrict Regions with SCPs; enable a multi-Region CloudTrail.
- Test failover regularly; document runbooks.

### Vulnerabilities and prevention

| Risk | Prevention |
|---|---|
| Resources created in unapproved Regions (shadow IT, residency breach) | SCP on `aws:RequestedRegion` |
| Unmonitored Regions used by attackers (e.g. crypto mining) | GuardDuty and CloudTrail in all Regions; deny unused Regions |
| DR Region missing security controls | Same IaC baseline in every Region |

### Performance and scalability

- Keep compute, data and model endpoint in the same Region.
- For chatty services, be aware of cross-AZ latency (small) and cost.
- Check per-Region quotas (Bedrock tokens per minute, GPU instances) before launch.

### Common mistakes

- Single-AZ database behind a multi-AZ app.
- Assuming multi-AZ = DR.
- Forgetting that vector indexes, secrets, KMS keys, ECR images and parameters also need to exist in the DR Region.
- Embedding models differing between Regions.

### Troubleshooting

| Symptom | Check |
|---|---|
| Works in us-east-1, fails in Mumbai | Service/model availability in Mumbai; Region-specific ARNs in policies |
| Unexpected data transfer bill | Cross-AZ/cross-Region traffic, NAT gateway processing |
| Failover didn't happen | Route 53 health check config, TTLs, DR capacity |

### Cost optimisation and fault tolerance

Match DR strategy to real RTO/RPO; use smaller standby capacity; use S3 lifecycle and replication filters to replicate only what's needed.

---

## PART I: Quick Revision

**Important points**

1. Region = geographic area; AZ = isolated data centre group inside a Region; edge location = CDN/DNS site near users.
2. Most services are regional; IAM, Route 53, CloudFront are global; EC2/EBS are zonal.
3. Multi-AZ = high availability; multi-Region = disaster recovery.
4. RTO = downtime limit; RPO = data loss limit.
5. Region choice: compliance → availability (services and models) → latency → cost → DR.
6. Opt-in Regions (post-2019, like Hyderabad) must be enabled.

**Key terminology:** Region, AZ, AZ ID, data centre, edge location, regional edge cache, Local Zone, Wavelength, Outposts, partition, opt-in Region, HA, FT, DR, RTO, RPO, pilot light, warm standby, active/active, cross-Region inference.

**Interview concepts:** the four-way comparison; Region selection; HA vs DR; DR strategies; latency troubleshooting.

**Real-world takeaway:** for an AI app, the model's regional availability and the data residency rules often decide the Region before latency does.

**Common mistakes:** single-AZ dependencies, confusing edge locations with AZs, forgetting to replicate vector indexes and images for DR.

**Production considerations:** multi-AZ by default, SCP Region restrictions, IaC for DR, regular failover tests.

**Next topic:** [Topic 4: Amazon S3](04-amazon-s3.md)

---

### References

- [Regions and Availability Zones](https://aws.amazon.com/about-aws/global-infrastructure/regions_az/)
- [AZ IDs](https://docs.aws.amazon.com/global-infrastructure/latest/regions/az-ids.html)
- [Opt-in Region considerations](https://docs.aws.amazon.com/controltower/latest/userguide/opt-in-region-considerations.html)
- [Disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)
- [Amazon Bedrock cross-Region inference](https://docs.aws.amazon.com/bedrock/latest/userguide/cross-region-inference.html)
- [AWS Local Zones locations](https://aws.amazon.com/about-aws/global-infrastructure/localzones/locations/)
