# AWS Lesson 1: Cloud basics, secure account setup, AWS CLI and boto3

**Exercises:** `exercises.md` (hands-on setup tasks) and `ex5_whoami.py` in this folder.

**How to study this one:** two sittings.
- Sitting 1: Part A (what the cloud is), Part B (how AWS is organised), Part C (pricing and not getting a surprise bill).
- Sitting 2: Part D (create and secure the account, step by step), Part E (AWS CLI), Part F (boto3 from Python), then the exercises.

Part D involves real clicks in a real account. Go slowly, read each step before doing it, and **never paste passwords, access keys or MFA codes anywhere** (not in chat, not in code, not in Git).

---

# Part A: What "the cloud" actually is

## A1. The simple version

"The cloud" means **renting computers and services over the internet** instead of buying and running them yourself.

Analogy: electricity. You don't build a power plant at home. You plug into the grid, use what you need, and pay for what you used. AWS is a giant grid of computers, storage and ready-made services. You plug in through the internet and pay per use.

Before the cloud, a company that wanted to launch an app had to:
1. Buy servers (lakhs of rupees, weeks of delivery).
2. Put them in a data centre with power, cooling, security.
3. Guess how many it needs. Too few: the site crashes on launch day. Too many: money wasted.
4. Replace broken disks, patch operating systems, etc.

With the cloud, the same company clicks a button (or runs code) and gets a server in about a minute, uses it for an hour, deletes it and pays for that hour.

## A2. Why companies (and AI teams) use it

| Benefit | What it means in practice |
|---|---|
| Pay as you go | No big upfront cost. Pay per second, per request, per GB. |
| Elastic | Scale from 1 server to 100 during a traffic spike, back to 1 at night. |
| Fast | New resources in minutes, not weeks. |
| Global | Run your app close to users in India, the US, Europe. |
| Managed services | AWS runs the database / queue / LLM for you; you just use it. |

For AI engineering specifically: GPUs you couldn't afford to buy, hosted LLMs (Amazon Bedrock), storage for millions of documents (S3), and serverless functions (Lambda) that cost nothing when nobody's using your app.

## A3. IaaS, PaaS, SaaS, serverless

Think of getting a pizza:

| Model | Pizza analogy | You manage | AWS example |
|---|---|---|---|
| On-premises | Make it at home from scratch | everything | your own servers |
| IaaS (Infrastructure as a Service) | Rent a kitchen | OS, runtime, app, data | EC2 (virtual machines) |
| PaaS (Platform as a Service) | Take-and-bake pizza | just your app and data | Elastic Beanstalk, App Runner |
| Serverless | Order slices; pay per slice | just your code | Lambda, API Gateway, DynamoDB |
| SaaS (Software as a Service) | Eat at the restaurant | nothing, you just use it | Gmail; on AWS, Bedrock's models feel like this |

"Serverless" doesn't mean there are no servers. It means **you never see or manage them**, and you pay only when your code actually runs. Most of this track is serverless because it's cheap for learning and very common in AI apps.

## A4. The shared responsibility model (interview favourite)

Security is split between AWS and you:
- **AWS is responsible for security OF the cloud:** the data centres, hardware, network, the software that runs the services.
- **You are responsible for security IN the cloud:** who can log in, what permissions they have, whether your S3 bucket is public, whether your data is encrypted, whether your API keys leak.

Almost every famous "cloud data leak" in the news was a customer mistake (a public bucket, a leaked key), not AWS being hacked. That's why Part D is all about locking your account down.

---

# Part B: How AWS is organised

## B1. Regions and Availability Zones

- A **Region** is a geographic area with its own set of AWS data centres, for example:
  - `ap-south-1`: Asia Pacific (Mumbai)
  - `ap-south-2`: Asia Pacific (Hyderabad)
  - `us-east-1`: US East (N. Virginia), the oldest and biggest; new services and models often appear here first
- Each Region has several **Availability Zones (AZs)**: separate data centres a few km apart with their own power and network, e.g. `ap-south-1a`, `ap-south-1b`, `ap-south-1c`. If one AZ has a fire or power cut, the others keep running.

