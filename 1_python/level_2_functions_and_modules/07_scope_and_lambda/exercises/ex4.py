# Topic 07 - Exercise 4: A counter that limits itself
#
# What to do:
#   1. Write make_limiter(max_calls). It returns a function allow().
#   2. allow() returns True for the first max_calls calls and False after that.
#   3. Create two limiters for two users with the limits 2 and 3. Show that they don't influence each other.
#   4. Use no class and no global variable.
#
# Hints:
#   - The counter lives in the outer function. The inner one needs nonlocal.
#
# You're done when:
#   - Four calls for the first user give True, True, False, False.

# Write your code below
