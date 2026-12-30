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


@exercise(1, "Many calls, but in a controlled way")
def _(c):
    import asyncio
    m = c.load("ex1.py", "ask_safely", "unreliable_model")

    def ask_all(model, questions, at_once=5):
        async def run():
            limit = asyncio.Semaphore(at_once)
            return await asyncio.gather(*(m.ask_safely(limit, q) for q in questions))
        old, m.unreliable_model = m.unreliable_model, model
        try:
            return asyncio.run(run())
        finally:
            m.unreliable_model = old
    tried, running, most = {}, 0, 0

    async def model(question):
        nonlocal running, most
        running, most = running + 1, max(most, running + 1)
        tried[question] = tried.get(question, 0) + 1
        try:
            await asyncio.sleep(5 if question == "slow" else 0.01)
            if question == "busy" or (question == "once" and tried[question] == 1):
                raise ConnectionError("model busy")
            return "fine"
        finally:
            running -= 1
    results = {}

    def run():
        results.update({r["question"]: r for r in ask_all(model, ["good", "once", "busy", "slow", *map(str, range(16))])})
        return len(results) == 20
    c.that("20 questions give 20 results, and never an error", run)
    c.that("at most 5 calls run at the same time", 1 < most <= 5)
    c.that("a good answer needs one attempt", lambda: (results["good"]["answer"], results["good"]["attempts"], results["good"]["error"]) == ("fine", 1, None))
    c.that("after a ConnectionError, it tries again", lambda: (results["once"]["answer"], results["once"]["attempts"]) == ("fine", 2))
    c.that("after the third attempt, it gives up", lambda: results["busy"]["answer"] is None and results["busy"]["error"] and results["busy"]["attempts"] == tried["busy"] == 3)
    c.that("after a timeout, it doesn't try again", lambda: results["slow"]["answer"] is None and results["slow"]["error"] and tried["slow"] == 1)
    out = c.run("ex1.py")
    c.that("the three lines with the numbers are printed", re.search(r"19 answered, 1 failed", out) and shows(out, 27) and re.search(r"same time: 5\b", out))
    c.look("Are the three measured times and the answer to point 2 in a comment?")


@exercise(2, "Prime numbers with processes", 120)
def _(c):
    code = ast.unparse(c.tree("ex2.py"))
    if "ProcessPoolExecutor" not in code:
        raise NotStarted("ex2.py doesn't use a ProcessPoolExecutor yet.")
    out = c.run("ex2.py", limit=100)
    c.that("both ways find the right number of prime numbers", numbers(out).count(17984) >= 2, "Print the result of both.")
    c.that("both times are printed", len([n for n in numbers(out) if 0 < n < 100 and n != int(n)]) >= 2)
    c.that("the start is protected", re.search(r"if __name__ == ['\"]__main__['\"]", code))
    c.look("Is there a comment on why the four parts take different times, and a fairer way to split?")


@exercise(3, "Find the slow part")
def _(c):
    m = c.load("ex3.py", "load", "clean", "unique")
    texts = m.clean(m.load())
    want = list(dict.fromkeys(texts))
    start = time.perf_counter()
    result = quietly(m.unique, texts)[0]
    seconds = time.perf_counter() - start
    if seconds > 0.1:
        raise NotStarted("unique still needs as long as before. Is it the slowest function? Measure first.")
    c.that("unique is at least 10 times faster", True)
    c.that("the result is still the same, also the order", list(result) == want)
    c.look("Are your guess, the three lines of the report and both times in a comment?")


@exercise(4, "A small vector search")
def _(c):
    import numpy as np
    m = c.load("ex4.py", "normalise", "search", "search_filtered", "recall_at_k")
    c.that("each row gets the length 1", lambda: np.allclose(np.linalg.norm(m.normalise(np.array([[3.0, 4.0], [0.5, 0.0]])), axis=1), 1))
    c.that("a row of zeros stays zeros", lambda: np.array_equal(m.normalise(np.array([[0.0, 0.0], [1.0, 0.0]]))[0], [0.0, 0.0]))
    leave = np.array([1.0, 0.1, 0.1])
    names = lambda hits: [h[0] for h in hits]
    c.that("the best two for the leave question are right", lambda: names(m.search(leave, m.vectors)) == ["Leave policy", "Public holidays"])
    c.that("the scores are right", lambda: abs(float(m.search(leave, m.vectors)[0][1]) - 0.9998) < 0.01)
    c.that("k and min_score work", lambda: len(m.search(leave, m.vectors, k=1)) == 1 and len(m.search(leave, m.vectors, k=5, min_score=0.9)) == 2)
    c.that("a question that fits nothing gets an empty list", lambda: list(m.search(np.array([-1.0, 0.0, 0.0]), m.vectors)) == [])
    c.that("the filter only lets through what's allowed", lambda: names(m.search_filtered(leave, m.vectors, {"it", "finance"})) == ["Travel costs"],
           "Filter first, and pick the best ones afterwards.")
    c.that("your vectors haven't been changed", lambda: float(m.vectors[0][0]) == 0.9)
    c.that("recall@1 and recall@3 are right", lambda: (round(float(m.recall_at_k(m.tests, 1)), 2), round(float(m.recall_at_k(m.tests, 3)), 2)) == (0.75, 1.0))


@exercise("bonus", "Which model is worth it?")
def _(c):
    m = c.load("bonus.py", "load", "add_cost", "compare", "weak_spots")
    df = quietly(m.load, HERE / "requests.csv")[0]
    c.that("the duplicates are gone", len(df) == 240)
    c.that("the rows without seconds are still there", int(df["seconds"].isna().sum()) == 11, "They're failures. Without them, the result looks better than it is.")
    c.that("the number of missing times is printed", lambda: shows(quietly(m.load, HERE / "requests.csv")[1], 11))
    c.that("the topics are cleaned up", all(t == t.strip().lower() for t in df["topic"]))
    c.that("created_at is a real date", "datetime" in str(df["created_at"].dtype))
    costs = quietly(m.add_cost, df)[0]
    row = costs[costs["request_id"] == "r001"].iloc[0]
    c.that("the cost of a request is right", lambda: math.isclose(row["cost_inr"], (497 * 25 + 114 * 125) / 1_000_000, rel_tol=0.001))
    table = quietly(m.compare, costs)[0]
    text = " ".join(str(v) for v in table.reset_index().to_numpy().ravel())
    c.that("compare has one row per model", len(table) == 2)
    c.that("the accuracy of both models is right", shows(text, 0.94, 0.006) and shows(text, 0.74, 0.006))
    spots = quietly(m.weak_spots, costs)[0].reset_index()
    column = next((x for x in spots.columns if "acc" in str(x).lower()), None)
    c.that("weak_spots starts with the worst", column is not None and list(spots[column]) == sorted(spots[column]), "Call the column accuracy.")
    c.that("weak_spots has a row for each combination", len(spots) == len(df.groupby(["topic", "model"])))
    c.look("Does your recommendation say what this data can't prove?")


if __name__ == "__main__":
    main()
