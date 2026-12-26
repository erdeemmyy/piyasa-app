# Sınama düzeninin bağımsız denetimi

22 Aralık 2026, ikinci düzeltme 26 Aralık 2026. Yalnız rapor: hiçbir kural, uygulama kodu ya da yayın değişmedi.

## Bu sürümde ne düzeldi

ChatGPT iki yüksek önemde hata buldu, ikisi de doğruydu:

1. **20/40 ölçümünde kilit hatası.** Portföyün hiç almadığı bir hisse, aynı hissenin sonraki sinyalini engelliyordu. Düzeltildi, örnek testi eklendi (`test_kilit.py`).
2. **Kullanılmamış hisselerde ileriye bakan temizlik.** İleride sıçrayacak hisseler geçmişten de siliniyordu. Artık hiçbiri geçmişten silinmiyor.

İkinci turda iki hata daha bulundu, ikisi de doğruydu:

3. **İlk sıçrama tarihi üç hissede yanlıştı** (SPCB, DFSC, OMSW). Düzeltildi; getiri rakamları değişmedi, yalnız bir düşüş rakamı −57,8 yerine −57,9 oldu.
4. **Güç ölçümündeki gruplar gelecekteki fiyatları da kullanıyordu.** Gruplar artık çeyrek başlamadan, yalnız geçmiş fiyatla kuruluyor. 2 aylıktaki %0 aynı kaldı; 2 haftalıkta +0,10R'yi geçirme oranı %32'den **%0**'a indi. İki hata için de test eklendi (`test_ileri.py`).

Uyarıları üzerine kümelenmiş sinyali ve üç tarama gününü de ölçtüm. **Ana sonuç değişmedi, ama bazı rakamlar değişti:**

| Rakam | Önceki | Düzeltilmiş |
|---|---|---|
| 2 aylık kural, bizim liste | 20,8 (yalnız en şanslı gün) | üç gün ortalaması **12,9** (19,7 / 8,8 / 10,3) |
| 2 aylık kural, S&P | 11,8 | **10,1** (10,8 / 11,7 / 7,7) |
| 2 aylık kural, kullanılmamış sakin hisseler | 4,0 | **−0,1** (4,9 / −0,5 / −4,7) |
| 20/40 (20 giriş, 40 çıkış), bizim liste | 18,2 | **12,7** |
| 20/40 (20 giriş, 40 çıkış), S&P | 9,1 | **11,5** |
| Düzenin 2 aylıkta +0,20R üstünlüğü geçirme oranı | %7-12 | gerçekçi kümelenmiş sinyalde **%0** |

## Kısa cevap

**Şüphende büyük ölçüde haklıydın.**

1. **Canlı kuralı kayıran bir hesap hatası bulamadım.** Geleceğe bakma yok. Kazancın sıfır olması gereken sahte piyasada kural da sıfır civarında kaldı.
2. **Düzen yeni fikirlere haksız.** Orta güçte gerçek bir üstünlüğü 2 aylık listede 60 denemenin hiçbirinde geçirmedi. "28 adaydan hiçbiri tutmadı", "hiçbiri işe yaramıyor" demek değil.
3. **Yüksek rakamların kaynağı büyük ölçüde hisse listemiz.** Listedeki hisseleri kuralsız, eşit tutmak yılda %21,4, 2 aylık kuralımız üç gün ortalamasıyla %12,9.
4. **2 aylık giriş tamamen boş değil.** Bizim listede ve S&P'de rastgele girişi geçiyor (t 2,8 ve 2,6). Ama iki grupta da al-tutun altında ve kullanılmamış hisselerde üstünlük yok.
5. **2 haftalık kuralın hiçbir grupta rastgeleden iyi olduğuna dair kanıt yok.**
6. **Diğer yöntemler de sihirli değil.** Sade 20/40 kırılım ETF'lerde yılda %4 ile %6 getirdi, SPY %13,6.

## 1. Üç hisse grubunda canlı kurallar (2010-2026)

Yıllık %. Maliyet %0,2, alım ertesi açılış. Kural 3 günde bir tarandığı için üç başlangıç günü ayrı ayrı. Günlük işlem tutarı şartı her grupta aynı: en az 20 milyon $, istisnasız.

