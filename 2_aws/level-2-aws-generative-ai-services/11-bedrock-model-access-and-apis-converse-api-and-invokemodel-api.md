# Topic 11: Bedrock Model Access and APIs – Converse API and InvokeModel API

> Level 2 — AWS Generative AI Services · AWS AI Engineering roadmap · Target experience: 3–5 years

## 1. Topic overview

Bedrock Runtime exposes inference APIs. Converse provides a consistent message-oriented interface across supported models; InvokeModel exposes model-specific request and response payloads.

## 2. Architecture and important concepts

```mermaid
flowchart LR
  A[Request or event] --> B[Bedrock Model Access and APIs – Converse API and InvokeModel API]
  B --> C[Policy / processing / integration]
  C --> D[AI application outcome]
```

**How to interpret the flow:** Handle throttling, timeouts, malformed output and token limits. Converse reduces payload differences but not every model feature is identical; InvokeModel requires model-specific JSON parsing.

## 3. AI Engineering use case

Use Converse for a common chat/tool workflow across supported models. Use InvokeModel when a model-specific feature or payload is required and the application accepts tighter coupling.

## 4. Production considerations

Handle throttling, timeouts, malformed output and token limits. Converse reduces payload differences but not every model feature is identical; InvokeModel requires model-specific JSON parsing.

- **Security:** Apply least privilege, private networking where appropriate, encryption, tenant-aware authorisation and safe logging.
- **Reliability:** Use bounded retries, timeouts, idempotency and clear failure handling where relevant.
- **Cost:** Measure cost per successful workload, not only infrastructure spend. Review service pricing, model tokens, storage, data transfer and observability.
- **Operations:** Add metrics, logs, alarms and a repeatable deployment/rollback path.

## 5. Practical implementation notes

Start in a non-production AWS account. Confirm prerequisites, Region support, quotas and pricing. Use IAM roles instead of long-lived keys. Test the smallest working configuration first, then add networking, scaling and resilience. Keep secrets out of source control and container images. For production, automate deployment and verify the actual caller identity and resource policies.

## 6. Interview questions and answers

**Question 1:** When use Converse?

**Answer:** For a common conversational API across supported models.

**Question 2:** When use InvokeModel?

**Answer:** For model-specific payloads or features.

**Question 3:** How retry throttling?

**Answer:** Bounded exponential backoff with jitter; do not retry invalid requests.

## 7. Quick revision

- **Core idea:** Bedrock Model Access and APIs – Converse API and InvokeModel API solves a specific infrastructure or application problem; select it based on requirements and trade-offs.
- **AI Engineering connection:** Use Converse for a common chat/tool workflow across supported models. Use InvokeModel when a model-specific feature or payload is required and the application accepts tighter coupling.
- **Production takeaway:** Handle throttling, timeouts, malformed output and token limits. Converse reduces payload differences but not every model feature is identical; InvokeModel requires model-specific JSON parsing.
- **Next topic:** Topic 12: Amazon Titan Embeddings.

## 8. References

- https://docs.aws.amazon.com/bedrock/latest/userguide/conversation-inference.html
- https://docs.aws.amazon.com/bedrock/latest/APIReference/API_runtime_InvokeModel.html
