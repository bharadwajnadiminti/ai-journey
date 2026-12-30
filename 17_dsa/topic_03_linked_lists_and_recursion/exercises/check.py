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


def linked(values):
    """A linked list from your own Node class."""
    head = None
    for value in reversed(values):
        head = sys.modules["nodes"].Node(value, head)
    return head


def values_of(node):
    found = []
    while node:
        found.append(node.value)
        node = node.next
        if len(found) > 200_000:
            raise Wrong("The list never ends. Does the last node still point to another one?")
    return found


def lists(c, function, *pairs):
    """Like cases, but lists of values become linked lists, and the result becomes a list of values."""
    def on_lists(*arguments):
        return values_of(function(*[linked(a) if isinstance(a, list) else a for a in arguments]))
    on_lists.__name__ = function.__name__
    cases(c, on_lists, *pairs)
    return on_lists


@exercise(1, "Draw pointers, then write", 120)
def _(c):
    m = c.load("nodes.py", "from_list", "to_list")
    c.that("from_list and to_list", lambda: m.to_list(m.from_list([1, 2, 3])) == [1, 2, 3] and m.from_list([]) is None and m.to_list(None) == [])
    c.that("from_list builds real nodes", lambda: (lambda n: (n.value, n.next.value, n.next.next))(m.from_list(["a", "b"])) == ("a", "b", None))

    def circle():
        head = m.Node(1)
        head.next = m.Node(2, head)
        return m.to_list(head)
    c.raises("to_list notices a cycle: ValueError", ValueError, circle)
    digits = lambda r: sorted(r.randint(0, 9) for _ in range(r.randint(0, 9)))
    with c.part():
        m = c.load("reverse_list.py", "reverse_list", "reverse_recursive")
        for f in (m.reverse_list, m.reverse_recursive):
            lists(c, f, (([1, 2, 3, 4],), [4, 3, 2, 1]), (([],), []), (([1],), [1]))
        c.that("reverse_list manages 100,000 nodes", lambda: values_of(m.reverse_list(linked(range(100_000))))[0] == 99_999)
        c.look("From which length does reverse_recursive fail? Write it down as a comment.")
    with c.part():
        f = c.load("merge_lists.py", "merge_lists").merge_lists
        f = lists(c, f, (([1, 2, 4], [1, 3, 4]), [1, 1, 2, 3, 4, 4]), (([], []), []), (([], [0]), [0]))
        agree(c, f, lambda a, b: sorted(a + b), lambda r: (digits(r), digits(r)))
    with c.part():
        f = c.load("reorder_list.py", "reorder_list").reorder_list
        lists(c, f, (([1, 2, 3, 4],), [1, 4, 2, 3]), (([1, 2, 3, 4, 5],), [1, 5, 2, 4, 3]), (([1],), [1]), (([1, 2],), [1, 2]), (([],), []))
    with c.part():
        f = c.load("remove_nth.py", "remove_nth").remove_nth
        lists(c, f, (([1, 2, 3, 4, 5], 2), [1, 2, 3, 5]), (([1], 1), []), (([1, 2], 2), [2]), (([1, 2], 1), [1]))
    c.look("Run your own tests too: python -m pytest test_ex1.py")


@exercise(2, "A cache with a limit and an expiry time", 120)
def _(c):
    with c.part():
        m = c.load("lru_cache.py", "LRUCache", "ShortLRUCache")

        def story(cache):
            cache = cache(2)
            cache.put("a", 1), cache.put("b", 2)
            seen = [cache.get("a")]
            cache.put("c", 3)
            seen += [cache.get("b"), cache.get("a"), cache.get("c")]
            cache.put("a", 9), cache.put("d", 4)
            return seen + [cache.get("a"), cache.get("c"), cache.get("d")]
        for kind in (m.LRUCache, m.ShortLRUCache):
            c.that(f"{kind.__name__} throws out the right entry", lambda k=kind: equal(story(k), [1, None, 1, 3, 9, None, 4]))

        def same():
            rng, one, two = random.Random(6), m.LRUCache(50), m.ShortLRUCache(50)
            for n in range(100_000):
                key = rng.randint(0, 90)
                if rng.random() < 0.5:
                    one.put(key, n), two.put(key, n)
                elif one.get(key) != two.get(key):
                    return False
            return True
        c.that("both agree in 100,000 random operations", same)
        own = [n for n in c.tree("lru_cache.py").body if isinstance(n, ast.ClassDef) and n.name == "LRUCache"][0]
        c.that("LRUCache is your own linked list", not {n.id for n in ast.walk(own) if isinstance(n, ast.Name)} & {"OrderedDict", "deque"})

        def big():
            cache = m.LRUCache(50_000)
            return seconds(lambda: [cache.put(n % 60_000, n) or cache.get(n * 7 % 60_000) for n in range(120_000)])
        c.that("a large cache is just as quick", lambda: big() < 2, "Is there a loop through the entries in get or put?")
    with c.part():
        TTLCache = c.load("ttl_cache.py", "TTLCache").TTLCache
        cache = TTLCache(2, 10)

        def story():
            cache.put("a", 1, 0), cache.put("b", 2, 5)
            seen = [cache.get("a", 9.9), cache.get("a", 10), cache.get("b", 11), cache.get("x", 11)]
            cache.put("c", 3, 12), cache.put("d", 4, 12)
            return seen + [cache.get("b", 12), cache.get("c", 13), cache.get("d", 13)]
        c.that("entries expire, and the oldest one has to go", lambda: equal(story(), [1, None, 2, None, None, 3, 4]))
        c.that("hits, misses, evictions and expired are counted", lambda: equal((cache.hits, cache.misses, cache.evictions, cache.expired), (4, 3, 1, 1)))
    c.look("Do you print the hit rate for the four capacities?")


