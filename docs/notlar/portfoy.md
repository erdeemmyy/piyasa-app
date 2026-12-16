# Portföy ve bildirimler (dal: kol/portfoy) · Portföy ve Bildirim Müdürlüğü lideri

Eski ayrıntılar: `arsiv/portfoy.md`. Müdürlük: `mudurluk-portfoy.md`.

## Durum (2026-12-13)
- Arka plan alarmı (`alerts.yml` + `engine/alerts.py`): 6 saat geriye bakış, hata yutulmuyor, durumlu tekrar önleme (Actions cache, hash), fiyat alarmı, gün sonu özeti. Üyeler `uyeler.yml`'de.
- Portföy (`docs/app.js` portföy bölümü): kademe/ortalama maliyet, kapatma + gerçekleşen K/Z, fiyat alarmları, yedek, GitHub'a otomatik gönderim.
- Portföy durumu (`pfGuide`, 15 Ara, sade-mod/oneri.md "Aldıklarım"): motor takip kuralının (takip.py) aynısı; sınanmamış kurallar (0,5R/1R stop yükseltme, DİKKAT, H1'de "stopu girişe çek") KALDIRILDI. Durum satırları: `Sat · stop geldi`, `Elinde tut · stop yükseldi` (takip kaydı durum 'devam', stop2), `Sat · 2. hedef geldi`, `STOP UZAK`, `Süre doldu · stop alışa çekildi` (süre sonunda kârda ya da kayıt `uzatildi`; son gün `bitis2`, kayıt yoksa giriş+2N iş günü), `Sat · süre doldu`, `Yarısını sat · kalanı tut` (1. hedef; stop yerinde), `ALIM NOKTASI Ak`, `Elinde tut`. Süre `SURE_IG` (haftalık 10, aylık 40). Takip kaydı `pfTakip(x)` = `S.takip[w].acik` içinde aynı hisse+yön. EN karşılıkları i18n.js portföy bölümünde.
- Seviyesiz pozisyon (16 Ara, erdem kartı "Kurulum formülüyle hesapla"): `suggest()` null ise trade pozisyonu için `pfFormul(t,giriş,yön)` = motor `trade_engine.setup/mk` formülünün JS kopyası (`pfFormulHesap`, günlük mumlar `mtf/<t>.json`; LONG stop min(son 3 dip, EMA20)−0,2ATR, R≥0,6ATR, H1 = +0,8R üstü ilk zigzag direnci yoksa +1,5R, H2 = max(+2,5R, sonraki direnç)). Python ile 30 rastgele durumda birebir. `src`='Kurulum formülü' (`pfFormulMu`), kartta "Seviyeler: kurulum formülü (bugün kurulum yok)", formda sınama sonucu. Motor ABD sınadı (formul_sinama.py, 1990-2026 kurulumsuz giriş: 10g %+0,5, 40g %+1,0, her on yılda artı); kalıyor. Formül mü seviyesiz tut mu: erdem'in kararı (Koordinatör'de). Analizde gerçek kurulum çıkınca seviyesiz kart `Seviye hazır` + bildirim. `suggest`/`guessKind`/`bldAc` eksik pencereye dayanıklı.
- Bildirim = durum satırı: `pfCheck` durum değişince (ilk hesap sessiz, `Elinde tut` ve `STOP UZAK` bildirilmez, aynı durum 24 saatte bir) `notify` + Bildirimler kaydı. 1. ve 2. hedef bir kez görülünce kalıcı (`hit.t1/t2`). Arka plan (`engine/alerts.py`) seviye mesajları aynı metinlerle (Sat · stop geldi / Yarısını sat · kalanı tut / Sat · 2. hedef geldi).
- Yeni (13 Ara, erdem): portföy kartında Stop/H1/H2'nin kullanıcının KENDİ alış fiyatına göre yüzdesi (`pfKp`, SHORT'ta ters). Tasarım'ın `kp` yardımcısı main'de olmadığı için portföy bölümünde ayrı küçük yardımcı; ikisi birleşince `kp`'ye geçirilebilir.

