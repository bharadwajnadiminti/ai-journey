# 06 — Amazon VPC: Private Networking for AI Applications

![VPC network segmentation](assets/06-amazon-vpc.svg)


**Level:** 1 — AWS Core Fundamentals

## A. Topic overview

Amazon Virtual Private Cloud (VPC) provides a logically isolated network in AWS. You control IP ranges, subnets, route tables, gateways and connectivity to networks and AWS services.

For AI systems, VPC design protects private APIs, databases, vector stores and document-processing workloads.

## B. Important concepts

| Component | Purpose |
|---|---|
| VPC CIDR | Address range assigned to the VPC |
| Subnet | IP range associated with one AZ |
| Public subnet | Has a route to an Internet Gateway |
| Private subnet | Has no direct route to an Internet Gateway |
| Internet Gateway | Internet routing for eligible VPC resources |
| NAT Gateway | Allows private subnet resources to initiate outbound internet connections |
| Route table | Directs traffic to local, gateway or other targets |
| VPC endpoint | Private connectivity to supported AWS services |

A subnet is not public just because it is named "public"; it needs the relevant route to an IGW. A resource also needs suitable addressing and security rules to be reachable.

### Typical VPC layout

```mermaid
flowchart TB
  Internet((Internet)) --> IGW[Internet Gateway]
  subgraph VPC[AI application VPC]
    subgraph PUB[Public subnets across AZs]
      ALB[Application Load Balancer]
      NAT[NAT Gateway]
    end
    subgraph PRIV[Private application subnets]
      APP1[FastAPI task - AZ A]
      APP2[FastAPI task - AZ B]
    end
    subgraph DATA[Private data subnets]
      DB[(Database / vector store)]
    end
    APP1 --> DB
    APP2 --> DB
    PRIV --> NAT
  end
  IGW --> ALB
  NAT --> Internet
```

### VPC endpoints

- **Gateway endpoints:** S3 and DynamoDB.
- **Interface endpoints:** PrivateLink-powered endpoints for supported services, including Bedrock Runtime in supported Regions.

An endpoint provides a private network path. IAM, endpoint policies and service resource policies still determine whether the request is authorised.

## C. AI Engineering use case

A RAG service exposes only an internet-facing load balancer. FastAPI runs in private subnets across two AZs. The vector database is private. The service reaches S3 through a gateway endpoint and Bedrock through a supported interface endpoint.

This reduces public exposure and can avoid NAT processing for traffic routed through suitable endpoints. Confirm endpoint DNS, security groups, route tables and service support.

## D. Integration

- **EC2/ECS:** deploy services in selected subnets.
- **Lambda:** attach to a VPC when it must reach private resources; this does not automatically make every AWS API call private.
- **S3:** use a gateway endpoint for private S3 routing.
- **Bedrock:** use a supported interface endpoint for private runtime connectivity.
- **OpenSearch/RDS:** configure supported VPC deployment and security rules.
- **FastAPI/LangChain:** application code uses standard service SDKs; network configuration determines the route.

## E. Interview questions and answers

### Question 1: What is a VPC?

**Answer:** A VPC is a logically isolated network in AWS where you define CIDR ranges, subnets, routes and network connectivity. It provides the network boundary for application and data resources.

### Question 2: What makes a subnet public or private?

**Answer:** A public subnet has a route to an Internet Gateway. A private subnet does not have a direct IGW route. Public reachability also depends on IP addressing and firewall rules.

### Question 3: What is the difference between an Internet Gateway and a NAT Gateway?

**Answer:** An Internet Gateway enables internet routing for eligible resources in a VPC. A NAT Gateway allows private subnet resources to initiate outbound internet connections without accepting unsolicited inbound connections through that NAT path.

### Question 4: Why use VPC endpoints in a RAG application?

**Answer:** VPC endpoints provide private connectivity to supported AWS services such as S3 and Bedrock Runtime. This can reduce public internet exposure and sometimes NAT cost. IAM and endpoint policies still apply.

### Question 5: How would you design networking for a secure RAG service?

**Answer:** Place the public load balancer in public subnets, application tasks in private subnets across AZs, and the vector store/database in private subnets. Restrict service-to-service traffic with Security Groups and use VPC endpoints for supported AWS APIs. Add NAT only for required outbound internet access.

## F. Quick revision

- VPC = isolated virtual network.
- Subnet = AZ-scoped network segment.
- Public subnet routes to IGW; private subnet does not.
- NAT Gateway supports outbound access from private networks.
- VPC endpoints provide private paths to supported services.
- **Takeaway:** keep AI application and data tiers private; expose only the necessary entry point.

**Next:** [07 — Security Groups](07-security-groups.md)

## References

- [Amazon VPC User Guide](https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html)
- [VPC endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints.html)
- [Bedrock interface endpoints](https://docs.aws.amazon.com/bedrock/latest/userguide/vpc-interface-endpoints.html)

## G. VPC design details for enterprise AI workloads

### 1. Plan CIDR ranges before deploying

Choose non-overlapping address ranges for VPCs, subnets and connected on-premises networks. CIDR overlap makes future peering, Transit Gateway connectivity and VPN routing difficult. Reserve capacity for additional AZs, endpoints and services.

### 2. Place network paths intentionally

| Traffic | Typical path |
|---|---|
| User to API | Internet Gateway → public ALB → private app target |
| Private app to S3 | S3 Gateway Endpoint route |
| Private app to Bedrock | Supported Bedrock Runtime Interface Endpoint |
| Private app to external API | NAT Gateway or approved egress proxy |
| App to private database | Local VPC routing plus Security Group permission |

### 3. Endpoint types

A Gateway Endpoint is configured through route tables and is commonly used for S3 and DynamoDB. An Interface Endpoint creates private network interfaces in selected subnets and uses AWS PrivateLink. Its Security Group must allow the application to connect to the endpoint ENIs.

Use endpoint policies to add restrictions, but remember they do not replace IAM or service resource policies.

### 4. DNS matters

Private endpoint usage often depends on VPC DNS support, DNS hostnames and private DNS configuration. A route can exist while the application still resolves a public address if DNS is not configured as intended.

### 5. Observe network traffic

VPC Flow Logs can help diagnose accepted/rejected traffic at supported network interfaces, subnets or VPC scope. Reachability Analyzer can analyse whether a path is possible based on configuration. These tools complement, rather than replace, application logs and packet-level diagnostics.

### 6. Lambda and private resources

Attach a Lambda function to a VPC when it must reach a private database or internal API. If the function also needs an internet destination, design a NAT or other approved egress path. VPC attachment is not required simply to call every AWS public API.

## H. VPC troubleshooting and common mistakes

- **Private subnet has no internet access:** check route table and NAT Gateway; a private subnet intentionally has no IGW default route.
- **S3 endpoint not used:** verify route table association, endpoint policy and DNS/Region.
- **Bedrock endpoint unreachable:** verify service support, endpoint subnets, endpoint Security Group, private DNS and client Region.
- **VPC peering route fails:** check both sides' routes, Security Groups, NACLs and overlapping CIDRs. Peering is non-transitive.
- **Lambda cannot reach a database:** verify VPC/subnet selection, Lambda Security Group, database inbound rule, routes and DNS.

### Mini scenario: avoid public database exposure

A RAG API needs PostgreSQL and Bedrock. Keep PostgreSQL private and allow its port only from the API Security Group. For Bedrock, use the supported VPC endpoint if private connectivity is required. Users should never connect directly to either dependency.
