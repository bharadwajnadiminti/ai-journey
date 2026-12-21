# Topic 10: Amazon Bedrock Architecture and Foundation Models

**Level 2: AWS Generative AI Services** · Topic 10 of 42 · Previous: [Topic 9: AWS KMS](../level_1_aws_core_fundamentals/09-aws-kms.md) · Next: [Topic 11: Bedrock APIs](11-bedrock-apis.md)

---

## PART A: Topic Overview

### 1. What is Amazon Bedrock?

**Amazon Bedrock** is AWS's fully managed service for building generative AI applications with **foundation models (FMs)** from Amazon and third-party providers, through a single API, without managing any GPUs or servers. Around the models, Bedrock adds building blocks: Knowledge Bases (managed RAG), Agents, Guardrails, evaluation, model customisation, batch inference, prompt management and flows.

Analogy: a food court versus running your own restaurant kitchen.

| Food court | Bedrock |
|---|---|
| Many restaurants under one roof, one payment counter | Many model providers behind one API and one AWS bill |
| You order; the kitchen cooks; you don't own an oven | You send a prompt; AWS runs the model; no GPUs to manage |
| Pay per dish | Pay per input/output token (or per image, per hour for reserved capacity) |
| Food court security and hygiene rules | IAM, VPC endpoints, encryption, Guardrails, CloudTrail |
| Custom spice level on request | Fine-tuning / customisation |

### 2. Why is Bedrock important for an AI engineer?

- It's the **default way to use LLMs on AWS** in enterprises: data stays in the AWS account boundary, access is controlled by IAM, and it plugs into VPC, KMS, CloudWatch and CloudTrail.
- AWS AI Engineer job descriptions name Bedrock directly (Knowledge Bases, Agents, Guardrails, AgentCore).
- It removes undifferentiated work (GPU capacity, scaling, model serving) so you can focus on prompts, retrieval, evaluation and product.
- It lets you **switch models** with a configuration change, which matters because the best model changes every few months.

### 3. What problem does it solve?

| Problem without Bedrock | Bedrock's answer |
|---|---|
| Hosting LLMs needs scarce GPUs, serving stacks and MLOps | Serverless, pay-per-token inference |
| Each model provider has its own API, auth and billing | One AWS API (Converse) and one bill |
| Security teams don't want data going to external SaaS APIs | Data processed within AWS; IAM, VPC endpoints, KMS, no training on your data |
| Building RAG, agents and safety filters from scratch | Knowledge Bases, Agents/AgentCore, Guardrails |
| Comparing models objectively | Built-in model evaluation |
| Spiky or batch workloads | On-demand, cross-Region inference, batch inference, service tiers |

### 4. Where is it used in real AI applications?

- Customer-support chatbots with RAG over help-centre articles.
- Document processing: summarising contracts, extracting fields as JSON.
- Code assistants and internal developer tools.
- Agentic workflows: an agent that reads tickets, queries systems and drafts replies.
- Embeddings for semantic search (Titan, Cohere).
- Image generation for marketing (Nova Canvas, Stability models).
- Batch classification of millions of reviews overnight.

### 5. Why do organisations choose Bedrock?

Security and compliance within AWS, model choice, no infrastructure, integration with existing AWS data and identity, enterprise features (guardrails, evaluation, private networking, logging), and consolidated billing.

### 6. Advantages and limitations

| Advantages | Limitations |
|---|---|
| No GPU management; scales automatically (within quotas) | Model availability varies by Region; some models only via cross-Region inference |
| Many providers, one API | Quotas (tokens per minute, requests per minute) can throttle busy apps |
| Data not used to train models; not shared with model providers | Less control than self-hosting (no custom decoding internals, limited low-level tuning) |
| IAM, VPC endpoints, KMS, CloudTrail integration | Per-token cost can exceed self-hosting at very high, steady volume |
| RAG, agents, guardrails, evaluation built in | Managed features are opinionated; complex needs may require custom code |
| Batch, caching, service tiers for cost control | New model versions appear and old ones are deprecated: you must manage lifecycle |

### 7. When to choose Bedrock over alternatives

| Need | Choose |
|---|---|
| Use leading FMs quickly and securely on AWS | **Bedrock** |
| Open-weights model with full control of serving, custom kernels, special hardware | SageMaker AI endpoints, EKS/EC2 with vLLM (Topics 5, 30-31) |
| Bring your own fine-tuned open-weights model but keep serverless convenience | Bedrock **Custom Model Import** (supported architectures) |
| A model offered in AWS Marketplace not in serverless Bedrock | **Bedrock Marketplace** (deployed on managed endpoints) |
| Direct use of a provider's own API | Provider API (data leaves AWS; separate auth and billing) |

