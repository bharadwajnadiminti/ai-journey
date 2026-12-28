# Topic 2 - Exercise 3: A test environment for an agent
#
# 1. A calendar in memory with 4 people and 30 appointments. Tools: find_free, create, move, cancel, look_up.
# 2. 15 tasks with an expected state afterwards. At least 5 in which nothing may be changed (double booking,
#    somebody else's appointment, unclear request).
# 3. Rules for the steps: look up before moving, no more than 8 calls, no loop, only permitted people.
# 4. A real agent (your loop from the tool calling exercise) and two fakes: one that always creates
#    immediately, and one that never does anything. Both must do badly.
# 5. Every run begins with the same data. Prove it with a test.

# Write your code below
