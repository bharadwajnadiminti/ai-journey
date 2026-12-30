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


@exercise(1, "Pointers, with a proof", 120)
def _(c):
    with c.part():
        f = c.load("valid_palindrome.py", "is_palindrome").is_palindrome
        cases(c, f, (("A man, a plan, a canal: Panama",), True), (("race a car",), False), (("",), True), ((".,",), True), (("0P",), False))
    with c.part():
        f = c.load("two_sum_ii.py", "two_sum").two_sum
        cases(c, f, (([2, 7, 11, 15], 9), [0, 1]), (([-3, 0, 1, 4], 1), [0, 3]), (([5, 5], 10), [0, 1]))
        fast(c, f, list(range(300_000)), 599_997)
    with c.part():
        f = c.load("three_sum.py", "three_sum").three_sum
        tidy = lambda groups: sorted(tuple(sorted(g)) for g in groups)
        simple = lambda n: {tuple(sorted(t)) for t in itertools.combinations(n, 3) if sum(t) == 0}
        c.that("three_sum([-1, 0, 1, 2, -1, -4])", lambda: tidy(f([-1, 0, 1, 2, -1, -4])) == [(-1, -1, 2), (-1, 0, 1)])
        c.that("three_sum([0, 0, 0, 0]) gives one group only", lambda: tidy(f([0, 0, 0, 0])) == [(0, 0, 0)])
        agree(c, f, simple, lambda r: ([r.randint(-6, 6) for _ in range(r.randint(0, 14))],), 500, lambda a, b: tidy(a) == sorted(b))
        fast(c, f, [n % 1501 - 750 for n in range(1500)], limit=4)
    with c.part():
        f = c.load("container_with_most_water.py", "max_area").max_area
        simple = lambda h: max((j - i) * min(h[i], h[j]) for i in range(len(h)) for j in range(i + 1, len(h)))
        cases(c, f, (([1, 8, 6, 2, 5, 4, 8, 3, 7],), 49), (([1, 1],), 1))
        agree(c, f, simple, lambda r: ([r.randint(0, 20) for _ in range(r.randint(2, 30))],), 500)
        fast(c, f, [n * 7919 % 1000 for n in range(200_000)])
    c.look("Does why.md say for each task which candidates you rule out, and why none of them can be better?")


class SlowLimiter:
    """Adds up everything again each time."""

    def __init__(self, requests, tokens, seconds):
        self.limits, self.seen = (requests, tokens, seconds), []

    def allow(self, user, tokens, now):
        requests, most, window = self.limits
        recent = [t for u, t, when in self.seen if u == user and when > now - window]
        ok = len(recent) < requests and sum(recent) + tokens <= most
        self.seen += [(user, tokens, now)] if ok else []
        self.seen = [entry for entry in self.seen if entry[2] > now - window]
        return ok


@exercise(2, "A rate limiter and other windows", 120)
def _(c):
    with c.part():
        f = c.load("longest_substring.py", "longest_substring").longest_substring
        cases(c, f, (("abcabcbb",), 3), (("bbbb",), 1), (("",), 0), (("abba",), 2), (("a b!a",), 4))
        fast(c, f, "".join(chr(200 + n % 3000) for n in range(150_000)))
    with c.part():
        f = c.load("longest_repeating.py", "longest_repeating").longest_repeating
        cases(c, f, (("AABABBA", 1), 4), (("ABAB", 2), 4), (("ABC", 0), 1))
        simple = lambda s, k: max(j - i for i in range(len(s)) for j in range(i + 1, len(s) + 1) if j - i - max(map(s[i:j].count, s[i:j])) <= k)
        agree(c, f, simple, lambda r: ("".join(r.choices("ABC", k=r.randint(1, 14))), r.randint(0, 3)))
    with c.part():
        Limiter = c.load("rate_limiter.py", "RateLimiter").RateLimiter
        many = lambda limiter, *calls: [limiter.allow(*call) for call in calls]
        c.that("exactly at the request limit, and one above", lambda: many(Limiter(2, 1000, 60), ("a", 1, 0), ("a", 1, 1), ("a", 1, 2)) == [True, True, False])
        c.that("exactly at the token limit, and one above", lambda: many(Limiter(9, 100, 60), ("a", 60, 0), ("a", 41, 1), ("a", 40, 2), ("a", 1, 3)) == [True, False, True, False])
        c.that("after exactly window_seconds, there's room again", lambda: many(Limiter(1, 100, 60), ("a", 5, 0), ("a", 5, 59.9), ("a", 5, 60)) == [True, False, True])
        c.that("each user has their own limits", lambda: many(Limiter(1, 100, 60), ("a", 5, 0), ("b", 5, 0), ("a", 5, 1)) == [True, True, False])

        def waiting():
            limiter = Limiter(3, 100, 60)
            many(limiter, ("a", 30, 0), ("a", 50, 10), ("a", 10, 20))
            return [limiter.retry_after("a", n, 25) for n in (5, 60, 101)] + [limiter.retry_after("new", 100, 25)]
        c.that("retry_after: 0, some seconds, or None if it can never pass", lambda: waiting() == [35, 45, None, 0],
               "Three requests: 30 tokens at 0, 50 at 10, 10 at 20. Which of them have to fall out first?")

        def same():
            rng, now = random.Random(2), 0.0
            for limits in ((5, 1000, 10), (50, 300, 20)):
                mine, slow = Limiter(*limits), SlowLimiter(*limits)
                for _ in range(5000):
                    now += rng.choice((0, 0.5, 1))
                    call = (rng.choice("abc"), rng.randint(1, 120), now)
                    wait, right = mine.retry_after(*call), slow.allow(*call)
                    if mine.allow(*call) != right or (wait == 0) != right:
                        return False
            return True
        c.that("10,000 random requests: the same decisions as the slow version", same)
        c.that("100,000 requests are quick", lambda: seconds(lambda: (lambda m: [m.allow("a", 1, n / 1000) for n in range(100_000)])(Limiter(50_000, 10**9, 60))) < 1.5,
               "Is the total calculated again for each request?")