---

## PART B: Important Concepts

### 1. Key terminology

| Term | Meaning |
|---|---|
| **Foundation model (FM)** | Large pretrained model usable for many tasks (text, chat, embeddings, images, multimodal) |
| **Model provider** | Amazon (Nova, Titan), Anthropic (Claude), Meta (Llama), Mistral, Cohere, AI21, DeepSeek, OpenAI open-weight models, Google Gemma, Qwen, Stability AI and others (catalog changes; check the console) |
| **Model ID** | Identifier like `amazon.titan-embed-text-v2:0` |
| **Inference profile** | An ID that routes requests to one or more Regions; system-defined cross-Region profiles (prefixes like `us.`, `eu.`, `apac.`, `global.`) or application inference profiles you create for cost tracking |
| **Token** | Piece of text the model reads/writes; pricing and limits are per token |
| **Context window** | Max tokens (input + output) per request |
| **Inference parameters** | `temperature`, `topP`, `maxTokens`, stop sequences |
| **On-demand inference** | Pay per token, shared capacity, quotas apply |
| **Provisioned Throughput** | Purchased model units for guaranteed throughput (required for some custom models) |
| **Service tiers** | Per-request choice: Standard (default), Priority (faster, premium), Flex (cheaper, less time-sensitive); Reserved capacity at account level, for supported models |
| **Batch inference** | Asynchronous jobs over JSONL in S3, typically about half the on-demand price |
| **Prompt caching** | Reuse of a repeated prompt prefix to cut latency and cost (supported models) |

### 2. Architecture: control plane vs data plane

| Endpoint (service name in boto3) | Purpose | Examples |
|---|---|---|
| `bedrock` | **Control plane**: manage resources | `list_foundation_models`, create guardrails, customisation jobs, provisioned throughput, logging config |
| `bedrock-runtime` | **Data plane**: run models | `converse`, `converse_stream`, `invoke_model`, `invoke_model_with_response_stream`, `apply_guardrail`; also OpenAI-compatible Chat Completions/Responses paths |
| `bedrock-agent` | Build-time for agents, Knowledge Bases, prompts, flows | `create_knowledge_base`, `create_agent` |
| `bedrock-agent-runtime` | Runtime for agents and KBs | `retrieve`, `retrieve_and_generate`, `invoke_agent` |
| `bedrock-mantle` | Compatibility endpoint for OpenAI-style APIs for some models/features | OpenAI SDK with a Bedrock API key |
| AgentCore (separate services) | Runtime, memory, gateway, identity, observability for agents built with any framework | Topic 14 |

### 3. Request flow for one model call

```mermaid
sequenceDiagram
    participant App as App (Lambda/ECS) with IAM role
    participant EP as bedrock-runtime endpoint<br/>(public or VPC interface endpoint)
    participant IAM as IAM / SCP
    participant G as Guardrail (optional)
    participant FM as Foundation model<br/>(AWS-managed capacity)
    participant CW as CloudWatch / CloudTrail
    App->>EP: Converse(modelId, messages, inferenceConfig) signed SigV4 over TLS
    EP->>IAM: bedrock:InvokeModel on model/profile ARN allowed?
    IAM-->>EP: allowed
    EP->>G: check input (if guardrail attached)
    G-->>EP: pass / block
    EP->>FM: run inference (in source Region or routed via inference profile)
    FM-->>EP: output tokens
    EP->>G: check output
    EP-->>App: response + usage (input/output tokens) + stopReason
    EP->>CW: metrics (invocations, latency, tokens), CloudTrail event, optional invocation logs
```

### 4. Data privacy and security model

- Your prompts and outputs are **not used to train** Bedrock base models and are **not shared with model providers**.
- Model providers don't have access to the Bedrock deployment accounts where models run.
- Data in transit uses TLS; data at rest (custom models, KB data, agent data, logs you enable) can use your KMS keys.
- **Model invocation logging** is off by default; you can enable it to CloudWatch Logs and/or S3 (be careful: logs contain prompts and outputs).
- Private connectivity via **VPC interface endpoints** (`bedrock-runtime`, `bedrock-agent-runtime`...).
- Access control via IAM actions such as `bedrock:InvokeModel`, `bedrock:InvokeModelWithResponseStream`, scoped to model or inference profile ARNs; organisation-wide model allow/deny with SCPs.

### 5. Model access

