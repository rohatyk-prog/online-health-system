import sys
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

# Ana klasoru bul, .env anahtarini yukle ve alt klasorleri Python'a tanit
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / "ai_core" / ".env")
sys.path.insert(0, str(BASE_DIR))
sys.path.insert(0, str(BASE_DIR / "ai_core"))

from backend.database import init_db, insert_daily_log, get_last_7_days, get_all_daily_logs
from models import DailyLog
from ai_service import get_daily_advice, generate_weekly_report

app = FastAPI(title="Online Health System API")

# Tarayicinin bu sunucuya guvenle veri gonderebilmesi icin izin (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Sunucu acilir acilmaz SQLite veritabani tablosunun hazir olmasini sagla
init_db()


@app.get("/")
def serve_homepage():
    """Ana sayfaya girildiginde frontend ana sayfasini gosterir."""
    homepage = BASE_DIR / "frontend" / "project.html"
    if not homepage.exists():
        raise HTTPException(
            status_code=404,
            detail="Ana sayfa dosyası (frontend/project.html) bulunamadı.",
        )
    return FileResponse(homepage)


@app.post("/api/daily-log")
def create_daily_log(log: DailyLog):
    """Gunluk veriyi veritabanina kaydeder ve yapay zekadan 3 maddelik tavsiye alir."""
    try:
        row_id = insert_daily_log(
            entry_date=log.entry_date.isoformat(),
            water_ml=log.water_ml,
            calories=log.calories,
            sleep_hours=log.sleep_hours,
            exercise_minutes=log.exercise_minutes,
        )
        advice = get_daily_advice(log)
        return {
            "id": row_id,
            "message": "Günlük kayıt başarıyla eklendi.",
            "advice": advice,
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"[ERROR] /api/daily-log hatası: {e}")
        raise HTTPException(
            status_code=500,
            detail="Günlük kayıt işlenirken beklenmedik bir sunucu hatası oluştu.",
        )


@app.get("/api/weekly-report")
def weekly_report():
    """Son 7 gunun verilerini veritabanindan ceker ve haftalik yapay zeka raporu uretir."""
    try:
        rows = get_last_7_days()
        logs = [DailyLog(**row) for row in rows]
        report = generate_weekly_report(logs)
        return {
            "days_count": len(logs),
            "report": report,
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"[ERROR] /api/weekly-report hatası: {e}")
        raise HTTPException(
            status_code=500,
            detail="Haftalık rapor hazırlanırken bir sunucu hatası oluştu.",
        )


@app.get("/api/logs")
def list_logs():
    """Kaydedilmis tum gunluk verileri listeler."""
    try:
        return {"logs": get_all_daily_logs()}
    except Exception as e:
        print(f"[ERROR] /api/logs hatası: {e}")
        raise HTTPException(
            status_code=500,
            detail="Kayıtlar veritabanından okunurken bir hata oluştu.",
        )


# CSS ve JS dosyalarinin tarayicida yuklenebilmesi icin frontend klasorunu bagla
app.mount("/", StaticFiles(directory=BASE_DIR / "frontend"), name="frontend")