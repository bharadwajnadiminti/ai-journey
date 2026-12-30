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


@exercise(1, "A document pipeline with generators")
def _(c):
    m = c.load("ex1.py", "clean", "without_duplicates", "split_words", "batch_by_words")
    c.that("clean strips the lines, and skips empty ones and comments", lambda: list(m.clean(["  a b ", "", "# note", "  ", "c"])) == ["a b", "c"])
    c.that("without_duplicates ignores capital letters but passes on the original", lambda: list(m.without_duplicates(["A b", "a B", "c", "A b"])) == ["A b", "c"])
    c.that("split_words cuts into chunks", lambda: list(m.split_words(["a b c d e", "f"], 2)) == ["a b", "c d", "e", "f"])
    c.that("batch_by_words fills each list up to the limit", lambda: list(m.batch_by_words(["a b", "c d", "e"], 4)) == [["a b", "c d"], ["e"]],
           "Is the last list missing? Or is there one chunk too many in the first one?")
    c.that("there's never an empty list", lambda: all(m.batch_by_words(["a b c d e", "f"], 3)) and list(m.batch_by_words([], 3)) == [])
    raw = ["# exported on 3 December", "  Employees get 24 days of paid leave per year.  ", "", "Use the VPN when working remotely from any public network.",
           "employees get 24 days of paid leave per year.", "   ", "The notice period is 60 days for all employees after probation."]
    c.that("all four together give 3 lists with 2, 2 and 3 chunks",
           lambda: [len(b) for b in m.batch_by_words(m.split_words(m.without_duplicates(m.clean(raw)), 5), 12)] == [2, 2, 3])
    seen = []

    def source():
        for n in range(20_000):
            seen.append(n)
            yield f"doc {n}"
    c.that("nothing is loaded in advance", lambda: (next(iter(m.batch_by_words(m.split_words(m.without_duplicates(m.clean(source())), 5), 4))), len(seen))[1] < 20,
           "For the first list, only a few documents are needed. Is there a function that first collects everything?")
    c.look("Do you print the sizes of the list and of the generator expression, and the total number of chunks?")


@exercise(2, "Three decorators")
def _(c):
    m = c.load("ex2.py", "log_call", "count_calls", "fallback")

    def example(a, b=1):
        """My docstring."""
        return a + b
    logged = m.log_call(example)
    c.that("log_call returns the result", lambda: logged(2, b=3) == 5)
    text = lambda: quietly(logged, 2, b=3)[1]
    c.that("log_call prints the name and the arguments", lambda: "example" in text() and "(2,)" in text() and "'b': 3" in text())
    c.that("log_call prints the result", lambda: "5" in text().splitlines()[-1])
    c.that("name and docstring are still right, for all three", lambda: all(
        d(example).__name__ == "example" and d(example).__doc__ == "My docstring." for d in (m.log_call, m.count_calls, m.fallback("x"))))

    def counted():
        one, two = m.count_calls(example), m.count_calls(example)
        start = one.calls
        one(1), one(1), two(1)
        return (start, one.calls, two.calls) == (0, 2, 1)
    c.that("count_calls counts, separately for each function", counted)

    def broken(error):
        def function():
            raise error("busy")
        return function
    c.that("fallback returns your answer after a ConnectionError", lambda: m.fallback("later")(broken(ConnectionError))() == "later")
    c.that("fallback prints the name and the error", lambda: all(w in quietly(m.fallback("later")(broken(ConnectionError)))[1] for w in ("function", "busy")))
    c.raises("fallback lets other errors through", ValueError, m.fallback("later")(broken(ValueError)))
    c.that("without an error, fallback changes nothing", lambda: m.fallback("later")(example)(1, b=1) == 2)
    c.look("Is the long form without the @ sign in a comment?")


@exercise(3, "Steps, temporary files and a usage meter")
def _(c):
    m = c.load("ex3.py", "step", "temporary_file", "UsageMeter")

    def good():
        with m.step("load"):
            pass

    def bad():
        with m.step("load"):
            raise ValueError("test")
    c.that("step prints the start and the end with a time", lambda: re.search(r"start: load\s+done: load \(\d+\.\d+ ?s\)", quietly(good)[1]))
    c.raises("step passes an error on", ValueError, bad, hint="If the error disappears, nobody notices that something went wrong.")

    def printed_before():
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.suppress(ValueError):
            bad()
        return "FAILED: load" in out.getvalue() and "done" not in out.getvalue()
    c.that("after an error, step prints FAILED and not done", printed_before)

    def file_is_there_and_gone(error=False):
        with contextlib.suppress(KeyError):
            with m.temporary_file("hello") as path:
                inside = Path(path).read_text(encoding="utf-8") == "hello"
                if error:
                    raise KeyError
        return inside and not Path(path).exists()
    c.that("the temporary file is there inside, and gone afterwards", file_is_there_and_gone)
    c.that("it's also gone after an error", lambda: file_is_there_and_gone(True))

    def metered():
        with m.UsageMeter() as meter:
            for a, b in ((1200, 300), (800, 150), (2500, 700)):
                meter.add(a, b)
        return meter
    c.that("the meter can be used after `as`", lambda: metered() is not None, "What does __enter__ return?")
    c.that("the cost is right", lambda: math.isclose(metered().cost, 0.03075, abs_tol=1e-6))
    c.that("calls, tokens and cost are printed at the end", lambda: (lambda t: shows(t, 3) and shows(t, 4500) and shows(t, 1150) and shows(t, 0.03075, 0.0003))(quietly(metered)[1]))


