# Algoritma araştırma ve test kolu (kol/algoritma) — Ar-Ge ve Kalite Müdürlüğü lideri

Kural: kanıtlanmamış kural motora girmez. erdem: "daha iyi sonuç verenle devam et", "iyi çalışmalar direk entegre edilsin" (açıkça iyi → bağla, sınırda → sor).
Ayrıntılar ve eski sınamalar: `arsiv/algoritma.md`. Sonuç tabloları: `engine/algoritma/sonuclar/`.

## Durum (30 Ara 2026)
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

## Gece 30 Ara: hisse dip sinyali cümlesi ('%30'u gerçek dip') dönem sayımında DOĞRU; getiri üstünlüğü en çok düşen hisseyi almanın üstünlüğünü geçmiyor (`abd_hissedip60.py`, `sonuclar/abd_hissedip60_*`)
- İzleme (29 Ara verisi; FRED kapalı → önbellek): ABD'de kötüleşme yok, İÇERİDE KAL, 3y Sharpe 0,86 / al-tut 1,00 (fark 0,14, eşik 0,20). BIST KÖTÜLEŞME sürüyor (−1,01 / −0,10; motorda bağlı değil, nedeni 24 Ara'da incelendi; skor tazelendi).
- Ölçütler sonuçtan önce yazıldı (b53c9d3). 365 hisse; canlı hisse dip modeli her yıl yalnız geçmişle yeniden eğitildi (skor dağılımı canlıyla 0,9995 korelasyonlu; veri 11 Ara'ya kadar, makro önbelleğin sonu). Birim = takvim yarıyılı, eşit ağırlık; kıyas = aynı gün bütün hisseler.
| Dönem | yarıyıl | hisse-gün isabeti | yarıyıl isabeti | aynı gün bütün hisseler | 60g getiri / aynı gün evren | fark | artıda olma farkı | 60g en derin düşüş farkı |
|---|---|---|---|---|---|---|---|---|
| 2001-26 | 48 | %29,8 | **%32,7** | %6,8 | %9,5 / %6,6 | **+2,9** (p 0,006) | −2,5 puan | −3,3 puan |
| 2001-13 | 23 | %29,4 | %33,4 | %7,6 | %11,8 / %7,2 | +4,6 (p 0,020) | −3,5 | −4,1 |
| 2014-26 | 25 | %29,9 | %32,0 | %6,1 | %7,3 / %6,1 | +1,3 (p 0,086) | −1,6 | −2,6 |
- **Ön kayıtlı üç ölçüt de GEÇTİ** (Holm p: isabet 0,0001, getiri 0,006; iki yarı, iki alt evren ve fonlar artı; tek yarıyıl çıkınca +2,0 … +3,3). Ekrandaki '%30', 'ortalama getiri yükseliyor, artıda kalma oranı değişmiyor, yoldaki düşüş daha derin' cümleleri doğru; metin değişikliği gerekmiyor.
- Ama getiri üstünlüğü modele ait görünmüyor. Bilgi satırı: her gün aynı sayıda, 60 günlük zirvesinden EN ÇOK DÜŞEN hisseyi almak +4,1 puan verdi, model +2,9 (iki listenin örtüşmesi %70). Model dibi daha iyi buluyor (isabet +6,2 puan), daha çok kazandırmıyor.
- Sonradan bakılan tanılar (`--ek`, ölçüt değil): sinyalli hisselerin göreli betası 1,23; beta payı düşülünce fark +1,06, şanstan ayrılmıyor (p 0,15; 2014-26 +0,13, p 0,44). Kümenin ilk gününde alanda fark +0,9 (p 0,06).
- Sınır: evren bugün yaşayan şirketler; düşüp batanlar yok, getiri farkı yukarı şişer. Komşu yarıyılların 60 günlük pencereleri kısmen örtüşür (takvim yılı birimiyle işaret aynı, p 0,001). Fonlarda yalnız 17 yarıyıl var.
- Karar: motora bir şey bağlanmadı, ekran değişmedi. 29 Ara bölümü arşive taşındı.
- 30 Ara denetim düzeltmesi (#10): `--ek` basit kıyası artık sonucu eksik satırlar düşmeden kuruyor (eskisi ileriye bakıyordu; bu panelde seçimi değişen satır 0, çünkü eksikler son 61 günün tamamı). `mdd60` zirveden düşüş değil girişe göre en kötü getiriydi → `en_kotu60`; zirveden düşüş `zdd60` ayrıca (fark 2001-26 −5,2 puan). Panel yeniden indirildi (Yahoo düzeltmeleri, BK/MMC inmedi): rakamlar oynadı (getiri farkı +2,9 → +4,0, 2014-26 p 0,086 → 0,043; basit kıyas +4,1 → +5,0; sinyal − basit kıyas −1,20 → −0,94, p 0,90). Ölçüt sonuçları ve karar aynı; güncel çıktı `sonuclar/abd_hissedip60_ana.txt`, `_ek.txt`.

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
- SIRADAKİ: aynı karttaki 'tepe uyarısı satış sinyali değil, büyük hareket riskidir' cümlesi: sinyalden sonraki 60 günde iki yönlü hareket aynı gün evrenden ve yalnız oynaklığa göre seçilmiş hisselerden büyük mü (panel ve yöntem abd_hissedip60.py'de hazır).
- BIST: bist_kod ileriye dönük kayıt, sektör/XU030.

## Diğer kollara notlar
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
