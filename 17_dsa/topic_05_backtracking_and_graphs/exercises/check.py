"""Checks your exercises for this topic.

    python check.py 1         checks exercise 1
    python check.py bonus     checks the bonus
    python check.py           checks everything that you've started

It tells you what's right and what isn't yet, but not how to do it.
This file contains the right results, so read it only when you're finished.
"""
import ast
import asyncio
import collections
import contextlib
import copy
import datetime
import importlib.util
import inspect
import io
import itertools
import json
import math
import os
import random
import re
import statistics
import subprocess
import sys
import textwrap
import threading
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
GIVEN = {"cases", "replies", "unreliable_model", "messages"}     # these are in the files from the beginning
PATIENCE = 20         # seconds for a single check
EXERCISES = {}


class Stop(Exception):
    """The rest of this exercise can't be checked."""


class NotStarted(Stop):
    """There's no answer yet."""


class Wrong(Exception):
    """A result isn't right, with a sentence that says which one."""


def exercise(name, title, limit=60):
    def register(function):
        EXERCISES[str(name)] = (title, limit, function)
        return function
    return register


def numbers(text):
    """All the numbers in a text. "Rs 51,255.00" gives [51255.0]."""
    return [float(n.replace(",", "")) for n in re.findall(r"-?\d[\d,]*(?:\.\d+)?", text)]


def shows(text, value, tolerance=0.0001):
    """Is this number somewhere in the text?"""
    return any(abs(n - value) <= tolerance for n in numbers(text))


def short(value, most=70):
    text = repr(value)
    return text if len(text) <= most else text[:most - 3] + "..."


def equal(got, want):
    """Are both the same? If not, the learner sees both."""
    if got != want:
        raise Wrong(f"You get {short(got)}, and right is {short(want)}.")
    return True


