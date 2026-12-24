# Topic 18 - Exercise 2: Countdown, twice
#
# What to do:
#   1. Write a class Countdown(start) that delivers 3, 2, 1 in a for loop. First as an iterator with __iter__ and __next__.
#   2. Loop over the same object twice and note what happens the second time.
#   3. Write a second version Countdown2, over which you can loop as often as you like.
#   4. Explain the difference in a comment in two sentences.
#
# Hints:
#   - The end is signalled with raise StopIteration.
#   - The second version has yield in __iter__, and no __next__.
#
# You're done when:
#   - list(c) gives [3, 2, 1] and then [] for the first version, and [3, 2, 1] both times for the second.

# Write your code below
