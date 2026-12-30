# 43: Azure and Google Cloud, If You Know AWS

**[Topic 9: Production AI architecture](../README.md#topic-9-production-ai-architecture)** · **Sub-topic 43 of 43** · [All topics](../README.md) · [Exercises for Topic 9](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [42: Enterprise AI System Design Capstone](42_enterprise_ai_capstone.md) · **Next:** [The machine learning workflow (Machine learning and deep learning)](../../13_ml_and_deep_learning/topic_01_ml_foundations/01_ml_workflow.md)

---

## Overview

You've worked through AWS, and then you read in a job advertisement: "Experience with Azure and Microsoft Foundry". Do you have to begin again? No. An application that answers questions about documents needs the same parts everywhere: a container, a database, a model, a safe place for passwords. The three large clouds sell the same parts under different names.

This sub-topic translates what you know. It doesn't replace the documentation of the other two. But after it, you'll know what to look for there.

**After this sub-topic you can**

- name the counterpart in Azure and Google Cloud for the most important AWS services
- explain what's really different, and not only called something else
- call the same model from all three clouds without a stored key
- put the same container online on Azure and Google Cloud
- build an application so that a move to another cloud takes weeks and not a year
- answer the question "We use Azure. You only know AWS?"

**Why an AI Engineer needs it:** you rarely choose the cloud yourself. The company decided years ago, often for reasons that have nothing to do with AI, for example an existing contract with Microsoft. Whoever recognises the parts behind the names is useful from the first week on.

## 1. The same application, three times

Here's the application from the previous sub-topics, without a single product name:

```mermaid
flowchart LR
    U["User"] --> A["1 Container<br/>with your FastAPI program"]
    A --> D[("2 PostgreSQL<br/>with pgvector")]
    A --> M["3 Language model"]
    A --> S["4 Secrets"]
    A --> L["5 Logs and traces"]
    F[("6 Files")] --> W["7 Small function<br/>loads new documents"]
    W --> D
    I["8 Identity<br/>of the programs"] -.-> A
    I -.-> W
```

**How to read this diagram**

Begin with the user on the left, and follow a question. The numbers lead you to the table below.

1. **The container (1)** receives the question. Your program runs in it.
2. **It searches in PostgreSQL (2)** and gives the sections that it finds to the **model (3)**.
3. **Secrets (4)** and **logs (5)** are used along the way.
4. **At the bottom,** new documents come in. A file arrives in the storage **(6)**, a small function **(7)** cuts it up and writes it into the database.
5. **The dotted lines (8)** are easily forgotten: each program has an identity of its own with its own rights. So no key has to be stored anywhere.

If you can explain these eight boxes, you can explain the application in every cloud. Only the labels change:

| | Task | AWS | Azure | Google Cloud |
|---|---|---|---|---|
| 1 | Run a container | [ECS with Fargate](../topic_06_containers_on_aws/27_ecs_fargate.md) | Container Apps | Cloud Run |
| 2 | PostgreSQL with pgvector | [RDS, Aurora](../topic_05_vector_databases_and_rag/23_aurora_pgvector.md) | Azure Database for PostgreSQL | Cloud SQL, AlloyDB |
| 3 | Language models | [Bedrock](../topic_04_bedrock/16_bedrock_apis.md) | Microsoft Foundry | Gemini platform |
| 4 | Secrets | [Secrets Manager](../topic_02_storage_compute_network/08_secrets_manager.md) | Key Vault | Secret Manager |
| 5 | Logs and traces | [CloudWatch, X-Ray](../topic_08_monitoring_and_security/33_observability_aws.md) | Azure Monitor with Application Insights | Cloud Logging, Cloud Trace |
| 6 | Files | [S3](../topic_02_storage_compute_network/04_amazon_s3.md) | Blob Storage | Cloud Storage |
| 7 | Small functions | [Lambda](../topic_03_serverless_applications/10_lambda.md) | Azure Functions | Cloud Run functions |
| 8 | Identity of a program | [IAM role](../topic_01_foundations_and_iam/02_iam_fundamentals.md) | Managed identity | Service account |

And a few more that you'll meet soon:

| Task | AWS | Azure | Google Cloud |
|---|---|---|---|
| Finished search for RAG | Bedrock Knowledge Bases, OpenSearch | Foundry IQ | Agent search, RAG Engine |
| Running agents | AgentCore | Foundry Agent Service | Agent runtime |
| Check inputs and answers | Bedrock Guardrails | Azure AI Content Safety | Model Armor |
| Queue | SQS | Service Bus | Pub/Sub, Cloud Tasks |
| Images of containers | ECR | Container Registry | Artifact Registry |
| Kubernetes | EKS | AKS | GKE |
| Login for your customers | Cognito | Entra External ID | Identity Platform |
| Train your own models | SageMaker AI | Azure Machine Learning | Gemini platform |
| Describe everything as code | CloudFormation, CDK | Bicep | Terraform |

Terraform works with all three. That's why many companies use it on AWS and Azure too ([41: Infrastructure as Code, High Availability and Disaster Recovery](41_iac_ha_dr.md)).

### The names change all the time

These names are from December 2026. In articles, videos and job advertisements, you'll find the old ones for a long time to come:

| Older name | Today |
|---|---|
| Azure AI Studio, Azure AI Foundry | Microsoft Foundry |
| Azure Cognitive Search, Azure AI Search | [Foundry IQ](https://learn.microsoft.com/en-us/azure/search/whats-new), since November 2026 |
| Azure Active Directory | Microsoft Entra ID |
| Vertex AI, Gemini Enterprise Agent Platform | [Gemini platform](https://docs.cloud.google.com/gemini-enterprise-agent-platform/vertex-ai-name-changes) |
| Vertex AI Search | Agent search |
| Vertex AI Agent Engine | Agent runtime |

So remember the task and not the name. The old names often live on inside the technology. The addresses of Foundry IQ still end in `search.windows.net`, and the Python libraries kept their names.

## 2. What's really different

### How things are ordered

```text
AWS             organisation  >  account                             >  resources, in a Region
Azure           tenant        >  subscription  >  resource group     >  resources
Google Cloud    organisation  >  folder        >  project            >  resources
```

**How to read this diagram**

Each line goes from the largest box to the smallest one. What matters is the last box before the resources, because this is the one that you create for a project.

1. **AWS:** everything lies side by side in the account, separated only by Region and tags.
2. **Azure:** everything belongs to a **resource group**. It's a folder for things that belong together, for example `assistant-test`.
3. **Google Cloud:** the **project** plays this role. Bills, rights and quotas depend on it.

You notice the difference when tidying up. On AWS, you delete service after service, and forget one. In Azure, `az group delete --name learn` removes the group with everything in it, and in Google Cloud, `gcloud projects delete YOUR_PROJECT` does the same. For learning, that's a real relief. In production, it's a good reason to give very few people this right.

### What the word "role" means

This is the most frequent misunderstanding when somebody comes from AWS:

| | AWS | Azure and Google Cloud |
|---|---|---|
| Who acts? | A **role**. A program takes it on | A managed identity or a service account |
| What is it allowed to do? | A **policy**, a JSON text | A **role**, usually a finished one with a name |
| How do both come together? | The policy is attached to the role | The role is assigned to the identity, for one place |

An example: the assistant may read the files in one storage, and nothing else.

- **AWS:** you write a policy that allows `s3:GetObject` on `arn:aws:s3:::YOUR_BUCKET/*`, and attach it to the role of the container.
- **Azure:** you give the managed identity of the container the finished role `Storage Blob Data Reader`, for this one storage container.
- **Google Cloud:** you give the service account the finished role `roles/storage.objectViewer`, for this one bucket.

With finished roles, you're quicker, but it's also easier to give too much. In Azure, don't choose `Contributor` for a whole subscription, just because the error message disappears then. The principle from [2: IAM: Users, Roles, Policies and Permissions](../topic_01_foundations_and_iam/02_iam_fundamentals.md) stays the same everywhere: as little as possible, for as small an area as possible.

### Paying for nothing

Cloud Run and Container Apps can go down to **zero** running containers when nobody asks. Then they cost next to nothing, and the first visitor waits a few seconds longer until a container has started. ECS with Fargate keeps at least one task running for a service behind a load balancer, and you pay for both around the clock. For demonstrations and small internal tools, this is one of the biggest differences between the three.

## 3. Signing in without keys

You already know the principle from AWS. In the program, there's no key. The library finds out by itself who's asking:

```mermaid
flowchart TD
    C["Your program calls<br/>the library"] --> Q{"Where does<br/>it run?"}
    Q -->|"on your laptop"| L["with your own login"]
    Q -->|"in the cloud"| R["with the identity<br/>of the container"]
    L --> T["token, valid for<br/>about an hour"]
    R --> T
    T --> S["model, files, secrets"]
```

**How to read this diagram**

The program is the same in both cases. Only the way to the token is different.

1. **The library looks for an identity,** in a fixed order. You don't have to program anything for it.
2. **On your laptop,** it finds the login that you've started in the terminal.
3. **In the cloud,** it finds the identity that you've given to the container.
4. **In both cases,** it gets a token that expires after a short time. If somebody steals it, it's worthless soon.
5. **With the token,** it calls the model or the storage.

A typical consequence is the sentence "It works on my computer". On the laptop, the program has **your** rights, and in the cloud only its own. If you get a message such as `403` or `AccessDenied` there, a role is missing.

| | AWS | Azure | Google Cloud |
|---|---|---|---|
| Login on the laptop | `aws login --profile learn` | `az login` | `gcloud auth application-default login` |
| In Python | boto3 looks for it by itself | `DefaultAzureCredential()` | `google.auth.default()`, usually called for you |
| Identity in the cloud | Role of the task | Managed identity | Service account |

## 4. The same model in three clouds

For a long time, a rule of thumb was: GPT is on Azure, Gemini is at Google, and Claude is on AWS. That's no longer true. Claude is available in all three, and [OpenAI's models have been on Bedrock since June 2026](https://aws.amazon.com/about-aws/whats-new/2026/06/amazon-bedrock-openai-models-codex-generally-available/). Gemini is still found at Google. So check the list of models and Regions of your cloud before you plan with one.

This program asks the same model in the cloud in which it's running (`python -m pip install "anthropic[bedrock,vertex]" azure-identity`):

```python skip-run
"""models.py: the only file that knows in which cloud the program runs"""
import os

import anthropic

def make_client(cloud: str):
    if cloud == "aws":                                     # signs in with the IAM role
        return anthropic.AnthropicBedrock(aws_region="ap-south-1"), "in.anthropic.claude-sonnet-5-6"
    if cloud == "azure":                                   # signs in with the managed identity
        from azure.identity import DefaultAzureCredential, get_bearer_token_provider
        token = get_bearer_token_provider(DefaultAzureCredential(), "https://ai.azure.com/.default")
        return anthropic.AnthropicFoundry(resource=os.environ["FOUNDRY_RESOURCE"], azure_ad_token_provider=token), "claude-sonnet-5-6"
    if cloud == "google":                                  # signs in with the service account
        return anthropic.AnthropicVertex(project_id=os.environ["GOOGLE_CLOUD_PROJECT"], region="global"), "claude-sonnet-5-6"
    raise ValueError(f"unknown cloud: {cloud}")

def ask(question: str) -> str:
    client, model = make_client(os.environ["CLOUD"])
    message = client.messages.create(model=model, max_tokens=1000, messages=[{"role": "user", "content": question}])
    return "".join(block.text for block in message.content if block.type == "text")
```

Look at what's different, and at what isn't:

- **The function `ask` is the same for all three.** The whole rest of your application only calls `ask`, and never notices in which cloud it is.
- **The names of the models are different.** On AWS, `in.` in front says that the request stays in India. On Azure, the name is the one that you gave the model when you set it up, the **deployment**. By default, it's the same as the name of the model.
- **`region="global"`** means that Google chooses where there's free capacity. If your data must stay in one country, this isn't allowed, and you have to check what's offered there.
- **There's no key** in any of the three.

For the models of the house itself, there are own libraries. In Microsoft Foundry, you get an ordinary OpenAI client from your project:

```python skip-run
import os

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

project = AIProjectClient(endpoint=os.environ["FOUNDRY_ENDPOINT"], credential=DefaultAzureCredential())
openai = project.get_openai_client()
print(openai.responses.create(model="YOUR_DEPLOYMENT", input="What is a vector index?").output_text)
```

And this is Gemini in Google Cloud. In older examples, you'll find `vertexai=True` instead of `enterprise=True`:

```python skip-run
import os

from google import genai

client = genai.Client(enterprise=True, project=os.environ["GOOGLE_CLOUD_PROJECT"], location="global")
print(client.models.generate_content(model="gemini-3.8-flash", contents="What is a vector index?").text)
```

## 5. The same container in three clouds

You have a folder with a `Dockerfile` ([A good Dockerfile for an AI application](../../11_docker_and_cicd/topic_01_docker/02_dockerfile_for_ai_apps.md)) that listens on port 8080. On AWS, you needed an image in ECR, roles, a network and a load balancer, or Express Mode, which creates all of this for you ([27: Amazon ECS and AWS Fargate](../topic_06_containers_on_aws/27_ecs_fargate.md)). In the other two, one command does it.

Google Cloud, Region Mumbai:

```shell
gcloud run deploy assistant --source . --region asia-south1 --no-allow-unauthenticated
```

Azure, Region Central India (Pune):

```shell
az containerapp up --name assistant --source . --resource-group learn --location centralindia --ingress external --target-port 8080
```

Both build the image in the cloud, store it, start the container and give you an HTTPS address. Two differences are important:

- With `--no-allow-unauthenticated`, Cloud Run only lets in people and programs that have the right to do so. The Azure command makes the address **public**. For an assistant that costs money with each question, you need a login there, or `--ingress internal`.
- The commands create more than a container: a registry for the images, and in Azure also an environment and a place for logs. These cost a little even if nobody uses the application. So delete the resource group or the project after practising.

In India, Azure has [four Regions](https://learn.microsoft.com/en-us/azure/reliability/regions-list): Central India in Pune, India South Central in Hyderabad, South India in Chennai and West India in Mumbai. The first two have several separate data centres (zones). Google Cloud has Mumbai (`asia-south1`) and Delhi (`asia-south2`). But not every service and not every model exists in each of them.

## 6. What moves easily, and what doesn't

One day, somebody says: "We're moving to Azure." How bad this is depends on what you've built on:

| Moves easily | Takes work | Has to be built anew |
|---|---|---|
| The container | Access to files (another library) | Bedrock Knowledge Bases with their settings |
| PostgreSQL with pgvector and all the SQL | Queue and worker | Step Functions |
| Your Python code, FastAPI, the prompts | Secrets, login | Tables in DynamoDB, planned for its questions |
| The test set and the evaluation | Logs, if they're only in CloudWatch | IAM policies, network, everything in CDK |
| Traces with OpenTelemetry | Embeddings, if the new cloud doesn't have the model | AgentCore and other finished agent services |

The last entry in the middle column costs more than you'd think. Vectors of different models can't be compared. With another embedding model, you have to calculate **all** the documents again and measure the search again ([17: Amazon Titan Embeddings](../topic_04_bedrock/17_bedrock_embeddings.md)).

From this follows a structure that's worth it even without a move, because it's easier to test:

```text
assistant/
    api.py          FastAPI                          the same everywhere
    search.py       SQL with pgvector                the same everywhere
    prompts/        texts                            the same everywhere
    evals/          test questions and evaluation    the same everywhere
    models.py       which model, which login         knows the cloud
    files.py        read and store documents         knows the cloud
```

**How to read this diagram**

It's a list of files, and the right-hand column is what matters: which file would you have to open for a move?

1. **The first four** don't contain a single word about AWS. They move without a change.
2. **The last two** are thin. They have a few functions such as `ask(question)` and `read(name)`, and behind them is the library of the cloud.
3. **For a move,** you rewrite these two, start the evaluation, and compare the numbers with the old ones.

The fourth line is the most important one. Without the test questions, you couldn't say whether the application is as good after the move as it was before.

But don't take it too far. Some teams try to use **no** special service at all, in order to be independent. They then run databases, queues and search themselves, and pay every month for a move that may never come. A good question is: "How long would it take us to replace this service?" Two weeks are fine. A year needs a good reason.

## 7. Which one should you learn?

**Learn one properly.** In an interview, somebody who has really operated an application on AWS is more convincing than somebody who has clicked through three clouds. The principles, that is identities, networks, limits, costs and monitoring, come along with you. Then look at the job advertisements in your city. If Azure appears in most of them, build one of your projects there a second time.

All three let you try things out for free. As of December 2026:

| | What you get | What happens at the end |
|---|---|---|
| AWS | 100 dollars, and up to 100 more for small tasks, for 6 months ([0: Set up your AWS account](../topic_01_foundations_and_iam/00_set_up_aws.md)) | On the free plan, the account is closed if you don't change to the paid one |
| Azure | [200 dollars for 30 days](https://azure.microsoft.com/en-us/pricing/purchase-options/azure-account), and some services free for 12 months | The services are switched off until you agree to pay |
| Google Cloud | [300 dollars for 90 days](https://cloud.google.com/signup-faqs) | Everything stops. You're only charged if you change to a paid account yourself |

You need a card everywhere for the registration. Before your first experiment, set up a budget with a message by email. As on AWS, it only warns you and doesn't stop anything.

## How an AI Engineer uses this

You change to a company that works with Microsoft. It has bought a smaller firm whose document assistant runs on AWS: ECS, Aurora with pgvector, Bedrock with Claude, S3, Cognito. It's supposed to move to Azure within six weeks.

1. **Week 1: translate.** You draw the eight boxes and write both names next to each. Seven have a direct counterpart. The login is the difficult one: the customers' passwords in Cognito can't be exported. They'll have to choose a new one.
2. **Week 2: the skeleton.** Container Apps, Azure Database for PostgreSQL and Key Vault, described with Terraform. The container starts without a change. The first error is a `403`, because the managed identity has no role for the storage.
3. **Week 3: models.** `models.py` gets its second branch. Claude is also in Microsoft Foundry. The embedding model from AWS isn't. So you choose another one, and 60,000 sections are calculated anew.
4. **Week 4: measure.** The same 200 test questions on both sides. recall@5 is 0.86 instead of 0.84 with the new embedding model, and the answers are equally good. But the slowest five percent take 9 seconds instead of 6. The database was simply too small.
5. **Weeks 5 and 6: change over.** First the company's own employees, then the customers in three groups. The old side keeps running for two more weeks, in case something goes wrong.

What made it possible in six weeks? The search was SQL, the model was behind one function, and there were test questions. If the firm had used Bedrock Knowledge Bases, week 3 would have become a month.

## Common mistakes

- Translating names word by word. An Azure resource group isn't an AWS account, and a role in Azure isn't a role in AWS.
- Trusting an article with old names, and looking for a menu that no longer exists.
- Giving a very powerful role so that an error disappears.
- Changing the embedding model and keeping the old vectors.
- Believing that "multi-cloud" makes an application more reliable. It mostly makes it more complicated.
- Leaving the resources of an experiment running, because "it's only the free credit".
- Learning three clouds superficially instead of one properly.

## Interview questions with answers

**Question 1: We work with Azure. You've only used AWS so far. Is that a problem?**

**Answer:** I'll need a few weeks for the details, but not for the principles. My last application consisted of a container, PostgreSQL with pgvector, a model through an API, a storage for files and an identity for each program. In your environment, that would be Container Apps, Azure Database for PostgreSQL, Microsoft Foundry, Blob Storage and managed identities. I know that some things only look the same. For example, a role in Azure is a collection of rights that's assigned to an identity, and on AWS, the role is the identity itself. In the first week, I'd have your existing applications shown to me before I build anything.

**Why it matters:** The interviewer wants to know whether you've understood concepts or learned product names by heart. An honest "not yet" with a correct translation is a strong answer.

**Real example:** For practice, I moved my document assistant from AWS to Azure. The container and the SQL stayed the same. I needed most of the time for the rights and the login.

**Follow-up:** What would you look at first in our Azure environment? **Answer:** How subscriptions and resource groups are divided, who has which roles there, and whether programs sign in with managed identities or with stored keys. After that, the costs of the last month.

---

**Question 2: How do you build an AI application so that it isn't tied to one cloud?**

**Answer:** I don't try to avoid every special service. I look at how long it would take to replace each one. The core stays portable: a container, PostgreSQL with pgvector, prompts and test questions in the repository, traces with OpenTelemetry. What belongs to the cloud, such as model calls and file access, is behind a few functions of my own in separate files. The test questions are the most important part, because they show after a move whether everything is still as good.

**Why it matters:** Two answers are bad here: "I always use whatever the cloud offers", and "I build everything myself". You're expected to weigh things up.

**Real example:** We used the finished knowledge base of the cloud for a prototype, because it was ready in a day. Before the launch, we replaced it with our own search in PostgreSQL. The reason wasn't independence. We needed permissions for each paragraph.

**Follow-up:** Would you run the application in two clouds at the same time, for safety? **Answer:** Only if a law or a contract demands it. Data have to be kept the same in both, and every change has to be tested twice. Two separate Regions in one cloud protect against most failures with much less effort.

### More questions, short answers

1. **What's the counterpart of an IAM role in Azure?** A managed identity. What it may do is decided by the roles that are assigned to it.
2. **What is Microsoft Foundry?** Microsoft's place for models, agents, evaluation and tracing, roughly the counterpart of Bedrock with AgentCore.
3. **What happened to Vertex AI?** It's now called Gemini platform. The functions are the same.
4. **What's the advantage of Cloud Run compared with ECS?** It goes down to zero, and one command is enough. In return, you decide on fewer details.
5. **Why is the embedding model the hardest part of a move?** Because all the vectors depend on it and have to be calculated again.

## Try it yourself

1. Take the architecture from [37: Enterprise RAG Architecture](37_enterprise_rag_architecture.md) and write the names for Azure or Google Cloud next to each box, without looking at the table in section 1. Mark each place where you had to guess, and look these up in the official documentation.
2. Bring one of your containers online with one of the two commands from section 5, inside the free credit. Open the address, look at the logs, and then delete everything.
3. Collect ten job advertisements for AI Engineers in your city, and count which cloud they name and which services. Translate each of these services into AWS.

You're finished when nothing is left running in the test account, and you can explain from your list which cloud you'd learn next, and why.

## Quick revision

- Eight boxes: container, PostgreSQL, model, secrets, logs, files, function, identity.
- Remember the task. The names change every year.
- Azure: resource group. Google Cloud: project. Deleting it deletes everything inside.
- AWS role = identity. Role in Azure and Google Cloud = collection of rights.
- No keys: IAM role, managed identity, service account.
- Cloud Run and Container Apps go down to zero.
- Container, SQL, prompts and tests move easily. Finished RAG and agent services don't.
- Learn one cloud properly, and translate the rest.

## Quick self-check

1. A colleague from the Azure world says: "Give the container a role." What do they mean, and what would you do on AWS?
2. A job advertisement asks for "Vertex AI and Azure AI Search". What are these called today?
3. After the move to another cloud, the search suddenly finds nonsense. The code is unchanged. What's the first thing that you check?

<details>
<summary>Answers</summary>

1. They mean that the managed identity of the container should be given a collection of rights, for one particular resource. On AWS, you'd attach a policy to the role of the task.
2. Gemini platform and Foundry IQ.
3. Whether the questions are turned into vectors with the same embedding model as the stored documents.

</details>

## Resources

- [Azure for AWS professionals](https://learn.microsoft.com/en-us/azure/architecture/aws-professional/): Microsoft's own translation, sorted by area
- [Google Cloud: comparison with AWS and Azure](https://docs.cloud.google.com/docs/get-started/aws-azure-gcp-service-comparison): one long table with all the services
- [What is Microsoft Foundry?](https://learn.microsoft.com/en-us/azure/foundry/what-is-foundry): the parts, and the old names
- [Claude in Microsoft Foundry](https://platform.claude.com/docs/en/build-with-claude/claude-in-microsoft-foundry) and [on Google Cloud](https://platform.claude.com/docs/en/build-with-claude/claude-models-on-google-cloud/google-managed): the calls from section 4 in detail
- [Cloud Run: deploy a Python service](https://docs.cloud.google.com/run/docs/quickstarts/build-and-deploy/deploy-python-service) and [Container Apps: the command `up`](https://learn.microsoft.com/en-us/azure/container-apps/containerapp-up)

---

**Practise:** the task for this note is above, under [Try it yourself](#try-it-yourself). [The exercises for Topic 9](exercises/tasks.md) cover the other sub-topics.

**Previous:** [42: Enterprise AI System Design Capstone](42_enterprise_ai_capstone.md) · **Next:** [The machine learning workflow (Machine learning and deep learning)](../../13_ml_and_deep_learning/topic_01_ml_foundations/01_ml_workflow.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_09_production_architecture/43_azure_and_google_cloud.md)*
