# Online Health System (CEN317)

Günlük su tüketimi, kalori alımı, uyku süresi ve egzersiz verilerini kaydeden; SQLite veritabanı ve Google Gemini API desteğiyle kişiselleştirilmiş günlük sağlık tavsiyeleri ile 7 günlük haftalık trend raporları sunan web uygulaması.

## Proje Yapısı

- `app.py` — Frontend, SQLite veritabanı ve Yapay Zeka modüllerini birleştiren FastAPI sunucusu.
- `ai_core/models.py` — Pydantic veri doğrulama şemaları (`DailyLog`).
- `ai_core/ai_service.py` — Gemini API istemcisi, otomatik yeniden deneme/zaman aşımı yönetimi ve çevrimdışı kural tabanlı yedek motor.
- `ai_core/requirements.txt` — Python bağımlılık listesi.
- `backend/database.py` — SQLite tablo oluşturma, kayıt ekleme ve sorgulama işlemleri.
- `frontend/` — Kullanıcı arayüzü dosyaları (HTML, CSS, JS).

## Kurulum ve Çalıştırma

1. Depoyu klonlayın ve proje klasörüne girin:
   - `git clone https://github.com/rohatyk-prog/online-health-system.git`
   - `cd online-health-system`
2. Sanal ortam (`venv`) oluşturup aktif edin (Windows):
   - `python -m venv venv`
   - `venv\Scripts\activate`
3. Gerekli kütüphaneleri yükleyin:
   - `pip install -r ai_core\requirements.txt`
4. `ai_core` klasörünün içine `.env` dosyası oluşturup şu satırı ekleyin:
   - `GEMINI_API_KEY=BURAYA_API_ANAHTARINIZ`
   - *(API anahtarı tanımlanmazsa veya bağlantı kesilirse sistem otomatik olarak çevrimdışı kural tabanlı tavsiye motoruna geçer.)*
5. Sunucuyu başlatın:
   - `uvicorn app:app --reload`
6. Tarayıcıdan uygulamaya erişin:
   - Uygulama Ana Sayfası: `http://127.0.0.1:8000`
   - API Test Arayüzü (Swagger): `http://127.0.0.1:8000/docs`

## API Uç Noktaları (Endpoints)

| Metot | Adres | Açıklama |
| :--- | :--- | :--- |
| `GET` | `/` | Ana sayfa arayüzünü sunar. |
| `POST` | `/api/daily-log` | Günlük veriyi veritabanına kaydeder ve 3 maddelik yapay zeka tavsiyesi döndürür. |
| `GET` | `/api/weekly-report` | Son 7 günlük kayıtları analiz ederek haftalık beslenme ve egzersiz raporu üretir. |
| `GET` | `/api/logs` | Veritabanındaki tüm günlük kayıtları listeler. |