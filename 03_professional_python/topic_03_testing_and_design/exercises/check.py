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


def pytest_run(c, test_file, **replaced):
    """Runs your tests in a temporary folder. `replaced` exchanges single functions by broken ones."""
    import shutil
    import tempfile
    if importlib.util.find_spec("pytest") is None:
        raise Stop("pytest isn't installed yet:  python -m pip install pytest")
    with tempfile.TemporaryDirectory() as folder:
        for file in HERE.glob("*.py"):
            shutil.copy(file, folder)
        for file, code in replaced.items():
            with open(Path(folder) / f"{file}.py", "a", encoding="utf-8") as module:
                module.write("\n\n" + textwrap.dedent(code))
        done = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", test_file], cwd=folder,
                              capture_output=True, text=True, encoding="utf-8", errors="replace")
    count = lambda word: sum(int(n) for n in re.findall(rf"(\d+) {word}", (done.stdout.strip().splitlines() or [""])[-1]))
    return count("passed"), count("failed") + count("error")


BUGS = {     # these are the three functions as they were given
    "normalise": """
        def normalise(text):
            return text.strip().lower().replace("  ", " ")
        """,
    "chunk_words": """
        def chunk_words(text, size, overlap=0):
            if size <= 0:
                raise ValueError("size must be positive")
            if overlap > size:
                raise ValueError("overlap must be smaller than size")
            words = text.split()
            chunks = []
            for start in range(0, len(words), size - overlap):
                chunks.append(" ".join(words[start:start + size]))
                if start + size >= len(words):
                    break
            return chunks
        """,
    "accuracy": """
        def accuracy(predictions, expected):
            right = sum(p.lower() == e.lower() for p, e in zip(predictions, expected))
            return right / len(predictions)
        """,
}


@exercise(1, "Find three bugs with tests", 120)
def _(c):
    if not [n for n in c.tree("test_ex1.py").body if isinstance(n, (ast.FunctionDef, ast.ClassDef))]:
        raise NotStarted("test_ex1.py contains no tests yet.")
    m = c.load("ex1_cleaner.py", "normalise", "chunk_words", "accuracy")
    c.that("normalise is repaired", lambda: m.normalise(" A   b\t\tc\n\nd ") == "a b c d")
    c.that("chunk_words still works", lambda: m.chunk_words("a b c d e", size=3, overlap=1) == ["a b c", "c d e"] and m.chunk_words("", 3) == [])

    def right_message():
        try:
            m.chunk_words("a b c", 2, 2)
        except ValueError as error:
            return "overlap" in str(error)
    c.that("chunk_words refuses an overlap that's as large as the size, with the right message", right_message)
    c.that("accuracy is repaired", lambda: m.accuracy([], []) == 0.0 and m.accuracy(["A", "b"], ["a", "c"]) == 0.5)
    passed, failed = pytest_run(c, "test_ex1.py")
    c.that("all your tests pass now", passed and not failed)
    for name, code in BUGS.items():
        c.that(f"your tests would find it if {name} were broken again", pytest_run(c, "test_ex1.py", ex1_cleaner=code)[1],
               "With the old version of this function, all your tests pass as well. Which case is missing?")


@exercise(2, "Checking invoices from a model")
def _(c):
    m = c.load("ex2.py", "LineItem", "Invoice", "check_replies", "extract", "replies")
    item = dict(description="GPU", quantity=2, unit_price=1.5)
    invoice = dict(number=" inv-7 ", currency="INR", items=[item], stated_total=3.0)
    c.that("total is right", lambda: m.LineItem(**item).total == 3.0)
    for what, change in (("a quantity of 0", {"quantity": 0}), ("a negative price", {"unit_price": -1}), ("an empty description", {"description": ""})):
        c.raises(f"{what} is refused", ValueError, lambda change=change: m.LineItem(**{**item, **change}))
    c.that("the number is tidied up", lambda: m.Invoice(**invoice).number == "INV-7")
    for what, change in (("a number without INV-", {"number": "104"}), ("an unknown currency", {"currency": "Rupees"}), ("an invoice without items", {"items": []})):
        c.raises(f"{what} is refused", ValueError, lambda change=change: m.Invoice(**{**invoice, **change}))
    c.that("totals_match compares the sums", lambda: m.Invoice(**invoice).totals_match() is True and m.Invoice(**{**invoice, "stated_total": 4}).totals_match() is False)
    c.that("check_replies finds two good and three bad replies", lambda: [len(x) for x in m.check_replies(m.replies)] == [2, 3])
    c.that("a problem names the reply and the field", lambda: "3" in m.check_replies(m.replies)[1][0] and "currency" in m.check_replies(m.replies)[1][0])

    class Model:
        def __init__(self, *answers):
            self.answers, self.prompts = list(answers), []

        def __call__(self, prompt):
            self.prompts.append(str(prompt))
            return self.answers.pop(0) if len(self.answers) > 1 else self.answers[0]
        generate = ask = complete = __call__
    good, bad = m.replies[0], m.replies[2]

    def corrected():
        model = Model(bad, good)
        return m.extract("text", model).number == "INV-101" and len(model.prompts) == 2 and "INR" in model.prompts[1]
    c.that("extract sends the error message back, and accepts the second answer", corrected)
    helpless = Model(bad)
    c.raises("extract gives up after the last attempt", ValueError, lambda: m.extract("text", helpless, attempts=3))
    c.that("it has tried exactly three times", len(helpless.prompts) == 3)


