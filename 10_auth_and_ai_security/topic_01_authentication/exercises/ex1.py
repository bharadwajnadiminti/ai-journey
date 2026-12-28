# Topic 1 - Exercise 1: Passwords done properly
#
# 1. register(email, password), login(email, password), change_password(user, old, new). Users in SQLite.
# 2. Argon2id with pwdlib. At least 12 characters, at most 128, refused if it's in a list of 1,000 frequent ones.
# 3. The same answer and nearly the same duration, whether or not the account exists. Measure 50 attempts each.
# 4. Ten wrong attempts per account and hour, then a pause. The right password in between resets the counter.
# 5. Upgrade: users with an old, weaker hash get a new one at the next login, without noticing anything.
# 6. Tests for everything, including: the password appears neither in the database nor in any log line.

# Write your code below
