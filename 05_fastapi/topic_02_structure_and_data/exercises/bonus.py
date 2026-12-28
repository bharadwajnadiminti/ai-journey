# Topic 2 - Bonus: Find the gaps
#
# 1. Read bonus.py and list all the problems you find, with the consequence in one sentence each.
#    Think of: rights, limits, injection, connections, error messages, response models, blocking code.
# 2. Write a test for each one that shows the problem (it's red).
# 3. Repair them one by one until all tests are green.

import sqlite3
import time

from fastapi import FastAPI

app = FastAPI()
db = sqlite3.connect(":memory:", check_same_thread=False)
db.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, owner TEXT, text TEXT, api_key TEXT)")
db.execute("INSERT INTO notes VALUES (1, 'asha', 'Vector search ideas', 'sk-asha-123')")
db.execute("INSERT INTO notes VALUES (2, 'ben', 'Salary talk on Friday', 'sk-ben-456')")
db.commit()


@app.get("/notes")
def list_notes(user: str, limit: int = 1000):
    rows = db.execute(f"SELECT * FROM notes WHERE owner = '{user}' LIMIT {limit}").fetchall()
    return [{"id": r[0], "owner": r[1], "text": r[2], "api_key": r[3]} for r in rows]


@app.get("/notes/{note_id}")
def get_note(note_id: int):
    try:
        row = db.execute(f"SELECT * FROM notes WHERE id = {note_id}").fetchone()
        return {"id": row[0], "owner": row[1], "text": row[2]}
    except Exception as error:
        return {"error": str(error)}


@app.get("/notes/{note_id}/delete")
def delete_note(note_id: int):
    db.execute(f"DELETE FROM notes WHERE id = {note_id}")
    db.commit()
    return "ok"


@app.post("/notes/{note_id}/summary")
async def summarise(note_id: int):
    time.sleep(3)  # stands for a call to a model
    return {"summary": "..."}

# Write your code below
