import hmac
import hashlib
import os
import sqlite3
import json

def connect():
    db = sqlite3.connect("career.db")
    db.execute("""CREATE TABLE IF NOT EXISTS results (
        id INTEGER PRIMARY KEY,
        email TEXT, name TEXT, stream TEXT, interest TEXT, scores TEXT, answers TEXT,
        created TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
    db.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        email TEXT UNIQUE, salt BLOB, password_hash BLOB)""")
    db.execute("""CREATE TABLE IF NOT EXISTS profiles (
        email TEXT PRIMARY KEY, name TEXT, level TEXT, stream TEXT, interest TEXT)""")
    return db

def save_result(email, name, stream, interest, scores, answers):
    db = connect()
    cursor = db.execute("INSERT INTO results (email, name, stream, interest, scores, answers) VALUES (?, ?, ?, ?, ?, ?)",
                        (email, name, stream, interest, json.dumps(scores), json.dumps(answers)))
    db.commit()
    db.close()
    return cursor.lastrowid

def get_results(email):
    db = connect()
    rows = db.execute("""SELECT id, scores, answers, datetime(created, '+5 hours', '+30 minutes')
                         FROM results WHERE email = ? ORDER BY id DESC""", (email,)).fetchall()
    db.close()
    return rows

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

def save_profile(email, name, level, stream, interest):
    db = connect()
    db.execute("INSERT OR REPLACE INTO profiles VALUES (?, ?, ?, ?, ?)",
               (email, name, level, stream, interest))
    db.commit()
    db.close()

def get_profile(email):
    db = connect()
    row = db.execute("SELECT name, level, stream, interest FROM profiles WHERE email = ?",
                     (email,)).fetchone()
    db.close()
    return row