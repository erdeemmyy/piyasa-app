# Uzun vade test planı: sonuçlar

22 Aralık 2026. Yalnız sınama: hiçbir kural, uygulama kodu ya da yayın değişmedi. ChatGPT denetimi yapılmadı.

## Kısa cevap

1. **Canlı uzun vade çekirdeğinin üstünlüğüne kanıt yok.** Bizim hisselerde yılda %18,9 getirdi, aynı hisseleri hiç seçmeden eşit tutmak %18,7. O günkü S&P 500 üyelerinde %9,2 getirdi; eşit tutmak %12,9, SPY %13,6.
2. **Denenen 100 değişiklikten hiçbiri iki hisse grubunda birden anlamlı iyileşme sağlamadı.** Çok deneme yapıldığı hesaba katılınca tek grupta bile geçen yok.
3. **En dikkat çekici bulgu: kural sadeleşince kötüleşmiyor.** Yalnız "en yüksek fs2'li 20 hisse, sırası 40'ın dışına düşünce değiştir" canlı çekirdekten bizim listede yılda 3,4, S&P'de 5,6 puan iyi. Bedeli daha derin düşüş (−%42 ve −%40; canlı −%31 ve −%27).
4. **Temel veride geleceğe bakma yok.** Ama canlıda iki veri hatası var: SITM'in piyasa değeri 14,8 yerine 4,9 milyar $ okunuyor; INCY'de yıllar önceki borç hâlâ sayılıyor (fs2 42, doğrusu 55).
5. **Elle seçilen listeler henüz ölçülemez:** 2-4 işlem günlük geçmişleri var.

## Nasıl ölçüldü

- **Dönem:** Ocak 2011 – 18 Aralık 2026, yanında 2017-2026. 2010'dan başlanamadı: şirketlerin SEC'e makine okunur verisi büyüme hesabına ancak 2010 sonunda yetiyor.
- **İki hisse grubu:**
  - *Bizim liste*: uygulamanın bugünkü ABD hisseleri, yazılım hariç (siber güvenlik kalır), günlük işlem tutarı 20 milyon $ üstü. 2011'de yaklaşık 110, 2026'da 417 hisse. Bugünden geriye seçildiği için rakamlar **şişik**.
  - *S&P 500*: her hafta o gün endekste olan hisseler, 196'dan 448'e. Çıkarılan üyelerin çoğunun fiyatı yok, o yüzden bu da biraz iyimser. Yazılım dahildir; sektör sınırı yalnız bizim listede de olan hisselere uygulanabildi.
- **Zamanlama:** karar hafta sonu kapanışında, işlem ertesi açılışta. Alış ve satış toplamı %0,2 maliyet. 8 farklı başlangıç haftasının ortalaması.
- **İki taban, her varyantta tek değişiklik:**
  - **A, canlı çekirdek:** uygulamadaki fs2 kuralının tamamı (fs2 ≥ 70 gir, < 40 çık, teknik puan, 0,85 × SMA200, haftada en çok 3 rotasyon, sektörden 3, stop, en üst hedefte sat, SPY 200 günlüğün altındayken alım kademesi şartı). Sağlam, ucuz yenilikçi, tez ve robotik yerleri yok.
  - **B, sade fs2:** en yüksek fs2'li 20 hisse, sırası 40'ın dışına düşen çıkar. Başka şart yok.
- **"t"** şansla açıklanma ölçüsü: 2 ve üstü zor şans demek. 100 deneme yapılınca birkaç tane 2 üstü t şansla da çıkar; bu yüzden ayrıca çoklu deneme düzeltmesi uygulandı.
- **Hassasiyet sınırı:** bu düzen bizim listede tabana göre yılda yaklaşık 4,5, S&P'de 2,7 puandan küçük farkları güvenle göremez. "Kanıt yok", "işe yaramaz" demek değildir.
- **Rakam oynaklığı:** bilançoyu yalnız bir gün geç kullanmak canlı çekirdeği +2,8, beş gün geç kullanmak −2,3 puan oynattı. A'nın tek rakamını ±3 puan okuyun.

## 1. Baz hat

Yıllık getiri / en büyük düşüş, %.

