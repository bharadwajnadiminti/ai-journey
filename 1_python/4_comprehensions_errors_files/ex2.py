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

def to_int(value):
    try:
        return int(value)
    except ValueError:
        return None

valid = [to_int(i) for i in raw_counts if to_int(i)]
print(f"Valid list : {valid}")
print(f"Bad count: {len(raw_counts) - len(valid)}")
print(f"Total of valid: {len(valid)}")

def safe_average(numbers):
    try:
        avg = sum(numbers)/len(numbers)
        return avg
    except ZeroDivisionError:
        return 0.0

print(safe_average(valid))
print(safe_average([]))

def check_tokens(n):
    if n <= 0:
        raise ValueError("tokens must be positive")
    return n

print(check_tokens(500))

try:
    check_tokens(-3)
except ValueError as e:
    print(e)

# Assertions
assert to_int("42") == 42
assert to_int("abc") == None

print("all checks passed")