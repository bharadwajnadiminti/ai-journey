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

# ---- Solution ----

import math


def estimate_tokens(text: str, chars_per_token: int = 4) -> int:
    """Estimate how many tokens a piece of text uses, rounding up."""
    return math.ceil(len(text) / chars_per_token)


def calculate_cost(
    input_tokens: int,
    output_tokens: int,
    input_price_per_million: float,
    output_price_per_million: float,
) -> float:
    """Return the USD cost of one request. Prices are per million tokens."""
    input_cost = input_tokens / 1_000_000 * input_price_per_million
    output_cost = output_tokens / 1_000_000 * output_price_per_million
    return input_cost + output_cost


# This block runs only when this file is run directly (python llm_utils.py).
# When another file imports llm_utils, __name__ is "llm_utils", so it's skipped.
if __name__ == "__main__":
    cost = calculate_cost(3_500, 800, 0.15, 0.60)
    print(f"Self-test cost: ${cost:.6f}")

    # Floats are approximate, so compare with math.isclose instead of ==.
    # assert stops the program with an error if the condition is False.
    assert math.isclose(cost, 0.001005), "calculate_cost gave the wrong answer"
    assert estimate_tokens("Hello") == 2
    print("Self-test passed")