def quietly(function, *arguments, **named):
    """Calls a function without showing what it prints. Returns (result, printed text)."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        result = function(*arguments, **named)
    return result, out.getvalue()


def where(error, file):
    """The line in your file in which the error happened."""
    lines = [f.lineno for f in traceback.extract_tb(error.__traceback__) if Path(f.filename).name == file]
    return f" in line {lines[-1]}" if lines else ""


class Checker:
    def __init__(self):
        self.right = self.total = 0
        self.later = []                 # parts without an answer yet
        self.now, self.until = "", math.inf
        threading.Thread(target=self.watch, daemon=True).start()

    def watch(self):
        """Stops everything if a single check never ends, and says which one it was."""
        while time.monotonic() < self.until:
            time.sleep(0.2)
        text = f"It was still running after {PATIENCE} seconds. Does a loop never end, or does it try far too many ways?"
        sys.__stdout__.write(f"  not yet   {self.now}\n{' ' * 12}{text}\n")
        sys.__stdout__.flush()
        os._exit(1)

    @contextlib.contextmanager
    def part(self):
        """One of several files of an exercise. If it isn't ready, the others are checked all the same."""
        try:
            yield
        except NotStarted as stop:
            self.later.append(str(stop))
        except Stop as stop:
            self.that(str(stop), False)

    def that(self, what, condition, hint=""):
        """One check. An error in your code counts as "not yet" and doesn't stop the others."""
        self.total += 1
        self.now, self.until = what, time.monotonic() + PATIENCE
        problem = ""
        try:
            ok = bool(quietly(condition)[0]) if callable(condition) else bool(condition)
        except Wrong as error:
            ok, problem = False, str(error)
        except Exception as error:
            ok, problem = False, f"Your code stops with {type(error).__name__}: {error}"
        self.until = math.inf
        self.right += ok
        print(("  right     " if ok else "  not yet   ") + what, flush=True)
        for line in (problem, hint):
            if line and not ok:
                print(" " * 12 + line, flush=True)
        return ok

    def raises(self, what, error, function, *arguments, hint=""):
        """Your code should refuse this with a certain kind of error."""
        def refuses():
            try:
                function(*arguments)
            except error:
                return True
            return False
        return self.that(what, refuses, hint)

    def look(self, text):
        print("  yourself  " + text, flush=True)

    def path(self, file):
        path = HERE / file
        if not path.exists():
            raise NotStarted(f"There's no file {file} in this folder.")
        return path

    def tree(self, file):
        """The code of a file, to see what it uses."""
        try:
            return ast.parse(self.path(file).read_text(encoding="utf-8"))
        except SyntaxError as error:
            raise Stop(f"Python can't read {file}: line {error.lineno}: {error.msg}") from None

    def calls(self, file):
        """The names of all functions that are called in a file."""
        found = [n.func for n in ast.walk(self.tree(file)) if isinstance(n, ast.Call)]
        return {getattr(f, "id", getattr(f, "attr", "")) for f in found}

    def run(self, file, typed="", limit=50):
        """Runs a file like `python file`, and returns what it prints."""
        self.tree(file)
        self.until = math.inf           # a whole program has its own limit
        environment = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}
        try:
            done = subprocess.run([sys.executable, str(HERE / file)], input=typed, capture_output=True, cwd=HERE,
                                  text=True, encoding="utf-8", errors="replace", env=environment, timeout=limit)
        except subprocess.TimeoutExpired:
            raise Stop(f"{file} was still running after {limit} seconds. Is there a loop that never ends?") from None
        if done.returncode:
            lines = [line for line in done.stderr.strip().splitlines() if line.strip()]
            place = [m[1] for line in lines if (m := re.search(rf'{re.escape(file)}", line (\d+)', line))]
            raise Stop(f"{file} stops{' in line ' + place[-1] if place else ''} with {lines[-1] if lines else 'an error'}")
        if not done.stdout.strip():
            raise NotStarted(f"{file} doesn't print anything yet.")
        return done.stdout

    def load(self, file, *names):
        """Loads a file as a module. `names` must exist in it."""
        tree = self.tree(file)
        if not [n for n in tree.body if not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant))]:
            raise NotStarted(f"{file} is still empty.")
        sys.path.insert(0, str(HERE))
        name = Path(file).stem
        spec = importlib.util.spec_from_file_location(name, HERE / file)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        try:
            self.printed = quietly(spec.loader.exec_module, module)[1]
        except Exception as error:
            raise Stop(f"{file} stops{where(error, file)} with {type(error).__name__}: {error}") from None
        missing = [n for n in names if not hasattr(module, n)]
        if missing and len(missing) >= len(names) - len(GIVEN & set(names)):
            raise NotStarted(f"{file} has nothing called {missing[0]} yet.")
        if missing:
            raise Stop(f"{file} has nothing called {', '.join(missing)} yet. The names must be exactly like in the task.")
        empty = [n for n in names if is_empty(getattr(module, n))]
        if empty and len(empty) == len(names):
            raise NotStarted(f"{', '.join(empty)} in {file} is still empty.")
        return module


def is_empty(thing):
    """Is it a function with only a docstring and `...`, or a class with only such functions?"""
    if inspect.isclass(thing):
        methods = [m for m in vars(thing).values() if inspect.isfunction(m)]
        return bool(methods) and all(map(is_empty, methods))
    if not inspect.isfunction(thing):
        return False
    try:
        body = ast.parse(textwrap.dedent(inspect.getsource(thing))).body[0].body
    except (OSError, SyntaxError, IndexError, AttributeError):
        return False
    return all(isinstance(n, ast.Pass) or (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant)) for n in body)


def check_one(name):
    title, _, function = EXERCISES[name]
    label = f"Exercise {name}" if name.isdigit() else name.replace("bonus", "Bonus ").strip()
    checker = Checker()
    os.chdir(HERE)
    heading = f"\n{label}: {title}"
    try:
        print(heading, flush=True)
        function(checker)
    except NotStarted as stop:
        checker.later.append(str(stop))
    except Stop as stop:
        checker.that(str(stop), False)
    except Exception as error:
        checker.that(f"The check stops with {type(error).__name__}: {error}", False)
    if checker.later and not checker.total:
        print(f"  not started yet. {checker.later[0]}", flush=True)
        return 2
    for text in checker.later:
        print(f"  to do     {text}", flush=True)
    if checker.total:
        print(f"  {checker.right} of {checker.total} checks are right." + ("" if checker.right < checker.total or checker.later else " Well done."), flush=True)
    return 2 if checker.later else int(checker.right < checker.total)


