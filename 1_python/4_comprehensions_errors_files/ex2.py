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

# ---- Solution ----

# ----- Part A -----
def to_int(value: str) -> int | None:
    """Convert text to an int, or return None if it isn't a whole number."""
    try:
        return int(value)          # int() ignores surrounding spaces: "  300 " -> 300
    except ValueError:             # "abc", "" and "12.5" all raise ValueError
        return None


# ----- Part B -----
# Step 1: convert each value once, and sort it into good or bad.
valid = []
bad_count = 0
for raw in raw_counts:
    number = to_int(raw)
    if number is None:             # `is None`, not just `if number`: 0 is a valid count but falsy
        bad_count += 1
    else:
        valid.append(number)

# Step 2: report. "Total" means the sum of the values, not how many there are.
print(f"Valid counts   : {valid}")
print(f"Bad values     : {bad_count}")
print(f"Total of valid : {sum(valid)}")


# ----- Part C -----
def safe_average(numbers: list[int]) -> float:
    """Average of the numbers, or 0.0 for an empty list."""
    try:
        return sum(numbers) / len(numbers)
    except ZeroDivisionError:      # len([]) is 0
        return 0.0


print(f"Average of valid : {safe_average(valid):.1f}")
print(f"Average of []    : {safe_average([])}")


# ----- Part D -----
def check_tokens(n: int) -> int:
    """Return n, or raise ValueError if it isn't positive."""
    if n <= 0:
        raise ValueError("tokens must be positive")
    return n


print(f"check_tokens(500) -> {check_tokens(500)}")
try:
    check_tokens(-3)
except ValueError as e:
    print(f"check_tokens(-3)  -> error: {e}")


# ----- Part E -----
# assert stops the program with AssertionError if the condition is False.
assert to_int("42") == 42
assert to_int("abc") is None       # compare with None using `is`
print("all checks passed")
