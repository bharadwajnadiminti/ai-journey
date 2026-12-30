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


def tree_of(values):
    """A tree from its levels, made from your own Node class."""
    if not values:
        return None
    Node = sys.modules["tree"].Node
    root, rest = Node(values[0]), iter(values[1:])
    waiting = collections.deque([root])
    while waiting:
        node = waiting.popleft()
        for side in ("left", "right"):
            value = next(rest, None)
            if value is not None:
                setattr(node, side, Node(value))
                waiting.append(getattr(node, side))
    return root


def levels_of(root):
    """The way back, without the None at the end."""
    values, waiting = [], collections.deque([root])
    while waiting and len(values) < 100_000:
        node = waiting.popleft()
        values.append(node and node.value)
        waiting.extend((node.left, node.right) if node else ())
    while values and values[-1] is None:
        values.pop()
    return values


def trees(c, function, *pairs):
    """Like cases, but lists become trees, and a tree in the result becomes a list."""
    def on_trees(*arguments):
        result = function(*[tree_of(a) if isinstance(a, list) else a for a in arguments])
        return levels_of(result) if isinstance(result, sys.modules["tree"].Node) else result
    on_trees.__name__ = function.__name__
    cases(c, on_trees, *pairs)
    return on_trees


def chain(length):
    """A tree in which each node only has a right child."""
    Node, root = sys.modules["tree"].Node, None
    for n in reversed(range(length)):
        root = Node(n, None, root)
    return root


BIG = [3, 9, 20, None, None, 15, 7]


@exercise(1, "One template, seven tasks", 120)
def _(c):
    m = c.load("tree.py", "build", "show")
    c.that("build", lambda: equal([levels_of(m.build(v)) for v in (BIG, [], [1], [1, None, 2, 3])], [BIG, [], [1], [1, None, 2, 3]]))
    c.that("show returns a text with all the values", lambda: isinstance(m.show(tree_of(BIG)), str) and all(str(v) in m.show(tree_of(BIG)) for v in (3, 9, 20, 15, 7)))
    m = c.load("depth_tasks.py", "max_depth", "invert", "is_same", "is_subtree", "is_balanced", "diameter", "count_good")
    trees(c, m.max_depth, ((BIG,), 3), (([],), 0), (([1, None, 2, None, 3],), 3))
    trees(c, m.invert, ((BIG,), [3, 20, 9, 7, 15]), (([],), None))
    trees(c, m.is_same, (([1, 2, 3], [1, 2, 3]), True), (([1, 2], [1, None, 2]), False), (([], []), True), (([1], []), False))
    trees(c, m.is_subtree, (([3, 4, 5, 1, 2], [4, 1, 2]), True), (([3, 4, 5, 1, 2, None, None, None, None, 0], [4, 1, 2]), False), (([1, 1], [1]), True))
    trees(c, m.is_balanced, ((BIG,), True), (([1, 2, 2, 3, 3, None, None, 4, 4],), False), (([],), True), (([1, 2, 3, 4, None, None, 5, 6, None, None, 7],), False))
    trees(c, m.diameter, (([1, 2, 3, 4, 5],), 3), (([1],), 0), (([1, 2, None, 3, 4, 5, None, None, 6, 7, None, None, 8],), 6))
    trees(c, m.count_good, (([3, 1, 4, 3, None, 1, 5],), 4), (([3, 3, None, 4, 2],), 3), (([-1],), 1))
    c.look("Is there a comment for each one: what comes from below, what goes down, what happens at the node?")


