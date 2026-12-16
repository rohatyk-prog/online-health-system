import os
from datetime import date
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

try:
    from ai_core.models import DailyLog
except ImportError:
    from models import DailyLog

# .env dosyasini calistirilan klasorden bagimsiz olarak guvenle yukle
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
REQUEST_TIMEOUT_MS = 30000  # 30 saniye zaman asimi

# Biri yogun (503/504/429) veya erisilemez (404) olursa siradaki modele gecer
MODEL_CANDIDATES = [
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.7-flash",
    "gemini-3.8-flash",
]

EXERCISE_TYPE_LABELS = {
    "walking": "Yürüyüş",
    "running": "Koşu",
    "fitness": "Fitness / Salon",
    "pilates": "Pilates / Yoga",
    "swimming": "Yüzme",
    "resting/nothing": "Dinlenme",
}

client = (
    genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(timeout=REQUEST_TIMEOUT_MS),
    )
    if api_key
    else None
)


def _format_exercise_type(exercise_type: str) -> str:
    return EXERCISE_TYPE_LABELS.get(exercise_type, exercise_type or "Yürüyüş")


def _call_gemini_with_fallback(prompt: str) -> str:
    """Siradaki hizli Gemini modellerini dener; yogunluk veya zaman asiminda digerine gecer."""
    last_error = None

    for model_name in MODEL_CANDIDATES:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
            )
            if response and response.text and response.text.strip():
                print(f"[LOG] Gemini yanıtı alındı (Model: {model_name})")
                return response.text.strip()
            raise ValueError(f"{model_name} boş yanıt döndürdü.")
        except Exception as e:
            last_error = e
            error_text = f"{type(e).__name__} {e}".lower()
            print(f"[LOG] Model '{model_name}' atlandı: {e}")

            is_auth_error = any(
                keyword in error_text
                for keyword in ("401", "403", "api_key_invalid", "permission_denied")
            )
            if is_auth_error:
                break

    raise last_error


def _get_fallback_daily_advice(log: DailyLog) -> str:
    """API tamamen erisilemezse uc degerleri de yakalayan kural tabanli yedek motor."""
    recommendations = []
    activity_label = _format_exercise_type(log.exercise_type)

    if log.water_ml == 0:
        recommendations.append(
            "Su Tüketimi (0 ml): Bugün hiç su girişi yapılmamış; gün içine yayarak en az 2000 ml su içmeye öncelik vermelisin."
        )
    elif log.water_ml < 2000:
        recommendations.append(
            f"Su Tüketimi ({log.water_ml} ml): Günlük hidrasyon seviyen 2000 ml hedefinin altında kalmış; yarın su alımını kademeli artırmaya odaklan."
        )
    elif log.water_ml > 4500:
        recommendations.append(
            f"Su Tüketimi ({log.water_ml} ml): Su tüketimin normal günlük aralığın oldukça üzerinde görünüyor; elektrolit dengeni korumak için 2000-3500 ml bandında kalmaya özen göster."
        )
    else:
        recommendations.append(
            f"Su Tüketimi ({log.water_ml} ml): Günlük hidrasyon hedefin dengeli aralıkta, bu düzeni koruyabilirsin."
        )

    if log.calories < 1200:
        recommendations.append(
            f"Kalori Alımı ({log.calories} kcal): Günlük enerji alımın oldukça düşük kalmış; metabolizmanı yormamak için protein ve lif ağırlıklı dengeli öğünler eklemelisin."
        )
    elif log.calories > 3200:
        recommendations.append(
            f"Kalori Alımı ({log.calories} kcal): Günlük kalori alımın yüksek seviyede; porsiyon dengesi ve işlenmemiş gıdalara yönelmek enerji kontrolünü kolaylaştırır."
        )
    else:
        recommendations.append(
            f"Kalori Alımı ({log.calories} kcal): Günlük kalori alımın genel olarak dengeli aralıkta görünüyor."
        )

    if log.sleep_hours < 7.0:
        recommendations.append(
            f"Uyku Düzeni ({log.sleep_hours} saat): Uyku süren toparlanma için yetersiz; bu gece en az 7 saat uyumayı hedefle."
        )
    elif log.sleep_hours > 10.0:
        recommendations.append(
            f"Uyku Düzeni ({log.sleep_hours} saat): Uyku süren normalin üzerinde; gün içi enerji dengesi için 7-9 saat aralığını hedeflemek daha verimli olur."
        )
    else:
        recommendations.append(
            f"Uyku Düzeni ({log.sleep_hours} saat): Dinlenme süren vücudunun yenilenmesi için gayet ideal."
        )

    if log.exercise_minutes < 30:
        recommendations.append(
            f"Fiziksel Aktivite ({log.exercise_minutes} dk - {activity_label}): Hareket süren 30 dakikanın altında kalmış; yarın tempolu bir yürüyüşle aktiviteni artırabilirsin."
        )
    else:
        recommendations.append(
            f"Fiziksel Aktivite ({log.exercise_minutes} dk - {activity_label}): Günlük aktif hareket hedefini başarıyla tamamlamışsın, esneme hareketleriyle toparlanmayı destekleyebilirsin."
        )

    return (
        "Sistem Çevrimdışı / Kural Tabanlı Tavsiye:\n"
        + "\n".join(f"{i + 1}. {r}" for i, r in enumerate(recommendations))
    )


