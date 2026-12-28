# Topic 2 - Exercise 2: Solve a conflict

```text
1. On main, prompts/answer.md contains the sentence:
      Answer in at most three sentences.
2. Branch a: change it to
      Answer in at most three sentences and name the document you used.
3. Branch b (from the same state of main): change it to
      Answer in the language of the question, in at most three sentences.
4. Merge a into main, then b. Copy the marks into this file and explain each part.
5. First go back with git merge --abort and check with git status that everything is clean.
6. Merge again and solve the conflict. The result must contain both ideas.
7. Check with git diff --check, then commit.
8. Do the same again with rebase instead of merge: reset main to the state before step 4 (with
   the ID from git reflog), merge a, and rebase b onto main.

Then answer: during the rebase, which version was under HEAD, and why?
```

## My notes