Analogy: a Region is a city, AZs are separate buildings in that city.

Why it matters:
- **Latency:** an app for Indian users is faster from Mumbai than from Virginia.
- **Data rules:** some companies must keep data inside India.
- **Availability:** not every service or LLM model is in every Region. You'll see this with Bedrock.
- **Price:** the same service can cost slightly different amounts in different Regions.
- Most resources live **in one Region**. If you create something in Mumbai and then look at the console while it's set to Virginia, you won't see it. This confuses everyone at least once. Check the Region selector at the top right of the console.

A few services are **global** (not tied to a Region): IAM, billing, Route 53, CloudFront.

For this track: use **`ap-south-1` (Mumbai)** as your default, and switch to `us-east-1` only when a lesson says so (e.g. for a Bedrock model that's only available there).

## B2. Accounts, the console, the CLI and the SDK

- An **AWS account** is your container for everything: resources, users, bills. It's identified by a 12-digit **account ID**.
- Three ways to use AWS, all doing the same thing underneath (calling AWS's APIs):

| Way | What it is | Good for |
|---|---|---|
| **Console** | the website at console.aws.amazon.com | exploring, learning, one-off clicks |
| **CLI** | the `aws` command in your terminal | quick commands, scripts |
| **SDK** | a library for your language (Python: **boto3**) | real applications |

Every click in the console is really an API call. You'll start with the console to see things, then do the same with the CLI and Python.

## B3. Services you'll meet in this track

| Service | One-line description | Analogy |
|---|---|---|
| IAM | who can do what | the building's security desk and key cards |
| S3 | store files (objects) | an infinite Google Drive for programs |
| EC2 | virtual machines | renting a computer by the hour |
| Lambda | run a function on demand | a vending machine: put in a request, get a result, pay per use |
| API Gateway | a public HTTPS front door for your code | the reception desk |
| DynamoDB | a fast key-value / document database | a huge, very fast dictionary |
| Secrets Manager | store secrets safely | a locker for API keys |
| CloudWatch | logs, metrics, alarms | CCTV and smoke alarms |
| Bedrock | hosted LLMs and embedding models | an LLM API, inside AWS |
| Budgets / Cost Explorer | track and alert on spending | your bank's spending alerts |

---

# Part C: Pricing, the free tier, and avoiding a surprise bill

## C1. How AWS charges

You pay for what you use, measured differently per service:
- **Compute:** per second/hour a server runs (EC2), or per request and duration (Lambda).
- **Storage:** per GB per month (S3).
- **Data transfer:** data going **out** of AWS to the internet is charged; data coming in is usually free.
- **Requests / tokens:** per API call, or per 1,000 input/output tokens (Bedrock).

The classic beginner bill shock: launching something (a big EC2 instance, a NAT gateway, a database) for a test, forgetting it, and it runs 24/7 for a month. **Rule: when you finish a lab, delete what you created.**

## C2. The free tier for new accounts (as of December 2026)

AWS changed the free tier in 2025. For a brand-new account, at sign-up you choose a plan:

- **Free plan**
  - You get credits (AWS currently advertises up to $200: some at sign-up, more for completing starter activities).
  - The account **cannot** generate charges.
  - It lasts up to **6 months or until the credits run out**, whichever comes first.
  - Then you must upgrade to the Paid plan, otherwise the account is suspended and, after a grace period (90 days per the FAQ), **closed and its data deleted**.
  - Some services are not available on the Free plan.
- **Paid plan**
  - Full access to all services, same credits, and charges start only once credits are used up.
  - You can set a monthly spend limit and alerts.

There are also **"always free"** allowances on 30+ services (for example a monthly number of Lambda requests and DynamoDB storage) that reset every month.

**What to pick:** start on the **Free plan**. It's impossible to get a bill, which is exactly what you want while learning. Upgrade to Paid later (around the capstone, or when you deploy portfolio projects that need to stay online), with budgets already in place.

The details change, so read the sign-up page carefully on the day, and check the [AWS Free Tier FAQ](https://aws.amazon.com/free/faqs/). If you've **ever had an AWS account before** with the same details, you may not be eligible for the new-customer credits.

## C3. Your safety net: budgets and alerts

Even on the Free plan, set these up on day one (Part D, step 5). A **budget** emails you when spending (actual or forecast) crosses a threshold. The **zero-spend budget** template alerts you as soon as anything costs even a cent. It's the single most useful thing a beginner can set up.

---

# Part D: Create and secure your account, step by step

Do these in order. Each one closes a real risk.

## D1. Create the account

1. Go to aws.amazon.com and choose **Create an AWS account**.
2. Use an email you control long-term (your personal Gmail is fine). This email + password becomes the **root user**.
3. Use a strong, unique password, stored in a password manager.
4. Choose the **Free plan** (see C2).
5. Complete the identity/payment verification AWS asks for. **You enter card details yourself, on AWS's own page.** Never share them with anyone, including me.
6. Choose the **Basic (free) support** plan if asked.

## D2. Understand the root user (and then stop using it)

The **root user** is the email you signed up with. It can do **everything**, including closing the account and changing payment details, and its permissions can't be limited.

Analogy: the root user is the master key to the whole building. You don't carry it around every day; you lock it in a safe and use a normal key card.

Use root only for the handful of tasks that require it (changing account settings, closing the account). For everything else, use the admin user you'll create in D6.

## D3. Turn on MFA for root (most important step)

MFA (multi-factor authentication) means logging in needs your password **plus** a code from your phone. A stolen password alone is useless.

1. Sign in as root.
2. Top right, click your account name → **Security credentials**.
3. Under **Multi-factor authentication (MFA)** → **Assign MFA device**.
4. Choose **Authenticator app** (Google Authenticator, Microsoft Authenticator, Authy) or a passkey/security key.
5. Scan the QR code with the app and enter two consecutive codes.
6. Sign out and back in to check it asks for the code.

## D4. Account alias (optional but nice)

IAM console → **Dashboard** → **AWS account** panel → create an **account alias** (e.g. `bharadwaj-learning`). This gives you a readable sign-in URL instead of the 12-digit account ID. Aliases are globally unique, so pick something specific.

## D5. Cost alarms

1. Search for **Billing and Cost Management** in the console.
2. **Budgets** → **Create budget** → **Use a template** → **Zero spend budget**.
3. Enter your email, create it.
4. Optional: a second **Monthly cost budget** of $5 with alerts at 80% and 100%.
5. Also open **Cost Explorer** once to turn it on; it can take up to a day to start showing data.

While you're in account settings as root, turn on **IAM user/role access to billing information**, so your admin user (next step) can see the billing pages.

## D6. Create your everyday admin user with IAM Identity Center

AWS recommends **IAM Identity Center** for human users: you log in through a portal, and you get **temporary** credentials that expire automatically. No long-lived passwords or access keys sitting on your laptop.

1. In the console, search **IAM Identity Center** → **Enable**. (It may offer to create an **AWS Organization** for you. Accept; for one account it costs nothing and is just a wrapper.)
2. Note the **AWS access portal URL** it shows (looks like `https://d-xxxxxxxxxx.awsapps.com/start`) and the **Region** Identity Center is enabled in.
3. **Users** → **Add user**: a username (e.g. `bharadwaj-admin`), your email. You'll get an email to set a password.
4. **Permission sets** → **Create permission set** → **Predefined** → **AdministratorAccess**.
5. **AWS accounts** → select your account → **Assign users or groups** → pick your user → pick the `AdministratorAccess` permission set.
6. Open the access portal URL, accept the invite, set a password, **set up MFA** for this user too.
7. In the portal you'll see your account → **AdministratorAccess** → **Management console**. From now on, this is how you log in.

"Admin" is a lot of power, but it's normal for your own learning account. In Lesson 2 (IAM) you'll learn to create narrower permissions, which is what real apps should use.

## D7. The golden rules

1. Root: MFA on, then stay out.
2. Daily work: your Identity Center admin user, with MFA.
3. **Never** create access keys for root.
4. **Never** put access keys, passwords or tokens in code, chat, screenshots or Git. Leaked AWS keys on GitHub are found by bots within minutes and used to run crypto-mining at your expense.
5. Delete what you create when a lab is done.
6. Check the Region selector when something "disappeared".

---

# Part E: The AWS CLI

## E1. What it is

The **AWS CLI** is a command-line tool: you type `aws <service> <action>` in PowerShell, and it calls AWS for you.

```powershell
aws s3 ls                       # list your S3 buckets
aws sts get-caller-identity     # "who am I logged in as?"
```

## E2. Install it on Windows

1. Download the **AWS CLI v2 MSI installer for Windows** from the official AWS CLI page ("Installing or updating the latest version of the AWS CLI").
2. Run it with the defaults.
3. **Close and reopen PowerShell**, then check:
```powershell
aws --version
# aws-cli/2.x.x Python/3.x Windows/...
```

## E3. Connect it to your Identity Center user

```powershell
aws configure sso
```
It asks a series of questions:

```
SSO session name (Recommended): my-sso
SSO start URL [None]: https://d-xxxxxxxxxx.awsapps.com/start    <- your access portal URL
SSO region [None]: ap-south-1                                     <- where Identity Center is enabled
SSO registration scopes [None]: sso:account:access                <- just press Enter for the default
```
A browser window opens; approve the request. Then:
```
Using the account ID 1234XXXXXXXX
The only role available to you is: AdministratorAccess
Default client Region [None]: ap-south-1
CLI default output format [None]: json
Profile name [...]: learn
```
This saves a **profile** called `learn` in `C:\Users\bhara\.aws\config`. That file contains your portal URL and account ID but **no secrets**. The temporary login token is cached separately in `.aws\sso\cache` and expires automatically.

## E4. Daily use

```powershell
aws sso login --profile learn               # opens the browser, log in (once per session, roughly daily)
aws sts get-caller-identity --profile learn
```
Output looks like:
```json
{
    "UserId": "AROAXXXXXXXXXXXX:bharadwaj-admin",
    "Account": "1234XXXXXXXX",
    "Arn": "arn:aws:sts::1234XXXXXXXX:assumed-role/AWSReservedSSO_AdministratorAccess_xxxx/bharadwaj-admin"
}
```
- `Account`: your 12-digit account ID.
- `Arn`: an **Amazon Resource Name**, AWS's unique ID format for anything: `arn:aws:<service>:<region>:<account>:<resource>`. Notice `assumed-role`: you're using a temporary role, exactly as intended.

Tired of typing `--profile learn`? Set it for the current PowerShell window:
```powershell
$env:AWS_PROFILE = "learn"
aws sts get-caller-identity
```

A few more harmless read-only commands to try:
```powershell
aws ec2 describe-regions --query "Regions[].RegionName" --output table
aws s3 ls
aws iam get-account-summary
```
`--query` filters the JSON output (it uses a small query language called JMESPath); `--output table` prints a table.

Account IDs aren't secret like passwords, but they're private. Mask them (`1234XXXXXXXX`) when sharing output.

---

# Part F: boto3, AWS from Python

## F1. Install

In your project's activated venv:
```powershell
pip install boto3
```

## F2. Sessions, clients and your profile

```python
import boto3

session = boto3.Session(profile_name="learn", region_name="ap-south-1")

sts = session.client("sts")            # a client for one service
identity = sts.get_caller_identity()   # same as: aws sts get-caller-identity

print(identity["Account"])
print(identity["Arn"])
```
- A **Session** holds your credentials and default Region (here: from the `learn` profile you set up with SSO).
- A **client** talks to one service: `session.client("s3")`, `session.client("lambda")`, `session.client("bedrock-runtime")`.
- Client methods mirror the CLI: `aws sts get-caller-identity` ↔ `sts.get_caller_identity()`. The CLI uses dashes, boto3 uses underscores.
- Responses are **plain Python dicts** (parsed from JSON), so everything from Lessons 2 and 4 applies: `response["Account"]`, `.get(...)`, loops, comprehensions.

**No keys in the code.** boto3 finds credentials itself, from the profile, environment variables, or (later, on Lambda) the function's IAM role. That's how it should always be.

## F3. Listing things

```python
ec2 = session.client("ec2")
response = ec2.describe_regions()
region_names = sorted(r["RegionName"] for r in response["Regions"])
print(f"{len(region_names)} regions available")
print([r for r in region_names if r.startswith("ap-")])
```

## F4. Errors from AWS

AWS errors arrive as exceptions. The two you'll see most:

```python
import boto3
from botocore.exceptions import (
    ClientError,
    NoCredentialsError,
    SSOTokenLoadError,
    TokenRetrievalError,
    UnauthorizedSSOTokenError,
)

try:
    session = boto3.Session(profile_name="learn")
    identity = session.client("sts").get_caller_identity()
    print(f"Logged in to account {identity['Account']}")
except (TokenRetrievalError, UnauthorizedSSOTokenError, SSOTokenLoadError):
    print("Your SSO login expired. Run: aws sso login --profile learn")
except NoCredentialsError:
    print("No credentials found. Did you run aws configure sso?")
except ClientError as e:
    code = e.response["Error"]["Code"]          # e.g. AccessDenied
    print(f"AWS said no: {code}")
```
- `ClientError` covers anything AWS rejects (access denied, resource not found, throttling). `e.response["Error"]["Code"]` tells you which.
- An expired or missing SSO login shows up as one of the three SSO errors in the tuple (which one depends on the situation), so they're caught together.
- If you see an error that isn't listed, read the traceback bottom-up, as in Python Lesson 4, and add it.

---

## Where this shows up in AI engineering

- Every later lesson starts with `session.client(...)`. The pattern is the same for S3, Lambda, Bedrock.
- Interviews: "how would you deploy this RAG app?" expects you to talk about Regions, IAM roles (no hard-coded keys), managed services and cost.
- Real incidents: leaked keys, public buckets, runaway costs. Being the engineer who sets up budgets and least privilege by default is a genuine strength.

## Common beginner mistakes

- Using the root user for everything.
- Skipping MFA.
- Creating access keys and pasting them into code or `.env` files that get committed.
- Not setting a budget, then leaving something running.
- Looking at the wrong Region and thinking a resource vanished.
- Forgetting `aws sso login` and getting confusing "token expired" errors.

## Interview questions on this lesson

1. **What is cloud computing and why use it?** On-demand IT resources over the internet, pay-as-you-go, elastic, global, managed.
2. **Region vs Availability Zone?** A Region is a geographic area; AZs are isolated data centres inside it for fault tolerance.
3. **Explain the shared responsibility model.** AWS secures the cloud itself; you secure what you put in it (access, data, config).
4. **IaaS vs PaaS vs SaaS vs serverless?** How much of the stack you manage; serverless = only your code, pay per use.
5. **Why shouldn't you use the root user day to day?** Unlimited, unrestrictable power; if compromised, everything is lost. Lock it with MFA.
6. **How should applications authenticate to AWS?** With IAM roles and temporary credentials, never hard-coded access keys.
7. **What is an ARN?** Amazon Resource Name, the unique identifier for any AWS resource.
8. **How do you avoid surprise AWS bills?** Budgets and alerts, delete unused resources, tag things, pick the right Region and size.

## Quick self-check

1. Is IAM a regional or global service?
2. You created a Lambda function in Mumbai but can't see it in the console. What's the first thing to check?
3. What's the difference between the root user and your Identity Center admin user?
4. Which command shows who you're logged in as?
5. In boto3, what's the difference between a Session and a client?
6. Where should AWS access keys go in your code?

<details>
<summary>Answers</summary>

1. Global.
2. The Region selector at the top right: it's probably set to a different Region.
3. Root is the sign-up email with unlimited, unrestrictable access; use it rarely, with MFA. The admin user logs in through Identity Center with temporary credentials and is for daily work.
4. `aws sts get-caller-identity` (or `sts.get_caller_identity()` in boto3).
5. A Session holds credentials and Region; a client is the object that calls one specific service.
6. Nowhere. Credentials come from your SSO profile locally and from IAM roles when deployed.

</details>