def _get_fallback_weekly_report(
    summary: str,
    avg_water: float,
    avg_cal: float,
    avg_sleep: float,
    total_exercise: int,
    count: int,
) -> str:
    """Haftalik raporda API erisilemezse temiz ve gercekci Turkce ozet dondurur."""
    notes = []

    if avg_water < 2000:
        notes.append("- Su Tüketimi: Günlük ortalama su miktarın 2000 ml hedefinin altında; gün içine yayarak artırabilirsin.")
    elif avg_water > 4500:
        notes.append("- Su Tüketimi: Günlük ortalama su miktarın oldukça yüksek; 2000-3500 ml aralığında dengelemen daha sağlıklı olur.")
    else:
        notes.append("- Su Tüketimi: Ortalama hidrasyon seviyen dengeli gidiyor, bu düzeni koru.")

    if avg_cal < 1200:
        notes.append("- Beslenme ve Kalori: Ortalama kalori alımın çok düşük; enerji kaybı yaşamamak için dengeli ana ve ara öğünler planlamalısın.")
    elif avg_cal > 3200:
        notes.append("- Beslenme ve Kalori: Ortalama kalori alımın yüksek; porsiyon kontrolü ve dengeli makro dağılımı faydalı olur.")
    else:
        notes.append("- Beslenme ve Kalori: Ortalama enerji alımın genel olarak dengeli aralıkta.")

    if avg_sleep < 7.0:
        notes.append("- Uyku Düzeni: Ortalama uyku süren 7 saatin altında; uyku saatini öne çekmek toparlanmanı hızlandırır.")
    elif avg_sleep > 10.0:
        notes.append("- Uyku Düzeni: Ortalama uyku süren 10 saatin üzerinde; uyku-uyanıklık saatlerini sabitlemek zindeliğini artırır.")
    else:
        notes.append("- Uyku Düzeni: Uyku ortalaman sağlıklı aralıkta görünüyor.")

    avg_exercise = total_exercise / count
    if avg_exercise < 30:
        notes.append("- Hareket Planı: Günlük ortalama egzersiz süren 30 dakikanın altında; gelecek hafta en az 3-4 gün tempolu yürüyüş ekleyebilirsin.")
    else:
        notes.append("- Hareket Planı: Aktivite düzenin çok iyi; gelecek hafta mevcut temponu esneme ve dinlenme günleriyle dengeleyebilirsin.")

    return (
        "Haftalık Özet (Çevrimdışı / Hızlı Değerlendirme)\n\n"
        f"{summary}\n\n"
        "Genel Değerlendirme:\n"
        + "\n".join(notes)
        + "\n\nNot: Yapay zeka servisi şu an geçici olarak yoğun olduğu için özet kural tabanlı motorla hazırlandı. Biraz sonra tekrar deneyebilirsiniz."
    )