| Hisse grubu | 2 aylık: üç gün → ortalama | En kötü düşüş | 2 haftalık: üç gün → ortalama | En kötü düşüş | Aynı hisseleri eşit tut* |
|---|---|---|---|---|---|
| Bizim liste | 19,7 / 8,8 / 10,3 → **12,9** | −50,5 | 6,5 / 3,3 / 2,9 → **4,2** | −43,1 | 21,4 / −39,7 |
| O günkü S&P 500 üyeleri | 10,8 / 11,7 / 7,7 → **10,1** | −42,0 | 0,4 / 2,7 / 0,9 → **1,3** | −38,4 | 12,8 / −46,2 |
| Kullanılmamış hisseler, eleme yok | −3,2 / −9,2 / −6,7 → **−6,4** | −83,5 | −5,7 / −7,2 / −5,7 → **−6,2** | −75,8 | −0,7 / −66,4 |
| Aynısı, o gün bilinenle elenmiş | 0,2 / −3,2 / −4,0 → **−2,3** | −81,9 | −5,2 / −6,2 / −4,9 → **−5,4** | −70,0 | 2,0 / −57,9 |
| Aynısı, yalnız sakin olanlar (ATR < %5) | 4,9 / −0,5 / −4,7 → **−0,1** | −67,3 | 1,2 / −4,1 / −1,8 → **−1,6** | −55,3 | 3,8 / −42,0 |
| SPY al-tut | | | | | 13,6 / −33,7 |

İşlem sayısı (gün başına): 2 aylık 309 ile 538, 2 haftalık 1.881 ile 2.777. *Her gün eşitlenir ve maliyetsizdir, yani biraz iyimser.

**Ne kadar güvenilir**

- Bizim liste yukarı doğru şişik: hisseler bugünden geriye bakılarak seçilmiş.
- S&P grubunda çıkarılmış üyelerin %84'ünün fiyatı yok, o da biraz iyimser.
- Kullanılmamış grup iki yönde de yanlı. Aşağı: S&P'ye girmiş ve bizim listeye alınmış başarılı şirketler yok. Yukarı: liste bugünkü SEC kaydından geldiği için borsadan çıkmışlar yok. **Tam tarihli bir evren ücretsiz veriyle kurulamıyor.**
- "Sakin" süzgecini ilk ham sonucu gördükten sonra ekledim.
- Aynı gün, aynı grupta ortalama hisseye göre kurulumların 10 günlük farkı: bizim liste +%0,10 (t 1,2), S&P +%0,02 (t 0,3), kullanılmamış −%0,32 (t −2,4), o gün bilinenle −%0,23 (t −1,7), sakin +%0,06 (t 0,6). Hiçbirinde anlamlı artı yok.

**Kullanılmamış hisselerin seçim kaydı** (`sonuc/u3_secim_kaydi.csv`): SEC listesinden rastgele sıralı 2.400 → Yahoo'da 300 günden uzun geçmişi olan 2.103 → sıradaki ilk 1.160 hisseden bir ara 20 milyon $ işlem görmüş 590 → ölçüme giren gün üreten 529. Eski sürümdeki "en az 700 gün geçmiş" şartı da ileriye bakıyordu, kaldırıldı; 40 hisse eklendi.

**Eskiden silinen 62 hisse ham veriden kontrol edildi.** 48'inde en az bir gerçek, hacimli sıçrama vardı; yani "bozuk seri" etiketim çoğunda yanlıştı. 14'ünde sorun yalnız veriydi (kaydedilmemiş hisse birleştirmesi ya da temettü düzeltmesiyle sıfırın altına inen fiyat). Hacmi artmadan sıçrayan günler bölünme gibi düzeltildi, gerçek sıçramalara dokunulmadı. "O gün bilinenle" satırında hisse yalnız sıçramadan sonraki günlerde eleniyor. Ayrım hacme bakan bir kural, tek tek haberle doğrulanmadı.

## 2. Kontroller

