# Algoritma kolu arşivi (15 Ara 2026'ya kadar, organizasyon gereği taşındı)

# Algoritma araştırma ve test kolu (kol/algoritma)

Kural: kanıtlanmamış hiçbir kural motora girmez. Bu kol motor dosyalarını yalnızca okur; öneriler bu dalda ve bu notta kalır.

## Gece 31 Ara: hisse kartındaki 'tepe uyarısı satış sinyali değil, büyük hareket riskidir' cümlesi DOĞRU; ama uyarının söylediği büyük ölçüde hissenin zaten oynak olduğu (`abd_hissetepe60.py`, `sonuclar/abd_hissetepe60_*`)
- İzleme (30 Ara verisi; FRED kapalı → önbellek): ABD'de kötüleşme yok, İÇERİDE KAL, 3y Sharpe 0,84 / al-tut 0,98 (fark 0,15, eşik 0,20). BIST KÖTÜLEŞME sürüyor (−0,87 / −0,05; motorda bağlı değil, nedeni 24 Ara'da incelendi; skor tazelendi).
- Ölçütler sonuçtan önce yazıldı (0aff005). 365 hisse; canlı hisse tepe modeli her yıl yalnız geçmişle yeniden eğitildi (skor dağılımı canlıyla 0,9997 korelasyonlu; veri 11 Ara'ya kadar). Birim = takvim yarıyılı, eşit ağırlık; pencere 60 işlem günü.
| Dönem | yarıyıl | hareket (en yüksek/en düşük) uyarı / aynı gün evren | en iyi nokta farkı | en kötü nokta farkı | 60g getiri farkı [%95] | artıda kalma uyarı / evren |
|---|---|---|---|---|---|---|
| 2001-26 | 32 | %32,2 / %20,6 (p 0,0001) | +6,5 | −4,9 | +0,6 [−2,0; +3,0] | %58 / %63 |
| 2001-13 | 14 | %37,3 / %21,4 | +8,9 | −6,5 | +0,8 [−3,4; +4,5] | %60 / %65 |
| 2014-26 | 18 | %28,2 / %19,9 | +4,6 | −3,6 | +0,5 [−2,9; +3,3] | %57 / %61 |
- **'Büyük hareket riski' ölçütü GEÇTİ:** 32 yarıyılın 32'sinde hareket evrenden büyük, iki yönde de büyük, iki alt evrende ve 26 fonda aynı işaret. (Hareket 100·ln; diğer sütunlar puan.)
- **'Satış sinyali değildir' ÇÜRÜTÜLMEDİ** (getiri farkı eksi değil, p 0,68). Bu zayıf kanıt: evren bugün yaşayan şirketler, uyarıdan sonra batanlar yok; artıda kalma oranı da 4 puan düşük.
- **'Oynaklığın ötesinde bilgi' ölçütü kâğıt üstünde GEÇTİ (+1,9 puan, Holm p 0,004), ama buna güvenmiyorum:** eş hisselerin son 60 günlük oynaklığı uyarılı hisselerden %5 düşük kalmıştı (%3,19 / %3,34). Oynaklık tam eşitlenince
  (`--ek`, sonradan, ölçüt değil; satırların %89'u) fark +1,2'ye iniyor (p 0,04), 2014-26'da +0,6 (p 0,38). Kümenin ilk gününde de fark yok (+0,2, p 0,27).
- Bilgi: uyarılı günlerin %17'si gerçek tepe bölgesiydi (aynı gün evren %4), yani altıda biri. Oynaklığı eşit hisselere göre getiri −1,2 puan (p 0,03; sonradan bakıldı, çok sayıda satırdan biri, kanıt sayılmaz).
- Karar: motora bir şey bağlanmadı, ekran metni doğru, değişmiyor. 30 Ara bölümü arşive taşındı.

## Hedef (erdem, 12 Ara 2026)
ABD ve BIST için **ayrı ayrı** dip/tepe al-sat uyarısı veren bir algoritma bulmak. Her türlü parametre denenecek, motordaki
mevcut kuraldan geçmiş veride daha iyi olana kadar testler sürecek. İki piyasanın sonucu ayrı raporlanır.

## Yapılanlar (12 Ara 2026)
- Motor incelendi: dip/tepe tarafında mevcut olanlar
  - `dt_poz.py` kademeli pozisyon kuralı (tepe uyarısında azalt, dipte al). Motorun kendi sınaması: S&P 500 2001-2026,
    **%7,6 yıllık, en büyük düşüş −%49, Sharpe 0,50** (al-tut %6,6 / −%57 / 0,43). Kazancın tamamı 2001-2013'ten; 2014-2026'da al-tut biraz daha iyi.
  - Hisse dip/tepe modeli: sinyal sonrası fazla getiri tamamen piyasa zamanlaması, hisse seçimi değeri yok (ABD ve BIST).
  - BIST endeks modeli (`bist_kod`): "20 gün içinde dip" sinyali sonrası 60g +%6,9 (tüm günler +%0,8), tepe bölgesi sonrası −%2,5; yalnız 25 dönüm.
  - `tf_an.py` AL/BEKLE/ALMA puanı: kendi docstring'i "geçmişte sınanmış bir getiri beklentisi değildir" diyor. Sonraki hipotez adayı.
- Test altyapısı yazıldı: `engine/algoritma/`
  - `veri.py`: Yahoo'dan ABD (^GSPC 1990+, VIX, izleme listesi hisseleri) ve BIST (XU100 + bist_kod evreni, USD'ye çevrilmiş, bölünme hataları
    bist_kod/bist/veri.py ile temizlenmiş). Önbellek `engine/algoritma/veri/` depoya girmez.
  - `kurallar.py`: 8 kural ailesi, ~1.200 parametre kombinasyonu (RSI, Bollinger, ATR uzaklığı, zirveden düşüş + dönüş teyidi, nedensel zigzag,
    hacim doruğu, MACD dönüşü, VIX korku doruğu).
  - `degerlendir.py`: pozisyon kuralı olarak motorun `dt_poz.politika` fonksiyonu aynen kullanılır (kıyas adil olsun diye); sinyal t kapanışı,
    işlem t+1, %0,1 maliyet, nakit getirisi 0. Olay çalışması: sinyal sonrası 20/60/120 gün, hisselerde endekse göre.
  - `tara.py`: endeks taraması (kural × parametre × 4 politika, iki yarı ayrı), en iyi dip × en iyi tepe çaprazı, **yürüyen seçim**
    (her yıl yalnızca geçmişe bakarak en iyiyi seç, o yıl uygula: binlerce deneme arasından şanslıyı seçme yanılgısını ölçer), hisse olay taraması.
  - Sentetik veriyle uçtan uca çalıştı (ABD ~1 dk). Sentetik denemede yürüyen seçim al-tutu geçemedi: altyapı aşırı uydurmayı yakalıyor.

## "Daha iyi" ölçütü
- Endeks: yürüyen seçimin örneklem dışı Sharpe'ı tabandan yüksek **ve** en büyük düşüşü daha küçük, **iki yarıda da**.
  Taban ABD: dt_poz sınaması + al-tut. Taban BIST: bist_kod modelinin örneklem dışı sinyalleri (aynı politika ile yeniden hesaplanır).
- Hisse: dip sinyali sonrası 60g endekse göre getiri tüm günlerden yüksek, tepe sinyali sonrası düşük, iki yarıda da.

## Gerçek veriyle sonuçlar (12 Ara 2026, piyasa-app ortamı, Yahoo erişimi var)
Veri: ABD ^GSPC 1962-2026 + 109 izleme listesi hissesi; BIST XU100 2006-2026 + 168 hisse, hepsi USD. Nakit getirisi 0, %0,1 maliyet, işlem t+1.
Tur 2 (`tara2.py`): 11 aile (yeni: trend/SMA seviyesi, ortalama kesişimi, momentum), 7 pozisyon politikası, çapraz dip×tepe ile
**ABD 11.684, BIST 11.328 aday**. Kurallar yalnız geçmişle seçilir; ABD'de 2001-2026, BIST'te 2012-2026 tamamen örneklem dışı.
`hizli.py` motorun dt_poz.politika'sının numba kopyası (30/30 rastgele testte birebir aynı).

### ABD (S&P 500, örneklem dışı 2001-2026)
| | yıllık | en büyük düşüş | Sharpe | 2001-13 yıllık | 2014-26 yıllık |
|---|---|---|---|---|---|
| Motor (dt_poz.SINAMA) | %7,6 | −%49 | 0,50 | %4,7 | %10,3 |
| Al-tut | %6,7 | −%57 | 0,43 | %2,6 | %10,9 |
| **Yürüyen seçim, getiri/düşüş ölçütü** | **%7,7** | **−%34** | **0,59** | %5,1 (−%25) | %10,3 (−%34) |
| Yürüyen seçim, en iyi Sharpe | %7,6 | −%41 | 0,54 | %4,9 | %10,3 |
| Yürüyen, ilk 10 ortalaması | %6,3 | −%41 | 0,48 | %4,1 | %8,5 |
| Sabit (2000'e kadarki en iyi tek kural) | %2,0 | −%56 | 0,20 | −%0,6 | %4,5 |
| trend(SMA200, %2 tampon) + motor politikası | ≈%6,8 | −%21 | 0,63 | %5,9 | %7,7 |
- Yürüyen seçimin seçtiği kural: 2002-2011 "kapanış 200 günlük ortalamanın altında = tepe/çık", 2012'den beri
  "dip: kapanış SMA200'ün %3 üstünde / tepe: Bollinger(20,2) üst bandı aşıldı, anahtar politikası (tepede nakde, dipte tam)".
- Yorum: getiri motorla **aynı**, düşüş belirgin **daha küçük** (−%34'e karşı −%49), Sharpe 0,59'a karşı 0,50. 2014-2026'da getiri eşit, ilk yarıda biraz iyi.
  Kazancın kaynağı 200 günlük trend filtresi (literatürde bilinen, Faber 2007). SMA200 türevlerinin hepsi örneklem dışı Sharpe 0,55-0,63 verdi: sağlam bir bulgu, ama getiri artırmıyor, riski azaltıyor.
- Uyarı: 4 seçim yönteminden en iyisini rapor etmek de küçük bir seçim yanlılığı. Sabit tek kural seçimi tamamen başarısız (en iyi görünen çapraz kural geleceği taşımadı).
  Örneklem öncesi ve sonrası Sharpe korelasyonu 0,53 (ABD'de kurallar kısmen kalıcı).
- Hisseler (tur 1, 109 hisse, hayatta kalma yanlılığı var): dip sinyallerinin hiçbiri endekse göre fazla getiri vermedi. Tek tutarlı bulgu tepe tarafında:
  **RSI(2) > 70 iken fiyat 200 günlük ortalamanın altındaysa** (düşüş trendinde tepki yükselişi) sonraki 60 gün endeksten −%2,8 / −%2,7 kötü (iki yarıda da).

### BIST (XU100, USD, örneklem dışı 2012-2026)
| | yıllık | en büyük düşüş | Sharpe | 2012-18 | 2019-26 |
|---|---|---|---|---|---|
| Al-tut | −%1,6 | −%76 | 0,09 | −%6,1 | %2,5 |
| Taban: bist_kod sinyalleri + motor politikası | −%1,9 | −%76 | 0,07 | −%6,0 | %1,9 |
| bist_kod sinyalleri + anahtar politikası | %3,3 | −%63 | 0,26 | −%1,6 | %7,8 |
| Yürüyen seçimler (4 yöntem) | −%6,1 … −%0,7 | −%46 … −%67 | −0,32 … 0,02 | | |
- Yorum: **teknik kuralların hiçbiri BIST endeksinde örneklem dışında işe yaramadı.** Örneklem öncesi en iyi kurallar sonrasında en kötüler arasında
  (Sharpe korelasyonu −0,45). Mevcut bist_kod modelinden iyisi bulunamadı.
- Tek olumlu ipucu: bist_kod'un kendi dip/tepe sinyalleri, motor politikası yerine basit anahtar politikasıyla (tepe uyarısında nakde, dip uyarısında tam) kullanılınca
  iki yarıda da daha iyi. Ancak yalnız 3 politika denendi ve sonuca bakılarak seçildi: kanıt zayıf, ileriye dönük kayıtla doğrulanmalı.
- USD çerçevesi: nakit = getirisiz dolar. TL mevduat faizini içeren bir çerçeve sonucu değiştirebilir (veri yok, denenmedi).

### Karar
Motor değiştirilmedi. ABD sonucu "aynı getiri, daha az düşüş" düzeyinde: sınırda, entegrasyon için kullanıcı onayı bekleniyor.
BIST'te mevcut modelden iyisi yok.

## Tur 3: bağımsız doğrulama (12 Ara 2026, erdem "daha fazla test et" dedi) — `dogrula.py`
Tur 2'de seçilen kurallar parametresi değiştirilmeden 9 endekste, nakit faizli senaryoda ve 274 hisselik evrende sınandı.
Kurallar: A trend200 [sert], **B dip: kapanış SMA200'ün %3 üstü / tepe: Bollinger(20,2) üst bandı, anahtar politikası**, C trend200 %2 tampon [motor], D 50/200 kesişimi [motor].
- Sharpe al-tuttan iyi olduğu endeks sayısı (9 endeks, yerel para): **B 6/9** (Nasdaq, DAX, Nikkei, Euro Stoxx, Hang Seng, S&P; Dow eşit; Russell 2000 ve FTSE kötü),
  A 5/9, C 5/9, D 4/9. En büyük düşüşü B 8/9 endekste azalttı.
- Saf SMA200 filtreleri (A, C, D) 2014-2026'da hemen her endekste ciddi getiri kaybettirdi (örn. DAX %7,8 → %2,4-4,6, FTSE %3,7 → %−4,3-1,5). Genel geçer değil.
- Nakitte hazine bonosu faizi (S&P 500, 2001-2026): al-tut %6,7/−%57/0,43; A %6,4/−%23/0,61; **B %9,7/−%34/0,70**; C %7,2/−%20/0,66; D %7,7/−%34/0,61.
- Dikkat: B'yi yürüyen seçim ancak 2012'den itibaren seçti; 2001-2011 için B'nin iyi sonucu geriye bakarak bilinen bir bilgi. Dürüst örneklem dışı rakam yürüyen seçimin %7,7/−%34/0,59'u.
- Hisse tepe bulgusu (RSI2>70 & SMA200 altı) 274 hisselik evrende **kayboldu** (60g fark −%0,07 / +%0,06). Tur 1'deki sonuç küçük evrenin şansıydı. Connors dip (RSI2<10 & SMA200 üstü) da sıfır.
- Sonuç: B adayı tutarlı ama "çok iyi" değil; ileriye dönük gölge kayıtla izlenmesi önerildi.

## Tur 4: fiyat dışı veri (13 Ara 2026 gecesi, erdem "daha iyisini araştır") — `makro.py`, `tara4.py`, `aile_topluluk.py`, `dogrula_issizlik.py`
Yeni aileler. ABD: işsizlik + trend (büyüme-trend), BAA kredi farkı, faiz eğrisi (10y−3a), VIX ortalamaya göre, çoklu koşul oylaması.
BIST: USDTRY momentumu ve trendi, S&P/EEM/dolar endeksi trendi, çoklu oylama. FRED verisi piyasa_yonu/data/fred.csv önbelleğinden, yayın gecikmeli (işsizlik 45 gün).
- Tüm adaylar arasında yürüyen seçim makro eklenince **kötüleşti** (ABD %6,2-6,4). Aday sayısı arttıkça şanslıyı seçme hatası büyüyor.
- Parametre yerine **aile topluluğu** (bir ailenin tüm parametrelerinin ortalaması) daha sağlam. Örneklem öncesi en iyi aile (faiz eğrisi) sonrasında vasat çıktı.
  Buna karşılık **büyüme-trend ailesi** örneklem öncesinde de sonrasında da üst sırada (Sharpe 0,65 → 0,63-0,65).
- **En iyi aday: büyüme-trend** (literatür: Philosophical Economics 2016). Merkez parametreler, ayar yok: tepe/çık = S&P SMA200 altında **ve** işsizlik 12 aylık ortalamasının üstünde;
  dip/gir = fiyat SMA200 üstüne döner **ya da** işsizlik ortalamanın altına iner. Motor politikasıyla:
| S&P 500 | yıllık | düşüş | Sharpe | 2001-13 | 2014-26 |
|---|---|---|---|---|---|
| Motor (dt_poz.SINAMA) | %7,6 | −%49 | 0,50 | %4,7 | %10,3 |
| Büyüme-trend [motor politikası] | **%8,3** | **−%34** | **0,61** | %7,3 (−%21) | %9,3 (−%34) |
| Al-tut | %6,7 | −%57 | 0,43 | %2,6 | %10,9 |
  Diğer ABD endeksleri (2001-2026, al-tuta göre): Nasdaq %10,3/−%36/0,62 (al-tut %9,1/−%61/0,49), Dow %6,4/−%37/0,50 (%6,0/−%54/0,41),
  Russell 2000 %6,4/−%43/0,41 (%6,8/−%60/0,39). 1950-1962 ve 1963-2000'de de al-tuttan iyi ya da eşit, düşüş hep daha küçük.
  Zayıf yanı: 2014-2026'da getiri motordan 1 puan düşük, 2020 çöküşünden kaçmıyor (işsizlik gecikmeli). 2001-2026 günlerin %16'sında "çık" durumunda.
  Bugünkü durum (11 Ara 2026): S&P SMA200'ün altında ama işsizlik (4,1) ortalamasının (4,27) altında → kural "içeride kal" diyor.
- BIST: makro/kur filtreleri de örneklem dışında çalışmadı (örneklem öncesi/sonrası korelasyon −0,44 / topluluklarda −0,64: geçmişte iyi olan sonra kötü).
  Hâlâ en iyi seçenek bist_kod sinyalleri + anahtar politikası.

## Entegrasyon (13 Ara 2026) — erdem: "daha iyi sonuç verenle devam et", "iyi çalışmalar direk entegre edilsin"
- **ABD piyasa pozisyon kuralı artık büyüme-trend sinyaliyle çalışıyor.** Yeni `engine/buyume_trend.py` (S&P 500 + FRED UNRATE, FRED kapalıysa
  piyasa_yonu/data/fred.csv önbelleği). `yon.py` içinde `dt_poz` pozisyonu bu sinyalle hesaplanır (`piyasa_poz`). Eski model sinyaliyle hesaplanan pozisyon
  `piyasa_poz_onceki` olarak kalır; büyüme-trend hata verirse otomatik olarak eskiye düşer. `par.piyasa` metinleri ve `sinama.piyasa` yeni kuralın sınamasıyla
  doldurulur, böylece arayüz (dtPoz/dtSinama) değişmeden doğru metni gösterir. Ek çıktı: `engine/buyume_trend.json`, yon çıktısında `piyasa_bt`.
- Neden: 2001-2026 görülmemiş yıllarda %8,3 / −%34 / Sharpe 0,61 (önceki %7,6 / −%49 / 0,50); Nasdaq, Dow, Russell, 1950-2000'de tutarlı. Zayıf yan: 2014-26 getirisi 1 puan düşük.
- Uçtan uca denendi (yon.py, 11 Ara 2026 verisi): durum "İÇERİDE KAL", piyasa_poz [1,0, dip_al].
- İzleme: `algoritma/gece.py` her gece güncel veriyle 1/3 yıllık performansı `sonuclar/izleme.csv`'ye yazar; 3 yılda al-tutun belirgin gerisine düşerse "KÖTÜLEŞME" der.
- Gece görevi: her gece 02:35 (TR) yeni bir oturum: izleme + tek hipotez + rapor; açıkça daha iyi kural çıkarsa kol/algoritma'da motora bağlar, sınırdakini yalnız önerir.
  Kapsam şimdilik ABD ve BIST tepe/dip; kripto ve opsiyon kollarının algoritmaları dahil değil.

## Gece 13 Ara 2026 (ilk zamanlanmış çalışma) — `dogrula_kredi.py`
**İzleme (gece.py, veri 11 Ara 2026):** durum İÇERİDE KAL, kötüleşme yok. ABD büyüme-trend son 3 yıl %10,9 / −%15,6 / Sharpe 0,83 (al-tut %15,3 / −%18,9 / 0,98),
son 1 yıl Sharpe 0,11 (al-tut 0,24). BIST bist_kod+anahtar son 3 yıl Sharpe −0,38 (al-tut −0,20), eşiğin içinde ama izlenmeli.
FRED bu ortamda kapalı (403): işsizlik önbellekten (piyasa_yonu/data/fred.csv, UNRATE son değer Kasım 2026 = 4,0). Actions'ta FRED açık.

**Hipotez:** büyüme-trendin zayıf yanı işsizliğin gecikmesi (2020'den kaçmıyor). Makro "kötü" koşuluna hızlı kredi göstergesi eklenirse
(çık = SMA200 altı VE (işsizlik > 12a ort. YA DA BAA10Y > 126g ort. ×1,10); merkez değerler, ayar yok) daha iyi mi? Şans ölçüsü: 12 kredi parametresinin topluluğu.
| S&P 500 | 1987-2000 | 2001-2013 | 2014-2026 | 2001-2026 | 2020 düşüşü |
|---|---|---|---|---|---|
| Büyüme-trend (motor) | %11,8 / 0,77 | %7,3 / 0,61 | %9,3 / 0,61 | %8,3 / −%34 / 0,61 | −%34 |
| + kredi (aday) | %11,0 / 0,76 | %5,8 / 0,52 | %8,0 / 0,62 | %6,9 / −%29 / 0,57 | −%14 |
| + kredi topluluğu | %10,5 / 0,74 | %6,1 / 0,56 | %7,9 / 0,64 | %7,0 / −%26 / 0,60 | −%17 |
- Nasdaq, Dow, Russell 2000'de de aynı tablo: 2020 düşüşü yarıya iniyor (Russell −%42 → −%20) ama 2001-2026 Sharpe dört endeksin dördünde de düşük
  (Nasdaq 0,62 → 0,57, Dow 0,50 → 0,48, Russell 0,41 → 0,34). Kredi koşulu sık tetikleniyor ("çık" günleri %14 → %18), 2022'de ve 2001-2013'te getiri kaybettiriyor.
- **Karar: reddedildi, motor değişmedi.** Entegrasyon ölçütü (iki yarıda da Sharpe yüksek) sağlanmıyor. Ani çöküş koruması için kredi farkı tek başına
  fazla gürültülü; daha seçici bir tetik (ör. kredi farkının hızlı sıçraması, yalnız SMA200'ün belirgin altında) ayrı hipotez olarak denenebilir.

## Swing kurulumlarında "yeni long açılsın mı" filtresi (13 Ara 2026, koordinatör sorusu) — `swing_rejim.py`, `swing_kadran.py`
Soru: BIST'te swing kuralı (rejim_pazar: BIST 100 < SMA200 → 'ayı', yeni long açma) ile yon2 piyasa yönü kartı ("Olumlu") çelişiyor; hangisi yönetmeli?
Yöntem: motorun kurulum motoru (trade_engine.setup, aylık pencere: günlük mum, haftalık yön, RR ≥ 2, hedef ≥ %10) her gün her hissede çalıştırıldı;
giriş kapanışta ya da 5 gün içinde tetikle, çıkış stop (−1R) / 2. hedef / 30 işlem günü. Aynı hissede açık işlem varken yenisi yok. Motor dosyaları yalnız okundu.
yon2 rozeti geçmişte yon2.agirlikli ile (yalnız geçmişle ağırlık) yeniden üretildi. BIST TL nominal (enflasyon her şeyi yukarı iter), bugünkü hisselerle (hayatta kalma yanlılığı).

**BIST (275 hisse, 2011-2026; işlem başına ortalama R, iki yarı 2011-18 / 2019-26):**
| Filtre | işlem | R | kazanan | 2011-18 R | 2019-26 R | gün payı |
|---|---|---|---|---|---|---|
| Filtre yok | 17.276 | 0,39 | %48 | 0,21 | 0,50 | %100 |
| Trend (XU100 > SMA200) | 15.219 | 0,40 | %49 | **0,27** | 0,47 | %70 |
| yon2 olumlu (AL/ZAYIF AL) | 7.419 | 0,48 | %52 | 0,20 | 0,77 | %40 |
| yon2 SAT değil | 10.254 | 0,43 | %50 | 0,20 | 0,60 | %57 |
| Trend VE yon2 olumlu | 5.570 | **0,52** | %53 | 0,25 | **0,80** | %24 |
| Motorun bugünkü kuralı (trend VE yon2≠SAT) | 8.347 | 0,45 | %50 | 0,26 | 0,58 | %35 |
Dört durum ayrı: trend+/yon2+ 0,52R · trend+/yon2− 0,41R · **trend−/yon2+ (bugünkü çelişki) 0,44R** (2011-18: 0,02; 2019-26: 0,80; 2026: −0,85) · trend−/yon2− 0,21R.
Yorum: yon2 olumluyken açılan longlar ortalamada daha iyi, ama bu fark tamamen 2019 sonrasından; 2011-2018'de trend filtresi biraz daha iyi.
Çelişki durumunda long açmak tarihsel olarak zarar ettirmedi (0,44R) ama ilk yarıda başa baş, 2026'da belirgin zararda. Net kazanan yok: sınırda.

**ABD (274 hisse, 2003-2026):** filtre yok 0,171R (en kötü kümülatif düşüş −393R) · trend (SPY>SMA200) 0,175R (−345R) · **büyüme-trend 'içeride' 0,183R (−250R)** ·
trend VE büyüme-trend 0,174R. Piyasa filtresi işlem başına getiriyi neredeyse değiştirmiyor; büyüme-trend 2008'de long açtırmadığı için düşüşü en çok azaltıyor.
Trend filtresi 2022'de kötüleştirdi (−0,44R, filtresiz −0,13R: ayı piyasası tepkilerinde long). regime4 (ABD yön modeli) geçmiş durumları burada yeniden üretilmedi.
Karar koordinatörde/erdem'de; bu kol hiçbir şeyi bağlamadı.

## Gece 14 Ara 2026 — `dogrula_kredi2.py` (seçici kredi tetiği)
**İzleme (gece.py, veri 11 Ara 2026):** durum İÇERİDE KAL, kötüleşme yok (dünkü değerlerle aynı; hafta sonu yeni veri yok). ABD büyüme-trend son 3 yıl %10,9 / −%15,6 / Sharpe 0,83
(al-tut %15,3 / −%18,9 / 0,98); BIST bist_kod+anahtar son 3 yıl Sharpe −0,38 (al-tut −0,20). FRED bu ortamda yine kapalı (403): önbellek kullanıldı
(piyasa_yonu/data/fred.csv; BAA10Y 10 Ara 2026'ya, UNRATE Kasım 2026'ya kadar güncel).

**Hipotez:** 13 Ara'daki geniş kredi koşulu fazla sık tetikleniyordu. Yalnız ani kredi sıçramasında çıkılırsa?
Çık = büyüme-trend YA DA (BAA10Y 20 günde ≥ %30 arttı [son 20 gün içinde] VE S&P SMA200'ün %5 altında). Merkez değerler, ayar yok.
Şans ölçüsü: 27 adaylı topluluk (L 10/20/40 × sıçrama %20/30/50 × fiyat boşluğu 0/%5/%10).
| S&P 500 | 1987-2000 | 2001-2013 | 2014-2026 | 2001-2026 | 2020 düşüşü |
|---|---|---|---|---|---|
| Büyüme-trend (motor) | %11,8 / 0,77 | %7,3 / 0,61 | %9,3 / −%34 / 0,62 | %8,3 / −%34 / 0,61 | −%34 |
| + seçici kredi (aday) | %10,8 / 0,73 | %7,3 / 0,61 | %9,1 / −%25 / 0,65 | %8,2 / −%25 / 0,63 | −%22 |
| + seçici kredi topluluğu | %11,5 / 0,77 | %7,2 / 0,61 | %8,7 / −%26 / 0,62 | %7,9 / −%26 / 0,61 | −%25 |
- 2001-2013'te tetik hiç fark yaratmıyor (2008'den büyüme-trend zaten çıkıyordu); bütün iyileşme tek bir olaydan, 2020'den geliyor.
- Diğer endeksler 2001-2026 Sharpe: Nasdaq 0,62 → 0,61 (düşük), Dow 0,50 → 0,52, Russell 0,41 → 0,41. En büyük düşüş hepsinde azalıyor (Dow −%37 → −%27, Russell −%43 → −%32).
- Topluluk motorla aynı Sharpe'ı veriyor: seçilen merkez değerlerin artısı büyük ölçüde şans. 1987-2000'de aday motordan kötü (0,73 vs 0,77).
- **Karar: sınırda, motora bağlanmadı.** Ölçüt (iki yarıda da Sharpe yüksek, diğer endekslerde tutarlı) sağlanmıyor: ilk yarı eşit, Nasdaq'ta düşük, kazanç tek olaya dayalı.
  Düşüşü yaklaşık 10 puan azaltması dikkate değer; erdem "düşüş tarafını da söyle" dediği için öneri olarak duruyor (getiri ~0,1-0,4 puan/yıl düşük).

## Gece 15 Ara 2026 — `tfan_karar.py` (hisse teknik kararı AL/BEKLE/ALMA sınaması)
**İzleme (gece.py, veri 14 Ara 2026):** durum İÇERİDE KAL, kötüleşme yok. S&P 14 Ara'da düştü (7066 → 6985), son 3 yıl büyüme-trend %9,8 / −%15,6 / Sharpe 0,75
(al-tut %14,1 / −%18,9 / 0,91; ikisi birlikte geriledi, kural farkı değişmedi). BIST bist_kod+anahtar 3y Sharpe −0,38 (al-tut −0,20), değişmedi.
FRED bu ortamda yine kapalı (403): önbellek kullanıldı (piyasa_yonu/data/fred.csv).

**Hipotez (bekleyen 1):** hisse sayfasındaki zaman dilimi kararı (tf_an.py: puan ≥ +15 AL, ≤ −15 ALMA, arası BEKLE) sonraki getiriyi ayrıştırıyor mu?
Yöntem: her hisse için günlükte 10 işlem gününde bir, haftalıkta 2 haftada bir, yalnız o güne kadarki veriyle tf_an.analiz (motor kodu değişmeden).
ABD 274 hisse 2003-2026 (271 bin kayıt), BIST 275 hisse 2011-2026 (167 bin kayıt). Getiri endekse (SPY / XU100) göre fazla getiri. Eşik ailesi ±5…±25.
Uyarı: evren bugünün listesi, hayatta kalma yanlılığı var (düşmüş ama batmamış hisseler kazançlı görünür, yani ALMA lehine bir yanlılık).

| 20 iş günü fazla getiri (%) | AL | BEKLE | ALMA | AL−ALMA 1. yarı | AL−ALMA 2. yarı |
|---|---|---|---|---|---|
| BIST günlük | +1,62 | +0,71 | +0,03 | +1,05 | +1,92 |
| ABD günlük | +0,48 | +0,53 | +0,89 | −0,56 | −0,30 |
| BIST haftalık (13 hafta) | +4,84 | +2,83 | +1,40 | +2,26 | +3,69 |
| ABD haftalık (13 hafta) | +1,42 | +2,01 | +3,41 | −2,52 | −1,54 |

- **BIST: karar çalışıyor.** Puan dilimleri sıralı (en düşük dilim −0,39 → en yüksek +1,80), aynı gün içi karşılaştırmada AL−ALMA 16 yılın 13'ünde pozitif,
  ±5…±25 eşiklerinin hepsinde ve iki yarıda da AL > ALMA. Hayatta kalma yanlılığı ALMA lehine olduğu hâlde AL kazanıyor: sonuç sağlam.
  İstisna: haftalık kararda 52 haftalık ufukta ALMA ortalaması yüksek (birkaç büyük dönüşün etkisi; medyan bunu göstermiyor), uzun vade için karar anlamlı değil.
- **ABD: kararın öngörü gücü yok.** AL, BEKLE ve ALMA'dan iyi değil; puanla sonraki getiri arasındaki sıra korelasyonu ≈0 (günlük −0,02, 24 yılın 7'sinde pozitif).
  ALMA'nın üstün görünmesi büyük ölçüde hayatta kalma yanlılığı: yanlılığın az olduğu son yıllarda günlük AL−ALMA 2024 +1,2, 2025 0,0, 2026 +0,5 (karışık).
- **Karar: motorda değişiklik yok** (yeni kural bağlanmadı; mevcut kural sınandı). Öneri: ABD'de bu AL/ALMA etiketi "al sinyali" gibi sunulmamalı
  (tf_an.py belgesi zaten "sınanmış getiri beklentisi değildir" diyor; arayüzde de bu açık olmalı). BIST'te etiket korunabilir.
  ABD için daha iyi bir hisse kararı ayrı bir hipotez olarak bekleyen işlere eklendi.

## Bekleyen işler
- ABD öneri (onay bekliyor): piyasa dip/tepe uyarısına 200 günlük ortalama filtresi eklemek (tepe: kapanış SMA200'ün altında; dip: SMA200'ün %2-3 üstüne dönüş).
- BIST: bist_kod sinyalleri + anahtar politikasını ileriye dönük kayıtla izlemek; TL faizli çerçeve; hisse düzeyi (sektör/XU030) testleri.
- Hisse tepe bulgusu (RSI2>70 & SMA200 altı) S&P 500 geniş evreninde, hayatta kalma yanlılığı olmadan doğrulanmalı.
- Gece görevi: her gece tek hipotez seç, test et, sonucu bu dosyaya ekle. Kurulumu veri yolu netleşince.
- Sıradaki hipotezler: ((0) seçici kredi tetiği 14 Ara: sınırda; (1) tf_an kararı 15 Ara: BIST'te çalışıyor, ABD'de öngörü yok) (1b) ABD hisse kararı için alternatif (göreli güç / SMA200 tabanlı) puan, (2) wl_analyze sınıflarının (SWING LONG, ALIM BÖLGESİNDE,
  TEKNİK OLUMLU, İZLE, ZAYIF/BEKLE) sonraki 20/60 gün getirisi, (3) yeni formasyon.py'deki ikili dip ve TOBO (kol/koordinator dalında).

## Diğer kollara notlar
- **Motor-ABD / Koordinatör (13 Ara):** erdem'in "direk entegre edilsin" talimatıyla `engine/yon.py` (piyasa pozisyon bloğu ve dönüş sözlüğü) bu dalda değiştirildi,
  `engine/buyume_trend.py` eklendi. run_all.sh değişmedi (yon.py modülü kendisi çağırır). Gereken paketler: yfinance, pandas, numpy, requests (Actions'ta var).
  dt_durum.json'a yeni anahtar `^GSPC_onceki` eklenir. Birleştirirken yon.py'de çakışma olursa bu bloğu koruyun. APPV/sw.js değişmedi (arayüz dokunulmadı).
- Koordinatör: `engine/algoritma/` yalnız araştırma kodudur, run_all.sh'e eklenmemeli. `engine/algoritma/veri/` ve `sonuclar/*_sentetik_*` .gitignore'da.
- **Motor ABD / Tasarım (15 Ara):** ABD hisse sayfasındaki günlük/haftalık AL/BEKLE/ALMA kararı (tf_an.py) 2003-2026'da sonraki getiriyi ayrıştırmıyor
  (AL, ALMA'dan iyi değil). BIST'te ayrıştırıyor (AL−ALMA iki yarıda da +1…+2 puan/20 gün). Motor değiştirilmedi; ABD'de etiketin "al sinyali" gibi sunulmaması önerilir. Ayrıntı: yukarıdaki 15 Ara bölümü.
- Motor kolları: dt_poz.py, bist_kod/sonuclar/oos_*.csv ve wl_list.py okunuyor; bunların biçimi değişirse bu nota yazın.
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


## Gece 16 Ara (15 Ara gecesi): fiyat tabanlı dönüş hızlandırma — REDDEDİLDİ (`donus.py`, `sonuclar/donus_*.csv`)
- Çıkışta fiyat SMA k üstü + dipten ≥x yükselişte erken giriş. Seçilen k150 x10: S&P 2001-13 Sharpe/düşüş kötüleşti, 1990-92'yi düzeltmedi. Ayrıntı arşivde/CSV'de.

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

## Gece 21 Ara (20 Ara gecesi): BIST'te tf_an + ZAYIF / BEKLE birleşimi — motora girmedi (`tfan_zayif.py`, `sonuclar/tfan_zayif_*`)
- İzleme (veri 18 Ara kapanışı; işsizlik FRED bu ortamda kapalı → önbellek piyasa_yonu/data/fred.csv): KÖTÜLEŞME yok, ABD İÇERİDE KAL.
  3y Sharpe kural 0,84 / al-tut 0,99 (fark 0,15); 1y %6,5 vs %8,6. BIST −0,33 / al-tut −0,19 (fark 0,14, eşik 0,20).
- Yöntem: 15 Ara tf_an ve 20 Ara wl_analyze kayıtları; her wl kaydına aynı hissenin o güne kadarki son tf_an puanı (≤14 gün). Aynı tarihteki evren ortalamasından fark, puan/20g. Eşik ailesi ±5…±25.
- Örtüşme küçük: tf_an AL'ların yalnız %3'ü ZAYIF (±15). ZAYIF'ların yarısı tf_an ALMA.
| BIST, puan/20g (t) | 2011-18 | 2019-26 |
|---|---|---|
| AL ±15 | 0,00 | +0,34 (1,0) |
| AL'dan ZAYIF çıkarınca kazanç | +0,05 (1,7) [eski +0,04 (1,3)] | +0,09 (3,3) |
| ALMA ±15 | −0,86 (−3,3) | −0,12 (−0,1) |
| ZAYIF / BEKLE | −0,71 (−3,3) [eski −0,69 (−3,2)] | −1,88 (−3,3) |
| ALMA ve ZAYIF | −0,97 (−2,6) | −1,92 (−2,7); 60g −6,5 |
| Yeni ayrım (AL∖Z)−(ALMA∪Z) eskiye göre | −0,17 | +1,00 |
- Denetim #12 (21 Ara): 1. yarı artık yalnız 20g sonucu 2019 öncesi biten kayıtlar (106 ZAYIF kaydı çıktı; 60g sonucu aşanların g60'ı boş). Rakamlar ≤0,05 puan değişti, sonuç aynı. Eskisi `--eski` ile, `sonuclar/tfan_zayif_ozet_eski.csv`. 2. bulgu: sınır artık endeksin GERÇEK 20./60. seansıyla (kayıtta bit20/bit60, `ufuk_ekle.py`); BDay ile sonuç bu kayıtlarda aynı çıktı. Aynı düzeltme wl_sinif.py'de (`--ozet [--eski]`): BIST 1. yarıda ZAYIF −0,69→−0,71, SWING SHORT −1,34→−1,31, tscore ayrımı +0,64→+0,70 (t 2,06); ABD SWING SHORT +1,52→+1,36; sonuçlar aynı. 3. bulgu (g60 maskesi 'tümü'yü de değiştiriyordu) düzeltildi; `test_yari_bolme.py` tümü/2. yarının eski bölmeyle aynı olduğunu sınar.
- AL tarafına katkı önemsiz (iyileşme 0,04-0,09 puan; 5 eşiğin hepsinde 1. yarıda ≈0). Ayrım iyileşmesi yalnız 2. yarıda → karışık. ABD'de (parametre aynı) hiçbiri çalışmıyor, ALMA ortalamanın üstünde (bilinen hayatta kalma yanlılığı).
- Kaçınma tarafı tutarlı: BIST'te "ALMA ve ZAYIF" (±5…±20) iki yarıda da eksi; ama ZAYIF tek başına neredeyse aynı (2. yarı −1,88 vs −1,92) → tf_an ALMA bilgi eklemiyor.
- Karar: motor değişmedi. Öneri (Tasarım/Motor BIST): BIST'te ZAYIF / BEKLE hisse "kaçın" uyarısı olarak gösterilebilir; tf_an AL'a ek süzgeç gerekmez.

## Gece 22 Ara: BIST'te ikili dip ve TOBO kırılımı — motora girmedi (`bist_formasyon.py`, ek `bist_formasyon_ek.py`, `sonuclar/formasyon_*`)
- İzleme (ABD verisi 21 Ara, BIST 18 Ara; işsizlik FRED kapalı → önbellek piyasa_yonu/data/fred.csv): KÖTÜLEŞME yok, ABD İÇERİDE KAL.
  3y Sharpe kural 0,86 / al-tut 1,00 (fark 0,14); 1y %5,4 vs %7,6. BIST −0,33 / al-tut −0,19 (fark 0,14, eşik 0,20).
- Yöntem: main'deki formasyon.py fonksiyonları aynen; ölçütler sonuçtan önce yazıldı (7117245). Sinyal = kırılım ve son pivotun zigzag onayı; giriş ertesi açılış.
  Fark = aynı günkü evren ortalamasından, puan. Eşlenik = aynı gün 20g getirisi ve zirveye uzaklığı en yakın 5 hisseden. İleriye bakış denetimi: BIST ve ABD 200/200 temiz.
| 20 gün, puan (t) | n | BIST 2011-18 fark / eşlenik | BIST 2019-26 fark / eşlenik | ABD 2003-13 / 2014-26 fark |
|---|---|---|---|---|
| İkili dip | 2.204 | +0,65 (1,5) / +0,38 | −0,25 (−0,6) / −0,50 | −0,08 / +0,33 |
| TOBO | 1.538 | +0,55 (1,2) / +0,31 | −0,07 (−0,1) / −0,48 | 0,00 / −0,44 |
| İkili tepe | 1.689 | −1,11 (−2,6) / −0,48 | −1,14 (−2,4) / −1,09 | +0,21 / +0,48 |
| OBO | 1.353 | −0,55 (−1,8) / −0,39 | −1,18 (−2,1) / −0,83 | −0,04 / −0,63 |
- AL tarafı RED: 27 ikili dip ayarının ortalaması +0,70 → −0,27, 9 TOBO ayarının +0,70 → −0,19; 1. yarıda seçilen en iyi ayarlar 2. yarıda −1,01 ve −1,18.
  Kırılım hacmi şartı (≥1,5×) düzeltmiyor (2. yarı −0,44 / −0,35).
- `arastirma/bist/README.md` (main) ile fark: orada ikili dip 60g'de 'küçük, tutarlı fark' (rastgele güne göre +1,7 / +1,0). Burada rastgele güne göre +1,2 / +0,1, aynı güne göre +0,4 / −0,1.
  Tespit kodu ve dönem sınırı farklı, birebir tekrar değil; ama aynı gün kıyasında üstünlük yok. Aynı README 'short formasyon sonrası hisse kötü gitmiyor' diyor, aşağıdaki sonuç buna da uymuyor.
- Kaçınma tarafı (ikincil; aile ve örtüşme sınaması sonuçtan sonra eklendi): BIST'te ikili tepe ve OBO sonrası ortalama iki yarıda da eksi, 36 ayarın 35'i / 36'sı eksi.
  Zayıf yanları: uç değere dayanıklı sıralama ölçüsünde 2. yarı anlamsız (t −1,4 / −1,0), eşlenik 1. yarıda anlamsız, ABD'de tutmuyor. ZAYIF ile örtüşme %22 / %17;
  ZAYIF olmayanlarda ikili tepe −0,71 / −1,09, OBO −0,44 / −0,54 (anlamsız). Mevcut ZAYIF / BEKLE uyarısından güçlü değil → bağlanmadı, yalnız not.
- Karar: motor değişmedi. Uyarı: evren bugünün listesi (batan şirket yok).

## Gece 23 Ara: BIST'te ZAYIF / BEKLE + ikili tepe / OBO aynı anda — sınırda, motora girmedi (`zayif_formasyon.py`, `sonuclar/zayif_formasyon_*`)
- İzleme (ABD verisi 22 Ara, BIST 21 Ara; işsizlik FRED kapalı → önbellek piyasa_yonu/data/fred.csv): KÖTÜLEŞME yok, ABD İÇERİDE KAL.
  3y Sharpe kural 0,84 / al-tut 0,99 (fark 0,15); 1y %5,0 vs %7,1. BIST −0,30 / al-tut −0,16 (fark 0,14, eşik 0,20).
- Soru: formasyon, ZAYIF'ın zaten bilinen etkisine bir şey ekliyor mu? Ölçü = aynı gün ZAYIF olup son 20 seansta formasyonu olmayan hisselerden fark.
  Ölçütler sonuçtan önce yazıldı (773605c). Ön eleme denetimi: 1.500 rastgele hisse-günde kaçan ZAYIF 0. Eşlenik = benzer düşüşteki 3 yalnız-ZAYIF hisse.
| 20 gün, birlikte − yalnız ZAYIF (t) | n | tümü | 1. yarı | 2. yarı |
|---|---|---|---|---|
| BIST getiri farkı, puan | 1.046 | −0,98 (−3,3) | −1,13 (−3,8) | −0,65 (−1,2) |
| BIST yüzdelik sıra farkı (ana ölçü) | 1.046 | −2,70 (−3,0) | −3,23 (−3,0) | −1,33 (−1,0) |
| BIST eşlenik, puan | | −1,00 (−2,7) | −0,86 (−2,2) | −1,01 (−1,5) |
| BIST 60 gün, puan | 1.034 | −2,80 (−4,3) | −1,73 (−2,4) | −4,21 (−4,3) |
| ABD getiri farkı, puan | 1.549 | −0,30 (−1,1) | −0,58 (−1,8) | −0,18 (−0,5) |
| ABD yüzdelik sıra farkı | 1.549 | −0,28 (−0,4) | −1,46 (−1,1) | +0,28 (+0,3) |
- Tutan ölçütler: iki yarıda eksi, tüm dönem t, eşlenik, 144 hücrelik ızgara ortalaması (sıra −2,69 / −2,29).
- **Tutmayan ölçüt: karıştırma sınaması** (son 20 seansta formasyon, 20 günde bir tarih): fark −0,95 sıra, p = 0,16 (gereken < 0,05). ABD'de de tutmuyor (p = 0,31).
  Sonradan bakılan N = 5 / 10 / 40 için p = 0,13 / 0,03 / 0,02; dört pencereden seçme olduğu için kanıt sayılmaz.
- 2. yarıda 20 günlük etki tek başına anlamlı değil; 2022 ve 2024'te ters. 60 gün daha güçlü görünüyor ama karar ölçüsü değildi.
- wl_analyze ayı formasyonunu görünce puanı zaten 10 düşürüyor; iki ölçü bağımsız değil.
- Karar: motor değişmedi. ZAYIF tek başına yeterli uyarı olarak kalır; birleşim yalnız ileriye dönük izlenmeye değer. Evren bugünün listesi (batan şirket yok).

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

## Gece 25 Ara: BIST ekranındaki tepe / dip uyarısı sonraki 60 gün için bilgi taşıyor mu — GÖSTERİLEMEDİ (`bist_uyari60.py`, `sonuclar/bist_uyari60_*`)
- İzleme (ABD verisi 24 Ara, BIST skoru 23 Ara; işsizlik FRED kapalı → önbellek piyasa_yonu/data/fred.csv): ABD'de kötüleşme yok, İÇERİDE KAL.
  3y Sharpe kural 0,88 / al-tut 1,02 (fark 0,14); 1y %5,4 vs %7,5. BIST'te KÖTÜLEŞME sürüyor (bist_kod + anahtar 3y −1,03, al-tut −0,15); bu politika
  motorda bağlı değil, yalnız izleniyor. Bu yüzden uyarının kendisi sınandı.
- Ölçütler sonuçtan önce yazıldı (012b18c). XU100 USD, 2012-2026. Olay = 60 gün sessizlikten sonraki ilk sinyal; getiri t+1 → t+61.
| Uyarı | dönem | olay | 60g ort. | artıda | tüm günler | fark | sinyal günleri farkı |
|---|---|---|---|---|---|---|---|
| Dip | tümü | 14 | %1,8 (medyan −%2,4) | 6/14 | %0,7 | +1,2 | +7,0 |
| Dip | 2012-18 | 5 | −%12,5 | 1/5 | −%1,1 | **−11,4** | −2,6 |
| Dip | 2019-26 | 9 | %9,8 | 5/9 | %2,0 | +7,8 | +12,6 |
| Tepe | tümü | 17 | −%2,5 | 5/17 | %0,7 | −3,1 | −3,1 |
| Tepe | 2012-18 | 8 | −%4,6 | 2/8 | −%1,1 | −3,4 | **+1,6** |
| Tepe | 2019-26 | 8 | −%0,6 | 3/8 | %2,0 | −2,5 | −8,4 |
- Kaydırma p: dip 0,42, tepe 0,17 (Holm 0,42 / 0,34). Dip 5 ölçütün 1'ini (XBANK), tepe 3'ünü geçti (p ve gün ortalaması kaldı).
- Ekrandaki '%6,9' (sinyal günü ortalaması; burada %7,7) neredeyse tek olaydan geliyor: Haziran 2022, 15 gün, ort. +%39,8. Onsuz %1,75.
- Tepe tarafı daha tutarlı (olay farkı iki yarıda da eksi, tek olay çıkarınca dönmüyor), ama 17 olayla şanstan ayrılmıyor; %90 ve %97,5 eşikte 2. yarıda işaret dönüyor.
- Sınır: kaydırmada olay ortalamasının sapması ~3,4 puan; ~6 puandan küçük gerçek bir etki bu örneklemde görülemez. Yani 'işe yaramıyor' kanıtı değil, 'yarıyor' kanıtı yok.
- Karar: motor değişmedi. Yeni: `bist_tazele.py` BIST skorunu tek komutla tazeler (yalnız yeni gün ekler; 23 Ara eklendi). gece.py BIST uyarısına 'motorda bağlı değil' yazar.
- Önceki gece (24 Ara, nakde TL faizi, RED) arşivde.

## Gece 26 Ara: ABD ekranındaki S&P 500 dip / tepe uyarısı olay bazında — '20 günde dip' isabeti gerçek, getiri bilgisi YOK, tepe tarafı 2014'ten beri rastgele (`abd_uyari60.py`, `sonuclar/abd_uyari60_*`)
- İzleme (ABD ve BIST verisi 24 Ara; 25 Ara tatil; işsizlik FRED kapalı → önbellek piyasa_yonu/data/fred.csv): ABD'de kötüleşme yok, İÇERİDE KAL. 3y Sharpe kural 0,88 / al-tut 1,02
  (fark 0,14, eşik 0,20); 1y %5,4 vs %7,5. BIST'te KÖTÜLEŞME sürüyor (bist_kod + anahtar 3y −1,00, al-tut −0,13); motorda bağlı değil, nedeni 24-25 Ara'da arandı.
- Eğitim skorları depoda yoktu; `abd_dt_yeniden.py` yürüyen skoru yeniden üretti (yüzdelik korelasyonu ≥0,994). Ekrandaki sayılar yaklaşık tutuyor: dip günü isabeti
  %33 (ekran %34), 17/22 dip (16/22), 20 günde dip %40 (%38), 20 günde tepe %16 (%19). Ölçütler getiriden önce yazıldı (d22982f). 2001-2026; olay = 60 gün sessizlikten sonraki ilk sinyal.
| Uyarı | olay ilk gün isabeti | tüm günler | 2001-13 / 2014-26 | gün isabeti 2014-26 (tüm günler) | 60g olay ort. (tüm gün %2,0) | 2001-13 / 2014-26 farkı |
|---|---|---|---|---|---|---|
| Dip bölgesi | 1/18 | %2 | 0/8 · 1/10 | %39 (%2) | %0,4 | −5,2 / +1,7 |
| 20 günde dip | **5/12 (Holm p 0,004)** | %7 | 1/5 · 4/7 | %44 (%6) | %1,4 | −5,4 / +2,7 |
| Tepe bölgesi | 5/17 | %5 | 5/9 · **0/8** | %6 (%6) | %1,4 | −2,1 / +1,4 |
| 20 günde tepe | 4/24 | %7 | 3/10 · 1/14 | **%7 (%7)** | %1,7 | −2,2 / +0,9 |
- SORU A (kendi hedefini tutturuyor mu): yalnız '20 günde dip' geçti. Tepe bölgesinin p'si düşük (Holm 0,006) ama 2014'ten beri 0/8, yarı şartı kaldı.
- SORU B (sonraki 60 gün): dört uyarının hiçbiri geçmedi (kaydırma p 0,41–0,84, Holm 1). Dip uyarısından sonraki getiri 2001-13'te kötü, 2014-26'da iyi: 'dip' demek 'al, kazandırır' demek değil.
- Sonradan bakılan bilgi (ölçüt değil): dip bölgesi sinyali ERKEN gelir; ilk sinyalden sonraki 60 günde en derin kapanış medyan −%5,9 (en kötü −%26,9; tüm günler −%3,2),
  medyan 17. gün. 17 olayın 11'inde 60 gün içinde en az bir sinyal günü gerçek dip bölgesine denk geldi. En etkili olay Ocak 2022 (34/89 isabetli gün); onsuz gün isabeti %27.
- '60 günde tepe' (yalnız bilgi) sonrası olay farkı −4,1 puan, p 0,03, iki yarıda eksi; altı uyarıdan biri, çoklu sınama düzeltilmeden, eşik %90'da −0,2'ye iniyor → iddia değil.
- Sınır: 12-24 olay; kaydırma sapması 1,3-1,9 puan, yani ~3 puandan küçük gerçek etki görülemez. Skor yeniden üretimdir; dip eşiği canlıda 0,29, burada 0,19.
- Karar: motor ve piyasa ağırlığı değişmedi (uyarı etiketi ağırlığı zaten değiştirmiyor). Ekran cümlesi düzeltmesi Koordinatör'e teslim edildi (aşağıda).
- Önceki gece (25 Ara, BIST uyarısı, GÖSTERİLEMEDİ) arşivde.

## Gece 27 Ara: ABD 'Dip göstergeleri' kartı olay bazında — genişlik dönüş teyidi ve put/call aşırı korunma GÖSTERİLEMEDİ (`abd_dipgosterge60.py`, `sonuclar/abd_dipgosterge60_*`)
- İzleme (ABD verisi 24 Ara, BIST 25 Ara; FRED kapalı → önbellek): ABD'de kötüleşme yok, İÇERİDE KAL, 3y Sharpe 0,88 / al-tut 1,02 (fark 0,14, eşik 0,20). BIST KÖTÜLEŞME sürüyor (motorda bağlı değil).
- Ölçütler getiriden önce yazıldı (d20953e). Kural dip.py ile aynı (5 tarihte motorla karşılaştırıldı, en çok 0,1 puan yuvarlama farkı; put/call 284 gün birebir). ^GSPC, 63 işlem günü; olay = 60 gün sessizlikten sonraki ilk sinyal.
| Gösterge | olay | artıda | olay ort. (tüm günler) | ilk yarı / ikinci yarı farkı | gün sayımı farkı | kaydırma p (Holm) |
|---|---|---|---|---|---|---|
| Dönüş teyidi 1998-2026 | 14 | 8 | %1,97 (%2,05) | +3,3 / −2,9 | +2,3 | 0,55 (1) |
| Aşırı korunma 2003-2019 | 17 | 11 | %1,78 (%1,97) | +2,0 / −2,1 | +1,3 | 0,59 (1) |
| (bilgi) Dip bölgesi 1998-2026 | 12 | 10 | %8,31 (%2,05) | +5,2 / +7,5 | +1,1 | 0,001 |
- İkisi de geçmedi: gün sayımındaki fazlalık uzun süren iyi olaylardan (1998, 2009, 2020, 2025) geliyor; sinyalin ilk günü alan kişi olağan günden fazlasını görmedi. Mart ve Ağustos 2022 teyitleri −%17,8 ve −%8,1.
  Sapma 2,1 / 1,4 puan: ~3-4 puandan küçük gerçek etki bu örnekle görülemez; 'işe yaramaz' değil, 'gösterilemedi'.
- **Ekrandaki sayı uyuşmazlığı:** kart '1998–2026: +%6,2 (herhangi bir gün +%3,1), %83 artıda' diyor. 1998'den temettülü SPY ile +%4,8 (+%2,5), %76. Yazan sayılar 2003'ten başlayınca çıkana yakın
  (+%6,2 / +%3,0 / %84); gün sayısı tam tutmuyor (400 / 474), yani neden tahmindir. Put/call sayıları doğru üretildi (+%3,8 / +%2,4 / %80).
- Beklenmeyen: **dip bölgesine ilk giriş** (oran %30 altı) sonraki 3 ayda 10/12 artıda, 4 endekste ve iki yarıda artı. Ön kayıtta ana sınama DEĞİLDİ; eşik %20-25'te ve olay arası 20 günde 1998-2011 eksiye dönüyor,
  ilk sinyalden sonra −%1 … −%18 daha düştü, evren bugünkü hisseler. İddia değil, sıradaki hipotez.
- Karar: motor değişmedi. Ekran cümlesi erdem onayıyla düzeltildi (aşağıda). Önceki gece (26 Ara, S&P 500 dip / tepe uyarısı) arşivde.

## Gece 28 Ara: genişlik dip bölgesine İLK GİRİŞ görülmemiş veride DOĞRULANMADI (`abd_dipgiris_gorulmemis.py`, `sonuclar/abd_dipgiris_gorulmemis_*`)
- İzleme (ABD verisi 24 Ara, BIST 25 Ara; FRED kapalı → önbellek): ABD'de kötüleşme yok, İÇERİDE KAL, 3y Sharpe 0,88 / al-tut 1,02 (fark 0,14, eşik 0,20). BIST KÖTÜLEŞME sürüyor (−1,00 / −0,13; motorda bağlı değil; nedeni 24 Ara'da incelendi, yeni BIST verisi yok).
- Soru: 27 Ara'da ön kayıtsız bulunan 'SMA200 üstündeki hisse oranı %30 altına ilk inince al' (ABD 1998-2026: 12 olay, 10 artı, +6,3 puan) başka veride de tutuyor mu? Ölçütler getiriden önce yazıldı (7636f87); eşik değişmedi, 63 işlem günü.
| Piyasa | olay | artıda | olay ort. (tüm günler) | fark | ilk / ikinci yarı farkı | kaydırma p (Holm) |
|---|---|---|---|---|---|---|
| **ABD 1973-97** | 10 | 8 | %3,00 (%2,45) | +0,6 | +2,4 / −2,6 (2 olay) | 0,38 (1) |
| Avrupa 2000-26 | 15 | 10 | %1,91 (%1,02) | +0,9 | −3,7 / +3,8 | 0,36 (1) |
| Japonya 2001-26 | 18 | 12 | %4,16 (%2,13) | +2,0 | −1,1 / +6,2 | 0,17 (0,68) |
| BIST 2007-26 (USD) | 15 | 8 | −%0,52 (%1,30) | −1,8 | −5,5 / +0,9 | 0,56 (1) |
| Bağımsız havuz (ABD 1998+ krizleriyle çakışmayan) | 31 | 20 (ortalamanın üstü) | | +2,5 | tek olay çıkınca +2,0 … +3,3 | 0,13 |
- Dört ölçütten yalnız (2) geçti (üç piyasanın ikisinde artı). (1) iki yarı ve p, (3) havuz p, (4) benzer düşüş derinliği kıyası (ABD 1973-97 fark −0,05) geçmedi: ABD 1973-97'de genişlik, aynı derinlikte düşmüş endeksi almaktan fazlasını söylemiyor.
- Uzun ömürlü ayrı bir hisse listesiyle ABD 1998-2026 yine +6,5 puan (15 olay) çıkıyor; yani bulgu hisse seçiminden değil, dönemden. Avrupa ve Japonya'da da kazanç yalnız 2013 sonrasında; 2000-12'de (uzun ayı piyasaları) eksi. Hızlı toparlanan dönemlerin özelliği gibi duruyor (yorum, sınanmadı).
- Güç sınırı: sapma ABD'de 2,4, havuzda 2,2 puan; ~4 puandan küçük gerçek etki bu örnekle görülemez. 'Gösterilemedi', 'işe yaramaz' değil. Evrenler bugün yaşayan şirketler.
- Karar: motora kural bağlanmadı, ekran değişmedi (canlı metin zaten 'dip bölgesi tek başına erken çalar' diyor). Önceki gece (27 Ara, Dip göstergeleri kartı) arşivde.
- Denetim #10 ek duyarlılığı (`abd_dipgiris_duyarlilik.py`, ön kayıt sonucu değişmez): ana çalışma eksik oranı 'sinyal yok' sayıyordu, penceresi eksik 27 Nis 1973 (ve Japonya 19 Oca 2001) olaya girmişti. 60/60 geçerli gözlem şartıyla ABD 1973-97 9 olay, 7 artı, ort %3,09, fark +0,65 (ana: 10 / 8 / %3,00 / +0,55); havuz 30 olay, 20 artı fark, +2,61. Havuzdaki 20/31 yuvarlanmamış işaretle doğru (1987 farkı +0,004). Yeni veri çekiminde BIST tüm-gün ortalaması %1,30 → %1,35 kaydı; ABD sayıları aynı.

## Gece 29 Ara: hisse 'Fırsat kuralı' (%77–81) olay sayımında (`abd_firsat126.py`, `sonuclar/abd_firsat126_*`)
- İzleme (28 Ara verisi; FRED kapalı → önbellek): ABD'de kötüleşme yok, İÇERİDE KAL, 3y Sharpe 0,86 / al-tut 1,00 (fark 0,14, eşik 0,20). BIST KÖTÜLEŞME sürüyor (−1,00 / −0,13; motorda bağlı değil, nedeni 24 Ara'da incelendi; skor tazelendi).
- Ölçütler getiriden önce yazıldı (3005674). 365 hisse, 126 işlem günü; piyasa koşulunun kesintisiz dönemi = tek olay, olaylar eşit ağırlıklı.
| Dönem | olay | hisse-gün sayımı | **olay sayımı** | taban | aynı gün bütün hisseler | getiri farkı (aynı gün evrene göre) |
|---|---|---|---|---|---|---|
| 2001-26 | 17 | %80,8 | **%74,2** | %65,3 | %76,9 | +2,7 puan |
| 2001-13 | 9 | %82,9 | %78,3 | %65,9 | %80,1 | +3,7 |
| 2014-26 | 8 | %78,0 | %69,5 | %64,1 | %73,3 | +1,6 |
| 1994-2000 | 3 | %69,8 | %73,1 | %67,9 | | +3,8 |
- **Ön kayıtlı iki ölçüt de GEÇTİ:** oran tabanın üstünde (Holm p 0,010 — 29 Ara düzeltmesi, eski 0,001: kaydırma sınaması olayları kesilmiş seride kuruyordu; iki yarı artı; tek olay çıkınca +7,7 … +12,0), getiri farkı artı (Holm p 0,010; iki alt evren ve fonlar artı).
- Ama ekrandaki %77–81 hisse-günü sayımıdır; uzun krizler (2002-03, 2008-09, 2020) günlerin üçte ikisini oluşturuyor. Olay başına doğru sayı %74.
- Oranı yükselten **piyasa**, hisse koşulu değil: aynı günlerde bütün hisselerin %76,9'u artıda, kurala uyanların %74,2'si (−2,7 puan). Getiri farkı bugün yaşayan şirketlerle yukarı şişer; fonlarda +0,95 puan ve şanstan ayrılmıyor (p 0,36).
- Sonradan bakılan tanılar (`--ek`, ölçüt değil): kuralın yandığı İLK gün alanda oran %61,7, yani tabanın altında; olayın 60. gününden sonra %81,6 (7 olay). Kuralın seçildiği yıllardan sonraki 2019-26'da 5 olay, %67,6 / taban %62,9, p 0,17 (düzeltme: eski 0,09 aynı olay tanımını sınamıyordu, %68,7'yi sınıyordu). 'Yalnız ilk gün' satırının hisse-gün/gün oranı da düzeltildi: 1594 / %63,4 (eski 178.111 / %80,75 bütün günlerdendi). Ön kayıt 'bütün dairesel kaymalar' diyordu, kod uçlardan 126'şar kaymayı dışarıda bırakıyordu; sonuç bu tanımla kaldı, sıfır dışı bütün kaymalarla p ayrıca: hisse 2001-26 0,0055, 2001-13 0,0086 (0,0003 yerine), 2014-26 0,0655, 2019-26 0,1892; fon 2001-26 0,4248, 2001-13 0,5729, 2014-26 0,3803, 2019-26 0,6355. Karar değişmiyor. Veri 28 Ara'da yeniden indi, hisse-gün sayıları ±14 oynadı, oranlar aynı. 2022 olayı %24.
- Karar: motora bir şey bağlanmadı, ekran değişmedi. Hisse kartı cümlesi için düzeltme önerildi (aşağıda); karar erdem'de. 28 Ara bölümü arşive taşındı.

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
