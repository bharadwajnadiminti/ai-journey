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


@exercise(1, "Cleaning retrieved chunks")
def _(c):
    m = c.load("ex1.py", "texts", "non_empty", "confident", "labels", "sources", "score_by_id", "total_chars")
    c.that("texts has one stripped text per chunk", len(m.texts) == 5 and m.texts[0] == "Employees get 24 days of leave." and "" in m.texts)
    c.that("non_empty leaves out the empty text", len(m.non_empty) == 4 and all(t and t == t.strip() for t in m.non_empty))
    c.that("confident contains the complete chunks", all(isinstance(x, dict) for x in m.confident)
           and [x["id"] for x in m.confident] == ["c1", "c3", "c5"], "The task asks for the dicts, not only for their ids.")
    c.that("labels has an entry for every chunk", m.labels == ["keep", "drop", "keep", "drop", "keep"])
    c.that("sources is a set without duplicates", m.sources == {"hr_policy.pdf", "it_guide.pdf", "finance.pdf"})
    c.that("score_by_id is right", m.score_by_id == {"c1": 0.91, "c2": 0.40, "c3": 0.78, "c4": 0.66, "c5": 0.83})
    c.that("total_chars is right", m.total_chars == 107, "Count the characters of the stripped texts.")
    c.that("there's no normal for loop", not any(isinstance(n, ast.For) for n in ast.walk(c.tree("ex1.py"))))
    c.that("the results are printed", c.printed.count("\n") >= 7)


@exercise(2, "Surviving bad data")
def _(c):
    m = c.load("ex2.py", "to_int", "safe_average", "check_tokens", "valid")
    c.that("to_int converts good values", lambda: m.to_int("42") == 42 and m.to_int("  300 ") == 300)
    c.that("to_int returns None for bad text", lambda: m.to_int("abc") is None and m.to_int("") is None and m.to_int("12.5") is None)
    c.raises("to_int catches only the one kind of error", TypeError, m.to_int, None,
             hint="A bare except, or except Exception, also hides mistakes that you want to see.")
    c.that("valid contains the good numbers", m.valid == [1200, 850, 4000, 300, 2500])
    c.that("a 0 would also be a good number", lambda: m.to_int("0") == 0)
    c.that("the number of bad values and the total are printed", re.search(r"\b3\b", c.printed) and shows(c.printed, 8850))
    c.that("safe_average is right", lambda: m.safe_average([1, 2]) == 1.5 and m.safe_average([]) == 0.0)
    c.that("safe_average uses try and except", any(isinstance(n, ast.Try) for f in ast.walk(c.tree("ex2.py"))
           if isinstance(f, ast.FunctionDef) and f.name == "safe_average" for n in ast.walk(f)))
    c.that("check_tokens returns a good number", lambda: m.check_tokens(500) == 500)
    c.raises("check_tokens refuses 0", ValueError, m.check_tokens, 0)
    c.that("the message of the error for -3 is printed", "tokens must be positive" in c.printed)
    c.that("the asserts are there and have passed", any(isinstance(n, ast.Assert) for n in ast.walk(c.tree("ex2.py")))
           and "all checks passed" in c.printed)


@exercise(3, "Prompt library on disk")
def _(c):
    m = c.load("ex3.py", "load_prompts")
    saved = c.path("prompts.txt").read_text(encoding="utf-8")
    want = ["What is RAG?", "Explain embeddings to a data analyst", "Why do we chunk documents before embedding them?", "What is an AI agent?"]
    c.that("prompts.txt contains the prompts, one per line", [line for line in saved.splitlines() if line.strip()] == want,
           "Is the last one appended, and does each one end with a line break?")
    c.that("load_prompts skips the empty line", lambda: list(m.load_prompts(HERE / "prompts.txt")) == want)
    c.that("each prompt is printed with its number", re.search(r"4\W+What is an AI agent\?", c.printed))
    c.that("the longest prompt and its number of words are printed", want[2] in c.printed and re.search(r"\b8\b", c.printed))
    c.that("a missing file gives an empty list", lambda: quietly(m.load_prompts, HERE / "missing.txt")[0] == [])
    c.that("and a friendly message", lambda: quietly(m.load_prompts, HERE / "missing.txt")[1].strip())


@exercise(4, "Parsing LLM JSON replies")
def _(c):
    m = c.load("ex4.py", "parse_reply")
    c.that("a good reply becomes a dict", lambda: m.parse_reply('{"answer": "Paris", "confidence": 0.95}') == {"answer": "Paris", "confidence": 0.95})
    for what, text in (("normal text", "Sure! The answer is Paris."), ("single quotation marks", "{'answer': 'x', 'confidence': 1}"),
                       ("a missing key", '{"answer": "Jupiter"}'), ("a list", '["answer", "confidence"]'), ("a number", "5")):
        c.that(f"{what} gives None", lambda text=text: m.parse_reply(text) is None)
    c.that("the failed replies are named with their number", all(re.search(rf"\b{n}\b", c.printed) for n in (2, 3, 5, 6)))
    c.that("the average confidence is right", shows(c.printed, 0.88, 0.0001), "Only the good replies count, rounded to 2 decimals.")
    import json
    try:
        saved = json.loads(c.path("parsed_replies.json").read_text(encoding="utf-8"))
    except ValueError:
        saved = {}
    c.that("parsed_replies.json has the right numbers", (saved.get("total"), saved.get("valid"), saved.get("invalid")) == (7, 3, 4))
    c.that("and the list of the answers", saved.get("answers") == ["Paris", "4", "cold"])


@exercise("bonus", "Eval pipeline with JSONL")
def _(c):
    import json
    m = c.load("bonus.py", "load_jsonl")
    test = HERE / "check_temp.jsonl"
    try:
        test.write_text('{"a": 1}\n\nbroken\n{"a": 2}\n', encoding="utf-8")
        c.that("load_jsonl returns the records and counts the broken lines", lambda: tuple(m.load_jsonl(test)) == ([{"a": 1}, {"a": 2}], 1),
               "Empty lines are skipped, but don't count as broken.")
    finally:
        test.unlink(missing_ok=True)
    c.that("eval_data.jsonl has five good lines and a broken one", len([x for x in c.path("eval_data.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]) == 6)
    report = json.loads(c.path("eval_report.json").read_text(encoding="utf-8"))
    c.that("the accuracy in total is right", math.isclose(report.get("overall_accuracy", 0), 0.6, abs_tol=0.001))
    by = report.get("by_category", {})
    c.that("the numbers per category are right", (by.get("geo", {}).get("correct"), by.get("geo", {}).get("total"),
           by.get("math", {}).get("correct"), by.get("math", {}).get("total")) == (1, 2, 2, 3))
    c.that("the accuracy per category is right", math.isclose(by.get("math", {}).get("accuracy", 0), 2 / 3, abs_tol=0.01))
    c.that("the failed questions are listed", report.get("failures") == ["Capital of Japan?", "3 * 3?"])
    c.that("the broken line is reported", report.get("skipped_bad_lines") == 1)


if __name__ == "__main__":
    main()
