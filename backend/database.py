"""
Online Health System - SQLite database layer.
This module creates and manages the DailyLog table.
Run: python database.py
The database file (health_system.db) is created in this folder.
"""
import sqlite3
from pathlib import Path
from datetime import date, timedelta

DB_PATH = Path(__file__).with_name("health_system.db")

def get_connection():
    """Open a connection to the SQLite database."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def init_db():
    """Create the DailyLog table if it does not already exist."""
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS DailyLog (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entry_date TEXT NOT NULL,
                water_ml INTEGER NOT NULL,
                calories INTEGER NOT NULL,
                sleep_hours REAL NOT NULL,
                exercise_minutes INTEGER NOT NULL
            )
            """
        )

def insert_daily_log(entry_date, water_ml, calories, sleep_hours, exercise_minutes):
    """Insert one day's health information and return its new row ID."""
    if water_ml < 0 or calories < 0 or sleep_hours < 0 or exercise_minutes < 0:
        raise ValueError("Health values cannot be negative.")
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO DailyLog
                (entry_date, water_ml, calories, sleep_hours, exercise_minutes)
            VALUES (?, ?, ?, ?, ?)
            """,
            (entry_date, water_ml, calories, sleep_hours, exercise_minutes),
        )
        return cursor.lastrowid

def get_last_7_days():
    """Return records from the last seven calendar days, newest first."""
    end_date = date.today()
    start_date = end_date - timedelta(days=6)
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, entry_date, water_ml, calories, sleep_hours, exercise_minutes
            FROM DailyLog
            WHERE entry_date BETWEEN ? AND ?
            ORDER BY entry_date ASC
            """,
            (start_date.isoformat(), end_date.isoformat()),
        ).fetchall()
    return [dict(row) for row in rows]

def get_all_daily_logs():
    """Return all saved daily records, newest first."""
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, entry_date, water_ml, calories, sleep_hours, exercise_minutes
            FROM DailyLog
            ORDER BY entry_date DESC
            """
        ).fetchall()
    return [dict(row) for row in rows]

if __name__ == "__main__":
    init_db()
    print(f"Database initialized: {DB_PATH}")
    print("Table 'DailyLog' is ready.")
