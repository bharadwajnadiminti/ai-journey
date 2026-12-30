# Topic 3 - Exercise 1: Draw pointers, then write
#
# 1. nodes.py: class Node, from_list(values), to_list(node) with protection against cycles (an error after 10,000 nodes).
# 2. Solve Reverse Linked List, Merge Two Sorted Lists, Reorder List, Remove Nth Node From End.
# 3. Before each one, draw the pointers for three nodes, before and after each step. A photo or text drawing as a comment is enough.
# 4. Tests for each: empty list, one node, two nodes, odd and even length.
# 5. Write Reverse Linked List twice: with a loop and with recursion. From which length does the recursive one fail?
#
# Write your code in place of the three dots, and keep the names.

class Node:
    """One element of a linked list. It has a value and points to the next node, or to None at the end."""

    def __init__(self, value, next=None):
        self.value, self.next = value, next


def from_list(values: list) -> Node | None:
    """Builds a linked list and returns its first node. An empty list gives None."""
    ...


def to_list(node: Node | None) -> list:
    """All the values, beginning with this node. ValueError after 10,000 nodes, because then it's probably a cycle."""
    ...