@exercise(2, "Levels and search trees", 120)
def _(c):
    c.load("tree.py", "build", "show")

    def search_tree(r):
        values, order = [], r.sample(range(40), r.randint(1, 15))
        root = tree_of(order[:1])
        for value in order[1:]:
            node = root
            while True:
                side = "left" if value < node.value else "right"
                if getattr(node, side) is None:
                    setattr(node, side, type(node)(value))
                    break
                node = getattr(node, side)
        return root, sorted(order)
    with c.part():
        f = c.load("level_order.py", "level_order").level_order
        trees(c, f, ((BIG,), [[3], [9, 20], [15, 7]]), (([],), []), (([1, None, 2],), [[1], [2]]))
        c.that("level_order manages a tree with 50,000 levels", lambda: len(f(chain(50_000))) == 50_000)
    with c.part():
        f = c.load("right_side_view.py", "right_side_view").right_side_view
        trees(c, f, (([1, 2, 3, None, 5, None, 4],), [1, 3, 4]), (([1, 2, 3, 4],), [1, 3, 4]), (([],), []))
    with c.part():
        f = c.load("validate_bst.py", "is_valid_bst").is_valid_bst
        trees(c, f, (([2, 1, 3],), True), (([5, 1, 7, None, None, 4, 8],), False), (([1, 1],), False), (([],), True), (([5, 4, 7, None, None, 6, 8],), True))
        rng = random.Random(1)
        c.that("is_valid_bst for 200 random search trees, before and after one value was changed", lambda: all(map(lambda _: changed(f, *search_tree(rng), rng), range(200))))
    with c.part():
        f = c.load("kth_smallest.py", "kth_smallest").kth_smallest
        rng = random.Random(2)
        c.that("kth_smallest for 200 random search trees", lambda: all((lambda root, order: [f(root, k + 1) for k in range(len(order))] == order)(*search_tree(rng)) for _ in range(200)))
    with c.part():
        f = c.load("lowest_common_ancestor.py", "lowest_common_ancestor").lowest_common_ancestor
        tree = [6, 2, 8, 0, 4, 7, 9, None, None, 3, 5]
        trees(c, f, ((tree, 2, 8), 6), ((tree, 2, 4), 2), ((tree, 5, 3), 4), ((tree, 9, 9), 9))
    c.look("Are both depths and the connection to databases in bst_report.md?")


def changed(is_valid, root, order, rng):
    """A valid tree is valid, and with one wrong value it isn't any more."""
    if not is_valid(root):
        raise Wrong(f"The search tree {short(levels_of(root))} is valid.")
    nodes = [root]
    for node in nodes:
        nodes += [child for child in (node.left, node.right) if child]
    node = rng.choice(nodes[1:] or nodes)
    if len(nodes) > 1:
        node.value = order[-1] + 1 if node.value < order[-1] else order[0] - 1
        if is_valid(root):
            raise Wrong(f"The tree {short(levels_of(root))} isn't a search tree.")
    return True


@exercise(3, "Autocomplete for a chat", 120)
def _(c):
    with c.part():
        Trie = c.load("trie.py", "Trie").Trie

        def story():
            trie = Trie()
            for word in ("token", "to", "tool", "ten"):
                trie.insert(word)
            seen = [trie.search("to"), trie.search("too"), trie.starts_with("too"), trie.starts_with("x"), len(trie)]
            seen += [trie.delete("token"), trie.search("token"), trie.search("tool"), len(trie), trie.delete("too"), trie.delete("to"), trie.search("tool"), len(trie)]
            return seen
        c.that("insert, search, starts_with and delete", lambda: equal(story(), [True, False, True, False, 9, True, False, True, 6, False, True, True, 6]),
               "The words token, to, tool, ten need 9 nodes. Without token, there are 6, because k, e and n aren't needed any more.")
    with c.part():
        m = c.load("suggest.py", "SearchBelow", "RememberTop")
        rng = random.Random(3)
        words = ["how", "what", "when", "leave", "salary", "days", "form", "is", "are", "my", "the", "team"]
        asked = collections.Counter()
        one, two = m.SearchBelow(), m.RememberTop()
        for _ in range(3000):
            question, times = " ".join(rng.choices(words, k=rng.randint(2, 4))), rng.randint(1, 4)
            asked[question] += times
            quietly(one.add, question, times), quietly(two.add, question, times)
        best = lambda prefix, k: sorted((q for q in asked if q.startswith(prefix)), key=lambda q: (-asked[q], q))[:k]
        prefixes = ["", "zzz", "how"] + [q[:rng.randint(1, 9)] for q in rng.sample(sorted(asked), 200)]
        for thing in (one, two):
            c.that(f"{type(thing).__name__} gives the right 5 for 200 prefixes", lambda t=thing: all(equal(list(t.suggest(p)), best(p, 5)) and equal(list(t.suggest(p, 2)), best(p, 2)) for p in prefixes))
        c.that("RememberTop is much quicker for an empty prefix", lambda: seconds(lambda: [two.suggest("") for _ in range(50)]) * 5 < seconds(lambda: [one.suggest("") for _ in range(50)]))
    with c.part():
        f = c.load("tokenizer.py", "tokenize").tokenize
        parts = {"un", "unhap", "happily", "pi", "ly", "a", "ab", "abcd"}
        cases(c, f, (("unhappily", parts), ["unhap", "pi", "ly"]), (("abcabcd", parts), ["ab", "c", "abcd"]), (("", parts), []), (("xyz", parts), ["x", "y", "z"]))
        simple = lambda text, words: [] if not text else (lambda p: [p] + simple(text[len(p):], words))(next(text[:n] for n in range(len(text), 0, -1) if text[:n] in words or n == 1))
        agree(c, f, simple, lambda r: ("".join(r.choices("abc", k=r.randint(0, 25))), {"".join(r.choices("abc", k=r.randint(1, 5))) for _ in range(12)}))
        c.that("tokenize is quick with 200,000 characters", lambda: seconds(f, "unhappily" * 22_000, parts) < 2, "Does it copy or search the rest of the text for each part?")
    c.look("Did you measure time and memory of both versions, and answer the question about asking again?")


