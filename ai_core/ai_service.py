import os
import time
from datetime import date
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from models import DailyLog

# .env dosyasini calistirilan klasorden bagimsiz olarak guvenle yukle
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-3.8-flash"
REQUEST_TIMEOUT_MS = 20000  # 20 saniye zaman asimi (milisaniye cinsinden)

# API Anahtarı tanımlıysa istemciyi zaman asimi ile başlat, yoksa None geç
client = (
    genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(timeout=REQUEST_TIMEOUT_MS),
    )
    if api_key
    else None
)


def _call_gemini_with_retry(prompt: str, max_retries: int = 2) -> str:
    """Geçici sunucu yoğunluklarına (503 / 429) ve zaman aşımına karşı güvenli deneme yapar."""
    last_error = None

    for attempt in range(1, max_retries + 1):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
            )
            if response and response.text and response.text.strip():
                return response.text.strip()
            raise ValueError("Model boş yanıt döndürdü.")
        except Exception as e:
            last_error = e
            error_text = f"{type(e).__name__} {e}".lower()
            is_temporary = any(
                keyword in error_text
                for keyword in ("503", "unavailable", "429", "resource_exhausted", "overloaded", "timeout")
            )

            if is_temporary and attempt < max_retries:
                wait_seconds = attempt * 2
                print(f"[LOG] Geçici API yoğunluğu/zaman aşımı (Deneme {attempt}/{max_retries}). {wait_seconds} sn sonra tekrar deneniyor...")
                time.sleep(wait_seconds)
            else:
                break

    raise last_error


def _get_fallback_daily_advice(log: DailyLog) -> str:
    """API kesintisi veya kota aşımında sistemin çökmesini engelleyen kural tabanlı motor."""
    recommendations = []

    if log.water_ml < 2000:
        recommendations.append(
            "Su Tüketimi: Günlük hidrasyon seviyen yetersiz; yarın su tüketimini en az 2 litreye çıkarmaya odaklanmalısın."
        )
    else:
        recommendations.append(
            "Su Tüketimi: Harika, günlük hidrasyon hedefini başarıyla korumuşsun."
        )

    if log.sleep_hours < 7.0:
        recommendations.append(
            "Uyku Düzeni: Dinlenme süren optimal seviyenin altında; toparlanma için bu gece en az 7 saat uyumayı hedefle."
        )
    else:
        recommendations.append(
            "Uyku Düzeni: Uyku süren vücudunun yenilenmesi için gayet dengeli."
        )

    if log.exercise_minutes < 30:
        recommendations.append(
            "Fiziksel Aktivite: Günlük hareket süren düşük kalmış; tempolu bir yürüyüşle metabolizmanı canlandırabilirsin."
        )
    else:
        recommendations.append(
            "Fiziksel Aktivite: Tebrikler, günlük aktif hareket eşiğini tamamlamışsın."
        )

    return (
        "Sistem Çevrimdışı / Kural Tabanlı Tavsiye:\n"
        + "\n".join(f"{i + 1}. {r}" for i, r in enumerate(recommendations))
    )


def _get_fallback_weekly_report(
    summary: str,
    avg_water: float,
    avg_sleep: float,
    total_exercise: int,
    count: int,
) -> str:
    """Haftalık raporda API kesintisi olursa teknik hata yerine temiz Türkçe özet döndürür."""
    notes = []

    if avg_water < 2000:
        notes.append("- Su Tüketimi: Günlük ortalama su miktarın 2000 ml hedefinin altında kalmış; gün içine yayarak artırabilirsin.")
    else:
        notes.append("- Su Tüketimi: Ortalama hidrasyon seviyen gayet iyi gidiyor, bu düzeni koru.")

    if avg_sleep < 7.0:
        notes.append("- Uyku Düzeni: Ortalama uyku süren 7 saatin altında; uyku saatini biraz öne çekmek toparlanmanı hızlandırır.")
    else:
        notes.append("- Uyku Düzeni: Uyku ortalaman sağlıklı aralıkta görünüyor.")

    avg_exercise = total_exercise / count
    if avg_exercise < 30:
        notes.append("- Hareket Planı: Günlük ortalama egzersiz süren 30 dakikanın altında; gelecek hafta haftada en az 3-4 gün tempolu yürüyüş ekleyebilirsin.")
    else:
        notes.append("- Hareket Planı: Aktivite düzenin çok iyi; gelecek hafta mevcut temponu hafif esneme hareketleriyle destekleyebilirsin.")

    return (
        "Haftalık Özet (Çevrimdışı / Hızlı Değerlendirme)\n\n"
        f"{summary}\n\n"
        "Genel Değerlendirme:\n"
        + "\n".join(notes)
        + "\n\nNot: Yapay zeka servisi şu an geçici olarak yoğun olduğu için özet kural tabanlı motorla hazırlandı. Biraz sonra tekrar deneyebilirsiniz."
    )


