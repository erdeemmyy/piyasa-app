# Algoritma araştırma ve test kolu (kol/algoritma) — Ar-Ge ve Kalite Müdürlüğü lideri

Kural: kanıtlanmamış kural motora girmez. erdem: "daha iyi sonuç verenle devam et", "iyi çalışmalar direk entegre edilsin" (açıkça iyi → bağla, sınırda → sor).
Ayrıntılar ve eski sınamalar: `arsiv/algoritma.md`. Sonuç tabloları: `engine/algoritma/sonuclar/`.

## Durum (15 Ara 2026)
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

## Gece 17 Ara (16 Ara gecesi): işsizlik dönüşüyle erken yeniden giriş — SINIRDA, motora girmedi (`issdonus.py`, `sonuclar/issdonus_*.csv`)
- İzleme (veri 16 Ara, işsizlik FRED kapalı → önbellek, son değer Kas 2026): KÖTÜLEŞME yok, ABD İÇERİDE KAL. 3y Sharpe kural 0,75 / al-tut 0,91 (fark 0,16);
  BIST bist_kod+anahtar −0,35 / al-tut −0,23 (fark 0,12, dünkü 0,16'dan iyi).
- Hipotez: işsizlik tepe yapıp düşmeye başlayınca "kötü" koşulu biter (ortalamanın altına inmeyi beklemez). 2 taban × 12 aday
  (son 6/12 ay tepesinden d{0,2 0,3 0,5} aşağı; 3/6 ay öncesinden d{0 0,2 0,3} aşağı). Seçim 1963-2000 ile; aile topluluğu raporlandı.
| S&P 500 (yıllık / düşüş / Sharpe) | 1990-2000 | 2001-13 | 2014-26 | son 3y | 2001-26 |
|---|---|---|---|---|---|
| v1 etkin | %11,4 / 0,83 | %7,3 / −21 / 0,61 | %9,2 / 0,61 | %9,7 / 0,75 | %8,3 / −34 / 0,61 |
| v1 + seçilen (3 ay öncesinden düşük) | %11,7 / 0,85 | %6,7 / −30 / 0,54 | %10,0 / 0,64 | %13,0 / 0,87 | %8,3 / −34 / 0,59 |
| v1 + topluluk | %11,5 / 0,84 | %7,5 / −21 / 0,62 | %9,4 / 0,61 | %10,2 / 0,77 | %8,4 / −34 / 0,61 |
| v2 (kapalı) | %11,3 / 0,81 | %6,5 / −28 / 0,51 | %10,6 / 0,67 | %14,5 / 0,95 | %8,5 / −34 / 0,60 |
| v2 + seçilen (12 ay tepesinden 0,2 aşağı) | %11,5 / 0,82 | %6,9 / −27 / 0,53 | %10,7 / 0,67 | %14,5 / 0,95 | %8,8 / −34 / 0,61 |
- v1'de seçilen aday 2001-13'te açıkça kötü (2008 öncesi/sırasında erken giriş, düşüş −21 → −30) → red. Etkin kural değişmedi.
- v2'de seçilen aday her dönemde eşit ya da biraz iyi, Dow/Russell/Nasdaq'ta da Sharpe +0,01-0,04 (Nasdaq 2001-13 düşüş 1 puan kötü).
  AMA fark neredeyse tamamen tek olaydan (2002, 43 gün); d=0,3'te etki sıfır (parametreye kırılgan); 1990-92'de yalnız 11 gün erken. Sınırda: motora girmez.
  v2 için erdem karar verirse bu ek ayrıca sorulmaz, v2 tek başına sunulur. 1990-92 geç dönüşü işsizlikle de düzelmiyor; bu iki yol kapandı.

## Gece 18 Ara (17 Ara gecesi): seçici kredi tetiği v1 ve v2 tabanında — SINIRDA/RED, motora girmedi (`kredi_v2.py`, `sonuclar/kredi_v2_ozet.csv`)
- İzleme (veri 17 Ara; işsizlik FRED 403 → önbellek, son değer Kas 2026; BAA10Y önbellekte 10 Ara'ya kadar): KÖTÜLEŞME yok, ABD İÇERİDE KAL.
  3y Sharpe kural 0,82 / al-tut 0,97 (fark 0,15); BIST −0,40 / al-tut −0,25 (fark 0,15, eşik 0,20; dün 0,12 → biraz kötüleşti, izleniyor). 1y: kural %3,7 vs al-tut %5,8.
- Hipotez: BAA10Y 20 günde ≥%30 sıçrar + fiyat SMA200'ün %5 altı → ani çıkış (14 Ara merkez değerleri, ayar yok; 27 adaylık aile topluluğu şans ölçüsü).
| S&P 500 (yıllık / düşüş / Sharpe) | 1990-2000 | 2001-13 | 2014-26 | 2001-26 |
|---|---|---|---|---|
| v1 etkin | %11,4 / −19 / 0,83 | %7,3 / −21 / 0,61 | %9,5 / −34 / 0,62 | %8,4 / −34 / 0,61 |
| v1 + kredi | %10,9 / −19 / 0,80 | aynı | %9,2 / −25 / 0,66 | %8,3 / −25 / 0,63 |
| v2 (kapalı) | %11,3 / −19 / 0,81 | %6,5 / −28 / 0,51 | %10,9 / −34 / 0,69 | %8,7 / −34 / 0,61 |
| v2 + kredi | %10,8 / −19 / 0,78 | aynı | %10,6 / −25 / 0,72 | %8,5 / −28 / 0,62 |
- Tetik 2001-13'te hiç fark yaratmıyor (2008'i işsizlik zaten yakalıyor); 2014-26 kazancının tamamı tek olay (2020: düşüş −34 → −22, ama 2020 getirisi %11,5 → %7,9).
  1990-2000'de Sharpe −0,03 (yanlış çıkışlar). Nasdaq'ta 2001-26 Sharpe düşüyor (0,63 → 0,61), Dow/Russell'da düşüş azalıyor. Topluluk merkezden kötü.
  → "her yarıda Sharpe yüksek" şartı yok. 14 Ara sonucu v2'de de aynı. 2020 tipi çöküş maddesi kapandı (tek olaya dayalı, getiri bedeli var).

## Bekleyen işler
- 2020 tipi ani çöküş: kredi tetiği v1 (14 Ara) ve v2 (18 Ara) tabanında sınırda; kapandı.
- 1990-92 geç dönüş: fiyat (16 Ara) ve işsizlik dönüşü (17 Ara) denendi, ikisi de düzeltmedi. Kapandı; yeni fikir gelirse açılır.
- SIRADAKİ: ABD hisse kararı (tf_an) öngörüsüz: göreli güç / SMA200 tabanlı alternatif puan. wl_analyze sınıflarının getirisi. Formasyon (ikili dip, TOBO).
- BIST: bist_kod ileriye dönük kayıt, TL faizli çerçeve, sektör/XU030.

## Diğer kollara notlar
- **Direktör/Motor-ABD (15 Ara):** v2 bir süre dalda etkindi (d6c4b5d), erdem kararıyla geri alındı: etkin kural v1, `yon.py` 13 Ara hâliyle aynı.
  `buyume_trend.py`'ye yalnız `SURUM` anahtarı ve `sinyaller(..., surum=)` parametresi eklendi. Birleştirirken `SURUM = 1` kalmalı. Birleştirmede yon.py piyasa bloğunu koruyun; `dt_durum.json` anahtarı `^GSPC_onceki` (eski model sinyali) duruyor.
- `engine/algoritma/` yalnız araştırma kodu, run_all.sh'e eklenmez. Okunan motor dosyaları: dt_poz.py, bist_kod/sonuclar/oos_*.csv, wl_list.py, trade_engine.py, yon2.py, tf_an.py.
- Motor ABD / Tasarım: ABD'de tf_an AL/BEKLE/ALMA etiketi "al sinyali" gibi sunulmamalı (sınamada öngörüsüz); BIST'te çalışıyor.
- Swing long filtresi (13 Ara): BIST'te trend vs yon2 net kazanan yok; ABD'de piyasa filtresi işlem başına R'yi değiştirmiyor (ayrıntı arşivde).