@exercise(3, "Recursion over nested data", 120)
def _(c):
    m = c.load("ex3.py", "flatten", "unflatten", "redact", "diff", "flatten_loop")

    def structure(r, depth=0):
        kind = r.random()
        if depth > 3 or (depth and kind < 0.4):
            return r.choice((1, 2.5, "x", "", None, True))
        parts = [structure(r, depth + 1) for _ in range(r.randint(1, 4))]
        return parts if kind < 0.7 else dict(zip("abcd", parts))

    def flat(data, path=""):
        items = data.items() if isinstance(data, dict) else enumerate(data) if isinstance(data, list) else None
        return {path: data} if items is None else {k: v for key, x in items for k, v in flat(x, f"{path}.{key}" if path else str(key)).items()}
    one = lambda r: (structure(r),)
    cases(c, m.flatten, (({"a": {"b": [1, 2]}},), {"a.b.0": 1, "a.b.1": 2}), (([{"x": None}, 5],), {"0.x": None, "1": 5}))
    agree(c, m.flatten, flat, one, 200)
    agree(c, m.flatten_loop, flat, one, 200)
    c.that("unflatten(flatten(x)) == x for 200 random structures", lambda: all(
        m.unflatten(m.flatten(x)) == x for x in map(structure, [random.Random(8)] * 200)))
    secret = {"user": "a", "password": "x", "calls": [{"token": {"id": 1}, "n": 2}]}
    before = copy.deepcopy(secret)
    cases(c, m.redact, ((secret, {"password", "token"}), {"user": "a", "password": "***", "calls": [{"token": "***", "n": 2}]}))
    c.that("redact doesn't change the original", lambda: secret == before)
    c.that("diff: changed, added and missing", lambda: equal(
        sorted(map(tuple, m.diff({"a": 1, "b": [1, 2], "c": 3}, {"a": 1, "b": [1, 5], "d": 4}))), [("b.1", 2, 5), ("c", 3, None), ("d", None, 4)]))
    c.that("diff of two equal structures is empty", lambda: m.diff(secret, before) == [])

    def nested(depth):
        data = 1
        for _ in range(depth):
            data = {"k": data}
        return data
    c.that("90 levels are fine", lambda: m.flatten(nested(90)) == {".".join("k" * 90): 1})
    for name, call_it in (("flatten", lambda: m.flatten(nested(150))), ("redact", lambda: m.redact(nested(150), {"x"})), ("diff", lambda: m.diff(nested(150), nested(150)))):
        c.raises(f"{name} refuses 150 levels: ValueError", ValueError, call_it)
    c.that("flatten_loop manages 50,000 levels", lambda: list(m.flatten_loop(nested(50_000)).values()) == [1])
    c.look("Is your decision about lists and the keys \"0\", \"1\" written down?")


