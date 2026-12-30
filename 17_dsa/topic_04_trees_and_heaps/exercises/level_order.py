# Topic 4 - Exercise 2: Levels and search trees
#
# 1. Solve Level Order Traversal, Right Side View, Validate Binary Search Tree, Kth Smallest Element, Lowest Common Ancestor of a BST.
# 2. For Validate BST, find a tree in which the simple check "left child < node < right child" says yes, although it's wrong. As a test.
# 3. Insert 10,000 numbers into a search tree: once shuffled, once sorted. Compare the depths (insert with a loop, not with recursion).
# 4. bst_report.md: both depths, what they mean for the search, and what databases do against it.
#
# Write your code in place of the three dots, and keep the names.

from tree import Node


def level_order(root: Node | None) -> list[list]:
    """The values of each level, from left to right: [[3], [9, 20], [15, 7]]."""
    ...
