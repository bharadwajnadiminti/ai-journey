# Topic 25 - Exercise 1: Settings and logging (os.environ, levels, logger.exception)
#
# The code below works, but it uses print for everything and has the key in the code.
# Rewrite it.
#
# 1. load_settings() -> dict
#      Reads LLM_API_KEY (required) and LLM_MODEL (default "small") from the environment.
#      If the key is missing, raise a RuntimeError with a message that says which variable
#      is missing and how to set it.
#
# 2. Set up logging ONCE, with time, level and name. Create a logger for this file.
#
# 3. process(replies)
#      Turns each reply into a float. Choose the right level for each case:
#        - DEBUG    for every single value
#        - WARNING  for an empty reply, which is skipped
#        - ERROR    for text that isn't a number, with the traceback (logger.exception)
#        - INFO     at the end:  "5 replies: 3 ok, 1 empty, 1 broken"
#      Returns the list of valid scores.
#
# Then:
#   1. Run it with level INFO, then with DEBUG. Write in a comment what's different.
#   2. Show that the API key never appears in any log line, but its LENGTH may.
#   3. Remove the key from the environment and show the error from load_settings.
#
# Hints:
#   - Set a test value with os.environ["LLM_API_KEY"] = "test-123", and remove it again
#     with os.environ.pop("LLM_API_KEY").
#   - logger.exception only makes sense inside an except block.

replies = ["4.5", "", "3", "excellent", " 5 "]

API_KEY = "sk-my-secret-key"      # <- this must go


def process_old(replies):
    print("starting with key", API_KEY)
    scores = []
    for reply in replies:
        print("reply:", reply)
        if reply:
            try:
                scores.append(float(reply))
            except ValueError:
                print("error")
    print("done")
    return scores


# Write your code below

