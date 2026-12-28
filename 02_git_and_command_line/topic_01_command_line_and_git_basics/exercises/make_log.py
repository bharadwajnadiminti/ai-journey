# Topic 1 - Exercise 1: Investigate a log file

import random

random.seed(4)
kinds = ["RateLimitError"] * 5 + ["TimeoutError"] * 3 + ["ValidationError"]
users = ["asha", "ben", "chen", "dana"]
with open("app.log", "w", encoding="utf-8") as file:
    for number in range(400):
        time = f"2026-05-04T{8 + number // 60:02d}:{number % 60:02d}:00"
        user = random.choice(users)
        if random.random() < 0.12:
            file.write(f"{time} ERROR {random.choice(kinds)} user={user}\n")
        else:
            file.write(f"{time} INFO answered user={user} duration_ms={random.randint(300, 4000)}\n")
print("app.log written")

# Write your code below
