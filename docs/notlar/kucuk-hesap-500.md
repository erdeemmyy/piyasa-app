# 500 $ küçük hesap · az işlemli yöntemler (Algoritma sınama kolu, 20 Ara 2026)

Kod: `engine/kucuk_hesap/kucuk500.py` + `test_kucuk500.py` (9 test) + `karsilastir_chatgpt.py` (emir emir karşılaştırma), sonuç `engine/kucuk_hesap/sonuc_500.json`.
Dal: `claude/project-thread-lv9ip6`. Yalnız araştırma; hiçbir şey bağlanmadı, ekran yok.

## Kısa sonuç
- ChatGPT'nin rakamları Decimal ile yeniden üretildi: al-tut medyan 575,10 $ / −%33,7; 10 aylık trend 567,15 $ (onunki 567,12, fark float yuvarlaması) / −%23,2.
- **En iyi aday: Key piyasa kuralı (SPY < 200g ortalama VE işsizlik > 12 aylık ortalaması → nakit), ayda bir kontrol.**
  1994-2026 kesintisiz: yıllık %11,79 / en büyük düşüş −%33,7 (SPY al-tut %10,52 / −%55,2), 33 yılda 21 emir.
  ChatGPT ölçüsünde (her yıl 500 $ ile başla) 2010-2025: medyan 567,48 $, en kötü yıl içi düşüş −%33,7, zararlı yıl 2 (al-tut ile aynı).
- **Ama son dönemde zayıf:** 2010-2026 yıllık %11,7 vs SPY %13,5; 2020'lerde %8,6 vs %13,5. Avantajı 2000'lerden (%5,6 vs −%1,0) geliyor.
- Hiçbir aday 2010-2026'da al-tutu geçmedi. Al-tutu uzun dönemde geçen tek aday piyasa kuralı, o da kuralın bulunduğu verinin içinde (seçim yanlılığı).
- 2 aylık odaklı kuralın tek pozisyonlu hâli 500 $ için uygun değil: tüm parayla tarama fazına göre yıllık −%19,5 ile +%13,5 arası, düşüş −%87 ile −%100; risk %2 ile %2-6/yıl.

## Düzeltme 21 Ara (ChatGPT denetimi #17, denetim kolu doğruladı)
Kesintisiz ölçüde yıllık getiri, ilk alımın ücreti düşülmüş ilk günün değerinden hesaplanıyordu (fiyat yatay kalan bir yıl %0 görünürdü, doğrusu ≈ −%0,40).
Artık başlangıç maliyet öncesi 500,00 $; alt dönemlerde dönemden önceki son kapanış özsermayesi (önceden dönemin ilk günü, bir günlük getiri dışarıda kalıyordu).
Oran Decimal, yıllık % 0,01'e ve düşüş 0,1'e ROUND_HALF_EVEN. Regresyon testleri: test_yatay_yil_maliyet_oncesi_500, test_alt_donem_onceki_kapanistan.
Etki küçük: tüm dönem yıllık −0,01..−0,03 puan, 1994-2009 −0,03..−0,11, 2010-2026 +0,04..+0,11 puan (alt dönem başlangıcı), düşüş ve son değerler aynı. ChatGPT ölçüsü (Tablo 1) etkilenmedi.
ChatGPT 82b6772 koduyla emir emir karşılaştırma (karsilastir_chatgpt.py, karsilastirma_chatgpt.csv, 2010-2025, iki yöntem): 90 emrin 90'ı aynı gün ve aynı yön;
%50 dengelemelerde tutar farkı en çok 0,91 $ (ChatGPT ücreti hedef ağırlıkla bölüyor, biz ücreti önce düşüyoruz), ücret farkı ≤ 0,006 $, yıl sonu değer farkı ≤ 0,15 $.

