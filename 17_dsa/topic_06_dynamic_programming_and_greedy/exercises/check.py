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


@exercise(1, "From the sentence to the table", 120)
def _(c):
    amounts = lambda low, high, size: lambda r: ([r.randint(low, high) for _ in range(r.randint(1, size))],)
    with c.part():
        m = c.load("climbing.py", "climb", "min_cost_climbing")
        c.that("climb", lambda: equal([m.climb(n) for n in range(1, 9)], [1, 2, 3, 5, 8, 13, 21, 34]))
        c.that("climb(500) is quick", lambda: seconds(m.climb, 500) < 0.5)
        cases(c, m.min_cost_climbing, (([10, 15, 20],), 15), (([1, 100, 1, 1, 1, 100, 1, 1, 100, 1],), 6), (([5, 3],), 3))
    with c.part():
        m = c.load("house_robber.py", "rob_cache", "rob_table", "rob", "rob_circle")
        pick = lambda houses, circle: max(sum(houses[n] for n in chosen) for size in range(len(houses) + 1) for chosen in itertools.combinations(range(len(houses)), size)
                                          if all(b - a > 1 for a, b in zip(chosen, chosen[1:])) and not (circle and len(houses) > 1 and {0, len(houses) - 1} <= set(chosen)))
        for f in (m.rob_cache, m.rob_table, m.rob):
            agree(c, f, lambda h: pick(h, False), amounts(0, 20, 9))
        agree(c, m.rob_circle, lambda h: pick(h, True), amounts(0, 20, 9))
        c.that("no house at all", lambda: m.rob([]) == 0)
    with c.part():
        m = c.load("coin_change.py", "coin_change_cache", "coin_change", "which_coins")

        def fewest(coins, amount):
            now, step, seen = {0}, 0, {0}
            while now and amount not in now:
                now, step = {n + coin for n in now for coin in coins if n + coin <= amount} - seen, step + 1
                seen |= now
            return step if now else -1
        money = lambda r: (r.sample(range(1, 15), r.randint(1, 4)), r.randint(0, 40))
        for f in (m.coin_change_cache, m.coin_change):
            agree(c, f, fewest, money)
        agree(c, m.which_coins, fewest, money, 300, lambda mine, best: (mine is None) == (best < 0))

        def right_coins():
            rng = random.Random(3)
            for _ in range(300):
                coins, amount = money(rng)
                mine, best = m.which_coins(coins, amount), fewest(coins, amount)
                if mine is not None and (sum(mine) != amount or len(mine) != best or not set(mine) <= set(coins)):
                    raise Wrong(f"which_coins({coins}, {amount}): {mine} isn't right. {best} coins are enough.")
            return True
        c.that("which_coins gives the fewest coins with the right sum", right_coins)
        fast(c, m.coin_change, [1, 5, 7, 25], 100_000, limit=2)
    with c.part():
        m = c.load("word_break.py", "word_break", "decode_ways")
        cut = lambda text, words: not text or any(text.startswith(w) and cut(text[len(w):], words) for w in words)
        agree(c, m.word_break, cut, lambda r: ("".join(r.choices("ab", k=r.randint(0, 9))), list({"".join(r.choices("ab", k=r.randint(1, 4))) for _ in range(3)})))
        c.that("word_break doesn't try the same rest again and again", lambda: m.word_break("a" * 300 + "b", ["a", "aa", "aaa"]) is False)
        ways = lambda d: 1 if not d else 0 if d[0] == "0" else ways(d[1:]) + (ways(d[2:]) if len(d) > 1 and int(d[:2]) <= 26 else 0)
        cases(c, m.decode_ways, (("226",), 3), (("06",), 0), (("10",), 1), (("2101",), 1))
        agree(c, m.decode_ways, ways, lambda r: ("".join(r.choices("0123", k=r.randint(1, 10))),))
    with c.part():
        f = c.load("lis.py", "longest_increasing").longest_increasing
        grow = lambda n: max((k for k in range(len(n) + 1) for s in itertools.combinations(n, k) if all(a < b for a, b in zip(s, s[1:]))), default=0)
        cases(c, f, (([10, 9, 2, 5, 3, 7, 101, 18],), 4), (([7, 7, 7],), 1), (([],), 0))
        agree(c, f, grow, amounts(0, 9, 9))
        fast(c, f, [n * 7919 % 2003 for n in range(1500)], limit=2)
    c.look("Are the eight sentences in sentences.md, and is there an example in which greedy needs twice as many coins?")