def main():
    wanted = sys.argv[1:]
    if wanted[:1] == ["--inside"]:
        sys.exit(check_one(wanted[1]))
    results = []
    for name in wanted or EXERCISES:
        key = name.lower().removesuffix(".py").removeprefix("ex")
        if key not in EXERCISES:
            print(f"There's no exercise {name!r} here. You can choose: {', '.join(EXERCISES)}")
            sys.exit(1)
        limit = EXERCISES[key][1]
        try:
            command = [sys.executable, str(Path(__file__).resolve()), "--inside", key]
            results.append(subprocess.run(command, stdin=subprocess.DEVNULL, timeout=limit).returncode)
        except subprocess.TimeoutExpired:
            print(f"  not yet   This took longer than {limit} seconds. Is there a loop that never ends?")
            results.append(1)
    sys.exit(max(results, default=0))


def seconds(function, *arguments):
    start = time.perf_counter()
    quietly(function, *arguments)
    return time.perf_counter() - start


def fast(c, function, *arguments, limit=1.0):
    c.that(f"{function.__name__} is also quick with a lot of data", lambda: seconds(function, *arguments) < limit,
           "It's right, but it takes too long. Does each element look at all the others?")


def call(function, arguments):
    """The call as text, for example two_sum([2, 7], 9)."""
    return f"{function.__name__}({', '.join(short(a, 60) for a in arguments)})"


def cases(c, function, *pairs):
    """Each pair: arguments and the right result."""
    for arguments, want in pairs:
        c.that(call(function, arguments), lambda a=arguments, w=want: equal(function(*copy.deepcopy(a)), w))


def agree(c, function, simple, make, times=300, same=lambda a, b: a == b):
    """Compares a function with a slow version that's certainly right. `make` builds random arguments."""
    rng = random.Random(7)

    def compare():
        for _ in range(times):
            arguments = make(rng)
            got, want = function(*copy.deepcopy(arguments)), simple(*arguments)
            if not same(got, want):
                raise Wrong(f"{call(function, arguments)}: you get {short(got)}, and right is {short(want)}.")
        return True
    c.that(f"{function.__name__} is right for {times} random inputs", compare)


def tidy(groups):
    """Sorted, because the order inside and outside doesn't matter."""
    return sorted(sorted(group) for group in groups)


