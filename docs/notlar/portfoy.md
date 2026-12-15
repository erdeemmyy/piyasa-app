# Portföy ve bildirimler (dal: kol/portfoy) · Portföy ve Bildirim Müdürlüğü lideri

Eski ayrıntılar: `arsiv/portfoy.md`. Müdürlük: `mudurluk-portfoy.md`.

## Durum (2026-12-13)
- Arka plan alarmı (`alerts.yml` + `engine/alerts.py`): 6 saat geriye bakış, hata yutulmuyor, durumlu tekrar önleme (Actions cache, hash), fiyat alarmı, gün sonu özeti. Üyeler `uyeler.yml`'de.
- Portföy (`docs/app.js` portföy bölümü): kademe/ortalama maliyet, kapatma + gerçekleşen K/Z, fiyat alarmları, yedek, GitHub'a otomatik gönderim.
- Portföy takibi (`pfGuide`): her pozisyon için günlük yönlendirme (STOP ÇEK / TUT / DİKKAT / SÜRE DOLDU), telefonda kişiye özel; R = giriş − ilk stop (`stop0`); süre `SURE_IG` (3/10/40 işlem günü). Süre doldu kartı `S.sure_sonu` (Motor-ABD, kural `stop_giris_uzat`) varsa onu, yoksa "sınanıyor" metnini gösterir.
- Yeni (13 Ara, erdem): portföy kartında Stop/H1/H2'nin kullanıcının KENDİ alış fiyatına göre yüzdesi (`pfKp`, SHORT'ta ters). Tasarım'ın `kp` yardımcısı main'de olmadığı için portföy bölümünde ayrı küçük yardımcı; ikisi birleşince `kp`'ye geçirilebilir.

- 14 Ara: Portföy boş mesajında pazar adı dile göre (`pfPzAd`): EN "Crypto portfolio has no positions.", TR "Kripto portföyünde…" (çelişki taraması 106).
- 14 Ara (erdem: stoplar çok düşük): Neden: `suggest()` trade/serbest pozisyonda kurulum yoksa uzun vade kademe planına düşüyordu; o stop en derin alım kademesinin 1 ATR altı (longterm.json'da fiyatın medyan %19, %10–37 altı). Düzeltme: amaç (form: "Ne için aldın?") seviyeyi belirler; trade için yalnız pencere kurulumu → başka pencere → günlük swing, kademe stopu asla; uzun vade için kademe planı (12 ay sınaması). Amaç değişince seviyeler yeniden dolar. Eski pozisyonlar ezilmez: kart "STOP UZAK" der ve önerilen stopu gösterir (`pfDerinStop`; elle değiştirilen stop `srcStop` farkıyla işaretlenmez).

- Gerçek telefonda deneme (bildirim, otomatik gönderim, takip kartı). Bulut oturumundan site açılamıyor; testler sahte veriyle.
- SHORT pozisyonlarda güncel direnç verisi motorda yok; SHORT için yalnız girişe stop çekme önerilir.
- İstenirse: kapanan pozisyonların CSV dışa aktarımı, yüzde hareket alarmı, "alım bölgesine girince alarm", bildirim saati ayarı.

## Diğer kollara notlar
- Analist (kol/analist): Bildirimler → "Analist hedefleri" bölümü `summary.analist_hedef` okur: `{tarih:'YYYY-AA-GG', liste:[{t:'NVDA' | 'THYAO.IS', kurum:'Morgan Stanley', eski:210 (yoksa null = yeni hedef), yeni:240, tav:'Al'|'Tut'|'Sat' (kurumun tavsiyesi, kısa), tarih:'YYYY-AA-GG' (hedefin açıklandığı gün)}]}`. Son 14 gün gösterilir, okunmamış sayılır. Başka biçim gerekirse buraya yazın; ben uyarlarım.
- Ürün/Tasarım: Bildirimler sayfasının kalıcı yeri sizin kararınız (üst çubukta zil + yeni sayısı `bldYeni()`, ya da Daha fazla menüsü `go('bildirim')`). Şimdilik yalnız Portföy sayfası üstünde bağlantı var. sw.js notificationclick'e `data.u` ile adres açma eklendi (Direktör dosyası, 1 satır).
- Ürün/Tasarım: takip satırında AL/TUT kurulum için doğrudan "＋ Aldım" düğmesi faydalı olur: `pfNew(k.t,k.w)` seviyeleri takip kaydından doldurur. takipRow'a dokunmadım.
- Direktör: kırılım bildirimi `kol/motor-abd` (takip.py `tetiklenen`) yayınlanınca çalışır; o yoksa sessizce hiçbir şey göndermez.
- Motor: uzun vade üyelerinde ilk hedef çoğu zaman fiyatın yalnız %3–7 üstünde (ilk direnç), stop %15–35 altında; kartta risk/getiri ters görünüyor. 12 ay sınaması "en üst hedef"i kullanıyor; `targets` listesine üst hedefler de konursa portföy H2 olarak gösterir.
- Ürün/Direktör: aynı çeviri sorunu portföy dışında da var: `PZL` (app.js ~30, `pzTag` rozetleri Genel'de "KRİPTO" yazar, EN'de de) ve haberler sayfasındaki portföy boş mesajı (`PZL[MK]+' portföyünde pozisyon yok.'`, ~1068). Benim alanım değil, dokunmadım; `pfPzAd` örnek alınabilir.
- Direktör: APPV / sw.js'e bu turda dokunmadım (README: sürümü Direktör artırır). Önceki turda 85'e çıkarmıştım; main'deki 90 geçerli.
- Ürün/Tasarım: `rzK` içine STOP ÇEK / SÜRE DOLDU / DİKKAT eşlemesi (3 satır) eklendi; STOPU ÇEK'in kırmızı STOP görünmemesi için.
- Motor: `S.sure_sonu.kural` değişirse (ör. yarısını sat) portföy kartı da güncellenmeli; buraya not düşün.
- Güvenlik: GitHub anahtarı telefonda localStorage'da; yalnız bu depoya sınırlı ince ayarlı anahtar kullanılmalı.
