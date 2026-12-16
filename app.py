from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from ai_core.models import DailyLog
from ai_core.ai_service import get_daily_advice, generate_weekly_report
from backend.database import (
    init_db,
    upsert_daily_log,
    get_all_daily_logs,
    get_last_7_days,
    delete_all_logs,
    delete_daily_log,
)

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"

app = FastAPI(title="Online Health System (VitalPulse)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Uygulama acilirken veritabani tablosunu hazirla
init_db()


@app.get("/")
def serve_frontend():
    return FileResponse(FRONTEND_DIR / "project.html")


@app.post("/api/daily-log")
def create_or_update_daily_log(log: DailyLog):
    try:
        saved_record = upsert_daily_log(
            entry_date=log.entry_date.isoformat(),
            water_ml=log.water_ml,
            calories=log.calories,
            sleep_hours=log.sleep_hours,
            exercise_minutes=log.exercise_minutes,
            exercise_type=log.exercise_type,
        )
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    advice = get_daily_advice(log)
    return {
        "message": "Günlük sağlık verisi kaydedildi.",
        "record": saved_record,
        "advice": advice,
    }


@app.get("/api/logs")
def list_daily_logs():
    logs = get_all_daily_logs()
    return {"logs": logs}


@app.delete("/api/logs")
def clear_all_logs():
    deleted_count = delete_all_logs()
    return {
        "message": "Tüm kayıtlar silindi.",
        "deleted_count": deleted_count,
    }


@app.delete("/api/logs/{record_id}")
def remove_single_log(record_id: int):
    deleted = delete_daily_log(record_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Kayıt bulunamadı.")
    return {"message": "Kayıt silindi."}


@app.get("/api/weekly-report")
def weekly_report():
    rows = get_last_7_days()
    daily_logs = [DailyLog(**row) for row in rows]
    report = generate_weekly_report(daily_logs)
    return {
        "days_count": len(daily_logs),
        "report": report,
    }


# project.css ve project.js gibi frontend dosyalarini dogrudan sun
app.mount("/", StaticFiles(directory=FRONTEND_DIR), name="frontend")