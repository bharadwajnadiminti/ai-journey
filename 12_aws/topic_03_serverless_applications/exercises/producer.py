# Topic 3 - Exercise 3: A queue that forgives mistakes
#
# 1. SQS, Lambda with a maximum concurrency of 5, a dead-letter queue after 3 attempts.
# 2. Partial failures: 1 bad message in a batch of 10 must not repeat the 9 good ones.
# 3. Build in mistakes: 5% throttled, 1% permanently broken, 1% take longer than the timeout.
# 4. The visibility timeout: what happens if it's too short? Show it.
# 5. An alarm for the dead-letter queue, and a way of processing repaired messages again.
# 6. In ex3.md: how does EventBridge fit in here, and when would you use SNS?

# Write your code below
