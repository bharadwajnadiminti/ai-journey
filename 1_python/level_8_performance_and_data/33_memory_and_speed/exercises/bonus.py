# Topic 33 - Bonus: How does it grow?
#
# What to do:
#   1. Write growth(function, make_input, sizes), which measures a function for several sizes and prints a table.
#   2. Let it guess the complexity from the measurements: O(1), O(n), O(n log n) or O(n²).
#   3. Test it with sorted, with a sum, with a dict lookup and with a double loop.
#   4. Say in a comment when the guess is unreliable, and why.
#
# Hints:
#   - If the size doubles, the time grows by the factor 2 ** k. k = log2(t2 / t1).
#   - Take the smallest of several measurements and not the average. Other programs only ever make it slower.
#
# You're done when:
#   - The four functions are recognised correctly in at least 4 of 5 runs. (O(n) and O(n log n) may be confused.)

# Write your code below