def distance(a, b):
    """The edit distance, slowly written, for words or lists."""
    row = list(range(len(b) + 1))
    for n, x in enumerate(a, 1):
        above, row = row, [n]
        for k, y in enumerate(b, 1):
            row.append(min(above[k] + 1, row[-1] + 1, above[k - 1] + (x != y)))
    return row[-1]


@exercise(2, "Edit distance for speech recognition", 180)
def _(c):
    words = lambda r: ("".join(r.choices("abc", k=r.randint(0, 9))), "".join(r.choices("abc", k=r.randint(0, 9))))
    with c.part():
        m = c.load("edit_distance.py", "longest_common", "unique_paths", "edit_distance", "operations")
        part_of = lambda small, big: (lambda rest: all(x in rest for x in small))(iter(big))
        common = lambda a, b: max(n for n in range(len(a) + 1) for s in itertools.combinations(a, n) if part_of(s, b))
        agree(c, m.longest_common, common, words)
        cases(c, m.unique_paths, ((3, 7), 28), ((1, 1), 1), ((10, 10), 48620))
        cases(c, m.edit_distance, (("cat", "cart"), 1), (("horse", "ros"), 3), (("", "abc"), 3))
        agree(c, m.edit_distance, distance, words)

        def applied():
            rng = random.Random(4)
            for _ in range(300):
                a, b = words(rng)
                steps, old, new = [tuple(s) for s in m.operations(a, b)], "", ""
                for kind, *letters in steps:
                    old += letters[0] if kind != "insert" else ""
                    new += letters[-1] if kind != "delete" else ""
                changes = sum(s[0] != "keep" for s in steps)
                if (old, new, changes) != (a, b, distance(a, b)):
                    raise Wrong(f"operations({a!r}, {b!r}) gives {short(steps, 200)}. That turns {old!r} into {new!r} with {changes} changes, and {distance(a, b)} are enough.")
            return True
        c.that("operations is right for 300 random pairs", applied)
    with c.part():
        f = c.load("wer.py", "word_errors").word_errors
        tidy = lambda d: {k: round(v, 4) for k, v in d.items()}
        for right, heard, want in (("please send the invoice", "please send an invoice", (0.25, 1, 0, 0)), ("open the last report", "open last report", (0.25, 0, 1, 0)),
                                   ("open the report", "open the big red report", (0.6667, 0, 0, 2)), ("yes", "yes", (0, 0, 0, 0))):
            c.that(f"word_errors({right!r}, {heard!r})", lambda a=right, b=heard, w=want: equal(tidy(f(a, b)), dict(zip(("rate", "replaced", "missing", "additional"), w))))
    with c.part():
        f = c.load("spelling.py", "nearest").nearest
        rng = random.Random(5)
        names = sorted({"".join(rng.choices("aeiklmnorst", k=rng.randint(4, 12))) for _ in range(5000)})
        typed = [(lambda n, k: n[:k] + rng.choice("aeior") + n[k + 1:])(rng.choice(names), rng.randint(0, 3)) for _ in range(6)]
        c.that("nearest finds the right 3 of 5,000 names", lambda: all(equal(list(f(t, names)), sorted(names, key=lambda n: (distance(t, n), n))[:3]) for t in typed[:3]))
        c.that("nearest with k = 1", lambda: list(f(names[7], names, 1)) == [names[7]])
    c.look("How much time does stopping early save? Is your number in test_ex2.py or in a comment?")