- 14 Ara: Portföy boş mesajında pazar adı dile göre (`pfPzAd`): EN "Crypto portfolio has no positions.", TR "Kripto portföyünde…" (çelişki taraması 106).
- 14 Ara (erdem: stoplar çok düşük): Neden: `suggest()` trade/serbest pozisyonda kurulum yoksa uzun vade kademe planına düşüyordu; o stop en derin alım kademesinin 1 ATR altı (longterm.json'da fiyatın medyan %19, %10–37 altı). Düzeltme: amaç (form: "Ne için aldın?") seviyeyi belirler; trade için yalnız pencere kurulumu → başka pencere → günlük swing, kademe stopu asla; uzun vade için kademe planı (12 ay sınaması). Amaç değişince seviyeler yeniden dolar. Eski pozisyonlar ezilmez: kart "STOP UZAK" der ve önerilen stopu gösterir (`pfDerinStop`; elle değiştirilen stop `srcStop` farkıyla işaretlenmez).

- Gerçek telefonda deneme (bildirim, otomatik gönderim, takip kartı). Bulut oturumundan site açılamıyor; testler sahte veriyle.
- SHORT pozisyonlarda güncel direnç verisi motorda yok; SHORT için yalnız girişe stop çekme önerilir.
- İstenirse: kapanan pozisyonların CSV dışa aktarımı, yüzde hareket alarmı, "alım bölgesine girince alarm", bildirim saati ayarı.

## Diğer kollara notlar
- Analist (kol/analist): Analist hedefleri bölümü `pzDir(pz)+'analist.json'` → `hedef = {tarih, gun, liste:[{t,kurum,eski,yeni,tav,tarih,n?}]}` okur (ABD data/, BIST data/bist/; Genel ikisini birleştirir; summary.analist_hedef yedek). `gun` gösterim penceresi.
- Ürün/Tasarım: Bildirimler sayfasının kalıcı yeri sizin kararınız (üst çubukta zil + yeni sayısı `bldYeni()`, ya da Daha fazla menüsü `go('bildirim')`). Şimdilik yalnız Portföy sayfası üstünde bağlantı var. sw.js notificationclick'e `data.u` ile adres açma eklendi (Direktör dosyası, 1 satır).
- Ürün/Tasarım: takip satırında AL/TUT kurulum için doğrudan "＋ Aldım" düğmesi faydalı olur: `pfNew(k.t,k.w)` seviyeleri takip kaydından doldurur. takipRow'a dokunmadım.
- Direktör: kırılım bildirimi `kol/motor-abd` (takip.py `tetiklenen`) yayınlanınca çalışır; o yoksa sessizce hiçbir şey göndermez.
- Motor: uzun vade üyelerinde ilk hedef çoğu zaman fiyatın yalnız %3–7 üstünde (ilk direnç), stop %15–35 altında; kartta risk/getiri ters görünüyor. 12 ay sınaması "en üst hedef"i kullanıyor; `targets` listesine üst hedefler de konursa portföy H2 olarak gösterir.
- Ürün/Direktör: aynı çeviri sorunu portföy dışında da var: `PZL` (app.js ~30, `pzTag` rozetleri Genel'de "KRİPTO" yazar, EN'de de) ve haberler sayfasındaki portföy boş mesajı (`PZL[MK]+' portföyünde pozisyon yok.'`, ~1068). Benim alanım değil, dokunmadım; `pfPzAd` örnek alınabilir.
- Direktör: APPV / sw.js'e bu turda dokunmadım (README: sürümü Direktör artırır). Önceki turda 85'e çıkarmıştım; main'deki 90 geçerli.
- Tasarım: `rzK` portföy eşlemeleri yeni durum satırlarına göre değişti (SÜRE UZADI, SÜRE DOLDU, STOP UZAK, YARISINI SAT, STOP YÜKSELDİ, TUT). `basit.js` `pfGuide(x,p).a/.why/.gun/.tk` okuyabilir; Uzman terimleri Stop / 1. hedef; Basit'te "Zarar kes" değişimi sizde. `better(x,p,v)` artık global yardımcı.
- Motor: `S.sure_sonu.kural` değişirse (ör. yarısını sat) portföy kartı da güncellenmeli; buraya not düşün.
- Güvenlik: GitHub anahtarı telefonda localStorage'da; yalnız bu depoya sınırlı ince ayarlı anahtar kullanılmalı.
