from fastapi import FastAPI
import sqlite3
from pydantic import BaseModel
from fastapi import HTTPException

app = FastAPI()

conn = sqlite3.connect("glossary.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS terms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    term TEXT UNIQUE,
    description TEXT
)
""")
conn.commit()


class Term(BaseModel):
    term: str
    description: str


@app.post("/terms")
def add_term(term: Term):
    try:
        cursor.execute(
            "INSERT INTO terms (term, description) VALUES (?, ?)",
            (term.term, term.description)
        )
        conn.commit()
        return {"message": "Term added"}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Term already exists")


@app.get("/terms")
def get_terms():
    cursor.execute("SELECT term, description FROM terms")
    return cursor.fetchall()


@app.get("/terms/{term_name}")
def get_term(term_name: str):
    cursor.execute("SELECT term, description FROM terms WHERE term = ?", (term_name,))
    result = cursor.fetchone()
    if result is None:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Term not found")
    return result


@app.put("/terms/{term_name}")
def update_term(term_name: str, data: Term):
    cursor.execute("UPDATE terms SET description = ? WHERE term = ?",(data.description, term_name))
    conn.commit()
    if cursor.rowcount == 0:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Term not found")
    return {"message": "Term updated"}


@app.delete("/terms/{term_name}")
def delete_term(term_name: str):
    cursor.execute("DELETE FROM terms WHERE term = ?", (term_name,))
    conn.commit()
    if cursor.rowcount == 0:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Term not found")
    return {"message": "Term deleted"}


@app.get("/")
def root():
    return {"message": "Привет, я работаю"}