# Algoritma araştırma ve test kolu (kol/algoritma) — Ar-Ge ve Kalite Müdürlüğü lideri

Kural: kanıtlanmamış kural motora girmez. erdem: "daha iyi sonuç verenle devam et", "iyi çalışmalar direk entegre edilsin" (açıkça iyi → bağla, sınırda → sor).
Ayrıntılar ve eski sınamalar: `arsiv/algoritma.md`. Sonuç tabloları: `engine/algoritma/sonuclar/`.

## Durum (20 Ara 2026)
- **ABD piyasa kuralı = büyüme-trend v1 (etkin)**: çık = S&P SMA200 altı **ve** işsizlik 12 aylık ortalamasının üstünde (`engine/buyume_trend.py`, `SURUM = 1`).
  **v2 (Sahm tipi: işsizlik 12 ay dibinden ≥0,5 puan yukarıda) kodda var ama KAPALI**: erdem 15 Ara "1990'a kadar sınansın, sonra" dedi; onaysız `SURUM = 2` yapılmaz.
  1990-2026 tablo (4 endeks, al-tut / v1 / v2): `engine/algoritma/sonuclar/bt2_tablo_1990.md`.
- BIST piyasa: mevcut modelden (bist_kod) iyisi bulunamadı (teknik, kur, küresel filtreler örneklem dışında çalışmadı).
- Gece görevi (02:35 TR): `algoritma/gece.py` izleme + tek hipotez. FRED bu ortamda kapalı, önbellek kullanılıyor; Actions'ta açık.

## Büyüme-trend v2 adayı (15 Ara, KAPALI, erdem: "her aralığı düzeltecek şekilde tekrar kurgula", "1990'a kadar test et") — `bt2.py`, `bt2_dogrula.py`
360 aday (SMA 150/200/250 × işsizlik koşulu × fiyat tamponu × 5 politika), seçim 1963-2000 ile. **2001-13, 2014-26 ve son 3 yılın üçünde birden al-tuttan
iyi olan aday yok (0/360, geriye bakarak bile).** Çıkış yapan her kural boğa yıllarında biraz geri kalıyor. Sahm tipi koşul en az geri kalan ve parametreye dayanıklı aile.
| S&P 500 yıllık (düşüş) | 1963-89 | 1990-2000 | 2001-13 | 2014-26 | son 3 yıl | 2001-26 |
|---|---|---|---|---|---|---|
| Al-tut | %6,6 (−48) | %12,7 (−20) | %2,6 (−57) | %10,8 (−34) | %14,1 | %6,6 / −%57 / 0,43 |
| v1 (ortalama üstü) | %6,6 (−34) | %11,4 | %7,3 (−21) | %9,2 | %9,8 | %8,3 / −%34 / 0,61 |
| **v2 (Sahm 0,5)** | %6,7 (−34) | %11,3 | %6,5 (−28) | %10,7 | %14,6 | %8,5 / −%34 / 0,60 |
- v2 geride kaldığı dönemler: 1990-2000 (−1,4 puan; 1990-92 resesyonu sonrası geç dönüş) ve 2014-26 (−0,1/−0,2, tamamı 2020: çöküşte içeride, toparlanmada kısmen dışarıda).
- Nasdaq / Dow / Russell 2014-26 ve son 3 yılda v2 v1'den iyi (Nasdaq son 3y %17,7 vs al-tut %16,6); 2001-13'te v1 daha iyi (Nasdaq düşüş −48 vs −36).
- Nakit faizi (bono) eklenince bütün kurallar ~0,3-0,5 puan iyileşir; motor sınaması nakdi 0 sayıyor.

## Denetim #09 (issue #10, 20 Ara)
- Doğrulama betiği `engine/algoritma/denetim10.py`, sonuç `sonuclar/denetim10.txt`. Kural değişmedi.
- BIST oos_*.csv zaten ısınma sonrası; ikinci 500 gün ısınma 126/192 veriyor, doğrusu 105/305. Eski bist_kod+anahtar bulgusu (%3,3) geçersiz.

