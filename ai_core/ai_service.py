import os
from datetime import date
from dotenv import load_dotenv
from google import genai
from models import DailyLog

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

# API Anahtarı tanımlıysa istemciyi başlat, yoksa None geç
client = genai.Client(api_key=api_key) if api_key else None

def _get_fallback_daily_advice(log: DailyLog) -> str:
    """API kesintisi veya kota aşımında sistemin çökmesini engelleyen kural tabanlı motor."""
    recommendations = []

    if log.water_ml < 2000:
        recommendations.append("Su Tüketimi: Günlük hidrasyon seviyen yetersiz; yarın su tüketimini en az 2 litreye çıkarmaya odaklanmalısın.")
    else:
        recommendations.append("Su Tüketimi: Harika, günlük hidrasyon hedefini başarıyla korumuşsun.")

    if log.sleep_hours < 7.0:
        recommendations.append("Uyku Düzeni: Dinlenme süren optimal seviyenin altında; toparlanma için bu gece en az 7 saat uyumayı hedefle.")
    else:
        recommendations.append("Uyku Düzeni: Uyku süren vücudunun yenilenmesi için gayet dengeli.")

    if log.exercise_minutes < 30:
        recommendations.append("Fiziksel Aktivite: Günlük hareket süren düşük kalmış; tempolu bir yürüyüşle metabolizmanı canlandırabilirsin.")
    else:
        recommendations.append("Fiziksel Aktivite: Tebrikler, günlük aktif hareket eşiğini tamamlamışsın.")

    return "(Sistem Cevrimdisi / Kural Tabanli Tavsiye):\n" + "\n".join(f"{i+1}. {r}" for i, r in enumerate(recommendations))

def get_daily_advice(log: DailyLog) -> str:
    """Kullanıcının günlük verisine göre 3 maddelik LLM tavsiyesi üretir."""
    if not client:
        return _get_fallback_daily_advice(log)

    prompt = f"""
    Sen uzman bir sağlıklı yaşam ve zindelik (wellness) koçusun.
    Kullanıcının bugünkü sağlık takip verileri:
    - Tarih: {log.entry_date}
    - Su Tüketimi: {log.water_ml} ml
    - Alınan Kalori: {log.calories} kcal
    - Uyku Süresi: {log.sleep_hours} saat
    - Egzersiz Süresi: {log.exercise_minutes} dakika

    Görevlerin:
    1. Bu metrikleri kısaca değerlendir (özellikle 0 ml su veya 0 dk egzersiz girildiyse bunu doğrudan vurgula).
    2. Kullanıcıya motive edici, nokta atışı ve uygulanabilir TAM 3 MADDELİK günlük tavsiye sun.
    3. Tıbbi teşhis veya ilaç tavsiyesinde kesinlikle bulunma. Çıktı tamamen Türkçe ve Markdown formatında olsun.
    """
    try:
        response = client.models.generate_content(
            model='gemini-3.8-flash',
            contents=prompt,
        )
        return response.text
    except Exception as e:
        print(f"[LOG] API Hatası: {e}. Kural tabanlı motora geçiliyor...")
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

    summary = f"""
    Kullanıcının son {count} günlük takip verisi:
    - Günlük Ortalama Su: {total_water / count:.0f} ml
    - Günlük Ortalama Kalori: {total_cal / count:.0f} kcal
    - Günlük Ortalama Uyku: {total_sleep / count:.1f} saat
    - Toplam Egzersiz Süresi: {total_exercise} dakika
    """

    if not client:
        return f"### Haftalık Özet (Çevrimdışı)\n{summary}\n*Detaylı yapay zeka analizi için API bağlantısı gereklidir.*"

    prompt = f"""
    Sen uzman bir beslenme ve fitness danışmanısın.
    Aşağıdaki {count} günlük veri özetini incele:
    {summary}

    Bu verilere dayanarak kullanıcı için:
    1. Geçen dönemin güçlü ve eksik kalan yönlerini özetle.
    2. Gelecek hafta için uygulanabilir 'Örnek Beslenme / Diyet Stratejisi' sun.
    3. Gelecek hafta için uygulanabilir 'Haftalık Egzersiz ve Hareket Planı' çıkar.

    Formatı standart Markdown başlıkları ve maddeleri halinde hazırla. Tıbbi iddialardan kaçın.
    """
    try:
        response = client.models.generate_content(
            model='gemini-3.8-flash',
            contents=prompt,
        )
        return response.text
    except Exception as e:
        return f"Haftalık rapor oluşturulamadı (Hata: {str(e)}).\n\n{summary}"

if __name__ == "__main__":
    print("\n================ TEST 1: NORMAL GÜNLÜK VERİ ================")
    normal_log = DailyLog(
        entry_date=date(2026, 11, 9),
        water_ml=2200,
        calories=2100,
        sleep_hours=7.5,
        exercise_minutes=45
    )
    print(get_daily_advice(normal_log))

    print("\n================ TEST 2: 7 GÜNLÜK HAFTALIK RAPOR ================")
    haftalik_veri = [
        DailyLog(
            entry_date=date(2026, 11, i),
            water_ml=1800 + (i * 50),
            calories=2300 - (i * 30),
            sleep_hours=6.5 + (0.1 * i),
            exercise_minutes=20 + (i * 5)
        )
        for i in range(1, 8)
    ]
    print(generate_weekly_report(haftalik_veri))

    print("\n================ TEST 3: KURAL TABANLI YEDEK MOTOR (FALLBACK) ================")
    print(_get_fallback_daily_advice(normal_log))
