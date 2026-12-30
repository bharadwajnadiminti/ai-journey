# Topic 4 - Exercise 1: One template, seven tasks
#
# 1. tree.py: class Node, build(values) from a list in levels with None, show(node) as text.
# 2. Solve in depth_tasks.py, one below the other: Maximum Depth, Invert, Same Tree, Subtree of Another Tree, Balanced, Diameter, Count Good Nodes.
# 3. For each one, a comment: what comes from below, what goes down, what do I do with it at the node?
# 4. Tests with an empty tree, one node, a chain of 5, and the example of the task.
# 5. For Balanced: first the simple version that recalculates the depth, then the one with a single pass. Count the visits for a perfect tree with 1,023 nodes. (With a chain, the simple version stops at the root already.)
#
# Write your code in place of the three dots, and keep the names.

class Node:
    """A node of a binary tree. Where there's no child, there's None."""

    def __init__(self, value, left=None, right=None):
        self.value, self.left, self.right = value, left, right


def build(values: list) -> Node | None:
    """Builds a tree from its levels, None is a missing node: [3, 9, 20, None, None, 15, 7].

    Below a missing node, nothing is listed any more (as on LeetCode). An empty list gives None.
    """
    ...


def show(node: Node | None) -> str:
    """The tree as text, one line per node. You decide what it looks like."""
    ...