## Varsayımlar
- Fiyat: repo `engine/piyasa_yonu/data/yahoo.csv` SPY/IEF düzeltilmiş kapanış (temettü dahil), veri 11 Ara 2026'ya kadar.
- Ücret: her emirde 1,50 $ + tutarın %0,10'u (ChatGPT ile aynı). Kesirli pay, adet 6 ondalığa aşağı yuvarlanır.
  500 $ ile tam adet SPY alınamaz (SPY ~700 $). Tam adet isteniyorsa ~80 $'lık bir S&P 500 fonu gerekir (sınanmadı).
- Para Decimal; nakit ve ücret 0,01 $'a banker's (ROUND_HALF_EVEN). Nakit asla eksiye düşmez (test var).
- Karar t-1 kapanış verisiyle, emir t kapanışından. Aylık kurallar ayın ilk işlem günü. Değerleme günlük kapanış.
- "bono" = boşta nakde FRED DTB3 faizi (gün/360); ChatGPT ölçüsü faizsiz.

## Tablo 1 · ChatGPT ölçüsü (her yıl 500 $, yıl sonu satış, faizsiz)
| Yöntem | 2010-25 medyan $ | en kötü düşüş | zararlı yıl /16 | emir/yıl | 1994-2025 medyan $ | düşüş | zararlı yıl /32 |
|---|---|---|---|---|---|---|---|
| SPY al-tut | 575,10 | −33,7 | 2 | 2,0 | 567,48 | −47,3 | 7 |
| ChatGPT 10 ay trend (%50) | 567,15 | −23,2 | 4 | 3,6 | 565,36 | −23,8 | 9 |
| 10 ay trend tam çıkış | 538,75 | −25,2 | 5 | 3,4 | 538,75 | −25,2 | 8 |
| Piyasa kuralı aylık | 567,48 | −33,7 | 2 | 2,5 | 565,68 | −33,7 | 6 |
| Piyasa kuralı günlük | 565,05 | −33,7 | 3 | 3,1 | 564,23 | −33,7 | 8 |
| SMA200 aylık | 547,12 | −25,2 | 4 | 3,1 | 549,53 | −25,2 | 7 |
| 60/40 SPY/IEF yıllık (2003+) | 556,79 | −21,6 | 3 | 4,0 | 550,12 (23 yıl) | −24,6 | 4 |

## Tablo 2 · Kesintisiz 1994 → Ara 2026, 500 $ başlangıç, boşta nakit bono faizli
| Yöntem | yıllık % | en büyük düşüş | son $ | emir (33 yıl) | 1994-2009 | 2010-2026 |
|---|---|---|---|---|---|---|
| SPY al-tut | 10,52 | −55,2 | 13.469 | 1 | 7,5 / −55,2 | 13,5 / −33,7 |
| ChatGPT 10 ay trend (%50) | 9,94 | −30,5 | 11.330 | 47 | 9,6 / −30,5 | 10,2 / −22,4 |
| 10 ay trend tam çıkış | 9,16 | −26,6 | 8.981 | 47 | 11,4 / −19,0 | 7,0 / −26,6 |
| Piyasa kuralı aylık | 11,79 | −33,7 | 19.636 | 21 | 11,9 / −24,1 | 11,7 / −33,7 |
| Piyasa kuralı günlük | 11,25 | −33,7 | 16.742 | 75 | 11,3 / −24,6 | 11,2 / −33,7 |
| SMA200 aylık | 9,72 | −26,5 | 10.607 | 43 | 11,5 / −19,0 | 8,1 / −26,5 |
| 60/40 SPY/IEF (2003+) | 7,95 | −30,7 | 3.120 | 47 | 5,3 / −30,7 | 9,1 / −21,4 |
Faizsiz: piyasa kuralı aylık %11,52, ChatGPT trend %9,66, al-tut %10,52.

