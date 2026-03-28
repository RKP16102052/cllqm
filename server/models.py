import sqlite3
import json
from datetime import datetime

DB_PATH = 'cllqm.db'

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # пользователи
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT UNIQUE,
                  password TEXT,
                  public_key TEXT)''')
    # чаты (личные, группы, каналы)
    c.execute('''CREATE TABLE IF NOT EXISTS chats
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  type TEXT,  -- 'private', 'group', 'channel'
                  name TEXT,
                  created_at TEXT)''')
    # участники чатов
    c.execute('''CREATE TABLE IF NOT EXISTS chat_members
                 (chat_id INTEGER, user_id INTEGER,
                  role TEXT,  -- 'owner', 'admin', 'member'
                  PRIMARY KEY (chat_id, user_id))''')
    # сообщения
    c.execute('''CREATE TABLE IF NOT EXISTS messages
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  chat_id INTEGER,
                  user_id INTEGER,
                  type TEXT,   -- 'text', 'photo', 'video', 'file', 'voice'
                  content TEXT, -- для текста – сам текст, для медиа – путь к файлу
                  timestamp TEXT,
                  reply_to INTEGER DEFAULT NULL)''')
    conn.commit()
    conn.close()