# Topic 5 - Exercise 3: A pipeline that knows its order
#
# 1. Solve Course Schedule and Course Schedule II.
# 2. class Pipeline: step(name, needs, seconds, work). Errors: unknown name, cycle. With a cycle, name the steps involved in order.
# 3. plan(): the steps in groups that may run at the same time.
# 4. run(): really runs with asyncio (without work, sleep is the stand-in), each step starts as soon as its last prerequisite is finished, at most 3 at the same time.
# 5. If a step fails, the ones that depend on it are skipped, the others continue. At the end, a report.
# 6. critical_path(): the longest chain of durations. With an unlimited number of workers, it can't get faster than that.
# 7. Example with 14 steps. Compare: one after the other, 3 at the same time, critical path.
#
# Write your code in place of the three dots, and keep the names.

from collections.abc import Awaitable, Callable


class Pipeline:
    """Steps that depend on each other."""

    def step(self, name: str, needs: tuple[str, ...] = (), seconds: float = 0.0, work: Callable[[], Awaitable] | None = None) -> None:
        """Adds a step. It calls `await work()`. Without work, it sleeps for this many seconds."""
        ...

    def plan(self) -> list[list[str]]:
        """The steps in groups that may run at the same time.

        ValueError if a prerequisite doesn't exist (with its name), and for a cycle (with the names in order).
        """
        ...

    async def run(self, workers: int = 3) -> dict[str, str]:
        """Runs everything, at most `workers` steps at the same time. For each step "done", "failed" or "skipped"."""
        ...

    def critical_path(self) -> tuple[float, list[str]]:
        """The longest chain: its duration, and its steps in order."""
        ...
