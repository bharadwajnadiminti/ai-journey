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

input_tokens  = 3_500
output_tokens = 800
input_price   = 0.15 / (10 ** 6)
output_price  = 0.60 / (10 ** 6)
#   1. Cost of ONE request in USD
one_request_USD = input_tokens * input_price + output_tokens * output_price
print(f"{one_request_USD:,.2f}")

#   2. Cost of 20,000 requests per day in USD

requests = 20_000
print(f"{(requests * one_request_USD):,.2f}")


#   3. Monthly cost in rupees (1 USD = Rs 85, 30 days)

rate_USD_INR = 85 
days_in_month = 30

print(f"{(rate_USD_INR * days_in_month * one_request_USD):,.2f}")
