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


@exercise(1, "Read off the cost, then measure it")
def _(c):
    if len(c.path("timing.md").read_text(encoding="utf-8").split("## My notes")[-1].split()) < 20:
        raise NotStarted("Write your predictions into timing.md, below \"My notes\".")
    c.that("ex1.py prints a table", c.run("ex1.py").count("\n") >= 6)
    c.look("Compare your factors with the expected result in tasks.md. Were your predictions right?")


@exercise(2, "The first nine with a method", 120)
def _(c):
    with c.part():
        f = c.load("contains_duplicate.py", "contains_duplicate").contains_duplicate
        cases(c, f, (([1, 2, 3, 1],), True), (([1, 2, 3],), False), (([],), False), (([0, 0],), True))
        fast(c, f, list(range(100_000)))
    with c.part():
        f = c.load("valid_anagram.py", "is_anagram").is_anagram
        cases(c, f, (("listen", "silent"), True), (("rat", "car"), False), (("aab", "abb"), False), (("a", "ab"), False), (("", ""), True))
    with c.part():
        f = c.load("two_sum.py", "two_sum").two_sum
        for numbers, target in (([2, 7, 11, 15], 9), ([3, 3], 6), ([3, 2, 4], 6), ([-5, 1, 9, 5], 0)):
            c.that(f"two_sum({numbers}, {target})", lambda n=numbers, t=target: (lambda p: len(p) == 2 and p[0] != p[1] and n[p[0]] + n[p[1]] == t)(f(n, t)))
        fast(c, f, list(range(100_000)), 199_997)
    with c.part():
        f = c.load("group_anagrams.py", "group_anagrams").group_anagrams
        tidy = lambda groups: sorted(sorted(g) for g in groups)
        c.that("group_anagrams puts the right words together", lambda: tidy(f(["eat", "tan", "tea", "nat", "bat"])) == [["bat"], ["eat", "tea"], ["nat", "tan"]])
        c.that("group_anagrams: empty list, and an empty word", lambda: list(f([])) == [] and tidy(f([""])) == [[""]])
    with c.part():
        f = c.load("top_k_frequent.py", "top_k_frequent").top_k_frequent
        c.that("top_k_frequent finds the most frequent ones", lambda: sorted(f([1, 1, 1, 2, 2, 3], 2)) == [1, 2] and list(f([7], 1)) == [7])
        fast(c, f, [n % 5000 for n in range(200_000)], 10)
    c.look("Is there a line for each task in log.md, with the two dates for repeating it?")


@exercise(3, "Prefix sums for a cost report", 120)
def _(c):
    Report = c.load("ex3.py", "UsageReport").UsageReport
    small = [3, 0, 5, 2, 5, 1]
    c.that("total: the end isn't included", lambda: (Report(small).total(0, 3), Report(small).total(2, 2), Report(small).total(0, 6)) == (8, 0, 16))
    c.that("busiest_window finds the right window", lambda: tuple(Report(small).busiest_window(3)) == (2, 12) and tuple(Report(small).busiest_window(1)) == (2, 5))
    c.that("count_periods counts all of them", lambda: Report(small).count_periods(5) == 3 and Report([0, 0]).count_periods(0) == 3)
    rng = random.Random(1)

    def same():
        for _ in range(200):
            data = [rng.randint(0, 4) for _ in range(rng.randint(1, 15))]
            report, target, size = Report(data), rng.randint(0, 6), rng.randint(1, len(data))
            a, b = sorted((rng.randint(0, len(data)), rng.randint(0, len(data))))
            sums = [sum(data[i:i + size]) for i in range(len(data) - size + 1)]
            count = sum(sum(data[i:j]) == target for i in range(len(data)) for j in range(i + 1, len(data) + 1))
            if report.total(a, b) != sum(data[a:b]) or tuple(report.busiest_window(size)) != (sums.index(max(sums)), max(sums)) or report.count_periods(target) != count:
                return False
        return True
    c.that("200 random reports agree with the simple calculation", same)
    big = Report([rng.randint(0, 100) for _ in range(300_000)])
    c.that("10,000 long periods take almost no time", lambda: seconds(lambda: [big.total(n, 290_000) for n in range(10_000)]) < 0.5, "Is there still a loop or a sum in total?")
    c.that("busiest_window and count_periods are quick too", lambda: seconds(big.busiest_window, 60) + seconds(big.count_periods, 500) < 2)


