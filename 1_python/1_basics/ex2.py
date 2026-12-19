# Lesson 1 - Ex 2: Token cost calculator
#
# Given:
#   input_tokens  = 3_500
#   output_tokens = 800
#   input price   = $0.15 per 1 million tokens
#   output price  = $0.60 per 1 million tokens
#
# Compute and print, nicely formatted:
#   1. Cost of ONE request in USD
#   2. Cost of 20,000 requests per day in USD
#   3. Monthly cost in rupees (1 USD = Rs 85, 30 days)
#
# Hints:
#   - Do all the dollar maths first, convert to rupees last.
#   - Put fixed numbers (prices, rate, days) in clearly named variables,
#     never type 85 or 30 directly inside a formula.
#   - Try the ":," and ":.2f" format specs, e.g. f"{x:,.2f}".

# ---- Solution ----

# Step 1: inputs. Every fixed number gets a name, so no magic numbers in formulas.
input_tokens = 3_500
output_tokens = 800
input_price_per_million = 0.15     # USD
output_price_per_million = 0.60    # USD
requests_per_day = 20_000
usd_to_inr = 85
days_per_month = 30

# Step 2: cost of one request = input cost + output cost.
# Prices are per million tokens, so divide the token count by 1,000,000 first.
input_cost = input_tokens / 1_000_000 * input_price_per_million
output_cost = output_tokens / 1_000_000 * output_price_per_million
cost_per_request_usd = input_cost + output_cost

# Step 3: scale up to a day, then to a month, and only convert to rupees at the end.
daily_cost_usd = cost_per_request_usd * requests_per_day
monthly_cost_usd = daily_cost_usd * days_per_month
monthly_cost_inr = monthly_cost_usd * usd_to_inr

# Step 4: print with labels. Tiny amounts need more decimals or they show as 0.00.
print(f"Cost per request : ${cost_per_request_usd:.6f}")
print(f"Daily cost       : ${daily_cost_usd:,.2f}")
print(f"Monthly cost     : Rs {monthly_cost_inr:,.2f}")

# Sanity check: about $0.001 per request x 20,000 = about $20 a day,
# x 30 days x 85 = about Rs 51,000 a month. The output should match that.
