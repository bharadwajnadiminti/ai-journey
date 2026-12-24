# Topic 32 - Exercise 2: Prime numbers with processes
#
# What to do:
#   1. Count the prime numbers below 200,000 in one process.
#   2. Split the range into 4 parts and count with ProcessPoolExecutor.
#   3. Both must give the same result. Print both times.
#   4. The four parts don't take equally long. Explain why, and find a fairer way to split.
#
# Hints:
#   - The function has to be at the top level of the file, and the start has to be under if __name__ == "__main__".
#   - Large numbers need more divisions than small ones.
#
# You're done when:
#   - Both ways find 17,984 prime numbers.

def count_primes(start, end):
    """Count the prime numbers from start up to, but not including, end."""
    count = 0
    for n in range(max(start, 2), end):
        if all(n % d for d in range(2, int(n ** 0.5) + 1)):
            count += 1
    return count

# Write your code below
