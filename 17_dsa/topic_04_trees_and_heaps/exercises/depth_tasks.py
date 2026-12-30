# Topic 4 - Exercise 1: One template, seven tasks
#
# Write your code in place of the three dots, and keep the names.

from tree import Node


def max_depth(root: Node | None) -> int:
    """The number of levels. An empty tree has 0, a single node has 1."""
    ...


def invert(root: Node | None) -> Node | None:
    """Swaps left and right at each node. Returns the root."""
    ...


def is_same(first: Node | None, second: Node | None) -> bool:
    """Do both trees have the same shape and the same values?"""
    ...


def is_subtree(root: Node | None, part: Node | None) -> bool:
    """Is there a node in root whose complete subtree is the same as part?"""
    ...


def is_balanced(root: Node | None) -> bool:
    """At each node, do the depths of left and right differ by 1 at the most? In a single pass."""
    ...


def diameter(root: Node | None) -> int:
    """The number of connections on the longest way between any two nodes."""
    ...


def count_good(root: Node | None) -> int:
    """How many nodes have no larger value above them on the way from the root? The root counts too."""
    ...