@exercise(4, "A queue for LLM jobs", 120)
def _(c):
    with c.part():
        m = c.load("heap_tasks.py", "kth_largest", "last_stone_weight")
        agree(c, m.kth_largest, lambda n, k: sorted(n)[-k], lambda r: (lambda n: (n, r.randint(1, len(n))))([r.randint(-9, 9) for _ in range(r.randint(1, 12))]))
        cases(c, m.last_stone_weight, (([2, 7, 4, 1, 8, 1],), 1), (([3, 3],), 0), (([5],), 5))
    with c.part():
        RunningMedian = c.load("median.py", "RunningMedian").RunningMedian

        def same():
            rng, mine, numbers = random.Random(5), RunningMedian(), []
            for _ in range(2000):
                numbers.append(rng.randint(-50, 50))
                mine.add(numbers[-1])
                if mine.median() != statistics.median(numbers):
                    raise Wrong(f"After {len(numbers)} numbers, you get {mine.median()}, and right is {statistics.median(numbers)}.")
            return True
        c.that("the median is right after each of 2,000 numbers", same)
        c.raises("no number yet: ValueError", ValueError, lambda: RunningMedian().median())
        c.that("200,000 numbers are quick", lambda: seconds(lambda: (lambda m: [m.add(n * 7919 % 100_003) or m.median() for n in range(200_000)])(RunningMedian())) < 3)
    with c.part():
        JobQueue = c.load("job_queue.py", "JobQueue").JobQueue

        def order(queue, jobs, now=0, cancel=()):
            for job, priority, when in jobs:
                queue.add(job, priority, when)
            answers = [queue.cancel(job) for job in cancel]
            out = []
            while (job := queue.next(now)) is not None:
                out.append(job)
            return out, answers
        c.that("the most important first, with a tie in the order of arrival", lambda: equal(order(JobQueue(), [("a", 2, 0), ("z", 1, 1), ("b", 1, 2), ("c", 2, 3)], 5)[0], ["z", "b", "a", "c"]))
        c.that("an empty queue gives None", lambda: JobQueue().next(0) is None)
        c.that("cancelled jobs don't come any more", lambda: equal(order(JobQueue(), [("a", 1, 0), ("b", 2, 0), ("c", 3, 0)], 5, ("b", "x")), (["a", "c"], [True, False])))
        jobs = [("old", 3, 0), ("new", 1, 121), ("later", 1, 119)]
        c.that("with ageing, a job that has waited long enough overtakes", lambda: equal(order(JobQueue(), sorted(jobs, key=lambda j: j[2]), 130)[0], ["later", "old", "new"]),
               "Priority 3 since second 0 is as good as priority 1 from second 120 on.")
        c.that("without ageing, it doesn't", lambda: equal(order(JobQueue(ageing=False), sorted(jobs, key=lambda j: j[2]), 130)[0], ["later", "new", "old"]))
        c.that("50,000 jobs are quick", lambda: seconds(order, JobQueue(), [(f"j{n}", n * 7919 % 5, n) for n in range(50_000)], 50_000) < 3)
    with c.part():
        c.that("simulate.py prints a table", c.run("simulate.py", limit=80).count("\n") >= 5)
        c.look("What does ageing change for the lowest priority, and what does it cost the others?")


