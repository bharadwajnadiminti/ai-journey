# 19: Debugging

**[Topic 5: Environments and debugging](../README.md#topic-5-environments-and-debugging)** · **Sub-topic 19 of 19** · [All topics](../README.md) · [Exercises for Topic 5](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [18: Environments, uv and logging](18_environments_uv_logging.md) · **Next:** [Command line basics (Git and the command line)](../../02_git_and_command_line/topic_01_command_line_and_git_basics/01_command_line_basics.md)

---

## Overview

Every program has bugs, and searching for them takes a large part of the working day. The difference between a beginner and an experienced person isn't that one of them makes no mistakes. It's that one of them searches with a method and the other one guesses.

**After this sub-topic you can**

- read a long traceback in half a minute
- stop a program and look at its values
- narrow down a bug step by step
- find the reason for a wrong answer of a RAG application

**Why an AI Engineer needs it:** with normal code, there's an error message. An AI application simply gives a wrong answer, politely and without any error. Then you have to know where to look.

## 1. Reading a long traceback

```text
Traceback (most recent call last):
  File "C:\app\src\hr_assistant\api.py", line 31, in ask
    return service.answer(question)
  File "C:\app\src\hr_assistant\service.py", line 18, in answer
    context = self.search(question)
  File "C:\app\src\hr_assistant\retrieval.py", line 44, in search
    vector = response["embedding"]
KeyError: 'embedding'
```

Three steps:

1. **Read the last line first.** It says **what** happened: the key `embedding` doesn't exist.
2. **Then go upwards to the first line that's from your own code.** With real libraries, there are often 20 lines from `site-packages` in between. They're hardly ever to blame. Here it's `retrieval.py`, line 44.
3. **Ask what you expected there.** You expected that `response` contains an embedding. So what does it contain instead? Print it. Very often, it's an error message from the service that nobody had checked for.

If it says `During handling of the above exception, another exception occurred`, there are two tracebacks. A second error happened while the first one was being handled. The original cause is the **upper** one. With `The above exception was the direct cause of...`, somebody wrote `raise ... from ...`, and the upper one is again the cause.

## 2. print, but properly

For a quick look, `print` is fine. This form saves you typing the name twice:

```python
hits = ["hr.pdf", "faq.pdf"]
best_score = 0.4567

print(f"{hits=}")                 # hits=['hr.pdf', 'faq.pdf']
print(f"{len(hits)=}")            # len(hits)=2
print(f"{best_score=:.2f}")       # best_score=0.46
```

With texts, `!r` shows what you can't see otherwise. Spaces at the end and line breaks are the reason for many bugs in prompts:

```python
answer = "Paris \n"
print(answer == "Paris")          # False
print(repr(answer))               # 'Paris \n'
```

Three habits that make it more useful: print the **type** as well if something strange happens, print the **length** of lists and texts, and remove the lines again when you've finished.

## 3. Stopping the program and looking around

`print` is fine for a quick look. But for the second question, you have to change the code and start again. With a **debugger**, you stop the program and look at everything you want.

Write this line where you want to stop:

```python
def search(question):
    response = call_embedding_service(question)
    breakpoint()                    # the program stops here
    return response["embedding"]
```

Now you can type commands in the terminal:

| Command | What it does |
|---|---|
| `p response` | Print a value |
| `pp response` | The same, nicely formatted |
| `n` (next) | Run the next line |
| `s` (step) | Go **into** the function that's called |
| `c` (continue) | Go on until the next stop |
| `l` (list) | Show the code around this place |
| `w` (where) | How did I get here? |
| `u` / `d` | One level up or down in the calls |
| `q` | Quit |

In VS Code, it's more comfortable: click to the left of a line number so that a red dot appears, and press F5. On the left, you see all the variables, and you go on with F10 (next line) and F11 (into the function).

With a right click on the red dot, you can add a condition such as `score < 0.1`. Then the program only stops in the case that interests you, and not 5,000 times.

With tests, `pytest --pdb` opens the debugger exactly at the place where a test has failed.

Remember to remove `breakpoint()` again. Ruff can find forgotten ones (rule `T100`).

## 4. A method for difficult bugs

```mermaid
flowchart TD
    A["Step 1: Reproduce it<br/>which input triggers it?"] --> B["Step 2: Make it smaller<br/>until 10 lines are left"]
    B --> C["Step 3: Have ONE guess"]
    C --> D["Step 4: Test the guess<br/>change only one thing"]
    D --> E{"Right?"}
    E -->|"no"| C
    E -->|"yes"| F["Step 5: Fix the cause,<br/>not the symptom"]
    F --> G["Step 6: Write a test that would<br/>have found the bug"]
```

**How to read this diagram**

Go through it from top to bottom. The six steps are numbered.

1. **Reproduce it:** find the input that triggers the bug every time. As long as you can't do that, you can't know later whether it's really gone.
2. **Make it smaller:** take away everything that isn't needed, until about 10 lines are left. Often you'll see the cause while doing this.
3. **Have one guess:** write it down as a sentence, such as "the list is empty because the filter is too strict".
4. **Test the guess:** change only one thing. If you change three things and the bug is gone, you don't know which of them it was.
5. **The diamond:** was the guess wrong? Then go back to step 3 with a new one. That's normal and not a failure.
6. **Fix the cause and write a test.** The test makes sure that the same bug never comes back unnoticed.

- **Halving:** if you don't know where it goes wrong, check in the middle. Is the data still right there? Then the bug is in the second half. After 10 steps, you've narrowed 1,000 lines down to one.
- **What's changed?** It worked yesterday. What's different today: code, data, library versions, settings? `git diff` often gives the answer.
- **Explain it to somebody**, even if it's only a rubber duck on your desk. While you're explaining, you notice what you had silently assumed.

## 5. An example from beginning to end

A user reports: "The average of my scores is wrong." Here's the function, and the way to the cause:

```python
def average_score(lines):
    """Average of all the scores in lines such as 'q1: 4'."""
    scores = []
    for line in lines:
        value = line.split(":")[1]
        if value.strip():
            scores.append(float(value))
    return sum(scores) / len(lines)

print(average_score(["q1: 4", "q2: ", "q3: 5"]))      # 3.0
```

**Step 1, reproduce it.** Three lines are enough, and the result is 3.0. We expected (4 + 5) / 2 = 4.5.

**Step 2, one guess.** Perhaps the empty line is counted as a zero? We look at the values in the middle: `scores` is `[4.0, 5.0]`. So the list is right, and the guess was wrong.

**Step 3, the next guess.** Then the error must be after that. Only one line is left: it divides by `len(lines)`, which is 3, and not by `len(scores)`.

**Step 4, repair it and write a test.** And because we're looking at this line anyway: what happens if there are no scores at all?

```python
def average_score(lines):
    """Average of all the scores in lines such as 'q1: 4'. None if there are none."""
    scores = [float(v) for line in lines if (v := line.split(":")[1].strip())]
    return sum(scores) / len(scores) if scores else None

assert average_score(["q1: 4", "q2: ", "q3: 5"]) == 4.5      # this test shows the reported bug
assert average_score(["q1: "]) is None                       # found on the way
print("fixed")       # fixed
```

(`v := ...` stores the value and uses it in the condition at the same time.)

Notice how looking at one value in the middle ruled out half of the function. That's the whole trick.

## 6. When the answers of an AI application are wrong

With normal code, there's an error message. With a RAG application, there's often just a bad answer. Go through it from front to back, and look at the data at each point:

| Question | If not |
|---|---|
| Is the answer in the documents at all? | Nothing will help here. The document is missing |
| Was the right passage found? | Problem with the search: chunks, embeddings, filter |
| Does it really appear in the finished prompt? | It was cut off, or there's a mistake when assembling it. **Print the complete prompt!** |
| Did the model use it? | Problem with the instructions or the model |

The third point is skipped most often. Print the exact text that's sent to the model. In surprisingly many cases, you'll see the problem straight away: an empty context, a placeholder that wasn't replaced, or half a document missing.

```mermaid
flowchart LR
    A{"in the<br/>documents?"} -->|"yes"| B{"found by<br/>the search?"} -->|"yes"| C{"in the finished<br/>prompt?"} -->|"yes"| D{"used by<br/>the model?"}
    A -->|"no"| A1["add the document"]
    B -->|"no"| B1["chunks, embeddings,<br/>filter"]
    C -->|"no"| C1["how the prompt<br/>is assembled"]
    D -->|"no"| D1["instructions<br/>or model"]
```

**How to read this diagram**

Your assistant gave a wrong answer. Before you change anything, ask these four questions from left to right.

1. **Is the right information in the documents at all?** If not, no prompt will help. Add the document.
2. **Did the search find it?** If not, look at how the text was cut into chunks, at the embeddings, and at the filter.
3. **Is it in the finished prompt?** Print the complete prompt. Sometimes the text was found, but it was cut off because the prompt was too long.
4. **Did the model use it?** Only now is it about the instructions or about the model itself.

The first "no" from the left is where you repair. Everything to the right of it is only a consequence. Many people start on the far right and change the prompt for hours, although the document was never found.

## How an AI Engineer uses this

For AI applications, it's worth building in the possibility to look inside from the start. This small function returns not only the answer but everything that led to it:

```python
def answer_with_trace(question, search, model):
    trace = {"question": question}
    trace["hits"] = search(question)
    trace["prompt"] = f"Context: {trace['hits']}\nQuestion: {question}"
    trace["answer"] = model(trace["prompt"])
    return trace["answer"], trace

def broken_search(question):
    return []                    # the index is empty, but nobody has noticed

answer, trace = answer_with_trace(
    "How many days of leave?", broken_search, lambda prompt: "You usually get 20 to 30 days."
)
print(answer)                    # You usually get 20 to 30 days.
print(trace["hits"])             # []
```

The answer sounds convincing, but the search found nothing, and the model made it up. Without the trace, you'd now be changing the prompt for an hour. With it, you see the cause at once.

Tools such as Langfuse, LangSmith or CloudWatch store such traces for every request. Look at them **before** you change anything.

## Common mistakes

- Reading a traceback from the top and giving up.
- Changing five things at once when searching for a bug.
- Fixing the symptom: a `try/except` around it, and the error is no longer visible.
- Searching in the libraries. In 99 of 100 cases, the bug is in your own code.
- Not saving the file, or running a different one. If a change has no effect at all, first check whether your code is being run.

## Interview questions with answers

**Question 1: Your RAG application gives a wrong answer. How do you find the cause?**

**Answer:** I go through the steps one at a time: is the information in the documents? Was the right passage found? Is it in the finished prompt? Did the model use it? I look at the real data at each step. After fixing it, I add the question to the evaluation set, so that the mistake doesn't come back unnoticed.

**Follow-up:** And if it only happens to some users?

**Answer:** Then I look for what's different about them: permissions that filter documents, language, a long chat history that pushes the context out. For this, I need traces with a request ID.

---

**Question 2: How do you go about it when a bug only appears in production?**

**Answer:** I look for the request in the logs, with its ID, and try to reproduce it with the same input. Then I compare what's different: version, data, settings, amount. I repair it only when I can explain the cause.

**Why it matters:** Changing something on suspicion, without understanding it, often only hides the bug.

**Real example:** An error appeared only for one customer. The log showed that their documents contained Hindi text, and a file was opened without `encoding="utf-8"`. With this one document, it could be reproduced immediately.

**Follow-up:** What if you can't reproduce it? **Answer:** Add logs at the places in question, and wait for the next time. And narrow down what the cases have in common.

---

**Question 3: What do you do when you see a traceback with 40 lines?**

**Answer:** I read the last line, which says what happened. Then I go up to the first line from our own code, which says where. Then I ask what I expected there and look at the real value.

**Why it matters:** Most of the lines come from libraries and only distract.

**Real example:** `KeyError: 'choices'` in a client looks like a problem with the library. In fact, the response contained an error message from the provider, because the limit had been reached.

**Follow-up:** What does "The above exception was the direct cause of" mean? **Answer:** The code turned one error into another with `raise ... from`. The original cause is the upper one.

## Quick revision

| Situation | First step |
|---|---|
| Traceback | Read the last line, then your own first line above it |
| Wrong result without an error | Look at a value in the middle |
| It worked yesterday | `git diff`: what has changed? |
| Bad answer of an AI application | Print the hits and the complete prompt |
| A failed test | `pytest --lf --pdb` |

In the debugger: `n` next line, `s` into the function, `p x` show a value, `c` continue, `q` quit.

## Quick self-check

1. Which line of a traceback do you read first?
2. Your RAG answer is wrong. What do people most often forget to look at?
3. What does `print(f"{x=}")` show?
4. You change the code, and nothing changes in the output. What do you check?

<details>
<summary>Answers</summary>

1. The last one. It says what happened.
2. The complete prompt that was really sent to the model.
3. The name and the value, for example `x=5`.
4. Whether the file was saved, and whether it's really this file that's running.

</details>

## Resources

- [pdb: the Python debugger](https://docs.python.org/3/library/pdb.html): all the commands
- [VS Code: debugging Python](https://code.visualstudio.com/docs/python/debugging): breakpoints and conditions in the editor
- [traceback](https://docs.python.org/3/library/traceback.html): how the messages are built

---

**Practise:** [the exercises for Topic 5](exercises/tasks.md) cover all the sub-topics of Environments and debugging.

**Previous:** [18: Environments, uv and logging](18_environments_uv_logging.md) · **Next:** [Command line basics (Git and the command line)](../../02_git_and_command_line/topic_01_command_line_and_git_basics/01_command_line_basics.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2001_python_basics/topic_05_environments_and_debugging/19_debugging.md)*
