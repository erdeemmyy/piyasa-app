# Değerleme puanı — 1. ve 2. tur ("kendi geçmişine göre ucuz mu pahalı mı", 0-100): yeniden kurulum ve sınama (20 Ara 2026)

İstek: üçüncü taraf, kaynak kodu kapalı bir TradingView göstergesi (0-20 ucuz, 20-80 normal, 80-100 pahalı; ekranda S&P 500 "76,2/100",
"F/K 23,55 / medyan 24,21"). Formül açık değil, yalnız F/K'nın kendi medyanıyla karşılaştırıldığı görünüyor. Biz açık veriyle kendi karşılığımızı kurduk.
Kural ya da ekran değişikliği YAPILMADI.

## Veri ve bakış hatası önlemi
- Endeks: Shiller aylık S&P verisi 1871-2026 (`girdi/sp500_aylik.csv`, açık veri seti). Kazanç ve temettü **6 ay gecikmeli** kullanıldı; ay sonu hesaplanan puan ertesi işlem gününden itibaren uygulanır. Yüzdelik her ay yalnız o aya kadarki geçmişle hesaplanır: genişleyen pencere 1900'den başlar, en az 20 yıl veri ister; ayrıca kayan 20 yıllık pencere. Veri bugünkü sürüm, sonradan düzeltilmiş olabilir.
- Hisse: SEC XBRL çeyreklik hisse başı kâr. Her çeyrek **ilk açıklandığı tarihle** alındı, sonradan düzeltilen değer kullanılmadı. Fiyat Yahoo kapanışı; kâr, açıklanmasından sonraki bölünmelere göre düzeltildi (`girdi/hbk.csv.gz`, `girdi/bolunme.csv`).
  - F/K son 4 ardışık çeyreğin toplamı. Puan, hissenin kendi haftalık F/K geçmişindeki yüzdeliği; en az 3 yıl veri istenir.
  - XBRL 2009'da başladığı için hisse sınaması 2011'den başlıyor.
- **Yanlılık:** hisse evreni bugünkü 566 hisse (Motor ABD canlı kurulum havuzu). Batanlar evrende yok ve bugün yükselişte olanlar fazla temsil ediliyor. 51 yabancı şirkette (20-F) XBRL kârı yok.

## Puan (endeks)
4 ölçütün kendi geçmişindeki yüzdeliklerinin ortalaması (yüksek = pahalı):
- F/K (son 12 ay)
- CAPE
- temettü verimi (ters)
- kazanç verimi − 10 yıllık faiz (ters)

Bugün (Ara 2026) puan **93** (20 yıllık pencereyle 87): F/K 26,9, yüzdelik 92; CAPE 37,6, yüzdelik 96. Gösterge 76 diyor; muhtemelen ileriye dönük F/K ya da farklı bir pencere kullanıyor.

## 1. Endeks: bölgeler sonraki getiriyi ayırıyor mu?
Ölçü: sonraki 12 ay toplam getiri (temettü dahil) ortalaması ve 12 ay içindeki en büyük düşüş. Genişleyen puanla:

| Dönem | Ucuz | Normal | Pahalı | Sıra korelasyonu |
|---|---|---|---|---|
| 1950-1989 | +38,2 (10 ay) | +15,5 (300) | +4,4 (170) | −0,40 |
| 1990-2007 | — (0) | +10,3 (13) | +11,0 (203) | −0,06 |
| 2008-2026 | — (0) | +13,9 (103) | +13,6 (125) | −0,11 |

1990'dan beri S&P ayların **%74'ünde "pahalı"** bölgedeydi ve "ucuz" bölgeye hiç girmedi. Pahalı ve normal bölgelerin 12 aylık getirisi ve düşüşü neredeyse aynı. 1990 öncesinde çalışan ayrım 1990 sonrasında kaybolmuş. 20 yıllık pencere, yalnız F/K ve yalnız CAPE ile sonuç aynı (`sonuc/endeks.txt`).

## 2. Endeks: canlı piyasa kuralıyla BİRLİKTE
Günlük, temettü dahil, nakit hazine bonosu, %0,1 maliyet. Değerler yıllık % / en büyük düşüş % / Sharpe.

| Seçenek | 1990-2026 | 1990-2007 | 2008-2026 | 1962-1989 |
|---|---|---|---|---|
| Canlı kural | **11,61 / −33,8 / 0,82** | 11,31 / −20,4 | 11,89 / −33,8 | 10,56 / −32,9 |
| Al-tut | 10,71 / −55,3 / 0,66 | | | |
| Pahalıda ağırlık en çok 0,7 | 10,24 / −31,3 / 0,86 | 9,46 / −15,8 | 10,98 / −31,3 | 10,91 / −25,9 |
| Pahalıda ağırlık ×0,5 | 9,25 / −29,7 / 0,89 | | | |
| Puana göre kademeli azaltma | 8,99 / −25,2 / 0,93 | | | |
| [Aday B] pahalı VE 200 günlüğün altında → en çok 0,5 | 11,01 / −34,4 / 0,83 | 10,06 / −18,7 | 11,92 / −34,4 | 11,49 / −28,1 |
| Ucuzda tam pozisyon | Canlı kuralla aynı (1990 sonrası ucuz ay yok) | | | |

