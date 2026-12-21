# Topic 9: AWS KMS

**Level 1: AWS Core Fundamentals** · Topic 9 of 42 · Previous: [Topic 8: AWS Secrets Manager](08-secrets-manager.md) · Next: [Topic 10: Bedrock Architecture and Foundation Models](../level_2_aws_generative_ai_services/10-bedrock-architecture.md)

---

## PART A: Topic Overview

### 1. What is AWS KMS?

**AWS Key Management Service (KMS)** creates and controls **cryptographic keys** and uses them to encrypt, decrypt, sign and verify data. The key material for KMS keys never leaves KMS's hardware security modules (HSMs) unencrypted. Other AWS services (S3, EBS, RDS, DynamoDB, Secrets Manager, SageMaker, Bedrock, OpenSearch, CloudWatch Logs...) call KMS to encrypt your data at rest.

Analogy: a bank's master-key office.

| Bank | KMS |
|---|---|
| The master key that never leaves the vault | KMS key (key material stays in HSMs) |
| The vault clerk uses the master key to lock small lockboxes for you | KMS encrypts **data keys** |
| You lock your documents in a lockbox with its small key | Your data is encrypted with a data key (envelope encryption) |
| The list of people allowed to ask the clerk | Key policy + IAM |
| The visitor register | CloudTrail logs every key use |
| Replacing the master key every year | Automatic key rotation |

### 2. Why is KMS important for an AI engineer?

- **Enterprise AI requires customer managed keys** for documents, embeddings, model artifacts, logs and conversation history. "Encrypted with a CMK we control" is a standard security review requirement.
- Bedrock lets you use your own KMS keys for **custom (fine-tuned) models, Knowledge Bases, agents, guardrails, model evaluation jobs and batch inference outputs**. SageMaker uses KMS for training volumes, artifacts and endpoints.
- If a KMS key policy doesn't allow your role, everything that depends on it fails, and the error often looks like an S3 or Bedrock permission error. KMS is behind many confusing `AccessDenied` messages.
- **Crypto-shredding:** disabling or deleting a tenant's key makes all of that tenant's data unreadable, a clean way to handle tenant offboarding.

### 3. What problem does it solve?

| Problem | KMS answer |
|---|---|
| Managing encryption keys safely is hard | AWS-managed HSMs, keys never exported in plaintext |
| Need to prove who decrypted what | Every use logged in CloudTrail |
| Need to revoke access to data instantly | Disable the key or change the key policy |
| Encrypting large data with a central key is slow | Envelope encryption with data keys |
| Compliance requires rotation | Automatic rotation |
| Multi-Region apps need the same key | Multi-Region keys |

### 4. Where is it used in AI applications?

- S3 RAG corpus encrypted with SSE-KMS (with S3 Bucket Keys).
- Aurora pgvector and OpenSearch domains encrypted with a CMK.
- DynamoDB chat history tables encrypted with a CMK.
- Bedrock Knowledge Base, agent and custom model encryption.
- SageMaker training job volumes and model artifacts.
- Secrets Manager secrets encrypted with a CMK.
- Application-level envelope encryption of sensitive fields (e.g. PII in prompts) before storing them.

### 5. Why do organisations choose KMS?

Native integration with 100+ AWS services, centralised control with key policies, auditability, FIPS 140-validated HSMs, and pay-per-use pricing without running HSMs yourself.

### 6. Advantages and limitations

| Advantages | Limitations |
|---|---|
| Integrated with almost every AWS service | Direct `Encrypt` limited to 4 KB of plaintext (use data keys for more) |
| Key material never leaves HSMs unencrypted | Request quotas per account/Region (thousands per second; can throttle at scale) |
| Fine-grained key policies, grants, conditions | Key deletion is irreversible after the waiting period: data becomes unrecoverable |
| CloudTrail audit of every use | Regional (multi-Region keys exist but need planning) |
| Automatic rotation | Monthly fee per customer managed key + per-request fees |

### 7. When to choose what