| 2011-2026 | Bizim liste | S&P 500 (o günkü) |
|---|---|---|
| A, canlı çekirdek | 18,9 / −31,1 | 9,2 / −27,2 |
| B, sade fs2 | 22,4 / −41,9 | 14,8 / −40,2 |
| Aynı hisseleri eşit tut | 18,7 / −36,9 | 12,9 / −39,3 |
| SPY | 13,6 / −33,7 | 13,6 / −33,7 |

| 2017-2026 | Bizim liste | S&P 500 (o günkü) |
|---|---|---|
| A, canlı çekirdek | 21,8 / −31,1 | 10,8 / −27,2 |
| B, sade fs2 | 25,4 / −41,9 | 15,6 / −40,2 |
| Aynı hisseleri eşit tut | 19,8 / −36,9 | 12,3 / −39,3 |
| SPY | 14,4 / −33,7 | 14,4 / −33,7 |

**Eşit tutmaya göre fark (2011-2026, puan/yıl):**

| | Fark | %95 aralık | p | t |
|---|---|---|---|---|
| A, bizim liste | +0,2 | −6,8 ile +8,4 | 0,95 | 0,1 |
| A, S&P | −3,7 | −8,2 ile +1,0 | 0,12 | −1,5 |
| B, bizim liste | +3,7 | −4,6 ile +13,0 | 0,40 | 0,9 |
| B, S&P | +1,9 | −2,5 ile +6,7 | 0,41 | 0,8 |

**Rastgele seçime göre** (aynı kural düzeni, bilgisiz puan, 200 tekrar; p = rastgelelerin kuralı yakalama payı):