@exercise(4, "Find duplicates in a document collection", 120)
def _(c):
    m = c.load("ex4.py", "normalize", "exact_groups", "shingles", "jaccard", "near_duplicates")
    c.that("normalize", lambda: m.normalize("  Hello   NEW\tWorld ") == "hello new world")
    c.that("exact_groups only contains real groups", lambda: sorted(map(sorted, m.exact_groups(["A b", "c", "a  B", "d", "C "]))) == [[0, 2], [1, 4]])
    c.that("shingles", lambda: set(m.shingles("a b c d")) == {"a b c", "b c d"})
    c.that("jaccard", lambda: math.isclose(m.jaccard({"a", "b", "c"}, {"b", "c", "d"}), 0.5) and m.jaccard(set(), set()) == 0)
    rng = random.Random(3)
    words = [f"w{n}" for n in range(400)]
    texts = [" ".join(rng.choices(words, k=30)) for _ in range(1500)]
    texts += [t + " again" for t in texts[:100]]
    c.that("near_duplicates finds the 100 slightly changed copies", lambda: set(m.near_duplicates(texts, 0.8)) == {(n, 1500 + n) for n in range(100)})
    c.that("it doesn't compare every pair", lambda: seconds(m.near_duplicates, texts, 0.8) < 2)
    c.look("Does report.md name a case in which your method is slow?")


@exercise("bonus", "Finish the group", 120)
def _(c):
    with c.part():
        f = c.load("product_except_self.py", "product_except_self").product_except_self
        cases(c, f, (([1, 2, 3, 4],), [24, 12, 8, 6]), (([0, 4, 5],), [20, 0, 0]), (([0, 0, 2],), [0, 0, 0]))
        c.that("product_except_self doesn't divide", not any(isinstance(n, (ast.Div, ast.FloorDiv)) for n in ast.walk(c.tree("product_except_self.py"))))
    with c.part():
        f = c.load("valid_sudoku.py", "is_valid_sudoku").is_valid_sudoku
        good = ["53..7....", "6..195...", ".98....6.", "8...6...3", "4..8.3..1", "7...2...6", ".6....28.", "...419..5", "....8..79"]
        change = lambda r, col, digit: [[digit if (i, j) == (r, col) else x for j, x in enumerate(row)] for i, row in enumerate(good)]
        c.that("a valid sudoku", lambda: f(change(0, 0, "5")) is True)
        c.that("a digit twice in a row, a column and a box", lambda: [f(change(0, 8, "7")), f(change(8, 0, "6")), f(change(1, 1, "9"))] == [False] * 3)
    with c.part():
        m = c.load("encode_decode_strings.py", "encode", "decode")
        for texts in (["leave", "policy"], [], [""], ["", "a", ""], ["4#x", "#", "1,2\n", "\\"]):
            c.that(f"encode and decode {texts}", lambda t=texts: isinstance(m.encode(t), str) and m.decode(m.encode(t)) == t)
    with c.part():
        f = c.load("longest_consecutive.py", "longest_consecutive").longest_consecutive
        cases(c, f, (([100, 4, 200, 1, 3, 2],), 4), (([],), 0), (([1, 2, 2, 3],), 3), (([5, -1, 0],), 2))
        fast(c, f, list(range(200_000)))
    with c.part():
        HashMap = c.load("hash_map.py", "HashMap").HashMap

        def like_a_dict():
            rng, mine, real = random.Random(5), HashMap(), {}
            for _ in range(20_000):
                key, action = rng.choice((rng.randint(0, 900), str(rng.randint(0, 900)))), rng.random()
                if action < 0.5:
                    mine.put(key, action), real.update({key: action})
                elif action < 0.75:
                    mine.remove(key), real.pop(key, None)
                elif mine.get(key, "nothing") != real.get(key, "nothing"):
                    return False
            return len(mine) == len(real) and all(mine.get(k) == v for k, v in real.items())
        c.that("HashMap behaves like a dict in 20,000 random operations", like_a_dict)
        c.that("HashMap uses no dict and no set", not c.calls("hash_map.py") & {"dict", "set", "defaultdict", "Counter"}
               and not any(isinstance(n, (ast.Dict, ast.Set, ast.DictComp)) for f in ast.walk(c.tree("hash_map.py")) if isinstance(f, ast.ClassDef) for n in ast.walk(f)))

        def grows():
            table = HashMap()
            return seconds(lambda: [table.put(n, n) for n in range(50_000)]) < 2 and table.get(49_999) == 49_999
        c.that("HashMap stays quick with 50,000 entries", grows, "Does it get more buckets when it's 75% full?")


if __name__ == "__main__":
    main()
