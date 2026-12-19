# Lesson 1 - Bonus: Rough token estimator
#
# Rule of thumb: 1 token is about 4 characters of English text.
#
# 1. Take a prompt string and estimate its token count.
# 2. Print whether it fits within context_limit = 50 tokens.
# 3. Test it on the prompt you built in ex3.py.
#
# Think about it: what should happen when the estimate is a decimal like 12.25?
#
# Hints:
#   - Compare round(), // and math.ceil(). Which one is the SAFE choice
#     when you must never go over a limit?
#   - math.ceil needs "import math" at the top of the file.

context_limit = 50

# Write your code below

