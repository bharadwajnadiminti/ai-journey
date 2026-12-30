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


@exercise(1, "Settings and logging")
def _(c):
    import logging
    os.environ["LLM_API_KEY"] = "check-key-98765"
    os.environ.pop("LLM_MODEL", None)
    m = c.load("ex1.py", "load_settings", "process")
    records = []

    class Collect(logging.Handler):
        def emit(self, record):
            records.append(record)
    root, collector = logging.getLogger(), Collect()

    def logged(replies):
        records.clear()
        levels = {name: log.level for name, log in logging.root.manager.loggerDict.items() if isinstance(log, logging.Logger)}
        root.addHandler(collector)
        root.setLevel(logging.DEBUG)
        for name in levels:
            logging.getLogger(name).setLevel(logging.DEBUG)
        return m.process(replies)
    os.environ["LLM_API_KEY"] = "check-key-98765"
    c.that("load_settings reads the key", lambda: "check-key-98765" in m.load_settings().values())
    c.that("the model has a default value", lambda: "small" in m.load_settings().values())
    c.that("process returns the good scores", lambda: logged(["4.5", "", "3", "excellent", " 5 "]) == [4.5, 3.0, 5.0])
    levels = [r.levelno for r in records]
    c.that("the empty reply is a WARNING", logging.WARNING in levels)
    c.that("the broken one is an ERROR with the traceback", any(r.levelno == logging.ERROR and r.exc_info for r in records))
    c.that("the values are logged with DEBUG", logging.DEBUG in levels)
    c.that("the last line is the summary, with INFO", records and records[-1].levelno == logging.INFO
           and records[-1].getMessage() == "5 replies: 3 ok, 1 empty, 1 broken")
    c.that("the key is in no log line and not in the code", not any("check-key-98765" in r.getMessage() for r in records)
           and "sk-my-secret-key" not in "\n".join(line for line in c.path("ex1.py").read_text(encoding="utf-8").splitlines() if not line.startswith("#")))
    os.environ.pop("LLM_API_KEY", None)

    def helpful():
        try:
            m.load_settings()
        except RuntimeError as error:
            return "LLM_API_KEY" in str(error)
        return False
    c.that("without the key, the error names the variable that's missing", helpful)
    c.that("print isn't used for the log any more", not any(isinstance(n, ast.Call) and getattr(n.func, "id", "") == "print"
           for f in ast.walk(c.tree("ex1.py")) if isinstance(f, ast.FunctionDef) and f.name == "process" for n in ast.walk(f)))


@exercise(2, "Your first uv project")
def _(c):
    text = c.path("ex2.md").read_text(encoding="utf-8").split("## My notes")[-1].strip()
    if not text:
        raise NotStarted("Write your commands and answers below \"My notes\" in ex2.md.")
    c.that("ex2.md contains your commands", "uv" in text)
    c.look("Does the project start with uv run after you've deleted .venv? Then this exercise is done.")


@exercise(3, "Reading tracebacks")
def _(c):
    m = c.load("ex3.py", "total_tokens", "best_chunk", "load_history", "count_messages", "average_score")
    c.that("average_score works with texts", lambda: m.average_score(["4", "5", "3"]) == 4.0)
    c.that("count_messages counts the system message too", lambda: m.count_messages([{"role": "user", "content": "Hi"}]) == 2)
    c.that("load_history also works without a list", lambda: len(m.load_history()) == 1)
    c.that("total_tokens still adds up good data", lambda: m.total_tokens([{"tokens": 120}, {"tokens": 80}]) == 200)

    def decided(function, value):
        try:
            function(value)
        except (KeyError, IndexError):
            return False
        except Exception:
            return True
        return True
    c.that("there's a decision for the misspelled key", lambda: decided(m.total_tokens, [{"tokens": 120}, {"token": 80}]),
           "Either a result, or an error of your own that says clearly what's wrong with the data.")
    c.that("there's a decision for an empty list of chunks", lambda: decided(m.best_chunk, []))
    c.that("best_chunk still finds the best one", lambda: m.best_chunk([{"score": 0.2, "text": "a"}, {"score": 0.9, "text": "b"}]) == "b")
    code = c.path("ex3.py").read_text(encoding="utf-8").lower()
    c.that("there's an error, place and cause for each of the four", all(code.count(word) >= 4 for word in ("error:", "place:", "cause:")))


@exercise(4, "Logs that a program can read")
def _(c):
    import json
    import logging
    m = c.load("ex4.py", "JsonFormatter", "answer")
    record = logging.LogRecord("app", logging.WARNING, "x.py", 1, "hello %s", ("you",), None)
    record.fields = {"request_id": "r-1"}
    line = lambda: json.loads(m.JsonFormatter().format(record))
    c.that("a log line is one JSON object", lambda: "\n" not in m.JsonFormatter().format(record) and isinstance(line(), dict))
    c.that("it has time, level, name and message", lambda: {"time", "level", "name", "message"} <= set(line()))
    c.that("the message is complete", lambda: line()["message"] == "hello you", "What's the difference between record.msg and record.getMessage()?")
    c.that("extra fields appear in it", lambda: "r-1" in json.dumps(line()))
    try:
        raise ValueError("test")
    except ValueError:
        broken = logging.LogRecord("app", logging.ERROR, "x.py", 1, "failed", (), sys.exc_info())
    c.that("a line with a traceback can be read as JSON too", lambda: "ValueError" in json.dumps(json.loads(m.JsonFormatter().format(broken))))
    lines = [json.loads(x) for x in c.path("requests.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    started = sum("started" in x["message"] for x in lines)
    finished = sum("finished" in x["message"] for x in lines)
    failed = sum(x["level"] in ("ERROR", logging.ERROR) for x in lines)
    c.that("requests.jsonl contains the 30 requests", started >= 30)
    c.that("started = finished + failed", started == finished + failed)
    c.that("the three results are printed", len(numbers(c.printed)) >= 2)
    c.look("Is there a comment on why the question itself isn't in the log?")


@exercise("bonus", "A bug that doesn't crash")
def _(c):
    m = c.load("bonus.py", "score_prompt", "scores")
    c.that("prompt_a has the right score", math.isclose(m.scores["prompt_a"], 1.0))
    c.that("prompt_b has the right score", math.isclose(m.scores["prompt_b"], 0.6), "Which value does this one still have from the call before?")
    right = ["24 days", "60 days", "yes", "no", "monday"]
    c.that("a second call gives the same result as the first", lambda: m.score_prompt(right) == m.score_prompt(right) == 1.0)
    c.that("capital letters don't make an answer wrong", lambda: m.score_prompt([a.upper() for a in right]) == 1.0)
    c.that("the best prompt is named, and only this one", re.search(r"best: \['prompt_a'\]", c.printed) or ("prompt_a" in c.printed.splitlines()[-1] and "prompt_b" not in c.printed.splitlines()[-1]))
    c.look("Are both bugs described in a comment, with a test for each one?")


if __name__ == "__main__":
    main()