| Kontrol | Sonuç |
|---|---|
| Sahte piyasa: beklenen kazancı 0 olan 200 yapay hisse, 26.464 kurulum | Maliyetsiz işlem başına 2 haftalık +%0,07 (t 0,3), 2 aylık +%0,55 (t 0,7): sıfırdan ayırt edilemiyor. Portföyde 100 rastgele sıranın ortalaması maliyetsiz −%0,1 ve −%2,7. Düzen bedava kazanç üretmiyor. |
| Rastgele gün ve hisse | Aynı gün ortalamasına göre 10 günde −%0,05 (bizim liste), +%0,08 (S&P), −%0,01 (kullanılmamış); t −0,8, 1,9, −0,1. Beklenen gibi sıfır civarı. |
| Momentum (12-1 ay) | En iyi ile en kötü %20 arası aylık fark: bizim liste +0,76 (t 2,2), kullanılmamış +1,01 (t 2,0), S&P +0,04 (t 0,1). Üç grubun ikisinde görünüyor. |
| 52 hafta zirvesine yakınlık | Kullanılmamış hisselerde sıralama gücü var (t 4,0), uçlar arası aylık fark +1,08 (t 1,9). Bizim listede ve S&P'de yok (t −1,1 ve −1,0). |
| Bilanço sonrası sürüklenme | Yakalanmadı (−0,35, t −0,5; yalnız bizim listede ölçüldü). |

Yani veri bilinen etkilerin bir kısmını gösterebiliyor, ama bizim liste ve S&P bazılarını gizliyor. Olası neden (ölçmedim): batan kaybedenlerin verisi eksik.

## 3. Düzen iyi bir fikri görebiliyor mu?

Kurulumların %30'una bilerek gerçek bir üstünlük ekledim ve Sınama 43'ün geçme şartlarını uyguladım (her satır 60 tekrar). "Dağınık" işarette kurulumlar tek tek rastgele seçildi. "Kümelenmiş" işarette birlikte hareket eden hisseler seçildi; gerçek sinyaller buna daha çok benzer.

| Eklenen gerçek üstünlük (R = riske edilen tutar) | 2 aylıkta geçme: dağınık / kümelenmiş | 2 haftalıkta geçme: dağınık / kümelenmiş | Aynı gün eşleştirmeli ölçü, kümelenmiş: 2 aylık / 2 haftalık |
|---|---|---|---|
| 0 (yanlış alarm) | %0 / %0 | %0 / %0 | %0 / %0 |
| +0,05R | %0 / %0 | %0-2 / %0 | %5 / %43 |
| +0,10R | %0-2 / %0 | %68-73 / **%0** | %33 / %100 |
| +0,20R | %7-12 / **%0** | %100 / %98 | %100 / %100 |
| +0,40R | %62-65 / **%3** | %97-100 / %100 | %100 / %100 |

- Gruplar her çeyrek başında, yalnız önceki 104 haftanın fiyatıyla kuruldu ve çeyrek boyunca sabit tutuldu. En az 52 hafta geçmişi olmayan yeni hisseler gruba giremediği için bu ölçüm adaya karşı biraz sert olabilir; gerçek güç iki sütunun arasında bir yerde.
- ChatGPT'nin uyarısı doğruydu: ilk ölçümüm düzeni olduğundan güçlü gösteriyordu. Eşleştirmeli ölçü de biraz zayıflıyor, ama hâlâ açıkça daha iyi görüyor.
- Hiç üstünlüğü olmayan bir işaret bile hacim sırasını bozduğu için tabandan 4,5 ile 5,4 puan kötü çıkıyor (kümelenmiş işarette 2 aylıkta 12,7, 2 haftalıkta 8,4 puan). Aday yarışa geriden başlıyor.
- 2 aylık liste 3 günde bir tek hisse aldığı için şans payı büyük: kurulumların rastgele %3'ünü silmek yıllık getiriyi 20,6 ile 34,6 arasında oynatıyor.
- Bizim hacim sıralaması, rastgele sıraya karşı t 1,38 alıyor. **Adaylardan istediğimiz 1,64'ü kendi kuralımız geçemiyor.**

## 4. Ev sahibi avantajı