@exercise(1, "Backtracking with a counter", 120)
def _(c):
    different = lambda r: (r.sample(range(1, 12), r.randint(0, 6)),)
    selections = lambda n: [list(s) for k in range(len(n) + 1) for s in itertools.combinations(n, k)]
    once = lambda groups: sorted({tuple(sorted(g)) for g in groups})
    same_groups = lambda a, b: tidy(a) == tidy(b)
    with c.part():
        m = c.load("subsets.py", "subsets", "subsets_ii")
        c.that("subsets([1, 2])", lambda: equal(tidy(m.subsets([1, 2])), [[], [1], [1, 2], [2]]))
        agree(c, m.subsets, selections, different, 200, same_groups)
        c.that("subsets_ii([1, 2, 2])", lambda: equal(tidy(m.subsets_ii([2, 1, 2])), [[], [1], [1, 2], [1, 2, 2], [2], [2, 2]]))
        agree(c, m.subsets_ii, lambda n: once(selections(n)), lambda r: (r.choices(range(4), k=r.randint(0, 7)),), 200, same_groups)
    with c.part():
        m = c.load("permutations.py", "permutations")
        c.that("permutations of up to 6 numbers", lambda: all(equal(sorted(map(list, m.permutations(n))), sorted(map(list, itertools.permutations(n)))) for n in ([], [1], [3, 1, 2], [1, 2, 3, 4, 5, 6])))
    with c.part():
        m = c.load("combination_sum.py", "combination_sum", "combination_sum_ii")

        def simple(numbers, target):
            if target == 0:
                return [[]]
            return [[numbers[0]] + rest for rest in simple(numbers, target - numbers[0])] + simple(numbers[1:], target) if numbers and target > 0 else []
        c.that("combination_sum([2, 3, 6, 7], 7)", lambda: equal(tidy(m.combination_sum([2, 3, 6, 7], 7)), [[2, 2, 3], [7]]))
        agree(c, m.combination_sum, simple, lambda r: (r.sample(range(2, 12), r.randint(1, 5)), r.randint(1, 20)), 200, same_groups)
        c.that("combination_sum_ii([10, 1, 2, 7, 6, 1, 5], 8)", lambda: equal(tidy(m.combination_sum_ii([10, 1, 2, 7, 6, 1, 5], 8)), [[1, 1, 6], [1, 2, 5], [1, 7], [2, 6]]))
        agree(c, m.combination_sum_ii, lambda n, t: once(s for s in selections(n) if sum(s) == t), lambda r: (r.choices(range(1, 7), k=r.randint(1, 8)), r.randint(1, 15)), 200, same_groups)
        c.that("30 equal numbers are no problem", lambda: seconds(m.combination_sum_ii, [1] * 30, 15) < 2, "Do you skip the same number on the same level?")
    with c.part():
        f = c.load("palindrome_partitioning.py", "partition").partition
        cuts = lambda s: [[]] if not s else [[s[:n]] + rest for n in range(1, len(s) + 1) if s[:n] == s[:n][::-1] for rest in cuts(s[n:])]
        agree(c, f, cuts, lambda r: ("".join(r.choices("ab", k=r.randint(1, 8))),), 200, lambda a, b: sorted(a) == sorted(b))
    c.look("Are the three places (choose, continue, take back) marked, and is the table in counts.md?")