## Gece 20 Ara (19 Ara gecesi): wl_analyze sınıfları sonraki getiriyi ayırıyor mu — AL tarafı RED, motora girmedi (`wl_sinif.py`, `sonuclar/wl_sinif_*`)
- İzleme (veri 18 Ara kapanışı, hafta sonu; işsizlik FRED 403 → önbellek piyasa_yonu/data/fred.csv): KÖTÜLEŞME yok, ABD İÇERİDE KAL.
  3y Sharpe kural 0,84 / al-tut 0,99 (fark 0,15); 1y %6,5 vs %8,6. BIST −0,33 / al-tut −0,19 (fark 0,14, eşik 0,20).
- Yöntem: motorun `wl_analyze.analyze()` fonksiyonu değiştirilmeden, her tarihte yalnız son 320 günlük veriyle; 20 günde bir; ölçü 20g sonraki getiri,
  endekse göre fazla, aynı tarihteki evren ortalamasından fark (puan). Evren rs_puan/tfan_karar ile aynı (BIST 275, ABD 274); 40,9 bin / 66,7 bin gözlem.
| Evren ortalamasından fark, 20g (puan) | BIST 2011-18 | BIST 2019-26 | ABD 2003-13 | ABD 2014-26 |
|---|---|---|---|---|
| SWING LONG (~%5) | −0,14 | −0,66 (t −1,5) | −0,24 | −0,12 |
| ALIM BÖLGESİNDE (~%15) | −0,09 | −0,05 | −0,02 | −0,07 |
| TEKNİK OLUMLU (~%12) | +0,03 | +0,13 | −0,57 (t −2,1) | −0,12 |
| ZAYIF / BEKLE (~%16) | **−0,69 (t −3,2)** | **−1,86 (t −3,3)** | +0,36 | +0,05 |
| SWING SHORT (~%3) | −1,34 | −0,59 | +1,52 | +0,72 |
| tscore üst %33 − alt %18 | +0,64 | +1,44 | −0,54 | −0,24 |
| (karşılaştırma) tf_an AL−ALMA, 19 Ara | +1,05 | +1,92 | −0,56 | −0,30 |
- **AL tarafındaki üç sınıfın hiçbiri ortalamayı geçmiyor**, iki piyasada da; SWING LONG her dönemde eksi. "SWING LONG / ALIM BÖLGESİNDE" etiketi getiri üstünlüğü göstermiyor.
- **BIST'te ZAYIF / BEKLE çalışıyor** (iki yarıda eksi, t>3; 60g'de −1,5 / −5,3): kaçınma etiketi olarak anlamlı. 1. yarıda seçilen "en iyi" sınıf (TEKNİK OLUMLU) 2. yarıda +0,13 → şans.
- tscore BIST'te çalışıyor ama tf_an'dan zayıf (iki yarıda da geride). ABD'de hepsi ≈0/ters (bugünkü evren, hayatta kalma yanlılığı; 19 Ara ile aynı engel).
- Karar: motor değişmedi (mevcut kuralı açıkça geçen bir şey yok). Öneri: sınıf etiketleri getiri sinyali gibi sunulmasın; BIST'te ZAYIF / BEKLE "kaçın" anlamında doğru.