| Need | Choose |
|---|---|
| Encryption at rest with no management | AWS owned/managed keys (default) |
| Control, audit, revocation, cross-account | **Customer managed key (CMK)** |
| Single-tenant dedicated HSM, full control of HSM | **AWS CloudHSM** (or KMS custom key store backed by CloudHSM) |
| Keys must be held outside AWS | KMS **external key store** (XKS) |
| Storing passwords/API keys | Secrets Manager (which uses KMS) |
| TLS certificates | ACM |

---

## PART B: Important Concepts

### 1. Key types by ownership

| Type | Who manages | Visible in your account? | Key policy control | Cost | Example |
|---|---|---|---|---|---|
| **AWS owned key** | AWS, shared across accounts | No | No | Free | S3 SSE-S3, DynamoDB default |
| **AWS managed key** | AWS, in your account (`aws/s3`, `aws/secretsmanager`) | Yes | No (AWS-defined policy) | No monthly fee; usage fees apply | Default for many services |
| **Customer managed key (CMK)** | You | Yes | **Full** | Monthly fee + usage | Production data, cross-account |

### 2. Key specs

| Spec | Use |
|---|---|
| **Symmetric** (`SYMMETRIC_DEFAULT`, AES-256-GCM) | Default; encrypt/decrypt; used by AWS services |
| **Asymmetric RSA / ECC** | Sign/verify, or encrypt outside AWS with a public key |
| **HMAC** | Generate/verify message authentication codes (e.g. tamper-proof tokens) |
| **ML-DSA** (post-quantum signing) | Newer signing option where available |

### 3. Envelope encryption

KMS keys don't encrypt big data directly. Instead:

```mermaid
sequenceDiagram
    participant App as App / AWS service
    participant KMS as KMS (key never leaves)
    App->>KMS: GenerateDataKey(KeyId=CMK)
    KMS-->>App: plaintext data key + encrypted data key
    App->>App: Encrypt data locally with plaintext data key (AES-GCM)
    App->>App: Discard plaintext data key, store ciphertext + encrypted data key together
    Note over App: Later, to decrypt...
    App->>KMS: Decrypt(encrypted data key)
    KMS-->>App: plaintext data key (if policy allows)
    App->>App: Decrypt data locally
```

Benefits: fast local encryption of any size, only the small data key travels to KMS, and access to data still depends on KMS permissions.

### 4. Key policies (mandatory resource-based policy)

Every KMS key has exactly one key policy. **If the key policy doesn't allow it, nobody, not even an administrator, can use the key** (unless the policy enables IAM policies).

The default key policy enables IAM:

```json
{
  "Sid": "Enable IAM User Permissions",
  "Effect": "Allow",
  "Principal": {"AWS": "arn:aws:iam::123456789012:root"},
  "Action": "kms:*",
  "Resource": "*"
}
```

`root` here means "the account", so IAM identity policies in that account can grant access. Typical production key policy statements:

| Statement | Purpose |
|---|---|
| Key administrators | Manage key (enable/disable, schedule deletion, update policy) but **not** use it for data |
| Key users | `kms:Encrypt`, `kms:Decrypt`, `kms:GenerateDataKey*`, `kms:ReEncrypt*`, `kms:DescribeKey` |
| Grants for AWS services | `kms:CreateGrant` with `kms:GrantIsForAWSResource: true` so services like EBS/RDS can use the key on your behalf |
| Cross-account | Allow another account's role (that role also needs an identity policy) |

Separation of duties: admins who manage keys shouldn't be able to decrypt data, and vice versa.

### 5. Grants

A **grant** is a programmatic, temporary delegation of key permissions to a principal (often used by AWS services: EBS attaching an encrypted volume, Lambda environment variable encryption). Grants can be retired/revoked. You'll see them when services use your CMK.

### 6. Important condition keys

| Condition | Use |
|---|---|
| `kms:ViaService` | Allow use only when called through a specific service (e.g. `s3.ap-south-1.amazonaws.com`) |
| `kms:EncryptionContext:<key>` | Require matching encryption context (e.g. `tenant_id`) |
| `kms:CallerAccount` | Restrict to callers from a specific account |
| `kms:GrantIsForAWSResource` | Only allow grants created by AWS services |