@exercise(2, "Islands and other grids", 120)
def _(c):
    m = c.load("grid.py", "neighbours")
    c.that("neighbours in the middle, in a corner and in a single field", lambda: equal(
        [sorted(m.neighbours(*a)) for a in ((1, 1, 3, 3), (0, 0, 2, 2), (0, 0, 1, 1))], [[(0, 1), (1, 0), (1, 2), (2, 1)], [(0, 1), (1, 0)], []]))

    def areas(grid, land):
        """The sets of connected fields with this value."""
        left, found = {(r, k) for r, row in enumerate(grid) for k, x in enumerate(row) if x == land}, []
        while left:
            area, todo = set(), [left.pop()]
            while todo:
                r, k = todo.pop()
                area.add((r, k))
                near = {(r + 1, k), (r - 1, k), (r, k + 1), (r, k - 1)} & left
                left -= near
                todo += near
            found.append(area)
        return found

    def grids(values):
        return lambda r: (lambda rows, cols: ([r.choices(values, k=cols) for _ in range(rows)],))(r.randint(1, 6), r.randint(1, 6))

    def keeps(function, grid):
        before = copy.deepcopy(grid)
        function(grid)
        return equal(grid, before)
    small = [[1, 1, 0, 0], [1, 0, 0, 1], [0, 0, 1, 1]]
    with c.part():
        m = c.load("number_of_islands.py", "islands_dfs", "islands_bfs", "islands_union", "max_area")
        for f in (m.islands_dfs, m.islands_bfs, m.islands_union):
            agree(c, f, lambda g: len(areas(g, 1)), grids([0, 1]))
            c.that(f"{f.__name__} doesn't change the grid, and manages 300 x 300 fields of land", lambda g=f: keeps(g, small) and g([[1] * 300 for _ in range(300)]) == 1)
        agree(c, m.max_area, lambda g: max(map(len, areas(g, 1)), default=0), grids([0, 1]))
    with c.part():
        m = c.load("rotting_oranges.py", "minutes_until_rotten", "walls_and_gates")

        def distances(grid, starts, open_field):
            seen, now, step = {s: 0 for s in starts}, list(starts), 0
            while now:
                step, last, now = step + 1, now, []
                for r, k in last:
                    for y, x in ((r + 1, k), (r - 1, k), (r, k + 1), (r, k - 1)):
                        if 0 <= y < len(grid) and 0 <= x < len(grid[0]) and (y, x) not in seen and open_field(grid[y][x]):
                            seen[y, x] = step
                            now.append((y, x))
            return seen

        def minutes(grid):
            fields = [(r, k) for r in range(len(grid)) for k in range(len(grid[0]))]
            seen = distances(grid, [(r, k) for r, k in fields if grid[r][k] == 2], lambda x: x == 1)
            return -1 if any(grid[r][k] == 1 and (r, k) not in seen for r, k in fields) else max(seen.values(), default=0)

        def rooms(grid):
            seen = distances(grid, [(r, k) for r, row in enumerate(grid) for k, x in enumerate(row) if x == 0], lambda x: x is None)
            return [[-1 if x == -1 else seen.get((r, k)) for k, x in enumerate(row)] for r, row in enumerate(grid)]
        cases(c, m.minutes_until_rotten, (([[2, 1, 1], [1, 1, 0], [0, 1, 1]],), 4), (([[2, 1, 1], [0, 1, 1], [1, 0, 1]],), -1), (([[0, 2]],), 0), (([[0]],), 0))
        agree(c, m.minutes_until_rotten, minutes, grids([0, 1, 1, 1, 2]))
        agree(c, m.walls_and_gates, rooms, grids([None, None, None, -1, 0]))
        c.that("both leave the input as it is", lambda: keeps(m.minutes_until_rotten, [[2, 1, 1], [1, 1, 0]]) and keeps(m.walls_and_gates, [[None, -1], [None, 0]]))
    with c.part():
        f = c.load("pacific_atlantic.py", "pacific_atlantic").pacific_atlantic

        def both(heights):
            rows, cols, found = len(heights), len(heights[0]), []
            for start in itertools.product(range(rows), range(cols)):
                seen, todo = {start}, [start]
                for r, k in todo:
                    new = [(y, x) for y, x in ((r + 1, k), (r - 1, k), (r, k + 1), (r, k - 1)) if 0 <= y < rows and 0 <= x < cols and heights[y][x] <= heights[r][k] and (y, x) not in seen]
                    seen.update(new)
                    todo += new
                if any(r == 0 or k == 0 for r, k in seen) and any(r == rows - 1 or k == cols - 1 for r, k in seen):
                    found.append(start)
            return found
        agree(c, f, both, grids(range(5)), 300, lambda a, b: sorted(map(tuple, a)) == b)
        c.that("pacific_atlantic is quick with 150 x 150 fields", lambda: seconds(f, [[(r * k) % 7 for k in range(150)] for r in range(150)]) < 2, "Do you start from each field, or from the edge?")
    with c.part():
        f = c.load("surrounded_regions.py", "capture").capture

        def captured(board):
            new = [list(row) for row in board]
            for area in areas(board, "O"):
                if all(0 < r < len(board) - 1 and 0 < k < len(board[0]) - 1 for r, k in area):
                    for r, k in area:
                        new[r][k] = "X"
            return new
        agree(c, f, captured, grids(["O", "X", "X"]))
        c.that("capture doesn't change the board", lambda: keeps(f, [["X"] * 3, ["X", "O", "X"], ["X"] * 3]))
    c.look("What happens with a recursive version and 1,000 x 1,000 fields of land? Write it down in test_ex2.py.")