As of late 2025, **serverless models are available by default** in supported Regions; the old "Model access" page and `PutFoundationModelEntitlement` permission were retired. You control access purely with IAM and SCPs. Anthropic models require a one-time use-case submission per account (or organisation). Some models also have EULAs to review on the model card.

### 6. Model families (what to use when)

| Need | Typical model families on Bedrock |
|---|---|
| Strong reasoning, coding, long documents, agents | Anthropic Claude family; larger Amazon Nova models; other frontier models in the catalog |
| Cheap, fast classification/extraction/chat | Smaller models (e.g. Nova Micro/Lite class, Claude Haiku class, small Llama/Mistral/Gemma) |
| Embeddings | Amazon Titan Text Embeddings V2, Cohere Embed, Nova multimodal embeddings |
| Reranking | Cohere Rerank, Amazon Rerank (Topic 19) |
| Image generation | Amazon Nova Canvas, Stability AI |
| Open-weights preference | Llama, Mistral, DeepSeek, Qwen, Gemma, OpenAI gpt-oss |

Always check the **model catalog** for current versions, Regions, context windows, features (tool use, vision, streaming, prompt caching) and prices. Names and versions change frequently.

### 7. Inference options

| Option | How you pay | Use when |
|---|---|---|
| **On-demand (Standard tier)** | Per input/output token | Default for most apps |
| **Priority tier** | Premium per token | Latency-critical user-facing traffic |
| **Flex tier** | Discounted per token | Evaluations, summarisation backlogs, agent sub-tasks that can wait |
| **Batch inference** | Discounted per token, async | Large offline jobs (classification, enrichment) |
| **Cross-Region inference profiles** | Same as on-demand (source Region pricing) | More throughput and resilience; required for some models |
| **Provisioned Throughput** | Per model unit per hour (with term options) | Guaranteed throughput; serving some custom models |
| **Reserved tier** | Term commitment, set at account level | Predictable high volume on supported models |

### 8. Customisation options (preview of Topic 16)

| Option | What it changes |
|---|---|
| Prompt engineering | Nothing in the model; instructions and examples |
| RAG (Knowledge Bases) | Gives the model your data at query time |
| Fine-tuning | Model weights on labelled examples |
| Continued pre-training | Model weights on unlabelled domain text (supported models) |
| Distillation | Teach a smaller model from a larger one's outputs |
| Reinforcement fine-tuning | Improve via reward signals (supported models) |
| Custom Model Import | Bring your own open-weights model weights to run serverless on Bedrock |

### 9. Quotas and limits

- Quotas per model per Region: **requests per minute** and **tokens per minute** for on-demand; viewable/adjustable in **Service Quotas**.
- Throttling returns `ThrottlingException` (HTTP 429): retry with exponential backoff and jitter; use cross-Region profiles; request increases; use batch for offline work.
- Payload limits per request (and context windows per model).

### 10. Cost model

| Cost driver | Notes |
|---|---|
| Input tokens | Usually cheaper than output |
| Output tokens | More expensive; cap `maxTokens` |
| Model size | Bigger models cost more per token |
| Caching | Cached input tokens are discounted where supported |
| Batch / Flex | Discounts for non-real-time work |
| Embeddings | Per input token, much cheaper than generation |
| Knowledge Bases, Guardrails, Agents | Charged on their own dimensions (vector store, guardrail text units, model tokens consumed) |

Rule of thumb: the biggest levers are **model choice**, **prompt length** (retrieved context!), **output length**, **caching**, and **batching offline work**.

### 11. Comparison with alternatives

| | Bedrock | SageMaker AI endpoint | Self-host on EC2/EKS | Provider API directly |
|---|---|---|---|---|
| Infra management | None | Some | All | None |
| Model choice | Curated catalog + import | Any you can containerise | Any | That provider only |
| Pricing | Per token (mostly) | Per instance-hour | Per instance-hour | Per token |
| Data boundary | AWS | Your account | Your account | Provider |
| Best for | Most GenAI apps | Custom models, ML teams | Max control, steady high volume | Provider-specific features |

---

## PART C: Visual Learning

> Official diagrams are on the linked pages; diagrams here are Mermaid.

### Diagram 1: Bedrock building blocks

