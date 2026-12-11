"""SQLite connection and table setup for Gradia."""
import os
import sqlite3


def get_db_path():
    # On Android, Flet sets FLET_APP_STORAGE_DATA to a folder the app can write to.
    # On desktop that variable is missing, so we fall back to the project folder.
    folder = os.getenv("FLET_APP_STORAGE_DATA")
    if not folder:
        folder = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, "gradia.db")


def get_connection():
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                deadline TEXT NOT NULL,           -- YYYY-MM-DD
                priority TEXT DEFAULT 'medium',   -- low / medium / high
                is_done INTEGER DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS schedules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                date TEXT NOT NULL,               -- YYYY-MM-DD
                start_time TEXT NOT NULL,         -- HH:MM
                end_time TEXT NOT NULL,           -- HH:MM
                is_done INTEGER DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS focus_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                day TEXT NOT NULL,                -- YYYY-MM-DD
                minutes INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,             -- e.g. session_minutes
                value TEXT NOT NULL
            );
            """
        )
        conn.commit()
    finally:
        conn.close()


def query(sql, params=()):
    """Run a SELECT and return a list of dicts."""
    conn = get_connection()
    try:
        rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def execute(sql, params=()):
    """Run INSERT / UPDATE / DELETE and return the last inserted id."""
    conn = get_connection()
    try:
        cur = conn.execute(sql, params)
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()



def get_setting(key, default=None):
    """Read one saved setting. Returns `default` if it was never saved."""
    rows = query("SELECT value FROM settings WHERE key=?", (key,))
    return rows[0]["value"] if rows else default


def set_setting(key, value):
    """Save one setting. INSERT OR REPLACE overwrites the old value."""
    execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, str(value)))
