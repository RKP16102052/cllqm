import sqlite3
import json

DB_PATH = "colloquium.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        created_at TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS chats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        type TEXT,
        name TEXT,
        created_at TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS chat_members (
        chat_id INTEGER,
        user_id INTEGER,
        role TEXT,
        PRIMARY KEY (chat_id, user_id)
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_id INTEGER,
        user_id INTEGER,
        type TEXT,
        content TEXT,
        timestamp TEXT,
        reply_to INTEGER DEFAULT NULL
    )''')
    conn.commit()
    conn.close()

def get_user(username):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT id, username, password FROM users WHERE username = ?", (username,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None

def create_user(username, password_hash):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    from datetime import datetime
    c.execute("INSERT INTO users (username, password, created_at) VALUES (?, ?, ?)",
              (username, password_hash, datetime.utcnow().isoformat()))
    user_id = c.lastrowid
    conn.commit()
    conn.close()
    return user_id

def add_message(chat_id, user_id, msg_type, content, timestamp, reply_to=None):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO messages (chat_id, user_id, type, content, timestamp, reply_to) VALUES (?,?,?,?,?,?)",
              (chat_id, user_id, msg_type, content, timestamp, reply_to))
    msg_id = c.lastrowid
    conn.commit()
    conn.close()
    return msg_id

def get_messages(chat_id, limit=50):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT id, user_id, type, content, timestamp, reply_to FROM messages WHERE chat_id = ? ORDER BY timestamp DESC LIMIT ?",
              (chat_id, limit))
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def add_chat(chat_type, name=None):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    from datetime import datetime
    c.execute("INSERT INTO chats (type, name, created_at) VALUES (?, ?, ?)",
              (chat_type, name, datetime.utcnow().isoformat()))
    chat_id = c.lastrowid
    conn.commit()
    conn.close()
    return chat_id

def add_chat_member(chat_id, user_id, role):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO chat_members (chat_id, user_id, role) VALUES (?,?,?)",
              (chat_id, user_id, role))
    conn.commit()
    conn.close()

def get_chat_members(chat_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT user_id FROM chat_members WHERE chat_id = ?", (chat_id,))
    rows = c.fetchall()
    conn.close()
    return [r[0] for r in rows]

def get_user_chats(user_id):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('''SELECT c.id, c.type, c.name FROM chats c
                 JOIN chat_members cm ON c.id = cm.chat_id
                 WHERE cm.user_id = ?''', (user_id,))
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]