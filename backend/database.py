"""
Tüm veritabanı kodları burada toplanır. app.py bu dosyadaki fonksiyonları
doğrudan import eder:

    from backend.database import (
        init_db, upsert_daily_log, get_all_daily_logs,
        get_last_7_days, delete_all_logs,
    )

Sütunlar, birimler ve sınırlar Frontend ve AI ile birebir aynıdır:
    entry_date        TEXT     UNIQUE, YYYY-MM-DD, gelecek tarih olamaz
    water_ml          INTEGER  0 - 20000   (mililitre)
    calories          INTEGER  0 - 15000
    sleep_hours       REAL     0 - 24
    exercise_minutes  INTEGER  0 - 1440
    exercise_type     TEXT     varsayılan "walking"
"""
import sqlite3
from datetime import date, datetime
from pathlib import Path

# Sabit yol: hangi klasörden çalıştırılırsa çalıştırılsın aynı DB kullanılır.
DB_PATH = Path(__file__).resolve().parent / "health.db"

# Sınırlar (min, max) - 0 değerlerine izin verilir.
LIMITS = {
    "water_ml": (0, 20000),
    "calories": (0, 15000),
    "sleep_hours": (0, 24),
    "exercise_minutes": (0, 1440),
}

COLUMNS = (
    "id, entry_date, water_ml, calories, sleep_hours, "
    "exercise_minutes, exercise_type"
)


def get_db_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Tabloyu yoksa oluşturur. Eski şema için eski health.db silinmelidir."""
    conn = get_db_connection()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS daily_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entry_date TEXT NOT NULL UNIQUE,
                water_ml INTEGER NOT NULL CHECK (water_ml BETWEEN 0 AND 20000),
                calories INTEGER NOT NULL CHECK (calories BETWEEN 0 AND 15000),
                sleep_hours REAL NOT NULL CHECK (sleep_hours BETWEEN 0 AND 24),
                exercise_minutes INTEGER NOT NULL
                    CHECK (exercise_minutes BETWEEN 0 AND 1440),
                exercise_type TEXT NOT NULL DEFAULT 'walking'
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def _validate(entry_date, water_ml, calories, sleep_hours, exercise_minutes):
    """Geçersiz veride ValueError fırlatır (app.py bunu 422'ye çevirebilir)."""
    try:
        parsed = datetime.strptime(str(entry_date), "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("entry_date YYYY-MM-DD formatında olmalıdır.")
    if parsed > date.today():
        raise ValueError("Gelecek bir tarih için kayıt oluşturulamaz.")

    values = {
        "water_ml": water_ml,
        "calories": calories,
        "sleep_hours": sleep_hours,
        "exercise_minutes": exercise_minutes,
    }
    for name, value in values.items():
        low, high = LIMITS[name]
        if value is None or not (low <= value <= high):
            raise ValueError(f"{name} {low} - {high} aralığında olmalıdır.")
    return parsed.isoformat()


def upsert_daily_log(
    entry_date,
    water_ml,
    calories,
    sleep_hours,
    exercise_minutes,
    exercise_type="walking",
) -> dict:
    """Gün başına tek kayıt: aynı gün tekrar gelirse o günün kaydını günceller."""
    entry_date = _validate(
        entry_date, water_ml, calories, sleep_hours, exercise_minutes
    )
    exercise_type = (exercise_type or "walking").strip() or "walking"

    conn = get_db_connection()
    try:
        conn.execute(
            """
            INSERT INTO daily_logs
                (entry_date, water_ml, calories, sleep_hours,
                 exercise_minutes, exercise_type)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(entry_date) DO UPDATE SET
                water_ml = excluded.water_ml,
                calories = excluded.calories,
                sleep_hours = excluded.sleep_hours,
                exercise_minutes = excluded.exercise_minutes,
                exercise_type = excluded.exercise_type
            """,
            (
                entry_date,
                int(water_ml),
                int(calories),
                float(sleep_hours),
                int(exercise_minutes),
                exercise_type,
            ),
        )
        conn.commit()
        row = conn.execute(
            f"SELECT {COLUMNS} FROM daily_logs WHERE entry_date = ?",
            (entry_date,),
        ).fetchone()
        return dict(row)
    finally:
        conn.close()


def get_all_daily_logs() -> list[dict]:
    """Tüm kayıtlar, eskiden yeniye."""
    conn = get_db_connection()
    try:
        rows = conn.execute(
            f"SELECT {COLUMNS} FROM daily_logs ORDER BY entry_date ASC"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_last_7_days() -> list[dict]:
    """Veritabanındaki en güncel 7 günlük kayıt, tarih sırasıyla (ASC)."""
    conn = get_db_connection()
    try:
        rows = conn.execute(
            f"""
            SELECT * FROM (
                SELECT {COLUMNS} FROM daily_logs
                ORDER BY entry_date DESC
                LIMIT 7
            )
            ORDER BY entry_date ASC
            """
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def delete_all_logs() -> int:
    """Tüm kayıtları siler ("Geçmişi Sıfırla"). Silinen kayıt sayısını döner."""
    conn = get_db_connection()
    try:
        cursor = conn.execute("DELETE FROM daily_logs")
        conn.commit()
        return cursor.rowcount
    finally:
        conn.close()


def delete_daily_log(record_id: int) -> bool:
    """Tek kaydı id ile siler. Kayıt varsa True döner."""
    conn = get_db_connection()
    try:
        cursor = conn.execute("DELETE FROM daily_logs WHERE id = ?", (record_id,))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()