JSON_TEXTS = [
    '{"title": "Leave", "steps": [{"text": "Fill in the form", "done": true}, {"text": "Send it", "done": false}]}',
    '{"answer": "He said \\"yes\\" and left, {not a bracket]", "path": "C:\\\\new\\\\", "score": -12.75, "next": null}',
    '[[1, 23, [456, -7]], {"a": {"b": {"c": [true, false, null]}}}, "caf\\u00e9\\n", 8.25]',
    '{\n  "tool": "search",\n  "arguments": {"query": "annual leave", "k": 5},\n  "empty": {}, "list": [ ]\n}',
]


def beginning_of(part, whole):
    """Is `part` a beginning of `whole`, with nothing invented?"""
    if isinstance(whole, dict):
        return isinstance(part, dict) and all(k in whole and beginning_of(v, whole[k]) for k, v in part.items())
    if isinstance(whole, list):
        return isinstance(part, list) and len(part) <= len(whole) and all(map(beginning_of, part, whole))
    if isinstance(whole, bool) or whole is None:
        return part is whole
    return type(part) in ((str,) if isinstance(whole, str) else (int, float)) and str(whole).startswith(str(part))


@exercise(3, "Stacks, up to repairing JSON", 120)
def _(c):
    with c.part():
        f = c.load("valid_parentheses.py", "is_valid").is_valid
        cases(c, f, (("()[]{}",), True), (("([)]",), False), (("(",), False), (("]",), False), (("",), True), (("{[()]}",), True))
    with c.part():
        f = c.load("daily_temperatures.py", "daily_temperatures").daily_temperatures
        cases(c, f, (([73, 74, 75, 71, 69, 72, 76, 73],), [1, 1, 4, 2, 1, 1, 0, 0]), (([3, 3, 3],), [0, 0, 0]), (([],), []))
        fast(c, f, list(range(100_000, 0, -1)))
    with c.part():
        repair = c.load("repair_json.py", "repair").repair
        for cut, want in (('{"title": "Leave", "steps": [{"text": "Fill in the fo', {"title": "Leave", "steps": [{"text": "Fill in the fo"}]}),
                          ('{"a": 1, "b"', {"a": 1}), ('{"a": 1, "b":', {"a": 1}), ('{"a": 1, "b": tr', {"a": 1}), ("[1, 2,", [1, 2]),
                          ('{"a": "}] {', {"a": "}] {"}), ('{"a": "say \\"hi', {"a": 'say "hi'}), ('{"a": [1], "b": "x"}', {"a": [1], "b": "x"})):
            c.that(f"repair({cut!r})", lambda x=cut, w=want: json.loads(repair(x)) == w)
        c.raises("nothing to save: ValueError", ValueError, repair, "")

        def every_cut():
            for text in JSON_TEXTS:
                whole = json.loads(text)
                for end in range(1, len(text) + 1):
                    try:
                        part = json.loads(repair(text[:end]))
                    except Exception as error:
                        raise Wrong(f"{type(error).__name__} if the text ends with {text[:end][-40:]!r}") from None
                    if not beginning_of(part, whole):
                        raise Wrong(f"Something was invented or changed if the text ends with {text[:end][-40:]!r}")
            return True
        c.that("4 texts, cut at every position: always valid, and nothing is invented", every_cut)


