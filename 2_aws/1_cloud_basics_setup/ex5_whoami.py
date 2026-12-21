# AWS Topic 1 - Ex 4: Who am I, and where am I? (your first boto3 script)
#
# Before running:
#   1. Activate your venv and run:  pip install boto3
#   2. Log in:                      aws sso login --profile learn
#
# Write a script that:
#   1. Creates a boto3 Session using the "learn" profile and region "ap-south-1".
#   2. Calls STS get_caller_identity and prints:
#        Account : 1234XXXXXXXX   <- print it MASKED: first 4 digits, then 8 X's
#        Role    : AWSReservedSSO_AdministratorAccess_...   (the part of the ARN after "assumed-role/",
#                                                          up to the next "/")
#        User    : bharadwaj-admin                          (the last part of the ARN)
#   3. Uses the EC2 client's describe_regions() to print:
#        - how many Regions are available
#        - the names of the Regions that start with "ap-", sorted
#   4. Uses describe_availability_zones() to print each Mumbai AZ on its own line:
#        ap-south-1a  aps1-az1  available
#   5. Wraps everything in try/except so that:
#        - an expired/missing SSO login prints "Run: aws sso login --profile learn"
#        - any other AWS ClientError prints its error code
#
# Write it as functions:
#   mask_account(account_id: str) -> str
#   get_identity(session) -> dict        # {"account": ..., "role": ..., "user": ...}
#   asia_pacific_regions(session) -> list[str]
#   mumbai_zones(session) -> list[tuple[str, str, str]]   # (zone name, zone id, state)
#   main()                               # called under  if __name__ == "__main__":
#
# Hints:
#   - arn.split("/") splits the ARN into parts. Print it once to see what you get.
#   - Exceptions to import from botocore.exceptions: ClientError, NoCredentialsError,
#     TokenRetrievalError, UnauthorizedSSOTokenError, SSOTokenLoadError
#   - Never hard-code keys. The profile does the work.

# Write your code below

