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

# Write your code below

# ex4_main.py

from llm_utils import estimate_tokens, calculate_cost

# Estimate input tokens
input_tokens = estimate_tokens(prompt)

# Assume output tokens
output_tokens = 300

# Model pricing per million tokens
input_price = 0.15
output_price = 0.60

# Calculate cost for one request
one_request_cost = calculate_cost(
    input_tokens,
    output_tokens,
    input_price,
    output_price
)

# Calculate cost for 10,000 requests
total_requests = 10_000
total_cost = one_request_cost * total_requests

print("Input tokens:", input_tokens)
print("Output tokens:", output_tokens)
print(f"Cost per request: ${one_request_cost:.10f}")
print(f"Cost for 10,000 requests: ${total_cost:.6f}")

# Self-test only runs when llm_utils.py is executed directly.
# When imported, __name__ becomes "llm_utils", not "__main__".