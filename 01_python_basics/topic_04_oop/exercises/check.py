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


@exercise(1, "TokenBudget")
def _(c):
    Budget = c.load("ex1.py", "TokenBudget").TokenBudget

    def spent(*amounts, limit=1000):
        budget = Budget("asha", limit)
        for amount in amounts:
            budget.spend(amount)
        return budget
    c.that("a new budget knows its user and its limit, and nothing is used", lambda: (spent().user, spent().limit, spent().used) == ("asha", 1000, 0))
    c.that("two amounts add up", lambda: spent(100, 300).used == 400)
    c.that("two budgets don't influence each other", lambda: (spent(100), spent().used)[1] == 0)
    c.that("spending exactly up to the limit is allowed", lambda: spent(400, 600).used == 1000)
    c.raises("one token more is refused", ValueError, lambda: spent(400, 601))

    def after_a_refusal():
        budget = spent(450, limit=500)
        try:
            budget.spend(100)
        except ValueError:
            pass
        return budget.used == 450
    c.that("after a refusal, used is the same as before", after_a_refusal)
    c.raises("a negative amount is refused", ValueError, lambda: spent(-5))
    c.raises("a limit of 0 is refused", ValueError, Budget, "x", 0)
    c.raises("a negative limit is refused", ValueError, Budget, "x", -10)
    c.that("remaining is right", lambda: spent(400).remaining() == 600)
    c.that("percent_used is between 0 and 1", lambda: math.isclose(spent(400).percent_used(), 0.4))
    c.that("print shows the budget as in the task", lambda: str(spent(400)) == "asha: 400/1000 tokens used (40.0%)",
           "Compare it character by character.")
    c.that("both budgets of the task are printed", "400/1000" in c.printed and "450/500" in c.printed and "90.0%" in c.printed)


@exercise(2, "Document")
def _(c):
    import dataclasses
    import json
    m = c.load("ex2.py", "Document")
    Document = m.Document
    c.that("Document is a dataclass", dataclasses.is_dataclass(Document))
    c.that("the text is stripped", lambda: Document("d", "s", "  Hello you ").text == "Hello you")
    c.raises("an empty text is refused", ValueError, Document, "d", "s", "   ")

    def own_tags():
        first, second = Document("a", "s", "x"), Document("b", "s", "y")
        first.tags.append("important")
        return second.tags == []
    c.that("each document has its own list of tags", own_tags)
    c.that("word_count is right", lambda: Document("d", "s", " one two  three ").word_count() == 3)
    c.that("has_tag ignores capital letters in both directions", lambda: Document("d", "s", "x", ["Exit"]).has_tag("eXIT")
           and Document("d", "s", "x", ["exit"]).has_tag("EXIT") and not Document("d", "s", "x", ["exit"]).has_tag("ex"))
    c.that("hr_docs contains the two documents of the HR policy", [d.doc_id for d in getattr(m, "hr_docs", [])] == ["d1", "d4"])
    c.that("word_counts is right", getattr(m, "word_counts", None) == {"d1": 7, "d2": 6, "d4": 5})
    saved = json.loads(c.path("documents.json").read_text(encoding="utf-8"))
    c.that("documents.json contains the three valid documents", [d["doc_id"] for d in saved] == ["d1", "d2", "d4"])
    c.that("they can be turned into documents again", lambda: Document(**saved[2]) == Document("d4", "hr_policy.pdf", "Notice period is 60 days.", ["exit"]))
    c.that("only the first one has the tag important", [("important" in d["tags"]) for d in saved] == [True, False, False])