- Canlı kural en az 260 long bileşimi, 25 sıralama ölçüsü ve yüzlerce başka deneme sonunda, 1990-2026'nın tamamına bakılarak seçildi. Adaylar bir iki halleriyle denendi.
- Bizim listede 2 aylığın rakamı tarama başlangıç gününe göre 27,9 / 26,5 / 20,8. **Son aday sınamaları yalnız en şanslı günü taban aldı.**
- **Sınanan kural uygulamadakiyle aynı değil.** Uygulamada 2 aylık listeye formasyon kurulumları girmiyor, tarama hisselerinde 20 milyon $ alt sınır var. Sınama tabanında ikisi de böyle değil. Uygulamadaki gerçek kural:

| Bizim liste, 2010-2026 yıllık % | Başlangıç 0 | 1 | 2 |
|---|---|---|---|
| 2 aylık, raporlardaki taban | 27,9 | 26,5 | 20,8 |
| 2 aylık, uygulamadaki kural | **21,6** | **19,2** | **10,6** |
| 2 haftalık, raporlardaki taban | 14,7 | 11,1 | 6,0 |
| 2 haftalık, uygulamadaki kural | **9,0** | **5,5** | **6,6** |

  Aynı kural yeni indirilen fiyatlarla raporlardaki %23,4 yerine %27,9 verdi: yalnız veriyi yeniden indirmek 4,5 puan oynatabiliyor.

### Giriş yöntemleri yer değiştirince

Her yöntem aynı hesapta, aynı risk, süre, maliyet ve likidite şartıyla, aday çokken rastgele seçimle. Her gün için 20 tekrarın ortancası alındı, tabloda üç başlangıç gününün ortalaması var. Yıllık %, 2010-2026. Parantezde rastgele girişe karşı t.

| Giriş | 2 ay: bizim liste | S&P | kullanılmamış | 2 hafta: bizim liste | S&P | kullanılmamış |
|---|---|---|---|---|---|---|
| **Canlı kural, kendi stop ve hedefiyle** | 12,5 (2,8) | 8,3 (2,6) | −4,6 (−0,7) | 5,9 (0,9) | 0,3 (−0,7) | −4,5 (−1,5) |
| Canlı kural, hacim sırasıyla | 13,2 (2,0) | 10,4 (2,7) | −6,4 (−1,1) | 4,2 (0,1) | 1,3 (0,0) | −6,2 (−2,0) |
| Momentum 12-1 | 13,2 (2,3) | 3,8 (0,4) | −3,0 (0,5) | 8,9 (2,3) | −0,7 (−0,4) | −6,1 (−0,8) |
| EMA9 geri çekilme (Luk tarzı) | 12,0 (2,0) | 4,9 (0,3) | 4,2 (1,8) | 6,0 (1,0) | −2,9 (−1,5) | −1,7 (−0,2) |
| RSI2 kısa geri çekilme | 11,0 (1,9) | 5,2 (0,6) | −0,5 (0,7) | 7,5 (1,9) | 1,6 (0,3) | −3,6 (−0,9) |
| Altın kesişim 50/200 | 10,5 (0,9) | 7,8 (1,2) | 0,5 (0,5) | 6,9 (0,7) | 4,4 (1,1) | −0,4 (−0,1) |
| 55 gün kırılım | 9,0 (0,7) | 4,5 (0,1) | 1,2 (0,8) | 0,3 (−1,7) | −1,0 (−1,2) | −4,2 (−1,6) |
| 20 gün kırılım, hacimsiz | 7,0 (0,1) | 4,5 (−0,1) | −0,8 (0,6) | 1,3 (−1,4) | −1,0 (−1,5) | −3,3 (−1,0) |
| Rastgele giriş | 7,4 | 4,3 | −3,1 | 3,8 | 1,6 | −0,6 |

**Okuması.** 2 aylık giriş, iki grupta rastgeleyi geçen tek yöntem; bu bizim lehimize gerçek bir işaret. Ama kural bu iki grubun hisseleri ve dönemiyle ayarlandı, yani bağımsız kanıt değil. Ayarda kullanılmamış hisselerde rastgelenin altında (fark anlamsız). Bizim listede momentum, EMA9 ve RSI2 ile arası anlamsız (t 0,9, 0,0 ve −0,7). 2 haftalıkta hiçbir grupta anlamlı artı yok.

## 5. Senin 20/40 kırılım rehberin

