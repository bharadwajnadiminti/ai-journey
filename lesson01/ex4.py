# Lesson 1 - Ex 4: Eval scores
#
# scores = [0.72, 0.88, 0.65, 0.91, 0.79]
#
# Print:
#   1. The average score (2 decimals)
#   2. The highest and the lowest score
#   3. The top 3 scores in descending order
#   4. How many scores are above 0.75
# Do NOT modify the original list.
#
# Hints:
#   - max(), min(), sum(), len()
#   - sorted(..., reverse=True) returns a NEW list; .sort() changes the original.
#   - Slicing: my_list[:3]
#   - For the count: no loops yet. Sort the scores and find where they cross 0.75,
#     or leave this part and come back after Lesson 2.

scores = [0.72, 0.88, 0.65, 0.91, 0.79]

# Write your code below

threshold = 0.75

# FIX: every output now has a label
print(f"Average : {sum(scores) / len(scores):.2f}")
print(f"Highest : {max(scores)}")
print(f"Lowest  : {min(scores)}")
# FIX: reverse=True with no spaces around = (PEP 8 for keyword arguments)
print(f"Top 3   : {sorted(scores, reverse=True)[:3]}")
# FIX: part 4 was missing. This is a list comprehension (coming in L4):
# "make a list of the scores above 0.75, then count it"
above_threshold = len([s for s in scores if s > threshold])
print(f"Above {threshold}: {above_threshold}")
