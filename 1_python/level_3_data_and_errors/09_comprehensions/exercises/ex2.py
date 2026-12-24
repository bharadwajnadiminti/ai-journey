# Topic 09 - Exercise 2: Loops into comprehensions
#
# What to do:
#   1. Rewrite each of the four loops below as a comprehension.
#   2. Check with == that your result is the same as the result of the loop.
#   3. One of the four should stay a loop. Say which one, and why.
#
# Hints:
#   - What's appended goes to the front, the loop comes next, the filter goes to the end.
#   - Look for a loop that does more than build a collection.
#
# You're done when:
#   - Three comparisons print True, and you've given a reason for the fourth.

names = ["Asha", "ravi", "Meera", "", "sam"]

loop_1 = []
for name in names:
    if name:
        loop_1.append(name.title())

loop_2 = {}
for name in names:
    if name:
        loop_2[name.lower()] = len(name)

loop_3 = []
for name in names:
    if name:
        print("sending welcome message to", name)
        loop_3.append("sent")
    else:
        print("skipped an empty name")

loop_4 = []
for name in names:
    loop_4.append(name if name else "unknown")

# Write your code below
