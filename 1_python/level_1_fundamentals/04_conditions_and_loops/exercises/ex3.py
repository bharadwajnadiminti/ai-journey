# Topic 04 - Exercise 3: An agent loop with a limit
#
# What to do:
#   1. Go through the planned replies one after the other with a while loop, as if they came from a model.
#   2. "tool: ..." is counted and printed. "final: ..." ends the loop with break.
#   3. Stop after at most max_steps rounds and print "limit reached" in that case.
#   4. Run the loop for both lists.
#
# Hints:
#   - while has an else that only runs if there was no break.
#   - The step counter goes up in every round, before you decide anything.
#
# You're done when:
#   - The first list prints the final answer, the second prints "limit reached" after 4 steps.

max_steps = 4
replies_ok = ["tool: search", "tool: calculator", "final: 42"]
replies_stuck = ["tool: search"] * 20

# Write your code below
