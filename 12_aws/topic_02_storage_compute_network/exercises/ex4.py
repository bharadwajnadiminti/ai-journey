# Topic 2 - Exercise 4: Secrets with rotation
#
# 1. Save a secret as JSON. Read it with a cache of 5 minutes, with a fresh read after a login error.
# 2. A role that may read exactly this secret. Prove that a second one is refused.
# 3. Write the four steps of a rotation function (create, set, test, finish) against a PostgreSQL on your computer.
# 4. During the rotation, a script logs in once per second. Aim: no errors.
# 5. Compare with Parameter Store: price, size, rotation. What belongs where?
# 6. Encrypt 1 MB of data with envelope encryption by hand: data key from KMS, AES-GCM locally.

# Write your code below
