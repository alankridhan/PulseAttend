"""SQLite connection and schema management for PulseAttend."""
import os
import sqlite3
from pathlib import Path
from flask import g

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = ROOT / "instance" / "pulseattend.sqlite3"
SCHEMA = """
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    roll_number TEXT NOT NULL UNIQUE,
    email TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    attendance_date TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('present','absent','late')),
    marked_at TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE(student_id, attendance_date)
);
CREATE INDEX IF NOT EXISTS idx_attendance_date ON attendance(attendance_date);
"""

def database_path():
    configured = os.getenv("PULSEATTEND_DATABASE")
    return Path(configured).expanduser() if configured else DEFAULT_DB

def connect_db():
    path = database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection

def get_db():
    if "db" not in g:
        g.db = connect_db()
    return g.db

def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def init_db():
    path = database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(SCHEMA)

try:
    from flask import current_app
    current_app.teardown_appcontext(close_db)
except RuntimeError:
    pass