```mermaid
flowchart TB
    APP["Your application<br/>(Lambda, ECS, EKS, EC2)"] --> RT["bedrock-runtime<br/>Converse / InvokeModel"]
    APP --> AR["bedrock-agent-runtime<br/>Retrieve / RetrieveAndGenerate / InvokeAgent"]
    RT --> FMS["Foundation models<br/>Amazon Nova, Titan, Anthropic, Meta, Mistral, Cohere, ..."]
    AR --> KB["Knowledge Bases<br/>(managed RAG)"]
    AR --> AG["Agents"]
    KB --> VS["Vector stores<br/>(OpenSearch Serverless, S3 Vectors, Aurora pgvector, ...)"]
    KB --> FMS
    AG --> FMS
    GR["Guardrails"] -.applied to.-> RT
    GR -.applied to.-> AG
    CTRL["bedrock control plane<br/>customisation, evaluation, logging config, provisioned throughput"] -.manages.-> FMS
```

Official overview: [What is Amazon Bedrock?](https://docs.aws.amazon.com/bedrock/latest/userguide/what-is-bedrock.html)

**Explanation:** your app calls the runtime endpoints; Knowledge Bases and Agents orchestrate retrieval and tool use on top of the same foundation models; Guardrails filter inputs/outputs; the control plane manages customisation, evaluation and configuration.

### Diagram 2: Cross-Region inference

```mermaid
flowchart LR
    APP["App in ap-south-1"] -->|"modelId = apac.&lt;model&gt; (inference profile)"| SRC["Bedrock in source Region<br/>ap-south-1"]
    SRC -->|"route based on capacity"| R1["Region A in APAC geography"]
    SRC --> R2["Region B in APAC geography"]
    SRC --> R3["ap-south-1 itself"]
```

Official reference: [Cross-Region inference](https://docs.aws.amazon.com/bedrock/latest/userguide/cross-region-inference.html)

**Explanation:** you call your own Region with an inference profile ID; Bedrock may process the request in another Region of the same geography (or globally for global profiles). Data at rest stays in the source Region; prompts and outputs can be processed in the destination Region.

### Diagram 3: Data privacy boundary

Official page: [Data protection in Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/data-protection.html)

---

## PART D: AI Engineering Use Case

### Business problem

An insurance company wants to summarise claim documents and draft responses for claim handlers. Requirements: no data leaves AWS; handlers get answers in under 5 seconds; overnight, all new claims (50,000/day) get auto-classified cheaply; the team must be able to swap models as better ones arrive.

### Services involved

Bedrock (a mid-size model for summaries via Converse, a small model for classification via batch inference, cross-Region inference profile for throughput), S3, Lambda, ECS Fargate (FastAPI), VPC interface endpoint, CloudWatch, Parameter Store (model IDs), KMS.

### Architecture

```mermaid
flowchart TB
    H["Claim handler UI"] --> API["FastAPI on ECS (task role)"]
    API -->|"ConverseStream, model ID from Parameter Store"| VPCE["VPC endpoint: bedrock-runtime"]
    VPCE --> BR["Bedrock (inference profile)"]
    API --> S3["S3: claim documents (SSE-KMS)"]
    subgraph NIGHT["Nightly batch"]
        EB["EventBridge schedule"] --> L["Lambda: build JSONL of new claims"]
        L --> S3IN["S3 batch input"]
        L -->|"CreateModelInvocationJob"| BJ["Bedrock batch inference<br/>(small model)"]
        BJ --> S3OUT["S3 batch output"]
    end
    BR --> CW["CloudWatch: latency, tokens, throttles"]
```

### Flow

1. Real-time: handler opens a claim → API fetches the document text from S3 → sends a Converse request with a system prompt and the document → streams the summary back (time to first token matters most).
2. Model ID is read from Parameter Store, so switching models is a config change plus an evaluation run (Topic 16).
3. Nightly: EventBridge triggers a Lambda that writes new claims as JSONL records to S3 and starts a batch inference job with a small, cheap model; results land in S3 and are loaded into the claims database.

### Why designed this way

- Bedrock keeps data inside AWS with IAM and VPC endpoint controls.
- Streaming meets the perceived latency target.
- Batch inference halves the cost of the bulk classification and avoids competing with real-time quotas.
- Inference profiles add throughput headroom.

### Failure handling

| Failure | Mitigation |
|---|---|
| `ThrottlingException` at peak | Exponential backoff with jitter, cross-Region profile, quota increase, Priority tier for critical traffic |
| Model deprecated | Model ID in config; evaluation suite to qualify replacement |
| Bad/unsafe output | Guardrails (Topic 15), output validation, human review step |
| Batch job partial failures | Inspect output records with errors; reprocess those records |
| Endpoint unreachable | Endpoints in all AZs; retries; alarms |

### Security and performance

- Task role allows `bedrock:InvokeModel*` only on the approved model/profile ARNs.
- SCP denies all other models (organisation-wide allow-list).
- Invocation logging only if needed, to a KMS-encrypted bucket with restricted access (logs contain claim data).
- Keep prompts lean; cache the long static system prompt where prompt caching is supported.

---

## PART E: Integration with AI Engineering Technologies

### boto3: discover models

```python
import boto3

session = boto3.Session(profile_name="learn", region_name="ap-south-1")
bedrock = session.client("bedrock")          # control plane

for m in bedrock.list_foundation_models(byOutputModality="TEXT")["modelSummaries"]:
    print(m["modelId"], m["providerName"], m.get("inferenceTypesSupported"))

for p in bedrock.list_inference_profiles()["inferenceProfileSummaries"]:
    print(p["inferenceProfileId"], p["inferenceProfileName"])
```

### boto3: one call with Converse (details in Topic 11)

```python
runtime = session.client("bedrock-runtime")
resp = runtime.converse(
    modelId="<model-or-inference-profile-id>",
    system=[{"text": "You are a concise insurance assistant."}],
    messages=[{"role": "user", "content": [{"text": "Summarise this claim: ..."}]}],
    inferenceConfig={"maxTokens": 400, "temperature": 0.2},
)
print(resp["output"]["message"]["content"][0]["text"])
print(resp["usage"])          # inputTokens, outputTokens, totalTokens
```

### FastAPI

Create the `bedrock-runtime` client once at startup, read model IDs from config, stream responses with `StreamingResponse` (Topic 11 shows the streaming code), and return `usage` to your metrics.

### LangChain

```python
# pip install langchain-aws
from langchain_aws import ChatBedrockConverse, BedrockEmbeddings

llm = ChatBedrockConverse(model="<model-or-inference-profile-id>", region_name="ap-south-1",
                          temperature=0.2, max_tokens=400)
emb = BedrockEmbeddings(model_id="amazon.titan-embed-text-v2:0", region_name="ap-south-1")
print(llm.invoke("Hello").content)
```

### LangGraph

Use `ChatBedrockConverse` in graph nodes; for tool-calling agents, bind tools with `llm.bind_tools([...])`. Bedrock's Converse API supports tool use for many models, which LangGraph relies on.

### OpenAI SDK compatibility

Bedrock exposes OpenAI-compatible Chat Completions and Responses APIs on `bedrock-runtime` (and `bedrock-mantle` for some models/features), authenticated with **Bedrock API keys** (prefer short-term keys, max 12 hours, derived from IAM). Useful for migrating existing OpenAI-SDK code by changing the base URL and model ID.

### Docker / compute

Containers need only the AWS SDK and an IAM role; no GPU. That's why Bedrock apps run happily on Fargate or Lambda.

---

## PART F: Practical Implementation

> **Cost:** each test call costs a tiny amount (fractions of a rupee for short prompts on small models). Bigger models and long prompts cost more. Nothing keeps running after the call; no cleanup needed unless you enable logging or provisioned throughput (don't for this lab).

### 1. Prerequisites

SSO profile `learn`; boto3 recent enough to include the Converse API (`pip install -U boto3`); a Region where your chosen model is available (check the catalog).

### 2. Console

1. Open **Amazon Bedrock** in `ap-south-1` (or a Region with the model you want).
2. **Model catalog**: filter by provider/modality; open a model card: see model ID, context window, supported features, Regions, pricing link, EULA.
3. For Anthropic models, submit the one-time use-case form if prompted.
4. **Playgrounds → Chat**: select a model, send a prompt, adjust temperature/max tokens. Use **View API request** to see the equivalent API call.
5. **Settings → Model invocation logging**: see where logging would be configured (leave off for now).

### 3. CLI

```powershell
aws bedrock list-foundation-models --region ap-south-1 --profile learn `
  --query "modelSummaries[].[modelId,providerName]" --output table

aws bedrock list-inference-profiles --region ap-south-1 --profile learn `
  --query "inferenceProfileSummaries[].inferenceProfileId" --output table

aws bedrock-runtime converse --region ap-south-1 --profile learn `
  --model-id "<model-or-inference-profile-id>" `
  --messages '[{\"role\":\"user\",\"content\":[{\"text\":\"Explain RAG in one sentence.\"}]}]' `
  --inference-config '{\"maxTokens\":200,\"temperature\":0.3}'
```

| Command | Meaning |
|---|---|
| `list-foundation-models` | Models in this Region |
| `list-inference-profiles` | Cross-Region and application profiles you can call |
| `bedrock-runtime converse` | Run one model call |

### 4. Python project

```
bedrock-lab/
├── config.py         # REGION, MODEL_ID (read from env/Parameter Store)
├── list_models.py
├── ask.py            # converse call with error handling
└── requirements.txt  # boto3
```

`ask.py`:

```python
import os
import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

REGION = os.getenv("AWS_REGION", "ap-south-1")
MODEL_ID = os.environ["MODEL_ID"]   # set to a model/inference profile ID from list_models.py

runtime = boto3.Session(profile_name="learn").client(
    "bedrock-runtime", region_name=REGION,
    config=Config(retries={"max_attempts": 6, "mode": "adaptive"}, read_timeout=120),
)

def ask(question: str) -> str:
    try:
        r = runtime.converse(
            modelId=MODEL_ID,
            messages=[{"role": "user", "content": [{"text": question}]}],
            inferenceConfig={"maxTokens": 300, "temperature": 0.2},
        )
    except ClientError as e:
        code = e.response["Error"]["Code"]
        raise RuntimeError(f"Bedrock error {code}: {e.response['Error']['Message']}") from e
    u = r["usage"]
    print(f"[tokens in={u['inputTokens']} out={u['outputTokens']} latency={r['metrics']['latencyMs']} ms]")
    return r["output"]["message"]["content"][0]["text"]

if __name__ == "__main__":
    print(ask("Give three uses of embeddings in a RAG system."))
```

### 5. IAM permissions (least privilege)

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {"Effect": "Allow", "Action": ["bedrock:ListFoundationModels", "bedrock:ListInferenceProfiles"], "Resource": "*"},
    {"Effect": "Allow",
     "Action": ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
     "Resource": [
       "arn:aws:bedrock:ap-south-1::foundation-model/<model-id>",
       "arn:aws:bedrock:ap-south-1:<ACCOUNT_ID>:inference-profile/<profile-id>",
       "arn:aws:bedrock:*::foundation-model/<model-id>"
     ]}
  ]
}
```

For cross-Region profiles, allow the profile ARN **and** the foundation model ARNs in the destination Regions (hence the `*` Region on the last line, or list the Regions).

### 6. Network setup

Laptop: public endpoint. Private subnets: interface endpoint `com.amazonaws.ap-south-1.bedrock-runtime` (plus `bedrock-agent-runtime` for KBs/agents).

### 7. Security best practices

1. Least-privilege model ARNs; SCP allow-list of approved models.
2. VPC endpoints for production; endpoint policies.
3. Invocation logging only with a clear purpose, encrypted, access-restricted, with retention limits.
4. Guardrails for user-facing apps (Topic 15).
5. Treat model output as untrusted (validate JSON, never execute it blindly).
6. Don't put secrets or unnecessary PII in prompts.

### 8. Common errors

| Error | Cause | Fix |
|---|---|---|
| `AccessDeniedException` | IAM/SCP, or Anthropic use-case form not submitted | Check policy ARNs; submit form |
| `ValidationException: ... model identifier is invalid` / "on-demand throughput isn't supported" | Wrong ID, model not in Region, or model requires an inference profile | Use a listed model ID or the profile ID |
| `ThrottlingException` | Over RPM/TPM quota | Backoff + jitter, profiles, quota increase, batch |
| `ModelTimeoutException` / read timeout | Long generation | Increase client `read_timeout`, stream, reduce `maxTokens` |
| `ServiceUnavailableException` | Transient capacity | Retry with backoff |
| `ModelErrorException` | Model failed on input | Check input format/size |

### 9. Debugging

- Print `resp["usage"]` and `resp["metrics"]["latencyMs"]`.
- CloudWatch metrics (namespace `AWS/Bedrock`): Invocations, InvocationLatency, InputTokenCount, OutputTokenCount, InvocationThrottles, InvocationClientErrors.
- CloudTrail for who called which model (not content).
- Invocation logs (if enabled) for content-level debugging in dev.

### 10. Cost considerations

Pick the smallest model that passes your evaluation; cap output tokens; trim retrieved context; use prompt caching for long static prefixes; batch/Flex for offline work; tag application inference profiles for cost allocation; set budgets and CloudWatch alarms on token metrics.

### 11. Cleanup

Nothing persistent was created. If you enabled invocation logging or created provisioned throughput, disable/delete them.

### Development vs production

| Development | Production |
|---|---|
| Playground and ad-hoc scripts | Config-driven model IDs, evaluation before switching |
| Broad `bedrock:*` in sandbox | Model-ARN allow-lists, SCPs |
| Public endpoint | VPC endpoints |
| No guardrails | Guardrails, output validation, monitoring, budgets |

---

## PART G: Interview Preparation

**Question 1: What is Amazon Bedrock and why would an enterprise choose it over calling a model provider's API directly?**

**Answer:**
Bedrock is a fully managed AWS service that provides foundation models from Amazon and other providers through a unified API, plus managed RAG (Knowledge Bases), agents, guardrails, evaluation and customisation. Enterprises choose it because requests stay within AWS's security boundary: access is controlled with IAM and SCPs, traffic can stay private through VPC endpoints, data is encrypted with KMS, calls are audited with CloudTrail, and prompts aren't used to train models or shared with providers. It also gives model choice under one bill and integrates with existing AWS data in S3 and databases. A direct provider API means separate credentials to manage, data leaving AWS, and separate compliance reviews.

**Why:**
Interviewers want the security, governance and integration argument, not just "it hosts models".

**Real-world example:**
A bank approved Bedrock for a RAG assistant because it could enforce an SCP allow-list of models, use PrivateLink, and keep documents and logs encrypted with its own keys.

**Possible follow-up question:**
Does Bedrock use your prompts to train models?

**Follow-up answer:**
No. Bedrock doesn't use prompts or completions to train AWS or third-party models and doesn't share them with model providers. Invocation logging is off by default; if you enable it, logs go to your own CloudWatch or S3.

---

**Question 2: Explain the difference between on-demand, cross-Region inference, batch inference and Provisioned Throughput.**

**Answer:**
On-demand is pay-per-token on shared capacity, subject to per-model quotas; it's the default. Cross-Region inference uses an inference profile so Bedrock can route requests to other Regions in a geography (or globally) to get more throughput and resilience, priced at the source Region's rates; some models are only available that way. Batch inference processes JSONL files in S3 asynchronously at a discount, suited to offline jobs. Provisioned Throughput buys dedicated model units per hour for guaranteed throughput and is needed to serve some custom models. Bedrock also offers per-request service tiers (Standard, Priority, Flex) and a Reserved tier for supported models.

**Why:**
Choosing the right inference mode is a key cost and reliability decision.

**Real-world example:**
Real-time chat on on-demand with a cross-Region profile, nightly classification of 50,000 documents via batch inference.

**Possible follow-up question:**
What compliance question does cross-Region inference raise?

**Follow-up answer:**
Prompts and outputs may be processed in another Region within the profile's geography (or any Region for global profiles), even though data at rest stays in the source Region. For strict data residency you need in-Region inference or a geography the compliance team approves, and you can restrict profiles and Regions with IAM/SCP conditions.

---

**Question 3: Your Bedrock-based chatbot gets `ThrottlingException` during peak hours. What do you do?**

**Answer:**
Short term: make sure the SDK retries with exponential backoff and jitter (adaptive retry mode), and stream responses so users see progress. Then add capacity: use a cross-Region inference profile, request quota increases for requests and tokens per minute, and consider the Priority tier for critical traffic or Provisioned/Reserved capacity for predictable load. Reduce demand: trim prompt length and retrieved context, cap output tokens, cache repeated answers or prompt prefixes, route simple requests to a smaller model, and move non-interactive work to batch or Flex. Monitor `InvocationThrottles` and token metrics in CloudWatch with alarms.

**Why:**
Throttling is the most common Bedrock production issue.

**Real-world example:**
A support bot that hit TPM limits because each request carried 20 retrieved chunks; reranking to 5 chunks cut tokens by 70% and removed most throttles.

**Possible follow-up question:**
How do quotas relate to tokens?

**Follow-up answer:**
Bedrock has tokens-per-minute quotas per model and Region in addition to requests per minute. Long prompts and large `maxTokens` consume quota quickly, so throughput depends heavily on prompt and output size, not just request count.

---

**Question 4: How would you design your application so you can switch Bedrock models easily?**

**Answer:**
Use the Converse API, which provides one request/response format across models, so switching is mostly a model ID change. Keep model IDs and inference parameters in configuration (Parameter Store or AppConfig), not code. Wrap model calls behind a small interface in the app (or use LangChain's `ChatBedrockConverse`). Maintain an evaluation dataset and run automated evaluations (Bedrock model evaluation or your own LLM-as-judge) before switching. Use application inference profiles to track cost per model/app, roll out gradually with feature flags, and monitor quality, latency and cost after the switch.

**Why:**
Models change quickly; abstraction plus evaluation is what makes switching safe.

**Real-world example:**
A team moved from a large model to a smaller, cheaper one for summarisation after evaluation showed equal quality, cutting cost by more than half via a config change.

**Possible follow-up question:**
What can break when switching models even with Converse?

**Follow-up answer:**
Prompt behaviour differs between models (formatting, verbosity, refusal style), tool-calling reliability varies, context window and max output differ, some features (vision, document input, caching, specific parameters) aren't supported everywhere, and structured output may need adjusted prompts or validation. That's why evaluation is mandatory.

---

## PART H: Production Notes and Troubleshooting

### Production recommendations

- Converse API + config-driven model IDs + evaluation gates.
- VPC endpoints, least-privilege model ARNs, SCP allow-lists.
- Guardrails for user-facing content.
- Streaming for UX; timeouts and retries tuned.
- Cost and usage dashboards from token metrics; application inference profiles with tags.
- Model lifecycle tracking (deprecation notices).

### Security vulnerabilities and prevention

| Risk | Prevention |
|---|---|
| Prompt injection via user input or retrieved documents | Guardrails prompt-attack filter, separating instructions from data, least-privilege tools |
| Sensitive data in logs | Logging only when needed; KMS, access controls, retention |
| Unapproved/expensive models used | IAM resource ARNs, SCPs |
| Leaked Bedrock API keys | Prefer IAM roles; short-term API keys only; restrict API key creation |
| Trusting model output | Validate structured output; never execute generated code without sandboxing |

### Performance and scalability

Streaming, smaller models for simple tasks, prompt caching, concise context, cross-Region profiles, connection reuse, and async/batch for offline work.

### Common mistakes

Hard-coding model IDs; ignoring Region availability; huge prompts; no retry/backoff; forgetting inference profile permissions; enabling invocation logging to an unprotected bucket.

### Troubleshooting table

| Symptom | Check |
|---|---|
| Works in us-east-1, fails in Mumbai | Model availability; use profile ID; Region in client |
| Access denied only for one model | Policy ARNs; Anthropic form; SCP |
| Slow responses | Output length, model size, streaming, TTFT vs total time |
| Cost spike | Token metrics per model, prompt size growth, retry storms |

### Cost optimisation and fault tolerance

Bedrock is regional and multi-AZ; use cross-Region profiles for resilience; optimise cost via model choice, tokens, caching, batch/Flex, and budgets.

---

## PART I: Quick Revision

**Important points**

1. Bedrock = managed foundation models + RAG, agents, guardrails, evaluation, customisation.
2. Endpoints: `bedrock` (control), `bedrock-runtime` (inference), `bedrock-agent` / `bedrock-agent-runtime` (KBs, agents).
3. Prompts aren't used for training or shared with providers; IAM, VPC endpoints, KMS, CloudTrail apply.
4. Serverless models are available by default; control access with IAM/SCPs (Anthropic needs a one-time use-case form).
5. Inference options: on-demand (Standard/Priority/Flex), cross-Region profiles, batch, Provisioned/Reserved.
6. Throttling and cost are driven by tokens: control prompt and output size.

**Key terminology:** foundation model, model ID, inference profile, cross-Region inference, on-demand, Provisioned Throughput, batch inference, service tiers, tokens, context window, prompt caching, invocation logging, Custom Model Import, Bedrock API key.

**Interview concepts:** why Bedrock, inference options, throttling response, model switching, data privacy.

**Real-world takeaway:** treat the model as a swappable dependency: Converse API, config-driven IDs, evaluation gates, and token-aware cost control.

**Common mistakes:** wrong Region/model ID, missing profile permissions, no backoff, oversized prompts.

**Production considerations:** VPC endpoints, SCP allow-lists, guardrails, streaming, dashboards, lifecycle management.

**Next topic:** [Topic 11: Bedrock Model Access and APIs: Converse API and InvokeModel API](11-bedrock-apis.md)

---

### References

- [What is Amazon Bedrock?](https://docs.aws.amazon.com/bedrock/latest/userguide/what-is-bedrock.html)
- [Simplified model access in Amazon Bedrock](https://aws.amazon.com/blogs/security/simplified-amazon-bedrock-model-access/)
- [Cross-Region inference](https://docs.aws.amazon.com/bedrock/latest/userguide/cross-region-inference.html)
- [Data protection in Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/data-protection.html)
- [Batch inference](https://docs.aws.amazon.com/bedrock/latest/userguide/batch-inference.html)
- [Monitoring Bedrock with CloudWatch](https://docs.aws.amazon.com/bedrock/latest/userguide/monitoring.html)
- [Responses API on Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-responses-api.html)
- [Amazon Bedrock pricing](https://aws.amazon.com/bedrock/pricing/)