@exercise("bonus", "Hard trees", 120)
def _(c):
    c.load("tree.py", "build", "show")
    random_tree = lambda r, depth=0: None if r.random() < 0.15 * depth else type(tree_of([0]))(r.randint(-9, 9), random_tree(r, depth + 1), random_tree(r, depth + 1))
    with c.part():
        f = c.load("max_path_sum.py", "max_path_sum").max_path_sum
        trees(c, f, (([-10, 9, 20, None, None, 15, 7],), 42), (([-3],), -3), (([2, -1],), 2), (([1, 2, 3],), 6), (([5, 4, 8, 11, None, 13, 4, 7, 2, None, None, None, 1],), 48))
    with c.part():
        m = c.load("serialize.py", "serialize", "deserialize")
        rng = random.Random(4)
        c.that("500 random trees, there and back", lambda: all(equal(levels_of(m.deserialize(m.serialize(t))), levels_of(t)) for t in (random_tree(rng, 1) for _ in range(500))))
        c.that("the empty tree, and the result is a text", lambda: m.deserialize(m.serialize(None)) is None and isinstance(m.serialize(None), str))
    with c.part():
        f = c.load("build_tree.py", "build_tree").build_tree
        as_levels = lambda *a: levels_of(f(*a))
        c.that("build_tree([3, 9, 20, 15, 7], [9, 3, 15, 20, 7])", lambda: equal(as_levels([3, 9, 20, 15, 7], [9, 3, 15, 20, 7]), BIG))
        c.that("only left children, only right children, one node, none", lambda: equal([as_levels(*a) for a in (([1, 2], [2, 1]), ([1, 2], [1, 2]), ([1], [1]), ([], []))], [[1, 2], [1, None, 2], [1], []]))
        balanced = lambda low, high: [] if low >= high else (lambda mid: [mid] + balanced(low, mid) + balanced(mid + 1, high))((low + high) // 2)
        c.that("build_tree is quick with 20,000 nodes", lambda: seconds(f, balanced(0, 20_000), list(range(20_000))) < 1, "Do you search for the root in the inorder list each time?")
    with c.part():
        f = c.load("word_search_ii.py", "find_words").find_words
        board = [list(row) for row in ("oaan", "etae", "ihkr", "iflv")]
        c.that("find_words in a small grid", lambda: equal(sorted(f(board, ["oath", "pea", "eat", "rain", "oat", "oatho"])), ["eat", "oat", "oath"]))
        c.that("each word only once, and no field twice", lambda: equal(sorted(f([["a", "a"]], ["a", "aa", "aaa"])), ["a", "aa"]))
        c.that("many words with the same beginning are quick", lambda: seconds(f, [["a"] * 6 for _ in range(6)], ["a" * 7 + chr(98 + n % 20) + str(n) for n in range(3000)]) < 5, "Does each word get its own search?")
        c.that("the board stays as it was", lambda: board == [list(row) for row in ("oaan", "etae", "ihkr", "iflv")])
    with c.part():
        Twitter = c.load("design_twitter.py", "Twitter").Twitter

        def story():
            t = Twitter()
            t.post(1, 5)
            seen = [t.feed(1), t.feed(9)]
            t.follow(1, 2), t.post(2, 6)
            seen.append(t.feed(1))
            t.unfollow(1, 2)
            seen.append(t.feed(1))
            for n in range(20):
                t.post(3 + n % 2, 100 + n)
            t.follow(1, 3), t.follow(1, 4), t.follow(1, 1), t.unfollow(1, 77)
            return [list(x) for x in seen + [t.feed(1)]]
        c.that("post, feed, follow and unfollow", lambda: equal(story(), [[5], [], [6, 5], [5], list(range(119, 109, -1))]))


if __name__ == "__main__":
    main()
