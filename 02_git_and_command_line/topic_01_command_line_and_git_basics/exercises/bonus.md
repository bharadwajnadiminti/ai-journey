# Topic 1 - Bonus: A check before every commit

This is your answer file. It's empty on purpose: read the [task, the hints and the expected result](tasks.md#bonus-a-check-before-every-commit), do the work, and write what you did and found out below.

```text
Git can run a program before each commit. This is called a hook. If the program ends with an
exit code other than 0, there's no commit.

1. Copy ex4.py into the prompt-lab repository as tools/find_secrets.py.
2. Create the file .git/hooks/pre-commit with this content:
       #!/bin/sh
       python tools/find_secrets.py .
3. Try to commit a file with a made-up key. The commit has to be refused.
4. Remove the key and commit again.
5. A colleague downloads your repository. Do they have the hook as well? Find out why (not).
6. Look at the tool "pre-commit" (pre-commit.com). What does it solve that your hook doesn't?

Write down your commands, the refused commit, and your answers to 5 and 6.
```

## My notes
