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

# ---- Solution ----

threshold = 0.75

# Step 1: average = total / count.
average = sum(scores) / len(scores)

# Step 2: highest and lowest.
highest = max(scores)
lowest = min(scores)

# Step 3: top 3. sorted() returns a NEW list, so the original stays untouched.
# (scores.sort() would change the original, which the exercise doesn't allow.)
top_3 = sorted(scores, reverse=True)[:3]

# Step 4: count scores above the threshold.
# This is a list comprehension (Lesson 4): "build a list of the scores above
# 0.75, then take its length". With a loop it would be:
#     above_threshold = 0
#     for s in scores:
#         if s > threshold:
#             above_threshold += 1
above_threshold = len([s for s in scores if s > threshold])

# Step 5: print everything with labels.
print(f"Average  : {average:.2f}")
print(f"Highest  : {highest}")
print(f"Lowest   : {lowest}")
print(f"Top 3    : {top_3}")
print(f"Above {threshold}: {above_threshold}")
print(f"Original : {scores}")
