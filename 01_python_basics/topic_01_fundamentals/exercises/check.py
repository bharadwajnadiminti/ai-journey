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


@exercise(1, "Model config card")
def _(c):
    out = c.run("ex1.py")
    for name in ("str", "int", "float", "bool"):
        c.that(f"a value of the type {name} is printed with its type", f"<class '{name}'>" in out,
               "Each setting has its own type. Print the value and type(value).")
    line = re.search(r"Model (\S.*?) \| (\d+) tokens \| temp ([\d.]+) \| streaming: (True|False)", out)
    c.that("the summary has the same form as in the task", line, "Compare it character by character, also the spaces around |.")
    c.that("the temperature has two decimals in the summary", line and re.fullmatch(r"\d+\.\d\d", line[3]),
           "An f-string can fix the number of decimals.")


@exercise(2, "Token cost calculator")
def _(c):
    out = c.run("ex2.py")
    c.that("the cost of one request is right", shows(out, 0.001005, 0.000006),
           "Prices are per million tokens. And with two decimals, such a small amount shows as 0.00.")
    c.that("the cost per day is right", shows(out, 20.10, 0.006))
    c.that("the cost per month in rupees is right", shows(out, 51255, 0.6), "Calculate in dollars first, and convert at the end.")
    c.that("the large amount has a comma for the thousands", "51,255" in out, "Look at the format hints in the task.")
    raw = {n.value for f in ast.walk(c.tree("ex2.py")) if isinstance(f, ast.BinOp) for n in (f.left, f.right)
           if isinstance(n, ast.Constant)}
    c.that("85 and 30 have names and aren't written directly in a formula", not raw & {85, 30, 20_000})


@exercise(3, "Prompt builder")
def _(c):
    out = c.run("ex3.py", "SQL expert\nWhat is a window function\n")
    c.that("the role is in the prompt", "You are a SQL expert" in out or "You are an SQL expert" in out)
    c.that("a missing question mark is added", "What is a window function?" in out)
    lines = out.splitlines()
    blocks = {len("\n".join(lines[a:b])) for a in range(len(lines)) for b in range(a + 1, len(lines) + 1)}
    counted = {n for n in numbers(out) if n in blocks and n > 40}
    c.that("the number of characters fits the prompt", counted, "Use len() on the finished prompt.")
    out = c.run("ex3.py", "  data analyst \n   How do joins work?  \n")
    c.that("spaces around the question are removed", re.search(r"(?<! ) How do joins work\?$|^How do joins work\?$", out, re.M))
    c.that("a question mark that's already there isn't doubled", "??" not in out)


@exercise(4, "Eval scores")
def _(c):
    out = c.run("ex4.py")
    c.that("the average is right", shows(out, 0.79, 0.0001))
    c.that("the highest and the lowest score are right", shows(out, 0.91) and shows(out, 0.65))
    c.that("the top 3 are in descending order", re.search(r"0\.91\D+0\.88\D+0\.79", out))
    c.that("the number of scores above 0.75 is right", re.search(r"0\.75\D*\b3\b|\b3\b\D*0\.75|: 3$", out, re.M),
           "You can also do this part after the sub-topic about loops.")
    module = c.load("ex4.py")
    c.that("the original list hasn't changed", getattr(module, "scores", None) == [0.72, 0.88, 0.65, 0.91, 0.79],
           "One way of sorting changes the list itself, and another one gives you a new list.")


@exercise(5, "Model router")
def _(c):
    out = c.run("ex5.py")
    for case, model in (("1", "large-context-model"), ("2", "fast-model"), ("3", "best-model")):
        lines = [line for line in out.splitlines() if re.search(rf"Case {case}\b", line)]
        c.that(f"case {case} goes to the right model", lines and lines[0].strip().endswith(model),
               "Check the rules in exactly the order of the task. The first one that fits wins.")
    c.that("every line shows the tokens, urgent and the tier",
           re.search(r"9500 tokens, urgent=False, tier=free", out) and re.search(r"1200 tokens, urgent=True, tier=premium", out))
    c.look("Is your answer to the question about case 2 in a comment?")


@exercise(6, "Batch token report")
def _(c):
    out = c.run("ex6.py")
    c.that("both heavy requests are reported with their position",
           re.search(r"#?3\b.*4000", out) and re.search(r"#?6\b.*6100", out), "The first request has the number 1, not 0.")
    c.that("no other request is reported", not re.search(r"heavy: (?!4000|6100)\d", out))
    c.that("the total is right", shows(out, 17950))
    c.that("the average has one decimal and is right", re.search(r"2,?564\.3\b", out))
    c.that("the number of heavy requests is right", re.search(r"\b2\b", out))
    c.that("sum() and max() aren't used", not c.calls("ex6.py") & {"sum", "max"}, "For this one, the loop does all the work.")


@exercise(7, "Word counter")
def _(c):
    out = c.run("ex7.py").lower()
    counts = {"rag": 2, "documents": 2, "the": 3, "model": 2, "answers": 1, "better": 1, "fine-tuning": 1}
    for word, count in counts.items():
        c.that(f"{word!r} is counted correctly", re.search(rf"^\W*{word}\W+{count}\b", out, re.M),
               "Upper and lower case count as the same word, and punctuation doesn't belong to it.")
    last = [line for line in out.splitlines() if "frequent" in line or "most" in line]
    c.that("the most frequent word and its count are named", any(re.search(r"\bthe\b.*\b3\b", line) for line in last))


@exercise(8, "Mini eval harness")
def _(c):
    out = c.run("ex8.py")
    fails = [line for line in out.splitlines() if "FAIL" in line.upper()]
    c.that("both wrong answers are listed", any("2 + 2" in f for f in fails) and any("hot" in f for f in fails))
    c.that("an answer isn't wrong because of spaces or capital letters", len(fails) == 2, "Clean both sides in the same way before you compare.")
    c.that("a failure shows the question, the expected answer and the real one",
           any(re.search(r"2 \+ 2\?.*\b4\b.*five", f) for f in fails))
    c.that("the accuracy is a percentage with two decimals", "60.00%" in out)
    c.that("the numbers behind the accuracy are shown", "3/5" in out)


@exercise("bonus1", "Rough token estimator")
def _(c):
    out = c.run("bonus1.py")
    found = numbers(out)
    pairs = [(a, b) for i, a in enumerate(found) for b in found[i + 1:] if a > 20 and b == math.ceil(a / 4)]
    c.that("the estimate fits the number of characters, and is rounded to the safe side", pairs,
           "Print the number of characters and the estimate. Which kind of rounding never goes over a limit?")
    c.that("the limit of 50 is shown", 50 in found)
    c.that("the statement about the limit is right", pairs and str(pairs[0][1] <= 50) in out, "Print True or False.")


@exercise("bonus2", "Chat history loop")
def _(c):
    out = c.run("bonus2.py", "What is RAG?\n\n    \n  Thanks  \nEXIT\n")
    c.that("both messages are listed with their number", re.search(r"1\W.*What is RAG\?", out) and re.search(r"2\W.*Thanks", out))
    c.that("empty messages aren't saved", not re.search(r"^\D*3\W", out.split("Thanks")[-1], re.M))
    c.that("the total number of characters is right", re.search(r"\b18\b", out), "Do you save the message with or without the spaces around it?")
    c.that("EXIT ends the program in capital letters too", True)


if __name__ == "__main__":
    main()