Değerleme puanı canlı kurala eklendiğinde 1990-2026'da yıllık getiri 0,6-2,6 puan **düşüyor**. Düşüş sınırı biraz azalıyor ama getiri kaybı daha büyük. Seçenek seçerken getiri esas alınıyor; bu yüzden **katkı yok**.

## 3. Hisse: 2 haftalık ve 2 aylık canlı seçimle BİRLİKTE (2011-2026)
İşlem sonuçları Motor ABD sınamasından alındı (R10, R60). Seçim canlı kuralla aynı.

| Bölge (canlı seçilen işlemler) | 2 hafta R10 | 2 ay R60 |
|---|---|---|
| Ucuz (<20) | −0,049 (83) | −0,236 (18) |
| Normal | +0,114 (263) | +0,129 (72) |
| Pahalı (≥80) | −0,015 (215) | +0,366 (62) |
| Zarar eden | +0,114 (797) | +0,649 (267) |
| Puan yok (3 yıldan az kâr geçmişi) | +0,076 (2.112) | +0,323 (743) |
| **Tümü** | **+0,079 (3.470)** | **+0,379 (1.162)** |

Sıralamadan önce eleme yapılınca (boşalan yere sıradaki aday geliyor):

| Seçenek | 2 hafta | 2 ay |
|---|---|---|
| Pahalıları çıkar | +0,081 | +0,396 |
| Pahalı ve zarar edenleri çıkar | +0,075 | +0,352 |
| Yalnız ucuz | +0,028 | +0,241 |
| Zarar edenleri çıkar | +0,079 | +0,360 |

"Pahalıları çıkar" işlem başına +0,002 / +0,017 R ekliyor. Bu, işlemlerin yalnız ~%2-6'sını değiştiren, gürültü düzeyinde bir fark. "Ucuz" hisseler canlı seçimde en kötü grup. **Katkı yok.**

## 4. Uzun vade vekili (tüm evren, 2011-2026)
Uzun vade listesinin geçmiş üyeliği elimizde yok, bu yüzden tüm evrene baktık. 12 aylık getirinin evren ortalamasından farkı:

| Grup | 2011-18 | 2019-26 |
|---|---|---|
| Kendi geçmişine göre ucuz | −7,3 | −15,4 |
| Normal | −7,7 | −13,4 |
| Pahalı | −5,3 | −12,2 |

Kâr eden hisseler içinde ucuz olan pahalıdan **daha kötü**. Zarar edenler evreni geçiyor; bu, bugünkü evren yanlılığını gösteriyor. Ucuzluk bu evrende getiri sinyali değil.

## 5. Kendi aday fikirlerimiz (ayrı)
- **A. Evren içi ucuzluk** (kazanç verimine göre en ucuz %20; klasik değer faktörü): 12 ayda −7,6 (t −3,3) / −12,1, kötü.
- **B. Pahalı VE 200 günlüğün altında → ağırlık en çok 0,5:**
  - 1962-1989'da iyi: 11,49 / −28,1 vs canlı kural 10,56 / −32,9.
  - 2008-2026'da yaklaşık aynı.
  - 1990-2007'de kötü: 10,06 vs 11,31.
  - Karışık, bağlanmadı.
- **C. Ucuz VE 200 günlüğün üstünde → tam pozisyon:** 1990 sonrasında hiç tetiklenmedi.

## Sonuç ve öneri
Gösterge mantığı (kendi geçmişine göre F/K yüzdeliği) açık veriyle kuruldu. Ama ne endekste ne de hisse listelerinde canlı kurallara katkı yapıyor:
- **Endekste:** 1990'dan beri sürekli "pahalı" ve getiriyi ayırmıyor; kurala eklenince getiri düşüyor.
- **Hissede:** canlı seçimde ucuzlar en kötü, pahalıları elemek gürültü düzeyinde.

**Bağlanmasın.** İstenirse yalnız "bilgi · sınanmamış" bir sayı olarak gösterilebilir (ekran kararı Tasarım'da ve erdem'de). ChatGPT incelemesi için kod ve sonuçlar `engine/algoritma/deger/` altında.

