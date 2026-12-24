# Topic 33 - Exercise 4: Who's holding on?
#
# What to do:
#   1. In the code below, the documents are deleted, but the memory isn't freed. Show this with sys.getrefcount or a weakref.
#   2. Find the two places that still refer to the documents.
#   3. Repair both.
#   4. Show that the objects are really gone.
#
# Hints:
#   - weakref.ref(obj)() returns None when the object no longer exists.
#   - A bound method such as doc.show also refers to its object.
#
# You're done when:
#   - The weak reference returns None after del.

class Document:
    history = []

    def __init__(self, name):
        self.name = name
        self.data = "x" * 1_000_000
        Document.history.append(self)

    def show(self):
        return self.name


callbacks = []
doc = Document("hr.pdf")
callbacks.append(doc.show)
del doc

# Write your code below