"20/40" iki türlü okunabiliyor, ikisini de ölçtüm. Sinyal kapanışta, alım ertesi açılışta, 10 eşit parça, 2010-2026.

| Grup ve kural | Yıllık / düşüş | İşlem | Kazanan | Ort. kazanç / kayıp | Medyan işlem | En iyi %5 çıkınca ortalama | Calmar | Sharpe |
|---|---|---|---|---|---|---|---|---|
| ETF: 40 gün giriş, 20 çıkış | 4,0 / −19,7 | 680 | %45 | 1,91 | −%0,6 | −%0,2 | 0,20 | 0,46 |
| ETF: 20 giriş, 40 çıkış | 5,5 / −20,0 | 403 | %49 | 2,02 | −%0,2 | +%0,7 | 0,27 | 0,55 |
| Bizim liste: 40 / 20 | 9,5 / −42,7 | 797 | %43 | 2,02 | −%2,7 | −%1,3 | 0,22 | 0,49 |
| Bizim liste: 20 / 40 | 12,7 / −44,8 | 443 | %45 | 2,19 | −%2,9 | −%0,1 | 0,26 | 0,58 |
| S&P: 40 / 20 | 9,4 / −39,9 | 780 | %43 | 2,10 | −%2,1 | −%1,0 | 0,23 | 0,54 |
| S&P: 20 / 40 | 11,5 / −37,9 | 445 | %43 | 2,61 | −%2,6 | +%0,2 | 0,31 | 0,62 |
| Kullanılmamış: 40 / 20 | −11,7 / −91,2 | 841 | %32 | 1,60 | −%5,6 | −%5,8 | −0,13 | −0,32 |
| Kullanılmamış: 20 / 40 | −5,8 / −78,8 | 511 | %34 | 1,81 | −%8,2 | −%6,4 | −0,08 | −0,09 |
| *Canlı 2 aylık, bizim liste†* | 20,8 / −37,5 | 445 | %33 | 3,94 | −%4,4 | +%0,8 | 0,55 | 0,87 |
| *Canlı 2 haftalık, bizim liste†* | 6,3 / −28,1 | 2.725 | %41 | 1,71 | −%0,9 | −%1,3 | 0,22 | 0,44 |
| *Canlı 2 aylık, S&P†* | 11,8 / −35,7 | 318 | %40 | 2,96 | −%3,3 | +%1,7 | 0,33 | 0,67 |
| *Canlı 2 haftalık, S&P†* | 0,4 / −37,3 | 2.219 | %39 | 1,59 | −%0,8 | −%0,9 | 0,01 | 0,10 |
| *24 ETF'i eşit tut / SPY tut* | 11,2 / −29,1 ve 13,6 / −33,7 | | | | | | 0,39 / 0,40 | 0,85 / 0,83 |

†Bu satırlar tek başlangıç günüyle, bizim listede en şanslısı. Kıyas için 1. bölümdeki üç gün ortalamasını kullanın: 2 aylık 12,9 ve 10,1, 2 haftalık 4,2 ve 1,3.

- **Şans payı** (aynı gün fazla sinyal varsa hangisinin alındığı, 20 tekrarın %5-95 aralığı): 20/40 bizim listede 8,4 ile 17,6, S&P'de 9,9 ile 13,3, ETF'te 5,0 ile 5,9.
- **Üç gün ortalamasıyla bakınca sade 20/40, hisselerde bizim 2 aylık kuralla başa baş:** bizim listede 12,7'ye 12,9, S&P'de 11,5'e 10,1.
- **Komşu pencereler** (18/38, 22/44, 18/36 ve tersleri): ETF'te 3,7 ile 7,5, S&P'de 7,3 ile 10,2, bizim listede 10,0 ile 14,9 arası. Tek bir pencereye bağlı değil, ama hepsi aynı hisseleri eşit tutmanın altında.
- **İlk 5 günde tekrar kırılım seviyesinin altına inenler:** ETF %53, hisselerde %54-57. Yarısından fazlası sahte kırılım gibi başlıyor.
- **Birkaç büyük kazanca bağımlılık:** bizim listede canlı 2 aylığın net kazancının %95'i 5 hisseden geliyor; 20/40'ta bu pay %73 ile %78.
- **Birleşik portföy** (yarı ETF 20/40, yarı canlı 2 aylık, ilk başlangıç günü): bizim listede 13,8 / −23,5, S&P'de 8,9 / −24,2. Korelasyon 0,53 ve 0,57. Düşüş azalıyor; getiri/düşüş oranı az iyileşiyor (0,55'ten 0,59'a, 0,33'ten 0,37'ye).
- **Bizim kırılımın 20 günlük penceresi** 15-40 arası denendi: 2 aylık bizim listede 5,9 ile 8,4 arası; 20 gün özel seçilmiş bir sayı değil.

