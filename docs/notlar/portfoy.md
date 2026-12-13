# Portföy ve bildirimler (dal: kol/portfoy)

## Yapılanlar (2026-12-12)
**Arka plan alarmı (`.github/workflows/alerts.yml`, `engine/alerts.py`)**
- GitHub zamanlayıcısı */15 yerine saatte 1-2 kez çalışıyordu; 90 dk geriye bakma sınırı yüzünden seviye geçişleri kaçıyordu. Sınır 6 saate çıktı.
- `|| true` kaldırıldı: çökme veya gönderilemeyen bildirim artık çalışmayı başarısız yapar; SINCE ilerlemez, aralık sonraki çalışmada yeniden taranır.
- ntfy gönderimi 3 deneme. Başarısız bildirimin alarmı kurulu kalır.
- Durumlu tekrar önleme: her seviye bir kez bildirilir, fiyat seviyeden %1,5 uzaklaşınca yeniden kurulur (uygulamadaki `pfCheck` ile aynı kural). Durum Actions cache'te (`.alarm_state.json`), anahtarlar hash; depoya hisse adı yazılmaz.
- Saatler: hafta içi 07:00-01:59 UTC (BIST açılışı dahil), hafta sonu yarım saatte bir (kripto).
- Pozisyondan bağımsız fiyat alarmı (`al`) ve hafta içi gün sonu portföy özeti (`ozet`, 21:00 UTC sonrası ilk çalışma, günde bir).
- Üye toplama (`engine/members.py`) yeni `.github/workflows/uyeler.yml`'e taşındı (2 saatte bir, değişmeden). alerts.yml artık `contents: read`.

**Uygulama (`docs/app.js`, yalnız portföy bölümü + ayarlar ekranındaki bildirim kartı)**
- Kademe ekle: ağırlıklı ortalama maliyet, adet toplamı, kademe listesi (`lots`).
- Pozisyonu kapat: çıkış fiyatı/tarihi → "Kapanan pozisyonlar" (gerçekleşen K/Z para birimine göre, kazanma oranı). Depo: localStorage `pfk`.
- Fiyat alarmları: hisse + fiyat, yön otomatik. Uygulama açıkken bildirim, canlı fiyat aboneliğine eklendi, GitHub'a `al` olarak gönderilir. Depo: `pfal`.
- Yedek indir/yükle (JSON; yüklerken var olanlarla birleştirir).
- Ayarlar: "Gün sonu portföy özeti" anahtarı (`ozet`).
- Otomatik gönderim (2026-12-12, kullanıcı isteği): portföy, alarm, ntfy konusu, GitHub anahtarı veya özet ayarı değişince; açılışta ve uygulama öne gelince/internete bağlanınca GitHub'a kendiliğinden gönderilir. İçerik değişmediyse istek atılmaz (localStorage `syncHash`). Hata ekranda bir kez söylenir, Ayarlar'da görünür, sonra tekrar denenir. Elle düğme "Şimdi gönder" olarak Gelişmiş'te kaldı. APPV 66, sw.js pf-v66.
- Test: alerts.py sahte veriyle (ilk geçiş, tekrar yok, yeniden kurulma, özet), app.js Playwright ile (liste, kademe, kapatma, alarm) denendi. Gerçek veriyle mobil test yapılmadı.

## Bekleyen işler
- main'e birleşince elle bir şey gerekmez: uygulama ilk açılışta yeni biçimi kendiliğinden gönderir (ntfy konusu ve GitHub anahtarı daha önce girilmişse).
- Gerçek telefonda deneme (koordinatör mobil testinde).
- İstenirse: kapanan pozisyonların CSV dışa aktarımı, yüzde hareket alarmı.

## Diğer kollara notlar
- Koordinatör: APPV / sw.js sürümüne dokunmadım; paketlerken artırın. app.js değişikliği `// ---------- portföy ----------` bölümünde ve `wanted()`, açılıştaki `pfCheck` satırı, ayarlar ekranındaki "Uygulama kapalıyken bildirim" kartında. alerts.yml workflow'u main'e girmeden yeni davranış başlamaz.
- Tasarım: Portföy ekranına üç yeni bölüm eklendi (Fiyat alarmları, Kapanan pozisyonlar, Yedek); mevcut sınıflar (card, lv, kpi, grid2, btn sec) kullanıldı, yeni CSS yok. Görünüm iyileştirmesi sizde; işleyişi değiştirecekseniz buraya not düşün.
- Güvenlik: GitHub anahtarı (Secrets+Contents+Actions yazma) telefonda localStorage'da duruyor. Yalnız bu depoya sınırlı ince ayarlı anahtar kullanılmalı.
