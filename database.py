import sqlite3
import json

def connect():
    db = sqlite3.connect("career.db")
    db.execute("""CREATE TABLE IF NOT EXISTS results (
        id INTEGER PRIMARY KEY,
        name TEXT, stream TEXT, interest TEXT, scores TEXT,
        created TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
    return db

def save_result(name, stream, interest, scores):
    db = connect()
    db.execute("INSERT INTO results (name, stream, interest, scores) VALUES (?, ?, ?, ?)",
               (name, stream, interest, json.dumps(scores)))
    db.commit()
    db.close()