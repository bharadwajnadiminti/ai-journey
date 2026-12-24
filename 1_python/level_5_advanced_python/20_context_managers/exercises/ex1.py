# Topic 20 - Exercise 1: Context managers (with, try/finally, __enter__/__exit__)
#
# 1. step(name), written with @contextmanager
#    Prints "start: <name>" at the beginning. At the end, prints
#    "done: <name> (0.12s)" or, if there was an error, "FAILED: <name>".
#    The error must be passed on, not swallowed.
#
# 2. temporary_file(text), written with @contextmanager
#    Writes text to "temp_prompt.txt", gives the Path to the with block, and deletes the
#    file afterwards in every case.
#
# 3. class UsageMeter with __enter__ and __exit__
#    add(input_tokens, output_tokens)   adds to the totals
#    cost                               a @property: input 3.00 and output 15.00 dollars
#                                       per million tokens
#    When the with block ends, it prints the number of calls, the tokens and the cost.
#
# Then:
#   1. Use step around a short time.sleep.
#   2. Use step around code that raises a ValueError. Catch the error OUTSIDE the with block
#      and show that "FAILED" was printed first.
#   3. Use temporary_file, read the file inside the block, and show with path.exists()
#      that it's gone afterwards. Do the same with an error inside the block.
#   4. Use UsageMeter and add three calls: (1200, 300), (800, 150), (2500, 700).
#
# Hints:
#   - For "done" or "FAILED": try / except / else, with a bare `raise` in the except part.
#   - path.unlink(missing_ok=True) deletes a file and doesn't complain if it isn't there.
#   - __enter__ must return self, otherwise "as meter" is None.
#   - The cost should come out as $0.0308 when you print 4 decimal places.

# Write your code below

