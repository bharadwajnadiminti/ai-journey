# Topic 10 - Bonus: A job that can be continued
#
# What to do:
#   1. Process the documents in order. After each one, add its name to the list done.
#   2. The job is interrupted at doc_3 by a ConnectionError. Print how far it got, and pass the error on.
#   3. Start the job a second time with the same list done. It must skip what's finished.
#   4. In every case, finally prints how many documents are done.
#
# Hints:
#   - Check "if name in done: continue" at the start of each round.
#   - The second time, broken_service["is_down"] is False.
#
# You're done when:
#   - The first run stops after 2 documents, the second one processes 3, and none is processed twice.

documents = ["doc_1", "doc_2", "doc_3", "doc_4", "doc_5"]
broken_service = {"is_down": True}
done = []


def process(name):
    if name == "doc_3" and broken_service["is_down"]:
        raise ConnectionError("service not reachable")
    print("processed", name)

# Write your code below