@exercise(3, "A pipeline that knows its order", 120)
def _(c):
    def good(order, courses, needs):
        return sorted(order) == list(range(courses)) and all(order.index(b) < order.index(a) for a, b in needs)
    with c.part():
        m = c.load("course_schedule.py", "can_finish", "find_order")
        circle = [(1, 0), (2, 1), (0, 2)]
        cases(c, m.can_finish, ((2, [(1, 0)]), True), ((2, [(1, 0), (0, 1)]), False), ((3, []), True), ((4, circle), False), ((1, [(0, 0)]), False))
        c.that("find_order", lambda: all(good(m.find_order(*a), *a) for a in ((4, [(1, 0), (2, 0), (3, 1), (3, 2)]), (3, []), (1, []))) and list(m.find_order(4, circle)) == [])
    with c.part():
        Pipeline = c.load("pipeline.py", "Pipeline").Pipeline

        def build(*steps):
            line = Pipeline()
            for name, needs, *more in steps:
                line.step(name, needs, *more)
            return line
        steps = (("report", ("evaluate", "costs"), 0.05), ("load", (), 0.05), ("chunk", ("load",), 0.05), ("embed", ("chunk",), 0.1), ("costs", ("load",), 0.25), ("evaluate", ("embed",), 0.05))
        c.that("plan puts the steps into groups", lambda: equal([sorted(g) for g in build(*steps).plan()], [["load"], ["chunk", "costs"], ["embed"], ["evaluate"], ["report"]]))

        def message(*steps):
            try:
                build(*steps).plan()
            except ValueError as error:
                return str(error)
            raise Wrong("plan accepts it.")
        c.that("an unknown prerequisite is named", lambda: "lod" in message(("load", ()), ("chunk", ("lod",))))
        c.that("a cycle is named, but not the steps outside it", lambda: (lambda text: all(n in text for n in ("alpha", "beta", "gamma")) and "outside" not in text and "after" not in text)(
            message(("alpha", ("gamma",)), ("beta", ("alpha",)), ("gamma", ("beta", "outside")), ("outside", ()), ("after", ("gamma",)))))
        c.that("critical_path", lambda: (lambda path: math.isclose(path[0], 0.35) and equal(list(path[1]), ["load", "costs", "report"]))(build(*steps).critical_path()))

        def timed(workers, *steps):
            start = time.perf_counter()
            report = asyncio.run(build(*steps).run(workers))
            return report, time.perf_counter() - start

        def order():
            log = []

            def work(name):
                async def run():
                    log.append(("start", name))
                    await asyncio.sleep(0.01)
                    log.append(("end", name))
                return run
            report, _ = timed(3, *[(name, needs, 0, work(name)) for name, needs, _ in steps])
            early = [n for n, needs, _ in steps for need in needs if log.index(("start", n)) < log.index(("end", need))]
            return equal(early, []) and equal(report, {n: "done" for n, *_ in steps})
        c.that("run waits for the prerequisites, and reports everything as done", order)
        c.that("run takes about as long as the critical path", lambda: 0.33 < timed(3, *steps)[1] < 0.46, "Does each step start as soon as its own prerequisites are finished? Group by group, it would take 0.5 seconds.")

        def at_most():
            running, most = 0, 0

            async def work():
                nonlocal running, most
                running += 1
                most = max(most, running)
                await asyncio.sleep(0.01)
                running -= 1
            timed(3, *[(f"s{n}", (), 0, work) for n in range(12)])
            return equal(most, 3)
        c.that("at most 3 at the same time", at_most)

        async def broken():
            raise RuntimeError("no connection")
        c.that("a failed step only stops the ones that depend on it", lambda: equal(
            timed(3, ("a", ()), ("b", ("a",), 0, broken), ("c", ("b",)), ("d", ("c",)), ("e", ("a",)))[0], {"a": "done", "b": "failed", "c": "skipped", "d": "skipped", "e": "done"}))
    c.look("Do you print the three times for your example with 14 steps?")


def random_graph(r):
    names = "abcdefgh"[:r.randint(2, 8)]
    graph = {a: {b: r.randint(1, 20) for b in names if a != b and r.random() < 0.35} for a in names}
    return graph, "a"


def distances(graph, start):
    """Slow, but certainly right."""
    best, changed = {start: 0}, True
    while changed:
        changed = False
        for a in list(best):
            for b, length in graph.get(a, {}).items():
                if best[a] + length < best.get(b, math.inf):
                    best[b], changed = best[a] + length, True
    return best


