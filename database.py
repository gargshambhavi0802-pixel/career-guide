import hmac
import hashlib
import os
import sqlite3
import json

def connect():
    db = sqlite3.connect("career.db")
    db.execute("""CREATE TABLE IF NOT EXISTS results (
        id INTEGER PRIMARY KEY,
        name TEXT, stream TEXT, interest TEXT, scores TEXT,
        created TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
    db.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        email TEXT UNIQUE, salt BLOB, password_hash BLOB)""")
    return db

def save_result(name, stream, interest, scores):
    db = connect()
    db.execute("INSERT INTO results (name, stream, interest, scores) VALUES (?, ?, ?, ?)",
               (name, stream, interest, json.dumps(scores)))
    db.commit()
    db.close()

def create_user(email, password):
    salt = os.urandom(16)
    password_hash = hashlib.scrypt(password.encode(), salt=salt, n=16384, r=8, p=1)
    db = connect()
    try:
        db.execute("INSERT INTO users (email, salt, password_hash) VALUES (?, ?, ?)",
                   (email.strip().lower(), salt, password_hash))
        db.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        db.close()

def check_user(email, password):
    db = connect()
    row = db.execute("SELECT salt, password_hash FROM users WHERE email = ?",
                     (email.strip().lower(),)).fetchone()
    db.close()
    if row is None:
        return False
    attempt = hashlib.scrypt(password.encode(), salt=row[0], n=16384, r=8, p=1)
    return hmac.compare_digest(attempt, row[1])