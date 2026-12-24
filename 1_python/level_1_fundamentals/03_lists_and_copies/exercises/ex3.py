# Topic 03 - Exercise 3: Predict, then run
#
# What to do:
#   1. For each of the four blocks, first write in a comment what you expect.
#   2. Then remove the # in front of the print and compare.
#   3. For every wrong guess, write one sentence about what really happened.
#
# Hints:
#   - Ask yourself each time: how many lists are there, and which names point to them?
#
# You're done when:
#   - You can explain all four results without looking at the notes.

# Block 1
a = [3, 1, 2]
b = a
b.append(4)
# print(a)

# Block 2
c = [3, 1, 2]
d = c.sort()
# print(c, d)

# Block 3
e = [[1], [2]]
f = e.copy()
f[0].append(99)
f.append([3])
# print(e)

# Block 4
g = [[]] * 3
g[0].append("x")
# print(g)

# Write your code below
