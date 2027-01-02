import json
from database import connect

def open_db():
    db = connect()
    db.execute("CREATE TABLE IF NOT EXISTS subjects (email TEXT PRIMARY KEY, list TEXT)")
    db.execute("CREATE TABLE IF NOT EXISTS pictures (email TEXT PRIMARY KEY, type TEXT, data BLOB)")
    return db

def run(sql, values):
    db = open_db()
    row = db.execute(sql, values).fetchone()
    db.commit()
    db.close()
    return row

def save_subjects(email, subjects):
    run("INSERT OR REPLACE INTO subjects VALUES (?, ?)", (email, json.dumps(subjects)))

def get_subjects(email):
    row = run("SELECT list FROM subjects WHERE email = ?", (email,))
    return json.loads(row[0]) if row else []

def save_picture(email, kind, data):
    run("INSERT OR REPLACE INTO pictures VALUES (?, ?, ?)", (email, kind, data))

def get_picture(email):
    return run("SELECT type, data FROM pictures WHERE email = ?", (email,))