## 2. TUR (20 Ara akşam): göstergenin açıklanan bileşenleriyle
Gösterge yazarının açıklamasına göre bileşenler: Shiller CAPE, ileriye dönük F/K, geçmiş F/K, fiyat/satış ve "kazanç verimi − ABD 10 yıllık faiz".
Açıklamadaki doğrulama noktaları: S&P bugün 76,2; Eylül 2008'de 0; 2013-2026'da aylıkta hiç yeşil bölgeye (0-20) girmemiş; NVDA 1,5; MU ve UBER ucuz.

**Kullanılan veri:**
- **İleriye dönük F/K:** ücretsiz geçmiş verisi yok (analist tahmin arşivi ücretli), bu yüzden kullanılmadı.
- **Endeks fiyat/satış:** S&P satış serisinin ücretsiz uzun geçmişi bulunamadı, kullanılmadı.
- **Endeks puanı:** F/K + CAPE + (10y − kazanç verimi).
- **Hisse puanı:** F/K + fiyat/satış (SEC gelir ve seyreltilmiş pay; ilk açıklanan değer, bölünme düzeltmeli) + (10y − kazanç verimi).

**Yeniden kurulum ve doğrulama:** Endekste 10 pencere/yöntem denendi (`sonuc/endeks.txt`, en üstte). En iyi uyan: **son 10 yıla göre yüzdeliklerin ortalaması**.

| Doğrulama noktası | Bizim puanımız | Açıklamadaki değer |
|---|---|---|
| Eylül 2008 | 8,8 | 0 |
| Mart 2009 | 3,8 | — |
| 2013-2026 en düşük | 26 | yeşile hiç girmedi |
| Bugün | **76,0** | 76,2 |

10 seçenek 3 noktaya uyduruldu; bu, aşırı uyum riski taşıyor.

Hisse tarafı:

| Hisse | Bizim puanımız | Açıklamadaki | Uyum |
|---|---|---|---|
| NVDA | 3,8 | 1,5 | Tutuyor |
| MU | 53,6 | ucuz | Tutmuyor |
| UBER | 34,0 | ucuz | Tutmuyor |

MU ve UBER'deki fark büyük olasılıkla ileriye dönük F/K'dan geliyor; bu bileşen bizde yok.

**Sınamalar bu puanla tekrarlandı:**

Endeks, sonraki 12 ay getirisi ve 12 ay içindeki en büyük düşüş (1990-2026):

| Bölge | 12 ay getiri % | En büyük düşüş % | Ay |
|---|---|---|---|
| Ucuz | +8,0 | −16,4 | 75 |
| Normal | **+14,8** | −13,2 | 241 |
| Pahalı | +10,2 | −12,9 | 128 |

Yeşil bölge **en kötü**: puan çöküşlerin ortasında ucuzluyor ve düşüş sürüyor. Yazarın kendi uyarısı da bu (Eylül 2008 → Mart 2009).

Canlı piyasa kuralıyla birlikte, 1990-2026 (yıllık % / en büyük düşüş %):

| Seçenek | Sonuç |
|---|---|
| Canlı kural | **11,61 / −33,8** |
| Pahalıda ağırlık en çok 0,7 | 11,47 / −33,8 (1990-2007 iyi, 2008-2026 kötü) |
| Ucuzda tam pozisyon | 10,56 / **−55,2** (çöküşte alım) |
| Kademeli azaltma | 10,55 / −31,5 |

Hisse, canlı seçimde işlem başı R (2011-2026):

| Grup | 2 hafta | 2 ay |
|---|---|---|
| Ucuz | −0,016 (79 işlem) | −0,700 (19 işlem) |
| Normal | +0,122 | +0,278 |
| Pahalı | +0,009 | +0,483 |
| Tümü | +0,079 | +0,379 |

Sıralamadan önce eleme yapılınca:

| Seçenek | 2 hafta | 2 ay |
|---|---|---|
| Ucuzları çıkar | +0,077 | +0,408 |
| Pahalıları çıkar | +0,083 | +0,384 |

2 aylıkta "ucuzları çıkar" +0,029 R ekliyor, ama yalnız 19 işlemi değiştiriyor (2011-18'de 4, 2019-26'da 15). Bu açıkça iyi sayılmaz.

Uzun vade vekilinde 12 ay getiri farkı, 2011-18 / 2019-26:
- Ucuz: −9,1 / −16,4
- Pahalı: −5,2 / −11,0

Ucuz yine pahalıdan kötü.

**2. tur sonucu:** Gösterge açık veriyle büyük ölçüde yeniden üretildi (S&P bugün 76,0, NVDA 3,8). Ancak 1. turun sonucu değişmedi:
- Endekste getiriyi ayırmıyor.
- Yeşil bölge en kötü dönem.
- Canlı kurala ve listelere katkısı yok.

