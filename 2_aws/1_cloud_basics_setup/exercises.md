# AWS Lesson 1: Exercises

Tick each box as you go. When you're done, reply in the thread with the answers asked for
(**mask your account ID** like `1234XXXXXXXX`, and never paste passwords, codes or keys).

## Ex 1: Concepts (answer in your own words, in the thread)
1. Explain the shared responsibility model with one example of each side.
2. Region vs Availability Zone, with a real Region name for India.
3. Why does this track use serverless services so much?
4. Free plan vs Paid plan: what happens when the Free plan ends, and why start on it?

## Ex 2: Create and secure the account
- [ ] Account created on the **Free plan**
- [ ] Root user has **MFA** enabled (signed out and back in to test it)
- [ ] Account alias created (optional)
- [ ] **Zero spend budget** created, and Cost Explorer opened once
- [ ] IAM access to billing turned on

Tell me: which plan you chose, and whether the zero-spend budget email arrived.

## Ex 3: Everyday admin user
- [ ] IAM Identity Center enabled (note which Region)
- [ ] User created, MFA set up for it
- [ ] `AdministratorAccess` permission set assigned to your account
- [ ] Logged in to the console through the access portal, not as root

Tell me: the Region Identity Center is in, and what the top-right corner of the console shows when you're logged in through the portal.

## Ex 4: AWS CLI
- [ ] `aws --version` works
- [ ] `aws configure sso` done, profile named `learn`
- [ ] `aws sso login --profile learn` works

Run these and paste the output (masked):
```powershell
aws sts get-caller-identity --profile learn
aws ec2 describe-regions --profile learn --query "Regions[].RegionName" --output table
```
Then answer: in the `Arn` from the first command, which part shows you're using a temporary role?

## Ex 5: boto3 (`ex5_whoami.py`)
Open `ex5_whoami.py` and complete it. Run it and paste the output (masked).

## Bonus
Look at `C:\Users\bhara\.aws\config` in VS Code (read it, don't change it).
1. Which lines came from your answers to `aws configure sso`?
2. Why is it safe that this file has no passwords or keys in it? Where does the login token live instead?
