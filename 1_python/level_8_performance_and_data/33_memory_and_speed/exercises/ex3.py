# Topic 33 - Exercise 3: Name the complexity
#
# What to do:
#   1. Write the time complexity of each function in a comment, with a reason.
#   2. Check your answers: measure with 1,000, 2,000 and 4,000 elements. If the size doubles, does the time double, quadruple, or stay the same?
#   3. Write a faster version of c and d.
#
# Hints:
#   - Look for hidden loops.
#   - For very fast functions, repeat the call 1,000 times.
#
# You're done when:
#   - Your measurements fit your answers, and the new versions of c and d are O(n).

def a(items):
    return items[0] == items[-1]


def b(items):
    return max(items) - min(items)


def c(items):
    return [x for x in items if items.count(x) == 1]


def d(items, target):
    for i in items:
        for j in items:
            if i + j == target:
                return True
    return False

# Write your code below
