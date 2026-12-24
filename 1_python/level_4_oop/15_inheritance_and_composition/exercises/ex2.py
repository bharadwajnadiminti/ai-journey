# Topic 15 - Exercise 2: A required method
#
# What to do:
#   1. Write an abstract class BaseRetriever with the abstract method search(query, k).
#   2. It also has a normal method context(query, k), which joins the texts found with line breaks. It's the same for all.
#   3. Write KeywordRetriever (counts common words) and FixedRetriever (always returns the same texts, for tests).
#   4. Write a class without search and show the error when you create an object of it.
#
# Hints:
#   - from abc import ABC, abstractmethod
#   - context calls self.search, without knowing which class is behind it.
#
# You're done when:
#   - Both retrievers use the same context method, and the incomplete class can't be created.

texts = [
    "Employees get 24 days of paid leave.",
    "Use the VPN when working remotely.",
    "Unpaid leave has to be approved.",
]

# Write your code below
