# EMA kuralları sınaması (Martin Luk gönderisi) · Sınama 56

28 Aralık 2026. Yalnız ölçüm: kural, motor ve ekran değişmedi. Tanımlar sonuçtan önce yazıldı (`ON_KAYIT.md`); sonradan eklenenler aşağıda işaretli.

## Sonuç
**Hiçbirini eklemeyi önermiyorum.**

| Soru | Cevap |
|---|---|
| 9 günlük EMA dönüşünde alım | Yaramıyor. Maliyet iki katına çıkınca üç hisse grubunda da zarar |
| Canlı AL'a ek ikinci giriş, süzgeç ya da sıralama | Güvenilir katkı yok |
| 50 EMA'ya tepkide açığa satış | Zarar. ETF, hisse, SOXL ve DUST tarzı işlem, hepsi |
| SMA yerine EMA | Fark şans sınırında. Hisse tarafında kurallarımız zaten EMA kullanıyor |
| Kendi fikirlerim | Bir izleme adayı var: sektörü zayıf hissede kırılımdan uzak durmak. Kural olacak kadar kanıtlı değil |

## Gönderi hakkında
- Luk'un başarısı gerçek: 2025 ABD Yatırım Şampiyonası'nın 20.000 $ - 1 milyon $ hisse bölümünü %969,8 ile kazandı, 2024'te %283,1 yaptı ([yarışma duyurusu](https://www.businesswire.com/news/home/20260202090143/en/)). Aynı duyuruda 579 yarışmacı var; biz kazananı görüyoruz.
- Gönderi yalnız kazandıran işlemleri sayıyor. Benim tanımlarım da 2026'da o hisselerde benzer kazançlar buluyor (onun gerçek işlem tarihlerini bilmiyorum): DELL 30 Nisan +%13, MRVL 19 Mayıs +%38, altın madencileri (GDX) 17 Haziran açığa satış +%16. Aynı kurallar bütün hisselerde ve yıllarda uygulanınca kazanç kalmıyor.
- **Ölçemediğim:** gün içi giriş, dar stop, kendi hisse seçimi, kaldıraç. "Luk'un yaptığı işe yaramıyor" demiyorum; "kuralın günlük veriyle uygulanabilen hali işe yaramıyor" diyorum.

## Nasıl okunmalı
- Yıllık getiri / en büyük düşüş, 2010-2026, ertesi açılışta alım, gidiş-dönüş maliyet %0,2. Boştaki para hazine bonosunda.
- **SPY al-tut aynı dönemde %13,6 / −%34.** 1996-2009'da %6,0 / −%55.
- **Bizim liste:** bugünkü hisseler, batanlar yok, sayılar yukarı şişik. **S&P:** o günkü üyeler, çıkanların çoğunun fiyatı yok, biraz iyimser. **Kullanılmamış:** kurallarımızı ayarlarken hiç bakılmamış 585 hisse, onda da batanlar yok.
- R = bir işlemde göze alınan para. t değeri 2'nin altındaysa sonuç şanstan ayırt edilemez.
- Yaklaşık 65 tanım denendi. Bu kadar denemede birkaç tanesinin t 2 vermesi beklenir.

## 1. 9 EMA dönüşünde alım
Tanım: yükselen trenddeki, son 3 ayda en çok yükselen %20'lik dilimdeki hisse; 2-7 günlük geri çekilmede 9 EMA'ya değip üstünde kapanıyor. Günde en güçlü 3 hisse, işlem başına %0,5 risk.

| | Bizim liste | S&P | Kullanılmamış |
|---|---|---|---|
| Yıllık / düşüş | 3,9 / −41 | −2,5 / −63 | −1,0 / −55 |
| Maliyet 2 katı | −2,5 / −66 | −8,3 / −84 | −4,0 / −66 |
| 45 günlük dönemlerin artıda olanı (2x maliyet; şart %70) | %52 | %35 | %39 |
| İşlem başına (t) | +0,01R (0,5) | −0,05R (−1,7) | −0,03R (−1,0) |
| Aynı gün aynı güçteki hisselere göre 10 gün (t) | +%0,15 (1,1) | −%0,06 (−0,6) | −%0,11 (−0,3) |