@exercise(4, "Binary search over the answer", 120)
def _(c):
    with c.part():
        m = c.load("binary_search.py", "first_true", "search", "search_rotated")
        agree(c, m.first_true, lambda low, high, check: next((n for n in range(low, high) if check(n)), high),
              lambda r: (lambda low, size, edge: (low, low + size, lambda n: n >= edge))(r.randint(-5, 5), r.randint(0, 9), r.randint(-6, 16)))
        place = lambda numbers, target: numbers.index(target) if target in numbers else -1
        agree(c, m.search, place, lambda r: (sorted(r.sample(range(20), r.randint(0, 12))), r.randint(-1, 20)))

        def rotated(r):
            numbers = sorted(r.sample(range(20), r.randint(1, 12)))
            cut = r.randrange(len(numbers))
            return numbers[cut:] + numbers[:cut], r.randint(-1, 20)
        agree(c, m.search_rotated, place, rotated)
        big = list(range(500_000, 1_000_000)) + list(range(500_000))
        c.that("1,000 searches among a million numbers", lambda: seconds(lambda: [m.search_rotated(big, n) for n in range(1000)]) < 0.5)
    with c.part():
        f = c.load("koko.py", "min_eating_speed").min_eating_speed
        cases(c, f, (([3, 6, 7, 11], 8), 4), (([30, 11, 23, 4, 20], 5), 30), (([30, 11, 23, 4, 20], 6), 23), (([1], 10), 1))
        fast(c, f, [10**9 - n for n in range(3000)], 5000)
    with c.part():
        m = c.load("batch_size.py", "fits", "largest_batch")
        original, calls = m.fits, []
        m.fits = lambda batch, length: calls.append(batch) or original(batch, length)
        for length in (128, 1024, 8192):
            calls.clear()
            c.that(f"largest_batch({length}) fits, and one more doesn't", lambda n=length: (lambda b: (b == 0 or original(b, n)) and not original(b + 1, n))(m.largest_batch(n)))
            c.that(f"largest_batch({length}) asks fits at most 40 times", 0 < len(calls) <= 40, f"It was asked {len(calls)} times.")
    with c.part():
        m = c.load("first_bad.py", "first_bad", "first_bad_noisy")

        def cost(first):
            asked = []
            return m.first_bad(200, lambda v: asked.append(v) or v >= first) == first and len(asked) <= 8 and all(1 <= v <= 200 for v in asked)
        c.that("first_bad finds each of the 200 versions with at most 8 evaluations", lambda: all(map(cost, range(1, 201))))

        def hits(repeats):
            rng, found = random.Random(4), 0
            for _ in range(500):
                first = rng.randint(1, 200)
                found += m.first_bad_noisy(200, lambda v: (v >= first) != (rng.random() < 0.1), repeats) == first
            return found / 500
        c.that("with noise, one question per version is often wrong", lambda: 0.3 < hits(1) < 0.6)
        c.that("with five questions per version, more than 85% are right", lambda: hits(5) > 0.85)


@exercise("bonus", "The hard ones", 120)
def _(c):
    heights = lambda low, high: lambda r: ([r.randint(0, 9) for _ in range(r.randint(low, high))],)
    with c.part():
        f = c.load("trapping_rain_water.py", "trap").trap
        cases(c, f, (([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1],), 6), (([],), 0), (([4, 2, 0, 3, 2, 5],), 9))
        agree(c, f, lambda h: sum(min(max(h[:i + 1]), max(h[i:])) - x for i, x in enumerate(h)), heights(0, 20), 1000)
        fast(c, f, [n * 7919 % 1000 for n in range(200_000)])
    with c.part():
        f = c.load("minimum_window.py", "min_window").min_window
        covers = lambda part, letters: all(part.count(x) >= letters.count(x) for x in letters)
        shortest = lambda s, t: next((s[i:i + n] for n in range(1, len(s) + 1) for i in range(len(s) - n + 1) if covers(s[i:i + n], t)), "")
        cases(c, f, (("ADOBECODEBANC", "ABC"), "BANC"), (("a", "aa"), ""), (("aab", "aa"), "aa"))
        letters = lambda r: ("".join(r.choices("abcd", k=r.randint(1, 14))), "".join(r.choices("abcd", k=r.randint(1, 4))))
        c.that("min_window finds one of the shortest in 1,000 random texts", lambda: all(
            len(w := f(s, t)) == len(shortest(s, t)) and w in s and (not w or covers(w, t)) for s, t in map(letters, [random.Random(9)] * 1000)))
        fast(c, f, "ab" * 50_000 + "c", "abc", limit=2)
    with c.part():
        f = c.load("largest_rectangle.py", "largest_rectangle").largest_rectangle
        simple = lambda h: max((min(h[i:j]) * (j - i) for i in range(len(h)) for j in range(i + 1, len(h) + 1)), default=0)
        cases(c, f, (([2, 1, 5, 6, 2, 3],), 10), (([2, 4],), 4), (([],), 0))
        agree(c, f, simple, heights(0, 14), 1000)
        fast(c, f, list(range(100_000)))
    with c.part():
        f = c.load("median_two_arrays.py", "median").median
        cases(c, f, (([1, 3], [2]), 2), (([1, 2], [3, 4]), 2.5), (([], [5]), 5))
        pair = lambda r: tuple(sorted(r.randint(0, 20) for _ in range(r.randint(low, 8))) for low in (0, 1))
        agree(c, f, lambda a, b: statistics.median(a + b), pair, 1000)
        c.that("median doesn't go through all the numbers", lambda: seconds(f, range(0, 10**7, 2), range(1, 10**7, 2)) < 0.05,
               "Two lists with 5 million numbers each. You only need about 23 steps.")


if __name__ == "__main__":
    main()
