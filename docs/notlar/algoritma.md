# Algoritma araştırma ve test kolu (kol/algoritma) — Ar-Ge ve Kalite Müdürlüğü lideri

Kural: kanıtlanmamış kural motora girmez. erdem: "daha iyi sonuç verenle devam et", "iyi çalışmalar direk entegre edilsin" (açıkça iyi → bağla, sınırda → sor).
Ayrıntılar ve eski sınamalar: `arsiv/algoritma.md`. Sonuç tabloları: `engine/algoritma/sonuclar/`.

## Durum (24 Ara 2026)
- **ABD piyasa kuralı = büyüme-trend v1 (etkin)**: çık = S&P SMA200 altı **ve** işsizlik 12 aylık ortalamasının üstünde (`engine/buyume_trend.py`, `SURUM = 1`).
  **v2 (Sahm tipi: işsizlik 12 ay dibinden ≥0,5 puan yukarıda) kodda var ama KAPALI**: erdem 15 Ara "1990'a kadar sınansın, sonra" dedi; onaysız `SURUM = 2` yapılmaz.
  1990-2026 tablo (4 endeks, al-tut / v1 / v2): `engine/algoritma/sonuclar/bt2_tablo_1990.md`.
- BIST piyasa: mevcut modelden (bist_kod) iyisi bulunamadı (teknik, kur, küresel filtreler örneklem dışında çalışmadı).
- **20 Ara Rebound sınaması** (`algoritma/rejim/`, RAPOR.md): üçüncü taraf rejim tablosu ("MARKET CONTEXT") tanımı açıkta yok (ücretli topluluk aracı). Açık eşdeğer (SMA200 uzaklığı) 240 varyantın 108'inde 10 günü tutuyor → belirlenemez. "3 gün Rebound" küçük örneklem, dönemler arası karışık, QQQ tüm günlerin altında → bağlanmadı; erdem kararı.
- **20 Ara issue #19/4** (`algoritma/denetim19/`): dt_poz.adim artık `etiket` döndürüyor (gerçek ağırlıktan; w<1 iken asla 'tam'), yon.py piyasa_poz/poz[4]. Ağırlık/kod/bayraklar 1961-2026 bayt bayt aynı. Denetçinin vakası canlı kuralda 0 gün (büyüme-trend'de aynı gün tepe+dip yok), ama 170 günde (31 dönem, son 2026-04-08…14) ekran uyarı sürerken 'Uyarı sona erdi' diyordu. Tasarım pz[4]'ü kullanmalı. erdem onayı bekleniyor.
- **20 Ara değerleme puanı** (`algoritma/deger/`, RAPOR.md): üçüncü taraf 'ucuz/pahalı' göstergesinin açık karşılığı (Shiller F/K, CAPE, temettü, ey−faiz yüzdeliği; hisse SEC ilk açıklanan kâr). 1990 sonrası endekste ayırmıyor, canlı kurala eklenince getiri düşüyor; hisse listelerinde katkısız → bağlanmadı, erdem kararı, ChatGPT incelemesi.
- **21 Ara issue #21** (`algoritma/dusus20/`, ön kayıt PLAN.md 7d5ebb5, RAPOR.md): SPY 20 seansta %5 düşüş olasılığı. Ön kayıtlı model (VIX + aşağı yarı-sapma + oynaklık primi + 200g uzaklık) VIX'ten iyi sayılmaz (^GSPC 2000-26 ΔBrier +4,8×10⁻⁴, aralık −11…+20; 2000-07 kötü). Adaylar A6/A7 umut verici ama aralıkları 0'ı içeriyor. Yalnız araştırma, bağlanmadı.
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

## Gece 24 Ara: BIST'te nakit TL faizi kazanırsa çıkış uyarıları al-tutu geçiyor mu — RED, motora girmedi (`bist_tl_faiz.py`, `sonuclar/bist_tl_faiz_*`)
- İzleme (ABD verisi 23 Ara, BIST 21 Ara; işsizlik FRED kapalı → önbellek piyasa_yonu/data/fred.csv): ABD'de kötüleşme yok, İÇERİDE KAL.
  3y Sharpe kural 0,86 / al-tut 1,01 (fark 0,14); 1y %5,2 vs %7,3.
