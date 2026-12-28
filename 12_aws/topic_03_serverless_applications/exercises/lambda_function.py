# Topic 3 - Exercise 1: A function that summarises documents
#
# 1. S3 event for new files under in/, Lambda, Bedrock, result under out/. Never trigger itself in a loop.
# 2. Idempotent: the same event twice writes only one result and calls the model only once.
# 3. Errors: file too large, model throttled, invalid content. Which ones are repeated, which go to the failure target?
# 4. Measure cold start and warm start with 256, 512 and 1024 MB. Which setting is the cheapest per call?
# 5. Tests locally with a stored event and a stand-in for the model.
# 6. In ex1.md: when would Lambda be the wrong choice for this?

# Write your code below
