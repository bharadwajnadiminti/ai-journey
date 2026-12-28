# Topic 1 - Exercise 4: Forging tokens
#
# 1. create(user) and check(token) with PyJWT, first with HS256 and then with RS256 or ES256.
# 2. Write 8 attacks as tests: changed content, alg none, expired, wrong audience, wrong issuer, another key,
#    exp missing, public key used as an HS256 secret.
# 3. Write a second, deliberately careless check (only decodes the content). Which attacks get through?
# 4. Access token 15 minutes, refresh token 30 days with rotation. A refresh token used twice ends the family.
# 5. Exchange the signing key with kid, without logging anyone out.
# 6. In ex4.md: for which of your projects would a session be the better choice, and why?

# Write your code below
