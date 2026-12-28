# Topic 1 - Exercise 2: A load balancer in Python
#
# 1. backend.py: FastAPI service that answers after a random time (90% short, 10% ten times as long). Start 4 of them.
# 2. balancer.py with FastAPI and httpx: passes on requests, including streaming.
# 3. Methods: round robin, two random ones, least running requests. Can be switched over.
# 4. Health checks every 2 seconds. A backend that fails twice gets nothing more, and comes back after two successes.
# 5. If a backend dies during a request that hasn't sent anything yet, try another one, once.
# 6. load_test.py: p50, p95, p99 for each method, and the number of errors when you kill a backend in the middle.

# Write your code below
