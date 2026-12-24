# Topic 17 - Exercise 3: Which kind of method?
#
# What to do:
#   1. In the class below, all the methods are normal methods. Decide for each one: normal, class method or static method.
#   2. Rewrite the class.
#   3. Write one sentence per method that gives the reason.
#   4. Call each method in the way that suits it, with the class or with an object.
#
# Hints:
#   - Does the method use self at all? Does it create an object?
#
# You're done when:
#   - One normal method, one class method, one static method and one class method that changes a class attribute.

class Document:
    total_created = 0

    def __init__(self, title, text):
        self.title = title
        self.text = text
        Document.total_created += 1

    def word_count(self):
        return len(self.text.split())

    def from_line(self, line):
        title, text = line.split("|", 1)
        return Document(title.strip(), text.strip())

    def is_supported(self, file_name):
        return file_name.endswith((".txt", ".md"))

    def reset_counter(self):
        Document.total_created = 0

# Write your code below
