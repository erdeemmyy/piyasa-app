# Portföy ve Bildirim Müdürlüğü

Lider: **Portföy** (tek kol). Bu dosyayı lider günceller (kısa tut).

| Kol | Dal | Alanı |
|---|---|---|
| Portföy | kol/portfoy | `docs/app.js` `// ---------- portföy ----------` bölümü, `wanted()`, `pfCheck`, `alerts.py`, `alerts.yml`, `uyeler.yml` bildirim kısmı |

Bildirimle ilgili her iş (fiyat alarmı, gün sonu özeti, ntfy, zamanlanmış uyarılar) bu müdürlüğe gelir.

## Açık işler
1. Gerçek telefonda deneme (bildirim, otomatik gönderim, süre doldu kartı).
2. İstenirse: kapanan pozisyonların CSV dışa aktarımı, yüzde hareket alarmı.
3. Ar-Ge'den: "alım bölgesine girince alarm" ve bildirim saati ayarı (TradingView'deki gibi).

## Birleşme bekleyen dallar
- kol/portfoy – main ile güncel.

## Müdürlükler arası
- → **Ürün:** Portföy ekranındaki üç bölüm mevcut sınıflarla yapıldı; görünüm sizde, işleyişi değiştirecekseniz buraya not.
- → **Motor:** "SÜRE DOLDU" kartı Motor-ABD'nin süre sonu kuralını (başa baş) kullanıyor; kural değişirse buraya yazın.
- Güvenlik: GitHub anahtarı telefonda localStorage'da; yalnız bu depoya sınırlı ince ayarlı anahtar.
