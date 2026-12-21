# 07 — AWS Security Groups: Inbound, Outbound and Network Access

![Security Group tier controls](assets/07-security-groups.svg)


**Level:** 1 — AWS Core Fundamentals

## A. Topic overview

A Security Group is a stateful virtual firewall associated with supported network interfaces/resources in a VPC. It controls allowed inbound and outbound traffic using protocol, port and source/destination rules.

For AI Engineers, Security Groups ensure users reach the API through the intended entry point while databases and vector stores accept traffic only from authorised application components.

## B. Important concepts

- **Inbound:** traffic entering the resource/network interface.
- **Outbound:** traffic leaving it.
- **Stateful:** response traffic for an allowed connection is automatically permitted.
- **Rules:** Security Groups support allow rules; they have no explicit deny rule. Traffic not allowed is denied by default.

Example design:

| Security Group | Inbound rule | Source |
|---|---|---|
| ALB-SG | TCP 443 | Approved client networks / internet as required |
| APP-SG | App port, e.g. 8000 | ALB-SG only |
| DB-SG | TCP 443 for OpenSearch HTTPS | APP-SG only |

Use actual listener and target ports. Prefer Security Group references over fixed IPs when supported.

### Security Group vs Network ACL

| Feature | Security Group | Network ACL |
|---|---|---|
| Applied to | Network interface/resource | Subnet |
| Stateful | Yes | No |
| Rules | Allow only | Allow and deny |
| Evaluation | All rules are considered | Ordered rules; first match applies |
| Typical use | Workload-level firewall | Subnet-level control |

## C. AI Engineering use case

```mermaid
flowchart TD
  U[Users] -->|HTTPS 443| ALB[Load Balancer - ALB-SG]
  ALB -->|App port from ALB-SG| APP[FastAPI - APP-SG]
  APP -->|HTTPS 443 from APP-SG| V[(OpenSearch - DB-SG)]
  APP -->|HTTPS through configured endpoint| BR[Bedrock Runtime]
```

OpenSearch should not accept direct public traffic. Its Security Group permits HTTPS only from the application Security Group. Bedrock networking depends on the chosen public or VPC endpoint design; IAM authorises the model operation.

## D. Integration

- **EC2:** attach Security Groups to network interfaces.
- **ALB:** accept client HTTPS and allow target traffic.
- **ECS:** task network interfaces can use task Security Groups.
- **OpenSearch/RDS:** restrict inbound traffic to application tiers.
- **Bedrock VPC endpoint:** endpoint ENIs use a Security Group that allows required client traffic.
- **IAM:** separate from networking; a network connection does not grant AWS API permission.

## E. Interview questions and answers

### Question 1: What is an AWS Security Group?

**Answer:** It is a stateful virtual firewall controlling allowed inbound and outbound network traffic for supported VPC resources. Rules match protocol, port and source or destination.

### Question 2: Are Security Groups stateful or stateless?

**Answer:** Stateful. When a connection is allowed in one direction, response traffic for that connection is automatically allowed without a matching reverse-direction rule.

### Question 3: How do Security Groups differ from Network ACLs?

**Answer:** Security Groups apply to network interfaces/resources and are stateful with allow rules. Network ACLs apply at subnet boundaries, are stateless and support ordered allow and deny rules.

### Question 4: How would you secure OpenSearch for a RAG application?

**Answer:** Keep the domain or collection private where supported, restrict network access to the application tier, use HTTPS and enforce IAM or fine-grained data access controls as appropriate. Network restrictions alone do not provide tenant-level authorisation.

### Question 5: Why reference a Security Group instead of an EC2 IP?

**Answer:** A Security Group reference identifies authorised resources rather than one fixed address. It is more resilient when instances or tasks are replaced and private IPs change, subject to VPC and service support.

## F. Quick revision

- Inbound = incoming; outbound = outgoing.
- Security Groups are stateful and allow-only.
- Network ACLs are stateless and ordered.
- Prefer Security Group references for tier-to-tier access.
- Network permission is not the same as IAM authorisation.
- **Takeaway:** only let the API tier talk to the vector store; do not expose the data tier to users.

**Next:** [08 — AWS Secrets Manager](08-secrets-manager.md)

## References

- [Security Groups for your VPC](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)
- [Network ACLs](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html)

## G. Practical Security Group rules for a three-tier application

A useful default is to make every tier accept traffic only from its immediate upstream dependency.

| Tier | Inbound | Outbound considerations |
|---|---|---|
| Public ALB | TCP 443 from approved client CIDRs | Application target port to APP-SG |
| FastAPI tasks | Application port from ALB-SG | HTTPS to endpoints, database port to DB-SG |
| Vector database | Database/search port from APP-SG | Only service-required egress |
| Interface endpoint ENIs | TCP 443 from APP-SG | Managed by the service endpoint path |

The exact ports depend on the service and configuration. Do not copy a generic port table into production without checking the listener and target group configuration.

### Stateful response traffic

If the ALB opens an allowed connection to the application target, the response packets for that connection are allowed by the stateful Security Group behaviour. You do not need to add a reverse inbound rule merely to permit the response. New outbound connections are different and must match egress rules.

### Security Group references

A database rule can reference APP-SG as the source. This expresses a relationship between tiers rather than a fragile list of individual private IP addresses. It is especially useful when EC2 instances or ECS tasks scale and are replaced.

## H. Troubleshooting and mistakes

1. **Connection timeout:** check route tables, NACLs, both Security Groups and the target listener.
2. **Connection refused:** network path may work, but no application is listening on that port.
3. **HTTP 403 / AccessDenied:** the request reached the service; investigate IAM or service authorisation, not only Security Groups.
4. **ALB target unhealthy:** verify target port, health check path, app bind address and APP-SG inbound source.
5. **VPC endpoint fails:** verify endpoint ENI Security Group accepts traffic from the client tier.

Useful tools: VPC Flow Logs, Reachability Analyzer, load balancer target health, application logs and service-side access logs.

### Mini scenario: distinguish network and IAM failures

A FastAPI task can establish HTTPS connectivity to Bedrock Runtime but receives AccessDenied. The route and Security Group are likely functioning; now verify task role credentials, Bedrock action permissions, model/Region availability and endpoint policy. Do not widen network rules to fix an IAM error.