- Kazanan işlem oranı %27-29. Günde 5 hisse almak ya da riski %1 yapmak sonucu değiştirmiyor.
- 1990-2009: bizim liste 2,2 / −47, S&P −2,3 / −65 (S&P üyelikleri 1996'da başlar).
- 22 Aralık'taki sınamada S&P %0,7 / −27 çıkmıştı; orada hisse şartı daha dardı (en güçlü %10, günlük oynaklık ≥ %4). İki tanımda da SPY'nin çok altında.
- **9'un özelliği yok.** 5, 7, 12, 15, 21 günlük EMA ve 9 günlük SMA da denendi. Bizim listede uzadıkça iyileşiyor (21 gün: 10,6 / −33) ama S&P'de 21 gün −0,7 / −33.

### Canlı AL kuralıyla birlikte
Taban, uygulamadaki kural (yalnız hacimli kırılımda AL). Üç tarama başlangıcının ortalaması; parantezde en kötü düşüş.

| 2 aylık liste | Bizim liste | S&P | Kullanılmamış |
|---|---|---|---|
| **Canlı kural** | **16,5 (−44)** | **6,8 (−45)** | **2,6 (−70)** |
| Yerine EMA9 dönüşü | 7,1 (−70) | 2,4 (−70) | −5,3 (−91) |
| Kırılımı bekle, ilk EMA9 dönüşünde al | 7,4 (−50) | 1,9 (−38) | 0,4 (−63) |
| Kırılımda al + dönüşte ikinci giriş | 16,8 (−43) | 4,1 (−41) | 1,7 (−71) |
| Yalnız yakında EMA9 dönüşü olan kırılım | 13,4 (−41) | 5,2 (−34) | 2,8 (−45) |
| EMA9 dönüşü olan öne | 16,5 (−52) | 7,4 (−50) | 3,6 (−60) |

| 2 haftalık liste | Bizim liste | S&P | Kullanılmamış |
|---|---|---|---|
| **Canlı kural** | **6,9 (−31)** | **2,1 (−40)** | **−5,9 (−77)** |
| Yerine EMA9 dönüşü | 4,2 (−76) | −0,1 (−69) | −1,5 (−64) |
| Kırılımı bekle, ilk EMA9 dönüşünde al | 3,4 (−42) | 0,4 (−50) | 0,4 (−46) |
| Kırılımda al + dönüşte ikinci giriş | 7,5 (−42) | 1,0 (−53) | −6,1 (−79) |
| Yalnız yakında EMA9 dönüşü olan kırılım | 5,0 (−32) | 1,1 (−30) | −0,5 (−32) |
| EMA9 dönüşü olan öne | 6,8 (−41) | 0,4 (−49) | −4,3 (−65) |

- Bizim listede ve S&P'de tabana göre hiçbir iyileşme t 1,64 eşiğini geçmiyor.
- Kullanılmamış hisselerde 2 haftalıkta bazıları geçiyor (t 1,9-2,3), ama orada canlı kural zaten çok zarar ediyor; bu değişiklikler kazandırmıyor, zararı azaltıyor.
- "Yalnız yakında dönüşü olan kırılım" 2 aylıkta düşüşü üç grupta da küçültüyor, getiriyi iki grupta düşürüyor. "Daha çok kazandıranı seç" ölçütüne uymuyor.
- **Canlı kural için de kötü haber:** o da bu düzende S&P'de ve kullanılmamış hisselerde SPY'nin çok gerisinde ve %70 şartını kendisi de geçmiyor (en iyi %62). Bu yeni değil, 22-26 Aralık denetimi de aynısını göstermişti.

## 2. 50 EMA'ya tepkide açığa satış
İki tanım ölçtüm. **Dar:** 50 EMA'yı kaybetmiş, 1 ATR uzaklaşmış, ilk tepkide 50 EMA'ya değip dönmüş. **Gevşek (sonradan eklendi):** dar tanım gönderideki SOXL ve DUST örneklerini yakalamadığı için "50 EMA altındaki her tepki dönüşü". Gevşek tanım DUST örneğine benzeyen işlemi buluyor, Temmuz SOXL işlemini yine bulmuyor.
İşlem başına sonuç, 2010-2026, varsayılan ödünç maliyeti dahil:

| | Dar tanım | Gevşek tanım |
|---|---|---|
| 27 sektör ve tema ETF'i | −0,26R (t −3,8), 362 işlem | −0,17R (t −4,7), 1.918 işlem |
| Aynısı, yalnız SPY 50 EMA altındayken | −0,32R (t −3,6) | −0,20R (t −3,3) |
| 3x ETF'i açığa satmak (SOXL, NUGT, FAS...) | −0,29R (t −3,0) | −0,15R (t −2,8) |
| Ters ETF almak (SOXS, DUST, FAZ...) | −0,47R (t −6,5) | −0,22R (t −3,8) |
| Hisseler: bizim liste | −0,15R (t −3,9) | −0,12R (t −5,4) |
| Hisseler: S&P | −0,17R (t −3,4) | −0,15R (t −6,0) |
| Hisseler: kullanılmamış | −0,15R (t −3,0) | −0,10R (t −3,9) |

Gevşek tanıma "50 EMA düşüyor olsun" şartı eklemek de kurtarmıyor (27 ETF'te −0,19R, t −4,7).

- Sebep çıkış kuralı değil: ETF'lerde sinyalden sonraki 10 günde fiyat düşmüyor, ortalama +%0,24. Sinyal düşüşü haber vermiyor.
- 1990-2009 daha az kötü (sektör fonlarında 1989'dan beri dar tanım +0,01R, t 0,0) ama kazanç yok.
- **Erime:** dar tanımda ana ETF hareketinin 2-3 katı işlem başına −%2,6 iken ters ETF'te gerçek sonuç −%4,0, 3x ETF'i açığa satınca −%1,9. Farkın bir kısmı erime, bir kısmı stopun kaldıraçlı ETF'te gün sonunda uygulanması. Sürekli tutulan SOXS 2011'den beri yılda −%71, DUST −%49.
- Canlı listelere eklenince (dar tanım, %0,5 risk) ETF açığa satışı 2 aylığı 16,5'ten 13,1'e, hisse açığa satışı 5,5'e indiriyor. Üç grupta da düşüş yönünde.
- Güvenilirlik: ödünç faizi varsayım (ETF %1, hisse %3, 3x ETF %5). Batan şirketler listede olmadığı için hisse sonucu olduğundan biraz kötü olabilir; ETF sonucunda bu sorun küçük.

## 3. EMA mı SMA mı
Hisse kurulumlarımız zaten EMA20 ve EMA50 ile çalışıyor. SMA olan iki yer var: SPY'nin 200/50 günlük kapısı ve hacim ortalaması. 2 aylık / 2 haftalık yıllık getiri farkı, puan:

| Değişiklik | Bizim liste | S&P | Kullanılmamış |
|---|---|---|---|
| SPY kapısı EMA olsun | −3,4 / −0,8 | +1,2 / −0,2 | +1,1 / −0,4 |
| Hacim ortalaması EMA olsun | −1,1 / +0,1 | −0,5 / −1,3 | −0,3 / +0,9 |
| Ters yön: hisse ortalamaları SMA olsun | +2,1 / +0,7 | −0,8 / −0,9 | ölçülmedi |

Yönler gruptan gruba değişiyor. 2 aylık sonuç yalnız tarama başlangıç gününe göre bizim listede 12,9 ile 18,7 arasında oynuyor; bu farklar onun içinde. İki kapı günlerin yalnız %3,9'unda farklı karar veriyor. Değiştirmek için sebep yok.

## 4. Kendi aday fikirlerim (gönderide yok)
| Fikir (2 aylık, yıllık puan farkı) | Bizim liste | S&P | Kullanılmamış | Karar |
|---|---|---|---|---|
| Sektör ETF'i 50 EMA altındaysa AL verme | +1,4 (t 0,6) | +1,9 (t 1,3) | +1,4 (t 0,9) | İzlenmeli, eklenmemeli |
| 1R kârdan sonra 21 EMA altı kapanışta sat | +1,9 (t 0,5) | −2,0 (t −1,5) | −3,3 (t −2,0) | Yaramıyor |
| Stop sonrası EMA9 dönüşünde yeniden al | −0,7 (t −0,6) | +0,1 (t 0,3) | −0,6 (t −1,7) | Yaramıyor |

**Sektör süzgeci neden aday:** Aynı gün kırılım yapan hisselerden sektörü güçlü olanlar, zayıf olanları ilk 10 günde geçiyor: bizim liste +%2,7 (t 3,4), S&P +%0,5 (t 0,8), kullanılmamış +%2,4 (t 2,4).
**Neden eklenmemeli:** 60 günde fark kayboluyor (t en çok 1,0). Etki çoğunlukla 2018 sonrası sağlık hisselerinden geliyor. 1996-2009'da bizim listede 2 aylık getiriyi 2,2 puan düşürüyor (ertesi açılışta çıkışla fark 0, bkz. 5. bölüm). 2 haftalık listede iki grupta hafif kötüleştiriyor.

## 5. Denetim sonrası (28 Aralık, issue #28)
ChatGPT iki nokta buldu, ikisi de doğruydu.

**Ödünç ücreti hatası.** Hafta sonu ya da tatilden sonra açılan kısa pozisyon, portföy hesabında giriş günü 1 yerine 3-4 günlük ücret ödüyordu. Düzeltildi, bütün kısa sonuçlar yeniden koşuldu. Uzun sonuçlar birebir aynı. İşlem başına R rakamları etkilenmiyordu. Kısa portföylerde yıllık getiri en çok 0,1 puan değişti. Canlı listeyle birlikte ana dönemde %0,2 maliyette fark en çok 0,06 puan; 1996'dan başlayan ek koşuda tek başlangıçta 0,4, 2x maliyette 1,1 puan (bir işlemin nakde sığıp sığmaması değiştiği için). Yukarıdaki tabloların hiçbir rakamı değişmedi.

**Çıkış anı.** Kapanışa bakıp aynı kapanışta satmak tam uygulanamaz. Kapanıştan üretilen bütün çıkışlar (EMA kırılması, süre dolması, canlı kuralınkiler dahil) ertesi açılışa alındı. Yıllık getiri, aynı kapanış → ertesi açılış:

| 2010-2026 | Bizim liste | S&P | Kullanılmamış |
|---|---|---|---|
| EMA9 dönüşü tek başına | 3,9 → 5,2 | −2,5 → −1,2 | −1,0 → −0,4 |
| Aynısı, maliyet 2 katı | −2,5 → −0,9 | −8,3 → −6,7 | −4,0 → −3,4 |
| Hissede açığa satış, işlem başına (dar) | −0,15R → −0,16R | −0,17R → −0,18R | −0,15R → −0,15R |
| Canlı 2 aylık | 16,5 → 16,4 | 6,8 → 5,4 | 2,6 → 2,2 |
| Canlı 2 haftalık | 6,9 → 7,5 | 2,1 → 2,2 | −5,9 → −5,7 |
| Sektör süzgecinin 2 aylığa katkısı (t) | +1,4 (0,6) → +1,3 (0,4) | +1,9 (1,3) → +4,5 (2,8) | +1,4 (0,9) → +1,2 (0,7) |

- ETF'te açığa satış −0,26R → −0,28R, 3x ETF'te −0,29R → −0,30R, ters ETF'te −0,47R → −0,46R. Gevşek tanımda da hepsi zararda.
- **Kararlar değişmiyor.** EMA9 dönüşü biraz iyileşiyor ama maliyet iki katına çıkınca üç grupta da zararda ve SPY'nin çok altında kalıyor. EMA9 eklerinin hiçbiri bizim listede ve S&P'de 1,64 eşiğini geçmiyor.
- **Sektör süzgeci S&P'de güçleniyor** (t 2,8), bizim listede güçlenmiyor (t 0,4). Ön kayıttaki şart iki grupta da geçmesiydi, 45 günlük dönemlerin artıda olanı da en çok %59; yine izleme adayı (6. bölüm: S&P'deki bu güçlenme de sağlam değil). 1996-2009'daki 2,2 puanlık zarar bu çıkışla sıfıra iniyor, yani o itiraz sağlam değilmiş.
- 2 aylık canlı listenin bizim hisselerdeki en kötü düşüşü −%44'ten −%61'e çıkıyor. Tek bir tarama başlangıcından geliyor (diğer ikisi −%36 ve −%46): çıkış parası bir gün geç geldiği için başka hisseler alınıyor. Bu düşüş rakamlarının ne kadar şansa bağlı olduğunu gösteriyor.

Tablolar: `sonuc/*_ertesi.*`, yan yana döküm `sonuc/kapanis_ertesi.txt`, düzeltme öncesi/sonrası `sonuc/odunc_once_sonra.txt`.

## 6. İkinci hedefte geleceğe bakma (28 Aralık, issue #28)
ChatGPT üçüncü bir hata buldu, doğruydu. Canlı kuralın sınama kodu, 2. hedefe değildiğinde "hedeften sat" ya da "iz sür" kararını o günün henüz bilinmeyen kapanışına bakarak veriyordu. İki uygulanabilir hal ölçüldü: **(a)** 2. hedefte her zaman sat, **(b)** kapanışı bekle; EMA20 üstündeyse iz sür, altındaysa kapanışta (ya da ertesi açılışta) sat.

**Hata neredeyse hiç devreye girmiyor.** 2010-2026'da canlı havuzdaki bütün adaylarda, iki liste ve üç grup toplam yaklaşık 233 bin işlem yolundan yalnız 14'ünde 2. hedef günü kapanış EMA20 altında kaldı (`sonuc/t2_say.txt`). Kırılımla alınan hisse 2. hedefe değdiğinde neredeyse hep ortalamanın üstünde.

Canlı kural, yıllık getiri, ertesi açılışta çıkış (parantezde aynı kapanışta çıkış):

| | Bizim liste | S&P | Kullanılmamış |
|---|---|---|---|
| 2 aylık, eski kod | 16,4 (16,5) | 5,4 (6,8) | 2,2 (2,6) |
| 2 aylık, (a) hep sat | 16,6 (17,3) | 6,1 (8,4) | 3,1 (2,0) |
| 2 aylık, (b) kapanışta karar | 16,3 (16,5) | 5,4 (6,8) | 2,2 (2,6) |
| 2 haftalık, eski kod | 7,5 (6,9) | 2,2 (2,1) | −5,7 (−5,9) |
| 2 haftalık, (a) hep sat | 7,2 (6,5) | 2,3 (1,9) | −5,6 (−5,9) |
| 2 haftalık, (b) kapanışta karar | 7,5 (6,9) | 2,2 (2,1) | −5,7 (−5,9) |

- (b) eski sonucu veriyor: hatanın etkisi 0,1 puan. Bizim listenin 2 aylığındaki −%61'lik düşüş (b)'de de var, (a)'da −%43.
- (a) başka bir çıkış kuralıdır, hata düzeltmesi değil. Farkı karışık yönlü; ondan ders çıkarmıyorum.
- **EMA kararları aynı.** EMA9 eklerinin hiçbiri iki halde de bizim listede ya da S&P'de 1,64 eşiğini geçmiyor. %70 şartını yine kimse geçmiyor (canlı kuralda en iyi %63).
- **Sektör süzgecinin S&P'deki t 2,8'i kırılgan:** (b)'de 2,8 kalıyor ama (a)'da 1,2'ye, aynı kapanışta çıkışla −0,3'e iniyor. İzleme kararını desteklemeye yetiyor, kural yapmaya yetmiyor.
- Bu hata yalnız canlı kuralla birlikte ölçülen tabloları ilgilendiriyor. Tek başına EMA9 ve açığa satış ayrı kod kullanıyor.

Kod: `t2_karar.py` (Motor ABD'nin dosyasına dokunmadan sarmalar). Dökümler: `sonuc/t2_eski_*.txt`.

## 7. Sektör süzgeci izlemede
erdem 28 Aralık'ta izlemeyi onayladı. Kural ve ekran değişmedi. Ölçütler `izle_sektor.py` başında, sonuç görülmeden yazıldı; defter `izle_sektor.json`, ayda bir güncellenir.

## Hesap
Para hesabı Decimal (28 hane, yarımda çifte yuvarlama), canlı ölçüm motoruyla eşitliği testle doğrulandı. Birlikte ölçülen sayıların hepsi SPY kapısı, likidite şartı ve hacim sırası açıkken alındı.
Kod: `engine/sinama_ema/`, dal `claude/project-thread-lt6tsn`. Tablolar: `sonuc/`.
