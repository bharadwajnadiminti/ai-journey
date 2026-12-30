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


@exercise(1, "Words with the same letters")
def _(c):
    group = c.load("ex1.py", "group_words").group_words
    tidy = lambda groups: sorted(sorted(g) for g in groups)
    c.that("the example of the task", lambda: tidy(group(["eat", "tea", "tan"])) == [["eat", "tea"], ["tan"]])
    c.that("an empty list", lambda: list(group([])) == [])
    c.that("the same word twice stays twice", lambda: tidy(group(["ab", "ba", "ab"])) == [["ab", "ab", "ba"]])
    c.that("words with the same letters in different numbers don't belong together", lambda: tidy(group(["aab", "abb"])) == [["aab"], ["abb"]])
    c.that("an empty word is a word too", lambda: tidy(group(["", "a", ""])) == [["", ""], ["a"]])
    words = ["".join(random.Random(n).choices("abcdefgh", k=8)) for n in range(20_000)]
    start = time.perf_counter()
    c.that("20,000 words are grouped in under a second", lambda: (group(words), time.perf_counter() - start)[1] < 1, "Do you compare each word with every other one?")
    c.look("Are the time and the memory in a comment?")


@exercise(2, "Merge time ranges")
def _(c):
    merge = c.load("ex2.py", "merge_ranges").merge_ranges
    for what, ranges, want in (
        ("the example of the task", [[1, 3], [2, 6], [8, 10]], [[1, 6], [8, 10]]),
        ("one range inside another", [[5, 6], [1, 9]], [[1, 9]]),
        ("ranges that only touch", [[1, 3], [3, 5]], [[1, 5]]),
        ("an unsorted input", [[8, 9], [1, 2], [2, 4]], [[1, 4], [8, 9]]),
        ("a single range", [[4, 4]], [[4, 4]]),
        ("no range at all", [], []),
    ):
        c.that(what, lambda ranges=ranges, want=want: [list(r) for r in merge([list(r) for r in ranges])] == want)
    given = [[5, 6], [1, 9], [2, 3]]
    c.that("the input isn't changed", lambda: (merge(given), given == [[5, 6], [1, 9], [2, 3]])[1], "The inner lists count as well.")
    c.look("Can you say why it's O(n log n)?")


@exercise(3, "Trim a chat history")
def _(c):
    trim = c.load("ex3.py", "trim").trim
    chat = [{"role": "system", "content": "Be brief."}, {"role": "user", "content": "x" * 40},
            {"role": "assistant", "content": "Hello!"}, {"role": "user", "content": "Thanks"}]
    c.that("with 7 tokens, three messages are left", lambda: trim(chat, 7) == [chat[0], chat[2], chat[3]])
    c.that("with 6 tokens, the oldest answer goes too", lambda: trim(chat, 6) == [chat[0], chat[3]])
    c.that("with enough space, everything stays in order", lambda: trim(chat, 100) == chat)
    c.that("it stops at the first message that doesn't fit", lambda: trim([chat[0], chat[3], chat[1], chat[2]], 7) == [chat[0], chat[2]],
           "A chat with a gap in the middle would confuse the model.")
    copy = [dict(x) for x in chat]
    c.that("the input isn't changed", lambda: (trim(chat, 6), chat == copy)[1])
    c.that("the docstring says what happens if the system message is too long", trim.__doc__ and "system" in trim.__doc__.lower())


@exercise(4, "Flatten a nested dict")
def _(c):
    m = c.load("ex4.py", "flatten")
    for what, data, want in (
        ("one level", {"a": {"b": 1}}, {"a.b": 1}),
        ("three levels, and a list that stays", {"a": {"b": {"c": 2}}, "d": [1, 2]}, {"a.b.c": 2, "d": [1, 2]}),
        ("an empty dict", {}, {}),
        ("an empty dict inside stays", {"a": {}, "b": {"c": {}}}, {"a": {}, "b.c": {}}),
        ("None is a value like any other", {"a": {"b": None}}, {"a.b": None}),
    ):
        c.that(what, lambda data=data, want=want: m.flatten(data) == want)
    data = {"a": {"b": {"c": 1, "d": [2]}, "e": {}}, "f": 0}
    c.that("unflatten is the way back", lambda: m.unflatten(m.flatten(data)) == data)
    c.that("the input isn't changed", lambda: (m.flatten(data), data == {"a": {"b": {"c": 1, "d": [2]}, "e": {}}, "f": 0})[1])


@exercise("bonus", "Count valid lines")
def _(c):
    import tracemalloc
    count = c.load("bonus.py", "count_lines").count_lines
    file = HERE / "check_temp.jsonl"
    try:
        file.write_text('{"a": 1}\n\nbroken\n[1]\n{"a": \n' + "x\n" * 5, encoding="utf-8")
        c.that("valid and broken lines are counted", lambda: tuple(count(file))[:2] == (2, 7), "Empty lines count as neither.")
        c.that("the numbers of the first 5 broken lines are returned", lambda: list(tuple(count(file))[2]) == [3, 5, 6, 7, 8])
        file.write_text('{"text": "hello"}\n' * 100_000, encoding="utf-8")
        tracemalloc.start()
        c.that("a file with 100,000 lines is counted", lambda: tuple(count(file))[:2] == (100_000, 0))
        c.that("the memory needed stays below 1 MB", tracemalloc.get_traced_memory()[1] < 1_000_000, "Do you load the whole file at once?")
    finally:
        file.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
