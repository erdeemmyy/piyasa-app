# Sınama düzeninin bağımsız denetimi

22 Aralık 2026. Yalnız rapor: hiçbir kural, kod ya da yayın değişmedi. ChatGPT denetimi henüz yapılmadı.

## Kısa cevap

**Şüphen yarı yarıya doğru.**

1. **Düzende bizi kayıran bir hesap hatası bulamadım.** Geleceğe bakma yok. Kazancın sıfır olması gereken sahte piyasada kural da sıfır civarında kaldı.
2. **Ama düzen yeni fikirlere haksız.** Gerçekten işe yarayan orta güçte bir fikri 2 aylık listede yaklaşık 10 denemenin 9'unda eliyor. Yani "28 adaydan hiçbiri tutmadı" cümlesi "hiçbiri işe yaramıyor" demek değil; çoğu için "bu düzenle göremeyiz" demek.
3. **"Bizim algoritma daha iyi" sonucu sağlam değil.** Yöntemleri tek başına, eşit şartta koşturunca bizim kural çoğundan ayırt edilemiyor. Yüksek rakamların asıl kaynağı kural değil, bugünün kazananlarından oluşan hisse listemiz: listedeki hisseleri hiçbir kural olmadan eşit tutmak yılda %21,4, 2 aylık kuralımız %20,8 getiriyor.
4. **Ayarda hiç kullanılmamış hisselerde kuralımız üstünlük göstermedi.** En sakin alt grupta 2 aylık yılda %4,0, aynı hisseleri tutmak %3,8.
5. **Diğer yöntemler de sihirli değil.** Sade 20/40 kırılım ETF'lerde yılda %4 ile %6 getirdi, SPY %13,6.

## 1. Üç hisse grubunda canlı kurallar (2010-2026)

Yıllık getiri / en büyük düşüş. Maliyet %0,2, alım ertesi açılış, tarama günü başlangıcı tek (0), günlük işlem tutarı en az 20 milyon $.

| Hisse grubu | 2 aylık | 2 haftalık | Aynı hisseleri eşit tut* |
|---|---|---|---|
| Bizim liste (bugünün seçilmiş hisseleri) | 20,8 / −37,5 (445 işlem) | 6,3 / −28,1 (2.725) | 21,4 / −39,7 |
| O günkü S&P 500 üyeleri | 11,8 / −35,7 (318) | 0,4 / −37,3 (2.219) | 12,8 / −46,2 |
| Ayarda hiç kullanılmamış hisseler, ham | −3,1 / −80,6 (yaklaşık 495) | −5,7 / −64,6 (yaklaşık 2.330) | −0,5 / −65,4 |
| Aynısı, bozuk seriler atılmış ve sakin (ATR < %5) | 4,0 / −52,7 (383) | 1,0 / −39,5 (1.867) | 3,8 / −42,5 |
| SPY al-tut | 13,6 / −33,7 | | |

*Her gün eşitlenir ve maliyetsizdir, yani biraz iyimser.

**Ne kadar güvenilir**

- Bizim liste yukarı doğru şişik: hisseler bugünden geriye bakılarak seçilmiş.
- S&P grubunda çıkarılmış üyelerin %84'ünün fiyatı yok, o da biraz iyimser.
- Kullanılmamış grup aşağı doğru yanlı: S&P'ye girmiş ve bizim listeye alınmış başarılı şirketler tanım gereği yok. 500 hissenin 62'sinde fiyat verisi bozuktu, bu yüzden temizlenmiş satırı da verdim. "Sakin" süzgecini ham sonucu gördükten sonra ekledim.
- Aynı gün, aynı grupta ortalama hisseye göre bizim kurulumların 10 günlük farkı: bizim liste +%0,10 (t 1,2), S&P +%0,02 (t 0,3), kullanılmamış ham −%0,44 (t −2,8), temiz −%0,32 (t −2,1), temiz ve sakin −%0,03 (t −0,2). Hiçbirinde anlamlı artı yok (t yaklaşık 2 ve üstü "şans olması zor" demektir).

## 2. Kontroller