### 7. Encryption context

Non-secret key-value pairs bound to the ciphertext (additional authenticated data). The same context must be supplied to decrypt, and it's logged in CloudTrail. Use it for **tenant isolation**: encrypt with `{"tenant_id": "acme"}` and allow decrypt only when the context matches the caller's tenant.

### 8. Rotation

- **Automatic rotation** for symmetric CMKs: off by default for CMKs; when enabled, default every 365 days, configurable from 90 to 2,560 days. Old key material is kept so existing ciphertext still decrypts; no re-encryption needed.
- **On-demand rotation** is also available.
- AWS managed keys rotate automatically every year.
- Imported key material and asymmetric keys: manual rotation (create new key, switch alias).

### 9. Aliases

Friendly names (`alias/rag-docs-prod`) pointing to a key. Apps reference the alias; you can repoint it to a new key during manual rotation.

### 10. Key states and deletion

| State | Meaning |
|---|---|
| Enabled | Usable |
| Disabled | Can't be used; can be re-enabled (instant revocation) |
| Pending deletion | Waiting period **7-30 days** (default 30); can cancel |
| Deleted | Gone forever; data encrypted under it is unrecoverable |

Set a CloudWatch alarm on attempts to use a key pending deletion: it reveals that something still depends on it.

### 11. Multi-Region keys

Related keys in different Regions sharing the same key ID and material, so data encrypted in Mumbai can be decrypted in Hyderabad (DR, global tables, client-side encryption across Regions). Each replica has its own key policy.

### 12. Quotas, performance and cost

| Item | Notes |
|---|---|
| Request quotas | Shared per account per Region per operation type (thousands of requests/sec for symmetric operations); exceeding causes `ThrottlingException` |
| Encrypt plaintext limit | 4 KB |
| Pricing | Monthly fee per CMK (each rotated key version may add a fee for the first versions), plus per-10,000 requests; AWS managed keys have no monthly fee |
| Cost reducers | **S3 Bucket Keys** (reduce S3-to-KMS requests by up to 99%), data key caching (AWS Encryption SDK), fewer keys |

### 13. KMS vs CloudHSM vs Secrets Manager

| | KMS | CloudHSM | Secrets Manager |
|---|---|---|---|
| What | Managed keys + crypto operations | Dedicated single-tenant HSM cluster you control | Stores secrets |
| Management | Fully managed | You manage users/keys/clustering | Fully managed |
| Integration | Native in AWS services | Via custom key store or your apps | Uses KMS |
| Use | Default for encryption | Strict compliance, custom crypto | Passwords, API keys |

---

## PART C: Visual Learning

> Official diagrams are on the linked pages; diagrams here are Mermaid.

### Diagram 1: Envelope encryption

