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

# Write your code below

input_tokens = 3_500
output_tokens = 800
# FIX: after dividing by 10**6 these are prices PER TOKEN, so the names say so
input_price_per_token = 0.15 / (10 ** 6)
output_price_per_token = 0.60 / (10 ** 6)

#   1. Cost of ONE request in USD
# FIX: lowercase snake_case name
one_request_usd = input_tokens * input_price_per_token + output_tokens * output_price_per_token
# FIX: .2f printed 0.00 and hid the real value, so use 6 decimals for tiny amounts; added a label
print(f"Cost per request : ${one_request_usd:.6f}")

#   2. Cost of 20,000 requests per day in USD
requests_per_day = 20_000
daily_cost_usd = requests_per_day * one_request_usd
print(f"Daily cost       : ${daily_cost_usd:,.2f}")

#   3. Monthly cost in rupees (1 USD = Rs 85, 30 days)
usd_to_inr = 85
days_in_month = 30
# FIX (the real bug): start from the DAILY cost, not the cost of one request.
# Before, this printed Rs 2.56 instead of Rs 51,255.
monthly_cost_inr = daily_cost_usd * days_in_month * usd_to_inr
print(f"Monthly cost     : Rs {monthly_cost_inr:,.2f}")