@exercise(3, "Intervals for an appointment agent", 120)
def _(c):
    spans = lambda r: ([(a, a + r.randint(1, 5)) for a in (r.randint(0, 20) for _ in range(r.randint(0, 7)))],)
    with c.part():
        m = c.load("intervals.py", "merge", "insert", "fewest_removals", "can_attend_all", "rooms_needed")
        same = lambda a, b: [tuple(x) for x in a] == b

        def joined(spans):
            out = []
            for a, b in sorted(spans):
                if out and a <= out[-1][1]:
                    out[-1] = (out[-1][0], max(b, out[-1][1]))
                else:
                    out.append((a, b))
            return out
        clash = lambda chosen: any(a[0] < b[1] and b[0] < a[1] for a, b in itertools.combinations(chosen, 2))
        agree(c, m.merge, joined, spans, same=same)
        agree(c, m.insert, lambda old, new: joined(old + [new]), lambda r: (joined(spans(r)[0]), (lambda a: (a, a + r.randint(1, 9)))(r.randint(0, 25))), same=same)
        agree(c, m.fewest_removals, lambda s: min(len(s) - k for k in range(len(s) + 1) for chosen in itertools.combinations(s, k) if not clash(chosen)), spans)
        agree(c, m.can_attend_all, lambda s: not clash(s), spans)
        agree(c, m.rooms_needed, lambda s: max((sum(a <= t < b for a, b in s) for t in range(30)), default=0), spans)
    with c.part():
        m = c.load("calendar_tools.py", "book", "busy", "free_slots")
        utc = datetime.timezone.utc
        at = lambda day, hour, minute=0, zone=utc: datetime.datetime(2027, 1, day, hour, minute, tzinfo=zone)
        asha, ben = m.ZONES["asha"], m.ZONES["ben"]
        plain = lambda slots: [tuple(t.astimezone(utc).strftime("%d %H:%M") for t in slot) for slot in slots]
        day = datetime.date(2027, 1, 13)
        c.that("completely free: the working hours without the break", lambda: equal(plain(m.free_slots(["ben"], day, 30)), [("13 09:00", "13 13:00"), ("13 14:00", "13 18:00")]))
        c.that("two time zones: only when both of them work", lambda: equal(plain(m.free_slots(["asha", "ben"], day, 30)), [("13 09:00", "13 12:30")]), "9 to 18 in India is 3:30 to 12:30 in UTC in January.")
        c.that("book accepts a free time, and refuses an overlap", lambda: equal([m.book("ben", at(13, 10), at(13, 11)), m.book("ben", at(13, 10, 30), at(13, 12)), m.book("ben", at(13, 9), at(13, 12)), m.book("asha", at(13, 10), at(13, 11))], [True, False, False, True]))
        c.that("touching appointments are allowed", lambda: m.book("ben", at(13, 11), at(13, 11, 30)) is True and m.book("ben", at(13, 9, 45), at(13, 10)) is True)
        c.that("the same time in another time zone overlaps too", lambda: m.book("ben", at(13, 16, 0, asha), at(13, 16, 20, asha)) is False)
        c.that("free_slots leaves out what's booked, and what's too short", lambda: equal([plain(m.free_slots(["ben"], day, n)) for n in (30, 60, 300)],
               [[("13 09:00", "13 09:45"), ("13 11:30", "13 13:00"), ("13 14:00", "13 18:00")], [("13 11:30", "13 13:00"), ("13 14:00", "13 18:00")], []]))
        c.that("an appointment across midnight belongs to both days", lambda: m.book("ben", at(14, 23), at(15, 1)) is True and equal(
            [plain(m.busy("ben", datetime.date(2027, 1, d))) for d in (14, 15, 16)], [[("14 23:00", "15 01:00")]] * 2 + [[]]))
        c.raises("no time zone: ValueError", ValueError, m.book, "ben", datetime.datetime(2027, 1, 20, 9), datetime.datetime(2027, 1, 20, 10))
        c.raises("the end is before the start: ValueError", ValueError, m.book, "ben", at(20, 10), at(20, 9))
        c.that("a fully booked day has no free time", lambda: m.book("ben", at(21, 8), at(21, 19)) is True and list(m.free_slots(["ben"], datetime.date(2027, 1, 21), 15)) == [])
    c.look("Are the three functions described as tools for a model, with a JSON schema?")


