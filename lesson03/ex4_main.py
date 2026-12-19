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

