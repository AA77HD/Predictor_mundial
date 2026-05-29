import sqlite3
import os
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "predictor.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS team_cache (
            team_id     INTEGER PRIMARY KEY,
            team_name   TEXT NOT NULL,
            data_json   TEXT NOT NULL,
            cached_at   DATETIME DEFAULT (DATETIME('now'))
        );

        CREATE TABLE IF NOT EXISTS prediction_cache (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            team_home   INTEGER NOT NULL,
            team_away   INTEGER NOT NULL,
            result_json TEXT NOT NULL,
            cached_at   DATETIME DEFAULT (DATETIME('now')),
            UNIQUE(team_home, team_away)
        );
    """)
    conn.commit()
    conn.close()