| Kontrol | Sonuç |
|---|---|
| Sahte piyasa: beklenen kazancı 0 olan 200 yapay hisse, 26.464 kurulum | Maliyetsiz işlem başına 2 haftalık +%0,07 (t 0,3), 2 aylık +%0,55 (t 0,7): sıfırdan ayırt edilemiyor. Portföyde 100 rastgele sıranın ortalaması maliyetsiz −%0,1 ve −%2,7. Düzen bedava kazanç üretmiyor. |
| Rastgele gün ve hisse | Aynı gün ortalamasına göre 10 günde −%0,05 (bizim liste), +%0,08 (S&P), +%0,18 (kullanılmamış); t −0,8, 1,9, 1,4. Beklenen gibi sıfır civarı. |
| Momentum (12-1 ay) | En iyi ile en kötü %20 arası aylık fark: bizim liste +0,76 (t 2,2), kullanılmamış +1,20 (t 2,9), S&P +0,04 (t 0,1). Üç grubun ikisinde görünüyor. |
| 52 hafta zirvesine yakınlık | Kullanılmamış hisselerde sıralama gücü var (t 5,2), ama uçlar arası aylık fark +0,81 (t 1,6). Bizim listede ve S&P'de yok (t −1,1 ve −1,0). |
| Bilanço sonrası sürüklenme | Yakalanmadı (−0,35, t −0,5; yalnız bizim listede ölçüldü). |

Yani veri bilinen etkilerin bir kısmını gösterebiliyor, ama bizim liste ve S&P bazılarını gizliyor. Olası neden (ölçmedim): batan kaybedenlerin verisi eksik.

## 3. Düzen iyi bir fikri görebiliyor mu?

Kurulumların rastgele %30'una bilerek gerçek bir üstünlük ekledim ve Sınama 43'ün geçme şartlarını uyguladım (60 tekrar).

| Eklenen gerçek üstünlük (işlem başına, R = riske edilen tutar) | 2 aylıkta geçme | 2 haftalıkta geçme | Aynı gün eşleştirmeli ölçü yakalar mı |
|---|---|---|---|
| 0 (yanlış alarm) | %0 | %0 | %0-2 |
| +0,05R | %0 | %0-2 | 2 aylık %40, 2 haftalık %100 |
| +0,10R | %0-2 | %68-73 | %97-100 |
| +0,20R (2 aylıkta yılda yaklaşık +5,5 puan) | **%7-12** | %100 | ölçülmedi |
| +0,40R (yaklaşık +15 puan) | %62-65 | ölçülmedi | ölçülmedi |

- Hiç üstünlüğü olmayan bir işaret bile hacim sırasını bozduğu için tabandan 4,5 ile 5,4 puan kötü çıkıyor. Aday yarışa geriden başlıyor.
- 2 aylık liste 3 günde bir tek hisse aldığı için şans payı büyük: kurulumların rastgele %3'ünü silmek yıllık getiriyi 20,6 ile 34,6 arasında oynatıyor.
- Bizim hacim sıralaması, rastgele sıraya karşı t 1,38 alıyor. **Adaylardan istediğimiz 1,64'ü kendi kuralımız geçemiyor.**
- Eşleştirmeli ölçünün gücü biraz iyimser, çünkü eklediğim üstünlük rastgele dağılmış; gerçek sinyaller kümelenir.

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

Her yöntem aynı hesapta, aynı risk, süre ve maliyetle, aday çokken rastgele seçimle. 20 tekrarın ortancası, yıllık %, 2010-2026.

| Giriş | 2 ay: bizim liste | S&P | kullanılmamış (ham) | 2 hafta: bizim liste | S&P | kullanılmamış (ham) |
|---|---|---|---|---|---|---|
| **Canlı kural, kendi stop ve hedefiyle** | 12,2 | 8,0 | −3,0 | 6,6 | −0,6 | −5,0 |
| Canlı kural, hacim sırasıyla | 20,8 | 11,8 | −3,1 | 6,3 | 0,3 | −5,7 |
| Momentum 12-1 | 15,1 | 5,9 | −3,7 | 9,5 | −0,2 | −5,8 |
| RSI2 kısa geri çekilme | 11,3 | 4,2 | −0,4 | 8,4 | 3,5 | −1,5 |
| EMA9 geri çekilme (Luk tarzı) | 10,8 | 6,6 | 4,6 | 6,4 | −1,8 | 0,5 |
| 55 gün kırılım | 10,9 | 5,9 | 1,2 | 0,8 | −1,6 | −2,2 |
| 20 gün kırılım, hacimsiz | 6,0 | 3,8 | 1,0 | 0,6 | −1,4 | −2,1 |
| Rastgele giriş | 8,5 | 3,5 | −3,3 | 2,4 | −0,4 | −0,6 |

