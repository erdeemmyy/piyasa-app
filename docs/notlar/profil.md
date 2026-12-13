> **ORGANİZASYON DEĞİŞTİ (2026-12-13, Direktör):** `kol/koordinator` dalındaki `docs/notlar/README.md` ve `docs/notlar/mudurluk-motor.md` dosyalarını oku (main'e girene kadar `git show origin/kol/koordinator:docs/notlar/README.md`). Bundan sonra yalnız README, kendi müdürlük dosyan ve bu notu oku. Bu notu ~60 satıra indir, eski kısımları `docs/notlar/arsiv/profil.md` dosyasına taşı ve bu kutuyu sil.

# Profil kolu (şirket tanıtımı) · dal: kol/profil

İstek: "Hisselerin ne yaptıkları, ürünleri, geliştirdikleri şeyler" yazısı her hissede görünsün (ABD + BIST).

## Neden bazı hisselerde yoktu (aslında hiçbirinde yoktu)
1. `engine/profil.py` 12.12.2026 paketinde yeni geldi; o günkü Piyasa çalışmasında **hiç profil yazılmadı**:
   `şirket profili çekilemedi (ilk 24 isteğin hepsi başarısız): ['ValueError'] · bekleyen 7453`.
   Sebep: profil.py, Yahoo'yu yoğun kullanan `all_stocks.py`'den hemen sonra çalışıyor; Yahoo bu noktada
   kısıtlıyor (401 Invalid Crumb / Too Many Requests) ve `.info` boş dönüyor. Kod ilk grup başarısızsa hemen bırakıyordu.
2. Önbellek (`engine/profil.json`) kalıcı olamıyordu: `run_all.sh` içindeki `git add $(ls ... fundcache)` satırı
   `fatal: pathspec 'fundcache:'` hatasıyla düşüyor (kol/koordinator'daki `ls -d` düzeltmesi bunu çözüyor).
   Önbellek kaydedilmeyince her çalışma sıfırdan ve 3 dakikayla başlıyordu; en iyi durumda bile yalnız ilk birkaç yüz hisse dolardı.
3. Arayüz: işlem listesinden açılan hisse ekranı (`openTrade`) şirket kartını hiç göstermiyor; yalnız normal hisse ekranı (`openStock`) gösteriyor.

## Yapılanlar (yalnız engine/profil.py ve engine/profil.json)
- **Önbellek önceden dolduruldu**: `python profil.py --tohum` (geçici iş akışı `profil-tohum.yml` ile GitHub'da) SEC listesindeki
  tüm ABD hisseleri, Yahoo tarayıcısındaki tüm BIST hisseleri (606) ve kripto evreni için Yahoo profili çekildi; `engine/profil.json` dalda
  (ABD+BIST 9.880 şirketin açıklaması var; SEC listesinde olup Yahoo'da hiç verisi olmayan ~470 sembol boş). Böylece Actions'ta her gün yalnız yeni hisseler ve
  180 günü geçen kayıtlar çekilecek (günde birkaç düzine), Yahoo kısıtlasa bile tüm detay dosyalarına önbellekten yazılır.
- profil.py: ilk grup boş dönerse 20 sn ve 60 sn bekleyip 2 iş parçacığıyla yeniden dener.
- Önbellek satır başına bir hisse yazılıyor (geçerli JSON, sıralı) → günlük değişiklik git'te küçük fark.
- Özet en fazla ~1200 karakter, cümle sonunda kesiliyor (ilk cümleler zaten ne iş yaptığını ve ürünleri anlatıyor). Dosya boyutu ~10-12 MB.
- Kripto da kapsamda: profil.py artık `docs/data/kripto/t` dosyalarına da yazıyor. Yahoo'nun kripto metni kısa ve kalıp
  (CoinMarketCap tarzı); içindeki eskiyen sayılar (arz, son fiyat, hacim, "more information") atılıyor, ad sonundaki " USD" kaldırılıyor.
  Bazı coinlerde geriye yalnız "X is a cryptocurrency launched in 20xx" gibi tek cümle kalıyor; CoinGecko gibi daha zengin kaynaklar bu ortamın ağında kapalı.

## Bekleyen işler / diğer kollara notlar
- **Koordinatör**: main'e birleştirmeden önce `.github/workflows/profil-tohum.yml` dosyasını sil (geçici, yalnız kol/profil'de çalışır).
- **Koordinatör**: `run_all.sh` `ls -d` düzeltmesi (sende) birleşmeden profil.json kalıcı olmaz. run_all.sh'e dokunmadım.
- **Koordinatör / Tasarım** (`docs/app.js`, dokunmadım): işlem listesinden açılan ekranda da şirket kartı görünsün diye
  `openTrade` içindeki şu satır:
  `$('#tsec').innerHTML=sections(D,ALL[s.t]||{},null,false);`
  şöyle olmalı:
  `$('#tsec').innerHTML=profHTML(D)+sections(D,ALL[s.t]||{},null,false);profTR(D).then(ok=>{if(ok&&detail&&detail.t===s.t&&$('#profoz'))$('#profoz').textContent=PRC[D.prof.oz]});`
  Uygulanırsa APPV (app.js) ve sw.js önbellek adı birlikte artırılmalı.
- Ana listede olmayıp "analiz yok" kalan hisselerin detay dosyası yok; onlarda profil de görünmez (detay ekranı zaten açılmıyor).
- Tohumlamada Yahoo ~2000 istekte bir kısıtlayabiliyor; tohum bekleyip devam ediyor. Yeni giren hisseler günlük çalışmada eklenir.
