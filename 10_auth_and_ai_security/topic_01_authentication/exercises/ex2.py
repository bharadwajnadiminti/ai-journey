# Topic 1 - Exercise 2: Sessions in Redis
#
# 1. FastAPI with /login, /me, /logout, /logout-everywhere. The sessions are in Redis, only as a hash.
# 2. Cookie: HttpOnly, Secure, SameSite=Lax. A new session ID after each login.
# 3. Expires after 30 minutes without use, and after 12 hours in any case.
# 4. /sessions shows the user's own devices with the last use, and each one can be ended individually.
# 5. Tests: expired, logged out, a foreign session ID, two devices, changing the password ends all others.

# Write your code below
