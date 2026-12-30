# 0: Set up your AWS account

**[Topic 1: Foundations and access](../README.md#topic-1-foundations-and-access)** · **Before you start** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [Kubernetes concepts (Docker and CI/CD)](../../11_docker_and_cicd/topic_02_cicd_and_kubernetes/06_kubernetes_concepts.md) · **Next:** [1: AWS Global Infrastructure: Regions, Availability Zones and Edge Locations](01_global_infrastructure.md)

---

## Overview

Before the first AWS note, you need three things: an AWS account that only you control, a login for your daily work, and the AWS tools on your computer. This page takes you there step by step. It takes about an hour, and you only do it once.

All other AWS notes assume that you've finished this page. When a command ends with `--profile learn`, it uses the login that you create here.

**After this page you can**

- choose the right kind of AWS account and the right plan for learning
- protect the account, so that nobody else can use it at your cost
- get an email before a surprise turns into a large bill
- log in to AWS from your terminal and from Python, without storing a password or a key
- choose the Region and the model name that fit the place where you live

**Why an AI Engineer needs it:** with an AWS account, somebody can start hundreds of servers in a few minutes, and the bill goes to the owner of the account. Stolen logins are used for exactly that. That's why teams do these steps before they build anything, and why the first two questions about a new account are always "who can log in?" and "who gets an email when it becomes expensive?".

**What it costs:** the steps on this page are free. New customers also get credits from AWS for the first months. The other notes say which steps create something that costs money.

## 1. What you'll have at the end

```mermaid
flowchart LR
    R["Root user<br/>owner of the account"] -->|"creates once"| U["Daily user<br/>with admin rights"]
    U -->|"aws login"| B["Browser<br/>password and MFA code"]
    B -->|"temporary access,<br/>up to 12 hours"| P["Profile learn<br/>on your computer"]
    P --> C["Terminal<br/>AWS CLI"]
    P --> Y["Python<br/>boto3"]
    C --> A["AWS"]
    Y --> A
```

**How to read this diagram**

This picture shows how you get from the owner of the account to your first command. Read it from left to right.

1. **The root user** is the owner of the account. You use it on the first day, and then practically never again.
2. **The daily user** is created by the root user. It has admin rights, but it isn't the owner. This is the login that you'll use from now on.
3. **`aws login`** opens your browser. You enter your password and a code from your phone there, and not in the terminal.
4. **AWS gives your computer temporary access.** It's saved under the name `learn` and ends by itself after 12 hours at the latest.
5. **The terminal and Python** both use this profile. That's why you only log in once for both.

The important point is what's missing in the picture: there's no key that you copy into a file. If somebody steals your laptop next month, the access that's saved on it has ended long ago.

## 2. Step 1: Create the account

Since October 2026, there have been two ways to sign up:

| | Sign up for AWS (new) | Sign up for AWS (advanced) |
|---|---|---|
| How you log in | With a login that you already have, such as Google or GitHub | With an email address and its own password |
| Settings | AWS makes most of them for you, and it also chooses the Region | You decide everything yourself |
| Services | A selection | All of them |
| Good for | Trying out an idea quickly | Learning how AWS works, and work in a company |

For these notes, take **Sign up for AWS (advanced)**. You'll choose Regions, write permissions and build networks yourself, and these are exactly the things that the new way hides from you. If you already have an account of the new kind, you can switch on the advanced features in its settings later. After that, there's no way back to the Free plan. AWS explains the differences on the page [Compare sign-up options](https://docs.aws.amazon.com/accounts/latest/reference/sign-up-for-aws.html).

This is how it goes:

1. Open [aws.amazon.com](https://aws.amazon.com/), choose **Create account**, and then the advanced way.
2. Enter your email address and a name for the account. This address becomes the **root user**, the owner of the account. Use one that you'll still have in five years.
3. Choose a long password that you don't use anywhere else, and save it in a password manager.
4. Choose a plan. The next section helps you with that.
5. Enter your address. AWS may also ask for a payment method and a phone number, to check who you are. You type your card details only into the page of AWS, and nowhere else. In some countries, for example in India, AWS also checks an identity document. The name in your account must then be exactly the same as on the document.
6. If AWS asks for a support plan, take **Basic support**. It's free.

### Free plan or paid plan?

| | Free plan | Paid plan |
|---|---|---|
| What you pay | Nothing | Everything that goes beyond your credits |
| When it ends | After six months, or when your credits are used up | Never |
| Services | Many, but not all | All |

New customers get 100 dollars in credits, and up to 100 more for trying out certain services. Begin with the **Free plan**. You can change to the paid plan at any time, but you can't go back.

Two things are good to know in advance:

- **When the Free plan ends, your account is closed.** You then have 90 days to change to the paid plan before everything is deleted. So keep your code in Git and not only in AWS.
- **Claude models need a payment method.** In Amazon Bedrock, the models of Anthropic are sold through the AWS Marketplace, and not everything there is part of the Free plan. If Claude is refused, take a model from Amazon itself, such as Nova. You can also change to the paid plan. The code in the notes stays the same, and only the model name changes.

The conditions change from time to time. The current ones are on the page [Choosing a plan](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html).

## 3. Step 2: Protect the root user

The root user may do everything, including closing the account and changing the payment details. Nobody can take these rights away from it, not even AWS on your behalf. So it gets the best protection, and then you leave it alone.

The protection is called **MFA**, multi-factor authentication. For a login, you then need two things: your password, and a code that's shown on your phone and changes every 30 seconds. If somebody finds out your password, that alone is no longer enough.

1. Sign in to the [AWS console](https://console.aws.amazon.com/) as the root user. The console is the website on which you manage AWS.
2. Click on the name of your account at the top right, and choose **Security credentials**.
3. Under **Multi-factor authentication (MFA)**, choose **Assign MFA device**. Take a passkey or an authenticator app on your phone, and follow the steps.
4. On the same page, look at **Access keys**. The list must be empty. An access key of the root user would be a master key in a text file.
5. Click on the name of your account again, and choose **Account**. Look for **IAM user and role access to Billing information**, and activate it. Without this, your daily user can't see the costs, even if it's an administrator.

Sign out and sign in again once, to see whether you're asked for the code.

## 4. Step 3: Get an email before it becomes expensive

A **budget** is an amount that AWS compares with your costs. When you come close to it, AWS sends you an email.

1. Search for **Billing and Cost Management** in the console, and open **Budgets** there.
2. Choose **Create budget** and then **Use a template (simplified)**.
3. Take the template **Zero spend budget**, enter your email address, and create it. It writes to you as soon as you leave the free limits.
4. Create a second one with the template **Monthly cost budget** and an amount that wouldn't hurt you, for example 5 dollars.

A budget has two limits that you should know. It only warns you, and doesn't switch anything off. And the costs appear in it some hours late. So the best protection is a habit: delete what you've created directly after each exercise. Every note with a practical part ends with the clean-up.

## 5. Step 4: Create your daily user

There are two ways to do this. Both give you a login with a password and MFA, and both give your computer only temporary access.

**You learn alone: create an IAM user.** IAM is the service in which users and their rights are managed.

1. Open **IAM** in the console, then **Users**, and choose **Create user**.
2. Give the user a name, for example `learn-admin`. Tick **Provide user access to the AWS Management Console** and choose a password.
3. For the permissions, choose **Attach policies directly**, search for `AdministratorAccess` and tick it.
4. When the user is created, AWS shows you a **console sign-in URL**. Save it as a bookmark. This is where you log in from now on.
5. Sign out as root, and sign in with the new user. Set up MFA for this user too, in the same place as before.

Don't create an access key for this user. Many older instructions do that, and it's the most common way in which AWS accounts are stolen: the key ends up in a file, the file in Git, and Git on GitHub.

**You work in a company, or you're on the paid plan: use IAM Identity Center.** This service gives a whole team one login page for several AWS accounts. In a company, somebody has usually set it up already, and you get an invitation by email. If you want to try it in your own account, note that it needs an AWS Organization, and an account on the Free plan is moved to the paid plan as soon as it becomes part of one. [Getting started with IAM Identity Center](https://docs.aws.amazon.com/singlesignon/latest/userguide/getting-started.html) explains the steps.

`AdministratorAccess` is a lot of power. For your own account with nothing but exercises in it, that's fine. Your programs get much smaller rights, and you'll learn how from [2: IAM](02_iam_fundamentals.md) on.

## 6. Step 5: Install the AWS CLI

The **AWS CLI** is a program called `aws`. With it, you give AWS orders from your terminal instead of clicking through the console. That's faster, you can write it down, and somebody else can repeat it.

**Windows (PowerShell):**

```powershell
irm https://awscli.amazonaws.com/v2/install.ps1 | iex
```

**Mac and Linux:**

```bash
curl -fsSL https://awscli.amazonaws.com/v2/install.sh | bash
```

Both lines download the installer from AWS and start it. If you'd rather click, the page [Installing the AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html) also has normal installers for Windows and Mac.

Close the terminal and open a new one. An open terminal doesn't know programs that were installed after it was opened. Then check it:

```shell
aws --version
```

The answer begins with something like `aws-cli/2.36.0`. The first number must be 2, and the second at least 32, because the login in the next step doesn't exist in older versions. `aws update` gets you the newest one.

## 7. Step 6: Log in from the terminal

```shell
aws login --profile learn
```

1. The first time, AWS asks for a **Region**. That's the place where the computers you use are standing. Type `ap-south-1` for Mumbai, or choose another one from [Step 8](#9-step-8-choose-your-region-and-your-model).
2. Your browser opens. Choose your daily user there, and not the root user.
3. Go back to the terminal. It tells you that the login has worked.

The access is valid for up to 12 hours. The next day, you run the same command again. If your company uses IAM Identity Center, there are two other commands. You run the first one only once, and the second one every day:

```shell
aws configure sso --profile learn
aws sso login --profile learn
```

**Ask AWS who you are.** This is the most useful command for a beginner, because it changes nothing and shows whether everything works:

```shell
aws sts get-caller-identity --profile learn
```

```json
{
    "UserId": "AIDAEXAMPLEUSERID1234",
    "Account": "111122223333",
    "Arn": "arn:aws:iam::111122223333:user/learn-admin"
}
```

- **`Account`** is the number of your account, with 12 digits. When a note says `YOUR_ACCOUNT_ID`, it means this number.
- **`Arn`** is the full address of your user in AWS. At the end, you must see your daily user. If it says `root`, you chose the wrong login in the browser.

**What is a profile?** It's a name for a set of settings. The file `.aws/config` in your home folder now contains the section `learn`, with your Region and your login, but without a password. You can have several profiles side by side, for example `learn` and `work`. Because every command in the notes says `--profile learn`, you can't delete something in the account of your company by mistake.

## 8. Step 7: The same from Python

**boto3** is the Python library for AWS. Install it in your virtual environment. The part in brackets is needed so that boto3 can use the login from the last step:

```shell
pip install "boto3[crt]"
```

```python
import boto3

session = boto3.Session(profile_name="learn")
me = session.client("sts").get_caller_identity()

print("Account:", me["Account"])
print("Region:", session.region_name)
```

A **session** knows who you are and in which Region you work. A **client** talks to one single service, here to STS, the service that answers the question "who am I?".

Many examples in the notes create a client without a session, for example `boto3.client("bedrock-runtime")`. That's on purpose. The same code later runs on a server in AWS, and there's no profile called `learn` there. On your computer, tell Python once in each terminal which profile it should take:

**Windows (PowerShell):**

```powershell
$env:AWS_PROFILE = "learn"
```

**Mac and Linux:**

```bash
export AWS_PROFILE=learn
```

## 9. Step 8: Choose your Region and your model

AWS has data centres in many places in the world, and each place is a **Region** with its own name. The notes use `ap-south-1`, which is Mumbai. If you live somewhere else, take a Region near you. Your requests are then faster, and your data stays in your part of the world.

The Claude models in Bedrock have a prefix that says in which area a request may be answered:

| You live in | Region | Model name |
|---|---|---|
| India | `ap-south-1` (Mumbai) | `in.anthropic.claude-haiku-5-5` |
| Europe | `eu-central-1` (Frankfurt) | `eu.anthropic.claude-haiku-5-5` |
| United States | `us-east-1` (Northern Virginia) | `us.anthropic.claude-haiku-5-5` |
| Canada | `ca-central-1` | `ca.anthropic.claude-haiku-5-5` |
| Japan | `ap-northeast-1` (Tokyo) | `jp.anthropic.claude-haiku-5-5` |
| Australia | `ap-southeast-2` (Sydney) | `au.anthropic.claude-haiku-5-5` |
| Somewhere else | A Region near you | `global.anthropic.claude-haiku-5-5` |

So if you live in Germany, read `eu-central-1` wherever a note says `ap-south-1`, and `eu.` wherever a model name begins with `in.`. Not every service and every model exists in every Region. If a note uses something that's only available in a few places, it says so.

**Your first question to a model.** This proves that the account, the login, the Region and the model fit together. Create a file called `messages.json`:

```json
[{"role": "user", "content": [{"text": "Explain in one sentence what a vector database is."}]}]
```

```shell
aws bedrock-runtime converse --model-id in.anthropic.claude-haiku-5-5 --messages file://messages.json --profile learn
```

The answer is a JSON text. The sentence of the model is in it under `output`, and under `usage` you see how many tokens you've used. This one question costs far less than a cent. If the model is refused, try the same command with `global.amazon.nova-2-lite-v1:0`.

## 10. How the commands in the AWS notes are written

- **They're the same on Windows, Mac and Linux.** Every command is in one line. [Command line basics](../../02_git_and_command_line/topic_01_command_line_and_git_basics/01_command_line_basics.md#9-the-commands-in-these-notes-on-windows-mac-and-linux) shows the few differences that are left.
- **Words in capital letters are placeholders.** Write your own value instead of `YOUR_BUCKET`, `YOUR_ACCOUNT_ID` or `YOUR_TOPIC_ARN`. Often the answer of one command contains the value that you need for the next one.
- **Longer settings are in a file.** If a note says "create a file called `trust.json`", save it in the folder in which your terminal is standing. The command then reads it with `file://trust.json`.
- **`--profile learn` is at the end of every command.** If you've given your profile another name, change it there.

One honest note: all commands were checked with the AWS CLI, which knows the name and the form of every setting. They weren't run in a real account. So the numbers and names in the answers are examples, and yours will look different.

## 11. When something doesn't work

| What you see | Why | What to do |
|---|---|---|
| `aws` isn't recognised, or `command not found` | The terminal was already open during the installation | Close it and open a new one |
| `Unable to locate credentials` | No profile was named | Add `--profile learn`, or set `AWS_PROFILE` |
| `The config profile (learn) could not be found` | You haven't logged in under this name yet | `aws login --profile learn` |
| `Your session has expired` | The 12 hours are over | `aws login --profile learn` |
| `Missing Dependency` in Python | boto3 was installed without the additional part | `pip install "boto3[crt]"` |
| `AccessDenied` for nearly everything | Your user has no rights | Check in IAM whether it has `AdministratorAccess` |
| `AccessDeniedException` only for a model | The model isn't available for your account or your plan | Try the Nova model from [Step 8](#9-step-8-choose-your-region-and-your-model), or change the plan |
| You don't see something that you created | The console shows another Region | Change the Region at the top right |

## Common mistakes

- Working with the root user every day, because it's already logged in. Sign out after Step 2.
- Creating an access key because an old video does it that way. With `aws login`, you don't need one.
- Setting up a budget and relying on it. It only sends emails. Delete what you no longer need yourself.
- Forgetting the clean-up. The usual forgotten things are virtual servers, NAT gateways, load balancers, databases and SageMaker endpoints. They cost money even when nobody uses them.
- Creating things in several Regions by accident. Look at the Region at the top right of the console before you click on "Create".

## Interview questions with answers

**Question 1: You get a new, empty AWS account for a project. What do you do first?**

**Answer:** Before I build anything, I make the account safe. The root user gets MFA and no access keys, and after that, nobody uses it any more. People log in through IAM Identity Center or with their own user and MFA, and programs get roles. Then I set up a budget with an email to the team, and switch on CloudTrail, so that we can see later who changed what. Only then do I start with the actual project.

**Why it matters:** the question shows whether you think about security and costs at the beginning, or only after the first incident.

**Real example:** A developer creates an access key for a quick test and pushes it to a public repository. Programs that search GitHub for such keys find it within minutes, and start large servers with it. With a login that ends after some hours, there'd have been nothing to find.

**Follow-up:** Why isn't a strong password enough for the root user? **Answer:** A password can be stolen by a fake login page or taken from another website that was hacked. With MFA, the attacker also needs my phone.

---

**Question 2: How does your code get access to AWS on your laptop, and how on a server?**

**Answer:** On my laptop, I log in through the browser and get temporary access for some hours, which is stored under a profile. On a server, in a container or in Lambda, there's no profile. There, the program has a role, and AWS renews the temporary access by itself. boto3 looks for access in several places in a fixed order, so the same code works in both places without a change.

**Why it matters:** if you know this, you'll never write a key into the code.

**Follow-up:** Your code works on your laptop and gets `AccessDenied` on the server. Why? **Answer:** On the laptop, it had my admin rights, and on the server, it only has the rights of its role. So the role is missing a permission, and the error message says which one.

### More questions, short answers

1. **What's a profile?** A name for a Region and a login on your computer, so that several accounts can be used side by side.
2. **Does a budget stop the costs?** No. It only sends a message.
3. **What does `aws sts get-caller-identity` show?** Which account and which user or role you're working with at the moment.

## Quick self-check

1. Which user do you use for your daily work, and which one do you leave alone?
2. A command says `Unable to locate credentials`. What do you try first?
3. You live in Japan. What do you write instead of `ap-south-1` and `in.anthropic.claude-haiku-5-5`?

<details>
<summary>Answers</summary>

1. The daily user that you created in Step 4. The root user is only for the few things that nobody else may do, such as closing the account.
2. Add `--profile learn` at the end. If that doesn't help, log in again with `aws login --profile learn`.
3. `ap-northeast-1` and `jp.anthropic.claude-haiku-5-5`.

</details>

## Resources

- [Login for local development with `aws login`](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sign-in.html): the official page about this login
- [Best practices for the root user](https://docs.aws.amazon.com/IAM/latest/UserGuide/root-user-best-practices.html): what it's needed for, and how to protect it
- [Using a budget template](https://docs.aws.amazon.com/cost-management/latest/userguide/budget-templates.html): all templates explained
- [Credentials in boto3](https://docs.aws.amazon.com/boto3/latest/guide/credentials.html): in which order boto3 looks for access

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Foundations and access.

**Previous:** [Kubernetes concepts (Docker and CI/CD)](../../11_docker_and_cicd/topic_02_cicd_and_kubernetes/06_kubernetes_concepts.md) · **Next:** [1: AWS Global Infrastructure: Regions, Availability Zones and Edge Locations](01_global_infrastructure.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_01_foundations_and_iam/00_set_up_aws.md)*