@exercise(3, "Swappable fake LLMs")
def _(c):
    m = c.load("ex3.py", "BaseLLM", "EchoLLM", "KeywordLLM", "PoliteLLM")
    c.that("EchoLLM answers", lambda: m.EchoLLM("e").ask("hi") == "echo: hi")
    c.that("KeywordLLM finds a keyword in any spelling", lambda: m.KeywordLLM("k", {"rag": "R"}).ask("What is RAG?") == "R")
    c.that("KeywordLLM says when it doesn't know", lambda: m.KeywordLLM("k", {"rag": "R"}).ask("What is MCP?") == "I don't know")
    c.that("PoliteLLM extends the answer of its parent", lambda: m.PoliteLLM("p").ask("hi") == "echo: hi Hope that helps!")

    def counted():
        model = m.PoliteLLM("p")
        model.ask("a"), model.ask("b")
        return model.calls == 2 and m.EchoLLM("e").calls == 0
    c.that("every model counts its own calls", counted)

    def as_text():
        model = m.EchoLLM("echo-1")
        model.ask("a"), model.ask("b")
        return repr(model) == "EchoLLM(name='echo-1', calls=2)" and repr(m.KeywordLLM("k", {})) == "KeywordLLM(name='k', calls=0)"
    c.that("the text for print is right in all classes", as_text, "It's written only once, in the base class. How do you get the name of the real class there?")
    c.raises("the base class can't answer itself", NotImplementedError, lambda: m.BaseLLM("b").ask("hi"))
    c.that("the inheritance is right", issubclass(m.PoliteLLM, m.EchoLLM) and issubclass(m.KeywordLLM, m.BaseLLM))
    c.that("only the base class contains ask", not any("ask" in vars(k) for k in (m.EchoLLM, m.KeywordLLM, m.PoliteLLM)))
    c.that("nine lines are printed, three for each model", len(re.findall(r"^.+ \| .+ -> .+$", c.printed, re.M)) == 9)


@exercise(4, "A collection of chunks")
def _(c):
    m = c.load("ex4.py", "ChunkCollection", "LogMixin", "LoggedCollection")
    C = m.ChunkCollection
    abc = lambda: C(["a", "b", "c", "d"])
    text = "RAG  adds documents to the prompt   before the model writes its answer"
    c.that("len and positions work", lambda: (len(abc()), abc()[0], abc()[-1]) == (4, "a", "d"))
    c.that("in and a for loop work", lambda: "b" in abc() and "x" not in abc() and [t for t in abc()] == ["a", "b", "c", "d"])
    c.that("a slice is a collection again", lambda: type(abc()[1:3]) is C and list(abc()[1:3]) == ["b", "c"])
    c.that("== compares the contents", lambda: abc() == abc() and abc() != C(["a"]))
    c.that("a comparison with a text is False and no error", lambda: (abc() == "text") is False)

    def added():
        one, two = C(["a"]), C(["b"])
        both = one + two
        return isinstance(both, C) and list(both) == ["a", "b"] and len(one) == len(two) == 1
    c.that("+ gives a new collection and leaves the old ones alone", added)
    c.that("clean removes additional spaces, also without an object", lambda: C.clean("  a   b ") == "a b")
    c.that("from_text cuts into the right chunks", lambda: list(C.from_text(text, 4))[0] == "RAG adds documents to" and len(C.from_text(text, 4)) == 3)
    c.that("from_text gives an object of the class on which it's called", lambda: type(m.LoggedCollection.from_text(text, 4)) is m.LoggedCollection)
    c.that("LogMixin prints the number of texts", lambda: "3" in quietly(m.LoggedCollection, ["x", "y", "z"])[1])
    c.that("LoggedCollection itself is empty", not [n for n in vars(m.LoggedCollection) if not n.startswith("__")])
    c.look("Did you write the order of the classes in a comment before you looked at __mro__?")


@exercise("bonus", "EvalRunner")
def _(c):
    import json
    m = c.load("bonus.py", "EvalCase", "EvalResult", "EvalRunner")

    class Model:
        name = "test"

        def ask(self, prompt):
            return {"q1": "It is PARIS.", "q2": "no idea"}.get(prompt, "")
        generate = ask
    runner = lambda: m.EvalRunner(Model(), [m.EvalCase("q1", "Paris"), m.EvalCase("q2", "Tokyo")])
    c.that("run gives one result per case", lambda: [r.correct for r in runner().run()] == [True, False])
    c.that("a result contains the question, the expected answer and the real one",
           lambda: (runner().run()[0].question, runner().run()[0].expected, runner().run()[0].predicted) == ("q1", "Paris", "It is PARIS."))
    c.that("accuracy is right", lambda: math.isclose(runner().accuracy(runner().run()), 0.5))
    c.that("accuracy of an empty list is 0", lambda: runner().accuracy([]) == 0.0)
    c.that("the report names the model and the failures", lambda: (runner().report()["model"], runner().report()["failures"]) == ("test", ["q2"]))
    saved = json.loads(c.path("model_comparison.json").read_text(encoding="utf-8"))
    reports = saved if isinstance(saved, list) else [v for v in saved.values() if isinstance(v, dict)] or saved.get("reports", [])
    c.that("both reports are saved, with the right accuracy", sorted(round(r["accuracy"], 2) for r in reports) == [0.33, 1.0])


if __name__ == "__main__":
    main()
