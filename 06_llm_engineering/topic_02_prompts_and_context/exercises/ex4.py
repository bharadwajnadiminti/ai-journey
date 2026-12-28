# Topic 2 - Exercise 4: The tool loop, by hand
#
# Tools: search_orders(status, since), get_order(order_number), request_return(order_number, reason)
#
# 1. The loop with at most 6 rounds, all calls of a round at the same time, and results in one message.
# 2. The customer id comes from the login. A test shows that no question can reach the orders of others.
# 3. request_return only creates a draft. The function confirm(draft_id) is called by the user, never by
#    the model.
# 4. Errors as results with a hint. An exception in a tool doesn't end the conversation.
# 5. After every run: a trace with round, tool, arguments, duration, result (at most 200 characters).
# Tests with a scripted model: two parallel calls, unknown tool, invalid arguments, endless loop, cut-off
# answer with a half-finished call.

# Write your code below
