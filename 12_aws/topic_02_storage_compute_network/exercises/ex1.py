# Topic 2 - Exercise 1: A document store
#
# 1. Create a bucket: public access blocked, versioning on, encryption with a KMS key of your own, bucket key on.
# 2. upload(tenant, name, content): key tenant/yyyy/mm/id/name, content type, SHA-256 as metadata. No duplicate uploads.
# 3. An upload directly from the browser with a presigned URL: at most 20 MB, only PDF, valid for 5 minutes.
# 4. Lifecycle: originals after 90 days into a cheaper class, old versions deleted after 30 days, broken uploads after 7.
# 5. Delete a file, and get it back.
# 6. Tests with moto. Then once against the real S3. Clean up at the end, including all versions.

# Write your code below
