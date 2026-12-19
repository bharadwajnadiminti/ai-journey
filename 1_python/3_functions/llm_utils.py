# Lesson 3 - Ex 4 (part 1): your own module
#
# Put these two functions in THIS file:
#
#   estimate_tokens(text, chars_per_token=4) -> int
#       (copy your version from ex1.py)
#
#   calculate_cost(input_tokens, output_tokens,
#                  input_price_per_million, output_price_per_million) -> float
#       Returns the cost of one request in USD.
#
# At the bottom, add an  if __name__ == "__main__":  block that runs a quick
# self-test (for example, check calculate_cost(3_500, 800, 0.15, 0.60) is about
# 0.001005, the answer from L1 Ex 2).
#
# Then do part 2 in ex4_main.py.

# Write your code below

import math

def estimate_tokens(text, chars_per_token=4):
    return math.ceil(len(text)/chars_per_token)

def calculate_cost(input_tokens, output_tokens, input_price_per_million, output_price_per_million) -> float:
    input_cost = input_tokens / 1_000_000 * input_price_per_million
    output_cost = output_tokens / 1_000_000 * output_price_per_million
    return input_cost + output_cost

if __name__ == "__main__":
    result = calculate_cost(3_500, 800, 0.15, 0.60)

    print("Self-test:", result)
    assert math.isclose(result, 0.001005)

    print("Self-test passed!")