# Topic 25 - Exercise 4: One ID for the whole request
#
# What to do:
#   1. Every log line of a request must contain the same request ID, without passing it to every function.
#   2. Handle three requests one after the other. Each one gets a new ID.
#   3. Outside a request, the ID is "-".
#
# Hints:
#   - contextvars.ContextVar("request_id", default="-") holds the value.
#   - A logging.Filter can add it to every record: record.request_id = request_id.get(), and the format uses %(request_id)s.
#
# You're done when:
#   - All the lines from search and answer show the right ID, although these functions don't know anything about it.

import logging

logger = logging.getLogger("app")


def search(question):
    logger.info("searching for %s", question)
    return ["hr.pdf"]


def answer(question):
    documents = search(question)
    logger.info("answering with %d documents", len(documents))

# Write your code below