On yıllar (yıllık %, bono): al-tut 23,3 / −1,0 / 13,4 / 13,5 · piyasa kuralı 23,3 / 5,6 / 13,9 / 8,6 · ChatGPT trend 20,7 / 3,5 / 9,8 / 10,9 · 10 ay tam çıkış 18,4 / 7,5 / 6,3 / 8,2 (1994-99, 2000-09, 2010-19, 2020-26).

## Tablo 3 · Kendi adayım: 2 aylık odaklı kuralın tek pozisyonlu hâli (hisse, 1994-2026, bono)
Seçim Motor ABD `sec_ay` ile aynı (kapali günler hariç, 3 işlem gününde bir hacim katına göre 1. hisse), çıkış `portfoy_mtm.yol` ile aynı
(60 gün, hedef ×1,5, yarı satış yok, ertesi açılış girişi). Boşken sıradaki sinyal alınır, doluyken atlanır.
| Boyut | faz 0 | faz 1 | faz 2 |
|---|---|---|---|
| tüm para | −15,8 / −99,9 | +13,5 / −86,6 | −19,5 / −99,9 |
| risk %2 | +2,0 / −23,2 | +5,8 / −15,4 | +2,5 / −36,6 |
| risk %5 | +3,2 / −45,5 | +11,8 / −35,4 | +4,7 / −61,5 |
90-145 işlem; ücret toplamı 300-3.100 $. Bugünkü hisse evreni kullanıldı (batan şirketler yok), gerçek sonuç bundan kötü olur.
Sonuç: tek hisse, tüm para = piyango; hangi gün taramaya başladığına göre servet ya da sıfır. Önermiyorum.

## Güvenilirlik ve sınırlar
- Piyasa kuralı Algoritma kolunun bu veride 360 aday arasından bulduğu kural; 1994-2026 sonucu kısmen örneklem içi. Asıl kanıt 2000-09 (iki ayı piyasası) ve 2010'lar; 2020'lerde al-tutun 5 puan gerisinde.
- İşsizlik FRED'in bugünkü (revize) serisi, 45 gün gecikmeyle; o gün yayımlanan ilk rakam değil. Küçük iyimserlik.
- Sinyal düzeltilmiş SPY'dan (canlı kural ^GSPC kullanıyor); fark küçük ama aynı değil.
- Her yıl 500 $'la başlama ölçüsü 16 (ya da 32) gözlem; medyan farkları (575 vs 567) istatistiksel olarak ayırt edilemez.
- Opsiyon tarafı sınanmadı: Opsiyon kolunun Küçük Bütçe taraması (kol/opsiyon `engine/opsiyon/kucuk.py`) sınanmamış bir liste; geçmiş opsiyon fiyatıyla yapılmış hiçbir sınama ölçütü geçmedi. 500 $ toplam risk sınırına opsiyon eklemek için önce o kolun ileri kâğıt kaydı gerekir.

## ChatGPT koduna denetim notları (82b6772)
1. Para float ile (proje kuralı Decimal/cent). Rakamlar yine de 3 sente kadar tutuyor.
2. "Trend" sinyali çıkış değil %50'ye iniş; tam çıkışla karşılaştırma ayrı satırda.
3. Her yıl zorla sat/al: gerçek kullanımda olmayan 2 emir ve yıl sınırında sinyal etkisi; kesintisiz ölçü bu yüzden eklendi.
4. Boşta nakit faizsiz: trend kurallarını cezalandırıyor (bono ile +0,3-0,5 puan).

## Önerim
500 $ hesap için: SPY (ya da ucuz bir S&P 500 fonu) al-tut taban; düşüşü azaltmak isteniyorsa piyasa kuralı aylık kontrol (yılda ~0,6 emir) en az ücretli seçenek, ama 2010'dan beri getiriden ~1,8 puan/yıl veriyor. ChatGPT'nin 10 aylık %50 kuralı düşüşü daha çok azaltıyor (−%30,5) ama getiri ve zararlı yıl sayısı daha kötü. Seçim düşüş ile getiri arasında; hangisinin "iyi" olduğu erdem'in kararı.
