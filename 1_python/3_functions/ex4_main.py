# Lesson 3 - Ex 4 (part 2): importing your module
#
#   1. Import estimate_tokens and calculate_cost from llm_utils.
#   2. For the prompt below, estimate input tokens, assume output_tokens = 300,
#      and print the cost of one request and of 10,000 requests
#      (prices: $0.15 input, $0.60 output, per million tokens).
#   3. Run llm_utils.py directly, then run ex4_main.py.
#      In a comment, explain why the self-test only printed in ONE of the two runs.
#
# Hints:
#   - from llm_utils import estimate_tokens, calculate_cost
#   - Run both files from inside the lesson03 folder so Python finds llm_utils.

prompt = """You are a senior data analyst.
Answer ONLY from the context. If unsure, say "I don't know".

Context: Q3 revenue was 4.2 Cr, up 12% from Q2.

Question: How did revenue change?"""

# ---- Solution ----

# Step 1: import only the two functions we need from our own module.
from llm_utils import estimate_tokens, calculate_cost

# Step 2: inputs.
output_tokens = 300
input_price_per_million = 0.15
output_price_per_million = 0.60
requests = 10_000

# Step 3: estimate input tokens, then cost per request and for the batch.
input_tokens = estimate_tokens(prompt)
cost_per_request = calculate_cost(
    input_tokens, output_tokens, input_price_per_million, output_price_per_million
)
total_cost = cost_per_request * requests

# Step 4: report.
print(f"Input tokens             : {input_tokens}")
print(f"Output tokens            : {output_tokens}")
print(f"Cost per request         : ${cost_per_request:.6f}")
print(f"Cost for {requests:,} requests : ${total_cost:,.2f}")

# Why the self-test printed in only one run:
# `python llm_utils.py` runs the file directly, so __name__ == "__main__" and
# the self-test block runs. `python ex4_main.py` only IMPORTS llm_utils, so
# inside it __name__ is "llm_utils" and the block is skipped.
