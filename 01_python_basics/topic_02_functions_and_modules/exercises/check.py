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


@exercise(1, "Token helpers")
def _(c):
    m = c.load("ex1.py", "estimate_tokens", "fits_in_context")
    c.that("'Hello' has the right number of tokens", lambda: m.estimate_tokens("Hello") == 2, "Rounded up, and not down.")
    c.that("chars_per_token can be changed", lambda: m.estimate_tokens("Hello", chars_per_token=2) == 3)
    c.that("an empty text has the right number of tokens", lambda: m.estimate_tokens("") == 0)
    c.that("a length that divides exactly isn't rounded up any further", lambda: m.estimate_tokens("a" * 8) == 2)
    c.that("the result is an int", lambda: type(m.estimate_tokens("abc")) is int)
    c.that("a text that fits exactly is accepted", lambda: m.fits_in_context("a" * 200, 50) is True)
    c.that("one character more is refused", lambda: m.fits_in_context("a" * 201, 50) is False)

    def calls_the_other():
        old, m.estimate_tokens = m.estimate_tokens, lambda *a, **k: 1000
        try:
            return m.fits_in_context("a", 50) is False
        finally:
            m.estimate_tokens = old
    c.that("fits_in_context calls estimate_tokens", calls_the_other, "Don't write the calculation a second time.")
    c.that("both functions have a docstring", m.estimate_tokens.__doc__ and m.fits_in_context.__doc__)
    c.that("the results are printed", c.printed.strip(), "Call the functions outside and print what they return.")


@exercise(2, "Model router as a function")
def _(c):
    m = c.load("ex2.py", "route_model")
    route = m.route_model
    c.that("a very long request", lambda: route(9500, False, "free") == "large-context-model")
    c.that("an urgent request", lambda: route(1200, True, "premium") == "fast-model")
    c.that("a premium user", lambda: route(300, False, "premium") == "best-model")
    c.that("everything else", lambda: route(300, False, "free") == "cheap-model")
    c.that("long AND urgent: the order of the rules is right", lambda: route(9000, True, "premium") == "large-context-model")
    c.that("exactly 8000 tokens isn't too long yet", lambda: route(8000, False) == "cheap-model", "The rule says >, and not >=.")
    c.that("the user tier can be left out", lambda: route(10, False) == "cheap-model")
    c.that("it works with names in any order", lambda: route(user_tier="premium", is_urgent=False, estimated_tokens=100) == "best-model")
    c.that("the function returns the name and doesn't print it", lambda: not quietly(route, 10, False)[1])
    c.that("all four cases were run", all(name in c.printed for name in ("large-context-model", "fast-model", "best-model", "cheap-model")))


@exercise(3, "Prompt builder function")
def _(c):
    m = c.load("ex3.py", "build_prompt")
    build = m.build_prompt
    want = "You are a SQL expert.\nRules:\n- Answer in 3 bullets\n- Use simple words\n\nQuestion: what is a CTE?"
    c.that("a prompt with two rules looks exactly like in the task",
           lambda: build("SQL expert", "what is a CTE", ["Answer in 3 bullets", "Use simple words"]).strip() == want,
           "Print yours with repr() and compare it line by line. Is there an empty line before the question?")
    want = "You are a data analyst.\n\nQuestion: How do joins work?"
    c.that("without rules, the whole part is missing", lambda: build("  data analyst ", "How do joins work?").strip() == want)
    c.that("an empty list of rules is treated in the same way", lambda: build("data analyst", "How do joins work?", []).strip() == want)
    c.raises("a question with only spaces is refused", ValueError, build, "tutor", "   ")
    rules = ["Be brief"]
    c.that("your list of rules isn't changed", lambda: (build("a", "b", rules), rules)[1] == ["Be brief"])
    c.that("rules has a safe default value", inspect.signature(build).parameters["rules"].default is None,
           "A list as a default value is shared by all calls.")


@exercise(4, "Your own module")
def _(c):
    m = c.load("llm_utils.py", "estimate_tokens", "calculate_cost")
    c.that("importing the module prints nothing", not c.printed.strip(), "What belongs under if __name__ == \"__main__\"?")
    c.that("estimate_tokens is right", lambda: m.estimate_tokens("Hello") == 2 and m.estimate_tokens("") == 0)
    c.that("calculate_cost is right", lambda: math.isclose(m.calculate_cost(3_500, 800, 0.15, 0.60), 0.001005))
    c.that("input and output have their own prices", lambda: math.isclose(m.calculate_cost(1_000_000, 0, 2, 7), 2)
           and math.isclose(m.calculate_cost(0, 1_000_000, 2, 7), 7))
    c.that("the self-test runs if the file is started directly", lambda: c.run("llm_utils.py"))
    out = c.run("ex4_main.py")
    imported = {n.module for n in ast.walk(c.tree("ex4_main.py")) if isinstance(n, ast.ImportFrom)}
    imported |= {a.name for n in ast.walk(c.tree("ex4_main.py")) if isinstance(n, ast.Import) for a in n.names}
    c.that("ex4_main.py imports your module", "llm_utils" in imported)
    c.that("the number of input tokens is right", shows(out, 44))
    c.that("the cost of one request is right", shows(out, 0.0001866, 0.0000006), "300 output tokens, and prices per million.")
    c.that("the cost of 10,000 requests is right", shows(out, 1.87, 0.005))
    c.look("Does your comment explain why the self-test was printed in only one of the two runs?")


@exercise("bonus", "Eval harness as functions")
def _(c):
    m = c.load("bonus.py", "normalize", "score_predictions")
    c.that("normalize removes spaces and capital letters", lambda: m.normalize("  PaRis ") == "paris")
    data = [{"question": "a", "expected": "Paris", "predicted": " paris"}, {"question": "b", "expected": "4", "predicted": "five"},
            {"question": "c", "expected": "x", "predicted": "X"}, {"question": "d", "expected": "yes", "predicted": "no"}]
    report = lambda rows=data: m.score_predictions(rows)
    c.that("the number of right answers and the total are right", lambda: (report()["correct"], report()["total"]) == (2, 4))
    c.that("the accuracy is right", lambda: math.isclose(report()["accuracy"], 0.5))
    c.that("failures contains the complete items", lambda: [f["question"] for f in report()["failures"]] == ["b", "d"])
    c.that("an empty list gives zeros and no error", lambda: (report([])["total"], report([])["accuracy"], report([])["failures"]) == (0, 0, []))
    c.that("the function returns the report and doesn't print it", lambda: not quietly(report)[1])
    c.that("the short report is printed", "60" in c.printed and "2 + 2" in c.printed)


if __name__ == "__main__":
    main()