@exercise(4, "The most useful context for a budget", 120)
def _(c):
    m = c.load("pack.py", "greedy_score", "greedy_density", "dp", "exact")
    rng = random.Random(6)
    cases_of = lambda count, size, step: [([(round(rng.uniform(0.1, 1), 2), rng.randint(1, 20) * step) for _ in range(size)], rng.randint(8, 40) * step) for _ in range(count)]
    score, tokens = (lambda s, chosen: sum(s[n][0] for n in chosen)), (lambda s, chosen: sum(s[n][1] for n in chosen))
    best = lambda s, budget: max(score(s, chosen) for k in range(len(s) + 1) for chosen in itertools.combinations(range(len(s)), k) if tokens(s, chosen) <= budget)

    def allowed(function):
        for sections, budget in cases_of(100, 20, 37):
            chosen = list(function(sections, budget))
            if len(set(chosen)) < len(chosen) or tokens(sections, chosen) > budget:
                raise Wrong(f"With a budget of {budget}, it takes {tokens(sections, chosen)} tokens, or a section twice.")
        return True
    for f in (m.greedy_score, m.greedy_density, m.dp, m.exact):
        c.that(f"{f.__name__} never exceeds the budget", lambda g=f: allowed(g))
    trap = [(0.9, 1000), (0.6, 500), (0.6, 500)]
    c.that("greedy_score takes the best one first, greedy_density the best per token", lambda: equal([sorted(f(trap, 1000)) for f in (m.greedy_score, m.greedy_density)], [[0], [1, 2]]))
    small = cases_of(60, 10, 50)
    for f in (m.dp, m.exact):
        c.that(f"{f.__name__} finds the best selection in 60 random cases", lambda g=f: all(math.isclose(score(s, g(s, b)), best(s, b)) for s, b in small))
    c.that("dp manages 200 sections, and exact 20", lambda: seconds(m.dp, *cases_of(1, 200, 50)[0]) < 2 and seconds(m.exact, *cases_of(1, 20, 37)[0]) < 5)
    with c.part():
        c.that("compare.py prints a table", c.run("compare.py", limit=80).count("\n") >= 4)
    c.look("Is there a recommendation in five sentences in report.md?")


@exercise("bonus", "Bits, and the last tasks", 120)
def _(c):
    grid = lambda rows, cols: [[r * cols + k + 1 for k in range(cols)] for r in range(rows)]
    with c.part():
        f = c.load("single_number.py", "single_number").single_number
        cases(c, f, (([4, 1, 2, 1, 2],), 4), (([-7],), -7), (([0, 5, 5],), 0))
    with c.part():
        f = c.load("counting_bits.py", "counting_bits").counting_bits
        c.that("counting_bits(300)", lambda: equal(list(f(300)), [bin(n).count("1") for n in range(301)]))
        c.that("counting_bits(0)", lambda: list(f(0)) == [0])
    with c.part():
        f = c.load("sum_of_two_integers.py", "add").add
        cases(c, f, ((2, 3), 5), ((-1, 1), 0), ((-5, -7), -12), ((10, -3), 7), ((0, 0), 0))
        agree(c, f, lambda a, b: a + b, lambda r: (r.randint(-10**9, 10**9), r.randint(-10**9, 10**9)))
        own = [n for f in c.tree("sum_of_two_integers.py").body if isinstance(f, ast.FunctionDef) and f.name == "add" for n in ast.walk(f)]
        c.that("without + and -", not any(isinstance(n, (ast.Add, ast.Sub)) for n in own) and not any(isinstance(n, ast.Call) and getattr(n.func, "id", "") == "sum" for n in own))
    with c.part():
        m = c.load("rotate_image.py", "rotate", "spiral")

        def turned(size):
            image = grid(size, size)
            rows = list(image)
            m.rotate(image)
            return image == [list(row) for row in zip(*grid(size, size)[::-1])] and all(a is b for a, b in zip(rows, image))
        c.that("rotate turns images of 1 to 5 fields, in the same lists", lambda: all(map(turned, range(1, 6))), "Do you change the numbers inside the existing rows?")
        cases(c, m.spiral, ((grid(3, 3),), [1, 2, 3, 6, 9, 8, 7, 4, 5]), ((grid(3, 4),), [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7]), ((grid(1, 3),), [1, 2, 3]), ((grid(3, 1),), [1, 2, 3]), ((grid(2, 3),), [1, 2, 3, 6, 5, 4]))
    with c.part():
        c.that("hamming_search.py prints its numbers", len(numbers(c.run("hamming_search.py", limit=80))) >= 3)
        c.look("How does recall@10 look compared with the exact search, and how much memory do you save?")
    with c.part():
        f = c.load("burst_balloons.py", "max_coins").max_coins

        def simple(b):
            return max((b[n] * (b[n - 1] if n else 1) * (b[n + 1] if n + 1 < len(b) else 1) + simple(b[:n] + b[n + 1:]) for n in range(len(b))), default=0)
        cases(c, f, (([3, 1, 5, 8],), 167), (([],), 0), (([5],), 5))
        agree(c, f, simple, lambda r: ([r.randint(0, 9) for _ in range(r.randint(1, 6))],), 200)
        c.that("max_coins with 100 balloons", lambda: seconds(f, [n * 7 % 10 for n in range(100)]) < 4)
    c.look("Can you recognise the pattern of 8 out of 10 random tasks within 5 minutes?")


if __name__ == "__main__":
    main()
