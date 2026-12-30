# Topic 5 - Exercise 4: Cheapest route through data centres
#
# Write your code in place of the three dots, and keep the names.

LINKS = {
    ("mumbai", "singapore"): 62,        # milliseconds, in both directions
    ("mumbai", "frankfurt"): 110,
    ("singapore", "tokyo"): 70,
}


def route(links: dict[tuple[str, str], float], start: str, goal: str, avoid: set[str] = frozenset()) -> tuple[float, list[str]] | None:
    """The shortest time and the way, for example (132, ["mumbai", "singapore", "tokyo"]). None if there's no way."""
    ...


def most_reliable(links: dict[tuple[str, str], float], start: str, goal: str) -> tuple[float, list[str]] | None:
    """Here, the numbers are probabilities that a connection works. The best total probability, and the way."""
    ...


def cheapest_network(links: dict[tuple[str, str], float]) -> list[tuple[str, str]]:
    """The connections that together cost the least and still connect everything (Kruskal)."""
    ...
