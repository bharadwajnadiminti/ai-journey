# Topic 5 - Exercise 4: Cheapest route through data centres
#
# 1. Solve Network Delay Time and Cheapest Flights Within K Stops.
# 2. routes.py: LINKS with 12 data centres and the latencies between them. route(links, start, goal) returns the time AND the way.
# 3. route(..., avoid={...}): the same if some data centres have failed.
# 4. Most reliable way: each connection has a probability of working. The largest product instead of the smallest sum.
# 5. Cheapest network that connects all 12: Kruskal with your own union-find.
# 6. Test Dijkstra against Bellman-Ford on 300 random graphs.
# 7. Build a small example with a negative weight in which Dijkstra returns something wrong.
#
# Write your code in place of the three dots, and keep the names.

def shortest(graph: dict[str, dict[str, float]], start: str) -> dict[str, float]:
    """The shortest distance to each node that can be reached. {"a": {"b": 3}} is a connection from a to b with the length 3."""
    ...


def bellman_ford(graph: dict[str, dict[str, float]], start: str) -> dict[str, float]:
    """The same, but slower, and also right with negative lengths (without negative cycles)."""
    ...


def network_delay(times: list[tuple[int, int, int]], n: int, start: int) -> int:
    """(a, b, time) is a connection from a to b. The nodes are 1 to n. When has a signal reached all of them? -1 if never."""
    ...