@exercise(4, "Make recursion quick", 120)
def _(c):
    m = c.load("ex4.py", "fib", "stairs", "grid_ways", "remember", "power", "merge_sort")
    c.that("fib", lambda: equal([m.fib(n) for n in range(11)], [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55]))
    c.that("stairs", lambda: equal([m.stairs(n) for n in range(1, 8)], [1, 2, 4, 7, 13, 24, 44]))
    c.that("grid_ways", lambda: equal([m.grid_ways(*g) for g in ((1, 1), (1, 5), (3, 3), (4, 6))], [1, 1, 6, 56]))
    calls = []

    def add(a, b=1):
        calls.append((a, b))
        return a + b
    c.that("remember calculates each pair of arguments once", lambda: (lambda f: equal(([f(1, 2), f(1, 2), f(2, 1), f(1, 2)], calls), ([3] * 4, [(1, 2), (2, 1)])))(m.remember(add)))

    def recursive():
        asked = []

        @m.remember
        def ways(n):
            asked.append(n)
            return n if n < 2 else ways(n - 1) + ways(n - 2)
        return equal((ways(22), len(asked)), (17711, 23))
    c.that("with remember, the recursive function only calculates 23 values", recursive)
    cases(c, m.power, ((2, 10), 1024), ((2, -2), 0.25), ((7, 0), 1), ((3, 13), 1594323))
    c.that("power(1.000000001, 1_000_000_000) is quick and right", lambda: math.isclose(m.power(1.000000001, 10**9), math.e, rel_tol=1e-5))
    source = [n for n in c.tree("ex4.py").body if isinstance(n, ast.FunctionDef) and n.name in ("power", "merge_sort")]
    names = {getattr(n, "id", getattr(n, "attr", "")) for f in source for n in ast.walk(f)}
    c.that("power and merge_sort don't use ** or ready-made functions", lambda: not names & {"pow", "sorted", "sort"} and not any(isinstance(n, ast.Pow) for f in source for n in ast.walk(f)))
    agree(c, m.merge_sort, sorted, lambda r: ([r.randint(-20, 20) for _ in range(r.randint(0, 20))],), 200)
    data = [5, 3, 4]
    c.that("merge_sort returns a new list", lambda: m.merge_sort(data) == [3, 4, 5] and data == [5, 3, 4])
    fast(c, m.merge_sort, [n * 7919 % 10_007 for n in range(50_000)])
    c.look("Do you print the number of calls, and is the call tree in notes.md?")


@exercise("bonus", "The remaining lists", 120)
def _(c):
    c.load("nodes.py", "from_list", "to_list")
    with c.part():
        f = c.load("linked_list_cycle.py", "has_cycle").has_cycle

        def ring(size, back):
            nodes = [sys.modules["nodes"].Node(n) for n in range(size)]
            for a, b in zip(nodes, nodes[1:]):
                a.next = b
            if back is not None:
                nodes[-1].next = nodes[back]
            return nodes[0]
        c.that("has_cycle", lambda: [f(None)] + [f(ring(*r)) for r in ((1, None), (1, 0), (5, None), (5, 2), (5, 4), (6, 0))] == [False, False, True, False, True, True, True])
    with c.part():
        m = c.load("copy_random.py", "copy_random")

        def copied():
            nodes = [m.RandomNode(n) for n in "abcde"]
            for n, node in enumerate(nodes):
                node.next = nodes[n + 1] if n < 4 else None
                node.random = [nodes[4], None, nodes[2], nodes[0], nodes[1]][n]
            node, new = m.copy_random(nodes[0]), []
            while node:
                new.append(node)
                node = node.next
            if any(n is old or n.random is old for n in new for old in nodes):
                raise Wrong("Something still points into the original list.")
            places = [new.index(n.random) if n.random else None for n in new]
            return equal(([n.value for n in new], places), (list("abcde"), [4, None, 2, 0, 1]))
        c.that("copy_random: the same shape, but all nodes are new", copied)
        c.that("copy_random(None)", lambda: m.copy_random(None) is None)
    with c.part():
        f = c.load("add_two_numbers.py", "add_two_numbers").add_two_numbers
        lists(c, f, (([2, 4, 3], [5, 6, 4]), [7, 0, 8]), (([9, 9, 9], [1]), [0, 0, 0, 1]), (([0], [0]), [0]))
    with c.part():
        f = c.load("find_duplicate.py", "find_duplicate").find_duplicate
        cases(c, f, (([1, 3, 4, 2, 2],), 2), (([3, 1, 3, 4, 2],), 3), (([2, 2, 2, 2],), 2), (([1, 1],), 1))
        big = list(range(1, 100_001)) + [77]
        c.that("find_duplicate is quick, and doesn't change the list", lambda: seconds(f, big) < 1 and big == list(range(1, 100_001)) + [77])
    with c.part():
        m = c.load("merge_k.py", "merge_k_heap", "merge_k_pairs")
        for f in (m.merge_k_heap, m.merge_k_pairs):
            c.that(f"{f.__name__}, also with empty lists", lambda g=f: equal([values_of(g([linked(x) for x in xs])) for xs in ([[1, 4, 5], [1, 3], [2, 6]], [], [[]], [[], [1]])], [[1, 1, 2, 3, 4, 5, 6], [], [], [1]]))
            many = [linked(range(n, 100_000, 100)) for n in range(100)]
            c.that(f"{f.__name__} with 100 lists of 1,000 elements", lambda g=f, x=many: values_of(g(x)) == list(range(100_000)))
    with c.part():
        f = c.load("reverse_k_group.py", "reverse_k_group").reverse_k_group
        lists(c, f, (([1, 2, 3, 4, 5], 2), [2, 1, 4, 3, 5]), (([1, 2, 3, 4, 5], 3), [3, 2, 1, 4, 5]), (([1, 2], 2), [2, 1]), (([1, 2, 3], 1), [1, 2, 3]), (([], 2), []))


if __name__ == "__main__":
    main()