@exercise(3, "A robust search client")
def _(c):
    if importlib.util.find_spec("httpx") is None:
        raise Stop("httpx isn't installed yet:  python -m pip install httpx")
    import httpx
    m = c.load("ex3.py", "SearchHit", "SearchClient", "SearchError")
    seen = []

    def client(*answers):
        seen.clear()
        answers = list(answers)

        def server(request):
            seen.append(request)
            answer = answers.pop(0) if len(answers) > 1 else answers[0]
            if answer == "down":
                raise httpx.ConnectError("no connection", request=request)
            return httpx.Response(answer, json={"hits": [{"document": "a.pdf", "score": 0.9}]}) if isinstance(answer, int) else httpx.Response(200, json=answer)
        return m.SearchClient(httpx.Client(base_url="https://search.example.com", transport=httpx.MockTransport(server)), attempts=3, wait=0.01)
    c.that("a normal search returns checked hits", lambda: client(200).search("leave")[0].document == "a.pdf" and len(seen) == 1)
    c.that("the question is sent as q", lambda: (client(200).search("leave policy"), seen[0].url.params["q"] == "leave policy")[1])
    for code in (429, 500, 503):
        c.that(f"after {code}, it tries again", lambda code=code: len(client(code, code, 200).search("x")) == 1 and len(seen) == 3)
    c.that("after a network error, it tries again", lambda: len(client("down", 200).search("x")) == 1 and len(seen) == 2)
    c.raises("a 403 is an error", m.SearchError, lambda: client(403).search("x"))
    c.that("and it isn't tried again", len(seen) == 1)
    c.raises("it gives up after the last attempt", m.SearchError, lambda: client("down").search("x"))
    c.that("that was after exactly three requests", len(seen) == 3)

    def decided():
        try:
            return all(0 <= hit.score <= 1 for hit in client({"hits": [{"document": "a", "score": 7}]}).search("x"))
        except m.SearchError:
            return True
    c.that("a score of 7 never reaches the caller", decided, "Leave the hit out, or raise a SearchError. Both are good decisions, if you can explain them.")
    if (HERE / "test_ex3.py").exists():
        passed, failed = pytest_run(c, "test_ex3.py")
        c.that("test_ex3.py contains at least four tests, and they pass", passed >= 4 and not failed)
    else:
        c.that("test_ex3.py is there", False)


@exercise(4, "Clean up a grown function", 120)
def _(c):
    m = c.load("ex4.py", "check_ticket", "choose_model", "build_prompt", "calculate_cost")
    c.that("choose_model still decides in the same way", lambda: (m.choose_model("word " * 50), m.choose_model("word " * 51)) == ("small", "large"))
    c.that("build_prompt gives the same prompt as before", lambda: m.build_prompt("Hi") == "You are a support assistant. Answer politely.\n\nTicket: Hi")
    c.that("calculate_cost is the same as before", lambda: math.isclose(m.calculate_cost("small", 1_000_000), 0.5) and math.isclose(m.calculate_cost("large", 1_000_000), 5))
    c.that("check_ticket removes the spaces around the text", lambda: m.check_ticket("  My invoice ") == "My invoice")
    functions = [n for n in ast.walk(c.tree("ex4.py")) if isinstance(n, ast.FunctionDef)]
    prints = {f.name for f in functions for n in ast.walk(f) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "print"}
    c.that("only main prints", prints <= {"main"}, "These print as well: " + ", ".join(sorted(prints - {"main"})))
    c.that("no function is longer than about ten lines", all(f.end_lineno - f.lineno <= 14 for f in functions))
    if not (HERE / "test_ex4.py").exists():
        raise Stop("test_ex4.py is missing. The tests come before the clean-up.")
    passed, failed = pytest_run(c, "test_ex4.py")
    c.that("your three tests pass", passed >= 3 and not failed)
    c.look("Did the same three tests also pass before the clean-up? That's the point of this exercise.")


@exercise("bonus", "A real project with uv")
def _(c):
    code = c.path("bonus.py").read_text(encoding="utf-8").split("# Write your code below")[-1].strip()
    if not code:
        raise NotStarted("This project lives in a folder of its own. In bonus.py, write down what gave you the most trouble.")
    c.look("Do the three commands at the end of the task work in a freshly cloned folder? Then this project is finished.")


if __name__ == "__main__":
    main()
