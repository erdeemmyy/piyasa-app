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

## Gece 16 Ara (15 Ara gecesi): dönüş hızlandırma — REDDEDİLDİ, motora girmedi (`algoritma/donus.py`, `sonuclar/donus_*.csv`)
- İzleme: KÖTÜLEŞME yok (veri 15 Ara, işsizlik FRED kapalı → önbellek). ABD durum İÇERİDE KAL. 3y Sharpe kural 0,72 / al-tut 0,88 (eşik 0,20, fark 0,16).
  BIST 3y Sharpe bist_kod+anahtar −0,35 / al-tut −0,20 (fark 0,16, eşiğe yakın; izlenecek).
- Hipotez: çıkış döneminde fiyat SMA k üstüne çıkıp dönem dibinden ≥x yükselince erken yeniden gir (1990-92 / 2020 geç dönüş). 2 taban (v1, v2) × k{20,50,100,150} × x{0..20%}.
  1963-2000 ile seçilen: iki tabanda da k=150 x=10. Aile topluluğu da raporlandı.
| S&P 500 (yıllık / düşüş / Sharpe) | 1990-2000 | 2001-13 | 2014-26 | 2001-26 |
|---|---|---|---|---|
| v1 etkin | %11,4 / −19 / 0,83 | %7,3 / −21 / 0,61 | %9,1 / −34 / 0,60 | %8,2 / −34 / 0,60 |
| v1 + dönüş k150 x10 | %11,5 / −19 / 0,84 | %7,3 / −22 / 0,60 | %9,1 / −34 / 0,60 | %8,2 / −34 / 0,60 |
| v1 + topluluk | %11,4 | %7,1 / −27 / 0,57 | %9,2 / 0,61 | %8,2 / −34 / 0,59 |
| v2 + dönüş k150 x10 | %11,4 / 0,81 | %6,7 / −29 / 0,52 (v2 0,51) | %10,5 / 0,67 (aynı) | %8,6 / −34 / 0,60 |
- S&P'de 2001-13 Sharpe düşük, düşüş büyük → "açıkça geçer" şartı yok. Nasdaq/Russell'da +0,3-0,8 puan, Dow'da ~aynı. Hızlı k (20/50) 2001-13'te
  düşüşü −40'a çıkarıyor (2008 ayı piyasası rallilerinde yeniden giriş). 1990-92 geç dönüşü bu yolla düzelmiyor (+0,1 puan). Fikir kapandı.

## Bekleyen işler
- 2020 tipi ani çöküş: seçici kredi tetiği (14 Ara, sınırda: düşüş ~10 puan az, getiri 0,1-0,4 puan düşük) v2 ile yeniden.
- 1990-92 geç dönüş: fiyat tabanlı hızlandırma denendi (16 Ara, red); kalan yol: işsizlik dönüşü (12a ortalamanın altına inme yerine düşüş eğilimi).
- ABD hisse kararı (tf_an) öngörüsüz: göreli güç / SMA200 tabanlı alternatif puan. wl_analyze sınıflarının getirisi. Formasyon (ikili dip, TOBO).
- BIST: bist_kod ileriye dönük kayıt, TL faizli çerçeve, sektör/XU030.

## Diğer kollara notlar
- **Direktör/Motor-ABD (15 Ara):** v2 bir süre dalda etkindi (d6c4b5d), erdem kararıyla geri alındı: etkin kural v1, `yon.py` 13 Ara hâliyle aynı.
  `buyume_trend.py`'ye yalnız `SURUM` anahtarı ve `sinyaller(..., surum=)` parametresi eklendi. Birleştirirken `SURUM = 1` kalmalı. Birleştirmede yon.py piyasa bloğunu koruyun; `dt_durum.json` anahtarı `^GSPC_onceki` (eski model sinyali) duruyor.
- `engine/algoritma/` yalnız araştırma kodu, run_all.sh'e eklenmez. Okunan motor dosyaları: dt_poz.py, bist_kod/sonuclar/oos_*.csv, wl_list.py, trade_engine.py, yon2.py, tf_an.py.
- Motor ABD / Tasarım: ABD'de tf_an AL/BEKLE/ALMA etiketi "al sinyali" gibi sunulmamalı (sınamada öngörüsüz); BIST'te çalışıyor.
- Swing long filtresi (13 Ara): BIST'te trend vs yon2 net kazanan yok; ABD'de piyasa filtresi işlem başına R'yi değiştirmiyor (ayrıntı arşivde).
