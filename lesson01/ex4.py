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
print(f"{(sum(scores)/len(scores)):.2f}")
print(max(scores), min(scores))
print(sorted(scores, reverse= True)[:3])