The sequence diagram in Part B section 3. Official explanation and AWS diagram: [Envelope encryption (AWS KMS concepts)](https://docs.aws.amazon.com/kms/latest/developerguide/kms-cryptography.html#enveloping)

**Explanation:** the KMS key (root of trust) stays in KMS. It encrypts a data key; the data key encrypts your data. Stored data = ciphertext + encrypted data key. Decrypting requires KMS permission to decrypt the data key.

### Diagram 2: How S3 uses KMS (SSE-KMS)

```mermaid
flowchart LR
    APP["App PutObject"] --> S3["S3"]
    S3 -->|"GenerateDataKey (or Bucket Key)"| KMS["KMS CMK<br/>alias/rag-docs-prod"]
    KMS --> S3
    S3 --> STORE["Stored: encrypted object + encrypted data key"]
    READER["Reader GetObject"] --> S3
    S3 -->|"Decrypt data key<br/>(reader needs kms:Decrypt)"| KMS
```

Official reference: [Using SSE-KMS with S3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html) and [S3 Bucket Keys](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-key.html)

**Explanation:** readers need both `s3:GetObject` and `kms:Decrypt` on the key; that's why missing KMS permissions show up as S3 access denied.

### Diagram 3: Key policy and IAM together

```mermaid
flowchart TB
    KP["Key policy (mandatory)<br/>enables IAM for account 123..."] --> D{"Allowed?"}
    IP["IAM identity policy<br/>role may kms:Decrypt key X"] --> D
    D -->|"key policy allows directly,<br/>or key policy enables IAM AND IAM allows"| OK["Decrypt succeeds"]
    D -->|"otherwise"| NO["AccessDenied"]
```

Official reference: [Key policies in AWS KMS](https://docs.aws.amazon.com/kms/latest/developerguide/key-policies.html)

---

## PART D: AI Engineering Use Case

### Business problem

A multi-tenant HR-assistant SaaS stores each customer's documents, embeddings and chat history. Enterprise customers demand: encryption with keys they can audit, the ability to revoke the provider's access to their data, and guaranteed data destruction when they leave.

### Services involved

KMS (one CMK per enterprise tenant, shared CMK for small tenants with encryption context), S3 (SSE-KMS with Bucket Keys), DynamoDB (chat history, CMK), OpenSearch Serverless (collection encryption with CMK), Bedrock Knowledge Base (CMK), CloudTrail.

### Architecture

```mermaid
flowchart TB
    subgraph T["Tenant: Acme (enterprise)"]
        K["KMS CMK: alias/tenant-acme<br/>key policy: app roles may use;<br/>Acme's auditors see CloudTrail"]
    end
    ING["Ingestion Lambda"] -->|"PutObject SSE-KMS (Acme key)"| S3["S3: acme/ prefix"]
    S3 --> K
    API["RAG API (ECS)"] -->|"PutItem"| DDB["DynamoDB chat history<br/>(table CMK)"]
    API -->|"query"| OSS["OpenSearch Serverless<br/>collection per enterprise tenant, encrypted with Acme key"]
    OSS --> K
    API -->|"envelope-encrypt PII fields<br/>with encryption context tenant_id=acme"| K
    CT["CloudTrail: every Decrypt with tenant context"]
```

### Flow

1. Uploads for Acme are written to `acme/` with SSE-KMS using Acme's CMK; Bucket Keys reduce KMS calls.
2. Acme's vector collection is encrypted with the same CMK.
3. The API encrypts sensitive chat fields client-side with `GenerateDataKey` and `EncryptionContext={"tenant_id": "acme"}`; the key policy requires matching context.
4. Every decrypt is logged with the tenant context for audits.
5. **Offboarding:** disable Acme's key (immediately unreadable), then schedule deletion after the contractual period: crypto-shredding.

### Why designed this way

- Per-tenant keys give clean revocation and destruction, and per-tenant audit trails.
- Encryption context adds a second check against cross-tenant mistakes in shared-key setups.
- Bucket Keys and data key reuse keep KMS costs and throttling under control.

### Failure handling

| Failure | Symptom | Mitigation |
|---|---|---|
| Role missing `kms:Decrypt` | S3/OpenSearch reads fail with access denied | Fix key policy/IAM; alarms on KMS AccessDenied |
| KMS throttling during bulk ingestion | `ThrottlingException` | Bucket Keys, data key caching, retries with backoff, quota increase |
| Key disabled by mistake | Tenant outage | Change control on key admin actions; alarms on `DisableKey` |
| Key deletion scheduled accidentally | Future data loss | 30-day waiting period, alarm on `ScheduleKeyDeletion`, cancel |

### Security and performance

- Separate key administrators from key users.
- Alarm on `DisableKey`, `ScheduleKeyDeletion`, `PutKeyPolicy`.
- KMS adds a few ms per uncached call; envelope encryption avoids it for bulk data.

---

## PART E: Integration with AI Engineering Technologies

### boto3: direct encrypt/decrypt (small data)

```python
import boto3

kms = boto3.Session(profile_name="learn", region_name="ap-south-1").client("kms")
KEY = "alias/rag-lab-key"

ct = kms.encrypt(KeyId=KEY, Plaintext=b"patient-id:12345",
                 EncryptionContext={"tenant_id": "acme"})["CiphertextBlob"]
pt = kms.decrypt(CiphertextBlob=ct, EncryptionContext={"tenant_id": "acme"})["Plaintext"]
print(pt)   # b'patient-id:12345'
```

### Envelope encryption for larger data

```python
import os
import boto3
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

kms = boto3.client("kms", region_name="ap-south-1")

def encrypt_blob(data: bytes, tenant: str) -> dict:
    dk = kms.generate_data_key(KeyId="alias/rag-lab-key", KeySpec="AES_256",
                               EncryptionContext={"tenant_id": tenant})
    nonce = os.urandom(12)
    ciphertext = AESGCM(dk["Plaintext"]).encrypt(nonce, data, None)
    return {"ciphertext": ciphertext, "nonce": nonce, "encrypted_key": dk["CiphertextBlob"]}

def decrypt_blob(item: dict, tenant: str) -> bytes:
    key = kms.decrypt(CiphertextBlob=item["encrypted_key"],
                      EncryptionContext={"tenant_id": tenant})["Plaintext"]
    return AESGCM(key).decrypt(item["nonce"], item["ciphertext"], None)
```

For production, prefer the **AWS Encryption SDK for Python** (`aws-encryption-sdk`), which implements envelope encryption, message formats, key caching and multi-key setups correctly.

### Using a CMK with S3 from Python

```python
s3 = boto3.client("s3", region_name="ap-south-1")
s3.put_object(Bucket="acme-rag-docs-123", Key="acme/raw/doc.pdf", Body=b"...",
              ServerSideEncryption="aws:kms", SSEKMSKeyId="alias/rag-lab-key",
              BucketKeyEnabled=True)
```

Usually you set **default bucket encryption** instead so every upload uses the CMK automatically.

### FastAPI / LangChain / LangGraph

Mostly transparent: S3 loaders, vector stores and Bedrock retrievers work unchanged as long as the runtime role has `kms:Decrypt` on the relevant keys. Explicit KMS calls appear when you encrypt sensitive fields yourself (e.g. storing PII-laden conversation turns from a LangGraph checkpointer).

### Bedrock

When creating Knowledge Bases, agents, custom models or batch jobs, you can pass a KMS key ARN. The key policy must allow the Bedrock service role (and sometimes `bedrock.amazonaws.com` with `kms:ViaService`/source conditions) to use it.

### Docker / compute

EBS volumes for GPU instances, ECS Fargate ephemeral storage, and ECR repositories can be encrypted with CMKs.

---

## PART F: Practical Implementation

> **Cost:** a customer managed key has a monthly fee (prorated hourly) plus request fees. Schedule deletion after the lab (minimum 7-day waiting period; you're not charged the monthly fee while it's pending deletion).

### 1. Prerequisites

SSO profile, boto3, `cryptography` package for the envelope example.

### 2. Console

1. KMS → **Customer managed keys** → **Create key** → Symmetric, Encrypt and decrypt, single-Region.
2. Alias `rag-lab-key`, description, tag `project=rag-lab`.
3. Key administrators: your SSO admin role. Key users: your SSO admin role (lab only; production separates them).
4. Review the generated **key policy** JSON: find the "Enable IAM User Permissions", admin and user statements → Finish.
5. Open the key → **Key rotation** tab → enable automatic rotation (note the configurable period).

### 3. CLI

```powershell
$KEY = aws kms create-key --description "rag lab key" --query KeyMetadata.KeyId --output text --profile learn --region ap-south-1
aws kms create-alias --alias-name alias/rag-lab-key --target-key-id $KEY --profile learn --region ap-south-1
aws kms enable-key-rotation --key-id $KEY --profile learn --region ap-south-1

aws kms encrypt --key-id alias/rag-lab-key --plaintext fileb://secret.txt `
  --encryption-context tenant_id=acme --query CiphertextBlob --output text --profile learn --region ap-south-1 > ct.b64

aws kms describe-key --key-id alias/rag-lab-key --profile learn --region ap-south-1
aws kms get-key-policy --key-id $KEY --policy-name default --profile learn --region ap-south-1
aws kms list-grants --key-id $KEY --profile learn --region ap-south-1
```

| Command | Meaning |
|---|---|
| `create-key` | New symmetric CMK with default key policy |
| `create-alias` | Friendly name |
| `enable-key-rotation` | Automatic yearly rotation (period configurable) |
| `encrypt --plaintext fileb://` | Encrypt up to 4 KB (binary file input) |
| `get-key-policy` | View the mandatory key policy |
| `list-grants` | See delegated permissions (e.g. from services) |

### 4. Python

Use the Part E snippets: direct encrypt/decrypt with context, then envelope encryption of a 1 MB file.

### 5. Project structure

```
kms-lab/
├── kms_direct.py
├── kms_envelope.py
└── requirements.txt    # boto3, cryptography
```

### 6. IAM permissions

For using the key: `kms:Encrypt`, `kms:Decrypt`, `kms:GenerateDataKey`, `kms:DescribeKey` (and the key policy must allow IAM or name you). For managing: `kms:CreateKey`, `kms:CreateAlias`, `kms:EnableKeyRotation`, `kms:PutKeyPolicy`, `kms:ScheduleKeyDeletion`, `kms:TagResource`.

### 7. Network setup

Private subnets: interface endpoint `com.amazonaws.ap-south-1.kms` (or NAT). AWS services using KMS on your behalf handle their own connectivity.

### 8. Security best practices

1. CMKs for sensitive production data; one key per data domain or tenant tier.
2. Separate key administrators from key users.
3. Use `kms:ViaService` and encryption context conditions.
4. Enable rotation.
5. Alarm on `DisableKey`, `ScheduleKeyDeletion`, `PutKeyPolicy` and on use of keys pending deletion.
6. Never use the root principal for daily key administration.
7. Prefer AWS Encryption SDK for client-side encryption.

### 9. Common errors

| Error | Cause | Fix |
|---|---|---|
| `AccessDeniedException` (KMS) | Key policy doesn't allow, IAM missing, or condition mismatch | Check key policy, IAM, `ViaService`, context |
| `InvalidCiphertextException` | Wrong encryption context, wrong key, or corrupted ciphertext | Pass identical context |
| `KMSInvalidStateException` / `DisabledException` | Key disabled or pending deletion | Re-enable / cancel deletion |
| `ThrottlingException` | Request rate above quota | Bucket Keys, data key caching, backoff, quota increase |
| S3 `AccessDenied` on encrypted objects | Missing `kms:Decrypt` | Add permission on key |
| `ValidationException ... 4096 bytes` | Plaintext too large for `Encrypt` | Use `GenerateDataKey` (envelope) |

### 10. Debugging

- CloudTrail: KMS events (`Decrypt`, `GenerateDataKey`) with `errorCode` and the encryption context.
- `get-key-policy` and IAM policy simulator (with KMS actions).
- Check which key a resource uses (`head-object` for S3 shows `SSEKMSKeyId`).

### 11. Cost considerations

Monthly fee per CMK, per-request fees, more keys = more cost. Use Bucket Keys for S3, cache data keys, and don't create keys per object or per user when per-tenant suffices.

### 12. Cleanup

```powershell
aws kms delete-alias --alias-name alias/rag-lab-key --profile learn --region ap-south-1
aws kms schedule-key-deletion --key-id $KEY --pending-window-in-days 7 --profile learn --region ap-south-1
```

Make sure nothing still uses the key before scheduling deletion.

### Development vs production

| Development | Production |
|---|---|
| Default AWS managed keys | CMKs with documented key policies |
| One person administers and uses | Separation of duties |
| Rotation off | Rotation on, alarms on key state changes |

---

## PART G: Interview Preparation

**Question 1: What is envelope encryption and why does AWS use it?**

**Answer:**
Envelope encryption means encrypting data with a data key, and encrypting that data key with a KMS key. The application calls `GenerateDataKey`, gets a plaintext data key and an encrypted copy, encrypts the data locally with the plaintext key, discards it, and stores the ciphertext alongside the encrypted data key. To decrypt, it sends the encrypted data key to KMS, which returns the plaintext key only if the caller is authorised. AWS uses it because KMS's direct `Encrypt` only handles 4 KB, local encryption is much faster for large data, only small keys cross the network, and access still depends on KMS permissions and is logged.

**Why:**
Fundamental to how S3, EBS, RDS and client-side encryption work.

**Real-world example:**
Encrypting large PII-laden conversation transcripts before storing them in S3 for an AI support system.

**Possible follow-up question:**
What does S3 Bucket Key change?

**Follow-up answer:**
Instead of calling KMS for a data key per object, S3 creates a bucket-level key from KMS for a period and derives per-object data keys from it, cutting KMS requests (and cost/throttling) by up to 99% while keeping SSE-KMS semantics. CloudTrail then shows fewer KMS events, at the bucket level.

---

**Question 2: AWS managed key vs customer managed key: when do you need a CMK?**

**Answer:**
AWS managed keys (like `aws/s3`) are created and controlled by AWS in your account; you can't edit their key policy, use them cross-account, or control rotation and deletion. Customer managed keys give full control: custom key policies and grants, cross-account access, enabling/disabling to revoke access, custom rotation, deletion for crypto-shredding, tags, and clear audit separation. I'd use a CMK for regulated or sensitive data, multi-account architectures, per-tenant isolation, or whenever a security review requires customer control over keys.

**Why:**
Common requirement in enterprise AI deals.

**Real-world example:**
A bank requiring its RAG corpus and vector store to be encrypted with keys whose policy only the bank's security team can change.

**Possible follow-up question:**
How would you share an encrypted S3 object with another account?

**Follow-up answer:**
It must be encrypted with a CMK (AWS managed keys can't be shared). The key policy allows the other account's role to `kms:Decrypt`, that role's identity policy allows it too, and the bucket policy allows `s3:GetObject`. Both accounts must allow both S3 and KMS actions.

---

**Question 3: How would you use KMS for tenant isolation in a multi-tenant AI app?**

**Answer:**
Depending on tenant size: for enterprise tenants, a dedicated CMK per tenant used for their S3 prefix or bucket, vector collection and other stores, enabling per-tenant audit, revocation and crypto-shredding. For many small tenants, a shared CMK with encryption context `tenant_id` on every client-side encryption, and key policy conditions requiring the context to match the caller's tenant tag (ABAC). Encryption context appears in CloudTrail, giving per-tenant audit. Combined with tenant-scoped IAM and metadata filters in retrieval, this provides defence in depth.

**Why:**
Shows practical multi-tenancy security design.

**Real-world example:**
An HR SaaS disabling an offboarded customer's key, making all their documents and embeddings unreadable instantly.

**Possible follow-up question:**
What's the downside of one key per tenant?

**Follow-up answer:**
Cost (monthly fee per key), operational overhead (policies, rotation, monitoring for thousands of keys) and KMS quotas per Region. That's why shared keys with encryption context are common for small tenants and dedicated keys for enterprise tiers.

---

**Question 4: After enabling SSE-KMS on a bucket, a Bedrock Knowledge Base sync fails. Why?**

**Answer:**
The Knowledge Base service role can read S3 but isn't allowed to use the new key. Fix: add `kms:Decrypt` on the key ARN to the KB role's identity policy, and ensure the key policy allows that role (directly, or by enabling IAM in the account), possibly constrained with `kms:ViaService` for S3. If the key or bucket is in another account, both the key policy and the role's policy must allow it. Also check whether the KB's own vector store or data uses a CMK requiring permissions.

**Why:**
A realistic production gotcha connecting S3, KMS and Bedrock.

**Real-world example:**
A security team turned on CMK encryption for the document lake and all downstream ingestion broke until roles were added to the key policy.

**Possible follow-up question:**
How do you find which principals use a key before changing it?

**Follow-up answer:**
Query CloudTrail (or CloudTrail Lake/Athena) for KMS events on that key ARN over a representative period, grouped by principal and service, and check grants with `list-grants`.

---

## PART H: Production Notes and Troubleshooting

### Production recommendations

- Key strategy documented: which data uses which key, who administers, who uses.
- CMKs per data domain/environment; per-tenant keys for enterprise tiers.
- Rotation enabled; alarms on key state and policy changes.
- Bucket Keys for S3; Encryption SDK with caching for client-side encryption.
- Multi-Region keys only where needed for DR/global data.

### Vulnerabilities and prevention

| Risk | Prevention |
|---|---|
| Key admins can read data | Separate admin and user statements |
| Accidental key deletion | Waiting period, alarms, SCP denying `ScheduleKeyDeletion` except for a security role |
| Overly broad key use | `kms:ViaService`, encryption context conditions |
| Cross-tenant decryption bug | Encryption context with ABAC conditions |

### Performance and scalability

Watch KMS request quotas during bulk ingestion; use Bucket Keys, data key caching, and backoff.

### Common mistakes

Forgetting KMS permissions for new roles; using AWS managed keys where cross-account access is needed; disabling keys without impact analysis; encrypting large payloads with `Encrypt`.

### Troubleshooting

| Symptom | Check |
|---|---|
| Access denied on S3/DynamoDB/Bedrock after encryption change | Key policy + IAM `kms:Decrypt` |
| `InvalidCiphertextException` | Encryption context mismatch |
| Throttling | KMS request volume, Bucket Keys, caching |
| Data unreadable after key change | Old key disabled/deleted; check which key encrypted the data |

### Cost and fault tolerance

KMS is regional and highly available; use multi-Region keys for cross-Region decryption in DR; reduce cost with Bucket Keys and fewer keys.

---

## PART I: Quick Revision

**Important points**

1. KMS manages keys in HSMs; key material never leaves unencrypted.
2. AWS owned, AWS managed, customer managed keys: only CMKs give full control.
3. Envelope encryption: data key encrypts data; KMS key encrypts data key.
4. Every key has a mandatory key policy; it must allow (or enable IAM for) callers.
5. Encryption context binds metadata to ciphertext and enables tenant-aware policies.
6. Rotation keeps old material for decryption; deletion is permanent after 7-30 days.

**Key terminology:** KMS key, CMK, AWS managed key, data key, envelope encryption, key policy, grant, alias, encryption context, `kms:ViaService`, rotation, multi-Region key, Bucket Key, CloudHSM, crypto-shredding.

**Interview concepts:** envelope encryption, CMK vs AWS managed, tenant isolation, KMS-related access denied troubleshooting.

**Real-world takeaway:** in enterprise AI, KMS key policies are the final gate on who can read documents, embeddings and chat history, and disabling a key is the fastest way to revoke access to all of it.

**Common mistakes:** missing `kms:Decrypt`, wrong encryption context, accidental deletion, unnecessary per-object keys.

**Production considerations:** key strategy, separation of duties, rotation, alarms, Bucket Keys, quotas.

**Next topic:** [Topic 10: Amazon Bedrock Architecture and Foundation Models](../level_2_aws_generative_ai_services/10-bedrock-architecture.md)

---

### References

- [What is AWS KMS?](https://docs.aws.amazon.com/kms/latest/developerguide/overview.html)
- [AWS KMS concepts](https://docs.aws.amazon.com/kms/latest/developerguide/concepts.html)
- [Key policies](https://docs.aws.amazon.com/kms/latest/developerguide/key-policies.html)
- [Rotating keys](https://docs.aws.amazon.com/kms/latest/developerguide/rotate-keys.html)
- [Encryption context](https://docs.aws.amazon.com/kms/latest/developerguide/encrypt_context.html)
- [S3 Bucket Keys](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-key.html)
- [AWS Encryption SDK](https://docs.aws.amazon.com/encryption-sdk/latest/developer-guide/introduction.html)
- [Data encryption in Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/data-encryption.html)