| 2011-2026 | Kural | Rastgele ortalama (%95'i) | p |
|---|---|---|---|
| A, bizim liste | 18,9 | 16,7 (12,8 – 20,8) | 0,15 |
| A, S&P | 9,2 | 11,3 (8,6 – 14,0) | 0,92 |
| B, bizim liste | 22,4 | 17,7 (13,9 – 22,4) | 0,04 |
| B, S&P | 14,8 | 12,3 (9,3 – 15,1) | 0,07 |

Okuma:
- **fs2 sıralamasında zayıf bir bilgi olabilir:** B iki grupta da rastgeleyi geçiyor (p 0,04 ve 0,07). Eşit tutmaya karşı ise anlamlı değil.
- **Canlı çekirdekte bu bilgi kayboluyor.** A pozisyonu ortalama 2,8 ay tutuyor ve yılda 4,2 kez dönüyor: uygulamada "uzun vade" yazan kural aslında üç aylık bir kural. B 6,8 ay tutuyor, yılda 2,1 kez dönüyor.
- **Dönemler dengesiz.** A'nın bizim listede eşit tutmaya farkı: 2011-14 −4,7 · 2015-18 −2,9 · 2019-22 −5,9 · 2023-26 **+16,9**. Artının tamamı son 4 yıldan. B: −1,2 · −1,2 · +7,3 · +10,8. fs2 de bu son dönemin verisine bakılarak tanımlanmıştı.
- **Birkaç hisseye bağlı:** bizim listede en çok kazandıran 3 hisse çıkınca A'nın farkı −3,3, B'ninki +1,9.

**19 Aralık raporundaki "+11,5 puan, en umut verici aday" düzeltmesi.** Aynı fikir (B) bugünkü ölçümde +3,7. Uygulamadaki likidite ve yazılım sınırlarını kaldırınca tekrar +12,7 (34,4'e karşı 21,8) çıkıyor. Yani o üstünlüğün çoğu, o gün işlem hacmi düşük olup sonradan büyümüş hisselerden ve yazılımdan geliyordu; uygulamanın alabileceği hisselerde yok. O adayı "umut verici" diye saymayın.

## 2. Temel veride ileri bakma

**Geleceğe bakma bulunmadı.** Her karar yalnız o güne kadar SEC'e dosyalanmış kayıtları kullanıyor.

| Tabana göre fark, puan/yıl (bizim liste / S&P) | A | B |
|---|---|---|
| Bilançoyu dosyalamadan 1 gün sonra kullan | +2,8 / −0,5 | −1,7 / −1,3 |
| 5 gün sonra kullan | −2,3 / −0,6 | −1,1 / −1,5 |
| *Hileli:* çeyrek biter bitmez biliniyormuş gibi | +0,3 / +4,3 | **+7,0** / +1,2 |
| *Hileli:* sonradan düzeltilmiş rakamlar | −2,0 / −1,5 | −1,2 / −0,4 |

- Dosyalama ile çeyrek sonu arasında ortanca 36 gün var. Bu süreyi yok saymak getiriyi yılda 7 puana kadar şişirirdi; sınamalarımız bunu yapmıyor.
- Kayıtların %7'sinde gelir sonradan %1'den fazla değişmiş, ama sonuca katkısı yok.

**İki veri hatası (canlı kodda da var, düzeltilmedi):**
1. **Hisse bölünmesi.** Bölünmeden sonraki ilk bilançoya kadar hisse sayısı eski kalıyor, şirket olduğundan ucuz görünüyor. Canlı kodu bugün çalıştırıp doğruladım: **SITM** (7 Aralık'ta 3'e bölündü) 14,8 yerine 4,9 milyar $ okunuyor; fs2'si 64, doğrusu 53. Tarihte hisse-haftaların %0,4'ünü, fs2 ≥ 70 olanların %1,1'ini etkiliyor.
2. **Eski bilanço kalemi.** Şirket bir borç kalemini artık yazmıyorsa yıllar önceki değeri sayılmaya devam ediyor. Doğrulanan örnek **INCY** (fs2 42 → 55; Motor ABD de aynı sonucu buldu).

**Düzeltme (23 Aralık):** ilk sürümde "482 hissenin 5'i" ve HHH 80 → 92 yazıyordu; bu yanlıştı. Eski kalemi atınca borcu 0 saymışım. Oysa CVS, RTX, KO gibi şirketler borcu listemizde olmayan başka bir SEC etiketiyle bildiriyor, HHH ise yalnız yıllık bilançoda. Eldeki kayıtlarda borcu görünen 777 hissenin 175'inde güncel etiket yok. Doğru çözüm kalemi atmak değil, güncel etiketi eklemek. Etkilenen bütün satırlar iki ayrı okumayla yeniden koşuldu (`borc_kontrol.py`, `sonuc/borc_*.csv`): güncel kalem yoksa son bilinen değer, ya da her yerde canlı kodun değeri. Sonuçlar değişmedi; aşağıdaki tablolar birinci okumadır.

Dürüst not: bu hataları düzeltmek geçmiş getiriyi artırmıyor. Güncel kalemi olmayanda son bilinen değer kullanılınca fark bizim listede A'da −0,7, B'de −0,7, S&P'de +0,3 ve +0,1; hiçbiri anlamlı değil. Yalnız bölünmeyi düzeltmek bizim listede A'yı 2,8 puan düşürüyor (t −2,4), öteki üç ölçümde fark sıfıra yakın: hata, yükselip bölünen hisseleri yanlışlıkla ucuz göstermiş olabilir. Yanlış veri yine de düzeltilmeli.

## 3. Kalite ve borç süzgeci

Tabana göre fark, puan/yıl, 2011-2026. Verisi eksik hisse elenmedi (ROIC verisi %85, nakit akışı %90, faiz %76 dolu).

| Süzgeç | A: bizim / S&P | B: bizim / S&P |
|---|---|---|
| ROIC ≥ %12 | −4,1 / +1,7 | −2,8 / −0,2 |
| Serbest nakit akışı > 0 | −3,2 / +1,5 | −1,8 / +1,1 |
| Serbest nakit getirisi ≥ %4 | −3,4 / +2,0 | −2,3 / −1,1 |
| Net borç/FAVÖK < 3 | −4,4 / +0,9 | −0,5 / −0,6 |
| Faiz karşılama > 4 | −3,6 / +1,0 | −3,9 / −1,3 |
| ROIC + nakit + borç birlikte | −5,7 / +2,1 | −3,2 / −0,6 |
| Puana ROIC ve nakit getirisi eklendi | ölçülmedi | −3,8 / −1,7 |

- **Eklemek için kanıt yok.** Bizim listede hepsi zarar yazdı, S&P'de yarısı küçük artı; S&P'deki artıların hiçbiri anlamlı değil (en yüksek t 1,9).
- Bizim listedeki zarar kısmen yanıltıcı: kötü bilançolu olup batan şirketler listede olmadığı için borçlu ve zayıf şirketler olduğundan iyi görünüyor.

**Rehberin ölçütü ile senin ölçütün yan yana** (karar vermedim):

| | A: bizim / S&P | B: bizim / S&P |
|---|---|---|
| Rehber süzgeci (ROIC, artan nakit, borç/özsermaye < 1, 3 yıl büyüme > %10, > 2 milyar $) | −5,5 / +2,3 | −1,7 / −3,5 |
| Yalnız büyük yarı | −5,0 / +3,5 | −6,3 / −1,3 |
| Senin: küçük yarı | −1,1 / +0,7 | +0,7 / −2,1 |
| Senin: 10 milyar $ altı | −1,9 / −0,9 | +3,6 / −0,6 |
| Senin: para akışı ≥ 1,3 kat | −2,2 / +3,9 | −1,7 / −2,5 |
| Yazılımı da al | +0,4 / – | −0,6 / – |

Hiçbiri anlamlı değil. Küçük şirket üstünlüğü yalnız bizim listede ve yalnız B'de var; bu en çok şişen ölçüdür. Yazılımı dışarıda bırakmanın bedeli bu ölçümde sıfıra yakın.

## 4. Trend şartı

| Tabana göre fark (bizim / S&P) | A (tabanı 0,85 × SMA200) | B (tabanı şartsız) |
|---|---|---|
| Şart yok | −0,6 / +0,7 | taban |
| 0,85 × SMA200 | taban | −0,6 / −1,0 |
| SMA200 üstü | −1,0 / −1,9 | +0,4 / −1,9 |
| 12-1 ay momentum > 0 | −3,0 / +0,2 | −1,2 / −1,3 |
| Momentum üst yarı | −2,0 / +1,9 | −0,2 / −2,4 |
| SMA200 altına inince sat | **−6,2 / −3,2** | −3,5 / −5,7 |

- **0,85 × SMA200 tabanını değiştirmek için neden yok;** kaldırmak da fark ettirmiyor.
- **SMA200 altına inince satmak dört ölçümün dördünde de zararlı** (t −2,6 · −2,2 · −1,2 · −2,6). Düşüşü B'de 6-7 puan azaltıyor, A'da azaltmıyor.

## 5. Devir hızı tamponu

| Tabana göre fark (bizim / S&P) | %0,2 maliyetle | Yıllık devir, bizim |
|---|---|---|
| A, rotasyon eşiği 5 | +0,6 / −0,8 | 4,2 |
| A, eşik 15 / 20 / 30 | −0,7 / −2,9 / −1,3 · S&P −0,2 / +0,5 / −0,6 | 4,0 / 3,9 / 3,3 |
| A, rotasyon yok | −2,8 / +1,4 | 1,8 |
| A, en az 13 / 26 / 52 hafta tut | −2,4 / −3,1 / −2,9 · S&P −0,8 / −0,4 / −0,9 | 4,0 / 3,7 / 3,2 |
| B, tampon 20 / 30 / 60 / 80 / 120 | −0,4 / −0,5 / −0,1 / −1,7 / −3,8 · S&P −1,0 / −1,3 / −0,3 / −0,4 / −0,4 | 4,6 / 2,4 / 1,7 / 1,5 / 1,1 |

Maliyet yükselince yıllık getiri, %:

| Alış + satış maliyeti | A bizim / S&P | B bizim / S&P | Eşit tut bizim / S&P |
|---|---|---|---|
| %0,2 | 18,9 / 9,2 | 22,4 / 14,8 | 18,7 / 12,9 |
| %0,5 | 17,5 / 7,6 | 21,6 / 14,3 | 18,4 / 12,8 |
| %1,0 | 15,0 / 4,9 | 20,3 / 13,4 | 18,0 / 12,5 |

- **Rotasyon eşiğini (10) yükseltmek ya da en az tutma süresi koymak kanıtlı kazanç getirmedi.** Eşiği 30'a çıkarmak devri yalnız 4,2'den 3,3'e indiriyor; rotasyonu tümden kaldırmak 1,8'e indiriyor ama iki grupta ters sonuç veriyor.
- Canlı çekirdek maliyete çok duyarlı: %1 maliyette yılda 4 puan kaybediyor, sade fs2 2 puan.
- **Vergi ölçülmedi:** kişiye göre değişiyor. Sık dönen A için bedeli B'den yüksek olur.

## 6. Elle seçilen listeler

**Geçmişe dönük ölçülemez**, çünkü bugünün bilgisiyle seçildiler: haftalık 60'ın hisseleri seçilmeden önceki yaklaşık bir yılda ortalama %45 yükselmişti, uygulama evreni %15-21. Geriye sınama bunu "başarı" diye gösterirdi.

İleri ölçüm (yazıldıktan sonraki ilk açılıştan 22 Aralık kapanışına, eşit ağırlık):

| Liste | Hisse | Gün | Liste % | Evren % | Fark |
|---|---|---|---|---|---|
| Haftalık öneriler 16 Ara | 60 | 4 | +1,8 | +2,0 | −0,2 |
| Haftalık öneriler 17 Ara | 60 | 3 | +0,3 | +0,8 | −0,5 |
| Haftalık öneriler 19 Ara | 60 | 2 | −3,3 | −1,8 | −1,6 |
| Yüksek potansiyel 16 Ara | 45 | 4 | +5,2 | +2,0 | +3,2 |

Ana listedeki 18 hisse, eklendikleri günün kapanışından beri evrene göre: fs2 çekirdeği (7 hisse) −1,3 · kural yerleri, sağlam ve ucuz yenilikçi (7) +4,8 · elle, tez ve robotik (4) +6,0. **3 ile 10 günlük, 4-7 hisselik rakamlar; hiçbir şey kanıtlamaz.** Listeden çıkarılanlar dahil değil, yani biraz iyimser.

**Ne zaman ölçülür:** bu listeler evrenden yılda yaklaşık %24 oynaklıkla ayrışıyor. Yılda 10 puanlık gerçek bir üstünlüğü bile portföy getirisinden kanıtlamak yaklaşık 40 yıl sürer. Yani "insan mı kural mı kazandırıyor" sorusu bu yolla pratikte yanıtlanamaz. İzleme ancak büyük bir felaketi yakalar.

## 7. Ağırlık tavanı ve tez bozulması

| Tabana göre fark (bizim / S&P) | A | B |
|---|---|---|
| Hisse ve sektör ≤ %15, 3 ayda bir* | +0,3 / +0,4 | +0,9 / +0,4 |
| Hisse ve sektör ≤ %20, 3 ayda bir* | +0,1 / +0,2 | +0,8 / +0,3 |
| Hisse ve sektör ≤ %20, 6 ayda bir* | 0,0 / 0,0 | +0,2 / −0,1 |
| Satış büyümesi durdu → çık | +0,2 / +0,6 | −1,4 / 0,0 |
| Borç bir yılda 1,5 katını aştı → çık | −2,9 / −0,6 | −0,9 / +0,1 |
| Nakit akışı eksiye döndü → çık | −1,3 / +0,4 | −1,7 / −0,2 |
| Üçünden biri → çık | +0,2 / +0,7 | −0,9 / +0,3 |

*Tavanın kıyası "ağırlıkları serbest bırak". Serbest bırakmak her ay eşitlemeye göre bizim listede 1,5-1,7 puan geride, S&P'de farksız.

- **Tavan zararsız, küçük artı, hiçbiri anlamlı değil.** 20 eşit hissede bir hisse nadiren %15'i geçiyor. Rehberdeki %15-20 sınırı güvenlik kuralı olarak konabilir; getiri beklentisiyle değil.
- **Tez bozulması çıkışlarının faydası görünmüyor.** Batan şirketler veride olmadığından bu çıkışların asıl işi (felaketten kaçmak) burada ölçülemiyor; sonuç onların aleyhine yanlı.

## 8. Kendi adaylarım (planda yoktu)

| Aday | Bizim liste | S&P | Okuma |
|---|---|---|---|
| **Sade fs2'ye geç (B'nin A'ya farkı)** | +3,4 (t 0,9) | +5,6 (t 2,7) | İki grupta da artı. Düşüş 11-13 puan daha derin. |
| **A'dan stop ve hedefi kaldır** | +6,7 (t 2,3) | +1,4 (t 1,4) | İki grupta da artı. Düşüş −31 → −40 ve −27 → −40. |
| Stop ve hedefi kaldır, rotasyonu da kaldır | −0,8 (t −0,2) | +6,1 (t 2,6) | Gruplar çelişiyor. |
| Teknik puanı kaldır | +0,2 | +2,0 (t 1,1) | Teknik puanın katkısına kanıt yok. |
| fs2 + momentum | +1,2 | −3,1 | Gruplar çelişiyor. 19 Aralık'taki "+8,6" doğrulanmadı. |
| fs2 + momentum + nakit getirisi | +0,3 | −1,2 | Yok. |
| 30 ya da 40 hisse (A) | −3,1 / −3,1 | +1,1 / +1,8 | Çelişiyor. |

**Rehberdeki çekirdek + uydu** (%60 SPY + %40 liste, her ay eşitlenir):

| | Bizim liste | S&P |
|---|---|---|
| %60 SPY + %40 A | 16,0 / −32,5 | 12,0 / −30,9 |
| %60 SPY + %40 B | 17,4 / −37,0 | 14,2 / −36,2 |
| SPY | 13,6 / −33,7 | 13,6 / −33,7 |

Stop ve hedefi kaldırma adayı çoklu deneme düzeltmesini geçmiyor (bizim listede p 0,47) ve stopsuz tutmak, batan hisseler veride olmadığı için olduğundan iyi görünür. İkisi de "kurala alınsın" değil, "denetimden sonra izlenmeye değer".

## Ölçülemeyenler

| Madde | Neden |
|---|---|
| Forward F/K ve PEG | Geçmiş analist tahmini ücretsiz kaynakta yok |
| Current ratio, 3-5 yıllık EPS büyümesi | Veri setine alınmadı; istenirse eklenir |
| Kademeli alım (3-6 ay) | Bir seçim kuralı değil, nakit giriş biçimi; bu düzende ölçülmedi |
| Hikâye puanı, fon ve içeriden alım | Geçmişi yok |
| Batan şirketlerin tam etkisi | Ücretli veri istenmiyor; S&P yan kontrolü kısmen karşılıyor |
| Uygulamadaki listenin tamamı | 20 yerin 14'ü tez ve grup yerlerine ayrılmış; burada yalnız fs2 çekirdeği 20 hisseyle ölçüldü |

## Güvenilirlik

- **Motor doğrulandı:** tek hisselik kural ayrı yazılmış bağımsız hesapla günü gününe aynı çıktı. Teknik puan uygulamanın kendi fonksiyonundan geliyor (180 örneğin 180'i aynı).
- **2018 boşluğu düzeltildi:** o yıl gelir muhasebesi değişince canlı okuma birçok hissenin 12 aylık gelirini bulamıyordu. Eksik çeyrekler diğer gelir etiketinden tamamlandı; etkisi A'da +0,8 / +0,6, B'de −0,5 / +0,2 puan.
- Karar kapanışta, stop günlük kapanışla. Boştaki nakde faiz yok.
- p ve aralıklar 6 aylık bloklarla yeniden örneklemeden (4.000 tekrar).
- Kod: `engine/sinama_uzun/plan/`. Tüm varyantlar: `sonuc/sonuc_biz.csv`, `sonuc/sonuc_sp.csv`. Dondurulmuş veri: `/mnt/project-files/uzun-vade/plan/veri/`.

## Düzeltme (23 Aralık, kâr zinciri sınamasında bulundu)
`motor.py`, liste 10-20 hisseyken nakit kalmadığında yeni giren hisseye para vermiyordu. Düzeltilince A tabanı bizim listede 18,9 → 18,8 (−31), S&P üyelerinde 9,2 → 9,3 (−27); B tabanı değişmedi. Varyantlar yeniden koşulmadı; bu rapordaki sayılar eski motorundur.