## 6. Rehberin madde madde: bizde var mı?

| Madde | Durum | Kanıt |
|---|---|---|
| Ertesi açılışta alım | Kısmen | Portföy ölçümünde var (`portfoy_mtm.py`); hacim sırası ve odaklı kural seçilirken kapanış alımı kullanılmıştı |
| Stop altı açılışta gerçek açılış fiyatı | Var | `portfoy_mtm.py`, `yol`: açılış stopun altındaysa açılıştan satar |
| Geleceğe bakmama | Var | Gelecek fiyatları bozdum; 12 hissenin 12'sinde kurulumlar aynı kaldı |
| Batan şirketler | Kısmen | O günkü S&P üyeleri var, çıkanların %84'ü fiyatsız |
| Temettü ve bölünme | Kısmen | Düzeltilmiş seri kullanılıyor; sinyal de düzeltilmiş fiyattan |
| Likidite sınırı | Kısmen | Uygulama taramasında var (`run_an.py:13`), sınama havuzunda yok |
| ETF ve hisse ayrı ölçüm | Yoktu | Yalnız kaldıraçlı ETF sınanmıştı (`etf_sinama.py`); burada yaptım |
| Eşit ağırlık, medyan işlem, en iyi %5 | Neredeyse yok | Yalnız Luk raporunda bir kısmı; burada yaptım |
| Sahte kırılım oranı | Kısmen | Eski ölçüm yalnız ilk 3 günde stop olanlar (%4,7) |
| Sektör tavanı | Kısmen | Canlı listede sektör başına 3 (`abd_liste.py`), sınama portföyünde yok |
| Azami pozisyon sayısı | Yok | Yalnız nakit ve %50 tavan sınırlıyor |
| Birleşik ETF + hisse portföyü | Yoktu | Burada yaptım |
| 10-15 yıl veri, yürüyen ileri sınama | Var | Algoritma sınama raporu, `topn_sinama.py` |
| Komşu pencere | Kısmen | Stop, hedef, süre denenmişti; kırılım penceresi hiç denenmemişti |
| Monte Carlo | Var | Algoritma sınama raporu |
| Bilanço şoku | Kısmen | Bilanço filtresi sınanmış, şok senaryosu yok |
| Kâğıt üstünde ileri izleme | Kısmen | Sanal hesap var; kısmi dolum ve alış-satış farkı ölçülmüyor |
| Calmar, Sharpe, Sortino, toparlanma | Yoktu | Burada eklendi |
| Al-tut kıyası | Kısmen | SPY var; "aynı hisseleri eşit tut" kıyası yalnız Sınama 42'de |

Genel Müdür'ün ilk okumasına düzeltme: sektör tavanı tümden eksik değil, canlı listede var, sınamada yok.

## 7. Uygulayıcıların yöntemleri neden bizde zayıf çıkıyor

- **Kaybolanlar:** gün içi giriş ve dar stop, piyasaya göre pozisyon büyütme küçültme, tema ve hisse seçimi, kaldıraç, "bugün işlem yok" kararı. Biz bunları tek günlük kurala indiriyoruz.
- **Çıkış bize ait:** aday girişler, kırılıma göre ayarlanmış bizim süre ve hedefimizle ölçüldü.
- **Bir gün gecikme:** Luk tarzında kapanış yerine ertesi açılışta almak yılda 3 ile 5 puan götürdü (önceki rapor).
- **Karşı taraf:** önerenlerin rakamlarını doğrulayamıyoruz; başaranlar görünür, başaramayanlar görünmez.
- **Adil sınama için gerekenler:** kaynağın kendi kuralı ve çıkışı baştan yazılmalı, gün içi veri gerekiyorsa "günlük veriyle sınanamaz" denmeli, sonuç "kötü" yerine "ölçülemedi" diye ayrılmalı.

