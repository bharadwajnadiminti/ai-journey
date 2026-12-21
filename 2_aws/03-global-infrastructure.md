# 03 — AWS Global Infrastructure: Regions, Availability Zones and Edge Locations

**Level:** 1 — AWS Core Fundamentals

## A. Topic overview

AWS operates infrastructure in geographic **Regions**, each composed of multiple isolated **Availability Zones (AZs)**. It also uses edge locations and other points of presence to deliver content and network services closer to users.

For AI engineering, infrastructure placement affects latency, data residency, service availability, resilience and cost.

## B. Important concepts

| Component | Meaning | AI application relevance |
|---|---|---|
| Region | Separate geographic AWS area | Choose where services and data reside |
| Availability Zone | Isolated location within a Region | Deploy redundant app and data tiers |
| Edge location | Point of presence used by CloudFront and other services | Cache static content near users |
| Local Zone / Wavelength | Specialised infrastructure extensions | Specific low-latency use cases |

Example Region identifiers include Mumbai `ap-south-1`, Hyderabad `ap-south-2` and Singapore `ap-southeast-1`. Verify current service and model availability: not every AWS service, model or feature is available in every Region.

### Regional design model

```mermaid
flowchart TB
  U[Users] --> CF[CloudFront edge locations]
  CF --> R[AWS Region]
  subgraph R
    subgraph A[Availability Zone A]
      A1[Application tasks]
    end
    subgraph B[Availability Zone B]
      B1[Application tasks]
    end
    A1 --> DB[(Highly available data tier)]
    B1 --> DB
  end
```

CloudFront can cache eligible static assets. Dynamic LLM inference requests normally still travel to the application and model-serving Region; CloudFront does not automatically move model inference closer to the user.

### Region selection checklist

1. Legal, regulatory and contractual data-residency requirements.
2. Availability of the chosen Bedrock model and dependent services.
3. Latency between users, application, vector store and model endpoint.
4. Regional pricing, quotas and capacity.
5. Disaster recovery strategy and cross-Region data-transfer costs.

## C. AI Engineering use case

An Indian enterprise deploys a document assistant for employees. It selects an India Region that supports its required Bedrock model and data services, stores documents there, and deploys stateless API tasks across multiple AZs. CloudFront serves static web assets to distributed users.

If the Region becomes unavailable, multi-AZ alone is insufficient. A second Region and tested recovery plan are needed for Regional disaster recovery.

## D. Integration

- **Bedrock:** confirm model and inference-profile availability in the planned Region.
- **S3:** buckets are created in a Region; replication can support cross-Region recovery.
- **ECS/EC2/Lambda:** deploy redundant compute across AZs where supported.
- **OpenSearch/Aurora:** choose a supported Region/AZ topology.
- **CloudFront:** delivers cacheable content from edge locations.

## E. Interview questions and answers

### Question 1: What is the difference between a Region and an Availability Zone?

**Answer:** A Region is a geographic AWS area. An Availability Zone is an isolated location within a Region. Multi-AZ deployment helps an application tolerate an individual AZ failure when compute, load balancing and data layers are designed for failover.

### Question 2: Why deploy an AI application across multiple AZs?

**Answer:** Multiple AZs reduce dependence on one isolated infrastructure location. A load balancer can route traffic to healthy application instances in another AZ. Stateful dependencies must also support replication or failover.

### Question 3: What are edge locations used for?

**Answer:** Edge locations support services such as CloudFront, which caches and delivers eligible content closer to users. They are useful for static assets and cacheable content, but do not automatically move LLM inference to the edge.

### Question 4: How would you choose a Region for an enterprise RAG application?

**Answer:** Validate data residency, Bedrock model availability, vector-store and database availability, latency, quotas, pricing and disaster recovery needs. Test the complete service chain rather than choosing only by user proximity.

### Question 5: Does multi-AZ protect against a full Regional outage?

**Answer:** No. Multi-AZ addresses failures within a Region. Regional disaster recovery requires a second Region, recoverable data, deployable application infrastructure, traffic failover and regularly tested recovery procedures.

## F. Quick revision

- Region = geographic AWS area.
- AZ = isolated location within a Region.
- Edge location = content/network delivery point.
- Multi-AZ = availability within a Region.
- Multi-Region = disaster recovery across Regions.
- **Takeaway:** select a Region based on compliance and service availability, then design AZ-level resilience.

**Next:** [04 — Amazon S3](04-amazon-s3.md)

## References

- [AWS Global Infrastructure](https://aws.amazon.com/about-aws/global-infrastructure/)
- [AWS Regions and AZs](https://docs.aws.amazon.com/global-infrastructure/latest/regions/aws-regions.html)
- [CloudFront documentation](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Introduction.html)
