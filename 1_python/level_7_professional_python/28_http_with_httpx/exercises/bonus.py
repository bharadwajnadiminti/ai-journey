# Topic 28 - Bonus: A circuit breaker
#
# What to do:
#   1. If a service is down, there's no point in waiting for the timeout with every request. Write a class CircuitBreaker(max_failures, pause) with call(function).
#   2. After max_failures errors in a row, it's "open": calls are refused immediately with a CircuitOpen error, without calling the function.
#   3. When the pause is over, one single attempt is allowed. If it works, everything is normal again. If not, the pause starts anew.
#   4. A success resets the counter.
#   5. Pass in the clock, so that your tests don't have to wait.
#   6. Draw the three states as a Mermaid diagram in a comment.
#
# Hints:
#   - The states are usually called closed (normal), open (refuses) and half open (one attempt).
#
# You're done when:
#   - Your tests go through all the transitions between the states, without a real pause.

# Write your code below
