# Topic 13 - Exercise 3: A running average
#
# What to do:
#   1. Write a class ScoreTracker with a method add(score).
#   2. It has the properties average, best and count.
#   3. add raises a ValueError for scores that aren't between 0 and 1.
#   4. average and best return None as long as there are no scores.
#   5. __repr__ returns something like ScoreTracker(count=3, average=0.80).
#   6. Try to set tracker.average = 5 and catch the error. Explain in a comment why that's good.
#
# Hints:
#   - A @property without a setter can't be set from outside.
#   - Which exception is it? Run it once without try and read the last line.
#
# You're done when:
#   - The scores 0.9, 0.7 and 0.8 give an average of 0.80 and a best value of 0.9.

# Write your code below