- **BIST izlemesinde KÖTÜLEŞME; nedeni piyasa değil, bizim düzeltilmemiş hatamız.** `tara.bist_taban` 20 Ara'da (denetim #09) bulunan çift ısınma hatasını hâlâ
  taşıyordu; 13-23 Ara izleme satırlarındaki BIST rakamları (fark 0,12-0,15) yanlış sinyalle hesaplandı. Düzeltildi (tam skor: `sonuclar/bist_oos_tam.csv`).
  Doğru sinyalle 3y Sharpe (USD) −0,98, al-tut −0,16. Bu politika (bist_kod + anahtar) yalnız izlenen ipucuydu, motorda bağlı değil.
  Neden: Ağu 2023 - May 2026 nakitte kaldı (endeks USD +%17), 21 May 2026'daki dip uyarısıyla girdi, sonra −%28,5. Motor politikasıyla fark 0,07 (eşik altında).
- Sınama: ölçütler sonuçtan önce yazıldı (8865009). Faiz = TCMB gecelik borç alma (piyasa faizinin altında, 2023'ün boş ayları eski değerle dolu). Sharpe faiz düşülerek.
| TL, 2012-2026 | yıllık | düşüş | fazla Sharpe | 2012-18 | 2019-26 |
|---|---|---|---|---|---|
| Al-tut | %23,0 | −%34 | 0,30 | 0,14 | 0,41 |
| Taban: bist_kod + motor politikası | %22,3 | −%32 | 0,28 | 0,18 | 0,35 |
| **bist_kod + anahtar (ana kural)** | %23,2 | −%28 | 0,34 | **−0,10** | 0,66 |
| Trend ailesi topluluğu (14 ayar) | %20,2 | −%32 | 0,20 | −0,02 | 0,32 |
| Trend yürüyen seçim | %19,4 | −%32 | 0,16 | −0,01 | 0,27 |
| Hep TL faizinde | %17,9 | 0 | – | – | – |
- Ana kural tüm dönemde al-tuta yakın, 1. yarıda açıkça kötü (%4,8 vs %8,6; sabit karışım %8,8). Kaydırma p = 0,33; trend ailesi p = 0,50. Yani zamanlama şanstan ayrılmıyor.
  XBANK'ta 1. yarı −0,21. 14 trend ayarının hiçbiri tüm dönemde al-tutu (0,30) geçmiyor. %15 stopaj, faiz +3/+6 puan ve temettü eklemek 1. yarıyı düzeltmiyor.
- Faiz sıralamayı yıl yıl değiştiriyor: 2024-26'da TL faizi (%59/%51/%41) XU100'ü (%32/%15/−%2) her yıl geçti, ama bunu önceden söyleyen bir kural bulunmadı.
- Ayrıntı kaydı: ana kural 2. yarıda güçlü (%42,2 vs %37,2), bu tek başına kanıt değil. Karar: motor değişmedi.

- 20 Ara öneri (`adim_oneri.py`, `sonuclar/adim_oneri.txt`): uyarı sürerken dönüşü kapatmak (D1/D2) karışık (1990-2026 %9,24 → %8,82/%9,06; son 3y iyi, 2014-26 kötü) → bağlanmadı. dip/dönüş kodu günlerin %87,5'inde; 'son 60 seansta w<1' koşuluyla %13,3. Karar erdem'de.
- 20 Ara 2. tur (`denetim10b.py`): pencereler hizalı (önceki 60 seans) etiket %87,5 → %13,5; 'yeniden artırılıyor' yalnız w bugün arttıysa %2,05 → %0,73; birleşik %12,2. RSI adayı (ChatGPT tanımı) 1993-2000 ve 2001-13'te mevcuttan kötü, 1963+ GSPC'de de kötü → önerilmedi.

## Bekleyen işler
- 2020 tipi ani çöküş: kredi tetiği v1 (14 Ara) ve v2 (18 Ara) tabanında sınırda; kapandı.
- 1990-92 geç dönüş: fiyat (16 Ara) ve işsizlik dönüşü (17 Ara) denendi, ikisi de düzeltmedi. Kapandı; yeni fikir gelirse açılır.
- ABD hisse puanı (tf_an alternatifi): 19 Ara red; batan şirketli veri olmadan yeniden açılmaz.
- wl_analyze sınıfları: 20 Ara gecesi sınandı; AL tarafı red, BIST ZAYIF/BEKLE çalışıyor.
- tf_an + ZAYIF/BEKLE birleşimi: 21 Ara gecesi sınandı; AL tarafına katkı yok, kaçınmada ZAYIF tek başına yeterli.
- BIST formasyon (ikili dip, TOBO): 22 Ara gecesi sınandı; AL tarafı red, kaçınma tarafı (ikili tepe, OBO) sınırda.
- BIST ZAYIF / BEKLE + ikili tepe / OBO: 23 Ara gecesi sınandı; sınırda (karıştırma p 0,16, ABD'de yok). Aynı geçmiş veriyle yeniden açılmaz, yalnız yeni veriyle.
- BIST piyasa kuralında nakde TL faizi: 24 Ara gecesi sınandı, red. Aynı geçmiş veriyle yeniden açılmaz.
- İZLE: BIST bist_kod + anahtar 3 yılda al-tutun çok gerisinde (düzeltilmiş izleme); motorda bağlı değil. `bist_oos_tam.csv` 22 Ara'da bitiyor, düzenli yenilenmeli
  (bist_yeniden.py /tmp/oos_yeni_*.csv → birleştir); yenilenmezse izlemede yeni BIST sinyali çıkmaz.
- SIRADAKİ: bist_kod tepe / dip uyarısının (ekranda görünen) uyarı sonrası 60 günlük değeri, düzeltilmiş sinyalle iki yarıda ve olay bazında.
- BIST: bist_kod ileriye dönük kayıt, sektör/XU030.

## Diğer kollara notlar
- Motor BIST / Tasarım (24 Ara): BIST'te 'tepe uyarısında TL faizine geç' önerisi yazılmasın; sınamada 2012-18'de kaybettirdi, zamanlama şanstan ayrılmıyor.
- **Koordinatör/Tasarım (20 Ara, erdem onayı "Yayınla hepsini önerileni yap"):** dt_poz.adim artık azalt60/artti döndürüyor (ağırlık ve kod AYNI, 1961-2026 bayt bayt sınandı). yon.py poz() → piyasa_poz/poz = [w, kod, azalt60, artti]; buyume_trend.json son_azalt_tarih (canlı başlangıç). dt_poz.py docstring '%70 üst sınır' düzeltildi. Ekran metni Tasarım'da.
- **Direktör/Motor-ABD (15 Ara):** v2 bir süre dalda etkindi (d6c4b5d), erdem kararıyla geri alındı: etkin kural v1, `yon.py` 13 Ara hâliyle aynı.
  `buyume_trend.py`'ye yalnız `SURUM` anahtarı ve `sinyaller(..., surum=)` parametresi eklendi. Birleştirirken `SURUM = 1` kalmalı. Birleştirmede yon.py piyasa bloğunu koruyun; `dt_durum.json` anahtarı `^GSPC_onceki` (eski model sinyali) duruyor.
- `engine/algoritma/` yalnız araştırma kodu, run_all.sh'e eklenmez. Okunan motor dosyaları: dt_poz.py, bist_kod/sonuclar/oos_*.csv, wl_list.py, trade_engine.py, yon2.py, tf_an.py.
- Tasarım / Motor BIST (23 Ara): BIST'te ZAYIF / BEKLE ile ikili tepe / OBO birlikte gelince 'daha güçlü uyarı' yazılmasın; sınama sınırda kaldı.
- Tasarım / Motor BIST / Teknik analiz (22 Ara): BIST'te ikili dip ve TOBO kırılımı çizim olarak kalabilir, 'al' gerekçesi yapılmasın (2019-26'da ortalamanın altında).
- Tasarım / Motor BIST (21 Ara): BIST'te ZAYIF / BEKLE 'kaçın' uyarısı sınamada iki yarıda da tutuyor (−0,7 / −1,9 puan/20g); tf_an ALMA eklemek bir şey katmıyor. Öneri, onaysız ekrana girmez.
- Motor ABD / Tasarım (20 Ara): wl_analyze sınıfları (SWING LONG, ALIM BÖLGESİNDE, TEKNİK OLUMLU) sınamada ortalamayı geçmiyor; getiri sinyali gibi sunulmasın. BIST'te ZAYIF / BEKLE kaçınma olarak doğru.
- Motor ABD / Tasarım: ABD'de tf_an AL/BEKLE/ALMA etiketi "al sinyali" gibi sunulmamalı (sınamada öngörüsüz); BIST'te çalışıyor.
- Swing long filtresi (13 Ara): BIST'te trend vs yon2 net kazanan yok; ABD'de piyasa filtresi işlem başına R'yi değiştirmiyor (ayrıntı arşivde).
