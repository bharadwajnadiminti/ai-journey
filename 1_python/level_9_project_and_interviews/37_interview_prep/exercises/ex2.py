# Topic 37 - Exercise 2: Merge time ranges
#
# What to do:
#   1. Merge the ranges that overlap. Ranges that only touch each other, such as [1, 3] and [3, 5], are merged too.
#   2. The input isn't sorted, and it must not be changed.
#   3. Write at least 3 more cases of your own.
#
# Hints:
#   - After sorting by the start, you only have to compare with the last range in the result.
#
# You're done when:
#   - All the asserts pass, and you can say why it's O(n log n).

def merge_ranges(ranges):
    ...


# assert merge_ranges([[1, 3], [2, 6], [8, 10]]) == [[1, 6], [8, 10]]
# assert merge_ranges([[5, 6], [1, 9]]) == [[1, 9]]
# assert merge_ranges([]) == []

# Write your code below
