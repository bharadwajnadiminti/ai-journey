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

import math  # normally this goes at the very top of the file

chars_per_token = 4
prompt = """You are a SQL expert.
Answer in exactly 3 bullet points.

Question: How do window functions work?"""

# Round UP: a partial token still costs a whole token, so never under-count.
estimated_tokens = math.ceil(len(prompt) / chars_per_token)
fits = estimated_tokens <= context_limit

print(f"Characters       : {len(prompt)}")
print(f"Estimated tokens : {estimated_tokens}")
print(f"Context limit    : {context_limit}")
print(f"Fits in limit?   : {fits}")
