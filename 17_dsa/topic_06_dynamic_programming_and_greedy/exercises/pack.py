# Topic 6 - Exercise 4: The most useful context for a budget
#
# 1. Given: sections with a score and a number of tokens, and a budget. Look for the selection with the highest total score.
# 2. greedy_score (best first), greedy_density (score per token first), dp (knapsack in steps of 50 tokens), exact (backtracking with a bound).
# 3. 200 random cases with 20 sections each: how far away from the best is each method, on average and in the worst case?
# 4. Measure the time with 20, 200 and 2,000 sections. Which methods drop out?
# 5. In reality, two sections often say the same. Add a deduction for similarity (each section has a topic, the second one of a topic only counts half). Which method can be adapted most easily?
# 6. report.md: a recommendation for a RAG system in five sentences.
#
# Write your code in place of the three dots, and keep the names.

# A section is (score, tokens). Each function returns the positions of the chosen sections.

def greedy_score(sections: list[tuple[float, int]], budget: int) -> list[int]:
    """Always the best score that still fits."""
    ...


def greedy_density(sections: list[tuple[float, int]], budget: int) -> list[int]:
    """Always the best score per token that still fits."""
    ...


def dp(sections: list[tuple[float, int]], budget: int) -> list[int]:
    """Knapsack in steps of 50 tokens."""
    ...


def exact(sections: list[tuple[float, int]], budget: int) -> list[int]:
    """The certainly best selection, by backtracking with a bound."""
    ...
