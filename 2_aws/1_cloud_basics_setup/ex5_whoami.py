# AWS Lesson 1 - Ex 5: Who am I? (your first boto3 script)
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
#   4. Wraps everything in try/except so that:
#        - an expired/missing SSO login prints "Run: aws sso login --profile learn"
#        - any other AWS ClientError prints its error code
#
# Write it as functions:
#   mask_account(account_id: str) -> str
#   get_identity(session) -> dict        # {"account": ..., "role": ..., "user": ...}
#   asia_pacific_regions(session) -> list[str]
#   main()                               # called under  if __name__ == "__main__":
#
# Hints:
#   - arn.split("/") splits the ARN into parts. Print it once to see what you get.
#   - Exceptions to import from botocore.exceptions: ClientError, NoCredentialsError,
#     TokenRetrievalError, UnauthorizedSSOTokenError, SSOTokenLoadError
#   - Never hard-code keys. The profile does the work.

# Write your code below