@exercise(4, "Cheapest route through data centres", 120)
def _(c):
    with c.part():
        m = c.load("dijkstra.py", "shortest", "bellman_ford", "network_delay")
        agree(c, m.shortest, distances, random_graph)
        agree(c, m.bellman_ford, distances, random_graph)
        c.that("bellman_ford is right with a negative length", lambda: equal(m.bellman_ford({"a": {"b": 2, "c": 5}, "c": {"b": -4}, "b": {}}, "a"), {"a": 0, "b": 1, "c": 5}))
        c.that("shortest is quick with 20,000 nodes", lambda: seconds(m.shortest, {str(n): {str((n * k + 1) % 20_000): k for k in range(2, 8)} for n in range(20_000)}, "0") < 2)
        cases(c, m.network_delay, (([(2, 1, 1), (2, 3, 1), (3, 4, 1)], 4, 2), 2), (([(1, 2, 1)], 2, 2), -1), (([], 1, 1), 0))
    with c.part():
        m = c.load("routes.py", "route", "most_reliable", "cheapest_network")
        links = {("a", "b"): 4, ("a", "c"): 1, ("c", "b"): 2, ("b", "d"): 5, ("c", "d"): 9, ("x", "y"): 1}
        answer = lambda r: r and (r[0], list(r[1]))
        c.that("route gives the time and the way", lambda: equal([answer(m.route(links, *a)) for a in (("a", "d"), ("d", "a"), ("a", "a"), ("a", "x"))], [(8, ["a", "c", "b", "d"]), (8, ["d", "b", "c", "a"]), (0, ["a"]), None]))
        c.that("route goes round the failed ones", lambda: equal(answer(m.route(links, "a", "d", avoid={"b"})), (10, ["a", "c", "d"])))
        sure = {("a", "b"): 0.5, ("a", "c"): 0.9, ("c", "b"): 0.9, ("b", "d"): 0.99}
        c.that("most_reliable takes the largest product", lambda: (lambda r: math.isclose(r[0], 0.9 * 0.9 * 0.99) and equal(list(r[1]), ["a", "c", "b", "d"]))(m.most_reliable(sure, "a", "d")))

        def cheapest():
            rng = random.Random(3)
            for _ in range(100):
                names = "abcdef"[:rng.randint(2, 6)]
                costs = {(a, b): rng.randint(1, 30) for a, b in itertools.combinations(names, 2)}
                chosen = list(map(tuple, m.cheapest_network(dict(costs))))
                near = lambda pairs: {n: {b if a == n else a: 1 for a, b in pairs if n in (a, b)} for n in names}
                whole = lambda pairs: len(distances(near(pairs), names[0])) == len(names)
                best = min(sum(costs[p] for p in pairs) for pairs in itertools.combinations(costs, len(names) - 1) if whole(pairs))
                if not whole(chosen) or sum(costs[p] for p in chosen) != best:
                    raise Wrong(f"For {short(costs, 200)}, you take {chosen}.")
            return True
        c.that("cheapest_network connects everything at the lowest price", cheapest)
        c.that("your own network has 12 data centres", lambda: len({n for link in m.LINKS for n in link}) == 12)
    with c.part():
        f = c.load("flights.py", "cheapest_flight").cheapest_flight
        flights = [(0, 1, 100), (1, 2, 100), (2, 0, 100), (1, 3, 600), (2, 3, 200)]
        cases(c, f, ((flights, 0, 3, 1), 700), ((flights, 0, 3, 2), 400), ((flights, 0, 3, 0), -1), (([(0, 1, 5), (1, 2, 5), (0, 2, 50)], 0, 2, 1), 10))

        def tries(flights, start, goal, stops):
            prices, now = [], {start: 0}
            for _ in range(stops + 1):
                now = {b: min(now[a] + p for a, x, p in flights if x == b and a in now) for _, b, _ in flights if any(x == b and a in now for a, x, _ in flights)}
                prices += [now[goal]] if goal in now else []
            return min(prices, default=-1)
        agree(c, f, tries, lambda r: ([(a, b, r.randint(1, 50)) for a in range(6) for b in range(6) if a != b and r.random() < 0.3], 0, 5, r.randint(0, 4)))
    c.look("Is there an example with a negative weight in which Dijkstra is wrong, and can you explain it on paper?")


