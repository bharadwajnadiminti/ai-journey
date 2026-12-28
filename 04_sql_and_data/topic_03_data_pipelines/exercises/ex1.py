# Topic 3 - Exercise 1: Clean and reject
#
# 1. clean(raw) -> Article    (a frozen dataclass: source_id, title, body, language, updated_at)
#      - removes HTML tags and unnecessary spaces
#      - turns &amp; and similar into normal characters
#      - language: only "en", "de" or "hi", otherwise ValueError
#      - updated_at with a time zone; if it's missing, assume UTC
#      - fewer than 20 characters in the body: ValueError
# 2. transform(rows) -> (articles, rejected)
#      rejected contains the id and a readable reason. No row may disappear without a trace.
# 3. Test it with pytest: at least 8 cases, among them missing fields and text that only consists of
#    HTML.
# 4. At the end, print a summary: "7 rows: 4 good, 3 rejected".

RAW = [
    {"id": 1, "title": " Leave ", "body": "<p>Employees get <b>24 days</b> of leave &amp; one extra day.</p>", "language": "en", "updated_at": "2026-05-03T10:00:00+05:30"},
    {"id": 2, "title": "Empty", "body": "<div><br/></div>", "language": "en", "updated_at": "2026-05-03T10:00:00Z"},
    {"id": 3, "title": "VPN", "body": "Install the new client before you connect.", "language": "fr", "updated_at": "2026-05-04"},
    {"id": 4, "title": "Reisekosten", "body": "Belege innerhalb von 30 Tagen einreichen.", "language": "de", "updated_at": "2026-05-04T08:00:00"},
    {"title": "No id", "body": "This one has no id, but a long enough text.", "language": "en", "updated_at": "2026-05-04T08:00:00Z"},
    {"id": 6, "title": "Password", "body": "Reset   your password\n\nin the portal, not by email.", "language": "en", "updated_at": "2026-05-05T08:00:00Z"},
    {"id": 1, "title": "Leave", "body": "Employees get 26 days of leave from June on.", "language": "en", "updated_at": "2026-05-06T10:00:00+05:30"},
]

# Write your code below
