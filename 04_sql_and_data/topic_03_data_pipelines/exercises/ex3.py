# Topic 3 - Exercise 3: Survive a crash
#
# 1. fake_api(since, page) returns 5,000 made-up articles in pages of 200, sorted by updated_at.
#    With a probability of 5 percent, it raises a ConnectionError.
# 2. run_pipeline(conn):
#      - reads the watermark, asks for changes since then with 10 minutes of overlap
#      - loads each page in one transaction
#      - repeats a failed page up to 3 times, with a growing pause
#      - stores the watermark
# 3. When exactly may you store the watermark? Think of two possibilities, and give reasons for your
#    choice in a comment.
# 4. Let the pipeline crash on purpose after page 9, and start it again. In the end, there have to be
#    exactly 5,000 articles.
# 5. Two people start the pipeline at the same time. Make sure that only one of them works.

# Write your code below
