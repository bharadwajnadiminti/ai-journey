# 7: Good commits and code review

**[Topic 3: Working like a team](../README.md#topic-3-working-like-a-team)** · **Sub-topic 7 of 8** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [6: Merge conflicts and rebase](../topic_02_branches_and_github/06_conflicts_and_rebase.md) · **Next:** [8: Working with coding agents](08_coding_agents.md)

---

## Overview

Git stores what you give it. Whether the history helps anybody later depends on how you cut your commits and what you write in the messages. The same is true of reviews: they can find mistakes and spread knowledge, or they can be a click on a button.

**After this sub-topic you can**

- divide work into commits that make sense on their own
- write messages that still help in a year
- review code in a sensible order
- write comments that are clear and friendly
- review a change to a prompt, a model or a dataset

**Why an AI Engineer needs it:** much of what happens in AI projects can't be seen in the code. Why temperature 0.2? Why this model and not the cheaper one? Commit messages and reviews are the places where these reasons are written down.

## 1. One commit, one reason

A commit should do one thing, and the project should work before and after it. A simple test: can you describe it without the word "and"?

| Mixed | Better |
|---|---|
| "Add reranker and fix typo and update packages" | Three commits |
| "Work in progress" | A commit when one step is finished |
| "Fix" | "Fix empty answers when the search finds nothing" |

This has practical consequences:

- **Taking back:** `git revert` works on whole commits. If the packages were updated in the same commit as the reranker, you can't get rid of one without the other.
- **Searching for a mistake:** `git bisect` finds the commit in which a problem appeared by testing the one in the middle again and again. With 100 commits, seven tests are enough. If the commit it finds contains 40 lines, you soon have the cause. With 2,000 lines, you've gained nothing.
- **Reviewing:** a small change with one purpose can be read in ten minutes.

Changing how the code looks (formatting, renaming, moving) and changing what it does should always be separate commits. Otherwise, the one important line hides among 300 unimportant ones.

## 2. The message

The first line says **what the commit does**, in up to about 60 characters. Below it, after an empty line, there's room for the **why**:

```text
Limit retrieved chunks to 5

With 10 chunks, the model often used facts from the last ones, which
rarely fit the question. On 60 test questions, faithfulness rose from
0.81 to 0.90, and the cost per answer fell by 35%.

Tried 3 as well: recall was too low for questions about two documents.
```

The change itself is one number, which anybody can see in the code. What nobody can see is the reason, the measurement and the attempt that failed. That's exactly what belongs in the message.

Write the first line as an instruction: "Add", "Fix", "Remove". Read it as the end of the sentence "If you apply this commit, it will ...".

Many teams put a fixed word in front, following the **Conventional Commits** convention:

| Prefix | Meaning |
|---|---|
| `feat:` | A new feature |
| `fix:` | A correction |
| `refactor:` | The code changes, the behaviour doesn't |
| `docs:`, `test:`, `chore:` | Documentation, tests, maintenance |

Programs can read these prefixes and create a list of changes for a release from them. If the team doesn't use them, you don't need them. Follow the style that's already in `git log`.

## 3. Reviewing: from large to small

Many people begin with line 1 and comment on variable names. Then they're tired when they get to the important question. This order works better:

```mermaid
flowchart TD
    A["1. Why?<br/>Is the problem clear, and is this the right solution?"] --> B["2. Does it work?<br/>Tests, evals, special cases"]
    B --> C["3. Is it safe?<br/>Input, rights, secrets, cost"]
    C --> D["4. Is it understandable?<br/>Structure, names, comments"]
    D --> E["5. Formatting<br/>Leave this to a tool"]
```

**How to read this diagram**

Read it from top to bottom. The important questions come first, and the small things last.

1. **Why?** Is the problem clear, and is this the right solution for it? If the answer is no, you don't need to read any further, and you save both of you time.
2. **Does it work?** Are there tests and evals? What happens with an empty question or a very long document?
3. **Is it safe?** Is input checked, are there any keys in the code, could the cost explode?
4. **Is it understandable?** Will somebody who has never seen it know in half a year what it does?
5. **Formatting:** spaces and quotes. Leave this to a tool such as Ruff.

Beginners often start at the bottom, because it's easy. Then there are ten comments about spaces, and nobody has noticed that the prompt contains a customer's name.

While you read, ask yourself: what happens with an empty list? With a very long text? If the network fails in the middle? If two users do this at the same time?

Everything that a tool can check shouldn't be discussed by people. Ruff formats the code and finds simple mistakes, mypy checks the types, and pytest runs the tests. That leaves the review for questions that need thought.

## 4. Comments that help

| Unhelpful | Helpful |
|---|---|
| "This is wrong." | "If `chunks` is empty, `chunks[0]` crashes here. That happens when the filter removes everything. Return an empty answer?" |
| "Why like this?" | "I'd have expected the timeout in the settings, so that it can be changed without a release. Is there a reason to have it here?" |
| "Please rename." | "Small thing, up to you: `docs` could be `ranked_chunks`, because they're already sorted." |

Three habits make it easier for both sides:

- Say how important something is. Many teams write **"blocking"** for things that must change, and **"nit"** for small things that the author may ignore.
- Ask when you don't understand something. If you don't understand the code, the next person won't either. Often the answer belongs as a comment in the code and not in the review.
- Also say what's good. "Nice idea to test the prompt with an empty context" costs nothing, and it shows others what to imitate.

As an author, you help most by **reading your own change first**. Open the pull request, go through every line and comment on places where questions are to be expected. You'll find about half of the mistakes yourself.

## 5. Reviewing prompts, models and data

For these changes, reading isn't enough. Small differences in the text have effects that nobody can predict. So there are questions that you should ask every time:

**A prompt was changed**

- Which outputs were bad before? Can I see two examples?
- What do the numbers say on the evaluation set, before and after? How many cases are there?
- Does the new instruction contradict an old one?
- Is the prompt longer? With a million calls per month, 200 additional tokens per call are 200 million tokens.

**A model was changed**

- Was only the name replaced, or were the prompts tested again? A prompt that was optimised for one model often works less well on another.
- Are the limits the same: context size, output length, supported functions?
- What do cost and waiting time look like? Not the average alone, but also the slowest 5 percent.
- How do we get back if it goes wrong?

**A dataset was changed**

- Where do the new cases come from? Do they contain personal data?
- Can old and new results still be compared? When the questions change, the old percentage no longer means the same.

## 6. git bisect: finding the guilty commit

On Monday, all 50 test questions about dates were right, and today three are wrong. In between are 60 commits. Instead of looking through them, you let Git divide the range in half:

| Step | Command | What happens |
|---|---|---|
| 1 | `git bisect start` | The search begins |
| 2 | `git bisect bad` | You say that the current state is bad |
| 3 | `git bisect good v1.4` | You say that this version was still good. Git switches to the commit in the middle |
| 4 | `python run_evals.py --only dates` | You test this commit |
| 5 | `git bisect good` or `git bisect bad` | You tell Git the result. It chooses the next commit and asks again, about six times |
| 6 | `git bisect reset` | You go back to the normal state |

If there's a program that tests the state by itself, Git does it all alone: `git bisect run python check_dates.py`. Here the exit code decides: 0 means good, anything else means bad ([exit codes](../topic_01_command_line_and_git_basics/01_command_line_basics.md#7-did-it-work-exit-codes)). With LLMs, use a test that gives stable results, for example three runs with the same questions, or this search will send you in the wrong direction.

```text
60 commits, one of them is guilty

good [ . . . . . . . . . . . . . . . ? . . . . . . . . . . . . . . ] bad      test the one in the middle
                                     [ . . . . . . . ? . . . . . . ] bad      it was good: only the right half is left
                                                     [ . . . ? . . ] bad      and so on

60 -> 30 -> 15 -> 8 -> 4 -> 2 -> 1        about 6 tests instead of 60
```

**How to read this diagram**

Each row is one test. The question mark is the commit that you're testing at the moment.

1. **At the start,** you know two things: the oldest commit was good, and the newest one is bad. The guilty one is somewhere among the 60 in between.
2. **Git takes the one in the middle.** You test it and say `good` or `bad`.
3. **It was good.** So everything to the left of it is also good, and the culprit must be on the right. Half of the commits are gone with a single test.
4. **This repeats** until one is left.

The last line shows the numbers: from 60 to 30, 15, 8, 4, 2 and 1. That's about 6 tests instead of up to 60. With 1,000 commits, it would be only 10.

For an AI application, "test" can mean running your eval set and looking at whether the score is under a limit.

## How an AI Engineer uses this

A pull request says "Switch to the smaller model for summaries. Saves 70%". The tests are green. In the review, you write:

> **Blocking:** On which texts was this compared? I ran the 20 longest tickets, and in 4 of them the number of the order is missing in the summary (examples below). Support searches for this number.
>
> **Suggestion:** We could extract the order number with a regular expression and pass it on separately. Then the small model would be good enough, and the saving would stay.
>
> **Nit:** The old model name is still in the comment in line 14.

This review doesn't simply say no. It shows a real problem with examples, offers a way in which the idea still works, and separates the important from the unimportant. A week later, the change is live, with the saving and without the mistake.

## Common mistakes

- Explaining in the message what the code already shows ("change 10 to 5"), without the reason.
- "LGTM" (looks good to me) after 30 seconds, for 500 lines.
- Demanding your own style where both ways are fine.
- Making the author wait for days. A review within one working day keeps branches short.
- Approving a prompt because it "reads better".

## Interview questions with answers

**Question 1: What makes a good pull request?**

**Answer:** It has one purpose, is small enough to be read in one go, and explains the why. It contains tests, and for AI features also numbers from the evaluation before and after. The author has read it through before others do.

**Why it matters:** The quality of reviews depends mainly on the size. With 100 lines, people find real problems. With 1,000 lines, they find spelling mistakes.

**Real example:** I split a change to our retrieval into three pull requests: a new interface without a change in behaviour, the new search behind a setting, and then the switch with the evaluation results. Each was approved on the same day.

**Follow-up:** What do you do if a reviewer and you disagree? **Answer:** I ask what risk they see, and try to turn it into something that can be measured or tested. If it's a matter of taste, I follow the convention of the team. If it stays important and unclear, a third person decides, and we write down the reason.

---

**Question 2: How do you review code that was written with the help of an AI assistant?**

**Answer:** Like any other code, but with special attention to certain things: invented functions or packages, tests that only confirm what the code does, exceptions that are caught and hidden, and more code than needed. The author has to be able to explain every line. "The assistant wrote it" isn't an answer.

**Why it matters:** Such code looks tidy and confident, even where it's wrong. The usual warning signs, such as untidy formatting, are missing.

**Real example:** A generated test replaced the function under test with a fake and then checked the fake. It was always green.

**Follow-up:** Who is responsible for a mistake in it? **Answer:** The person who submitted the change, and the team that merged it. A tool can't take responsibility.

### More questions, short answers

1. **Why separate formatting from logic?** Otherwise, the important change is lost among many unimportant lines.
2. **What's `git bisect`?** A search that finds the commit in which a problem appeared, by halving the range each time.
3. **What belongs in the body of a commit message?** The reason, the measurement, and what didn't work.
4. **What does "nit" mean in a review?** A small remark that doesn't block the change.

## Quick revision

- One commit has one reason. Formatting and logic are separate.
- First line: what it does. Body: why, with numbers.
- Review from large to small: purpose, function, safety, readability.
- Say whether something is blocking or only a suggestion.
- Prompts, models and data need evaluation results, not only reading.
- `git bisect` finds a bad commit in a few steps.

## Quick self-check

1. Improve this message: "update prompt".
2. In what order do you review?
3. A colleague changes the model, and all unit tests are green. What do you ask for?

<details>
<summary>Answers</summary>

1. For example: "Tell the assistant to ask when the order number is missing", and below it the reason and the results.
2. Why, does it work, is it safe, is it understandable, and formatting last (or not at all, because a tool does it).
3. Evaluation results before and after, cost, waiting time, and a way back. Unit tests with a fake model say nothing about the quality of the answers.

</details>

## Resources

- [How to write a Git commit message](https://cbea.ms/git-commit/): the classic article
- [Conventional Commits](https://www.conventionalcommits.org/): the prefixes explained
- [Google: code review guide](https://google.github.io/eng-practices/review/): for authors and reviewers

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Working like a team.

**Previous:** [6: Merge conflicts and rebase](../topic_02_branches_and_github/06_conflicts_and_rebase.md) · **Next:** [8: Working with coding agents](08_coding_agents.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2002_git_and_command_line/topic_03_working_like_a_team/07_commits_and_code_review.md)*