**Sıralama gruptan gruba değişiyor.** Canlı 2 aylık giriş rastgele girişi bizim listede (hacim sırasıyla t 2,9) ve S&P'de (t 2,6) geçiyor, kullanılmamış hisselerde geçmiyor (t 0,1). Canlı 2 haftalık hiçbirinde anlamlı geçmiyor (t 1,1 / 0,4 / −1,5). Rakip yöntemlerin çoğuyla fark anlamsız. Rakiplerden hiçbiri de üç grupta birden açıkça üstün değil.

## 5. Senin 20/40 kırılım rehberin

"20/40" iki türlü okunabiliyor, ikisini de ölçtüm. Sinyal kapanışta, alım ertesi açılışta, 10 eşit parça, 2010-2026.

| Grup ve kural | Yıllık / düşüş | İşlem | Kazanan | Ort. kazanç / kayıp | Medyan işlem | En iyi %5 çıkınca ortalama | Calmar | Sharpe |
|---|---|---|---|---|---|---|---|---|
| ETF: 40 gün giriş, 20 çıkış | 4,0 / −16,4 | 623 | %45 | 1,90 | −%0,6 | −%0,05 | 0,24 | 0,48 |
| ETF: 20 giriş, 40 çıkış | 5,9 / −24,6 | 376 | %51 | 2,15 | +%0,3 | +%1,2 | 0,24 | 0,59 |
| Bizim liste: 40 / 20 | 9,0 / −52,5 | 764 | %41 | 2,13 | −%3,3 | −%1,7 | 0,17 | 0,47 |
| Bizim liste: 20 / 40 | 18,2 / −58,8 | 446 | %43 | 2,69 | −%3,4 | +%1,1 | 0,31 | 0,73 |
| S&P: 40 / 20 | 6,7 / −31,3 | 762 | %42 | 2,01 | −%2,1 | −%1,1 | 0,22 | 0,45 |
| S&P: 20 / 40 | 9,1 / −41,1 | 454 | %43 | 2,29 | −%2,8 | +%0,1 | 0,21 | 0,55 |
| Kullanılmamış (ham): 40 / 20 | −10,6 / −90,7 | 772 | %35 | 1,52 | −%5,2 | −%5,9 | −0,12 | −0,25 |
| Kullanılmamış (ham): 20 / 40 | −12,3 / −94,1 | 499 | %33 | 1,42 | −%8,1 | −%8,0 | −0,13 | −0,37 |
| *Canlı 2 aylık, bizim liste* | 20,8 / −37,5 | 445 | %33 | 3,94 | −%4,4 | +%0,8 | 0,55 | 0,87 |
| *Canlı 2 haftalık, bizim liste* | 6,3 / −28,1 | 2.725 | %41 | 1,71 | −%0,9 | −%1,3 | 0,22 | 0,44 |
| *Canlı 2 aylık, S&P* | 11,8 / −35,7 | 318 | %40 | 2,96 | −%3,3 | +%1,7 | 0,33 | 0,67 |
| *Canlı 2 haftalık, S&P* | 0,4 / −37,3 | 2.219 | %39 | 1,59 | −%0,8 | −%0,9 | 0,01 | 0,10 |
| *24 ETF'i eşit tut / SPY tut* | 11,2 / −29,1 ve 13,6 / −33,7 | | | | | | SPY 0,40 | SPY 0,83 |

