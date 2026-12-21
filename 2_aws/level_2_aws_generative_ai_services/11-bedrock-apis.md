# Topic 11: Bedrock Model Access and APIs: Converse API and InvokeModel API

**Level 2: AWS Generative AI Services** · Topic 11 of 42 · Previous: [Topic 10: Bedrock Architecture and Foundation Models](10-bedrock-architecture.md) · Next: [Topic 12: Titan Embeddings](12-bedrock-embeddings.md)

---

## PART A: Topic Overview

### 1. What are the Bedrock runtime APIs?

The `bedrock-runtime` endpoint is where your code actually talks to a model. It offers two families of operations:

| API | One-line description |
|---|---|
| **Converse / ConverseStream** | One consistent, message-based request and response format for all chat-capable models, with built-in support for system prompts, multi-turn chat, tool use, images/documents, guardrails and structured output |
| **InvokeModel / InvokeModelWithResponseStream** | Send the model's **native** JSON body (each provider's own format) and get its native JSON response |

Bedrock also exposes **OpenAI-compatible** Chat Completions and Responses APIs and, for Anthropic models, a Messages API path, but Converse and InvokeModel are the core AWS APIs you must know.

Analogy: Converse is a universal travel adapter (one plug shape works in every country's socket). InvokeModel is using each country's own plug: more control, but you carry a different plug for every country.

### 2. Why is this important for an AI engineer?

Almost every Bedrock application, LangChain integration and agent framework ends up calling Converse or InvokeModel. Knowing the request shape, the response shape, streaming, tool use, token usage, errors and retries is daily work, and interviewers ask "Converse vs InvokeModel" often.

### 3. What problem does it solve?

| Problem | Solution |
|---|---|
| Every provider has a different JSON format | Converse normalises messages, roles, content blocks and parameters |
| Switching models means rewriting code | With Converse, mostly only `modelId` changes |
| Users wait for full answers | ConverseStream / InvokeModelWithResponseStream send tokens as they're generated |
| Models must call your functions | Converse tool use (`toolConfig`) |
| You need valid JSON | Structured outputs (`outputConfig` with a JSON schema) on supported models, or tool use |
| Embeddings and image models don't chat | InvokeModel with their native body |

### 4. Where is it used?

Chatbots, RAG answer generation, document extraction to JSON, agents with tools, embedding pipelines (InvokeModel), image generation (InvokeModel), evaluation scripts.

### 5. Why do organisations care?

A uniform API means less vendor-specific code, easier model evaluation and switching, and consistent logging of token usage for cost control.

### 6. Advantages and limitations

| | Converse | InvokeModel |
|---|---|---|
| Advantages | Same code across models; tool use, documents, images, guardrails, structured output built in; returns usage and latency | Access to every model type (embeddings, images, rerank) and every native parameter; matches provider docs exactly |
| Limitations | Only message-based (chat/text) models; some model-specific parameters need `additionalModelRequestFields` | Different body per provider; you parse native responses yourself; harder to switch models |

### 7. When to use which?

| Situation | Use |
|---|---|
| Chat, Q&A, summarisation, RAG generation, agents | **Converse / ConverseStream** |
| Embeddings (Titan, Cohere) | **InvokeModel** |
| Image generation | **InvokeModel** |
| A native-only feature or exact provider format | InvokeModel (or Converse with `additionalModelRequestFields`) |
| Migrating existing OpenAI SDK code | OpenAI-compatible endpoint with a Bedrock API key |

---

## PART B: Important Concepts

### 1. Converse request structure

| Field | Purpose |
|---|---|
| `modelId` | Model ID, inference profile ID/ARN, or provisioned/custom model ARN |
| `messages` | List of `{role: "user"|"assistant", content: [blocks]}`; must alternate and start with `user` |
| `system` | List of system blocks (`{"text": ...}`), plus cache points or guard content where supported |
| `inferenceConfig` | `maxTokens`, `temperature`, `topP`, `stopSequences` |
| `toolConfig` | Tool definitions (`toolSpec` with JSON schema) and `toolChoice` (`auto`, `any`, or a specific tool) |
| `guardrailConfig` | Guardrail ID, version, trace (Topic 15) |
| `outputConfig` | Structured output: `textFormat` with a JSON schema (supported models) |
| `additionalModelRequestFields` | Provider-specific parameters (e.g. `top_k`) |
| `promptVariables` | Values for prompt-management templates |
| `requestMetadata` | Key/value tags that appear in invocation logs |
| `performanceConfig` | Latency-optimised inference (supported models) |
| `serviceTier` | Standard / Priority / Flex (supported models) |

### 2. Content blocks

| Block | Use |
|---|---|
| `text` | Plain text |
| `image` | Image bytes (png, jpeg, gif, webp) for vision models |
| `document` | PDF, CSV, DOCX, HTML, TXT, MD and more, for models that support documents |
| `video` | Video for supported models |
| `toolUse` | Model's request to call a tool (in assistant messages) |
| `toolResult` | Your tool's result (in user messages) |
| `cachePoint` | Marks the end of a cacheable prefix (prompt caching on supported models) |
| `guardContent` | Text to be evaluated by guardrails selectively |
| `reasoningContent` | Model reasoning blocks for models with extended thinking |

### 3. Converse response structure

| Field | Meaning |
|---|---|
| `output.message` | The assistant message (content blocks: text and/or toolUse) |
| `stopReason` | `end_turn`, `tool_use`, `max_tokens`, `stop_sequence`, `guardrail_intervened`, `content_filtered` |
| `usage` | `inputTokens`, `outputTokens`, `totalTokens` (+ cache read/write tokens when caching is used) |
| `metrics.latencyMs` | Server-side latency |
| `trace` | Guardrail trace if requested |

Always check `stopReason`. `max_tokens` means the answer was cut off; `tool_use` means you must run a tool and call again.

### 4. Streaming events (ConverseStream)

`messageStart` → `contentBlockStart` → many `contentBlockDelta` (text or tool input fragments) → `contentBlockStop` → `messageStop` (contains `stopReason`) → `metadata` (usage and metrics). Stream errors arrive as exception events in the stream (e.g. throttling, validation).

### 5. Tool use loop

```mermaid
sequenceDiagram
    participant App
    participant Bedrock as Converse API
    participant Tool as Your function (e.g. get_order_status)
    App->>Bedrock: messages + toolConfig
    Bedrock-->>App: stopReason=tool_use, toolUse{name, input, toolUseId}
    App->>Tool: run with input
    Tool-->>App: result
    App->>Bedrock: messages + assistant toolUse + user toolResult(toolUseId)
    Bedrock-->>App: stopReason=end_turn, final text answer
```

The model never runs your code. It only asks; your app executes and returns results. That's why you must validate tool inputs and enforce permissions.

### 6. InvokeModel request/response

| Field | Meaning |
|---|---|
| `modelId` | Model or profile |
| `body` | Native JSON body (bytes/string) |
| `contentType`, `accept` | Usually `application/json` |
| Response `body` | Streaming body; read and `json.loads` it |

Native body examples:

| Model family | Body shape (simplified) |
|---|---|
| Anthropic Claude | `{"anthropic_version": "bedrock-2023-05-31", "max_tokens": ..., "system": "...", "messages": [...]}` |
| Amazon Titan Text Embeddings V2 | `{"inputText": "...", "dimensions": 1024, "normalize": true}` |
| Amazon Nova (text) | `{"schemaVersion": "messages-v1", "messages": [...], "inferenceConfig": {...}}` |
| Others | See each model's parameter page |

### 7. Inference parameters

| Parameter | Effect | Typical value |
|---|---|---|
| `temperature` | Randomness | 0–0.3 for extraction/RAG; 0.7+ for creative |
| `topP` | Nucleus sampling cutoff | Leave default or tune temperature only |
| `maxTokens` | Max output tokens | As small as the task allows |
| `stopSequences` | Stop generation at strings | Delimiters in templates |

Some newer models restrict setting both `temperature` and `topP`; check the model page.

### 8. Multi-turn conversations

Converse is **stateless**: send the full history each time (or a trimmed/summarised version). Your app stores history (e.g. DynamoDB, Topic 23). Long histories cost tokens on every call.

### 9. Prompt caching

For supported models, insert a `cachePoint` after a long, stable prefix (system prompt, tool definitions, a long document). Later requests reusing that prefix within the cache TTL read it from cache at a discount and lower latency. `usage` shows `cacheReadInputTokens` / `cacheWriteInputTokens`.

### 10. Errors

| Exception | HTTP | Retry? |
|---|---|---|
| `ValidationException` | 400 | No; fix the request |
| `AccessDeniedException` | 403 | No; fix IAM/SCP/model access |
| `ResourceNotFoundException` | 404 | No; wrong ID/Region |
| `ThrottlingException` | 429 | Yes, backoff + jitter |
| `ModelTimeoutException` | 408 | Maybe; shorten request/stream |
| `ModelNotReadyException` | 429 | Yes |
| `ServiceUnavailableException` / `InternalServerException` | 503/500 | Yes |
| `ModelErrorException` | 424 | Check input |

### 11. Comparison: Converse vs InvokeModel vs OpenAI-compatible

| | Converse | InvokeModel | OpenAI-compatible |
|---|---|---|---|
| Format | AWS unified | Provider-native | OpenAI Chat Completions / Responses |
| Auth | SigV4 (IAM) | SigV4 (IAM) | Bedrock API key (or SigV4 where supported) |
| Model coverage | Chat/text models | All models | Supported models |
| Tool use | Yes (unified) | Native per provider | OpenAI style |
| Best for | New Bedrock apps | Embeddings, images, native features | Migrating OpenAI SDK code |

---

## PART C: Visual Learning

> Official diagrams are on the linked pages; diagrams here are Mermaid.

### Diagram 1: Which API?

```mermaid
flowchart TD
    Q{"What are you calling?"} -->|"Chat / text generation"| C["Converse (or ConverseStream for UX)"]
    Q -->|"Embeddings, images, rerank"| I["InvokeModel"]
    Q -->|"Existing OpenAI SDK code"| O["OpenAI-compatible endpoint + Bedrock API key"]
    C --> T{"Need tools or JSON?"}
    T -->|"Tools"| TC["toolConfig"]
    T -->|"Strict JSON"| SO["outputConfig JSON schema (supported models)"]
```

Official reference: [Carry out a conversation with the Converse API operations](https://docs.aws.amazon.com/bedrock/latest/userguide/conversation-inference.html)

**Explanation:** start from what the model does; pick Converse for chat-type work, InvokeModel for non-chat models.

### Diagram 2: Streaming timeline

```mermaid
sequenceDiagram
    participant U as Browser
    participant API as FastAPI
    participant B as ConverseStream
    U->>API: POST /chat
    API->>B: converse_stream(...)
    B-->>API: messageStart
    loop tokens
        B-->>API: contentBlockDelta(text)
        API-->>U: chunk
    end
    B-->>API: messageStop(stopReason)
    B-->>API: metadata(usage, latency)
```

Official reference: [Tool use with the Converse API](https://docs.aws.amazon.com/bedrock/latest/userguide/tool-use.html)

**Explanation:** the first chunk arrives quickly (time to first token), so the user sees text immediately; usage arrives at the end in `metadata`.

---

## PART D: AI Engineering Use Case

### Business problem

An e-commerce support assistant must answer order questions using live order data, stream answers to the chat widget, and return a structured ticket summary (JSON) to the CRM after each conversation.

### Services involved

Bedrock Converse/ConverseStream (tool use + structured output), FastAPI on ECS, DynamoDB (conversation history), internal Orders API, CloudWatch.

### Architecture

```mermaid
flowchart LR
    W["Chat widget"] -->|"SSE stream"| F["FastAPI (ECS task role)"]
    F -->|"ConverseStream + toolConfig"| B["Bedrock"]
    B -->|"toolUse: get_order_status"| F
    F --> O["Orders API"]
    F --> D["DynamoDB: chat history"]
    F -->|"Converse + outputConfig JSON schema"| B2["Bedrock (small model)"]
    B2 --> CRM["CRM ticket"]
```

### Flow

1. User asks "Where is order 1234?".
2. FastAPI loads history from DynamoDB, calls ConverseStream with a `get_order_status` tool.
3. Model responds with `toolUse`; FastAPI validates the order belongs to the logged-in user, calls the Orders API, sends `toolResult`.
4. Model streams the final answer; FastAPI forwards chunks to the browser.
5. At conversation end, a small model gets the transcript with a JSON schema and returns `{intent, order_id, resolved, sentiment}` for the CRM.

### Why this design

Converse gives one format for both models, tool use keeps data fresh (no hallucinated order statuses), streaming improves perceived latency, and structured output removes brittle JSON parsing.

### Failure handling

| Failure | Handling |
|---|---|
| Tool error | Return `toolResult` with `status: "error"` and a message; model explains politely |
| Model calls tool with another user's order ID | Authorisation check in your code; never trust tool input |
| `max_tokens` stop | Raise `maxTokens` or ask for a shorter format |
| Throttling mid-stream | Retry the call; show "retrying" in UI |
| Invalid JSON (unsupported model) | Validate with Pydantic; retry once with the error message |

### Security and performance

Tool inputs validated; least-privilege IAM for both models; history trimmed to last N turns; prompt caching for the long system prompt + tool definitions.

---

## PART E: Integration with AI Engineering Technologies

### boto3: Converse with system prompt and history

```python
import boto3

rt = boto3.Session(profile_name="learn").client("bedrock-runtime", region_name="ap-south-1")
MODEL_ID = "<model-or-inference-profile-id>"

history = [
    {"role": "user", "content": [{"text": "My name is Bharadwaj."}]},
    {"role": "assistant", "content": [{"text": "Nice to meet you, Bharadwaj!"}]},
    {"role": "user", "content": [{"text": "What's my name?"}]},
]
resp = rt.converse(
    modelId=MODEL_ID,
    system=[{"text": "You are a helpful, brief assistant."}],
    messages=history,
    inferenceConfig={"maxTokens": 200, "temperature": 0.2},
)
print(resp["stopReason"], resp["output"]["message"]["content"][0]["text"])
```

### boto3: ConverseStream

```python
stream = rt.converse_stream(
    modelId=MODEL_ID,
    messages=[{"role": "user", "content": [{"text": "Explain vector databases in 5 lines."}]}],
    inferenceConfig={"maxTokens": 300},
)
for event in stream["stream"]:
    if "contentBlockDelta" in event:
        print(event["contentBlockDelta"]["delta"].get("text", ""), end="", flush=True)
    elif "messageStop" in event:
        print("\nstop:", event["messageStop"]["stopReason"])
    elif "metadata" in event:
        print("usage:", event["metadata"]["usage"])
```

### boto3: tool use loop

```python
import json

def get_order_status(order_id: str) -> dict:
    return {"order_id": order_id, "status": "shipped", "eta": "2 days"}   # stand-in for a real API

tool_config = {"tools": [{"toolSpec": {
    "name": "get_order_status",
    "description": "Look up the status of an order by its ID.",
    "inputSchema": {"json": {"type": "object",
                             "properties": {"order_id": {"type": "string"}},
                             "required": ["order_id"]}}}}]}

messages = [{"role": "user", "content": [{"text": "Where is order 1234?"}]}]
while True:
    r = rt.converse(modelId=MODEL_ID, messages=messages, toolConfig=tool_config,
                    inferenceConfig={"maxTokens": 400})
    msg = r["output"]["message"]
    messages.append(msg)
    if r["stopReason"] != "tool_use":
        print(msg["content"][0]["text"])
        break
    results = []
    for block in msg["content"]:
        if "toolUse" in block:
            tu = block["toolUse"]
            out = get_order_status(**tu["input"])          # validate inputs in real code!
            results.append({"toolResult": {"toolUseId": tu["toolUseId"],
                                           "content": [{"json": out}]}})
    messages.append({"role": "user", "content": results})
```

### boto3: structured output (supported models)

```python
schema = {"type": "object",
          "properties": {"intent": {"type": "string"}, "resolved": {"type": "boolean"}},
          "required": ["intent", "resolved"], "additionalProperties": False}
r = rt.converse(
    modelId=MODEL_ID,
    messages=[{"role": "user", "content": [{"text": "Summarise: customer asked for refund, agent approved it."}]}],
    outputConfig={"textFormat": {"type": "json_schema",
                                 "structure": {"jsonSchema": {"schema": json.dumps(schema), "name": "ticket"}}}},
)
print(json.loads(r["output"]["message"]["content"][0]["text"]))
```

### boto3: InvokeModel for embeddings

```python
body = {"inputText": "What is Amazon S3?", "dimensions": 512, "normalize": True}
r = rt.invoke_model(modelId="amazon.titan-embed-text-v2:0", body=json.dumps(body),
                    contentType="application/json", accept="application/json")
vec = json.loads(r["body"].read())["embedding"]
print(len(vec))
```

### FastAPI streaming endpoint

```python
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

app = FastAPI()

class Ask(BaseModel):
    question: str

@app.post("/chat")
def chat(req: Ask):
    def gen():
        s = rt.converse_stream(modelId=MODEL_ID,
                               messages=[{"role": "user", "content": [{"text": req.question}]}],
                               inferenceConfig={"maxTokens": 500})
        for ev in s["stream"]:
            if "contentBlockDelta" in ev:
                yield ev["contentBlockDelta"]["delta"].get("text", "")
    return StreamingResponse(gen(), media_type="text/plain")
```

(boto3 is synchronous; in a sync `def` route FastAPI runs it in a threadpool. For high concurrency consider `aioboto3` or limiting workers.)

### LangChain / LangGraph

```python
from langchain_aws import ChatBedrockConverse
from langchain_core.tools import tool

@tool
def get_order_status(order_id: str) -> str:
    """Look up an order's status."""
    return "shipped"

llm = ChatBedrockConverse(model=MODEL_ID, region_name="ap-south-1", temperature=0)
llm_tools = llm.bind_tools([get_order_status])
print(llm_tools.invoke("Where is order 1234?").tool_calls)
```

`ChatBedrockConverse` maps LangChain messages and tools to Converse. LangGraph's prebuilt ReAct agent can use it directly.

### OpenAI SDK against Bedrock

```python
# pip install openai ; set OPENAI_API_KEY to a short-term Bedrock API key
from openai import OpenAI
client = OpenAI(base_url="https://bedrock-runtime.ap-south-1.amazonaws.com/openai/v1")
r = client.chat.completions.create(model="<supported-model-id>",
                                   messages=[{"role": "user", "content": "Hi"}])
print(r.choices[0].message.content)
```

Check model support and Region for the OpenAI-compatible endpoints before relying on them.

---

## PART F: Practical Implementation

> **Cost:** pennies for short prompts on small models. Tool-use loops make several calls each; watch `usage`. No persistent resources.

### 1. Prerequisites

Topic 10 lab working; a chat model and its ID (or profile ID) that works in your Region; Titan Text Embeddings V2 available in your Region (or use another Region for the embedding exercise).

### 2. Console

Playground → Chat → choose model → enter a system prompt → send → **View API request** to see the Converse JSON. Try changing temperature and max tokens and compare outputs.

### 3. CLI

```powershell
aws bedrock-runtime converse --profile learn --region ap-south-1 `
  --model-id "<model-id>" `
  --system '[{\"text\":\"Answer in one sentence.\"}]' `
  --messages '[{\"role\":\"user\",\"content\":[{\"text\":\"What is an embedding?\"}]}]'

aws bedrock-runtime invoke-model --profile learn --region ap-south-1 `
  --model-id amazon.titan-embed-text-v2:0 `
  --body '{\"inputText\":\"hello\",\"dimensions\":256}' `
  --cli-binary-format raw-in-base64-out out.json
```

`--cli-binary-format raw-in-base64-out` lets you pass the JSON body as plain text (AWS CLI v2).

### 4. Project structure

```
bedrock-apis-lab/
├── llm.py          # converse(), stream(), with retries and usage logging
├── tools.py        # tool functions + JSON schemas
├── agent_loop.py   # tool-use loop
├── embed.py        # InvokeModel embeddings
├── api.py          # FastAPI streaming endpoint
└── .env.example    # MODEL_ID, AWS_REGION (no secrets)
```

### 5. Configuration

```python
from botocore.config import Config
cfg = Config(retries={"max_attempts": 8, "mode": "adaptive"},
             connect_timeout=5, read_timeout=300)   # long generations need longer read timeouts
```

### 6. IAM

```json
{
  "Effect": "Allow",
  "Action": ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
  "Resource": [
    "arn:aws:bedrock:*::foundation-model/<chat-model-id>",
    "arn:aws:bedrock:ap-south-1::foundation-model/amazon.titan-embed-text-v2:0",
    "arn:aws:bedrock:ap-south-1:<ACCOUNT_ID>:inference-profile/<profile-id>"
  ]
}
```

Converse is authorised by `bedrock:InvokeModel`; ConverseStream by `bedrock:InvokeModelWithResponseStream`.

### 7. Network

Same as Topic 10: public endpoint from laptop; `bedrock-runtime` interface endpoint in VPCs.

### 8. Security

Validate tool inputs; authorise every tool action for the end user; don't put secrets in prompts; limit history; treat model output as untrusted; use guardrails for user-facing chat.

### 9. Common errors

| Error | Cause | Fix |
|---|---|---|
| `ValidationException: A conversation must start with a user message` | History order wrong | Start with `user`, alternate roles |
| `ValidationException ... toolResult ... toolUse` | Missing/mismatched `toolUseId` | Return a toolResult for every toolUse ID |
| `ValidationException: model doesn't support tool use / documents` | Feature not supported by model | Check supported features table |
| `Malformed input request` on InvokeModel | Wrong native body | Use the model's parameter page |
| Truncated answers | `stopReason=max_tokens` | Increase `maxTokens` |
| `ReadTimeoutError` | Long generation | Raise `read_timeout` or stream |

### 10. Debugging

Log `stopReason`, `usage`, `latencyMs`, model ID, and a request ID (`resp["ResponseMetadata"]["RequestId"]`). In dev, print the full `messages` list when validation fails.

### 11. Cost

Tool loops and long histories multiply input tokens. Use prompt caching for long static prefixes, trim history, and pick smaller models for structured extraction.

### 12. Cleanup

Nothing to delete. Delete `out.json` if you don't need it.

### Development vs production

| Dev | Prod |
|---|---|
| Print statements | Structured logs with usage + request IDs |
| Unbounded loops | Max tool iterations (e.g. 5) and timeouts |
| Trust tool input | Validate + authorise |
| Full history | Trimmed/summarised history |

---

## PART G: Interview Preparation

**Question 1: What is the difference between the Converse API and InvokeModel?**

**Answer:**
Converse provides a single, consistent message-based format for all chat-capable Bedrock models: messages with roles and content blocks, a system field, inference config, tool use, guardrail config and structured output, and it returns normalised output with `stopReason`, token `usage` and latency. InvokeModel sends the provider's native JSON body and returns the native response, so the format changes per model. Converse is preferred for chat and text generation because switching models is mostly a `modelId` change. InvokeModel is needed for non-chat models like embeddings and image generation, or for native features.

**Why:**
It shows you understand portability and the practical API choice.

**Real-world example:**
An app used Converse for answer generation (switching between two model families via config) and InvokeModel for Titan embeddings.

**Possible follow-up question:**
How do you pass a provider-specific parameter through Converse?

**Follow-up answer:**
Use `additionalModelRequestFields` (for example `top_k` for some models) and `additionalModelResponseFieldPaths` to retrieve extra native response fields.

---

**Question 2: Walk me through how tool use works with Converse.**

**Answer:**
You pass `toolConfig` with each tool's name, description and JSON input schema. If the model decides to use a tool, the response has `stopReason: tool_use` and a `toolUse` block with a name, input and `toolUseId`. Your application validates the input, checks the user is allowed to perform that action, runs the function, and appends the assistant message plus a user message containing a `toolResult` with the same `toolUseId`. Then you call Converse again. You loop until `stopReason` is `end_turn`, with a maximum number of iterations to prevent runaway loops. The model never executes code itself.

**Why:**
Tool use is the foundation of agents.

**Real-world example:**
A support bot calling `get_order_status` and `create_return` tools, with authorisation checks so a user can only access their own orders.

**Possible follow-up question:**
How do you force the model to use a specific tool?

**Follow-up answer:**
Set `toolChoice` to `{"tool": {"name": "..."}}`, or `{"any": {}}` to force some tool. This is also a classic way to get structured JSON from models without native structured-output support.

---

**Question 3: How would you get reliable JSON output from a Bedrock model?**

**Answer:**
Prefer native structured outputs: Converse `outputConfig.textFormat` with a JSON schema, on supported models, which constrains output to the schema. Otherwise, define a tool whose input schema is the desired JSON and force that tool with `toolChoice`. In both cases, still validate with Pydantic in the application, handle `max_tokens` truncation, use low temperature, and retry once with the validation error if it fails.

**Why:**
Extraction pipelines break on malformed JSON.

**Real-world example:**
An invoice extractor returning vendor, amount, date and line items as schema-valid JSON for direct insertion into a database.

**Possible follow-up question:**
Why validate if the model guarantees the schema?

**Follow-up answer:**
Schema validity isn't semantic correctness: values can still be wrong, and business rules (amount > 0, valid dates, IDs that exist) need checking. Defence in depth also protects you when switching to a model without the feature.

---

**Question 4: Users complain your chatbot feels slow. Responses take 8 seconds. What do you change at the API level?**

**Answer:**
Switch to ConverseStream so users see tokens after the time to first token rather than waiting for the full answer. Reduce input size (trim history, fewer retrieved chunks) and output size (`maxTokens`, ask for concise answers). Use prompt caching for long static prefixes. Route simple questions to a smaller, faster model. Consider latency-optimised inference or the Priority tier on supported models. Measure TTFT and total latency separately in CloudWatch or your own metrics.

**Why:**
Perceived latency is a core UX metric for LLM apps.

**Real-world example:**
Streaming plus trimming context from 8,000 to 2,500 tokens cut TTFT from 3 s to under 1 s.

**Possible follow-up question:**
What's the catch with streaming and guardrails?

**Follow-up answer:**
Guardrails on streamed output evaluate in chunks; in synchronous mode the response is buffered until checked (higher latency but safer); in asynchronous mode chunks are sent while checks run, so some content might be shown before an intervention. Choose based on risk.

---

## PART H: Production Notes and Troubleshooting

### Production recommendations

- Wrap Converse in one module with retries, timeouts, usage logging and model ID from config.
- Cap tool-loop iterations and total tokens per request.
- Stream to users; buffer server-side only when required for safety.
- Use structured outputs + Pydantic for extraction.
- Prompt caching for long system prompts and tool definitions.

### Security vulnerabilities

| Risk | Prevention |
|---|---|
| Tool abuse via prompt injection | Authorise each tool call against the end user; least-privilege backend credentials |
| Excessive agency | Read-only tools by default; human approval for destructive actions |
| Data leakage via history | Per-user history isolation; trimming; PII redaction |
| Executing generated code | Sandbox or forbid |

### Performance and scalability

Reuse clients; set connection pool size (`max_pool_connections`) for concurrency; async wrappers or threadpools; streaming; smaller models for sub-tasks.

### Common mistakes

Not checking `stopReason`; not handling `max_tokens`; using InvokeModel bodies with the wrong format; infinite tool loops; long histories; parsing JSON without validation.

### Troubleshooting

| Symptom | Check |
|---|---|
| Answers cut off | `stopReason` = `max_tokens` |
| Tool never called | Tool description clarity; `toolChoice`; model supports tools |
| Same tool called repeatedly | Return clear results/errors; iteration cap |
| Stream stops with error | Exception event in stream; retry |
| Costs high on chat | `usage.inputTokens` growth with history |

### Cost optimisation and fault tolerance

Cache, trim, right-size models, batch offline work; retries with jitter, cross-Region profiles, graceful degradation (fallback model) on repeated failures.

---

## PART I: Quick Revision

**Important points**

1. Converse = unified chat API; InvokeModel = native body; both on `bedrock-runtime`.
2. Converse returns `stopReason`, `usage`, `metrics.latencyMs`.
3. Converse is stateless: you send history.
4. Tool use loop: `tool_use` → run tool → `toolResult` with same `toolUseId` → repeat.
5. Structured output via `outputConfig` JSON schema (supported models) or forced tool.
6. Streaming for latency; prompt caching for long prefixes.
7. IAM: `bedrock:InvokeModel` (Converse), `bedrock:InvokeModelWithResponseStream` (streaming).

**Key terminology:** Converse, ConverseStream, InvokeModel, content block, toolConfig, toolUse, toolResult, stopReason, inferenceConfig, outputConfig, cachePoint, additionalModelRequestFields.

**Interview concepts:** Converse vs InvokeModel, tool loop, reliable JSON, latency improvements.

**Real-world takeaway:** write one well-tested Converse wrapper and reuse it everywhere.

**Common mistakes:** ignoring `stopReason`, wrong message order, missing toolResult IDs, unvalidated tool inputs.

**Production considerations:** retries, timeouts, iteration caps, usage logging, caching, streaming.

**Next topic:** [Topic 12: Amazon Titan Embeddings](12-bedrock-embeddings.md)

---

### References

- [Converse API operations](https://docs.aws.amazon.com/bedrock/latest/userguide/conversation-inference.html)
- [Tool use with the Converse API](https://docs.aws.amazon.com/bedrock/latest/userguide/tool-use.html)
- [Inference using the Invoke API](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-api.html)
- [Prompt caching](https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-caching.html)
- [Structured outputs on Amazon Bedrock (AWS ML blog)](https://aws.amazon.com/blogs/machine-learning/structured-outputs-on-amazon-bedrock-schema-compliant-ai-responses/)
- [Responses API on Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-responses-api.html)
