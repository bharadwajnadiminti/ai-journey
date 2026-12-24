# Topic 07 - Exercise 1: Repair the scope errors
#
# What to do:
#   1. Each of the three functions below has a problem with scope. Call them one at a time and read the error or the wrong result.
#   2. Write in a comment what Python sees as local.
#   3. Repair all three without using the word global.
#
# Hints:
#   - Pass values in as arguments and return the new value.
#   - One of the names hides a built-in function.
#
# You're done when:
#   - All three calls work, and none of the functions changes anything outside itself.

total_tokens = 0


def add_tokens(amount):
    total_tokens = total_tokens + amount
    return total_tokens


def average(scores):
    sum = 0
    for s in scores:
        sum += s
    return sum([sum]) / len(scores)


def remember(message):
    history.append(message)


history = []

# Write your code below