@exercise(4, "Type hints and a tool registry")
def _(c):
    m = c.load("ex4.py", "TOOLS", "tool", "describe_tools", "run_tool", "KeywordModel", "answer")

    def check_tool(name: str, count: int = 1) -> str:
        """Says a name."""
        return name * count
    c.that("tool registers a function and returns it unchanged", lambda: m.tool(check_tool) is check_tool and m.TOOLS["check_tool"] is check_tool)
    mine = lambda: next(t for t in m.describe_tools() if t["name"] == "check_tool")
    c.that("describe_tools names the description", lambda: mine()["description"] == "Says a name.")
    c.that("describe_tools names the parameters with their types", lambda: mine()["parameters"] == {"name": "str", "count": "int"},
           "The return value isn't a parameter.")
    c.that("run_tool runs a tool", lambda: m.run_tool("check_tool", {"name": "ab", "count": 2}) == "abab")
    c.that("an unknown tool gives a text with Error:", lambda: m.run_tool("delete_everything", {}).startswith("Error:"))
    c.that("a wrong argument gives a text with Error:", lambda: m.run_tool("get_weather", {"town": "Delhi"}).startswith("Error:"))
    c.that("both tools of the task are registered", {"get_weather", "search_docs"} <= set(m.TOOLS))
    c.that("the model chooses the right tool", lambda: m.KeywordModel().choose_tool("How is the weather?")[0] == "get_weather"
           and m.KeywordModel().choose_tool("How many days of leave?") == ("search_docs", {"query": "How many days of leave?"}))
    c.that("answer runs the chosen tool", lambda: m.answer(m.KeywordModel(), "How is the weather?") == m.run_tool("get_weather", {"city": "Delhi"}))
    c.that("KeywordModel doesn't inherit from Model", [k.__name__ for k in m.KeywordModel.__mro__] == ["KeywordModel", "object"])
    functions = [n for n in ast.walk(c.tree("ex4.py")) if isinstance(n, ast.FunctionDef)]
    c.that("every function has hints for all arguments and the return value",
           all(f.returns and all(a.annotation for a in f.args.args if a.arg not in ("self", "cls")) for f in functions))
    c.look("Does mypy ex4.py report no errors?")


@exercise("bonus", "A caching, rate-limited, streaming model")
def _(c):
    m = c.load("bonus.py", "cache_to_file", "rate_limit", "stream", "collect_stats")
    file, calls = HERE / "check_temp.json", []

    def model(prompt):
        calls.append(prompt)
        return "answer to " + prompt
    try:
        file.unlink(missing_ok=True)
        first = lambda: [m.cache_to_file(file)(model)(p) for p in ("a", "b", "a")]
        c.that("the same question is asked only once", lambda: first() == ["answer to a", "answer to b", "answer to a"] and calls == ["a", "b"])
        calls.clear()
        c.that("the results survive a restart", lambda: m.cache_to_file(file)(model)("b") == "answer to b" and not calls)
    finally:
        file.unlink(missing_ok=True)

    def seconds(count):
        limited = m.rate_limit(calls=2, seconds=0.4)(model)
        start = time.monotonic()
        for n in range(count):
            limited(str(n))
        return time.monotonic() - start
    c.that("two calls don't wait", lambda: seconds(2) < 0.2)
    c.that("the third one waits until it's allowed", lambda: 0.3 < seconds(3) < 0.8)
    c.that("the fifth one waits twice", lambda: 0.7 < seconds(5) < 1.3)
    c.that("stream gives one word after the other", lambda: "".join(m.stream("a b c")).split() == ["a", "b", "c"] and iter(m.stream("a b")) is not None
           and inspect.isgeneratorfunction(m.stream))
    c.look("First run: 3 real calls and 2 cache hits. Second run: 0 and 5. Does your program say that?")


if __name__ == "__main__":
    main()