@exercise("bonus", "Queens, words and an unknown alphabet", 180)
def _(c):
    with c.part():
        f = c.load("n_queens.py", "n_queens").n_queens
        fine = lambda q: all(len({x + s * r for r, x in enumerate(q)}) == len(q) for s in (0, 1, -1))
        for n, count in ((1, 1), (3, 0), (4, 2), (6, 4), (8, 92)):
            c.that(f"n_queens({n}): {count} solutions", lambda n=n, w=count: (lambda all_of: equal(len(all_of), w) and len(set(map(tuple, all_of))) == w and all(map(fine, all_of)))(f(n)))
    with c.part():
        f = c.load("word_search.py", "exists").exists
        board = [list("ABCE"), list("SFCS"), list("ADEE")]
        for word, want in (("ABCCED", True), ("SEE", True), ("ABCB", False), ("A", True), ("X", False)):
            c.that(f"exists(board, {word!r})", lambda w=word, right=want: equal(f(board, w), right))
        c.that("the board stays as it was", lambda: board == [list("ABCE"), list("SFCS"), list("ADEE")])
    with c.part():
        m = c.load("word_ladder.py", "ladder", "ladder_from_both")

        def simple(start, goal, words):
            now, seen, length = {start}, {start}, 1
            while now and goal not in now:
                now = {w for w in words if w not in seen and any(sum(x != y for x, y in zip(w, v)) == 1 for v in now)}
                seen, length = seen | now, length + 1
            return length if now else 0
        some = lambda r: (lambda words: (words[0], words[1], words[1:] if r.random() < 0.9 else words[2:]))(r.sample(["".join(w) for w in itertools.product("abc", repeat=3)], 14))
        for f in (m.ladder, m.ladder_from_both):
            cases(c, f, (("hit", "cog", ["hot", "dot", "dog", "lot", "log", "cog"]), 5), (("hit", "cog", ["hot", "dot", "dog", "lot", "log"]), 0))
            agree(c, f, simple, some, 300)
    with c.part():
        f = c.load("alien_dictionary.py", "alien_order").alien_order

        def possible(words, order):
            letters = {x for w in words for x in w}
            place = {x: n for n, x in enumerate(order)}
            return set(order) == letters and len(order) == len(letters) and all([place[x] for x in a] <= [place[x] for x in b] for a, b in zip(words, words[1:]))
        for words in (["wrt", "wrf", "er", "ett", "rftt"], ["z", "x"], ["ab", "abc"], ["a"]):
            c.that(f"alien_order({words})", lambda w=words: possible(w, f(w)))
        cases(c, f, ((["abc", "ab"],), ""), ((["z", "x", "z"],), ""))
    with c.part():
        MiniHNSW = c.load("hnsw_mini.py", "MiniHNSW").MiniHNSW
        rng = random.Random(1)
        vectors = [[rng.gauss(0, 1) for _ in range(8)] for _ in range(1000)]
        queries = [[rng.gauss(0, 1) for _ in range(8)] for _ in range(40)]
        nearest = [set(sorted(range(1000), key=lambda n: math.dist(q, vectors[n]))[:10]) for q in queries]
        index = MiniHNSW()
        quietly(lambda: [index.insert(v) for v in vectors])
        recall = lambda width: sum(len(set(index.search(q, 10, width)) & near) for q, near in zip(queries, nearest)) / 400
        c.that("recall@10 rises with the width", lambda: recall(10) < recall(40) <= recall(200))
        c.that("with a width of 200, at least 90% are found", lambda: recall(200) > 0.9)
    c.look("Do you have the table with recall and visited vectors for five widths?")


if __name__ == "__main__":
    main()