- **Komşu pencereler** (18/38, 22/44 ve tersleri): ETF'te 3,9 ile 6,4, S&P'de 6,4 ile 8,3, bizim listede 7,1 ile 18,3 arası. Tek bir pencereye bağlı değil, ama hepsinde al-tutun altında.
- **İlk 5 günde tekrar kırılım seviyesinin altına inenler:** ETF 40/20'de %54, hisselerde %50-56. Yarısından fazlası sahte kırılım gibi başlıyor.
- **Birkaç büyük kazanca bağımlılık:** bizim listede canlı 2 aylığın net kazancının %95'i 5 hisseden geliyor; 20/40'ta bu pay %63 ile %91.
- **Birleşik portföy** (yarı ETF 20/40, yarı canlı 2 aylık): bizim listede 14,0 / −26,2, S&P'de 9,1 / −23,6. Korelasyon 0,55 ve 0,57. Düşüşü azaltıyor, ama getiri/düşüş oranı bizim listede aynı kalıyor (0,53'e karşı 0,55), S&P'de biraz iyileşiyor (0,39'a karşı 0,33).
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
4. **Canlı kural da aynı sınava girsin.** Aynı şartı geçemiyorsa taban sayılmasın.
5. **Taban uygulamadaki gerçek kural olsun,** üç başlangıç gününün ortalaması ve rastgele sıra aralığıyla.
6. **Üç hisse grubu birden:** bizim liste, o günkü S&P, kullanılmamış hisseler. En az ikisinde artı, hiçbirinde açık eksi olmayan geçsin. Baktıkça kirlendiği için kullanılmamış hisselerden yeni, temiz bir grup kilitli saklansın.
7. **Her raporda "aynı hisseleri eşit tut" kıyası,** medyan işlem, en iyi %5 çıkınca sonuç, komşu değerler.
8. **Fiyatlar dondurulsun** ve kaç deneme yapıldığı deftere yazılsın.
9. **Son söz ileri izlemede:** geçen aday sanal hesapta canlı kuralla yan yana yürüsün.

## 9. Kendi fikirlerim (sınanmış öneri değil, izleme adayı)

- **EMA9 geri çekilme (Luk tarzı):** 2 aylıkta rastgele girişin ortancasını üç grupta da geçen yöntemlerden (10,8 / 6,6 / 4,6'ya karşı 8,5 / 3,5 / −3,3). Kullanılmamış hisselerde t 1,97, S&P'de t 0,9: kanıt sınırda ve 16 yönteme bakıldığı için birinin böyle çıkması şans olabilir.
- **RSI2 kısa geri çekilme, 2 haftalık:** bizim listede ve S&P'de iyi (8,4 ve 3,5; S&P'de rastgeleye karşı t 2,05), kullanılmamış hisselerde rastgeleden iyi değil.
- **2 haftalık listenin kendisi sorgulanmalı.** Gerçekçi ölçüde (S&P, maliyetli) yılda %0,4: değer kattığına dair kanıt yok.

## 10. Motor ABD ile ayrıştığım noktalar (karar vermedim)

| Konu | Motor ABD | Bu denetim |
|---|---|---|
| Dolar hacim alt sınırı | "Listede alt sınır yok" | Tarama hisselerinde 20 milyon $ sınır zaten var; yalnız ana izleme listesi muaf |
| 2 aylık taban | Formasyon kurulumları dahil | Uygulama 2 aylıkta formasyon almıyor; tabandaki seçimlerin %55'i formasyon |
| Taban rakamı | Son raporlarda tek başlangıç günü | Üç günün en yükseği; üçü birlikte verilmeli |
| Geçme şartı t ≥ 1,64 | Adaya uygulanıyor | Canlı sıralama kendisi 1,38 alıyor |

## Bu denetimin sınırları

- Hızlı araştırma hesabı kullandım (ondalıklı sayı yerine hızlı sayı türü); resmi Decimal hesapla farkı yok denecek kadar az (en çok 4×10⁻¹⁴).
- Yöntemler standart tarifle ve ortak stopla ölçüldü, sahiplerinin tam kuralı değil. S&P ve kullanılmamış gruplarda tablo rakamları tek başlangıç günüyle.
- Çok sayıda karşılaştırma var; tek tek t 2 civarı sonuçlar kesin kanıt sayılmamalı.
- Kodlar: `engine/sinama_denetim/`, dal `claude/project-thread-o7uqxh`.