def get_daily_advice(log: DailyLog) -> str:
    """Kullanıcının günlük verisine göre 3 maddelik LLM tavsiyesi üretir."""
    if not client:
        return _get_fallback_daily_advice(log)

    prompt = f"""Sen uzman bir sağlıklı yaşam ve zindelik (wellness) koçusun.
Kullanıcının bugünkü sağlık takip verileri:
- Tarih: {log.entry_date}
- Su Tüketimi: {log.water_ml} ml
- Alınan Kalori: {log.calories} kcal
- Uyku Süresi: {log.sleep_hours} saat
- Egzersiz Süresi: {log.exercise_minutes} dakika

Görevlerin:
1. Bu metrikleri kısa ve net değerlendir (özellikle 0 ml su veya 0 dk egzersiz girildiyse bunu doğrudan vurgula).
2. Kullanıcıya motive edici, nokta atışı ve uygulanabilir TAM 3 MADDELİK günlük tavsiye sun (1., 2., 3. şeklinde numaralandır).
3. Tıbbi teşhis veya ilaç tavsiyesinde kesinlikle bulunma.
4. Çıktı tamamen Türkçe ve okunaklı DÜZ METİN olsun. Kesinlikle ###, **, *, --- gibi ham Markdown işaretleri kullanma."""

    try:
        return _call_gemini_with_retry(prompt)
    except Exception as e:
        print(f"[LOG] Günlük Tavsiye API Hatası: {e}. Kural tabanlı motora geçiliyor...")
        return _get_fallback_daily_advice(log)


def generate_weekly_report(logs: list[DailyLog]) -> str:
    """Geçmiş kayıtları toplulaştırıp haftalık analiz ve antrenman periyodu üretir."""
    if not logs:
        return "Rapor oluşturulacak veri bulunamadı. Lütfen önce günlük kayıt girin."

    count = len(logs)
    total_water = sum(l.water_ml for l in logs)
    total_cal = sum(l.calories for l in logs)
    total_sleep = sum(l.sleep_hours for l in logs)
    total_exercise = sum(l.exercise_minutes for l in logs)

    avg_water = total_water / count
    avg_cal = total_cal / count
    avg_sleep = total_sleep / count

    summary = (
        f"Kullanıcının son {count} günlük takip verisi:\n"
        f"- Günlük Ortalama Su: {avg_water:.0f} ml\n"
        f"- Günlük Ortalama Kalori: {avg_cal:.0f} kcal\n"
        f"- Günlük Ortalama Uyku: {avg_sleep:.1f} saat\n"
        f"- Toplam Egzersiz Süresi: {total_exercise} dakika"
    )

    if not client:
        return _get_fallback_weekly_report(summary, avg_water, avg_sleep, total_exercise, count)

    prompt = f"""Sen uzman bir beslenme ve fitness danışmanısın.
Aşağıdaki {count} günlük veri özetini incele:
{summary}

Bu verilere dayanarak kullanıcı için:
1. Geçen dönemin güçlü ve eksik kalan yönlerini özetle.
2. Gelecek hafta için uygulanabilir Örnek Beslenme / Diyet Stratejisi sun.
3. Gelecek hafta için uygulanabilir Haftalık Egzersiz ve Hareket Planı çıkar.

Kurallar:
- Tıbbi teşhis veya iddialardan kesinlikle kaçın.
- Çıktı tamamen Türkçe, kısa başlıklar ve düzenli maddeler halinde temiz DÜZ METİN olsun.
- Kesinlikle ###, **, *, --- gibi ham Markdown işaretleri kullanma."""

    try:
        return _call_gemini_with_retry(prompt)
    except Exception as e:
        print(f"[LOG] Haftalık Rapor API Hatası: {e}. Çevrimdışı özet döndürülüyor...")
        return _get_fallback_weekly_report(summary, avg_water, avg_sleep, total_exercise, count)


if __name__ == "__main__":
    print("\n================ TEST 1: NORMAL GÜNLÜK VERİ ================")
    normal_log = DailyLog(
        entry_date=date(2026, 11, 9),
        water_ml=2200,
        calories=2100,
        sleep_hours=7.5,
        exercise_minutes=45,
    )
    print(get_daily_advice(normal_log))

    print("\n================ TEST 2: 7 GÜNLÜK HAFTALIK RAPOR ================")
    haftalik_veri = [
        DailyLog(
            entry_date=date(2026, 11, i),
            water_ml=1800 + (i * 50),
            calories=2300 - (i * 30),
            sleep_hours=6.5 + (0.1 * i),
            exercise_minutes=20 + (i * 5),
        )
        for i in range(1, 8)
    ]
    print(generate_weekly_report(haftalik_veri))

    print("\n================ TEST 3: KURAL TABANLI YEDEK MOTOR (FALLBACK) ================")
    print(_get_fallback_daily_advice(normal_log))

    print("\n================ TEST 4: BOŞ VERİ KORUMASI ================")
    print(generate_weekly_report([]))