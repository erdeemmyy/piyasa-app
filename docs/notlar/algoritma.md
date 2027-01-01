# Algoritma araştırma ve test kolu (kol/algoritma) — Ar-Ge ve Kalite Müdürlüğü lideri

Kural: kanıtlanmamış kural motora girmez. erdem: "daha iyi sonuç verenle devam et", "iyi çalışmalar direk entegre edilsin" (açıkça iyi → bağla, sınırda → sor).
Ayrıntılar ve eski sınamalar: `arsiv/algoritma.md`. Sonuç tabloları: `engine/algoritma/sonuclar/`.

## Durum (1 Oca 2027)
- **27 Ara dinamik VIX (erdem onayı "Yayınla … dinamik vix i"):** `engine/dinamik_vix.py` (log VIX lojistik, yıllık yeniden kurma, 252 seans %80 sıra bayrağı; araştırmayla fark 0, `denetim/test_dinamik_vix.py`). yon.py `out['dvix']` → summary.yon.dvix. app.js yonHTML 'Göstergeler ve Fed takvimi' kartına özet + 'Dinamik VIX · yalnız bilgi' bölümü (Tasarım/Direktör dosyası, Koordinatör'e not). AL-SAT'a ve pozisyon ağırlığına BAĞLI DEĞİL; sınama: 2016-25 al-tut'un gerisinde (1577 vs 2101 $).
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

## Gece 1 Oca 2027: hisselerdeki '20 gün içinde dip uyarısı' dibi GERÇEKTEN haber veriyor, ama en çok düşen hisseleri almaktan iyi getiri vermiyor (`abd_hisseon20.py`, `sonuclar/abd_hisseon20_*`)
- İzleme (31 Ara verisi; FRED kapalı → önbellek): ABD'de kötüleşme yok, İÇERİDE KAL, 3y Sharpe 0,81 / al-tut 0,96 (fark 0,15, eşik 0,20). BIST KÖTÜLEŞME sürüyor (−0,86 / −0,05; motorda bağlı değil, nedeni 24 Ara'da incelendi; skor tazelendi).
- Ölçütler sonuçtan önce yazıldı (2884801). 365 hisse, canlı on_hisse_dip20 her yıl yalnız geçmişle yeniden eğitildi (skor dağılımı canlıyla 0,9996 korelasyonlu; özellikler canlı kodla 6 hissede aynı skoru verdi; veri 11 Ara'ya kadar).
  Etiketin %20 zigzag eşiği depoda yazılı değil, varsayım. Birim = takvim yarıyılı, eşit ağırlık. Ön kayıttan sonra yalnız eğitim döngüsünün bellek kullanımı ve denetim tarihi hizası değişti.
| Dönem | yarıyıl | 20 günde dip: uyarı / aynı gün evren | oynaklık eşine fark | en çok düşenler | 60g getiri − evren | 60g getiri − en çok düşenler |
|---|---|---|---|---|---|---|
| 2001-26 | 50 | %40,9 / %12,1 | +25,5 | %37,2 | +4,1 (p 0,0003) | +0,3 [−0,5; +1,1] p 0,27 |
| 2001-13 | 24 | %45,0 / %14,1 | +26,8 | %41,1 | +6,3 | +0,1 |
| 2014-26 | 26 | %37,2 / %10,2 | +24,4 | %33,7 | +2,0 (p 0,05) | +0,5 (p 0,16) |
- **'Hedefini tutturuyor' GEÇTİ:** 50 yarıyılın 50'sinde evrenden sık (Holm p 0,0002), iki alt evrende de. **'Oynaklığın ötesinde bilgi' GEÇTİ** (oynaklık tam eşit; uyarıların yaklaşık dörtte biri eş bulamadığı için dışarıda).
- **'Getiri bilgisi var' GEÇMEDİ:** aynı gün evrene göre +4,1 puan, ama 60 günlük zirveden en çok düşen hisseleri almak aynısını veriyor. Oynaklık eşine göre de +1,0 (p 0,09). Artıda kalma %66 / evren %68.
- Bilgi: modelin 'en çok düşen' listesiyle örtüşmesi %78; dip isabeti yalnız modelde %37,6, yalnız basit listede %27,3, ikisinde birden %45,5 (hisse-gün; ölçüt değil). Dip geldiğinde ortanca 7 işlem günü sonra; 60 günde yoldaki en kötü nokta girişe göre ortalama −%12 (evren −%8).
  Fonlarda isabet evrene göre +11,7 puan (11 yarıyıl), oynaklık eşine göre kanıtlanmıyor (p 0,07).
- Yanlılık: evren bugün yaşayan şirketler; dönemeyip batanlar yok → %41 olduğundan yüksek görünür.
- Karar: motora bir şey bağlanmadı. 31 Ara bölümü arşive taşındı.
- 1 Oca denetim düzeltmesi (üçüncü taraf bulgusu, yalnız raporlama): olc()'de 'en çok düşenler' kıyasının günlük sayısı verilen maskeden değil tüm uyarılardan sayılıyordu. Yalnız 'ilk gün' satırları etkilendi (ana/evren/fon satırlarında maske zaten tüm uyarılar). Aynı panelde ilk gün isabet − en çok düşenler +2,3 (p 0,07) → −8,6 puan (p 0,9998); ilk gün getiri − en çok düşenler −2,8 → −6,1. Yani kümenin ilk günündeki uyarı, aynı sayıda en çok düşen hisseden daha az dip yakalıyor. Birim testi eklendi. Yeniden eğitimle tablo ±0,6 puan oynadı (isabet %41,3 / evren %12,1), ölçüt sonuçları aynı.
- 1 Oca 2. denetim düzeltmesi: 'en çok düşenler' kıyası artık yalnız sinyalin ölçüsü dolu olduğu günlerle eşleşiyor; günlük geçerli adetler ana çıktıda 'kapsam' satırlarında, 'basit eşit kapsam' duyarlılık satırı eklendi. Yalnız ilk gün isabet satırı değişti (−8,59 → −8,53); ana, evren ve fon satırları aynı. Birim testi eklendi.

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
- BIST tepe / dip uyarısının 60 günlük değeri: 25 Ara gecesi sınandı, gösterilemedi. Aynı geçmiş veriyle yeniden açılmaz; yeni olay geldikçe izlenir.
- İZLE: BIST bist_kod + anahtar 3 yılda al-tutun çok gerisinde; motorda bağlı değil. gece.py'den önce `python algoritma/bist_tazele.py` çalıştır (~3 dk), yoksa yeni BIST sinyali izlemeye girmez.
- ABD S&P 500 dip / tepe uyarısı: 26 Ara gecesi sınandı; '20 günde dip' hedefini tutturuyor, hiçbirinde getiri bilgisi yok. Aynı geçmiş veriyle yeniden açılmaz.
- ABD 'Dip göstergeleri' kartı: 27 Ara gecesi sınandı; dönüş teyidi ve put/call aşırı korunma gösterilemedi. Aynı geçmiş veriyle yeniden açılmaz.
- Genişlik dip bölgesine ilk giriş: 28 Ara gecesi görülmemiş veride sınandı (ABD 1973-97, Avrupa, Japonya, BIST); doğrulanmadı. Aynı geçmiş veriyle yeniden açılmaz; yeni olay geldikçe izlenir.
- Hisse 'Fırsat kuralı' cümlesi: 29 Ara gecesi sınandı; oran tabandan yüksek ama %77–81 değil %74, kaynağı piyasa toparlanması. Aynı geçmiş veriyle yeniden açılmaz.
- Hisse dip sinyali cümlesi: 30 Ara gecesi sınandı; %30 doğru, getiri farkı 'en çok düşeni al' kıyasını geçmiyor. Aynı geçmiş veriyle yeniden açılmaz.
- Hisse tepe uyarısı cümlesi: 31 Ara gecesi sınandı; doğru (iki yönde büyük hareket), oynaklığın ötesinde bilgi 2014'ten beri yok. Aynı geçmiş veriyle yeniden açılmaz.
- Hisse '20 gün içinde dip uyarısı': 1 Oca gecesi sınandı; hedefini tutturuyor (%41, evren %12), getiri bilgisi yok. Aynı geçmiş veriyle yeniden açılmaz.
- SIRADAKİ: hisse '20 gün içinde tepe uyarısı' (tepe20; ekranda 'Tepe / büyük hareket' listesine karışıyor): aynı panelle, oynaklık eşi ve 'zirveye en yakın' basit kıyasıyla.
- BIST: bist_kod ileriye dönük kayıt, sektör/XU030.

## Diğer kollara notlar
- Motor ABD / Tasarım (1 Oca, öneri; onaysız ekrana girmez): '20 gün içinde dip uyarısı' hisse listesi doğru, kalsın. Ekranda hisseler için oran yazmıyor (yazan %38 S&P 500'ün). Eklenebilecek cümle: 'Hisselerde 20 gün içinde dip uyarısı 2001’den beri %41 doğru çıktı (aynı gün herhangi bir hisse %12). En çok düşen hisseleri almaktan daha iyi getiri vermedi.' 'Al' gerekçesi yapılmasın.
- Motor ABD / Tasarım (31 Ara): hisse kartındaki 'tepe uyarısı satış sinyali değil, büyük hareket riskidir' cümlesi doğru, değişmesin. Uyarı 'sat' ya da 'düşecek' diye sunulmasın: hareket iki yönde de büyük, altıda biri gerçek tepe.
- Motor ABD / Tasarım (30 Ara): hisse dip sinyali cümleleri doğru, değişmesin. Dip sinyali 'al' gerekçesi yapılmasın: getiri farkı en çok düşen hisseleri almaktan iyi değil, artıda kalma oranı ortalamanın altında, yoldaki düşüş daha derin.
- **Motor ABD / Tasarım (29 Ara, erdem kararı BEKLENİYOR; onaysız ekrana girmez):** hisse kartı ayrıntı notunda (docs/app.js dtStock) 'Fırsat kuralı 6 ay sonra … %23–37’ye düştü' cümlesi yerine:
  'Fırsat kuralı 2001’den beri 17 ayrı dönemde yandı; 6 ay sonra bu hisselerin ortalama %74’ü artıdaydı (herhangi bir gün %65). Aynı günlerde tüm hisselerde oran %77 idi: kazanç hisseden değil, piyasanın toparlanmasından. İlk yandığı gün alanda oran %62; 2022’de %24.' EN çevirisi varsa birlikte güncellenir.
- Motor ABD / Tasarım (28 Ara): 'dip bölgesine ilk girişte al' diye bir öneri yazılmasın; görülmemiş veride doğrulanmadı.
- **Motor ABD / Tasarım (27 Ara, erdem onayladı; YAYINDA, main'de doğrulandı):** 'Dip göstergeleri' kartı açıklaması (docs/app.js `gex`, `pex`; engine/dip.py TEST ve başlık) olay sayımına çevrilsin:
  dönüş teyidi '1998'den beri 14 kez; 3 ay sonra 8'inde artıda, ortalama yaklaşık +%2, herhangi bir günle aynı; şanstan ayrılmıyor'; put/call '2003–2019'da 17 kez; 11'inde artıda, ortalama +%1,8 (+%2,0); şanstan ayrılmıyor'.
  '1998–2026, +%6,2 / +%3,1 / %83' satırı 1998 başlangıcıyla üretilemiyor; her durumda düzeltilmeli.
- **Tasarım / Koordinatör (26 Ara, Genel Müdür kararı; YAYINDA, main'de doğrulandı):** ABD 'Dip / tepe modeli' kartının ayrıntı notunda (docs/app.js dtHTML) tepe cümlesi bugünü yansıtmıyor: '%19 (rastgele %7)' yalnız
  2001-13'ten geliyor, 2014'ten beri %7,2 (tüm günler %6,8). Öneri: '“tepe” sinyalinin %19’u' ibaresi çıksın,
  yerine: 'Önceden uyarıda “20 günde dip” sinyalinin %38’i doğru çıktı (rastgele %7). Tepe uyarısı 2014’ten beri rastgeleden iyi değil. Uyarılardan sonraki 60 günün getirisi olağan günlerden ayrılmıyor.'
  Notun kalanı aynı. EN çevirisi varsa birlikte güncellenir.
- **Motor BIST / Tasarım (25 Ara, erdem onayladı, Koordinatör'e teslim):** BIST dip / tepe cümlesi olay sayımına çevrildi (dip 14'ün 6'sı, +%1,8; tepe 17'nin 5'i, −%2,5; tüm günler +%0,7;
  'şanstan ayrılmıyor'). Dal claude/project-thread-kbpc8i: `docs/app.js` bistUyariNot (TR/EN) ve `engine/bist_dt.py` ISTAT; ikisi birlikte güncellenir. Kural değişmedi.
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
