import sqlite3

conn = sqlite3.connect("app.db", check_same_thread=False)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT,
    role TEXT,
    content TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id TEXT PRIMARY KEY
)
""")

conn.commit()


def add_user(user_id):
    cur.execute("INSERT OR IGNORE INTO users VALUES (?)", (user_id,))
    conn.commit()


def save(user_id, role, content):
    cur.execute(
        "INSERT INTO messages (user_id, role, content) VALUES (?,?,?)",
        (user_id, role, content)
    )
    conn.commit()


def history(user_id):
    cur.execute(
        "SELECT role, content FROM messages WHERE user_id=?",
        (user_id,)
    )
    return [{"role": r, "content": c} for r, c in cur.fetchall()]

cur.execute("""
CREATE TABLE IF NOT EXISTS usage (
    user_id TEXT,
    count INTEGER DEFAULT 0,
    date TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id TEXT PRIMARY KEY,
    plan TEXT DEFAULT 'free'
)
""")

conn.commit()


def get_plan(user_id):
    cur.execute("SELECT plan FROM users WHERE user_id=?", (user_id,))
    row = cur.fetchone()
    return row[0] if row else "free"


def set_user(user_id):
    cur.execute("INSERT OR IGNORE INTO users VALUES (?, 'free')", (user_id,))
    conn.commit()


def increase_usage(user_id):
    cur.execute("SELECT count FROM usage WHERE user_id=?", (user_id,))
    row = cur.fetchone()

    if row:
        cur.execute("UPDATE usage SET count=count+1 WHERE user_id=?", (user_id,))
    else:
        cur.execute("INSERT INTO usage VALUES (?,1,'today')", (user_id,))

    conn.commit()