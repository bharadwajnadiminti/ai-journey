# Lesson 4 - Ex 2: Surviving bad data (exceptions)
#
# Token counts arrived from a log file as strings, and some are broken.
#
# Part A
#   Write  to_int(value)  that returns int(value), or None if it can't be converted.
#   Catch ONLY the exception int() raises for bad text (which one is it?).
#
# Part B
#   Loop over raw_counts. Keep the good numbers in a list called `valid`, and
#   count how many were bad. Then print: valid list, bad count, total of valid.
#
# Part C
#   Write  safe_average(numbers)  that returns the average, or 0.0 for an empty
#   list. Use try/except ZeroDivisionError (not an if) so you practise it.
#   Test it on `valid` and on [].
#
# Part D
#   Write  check_tokens(n)  that raises ValueError("tokens must be positive")
#   when n <= 0, otherwise returns n. Call it with 500 and with -3, catching the
#   error for -3 and printing its message with  except ValueError as e:
#
# Part E (assert)
#   Add two asserts at the bottom that check to_int("42") == 42 and
#   to_int("abc") is None. If they pass, print "all checks passed".
#
# Hints:
#   - int("abc") raises ValueError. int(None) raises TypeError (not needed here).
#   - Keep the try block small: only the line that can fail.

raw_counts = ["1200", "850", "abc", "4000", "", "  300 ", "12.5", "2500"]

# Write your code below

