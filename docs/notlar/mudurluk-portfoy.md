# Portföy ve Bildirim Müdürlüğü

Lider: **Portföy** (tek kol). Bu dosyayı lider günceller (kısa tut).

| Kol | Dal | Alanı |
|---|---|---|
| Portföy | kol/portfoy | `docs/app.js` `// ---------- portföy ----------` bölümü, `wanted()`, `pfCheck`, `alerts.py`, `alerts.yml`, `uyeler.yml` bildirim kısmı |

Bildirimle ilgili her iş (fiyat alarmı, gün sonu özeti, ntfy, zamanlanmış uyarılar) bu müdürlüğe gelir.

## Açık işler
1. Gerçek telefonda deneme (bildirim, otomatik gönderim, takip kartı, alış fiyatına göre Stop/H1/H2 yüzdeleri).
2. İstenirse: kapanan pozisyonların CSV dışa aktarımı, yüzde hareket alarmı.
3. Ar-Ge'den: "alım bölgesine girince alarm" ve bildirim saati ayarı (TradingView'deki gibi).

## Birleşme bekleyen dallar
- kol/portfoy – kırılım bildirimi (uygulama içi + ntfy) ve takipten portföye ekleme; kol/motor-abd takip.py ile birlikte yayınlanmalı.
- kol/portfoy – main ile güncel; yeni: portföy kartında Stop/H1/H2 yüzdesi (kullanıcının alış fiyatına göre). APPV'ye dokunulmadı.

## Müdürlükler arası
- → **Ürün:** Portföy ekranındaki üç bölüm mevcut sınıflarla yapıldı; görünüm sizde, işleyişi değiştirecekseniz buraya not.
- → **Motor:** "SÜRE DOLDU" kartı Motor-ABD'nin `S.sure_sonu` alanını (kural `stop_giris_uzat`) kullanıyor; kural değişirse buraya yazın.
- Güvenlik: GitHub anahtarı telefonda localStorage'da; yalnız bu depoya sınırlı ince ayarlı anahtar.