def get_daily_advice(log: DailyLog) -> str:
    """Kullanicinin gunluk verisine gore kapsamli ve kisisellestirilmis LLM tavsiyesi uretir."""
    if not client:
        return _get_fallback_daily_advice(log)

    activity_label = _format_exercise_type(log.exercise_type)

    prompt = f"""Sen uzman bir sağlıklı yaşam, beslenme ve zindelik (wellness) koçusun.
Kullanıcının seçilen tarihteki sağlık takip verileri:
- Tarih: {log.entry_date}
- Su Tüketimi: {log.water_ml} ml
- Alınan Kalori: {log.calories} kcal
- Uyku Süresi: {log.sleep_hours} saat
- Egzersiz Süresi: {log.exercise_minutes} dakika
- Egzersiz Türü: {activity_label}

Görevlerin:
1. Önce 2-3 cümlelik kısa bir "Genel Değerlendirme" paragrafı yaz. Su, kalori, uyku ve yapılan egzersiz türünü birlikte değerlendir. Özellikle uç veya dengesiz değerler varsa (örneğin 0 ml su, 4500 ml üzeri aşırı su, 1200 kcal altı çok düşük kalori, 3200 kcal üzeri yüksek kalori, 0 dk egzersiz veya yetersiz uyku gibi) bunları nazikçe ama açıkça vurgula.
2. Ardından kullanıcıya bugünkü sayısal verilerine özel, somut ve uygulanabilir TAM 3 MADDELİK tavsiye sun (1., 2., 3. şeklinde numaralandır). Her madde en az 2 cümle olsun; sıradan genel geçer sözler yerine doğrudan bugünkü değerlere göre ne yapması gerektiğini söyle.
3. Tıbbi teşhis veya ilaç tavsiyesinde kesinlikle bulunma.
4. Çıktı tamamen Türkçe ve okunaklı DÜZ METİN olsun. Kesinlikle ###, **, *, --- gibi ham Markdown işaretleri kullanma."""

    try:
        return _call_gemini_with_fallback(prompt)
    except Exception as e:
        print(f"[LOG] Günlük Tavsiye API Hatası: {e}. Kural tabanlı motora geçiliyor...")
        return _get_fallback_daily_advice(log)


def generate_weekly_report(logs: list[DailyLog]) -> str:
    """Gecmis kayitlari toplulastirip haftalik analiz, diyet stratejisi ve gun gun egzersiz plani uretir."""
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
    activities = ", ".join(dict.fromkeys(_format_exercise_type(l.exercise_type) for l in logs))

    daily_lines = "\n".join(
        f"  * {l.entry_date}: {l.calories} kcal, {l.water_ml} ml su, {l.sleep_hours} saat uyku, {l.exercise_minutes} dk {_format_exercise_type(l.exercise_type)}"
        for l in logs
    )

    summary = (
        f"Kullanıcının son {count} günlük takip verisi:\n"
        f"- Günlük Ortalama Su: {avg_water:.0f} ml\n"
        f"- Günlük Ortalama Kalori: {avg_cal:.0f} kcal\n"
        f"- Günlük Ortalama Uyku: {avg_sleep:.1f} saat\n"
        f"- Toplam Egzersiz Süresi: {total_exercise} dakika\n"
        f"- Tercih Edilen Aktiviteler: {activities}"
    )

    if not client:
        return _get_fallback_weekly_report(
            summary, avg_water, avg_cal, avg_sleep, total_exercise, count
        )

    prompt = f"""Sen uzman bir beslenme ve fitness danışmanısın.
Aşağıdaki {count} günlük sağlık verilerini incele:
{summary}

Gün Bazlı Kayıtlar:
{daily_lines}

Bu verilere dayanarak kullanıcı için şu 3 başlık altında kapsamlı ve kişiselleştirilmiş bir haftalık rapor hazırla:

1. DÖNEM ÖZETİ VE TREND ANALİZİ
Güçlü yönleri ve dengelenmesi gereken metrikleri (özellikle aşırı düşük/yüksek kalori, su veya uyku dengesizliği varsa) somut rakamlarla özetle.

2. GELECEK HAFTA BESLENME VE HİDRASYON STRATEJİSİ
Ortalama kalori ve su tüketimine göre uygulanabilir öğün düzeni, su içme rutini ve pratik beslenme önerileri ver.

3. 7 GÜNLÜK ÖRNEK EGZERSİZ VE HAREKET PLANI
Pazartesi'den Pazar'a her gün için tek satırlık net ve uygulanabilir bir aktivite planı yaz (ör. Pazartesi: ..., Salı: ..., ..., Pazar: ...).

Kurallar:
- Tıbbi teşhis veya ilaç tavsiyesinde kesinlikle bulunma.
- Çıktı tamamen Türkçe, düzenli başlıklar ve temiz DÜZ METİN olsun.
- Kesinlikle ###, **, *, --- gibi ham Markdown işaretleri kullanma."""

    try:
        return _call_gemini_with_fallback(prompt)
    except Exception as e:
        print(f"[LOG] Haftalık Rapor API Hatası: {e}. Çevrimdışı özet döndürülüyor...")
        return _get_fallback_weekly_report(
            summary, avg_water, avg_cal, avg_sleep, total_exercise, count
        )


if __name__ == "__main__":
    print("\n================ TEST 1: NORMAL GÜNLÜK VERİ ================")
    normal_log = DailyLog(
        entry_date=date(2026, 11, 9),
        water_ml=2200,
        calories=2100,
        sleep_hours=7.5,
        exercise_minutes=45,
        exercise_type="fitness",
    )
    print(get_daily_advice(normal_log))