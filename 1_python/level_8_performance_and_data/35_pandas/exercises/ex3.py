# Topic 35 - Exercise 3: What did it cost?
#
# What to do:
#   1. Calculate the cost of each request from tokens and prices. Input and output have different prices, per million tokens.
#   2. Print the cost per user and month, and the total.
#   3. There's a model in the log that isn't in the price list. Don't let it disappear silently: report it.
#   4. Show what happens if a model appears twice in the price list, and how validate= protects you.
#
# Hints:
#   - After a left merge, the price is empty for unknown models.
#   - pd.to_datetime(...).dt.strftime("%Y-%m")
#
# You're done when:
#   - The model "beta" is reported, and the known costs add up to 0.027.

import pandas as pd

usage = pd.DataFrame({
    "user": ["asha", "asha", "ravi", "ravi"],
    "day": ["2026-02-27", "2026-03-02", "2026-03-02", "2026-03-05"],
    "model": ["small", "large", "large", "beta"],
    "input_tokens": [2000, 1000, 4000, 500],
    "output_tokens": [500, 200, 500, 100],
})
prices = pd.DataFrame({
    "model": ["small", "large"],
    "input_price": [0.5, 3.0],
    "output_price": [1.0, 15.0],
})

# Write your code below