## 8. Önerdiğim daha adil düzen

1. **Önce sinyal, sonra portföy.** Aday, aynı gün aynı gruptaki hisselerle eşleştirilerek ölçülsün. Portföy yalnız son adım olsun.
2. **Üç cevap olsun:** işe yarıyor, yaramıyor, bu veriyle anlaşılamıyor. Her sınamanın önünde neyi görebileceği yazılsın.
3. **Aday tek başına yarışsın,** kendi çıkışıyla; canlı kurala ek olarak değil.
4. **Canlı kural da aynı sınava girsin.** Aynı şartı geçemiyorsa üstün sayılmasın.
5. **Taban uygulamadaki gerçek kural olsun** (`d8_fark.py`), üç başlangıç günü ayrı ayrı ve ortalamasıyla, rastgele sıra aralığıyla.
6. **Üç hisse grubu birden:** bizim liste, o günkü S&P, kullanılmamış hisseler. En az ikisinde artı, hiçbirinde açık eksi olmayan bir sonraki adıma geçsin. Gruplar aynı dönemi paylaştığı için bu tek başına bağımsız doğrulama sayılmaz; asıl doğrulama ileri izleme. Baktıkça kirlendiği için kullanılmamış hisselerden yeni, temiz bir grup kilitli saklansın.
7. **Her raporda "aynı hisseleri eşit tut" kıyası,** medyan işlem, en iyi %5 çıkınca sonuç, komşu değerler.
8. **Fiyatlar dondurulsun** ve kaç deneme yapıldığı deftere yazılsın.
9. **Son söz ileri izlemede:** geçen aday sanal hesapta canlı kuralla yan yana yürüsün.

## 9. Kendi fikirlerim (sınanmış öneri değil, izleme adayı)

- **EMA9 geri çekilme (Luk tarzı), 2 aylık:** üç günlük ölçümde zayıfladı. Rastgele girişe karşı bizim listede t 2,0, kullanılmamışlarda 1,8, ama S&P'de yalnız 0,3. 16 yönteme bakıldığı için şans olabilir.
- **RSI2 kısa geri çekilme, 2 haftalık:** bizim listede t 1,9, S&P'de 0,3, kullanılmamışlarda eksi. İlk sürümdeki S&P üstünlüğü (t 2,05) tek başlangıç gününün şansıymış; aday olmaktan çıkardım.
- **2 haftalık listenin kendisi sorgulanmalı.** Gerçekçi ölçüde (S&P, maliyetli) yılda %1,3, rastgele girişten farksız.

## 10. Motor ABD ile ayrıştığım noktalar (karar vermedim)

| Konu | Motor ABD | Bu denetim |
|---|---|---|
| Dolar hacim alt sınırı | "Listede alt sınır yok" | Tarama hisselerinde 20 milyon $ sınır zaten var; yalnız ana izleme listesi muaf |
| 2 aylık taban | Formasyon kurulumları dahil | Uygulama 2 aylıkta formasyon almıyor; tabandaki seçimlerin %55'i formasyon |
| Taban rakamı | Son raporlarda tek başlangıç günü | İlk gün, üçünün en yükseği; üçü birlikte verilmeli |
| Geçme şartı t ≥ 1,64 | Adaya uygulanıyor | Canlı sıralama kendisi 1,38 alıyor |

## Bu denetimin sınırları

- Hızlı araştırma hesabı kullandım (ondalıklı sayı yerine hızlı sayı türü); resmi Decimal hesapla farkı yok denecek kadar az (en çok 4×10⁻¹⁴).
- Yöntemler standart tarifle ve ortak stopla ölçüldü, sahiplerinin tam kuralı değil. 20/40 tablosundaki canlı kural satırları tek başlangıç günüyle.
- Çok sayıda karşılaştırma var; tek tek t 2 civarı sonuçlar kesin kanıt sayılmamalı.
- ChatGPT bulguları: GitHub issue #28. İkinci düzeltmeyi henüz incelemedi.
- Kodlar: `engine/sinama_denetim/`, dal `claude/project-thread-o7uqxh`.
