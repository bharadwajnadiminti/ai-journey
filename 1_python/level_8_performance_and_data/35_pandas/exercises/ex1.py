# Topic 35 - Exercise 1: Which model is worth it? (Pandas)
#
# data/requests.csv holds the log of an assistant. Each row is one request, checked by a person.
# The columns: request_id, created_at, topic, model, input_tokens, output_tokens, seconds,
# correct, rating (1 to 5, often empty).
#
# 1. load(path) -> DataFrame
#      - created_at as a real date
#      - remove duplicate request_ids
#      - clean up topic: no spaces, lower case
#      - DON'T drop rows with missing seconds. Print how many there are.
#
# 2. add_cost(df)     a new column cost_inr, from the prices below
#
# 3. compare(df)      one row per model: number of requests, accuracy, p50 and p95 of seconds,
#                     average rating, number of ratings, average cost per request
#
# 4. weak_spots(df)   accuracy AND number of requests for each combination of topic and model,
#                     worst first
#
# Then:
#   1. Print all the results, rounded.
#   2. Cost per CORRECT answer for each model: total cost / number of correct answers.
#   3. Calculate a routing rule: the worst topic of the small model goes to the large one, and
#      everything else goes to the small one. Estimate accuracy and average cost from the
#      groups, weighted by the number of requests per topic.
#   4. Write your recommendation in a comment, in 3 sentences, as if for your manager. Say
#      also what this data CAN'T prove.
#
# Hints:
#   - pd.read_csv(path, parse_dates=["created_at"])
#   - .agg(p95=("seconds", lambda s: s.quantile(0.95)))
#   - merge with validate="many_to_one" for the prices.
#   - Path(__file__).parent / "data" / "requests.csv" works from any folder.

from pathlib import Path

import pandas as pd

# rupees per 1 million tokens, invented for this exercise
prices = pd.DataFrame({
    "model": ["small", "large"],
    "input_price": [25.0, 250.0],
    "output_price": [125.0, 1250.0],
})

# Write your code below

