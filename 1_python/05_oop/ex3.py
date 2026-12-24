# Lesson 5 - Ex 3: Document dataclass (dataclasses, default_factory, __post_init__, asdict)
#
#   @dataclass
#   class Document:
#       doc_id: str
#       source: str
#       text: str
#       tags: list[str]  -> default: a NEW empty list for each document
#
#   __post_init__: strip the text; raise ValueError if it's empty after stripping.
#   word_count(self) -> number of words in text
#   has_tag(self, tag) -> True/False (case-insensitive)
#
# Then:
#   1. Build a list of Document objects from `raw_docs` below. One of them has empty
#      text: catch its ValueError, print a message, and skip it.
#   2. Add the tag "important" to the FIRST document only. Print the tags of the first
#      two documents to prove they don't share one list.
#   3. Using comprehensions:
#        - hr_docs: documents whose source is "hr_policy.pdf"
#        - word_counts: dict {doc_id: word_count}
#   4. Save all valid documents to "documents.json" as a list of dicts (asdict), indent=2.
#   5. Load the file back and rebuild Document objects with Document(**data).
#      Print how many were loaded and whether the first loaded one == the original first one.
#
# Hints:
#   - from dataclasses import dataclass, field, asdict
#   - tags: list[str] = field(default_factory=list)
#   - Dataclasses give you == for free.

raw_docs = [
    {"doc_id": "d1", "source": "hr_policy.pdf", "text": "  Employees get 24 days of paid leave.  "},
    {"doc_id": "d2", "source": "it_guide.pdf", "text": "Use the VPN when working remotely."},
    {"doc_id": "d3", "source": "hr_policy.pdf", "text": "   "},
    {"doc_id": "d4", "source": "hr_policy.pdf", "text": "Notice period is 60 days.", "tags": ["exit"]},
]

# Write your code below

