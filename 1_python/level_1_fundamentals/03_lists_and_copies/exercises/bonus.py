# Topic 03 - Bonus: The shared settings bug
#
# What to do:
#   1. Three experiments get their settings from the same default. The code below has a bug: all three end up with the same temperature.
#   2. Explain the reason in a comment.
#   3. Repair it so that each experiment has its own settings, including its own list of stop words.
#   4. Show that changing the stop words of one experiment doesn't touch the others.
#
# Hints:
#   - .copy() isn't enough here. Look at what's inside the dict.
#
# You're done when:
#   - The three temperatures are 0.0, 0.5 and 1.0, and only one experiment has the extra stop word.

default = {"temperature": 0.7, "stop": ["END"]}

experiment_1 = default
experiment_2 = default
experiment_3 = default

experiment_1["temperature"] = 0.0
experiment_2["temperature"] = 0.5
experiment_3["temperature"] = 1.0

print(experiment_1, experiment_2, experiment_3)

# Write your code below
