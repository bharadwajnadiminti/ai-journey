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

# ---- Solution ----

import math   # imports normally go at the very top of a file

chars_per_token = 4

# Step 1: a prompt to measure (the one from ex3).
prompt = """You are a SQL expert.
Answer in exactly 3 bullet points.

Question: How do window functions work?"""

# Step 2: estimate tokens. len / 4 can give a decimal like 24.25.
# Round UP with math.ceil: a partial token still costs a full token,
# and for limits it's always safer to over-estimate than under-estimate.
estimated_tokens = math.ceil(len(prompt) / chars_per_token)

# Step 3: compare with the limit. <= because exactly 50 still fits.
fits = estimated_tokens <= context_limit

# Step 4: report.
print(f"Characters       : {len(prompt)}")
print(f"Estimated tokens : {estimated_tokens}")
print(f"Context limit    : {context_limit}")
print(f"Fits in limit?   : {fits}")
