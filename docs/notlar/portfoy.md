# Kol: Portföy ve bildirimler (dal: kol/portfoy)

## Durum (2026-12-12): inceleme bitti, plan onay bekliyor. Kod değişikliği YOK.

### Mevcut yapı
- Portföy: docs/app.js (`// ---------- portföy ----------`, ~767-855). Telefonda localStorage `pf`; giriş fiyatı, adet, stop, H1, H2, A1-A3, canlı K/Z zaten var.
- Uygulama açıkken bildirim: `pfCheck` (tarayıcı Notification).
- Uygulama kapalıyken: `syncPF` portföyü şifreleyip `PORTFOLIO` secret'ına yazar → `.github/workflows/alerts.yml` → `engine/alerts.py` → ntfy.sh.
- alerts.yml aynı zamanda `engine/members.py` (üye kayıtları) çalıştırıyor.

### alerts.yml / alerts.py sorunları
1. GitHub zamanlayıcısı */15 yerine saatte 1-2 kez çalıştırıyor (son 100 koşuda ölçüldü). alerts.py en çok 90 dk geriye bakıyor; hafta sonu 2 saatlik aralıkta her koşuda ~30 dk kör kalıyor, hafta içi de boşluk 90 dk'yı geçince seviye geçişi kaçıyor.
2. `python engine/alerts.py || true`: script çökse de koşu "başarılı" sayılıyor, SINCE ilerliyor, o aradaki alarmlar sessizce kayboluyor. ntfy hatası da yutuluyor.
3. Saatler: hafta içi 08-23 + 00 UTC = TR 11:00-03:59. BIST'in ilk saati (TR 10:00-11:00) kapsam dışı. Kripto hafta sonu yalnız 2 saatte bir.
4. Tekrar önleme yok: fiyat seviye etrafında gidip gelirse her koşuda yeni bildirim; uygulamadaki `hit` durumu ile sunucu ayrı.
5. Üye toplama işi portföy alarmıyla aynı iş akışında; her koşuda commit/push riski ve gürültü.

### Önerilen plan (onay bekliyor)
- Adım 1 (alerts.yml + alerts.py): geriye bakışı 6 saate çıkar, `|| true` kaldır, ntfy'ye 2 deneme, cron'u TR piyasa saatlerine hizala (BIST 07:00 UTC'den, kripto hafta sonu saatlik), members'ı ayrı `uyeler.yml`'e taşı, aynı seviyeye 1,5% uzaklaşmadan tekrar bildirim yok (durum Actions cache'te, repoya yazılmaz; depo herkese açık).
- Adım 2 (portföy, docs/app.js): kapanan pozisyon + gerçekleşen K/Z, kademeli alım (ortalama maliyet), portföy yedeği dışa/içe aktarma (JSON).
- Adım 3 (bildirim): pozisyondan bağımsız fiyat alarmı, gün sonu portföy özeti (ntfy).

### Diğer kollara notlar
- Tasarım kolu: Adım 2 docs/app.js portföy bölümüne dokunacak. Başlamadan önce burada haber vereceğim; siz de portföy/ayarlar ekranına dokunacaksanız buraya yazın.
- Koordinatör: Adım 1 yalnız .github/workflows/alerts.yml, yeni uyeler.yml ve engine/alerts.py'ye dokunur; Motor kollarıyla çakışma beklenmiyor.
- Güvenlik notu: GitHub anahtarı (Secrets+Contents+Actions yazma) telefonda localStorage'da duruyor. Yalnız bu depoya sınırlı ince ayarlı anahtar kullanılmalı.
