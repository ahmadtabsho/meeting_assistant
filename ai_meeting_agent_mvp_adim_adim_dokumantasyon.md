# AI Meeting Agent – MVP Dokümantasyonu (1–3. Adımlar)

Bu doküman, **toplantılara otomatik giren, sesi kaydeden ve konuşmacı bazlı transkript üreten** bir AI ajanının **MVP (Minimum Viable Product – En Küçük Çalışır Ürün)** seviyesinde adım adım nasıl geliştirileceğini anlatır.

Kapsam **bilerek sınırlıdır**:
- Takvimden toplantıyı yakalama
- Toplantıya bot olarak girme
- Ses kaydı + Speech-to-Text (STT)

---

## 0. Genel Mimari

```
[Google Calendar API]
        ↓
[Meeting Scheduler]
        ↓
[Meeting Agent (Playwright)]
        ↓
[Audio Capture]
        ↓
[Whisper Speech-to-Text]
        ↓
[JSON Transkript Deposu]
```

---

## 1. Adım – Takvim Entegrasyonu

### Amaç
Toplantının **ne zaman**, **hangi platformda** ve **hangi linkle** yapılacağını önceden bilmek.

### Gereksinimler
- Google hesabı
- Google Cloud Console erişimi

### Teknik Bileşenler
- Google Calendar API
- OAuth 2.0

### Yapılacaklar
1. Google Cloud Console’da proje oluştur
2. Calendar API’yi aktif et
3. OAuth Client ID oluştur (Desktop veya Web)
4. Token al ve sakla

### Çekilecek Alanlar
- Meeting ID
- Start Time
- End Time
- Join URL (Google Meet linki)
- Katılımcılar

### Örnek Çıktı
```json
{
  "meeting_id": "meet_001",
  "start_time": "2026-02-05T10:00:00",
  "platform": "google_meet",
  "join_url": "https://meet.google.com/abc-defg-hij"
}
```

Bu veri **ajanı tetikleyen ana input**tur.

---

## 2. Adım – Toplantıya Giren Ajan

### Amaç
Toplantıya **gerçek bir kullanıcı gibi** otomatik katılmak.

### Teknoloji Seçimi
- Playwright (Chromium)
- Headless veya headed (ilk testlerde headed önerilir)

### Ajan Davranışı
- Join URL’ye gider
- Mikrofon: açık (dinleme)
- Kamera: kapalı
- Hoparlör: açık (ses yakalamak için)

### Bot Kimliği
- İsim: `Meeting Assistant`
- Sessiz kalır, konuşmaz

### Akış
1. Playwright tarayıcıyı başlatır
2. Google Meet linkine gider
3. "Join now" butonuna basar
4. Toplantıya katılır

### Kritik Noktalar
- Google hesabı login olmalı
- Mikrofon ve ses izinleri otomatik verilmeli
- Ekran kilitlenmemeli

---

## 3. Adım – Ses Kaydı

### Amaç
Toplantıdaki **tüm konuşmaları** kaydetmek.

### Nasıl?
- Tarayıcı üzerinden **system audio capture**
- Tek kanallı (mono) kayıt yeterli

### Dosya Formatı
- WAV veya MP3
- Uzun toplantılar için parça parça (chunk) kayıt önerilir

### Metadata
- Meeting ID
- Kayıt başlangıç / bitiş zamanı

---

## 4. Adım – Speech-to-Text (STT)

### Amaç
Sesi **zaman damgalı ve konuşmacı bazlı metne** çevirmek.

### Teknoloji
- Whisper (OpenAI API veya open-source)

### Özellikler
- Çok dilli destek
- Speaker diarization (konuşmacı ayırma)

### Çıktı Formatı (Standart)
```json
{
  "meeting_id": "meet_001",
  "language": "tr",
  "transcript": [
    {
      "speaker": "Speaker_1",
      "start": 12.41,
      "end": 18.92,
      "text": "Bu çözüm scalable mı?"
    },
    {
      "speaker": "Speaker_2",
      "start": 19.01,
      "end": 28.44,
      "text": "Evet ama bazı riskleri var"
    }
  ]
}
```

Bu format **ileride tüm AI kullanım senaryolarının temelidir**.

---

## 5. Depolama (Basit MVP)

### Öneri
- Audio dosyaları: local disk veya object storage
- Transkript: JSON olarak PostgreSQL veya dosya sistemi

### Minimum Alanlar
- meeting_id
- created_at
- transcript_json

---

## 6. Bilinen Riskler & Notlar

- Toplantı katılımcılarından rıza (KVKK / GDPR)
- Platform policy değişiklikleri
- Uzun toplantılarda maliyet

---

## 7. Sonuç

Bu MVP tamamlandığında:
- Toplantılar **kaçırılmaz**
- Konuşmalar **kalıcı veri** olur
- Sonraki adımlar (özetleme, analiz, RAG, ürünleşme) çok kolay eklenir

Bu doküman, sistemin **çekirdeğini** oluşturur.