**Bağlanmasın.** Puan bilgi olarak gösterilebilir, ama "ucuz = al" diye sunulmamalı.

Not: 2. turda hisse kâr kavramı seçimi düzeltildi (şirket kavram değiştirdiyse en güncel kayıtlı olan). 1. tur hisse rakamları bu yüzden çok az değişti; `sonuc/hisse.txt` içinde güncel hâli var.

## Denetim #20 (21 Ara): türetilmiş 4. çeyrek, kalibrasyon, belirsizlik
**Endeks tanımı sabitlendi.** Tanım = F/K, CAPE ve (10y − kazanç verimi) ölçütlerinin son 10 yıla göre yüzdeliklerinin ortalaması (`SABIT`, deger_endeks.py). Bu tanım 10 aday arasından doğrulama noktalarına bakılarak seçildi; bu yüzden **kalibrasyon** sayılır, bağımsız kanıt değildir.

**Belirsizlik.** Sonraki 12 ay toplam getirisi %, 1990-2026, `sonuc/endeks.txt` BELİRSİZLİK tablosu:

| Bölge | Ay | n12 | Ortalama | Medyan | En düşük | Örtüşmez pencere (ort.) | Yıllar |
|---|---|---|---|---|---|---|---|
| Ucuz | 75 | 75 | 7,99 | 12,42 | −43,3 | 8 (7,58) | 2004-2012 |
| Normal | 241 | 239 | 14,76 | 16,02 | −36,1 | 26 (14,97) | 1990-2023 |
| Pahalı | 128 | 118 | 10,22 | 12,83 | −24,4 | 14 (13,66) | 1991-2025 |

- Ucuz aylar iki kümede toplanıyor: 2004-07'de 35 ay (ortalama 6,4) ve 2008-12'de 40 ay (ortalama 9,4).
- En çok 8 bağımsız 12 aylık pencere var. Bu sayıyla ucuz bölge için bir üstünlük de, istatistiksel olarak sağlam bir aşağı yönlü fark da gösterilemiyor.
- **Bağımsız üstünlük kanıtı yok.**

**Hisse: türetilmiş 4. çeyrek dışlanınca.** HBK satırlarının %13'ü (3.309 / 24.901) 4. çeyrekti ve yıllık − 3 çeyrek ile türetilmişti. İki ayrı tanımla yeniden ölçüldü:
- **yıllık:** yalnız raporlanan yıllık HBK; türetme yok, 10-K'dan sonra geçerli.
- **net kâr:** son 4 çeyrek net kâr / son seyreltilmiş pay. Net kârın 4. çeyreği toplanabildiği için hisse başına çıkarma yapılmıyor.

2. tur puanı, canlı seçim, işlem başı R (2011-2026). Hücreler: çeyrek (temel) / yıllık / net kâr.

| Grup | 2 hafta | 2 ay |
|---|---|---|
| Ucuz | −0,016 / +0,071 / −0,044 | −0,700 / −0,507 / −0,620 |
| Pahalı | +0,009 / +0,088 / +0,022 | +0,483 / +0,652 / +0,308 |
| Tümü | +0,079 | +0,379 |

Sıralamadan önce eleme, işlem başı R. Hücreler aynı sırada:

| Filtre | 2 hafta | 2 ay |
|---|---|---|
| Ucuzları çıkar | +0,077 / +0,081 / +0,078 | +0,408 / +0,406 / +0,410 |
| Pahalıları çıkar | +0,083 / +0,080 / +0,080 | +0,384 / +0,375 / +0,393 |

Uzun vade vekili, 12 ay, 2019-2026, getirinin evren ortalamasından farkı:
- Ucuz: −16,4 / −14,3 / −14,1
- Pahalı: −11,0 / −8,7 / −10,6

Doğrulama noktalarında, çeyrek ve net kâr tanımlarıyla NVDA 3,8, MU 53,6, UBER 34. Yıllık tanımla NVDA 25 çıkıyor, çünkü yıllık kâr bayat kalıyor.

**Sonuç değişmedi:**
- Hiçbir tanımda üstünlük yok.
- "Ucuzları çıkar" 2 aylıkta üç tanımda da ~+0,03 R ekliyor, ama yalnız 19-29 işlemi değiştiriyor; açıkça iyi değil.
- Bağlanmadı.

Çalıştırma:
- `python algoritma/deger/deger_endeks.py`
- `python algoritma/deger/deger_hisse_veri.py` (SEC + Yahoo, ~3 dk; Motor ABD dosyaları /tmp/deger/ma'ya `git show origin/kol/motor-abd:engine/sinama_abd/{canli_havuz,islemler_tsaday}.csv.gz` ile)
- `python algoritma/deger/deger_hisse.py [--hbk=ceyrek|yillik|net_kar]`
