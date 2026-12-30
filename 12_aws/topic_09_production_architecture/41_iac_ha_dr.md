# 41: Infrastructure as Code, High Availability and Disaster Recovery

**[Topic 9: Production AI architecture](../README.md#topic-9-production-ai-architecture)** · **Sub-topic 41 of 42** · [All topics](../README.md) · [Exercises for Topic 9](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [40: Authentication, Authorisation and CI/CD for AI Applications](40_auth_cicd_aws.md) · **Next:** [42: Enterprise AI System Design Capstone](42_enterprise_ai_capstone.md)

---

## PART A: Topic Overview

### Three questions that will be asked at some point

**"Can you build the whole thing again for a new customer?"** You remember that you clicked through the console for two weeks. There was a security group that you changed on a Sunday, a permission that you added because of an error, and a setting that somebody else made. Nobody knows all of it any more.

**"What happens if a data centre fails?"** You think about it and realise that both containers are running in the same one.

**"Somebody has deleted the table. How quickly do we get it back?"** You're fairly sure that there are backups. You've never tried to restore one.

If you can only answer these questions with a vague feeling, your system isn't ready for real customers. The good news: all three can be solved with well-known means, and none of them needs magic.

### The three parts of this topic

**Infrastructure as Code (IaC).** You no longer click your AWS setup together but describe it in files. From these, a tool builds everything automatically, as often as you like and always the same.

**High availability (HA).** The system continues to run when a single part fails. A container, a server, an entire data centre.

**Disaster recovery (DR).** Something big has happened: a whole region has failed, or somebody has deleted or encrypted your data. How do you come back, how long does it take, and what's lost?

The three belong together. Without IaC, disaster recovery is a hope, because you'd have to click everything together again from memory while customers are waiting.

### What you'll be able to do afterwards

You'll be able to describe an AI application with the AWS CDK in Python, test it and roll it out in two versions. You'll know how to distribute an application over several data centres, and which parts of an AI system need special attention. And you'll be able to choose a recovery strategy that fits the business, with numbers for time, data loss and costs.

---

## PART B: Important Concepts, Explained One at a Time

### 1. Why clicking doesn't work in the long run

The console is great for learning. You see what there is, and try things out. For production, it has four problems.

**You can't repeat it.** Building it a second time in exactly the same way is practically impossible.

**You can't see what has changed.** Yesterday it worked, and today it doesn't. Who changed what?

**Nobody can check it.** Code is looked at by a colleague before it goes live. A click isn't.

**Development and production drift apart.** The test passes, and production fails, because a setting is different there.

With Infrastructure as Code, everything is in your repository. You can compare versions, have changes reviewed, go back, and build the whole system in another account in half an hour.

### 2. Describing the goal instead of the steps

There are two ways of giving instructions to a computer. The first describes the **steps**: "Create a bucket. Then switch on versioning." If you run this twice, the second time gives an error, because the bucket already exists.

The second describes the **goal**: "There should be a bucket with versioning." The tool looks at what's there, compares it with your description, and does only what's missing. If you run it ten times, nothing happens nine times. That's how IaC tools work.

To do this, the tool has to remember what it has already built. This memory is called the **state**. It connects "Documents" in your code with the real bucket `ask-docs-documents-8f3k`.

### 3. CloudFormation, CDK and Terraform

You'll come across three tools.

**CloudFormation** is the basis at AWS. You write a template in YAML or JSON. AWS manages the state for you. A group of resources that belong together is called a **stack**. If something goes wrong during an update, CloudFormation automatically goes back to the previous state. The templates quickly become long, though.

**AWS CDK** lets you describe the infrastructure in Python. The CDK turns this into a CloudFormation template. The great advantage is that sensible defaults are built in. One line `Vpc(...)` creates subnets, route tables, and gateways. The example in this topic is 84 lines of Python and becomes a template with more than 900 lines.

**Terraform** comes from HashiCorp and isn't tied to AWS. It also manages other clouds, GitHub, or monitoring tools. It's written in its own language and is very widespread in companies. You have to store the state yourself, usually in an S3 bucket.

| | CloudFormation | CDK | Terraform |
|---|---|---|---|
| Language | YAML or JSON | Python, TypeScript and others | HCL, its own language |
| State | Managed by AWS | Managed by AWS | You store it, for example in S3 |
| Other clouds | No | No | Yes |
| Good for | Understanding what happens underneath | Teams that write Python anyway | Companies with several clouds or an existing Terraform setup |

For you as an AI Engineer, the CDK is the easiest way in, because you already know Python. But also learn to **read** Terraform. In job interviews and in companies, you'll meet it often.

### 4. Look before you change

Before every change, the tool shows you what it intends to do: `cdk diff` or `terraform plan`. **Read this output.** There's one word in it that you should always look for: **replacement**.

Some properties can't be changed later, such as the partition key of a table or the name of a database. If you change them in the code, the tool deletes the old resource and creates a new one. With a container, that doesn't matter. With a database, your data is gone.

That's why you protect everything that contains data in several ways: with a **removal policy** of `RETAIN` ("keep it, even if the stack is deleted"), with **deletion protection** on the database itself, and with a separate stack for data that hardly ever changes.

### 5. Drift: when reality differs from the code

At 3 o'clock in the morning, something's broken. Somebody quickly opens a port in the console, and it works again. The next day, nobody thinks about it any more. The code says one thing, and reality is another. This is called **drift**.

At the next deployment, one of two things happens: the tool overwrites the emergency fix, and the problem is back. Or the open port remains for years, and nobody knows about it.

CloudFormation and Terraform can show drift. Have it checked once a day. And make it a rule: anybody who changes something by hand in an emergency writes it into the code on the same day.

```mermaid
flowchart LR
    C["code: port 443"] --> D{"the same?"}
    R["reality: 443 and 22,<br/>opened by hand at night"] --> D
    D -->|"no: drift"| A["either write it into the code,<br/>or let the code correct it"]
```

**How to read this diagram**

On the left are two descriptions of the same system, and they're compared.

1. **The code** says: only port 443 is open.
2. **The reality:** 443 and 22. Somebody opened port 22 by hand at night, during an emergency, and forgot it.
3. **The same? No.** This difference is called **drift**.
4. Now there are two ways. If the change was right, write it into the code. If it was only meant for the emergency, let the code correct the reality.

Doing nothing is the worst choice. At the next deployment, the emergency fix might be overwritten by surprise, or port 22 stays open for years without anybody knowing.

**Remember:** let the comparison run automatically once a day. And have a rule: whoever changes something by hand writes it into the code on the same day.

### 6. High availability: no single point may bring everything down

Go through your architecture and ask about every box: **what happens if this one is gone?** If the answer is "Then nothing works any more", you've found a **single point of failure**.

The most important means against this on AWS are the **Availability Zones**. You know them from [6: Amazon VPC](../topic_02_storage_compute_network/06_amazon_vpc.md). A region such as Mumbai consists of three of them, and each is made up of one or more data centres with their own power supply and network. If one fails, the others continue to run.

So distribute everything over at least two, better three zones: containers, load balancers, databases, and also the **NAT gateways**. The last one gets forgotten often. If all containers in three zones go to the internet through a single NAT gateway in zone A, then zone A is still a single point of failure.

Many services already do this by themselves: S3, DynamoDB, Lambda, SQS and Bedrock distribute themselves over several zones. That's one of the best reasons for using them.

### 7. Calculate with a reserve

You need 4 containers for your load and distribute them over 2 zones, so 2 and 2. One zone fails. Now 2 containers are carrying the load of 4. They become overloaded and fail as well. The failure of one zone has brought down everything.

"But new ones will be started automatically!" Yes, in a few minutes. And in this moment, all the other customers in the zone want new capacity too.

So have the reserve **already running**. With 3 zones and a need for 4, you run 2 in each, so 6. If one fails, 4 remain. This is called **static stability**: the system survives the failure without having to do anything. Three zones are cheaper for this than two, by the way: you need 50 percent extra instead of 100.

### 8. Two numbers decide about disaster recovery

Now it's about the big cases. You don't start with technology here but with two questions to the business:

**How long may we be down?** This is the **RTO**, the Recovery Time Objective. For example: "After 4 hours, we have to be back."

**How much data may we lose?** This is the **RPO**, the Recovery Point Objective. It's measured in time: "At most the last 15 minutes."

Everyone will say "Zero and zero!" at first. Then you state the price. For most systems, it then turns out that a few hours are bearable after all. An internal assistant for documents may be down for a day. An assistant that answers emergency calls may not.

### 9. The four strategies

AWS describes four levels. From top to bottom, they get faster and more expensive.

**1. Backup and restore.** You regularly copy your data to another region. In an emergency, you build the infrastructure there with IaC and restore the data. RPO: hours. RTO: up to a day. Cost: almost only storage.

**2. Pilot light.** The data is constantly copied to the second region, and the databases are running there. The containers aren't running yet but are prepared. RPO: minutes. RTO: tens of minutes.

**3. Warm standby.** A small version of the entire system is constantly running in the second region. In an emergency, you scale it up. RPO: seconds. RTO: minutes.

**4. Active-active.** Both regions constantly serve customers. If one fails, the other takes over everything. RPO and RTO close to zero. Cost: at least double, and the technology is considerably more complicated, because data can be changed in two places at the same time.

Choose the **cheapest** one that fulfils the requirement and not the most impressive one. For most AI applications, level 1 or 2 is enough.

### 10. A copy isn't a backup

This is a widespread and expensive mistake. "Our data is replicated in three zones and in a second region. We don't need a backup."

But what if somebody deletes the table by mistake? Or a bug in your code overwrites all entries? The replication copies this too, faithfully and within a second, to all places.

So you need both: **replication** against the failure of a location, and **backups** against errors and attacks. A backup is a state from the past that you can return to. DynamoDB, for example, has point-in-time recovery: you can go back to any second of the last 35 days.

For protection against attackers, there's one more step. Somebody who takes over your account will delete the backups first. With **Vault Lock** in AWS Backup, backups can't be deleted before their time is up, not even by an administrator. And they're best kept in a separate account.

```text
14:00   somebody deletes the documents by mistake

copy in a second Region      deleted there too, seconds later
backup from 13:00            still has everything
```

**How to read this diagram**

At 14:00, somebody deletes the documents by mistake. There were two kinds of protection. Look at what each is worth now.

1. **The copy in a second Region:** it's always up to date. That's its job. So it copies the deletion too, within seconds. The documents are gone there as well.
2. **The backup from 13:00:** it's a picture of the past. It knows nothing about the deletion, and everything is still in it. You lose at most one hour.

So the two protect against different things. The copy helps when a **place** fails: a zone or a Region. The backup helps when the **content** is wrong: deleted, overwritten, or encrypted by an attacker.

You need both. And try out once whether you can really restore the backup. A backup that nobody has ever restored is only a hope.

### 11. A backup that has never been tested isn't one

You only know whether a backup works when you've restored it. In reality, there are always surprises: the key for decryption is missing, the restore takes 9 hours instead of 1, or a new table has a different name and no application knows about it.

So practise it. Automatically every week for the data, and twice a year as a real exercise with the whole team: "Region Mumbai is gone. Go!" Measure how long it takes. This number is your real RTO. The one in the document is only a wish.

### 12. What's special about AI systems

An AI application has some parts that don't appear in classic instructions.

**The search index.** Is it worth backing up? In principle, you can rebuild it from the original documents. But calculate the time: 2 million passages, each of which has to be turned into an embedding again. With a limited quota, this can take **days** and cost hundreds of dollars. So save the finished embeddings to S3 as well. Then a rebuild only takes hours. Also note the model used for it, because embeddings from a different model don't fit.

**The model in the other region.** Not every model is available in every region. And your **quota** in the second region is at the default value as long as you haven't requested an increase. An emergency plan without a quota is worthless. Cross-region inference profiles ([36: Cost and resilience](../topic_08_monitoring_and_security/36_cost_resilience.md)) help here, because they distribute the calls over several regions.

**Data protection.** Is the data allowed to leave the country? If not, the second region has to be in the same country. In India, that's Hyderabad in addition to Mumbai.

**Prompts, test sets and settings.** They're in the repository and thus already saved. This is one more reason for keeping them there.

**Fine-tuned models.** The weights are in S3. Copy them. A new training would take days and wouldn't give exactly the same result.

### 13. Going back is harder than going over

The switch to the second region has worked. After six hours, the first is back. Now what?

In these six hours, new data has been created, but only in the second region. If you simply switch back, it's missing. So first, the data has to be copied back, then checked, and then you switch over in a controlled way, preferably at night and without hurry. This is called **failback**, and it belongs in the plan just like the way there. Many teams have never thought about it.

### 14. Who presses the button?

Should the switch happen automatically? It sounds tempting. But automatic systems also react to false alarms: a short disturbance, a wrong measurement, and your whole system moves, with all the risks.

Within a region, everything should happen automatically: containers, zones, database. The switch to **another region** is usually decided by a person. But everything after that decision should be **one** button and not a document with 40 steps. AWS offers **Region switch** in the Application Recovery Controller for this. There, you define the steps as a plan, and it's executed from the healthy region.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: One description, several environments

```mermaid
flowchart LR
    C[Your Python code<br/>ask_docs_stack.py] --> T[Tests<br/>data protected? permissions narrow?]
    T --> S[CDK creates<br/>a template]
    S --> D[cdk diff<br/>what will change?]
    D --> CF[CloudFormation]
    CF --> E1[Development account<br/>1 container, 2 zones]
    CF --> E2[Production account<br/>3 containers, 3 zones]
    CF -. "in an emergency" .-> E3[Second region]
```

**How to read this diagram**

Follow your code from left to right.

1. `ask_docs_stack.py` describes the whole system in Python.
2. **Tests** check the description: are the data protected against deletion? Are the permissions narrow? Nothing has been created yet.
3. CDK turns it into a template.
4. **`cdk diff`** shows what would change. Read this before you say yes, above all the lines with "destroy" or "replace".
5. **CloudFormation** creates everything.
6. The same code creates two environments: a small one for development and a large one for production. Only a few settings differ. That's why they fit together, and "it worked in the test" really means something.

**The dotted arrow** is the point where infrastructure as code becomes disaster recovery. The second Region is just one more environment that you can create from the same description. Without the code, you'd have to remember every click.

Official reference: [Best practices for the AWS CDK](https://docs.aws.amazon.com/cdk/v2/guide/best-practices.html)

### Diagram 2: The four recovery strategies

```mermaid
flowchart LR
    A["Backup and restore<br/>Loss: hours<br/>Back in: up to a day<br/>Cost: low"] --> B["Pilot light<br/>Loss: minutes<br/>Back in: tens of minutes<br/>Cost: moderate"]
    B --> C["Warm standby<br/>Loss: seconds<br/>Back in: minutes<br/>Cost: high"]
    C --> D["Active-active<br/>Loss: almost none<br/>Back in: almost immediately<br/>Cost: very high"]
```

**How to read this diagram**

Four strategies, from cheap to expensive. In each box are three values: how much data is lost, how long you're away, and what it costs.

1. **Backup and restore:** only the backups are in the second Region. Everything else has to be built first.
2. **Pilot light:** the data are up to date there, and the servers are prepared but switched off.
3. **Warm standby:** a small version is always running and only has to grow.
4. **Active-active:** both Regions work all the time.

Every step to the right buys time with money. Start on the left and only go to the right if the business really needs it and is willing to pay for it.

You don't have to choose one strategy for everything. Different parts of the same system may be at different levels: the login at warm standby, because without it nothing works, and the evaluation of old conversations at backup and restore.

Official reference: [Use defined recovery strategies to meet the recovery objectives](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13-bp02.html)

---

## PART D: AI Engineering Use Case

### The business problem

An insurance company has an assistant that helps 600 employees with claims. It was built in the console by one person who has since left. Then three things happened within one month.

A new colleague wanted to clean up and deleted a table called `conv-test-2`. It was the production table for conversations. The name was a relic from the early days. There was no backup.

Then an Availability Zone had a disturbance for 50 minutes. Two of the three containers were there, and so was the only NAT gateway. The assistant was completely down, although one container was still running.

Finally, the supervisory authority asked for the emergency plan. There was none.

### Building it, decision by decision

**Decision 1: Everything as code, but step by step.** The team didn't rebuild everything at once. New things were created with the CDK straight away. The existing ones were adopted one after the other, with CloudFormation's import function. It took seven weeks alongside the normal work.

**Decision 2: Names that say what they are, and no write access to the console.** Production is in a separate account. People can look at everything there but not change anything. Changes only go through the pipeline. For emergencies, there's a separate access that triggers an alarm.

**Decision 3: Three zones, three NAT gateways, a reserve that's already running.** This increased the monthly costs by about 15 percent. The alternative would have been the next complete failure.

**Decision 4: Different goals for different parts.** Together with the specialist department, they made this table:

| Part | May be down | May be lost | Strategy |
|---|---|---|---|
| Claims documents | 4 hours | Nothing | Copies in the second region, versioning |
| Conversations | 4 hours | 15 minutes | Global table and point-in-time recovery |
| Search index | 4 hours | 1 day | Embeddings saved in S3, rebuild |
| The application | 4 hours | Not applicable | IaC, images copied to the second region |
| Evaluations | 1 week | 1 day | Only backup |

**Decision 5: An exercise twice a year.** The first took 11 hours instead of the planned 4. The most time was lost by something nobody had thought of: the Bedrock quota in the second region was so small that only 5 percent of the employees could work. The second exercise took 3 hours and 10 minutes.

### What can go wrong

- **The plan is in the system that has failed.** Keep the instructions in a second place.
- **Secrets are missing in the second region.** Secrets Manager can replicate them, but you have to switch it on.
- **The images are missing.** ECR can copy them automatically to another region. That also has to be switched on.
- **A `cdk destroy` in the wrong account.** That's why separate accounts, termination protection and `RETAIN`.

---

## PART E: Integration with AI Engineering Technologies

### An AI application with the CDK in Python

This is a complete setup: storage for documents, a table for conversations, a network, and the FastAPI application behind a load balancer.

```python
# ask_docs_stack.py
from dataclasses import dataclass

from aws_cdk import CfnOutput, Duration, RemovalPolicy, Stack
from aws_cdk import aws_dynamodb as dynamodb
from aws_cdk import aws_ec2 as ec2
from aws_cdk import aws_ecr as ecr
from aws_cdk import aws_ecs as ecs
from aws_cdk import aws_ecs_patterns as patterns
from aws_cdk import aws_iam as iam
from aws_cdk import aws_s3 as s3
from constructs import Construct


@dataclass(frozen=True)
class Settings:
    name: str
    containers: int
    zones: int
    nat_gateways: int
    keep_data: bool


DEV = Settings("dev", containers=1, zones=2, nat_gateways=1, keep_data=False)
PROD = Settings("prod", containers=3, zones=3, nat_gateways=3, keep_data=True)


class AskDocsStack(Stack):
    def __init__(self, scope: Construct, settings: Settings, image_tag: str, model_arns: list[str], **kwargs):
        super().__init__(
            scope, f"ask-docs-{settings.name}", termination_protection=settings.keep_data, **kwargs
        )
        keep = RemovalPolicy.RETAIN if settings.keep_data else RemovalPolicy.DESTROY

        documents = s3.Bucket(
            self, "Documents",
            versioned=True,
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            enforce_ssl=True,
            removal_policy=keep,
        )
        conversations = dynamodb.TableV2(
            self, "Conversations",
            partition_key=dynamodb.Attribute(name="PK", type=dynamodb.AttributeType.STRING),
            sort_key=dynamodb.Attribute(name="SK", type=dynamodb.AttributeType.STRING),
            point_in_time_recovery_specification=dynamodb.PointInTimeRecoverySpecification(
                point_in_time_recovery_enabled=True
            ),
            deletion_protection=settings.keep_data,
            removal_policy=keep,
        )

        vpc = ec2.Vpc(self, "Network", max_azs=settings.zones, nat_gateways=settings.nat_gateways)
        service = patterns.ApplicationLoadBalancedFargateService(
            self, "Api",
            vpc=vpc,
            cpu=512,
            memory_limit_mib=1024,
            desired_count=settings.containers,
            min_healthy_percent=100,
            circuit_breaker=ecs.DeploymentCircuitBreaker(rollback=True),
            task_image_options=patterns.ApplicationLoadBalancedTaskImageOptions(
                image=ecs.ContainerImage.from_ecr_repository(
                    ecr.Repository.from_repository_name(self, "Images", "ask-docs"), image_tag
                ),
                container_port=8000,
                environment={
                    "DOCUMENTS_BUCKET": documents.bucket_name,
                    "CHECKPOINT_TABLE": conversations.table_name,
                },
            ),
        )
        service.target_group.configure_health_check(path="/health", interval=Duration.seconds(15))

        role = service.task_definition.task_role
        documents.grant_read(role)
        conversations.grant_read_write_data(role)
        role.add_to_principal_policy(
            iam.PolicyStatement(
                actions=["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
                resources=model_arns,
            )
        )
        CfnOutput(self, "Address", value=service.load_balancer.load_balancer_dns_name)
```

Let's go through the most important ideas:

**`Settings`** contains only what differs between development and production: number of containers, zones, NAT gateways, and whether the data must be kept. Everything else is guaranteed to be the same. Keep this list short. Every additional difference is a possible "but it worked in the test".

**`keep_data`** controls three protections at the same time: the stack can't be deleted (`termination_protection`), the table can't be deleted (`deletion_protection`), and even if a resource disappears from the code, it remains in AWS (`RETAIN`).

**`ApplicationLoadBalancedFargateService`** is an example of the power of the CDK. This one building block creates the load balancer, target group, listener, security groups, the ECS service, task definition, log group and roles, and connects them with each other. You built all of this by hand in [27: ECS and Fargate](../topic_06_containers_on_aws/27_ecs_fargate.md) and [29: Load balancing and scaling](../topic_06_containers_on_aws/29_load_balancing_scaling.md). Now you know what's behind it, and that's exactly why you can use the shortcut.

**`documents.grant_read(role)`** creates a matching IAM policy with exactly the necessary permissions, only for this bucket. It's shorter than writing it by hand and more precise than most hand-written ones.

**Bedrock** has no such shortcut here, so we write the permission ourselves. It's limited to the models that we pass in.

What's missing for real production is HTTPS. For this, you add a domain and a certificate ([29: Load balancing and scaling](../topic_06_containers_on_aws/29_load_balancing_scaling.md)). Without it, the address can only be reached via unencrypted HTTP, and that's only acceptable for trying things out.

The application itself is then very short:

```python
# app.py
import aws_cdk as cdk

from ask_docs_stack import DEV, PROD, AskDocsStack

app = cdk.App()
image_tag = app.node.try_get_context("image_tag") or "1.0.0"
MODEL = "anthropic.claude-haiku-5-5"
model_arns = [
    "arn:aws:bedrock:ap-south-1:*:inference-profile/in." + MODEL,      # the profile that you call
    "arn:aws:bedrock:ap-south-1::foundation-model/" + MODEL,           # and the model in both Indian Regions
    "arn:aws:bedrock:ap-south-2::foundation-model/" + MODEL,
]

AskDocsStack(
    app, DEV, image_tag, model_arns,
    env=cdk.Environment(account="111111111111", region="ap-south-1"),
)
AskDocsStack(
    app, PROD, image_tag, model_arns,
    env=cdk.Environment(account="222222222222", region="ap-south-1"),
)
app.synth()
```

Two accounts, the same code. The number of the image comes from the pipeline: `cdk deploy ask-docs-prod -c image_tag=1.4.2`.

### Testing infrastructure

Because it's Python, you can test it like any other code. The tests look at the finished template without creating anything in AWS:

```python
# test_stack.py
import json

import aws_cdk as cdk
from aws_cdk.assertions import Match, Template

from ask_docs_stack import DEV, PROD, AskDocsStack

ENV = cdk.Environment(account="111111111111", region="ap-south-1")
MODEL = "arn:aws:bedrock:ap-south-1::foundation-model/test"


def template(settings) -> Template:
    return Template.from_stack(AskDocsStack(cdk.App(), settings, "1.0.0", [MODEL], env=ENV))


def test_production_keeps_its_data():
    prod = template(PROD)
    prod.has_resource("AWS::S3::Bucket", {"DeletionPolicy": "Retain"})
    prod.has_resource("AWS::DynamoDB::GlobalTable", {"DeletionPolicy": "Retain"})


def test_table_can_be_restored():
    template(PROD).has_resource_properties("AWS::DynamoDB::GlobalTable", {
        "Replicas": [Match.object_like({
            "PointInTimeRecoverySpecification": {"PointInTimeRecoveryEnabled": True},
            "DeletionProtectionEnabled": True,
        })]
    })


def test_production_has_enough_containers():
    template(PROD).has_resource_properties("AWS::ECS::Service", {"DesiredCount": 3})


def test_no_permission_for_all_models():
    policies = template(DEV).find_resources("AWS::IAM::Policy")
    for policy in policies.values():
        for statement in policy["Properties"]["PolicyDocument"]["Statement"]:
            if "bedrock" in json.dumps(statement["Action"]):
                assert statement["Resource"] == MODEL
```

All four tests pass in 9 seconds. They secure decisions that would otherwise be lost at some point. If somebody changes `RETAIN` to `DESTROY` in two years "because the stack couldn't be deleted", the first test fails. And the last one prevents somebody from allowing all models with `*`.

Don't test every line. Test what would be **expensive** if it were wrong: data protection, permissions, publicly accessible things.

### The same idea in Terraform

So that you recognise it when you see it. This is the bucket and the table, with the state in S3:

```hcl
terraform {
  required_version = ">= 1.11"
  backend "s3" {
    bucket       = "my-company-terraform-state"
    key          = "ask-docs/prod/terraform.tfstate"
    region       = "ap-south-1"
    encrypt      = true
    use_lockfile = true
  }
}

resource "aws_s3_bucket" "documents" {
  bucket_prefix = "ask-docs-documents-"
  lifecycle {
    prevent_destroy = true
  }
}

resource "aws_dynamodb_table" "conversations" {
  name                        = "ask-docs-conversations"
  billing_mode                = "PAY_PER_REQUEST"
  hash_key                    = "PK"
  range_key                   = "SK"
  deletion_protection_enabled = true

  attribute {
    name = "PK"
    type = "S"
  }
  attribute {
    name = "SK"
    type = "S"
  }
  point_in_time_recovery {
    enabled = true
  }
}
```

`use_lockfile = true` ensures that two people don't change something at the same time. Older instructions use a DynamoDB table for this. This is deprecated, and new projects don't need it any more. The state can contain passwords in plain text. So encrypt the bucket, switch on versioning, and limit who has access.

### A restore that tests itself

This program restores a table to a copy, checks whether certain entries are there, measures the time, and cleans up afterwards:

```python
# restore_test.py
import sys
import time

import boto3

dynamodb = boto3.client("dynamodb")


def restore_and_check(table: str, sample_keys: list[dict]) -> float:
    """Restores a table into a copy, checks it, deletes the copy and returns the minutes needed."""
    copy = f"{table}-restore-test"
    start = time.monotonic()
    dynamodb.restore_table_to_point_in_time(
        SourceTableName=table, TargetTableName=copy, UseLatestRestorableTime=True
    )
    try:
        dynamodb.get_waiter("table_exists").wait(
            TableName=copy, WaiterConfig={"Delay": 30, "MaxAttempts": 240}
        )
        minutes = (time.monotonic() - start) / 60
        for key in sample_keys:
            if "Item" not in dynamodb.get_item(TableName=copy, Key=key):
                raise RuntimeError(f"Missing after the restore: {key}")
        return minutes
    finally:
        dynamodb.get_waiter("table_exists").wait(TableName=copy)
        dynamodb.delete_table(TableName=copy)


if __name__ == "__main__":
    keys = [{"PK": {"S": "restore-check"}, "SK": {"S": "1"}}]
    print(f"Restored in {restore_and_check(sys.argv[1], keys):.1f} minutes")
```

The entry `restore-check` is a small marker that you write into the table once. If it's missing in the copy, something's wrong.

The `finally` block deletes the copy even if the check fails. Otherwise, a forgotten copy would cost money every month. Let this run weekly, for example with EventBridge and an ECS task, and send the number of minutes to CloudWatch as a metric. Then you'll see whether your restore gets slower as the data grows. AWS Backup also has a finished function for this, called **restore testing**, for many types of resources.

### LangChain and LangGraph

Both hold no state of their own if you've followed [38: Scalable LLM apps and agents](38_scalable_llm_agents.md): the checkpoints are in DynamoDB. If this table is a **global table**, conversations continue in the second region at the point where they stopped. Only the last second may be missing. This makes idempotent tools important once again: an agent that repeats its last step in the second region mustn't make a second booking.

---

## PART F: Practical Implementation

> **Cost warning:** This stack costs money as long as it exists. A load balancer costs about 18 dollars per month, a NAT gateway about 35 to 45 dollars plus data, and a container with half a processor about 15 to 20 dollars. The development version comes to about 70 to 80 dollars per month, or 2 to 3 dollars per day. Delete it on the same day. Production with three NAT gateways costs considerably more.

### Step 1: Prepare the CDK

The CDK needs Node.js, even if you write Python:

```shell
npm install -g aws-cdk
python -m venv .venv
```

Then activate the environment and tell the CDK which profile it should use. This is one of the few places where the commands differ:

**Windows (PowerShell):**

```powershell
.venv\Scripts\Activate.ps1
$env:AWS_PROFILE = "learn"
$env:AWS_DEFAULT_REGION = "ap-south-1"
```

**Mac and Linux:**

```bash
source .venv/bin/activate
export AWS_PROFILE=learn
export AWS_DEFAULT_REGION=ap-south-1
```

```shell
pip install aws-cdk-lib constructs pytest boto3
```

Create a file called `cdk.json`. It tells the CDK how to start your program:

```json
{"app": "python app.py"}
```

Then prepare the account once. This creates a bucket and roles that the CDK needs for its work:

```shell
cdk bootstrap aws://YOUR_ACCOUNT_ID/ap-south-1
```

Replace the invented account numbers in `app.py` with your own. For learning, you can use the same number for both, or leave out `PROD`.

### Step 2: Look at it before it gets real

```shell
pytest -q
cdk synth ask-docs-dev > template.yaml
cdk diff ask-docs-dev
```

Open `template.yaml` and find the load balancer. It's worth looking through it once. After that, you'll appreciate the 84 lines of Python even more.

At the first run, the CDK asks AWS which zones exist in your region and remembers this in `cdk.context.json`. Add this file to the repository, so that everybody gets the same result.

### Step 3: Build

The image `ask-docs:1.0.0` must already be in ECR ([sub-topic 26](../topic_06_containers_on_aws/26_docker_ecr.md)).

```shell
cdk deploy ask-docs-dev
```

The CDK shows all new permissions and asks for your approval. Read them. After about 5 minutes, the address appears.

For quick attempts during development, CloudFormation has an **express mode** (`cdk deploy --express`). It reports completion as soon as the settings have been applied and doesn't wait until everything is really ready. It's practical when trying things out, but in production you want to know whether it's running.

### Step 4: Cause drift on purpose

Change something in the console, such as the number of days for the log group. Then:

```shell
cdk drift ask-docs-dev
```

You'll see the difference between the code and reality. Then run `cdk deploy` once more and observe: a normal deployment only compares your new template with the **last template** and not with reality. If the template is the same, the manual change remains. That surprises many people. For cases like this, there's `cdk deploy ask-docs-dev --revert-drift`. It uses a drift-aware change set from CloudFormation, which brings reality back in line with the template.

### Step 5: Replacement, the dangerous word

Change `name="PK"` to `name="id"` for the table in the code and run only this:

```shell
cdk diff ask-docs-dev
```

In the output, you'll find a note that the table would be **replaced**. Now you know what this looks like. Undo the change.

### Step 6: Let a container die

```shell
aws ecs list-clusters --query "clusterArns[?contains(@, 'ask-docs-dev')] | [0]" --output text --profile learn
aws ecs list-tasks --cluster YOUR_CLUSTER --query "taskArns[0]" --output text --profile learn
aws ecs stop-task --cluster YOUR_CLUSTER --task YOUR_TASK_ARN --reason "Exercise" --profile learn
```

The first command shows your cluster, the second one a running container (AWS calls it a task), and the third one stops it. Copy the answers into the next command each time.

At the same time, let a loop call `/health` once a second. With one container, you'll see a gap of about a minute. With two, you'll see none, or only a single error. This is the difference that high availability makes, and you'll remember it better after seeing it once.

### Step 7: Restore a table

First find out the name of the table:

```shell
aws cloudformation describe-stack-resources --stack-name ask-docs-dev --query "StackResources[?ResourceType=='AWS::DynamoDB::GlobalTable'].PhysicalResourceId" --output text --profile learn
```

Create a file called `item.json` with one entry that you want to find again later:

```json
{"PK": {"S": "restore-check"}, "SK": {"S": "1"}}
```

```shell
aws dynamodb put-item --table-name YOUR_TABLE --item file://item.json --profile learn
```

Now wait 6 minutes, and then start the restore:

```shell
python restore_test.py YOUR_TABLE
```

The latest possible point in time is usually about 5 minutes ago, which is why we wait. Write down the time it takes. Important for the emergency: a restore **always** creates a new table. Your application has to be told the new name, and settings such as TTL, alarms and automatic scaling have to be made again.

### Step 8: Copies in the second region

These are the switches for a pilot light. Turn them on only if you really need them, because they cost storage and data transfer:

| What | How |
|---|---|
| Documents in S3 | Cross-Region Replication, with versioning on both sides |
| DynamoDB | Global table, with a replica in the second region |
| Aurora PostgreSQL | Aurora Global Database, usually less than a second behind |
| Container images | ECR replication |
| Secrets | Replica in Secrets Manager |
| KMS keys | Multi-Region keys, otherwise nothing can be decrypted there |
| Search index | Save embeddings to S3, replicate, build the index there |
| Model | Check availability, **request the quota** |

For OpenSearch Serverless, AWS automatically makes hourly snapshots. But these can only be restored to the **same** collection. So they help against deleted data but not against the failure of a region.

### Step 9: Errors you will see and what they mean

| Error | What it means | What to do |
|---|---|---|
| `This stack uses assets, so the toolkit stack must be deployed` | The account hasn't been prepared | `cdk bootstrap` |
| `UPDATE_ROLLBACK_COMPLETE` | The update failed, and the old state is active again | Look at the first red event in the list, not the last |
| `ROLLBACK_COMPLETE` after the first attempt | The stack is empty and can't be used any more | Delete it and create it again |
| `Resource already exists` | A fixed name is already taken | Don't give names yourself, let the CDK do it |
| `Export cannot be deleted as it is in use` | Another stack depends on it | First change the other stack |
| Deployment hangs for a long time at the ECS service | The container doesn't become healthy | Look at the container's logs, `/health` |
| Terraform: `Error acquiring the state lock` | Somebody else is currently working, or a run was aborted | Ask first. Only then `force-unlock` |

### Step 10: Cleanup

```shell
cdk destroy ask-docs-dev
```

With the development version, the table and bucket are deleted as well. If there are still files in the bucket, deleting fails. Empty it first. For production, this wouldn't work, and that's intentional.

### Development versus production

| | Development | Production |
|---|---|---|
| Code | The same | The same |
| Account | Its own | Its own |
| Zones and NAT gateways | 2 and 1 | 3 and 3 |
| Containers | 1 | At least 1 per zone, with a reserve |
| Data when deleting | Gets deleted | Stays, with multiple protection |
| Who deploys | You, from your computer | Only the pipeline |
| Backups | Point-in-time recovery | Additionally copies in a separate account with a lock |

---

## PART G: Interview Preparation

**Question 1: Why Infrastructure as Code, and which tool would you use?**

**Answer:**
Because infrastructure then has the same advantages as code: it can be repeated, has a history, gets reviewed and can be tested. Development and production come from the same description, and in an emergency, I can build everything again. In an AWS team that writes Python, I'd use the CDK, because it brings good defaults and can be tested. If the company uses several clouds or already has Terraform, I'd use Terraform. The habit of having no manual changes in production is more important than the tool.

**Why:**
The interviewer wants reasons and not a religious war about tools.

**Real-world example:**
A team had to build a second environment for a large customer. With IaC, it took one afternoon. The first one had taken two weeks to click together.

**Possible follow-up question:**
What do you look for in the output of a plan or diff?

**Follow-up answer:**
First for deletions and replacements, especially for databases and storage. Then for changes to permissions and security groups. If there's something in it that I didn't intend, I stop. For resources with data, I also have deletion protection and `RETAIN`, in case I overlook something.

---

**Question 2: What's the difference between high availability and disaster recovery?**

**Answer:**
High availability means that the system continues to run without interruption if a part fails, usually by distributing it over several Availability Zones. It works automatically. Disaster recovery is about big events: the failure of a region, deleted or encrypted data. There, I plan how to come back, how long it takes (RTO), and how much is lost (RPO). High availability doesn't protect against deleted data, because the deletion is copied everywhere.

**Why:**
The two terms are often confused. The last sentence shows that you've understood the difference.

**Real-world example:**
A database ran in three zones. A faulty script overwrote a column, immediately and in all three. Only a point-in-time backup helped.

**Possible follow-up question:**
How do you determine RTO and RPO?

**Follow-up answer:**
Not on my own, but with the business. I ask what an hour of downtime and an hour of lost data would cost, and show the prices of the possible solutions. Then we choose the cheapest one that's sufficient, for each part of the system separately.

---

**Question 3: How would you protect a RAG application against the failure of a region?**

**Answer:**
I go through all the parts. Documents: S3 replication. Conversations: DynamoDB global table. Application: IaC and copied images. Secrets and keys have to be in the second region as well. The search index is special: a complete recalculation could take days, so I save the embeddings in S3 and build the index from them, or I keep it up to date in the second region. For the model, I check whether it's available there, and request the quota in advance. Then I practise the switch, including the way back.

**Why:**
Normal answers stop at the database. The index, embeddings and quota are what's special about AI.

**Real-world example:**
During an exercise, everything worked, but the default quota in the second region was enough for only 5 percent of the users.

**Possible follow-up question:**
What if the data isn't allowed to leave the country?

**Follow-up answer:**
Then the second region has to be in the same country, for example Hyderabad for Mumbai. I also pay attention to inference profiles: a global one might send requests to other countries, so I use one limited to the permitted regions.

---

**Question 4: Your application runs in three Availability Zones. One fails. What happens?**

**Answer:**
If it's built correctly, hardly anything. The load balancer notices that the containers there aren't responding and distributes the requests to the other two zones. These have enough reserve, because I've planned for the failure of one zone. The database switches to the standby in another zone, which takes from about 35 seconds to 2 minutes, depending on the type. During this time, the application repeats its connections. ECS starts replacement containers, but I don't depend on that. It's important that each zone has its own NAT gateway, because otherwise, all of them would lose their connection.

**Why:**
The question checks whether you can think through a failure step by step and whether you know hidden dependencies.

**Real-world example:**
A company had containers in three zones but only one NAT gateway. When its zone failed, everything stood still, although two thirds of the containers were running.

**Possible follow-up question:**
How much reserve do you need?

**Follow-up answer:**
The remaining zones have to be able to carry the full load. With three zones, I run 50 percent more than necessary, with two, 100 percent. That's why three zones are often cheaper.

---

**Question 5: How do you know that your recovery plan works?**

**Answer:**
By practising it. Every week, a job automatically restores a backup, checks the contents and measures the time. Twice a year, we practise the whole process, with a clock and without the person who wrote the plan. After that, we fix what got stuck. The measured time is our real RTO. In addition, the plan is kept in a second place, in case the wiki is down too.

**Why:**
"We have backups" isn't an answer. Experienced people know that the restore is the difficult part.

**Real-world example:**
A company had made backups for two years. When one was needed, it turned out that the key for decryption had been deleted.

**Possible follow-up question:**
What's often forgotten during an exercise?

**Follow-up answer:**
The way back. New data has been created in the second region and has to be transferred before you switch back. And dependencies on others: login, DNS, quotas, access rights of the people who have to do the work.

---

## PART H: Production Notes and Troubleshooting

### What to do in real projects

- Separate long-lived things (data, network) and short-lived things (application) into different stacks.
- Don't assign fixed names if you don't have to. With a fixed name, the resource can't be replaced without interruption.
- Never let anybody deploy to production from their laptop.
- Write a one-page emergency plan: who decides, which command, how you check it, who informs the customers.
- Check every quarter: are all quotas in the second region still sufficient?
- Also save the small things: DNS records, dashboards, alarms. With IaC, they're included.
- Tag everything with project, environment and owner. The tag costs nothing, and in a year, you'll know what it's for.

### What about Kubernetes and SageMaker?

The principle remains the same. For EKS, you describe the cluster with the CDK or Terraform, and what's running in it with Helm or a GitOps tool such as Argo CD ([28: EKS](../topic_06_containers_on_aws/28_eks.md)). SageMaker endpoints and pipelines can also be described as code. There, also make sure that the endpoint runs on at least two instances. Only then does SageMaker distribute them over several zones.

### When something doesn't work

| What you notice | What to check |
|---|---|
| Production behaves differently from development | Drift. Or a difference in `Settings` that nobody remembers |
| Deployment fails, and then so does the rollback | A resource was changed by hand. Look at the event list and correct the cause |
| Everything's down, although only one zone failed | NAT gateway, single database instance, or all containers in one zone |
| After the restore, the application finds no data | The table has a new name. TTL and alarms are missing too |
| Everything's running in the second region, but nobody gets there | DNS still points to the first region, or the browser has cached the old address |
| Switch successful, answers fail | Model not available, or the quota is too small |

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. Infrastructure as Code describes the goal and not the steps. That's why you can repeat it.
2. CDK for Python teams on AWS, Terraform for several clouds. CloudFormation is underneath the CDK.
3. Always read the diff and look for "replacement". Protect data in several ways.
4. High availability means several zones and a reserve that's already running.
5. RTO is the permitted downtime, RPO the permitted data loss. The business decides both.
6. There are four strategies, from backup and restore to active-active. Take the cheapest one that's sufficient.
7. Replication also copies mistakes. That's why you additionally need backups that nobody can delete.
8. With AI, also think of the search index, embeddings, model availability and quotas in the second region.

**What a real AI Engineer takes away:** a plan that has never been tried out is only a guess. Delete something in the test environment on purpose, bring it back, and write down how long it took. After that, you'll sleep better.

---

### References

- [Best practices for the AWS CDK](https://docs.aws.amazon.com/cdk/v2/guide/best-practices.html)
- [CloudFormation express mode](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/cloudformation-express-mode.html)
- [Detect drift in CloudFormation](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/using-cfn-stack-drift.html)
- [Terraform backend best practices on AWS](https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/backend.html)
- [Use defined recovery strategies to meet the recovery objectives](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13-bp02.html)
- [Region switch in Application Recovery Controller](https://docs.aws.amazon.com/r53recovery/latest/dg/region-switch.html)
- [Point-in-time recovery in DynamoDB](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/PointInTimeRecovery_Howitworks.html)
- [DynamoDB global tables](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/GlobalTables.html)
- [AWS Backup Vault Lock](https://docs.aws.amazon.com/aws-backup/latest/devguide/vault-lock.html)
- [Snapshots in OpenSearch Serverless](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/serverless-snapshots.html)

---

**Practise:** [the exercises for Topic 9](exercises/tasks.md) cover all the sub-topics of Production AI architecture.

**Previous:** [40: Authentication, Authorisation and CI/CD for AI Applications](40_auth_cicd_aws.md) · **Next:** [42: Enterprise AI System Design Capstone](42_enterprise_ai_capstone.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_09_production_architecture/41_iac_ha_dr.md)*