## Gece 19 Ara (18 Ara gecesi): ABD hisse kararı için fiyat tabanlı alternatif puan — RED, motora girmedi (`rs_puan.py`, `sonuclar/rs_puan_*`)
- İzleme (veri 18 Ara kapanışı; işsizlik FRED 403 → önbellek piyasa_yonu/data/fred.csv): KÖTÜLEŞME yok, ABD İÇERİDE KAL.
  3y Sharpe kural 0,84 / al-tut 0,99 (fark 0,15); 1y %6,5 vs %8,6. BIST −0,35 / al-tut −0,23 (fark 0,12, dünkü 0,15'ten iyi; eşik 0,20).
- Hipotez (1b): tf_an yerine göreli güç / SMA200 / 52h zirve tabanlı puan. 9 aday (12-1 ay, 6 ay, 3 ay getiri, SMA200 uzaklığı, 52h zirveye yakınlık,
  kaba trend, 1 ay tersine dönüş, düşük oynaklık, birleşik), tf_an ile aynı evren (ABD 274, BIST 275), aynı paylar (üst %33,5 AL, alt %17,7 ALMA), 10 günde bir.
| AL−ALMA, 20 iş günü endekse göre fazla getiri (puan) | ABD 2003-13 | ABD 2014-26 | BIST 2011-18 | BIST 2019-26 |
|---|---|---|---|---|
| tf_an (mevcut) | −0,56 | −0,30 | +1,05 | +1,92 |
| 1. yarıya göre seçilen (ABD: 1 ay ters, BIST: kaba trend) | +0,08 | −0,33 | +1,70 | +1,21 |
| 6 ay getiri / SMA200 uzaklığı | −0,44 / −0,48 | −0,06 / −0,07 | +0,97 / +0,93 | +1,84 / +2,09 |
| Aile ortalaması (9 aday) | −0,54 | −0,51 | +0,69 | +1,23 |
- **ABD: hiçbir fiyat puanı çalışmıyor** (9 adayın 8'i iki yarıda da eksi; sıra korelasyonu ≈0). 2020-26'da momentum adayları yıllık +0,0..+0,2 (gürültü).
  Neden büyük olasılıkla evren: bugünün listesi, batan şirketler yok → kaybedenler toparlanmış görünür (momentumun aleyhine). Bu veriyle ABD hisse puanı ölçülemez;
  önce batan şirketleri içeren veri gerekli (Algoritma sınama kolu da aynı sonuca vardı: Norgate/Sharadar önerisi).
- **BIST: momentum çalışıyor ama tf_an'ı geçmiyor** (seçilen aday 2. yarıda +1,21 < tf_an +1,92; SMA200 uzaklığı +2,09 ama 1. yarıda +0,93 < +1,05). Değişiklik yok.
- Karar: motor değişmedi. ABD'de tf_an etiketi hâlâ "sınanmamış" sunulmalı (15 Ara notu geçerli).

## Bekleyen işler
- 2020 tipi ani çöküş: kredi tetiği v1 (14 Ara) ve v2 (18 Ara) tabanında sınırda; kapandı.
- 1990-92 geç dönüş: fiyat (16 Ara) ve işsizlik dönüşü (17 Ara) denendi, ikisi de düzeltmedi. Kapandı; yeni fikir gelirse açılır.
- ABD hisse puanı (tf_an alternatifi): 19 Ara red; batan şirketli veri olmadan yeniden açılmaz.
- wl_analyze sınıfları: 20 Ara gecesi sınandı; AL tarafı red, BIST ZAYIF/BEKLE çalışıyor.
- SIRADAKİ: formasyon (ikili dip, TOBO) BIST tarafında; BIST'te tf_an + ZAYIF/BEKLE birleşimi (tf_an ALMA ile örtüşme ölçülsün).
- BIST: bist_kod ileriye dönük kayıt, TL faizli çerçeve, sektör/XU030.

## Diğer kollara notlar
- **Direktör/Motor-ABD (15 Ara):** v2 bir süre dalda etkindi (d6c4b5d), erdem kararıyla geri alındı: etkin kural v1, `yon.py` 13 Ara hâliyle aynı.
  `buyume_trend.py`'ye yalnız `SURUM` anahtarı ve `sinyaller(..., surum=)` parametresi eklendi. Birleştirirken `SURUM = 1` kalmalı. Birleştirmede yon.py piyasa bloğunu koruyun; `dt_durum.json` anahtarı `^GSPC_onceki` (eski model sinyali) duruyor.
- `engine/algoritma/` yalnız araştırma kodu, run_all.sh'e eklenmez. Okunan motor dosyaları: dt_poz.py, bist_kod/sonuclar/oos_*.csv, wl_list.py, trade_engine.py, yon2.py, tf_an.py.
- Motor ABD / Tasarım (20 Ara): wl_analyze sınıfları (SWING LONG, ALIM BÖLGESİNDE, TEKNİK OLUMLU) sınamada ortalamayı geçmiyor; getiri sinyali gibi sunulmasın. BIST'te ZAYIF / BEKLE kaçınma olarak doğru.
- Motor ABD / Tasarım: ABD'de tf_an AL/BEKLE/ALMA etiketi "al sinyali" gibi sunulmamalı (sınamada öngörüsüz); BIST'te çalışıyor.
- Swing long filtresi (13 Ara): BIST'te trend vs yon2 net kazanan yok; ABD'de piyasa filtresi işlem başına R'yi değiştirmiyor (ayrıntı arşivde).
