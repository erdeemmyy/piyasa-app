# ABD Piyasa Radarı — 1. tur sonuç (20 Ara 2026, veri kesimi 2026-12-11)
DÜZELTME (denetim, 20 Ara): SPY 2015-26 satırı ilk sürümde 30 bp bloğundan alınmıştı; 10 bp ile düzeltildi. Sınıflama sayıları 2. turda (tur2.txt) düzeltmeli yeniden hesaplandı; bu dosyadaki 1. tur AUC/olay sayıları teyitsiz son dönemi yanlış negatif sayıyor.
Plan: PLAN.md (278b469, sonuçlardan önce). Kod: radar.py. Tablolar: sonuc/sinif.csv, sonuc/aday.csv, sonuc/strateji.txt.
Yalnız araştırma; hiçbir şey bağlanmadı.

## Neyi ölçtük
- Dönüş: %10 ZigZag (kapanış). 1990-2026: S&P 500'de 29 tepe / 29 dip, Nasdaq-100'de 74 / 75. Etiket yalnız değerlendirmede, eğitimde yalnız o tarihte teyit edilmiş dönüşler.
- Hedef: önümüzdeki 5 / 20 / 60 işlem gününde tepe (ya da dip) olacak mı. SPY için ^GSPC, QQQ için ^NDX (1999 öncesi vekil).
- Ölçüt: ileri yürüyen test AUC'si (0,5 = yazı-tura), fiyat-only modele (G1) göre fark, 1 yıllık blok bootstrap %90 aralığı, test döneminin iki yarısı.

## 1. Sınıflama (144 model + 7 kural)
- Fiyat-only (G1) AUC: tepe 5g 0,68-0,72, 20g 0,62-0,64, 60g 0,56-0,65; dip 5g 0,86-0,92, 20g 0,78-0,87, 60g 0,73-0,77.
  DİKKAT: dip AUC'si yüksek görünür çünkü dip ancak düşüşün içinde olabilir; model çoğunlukla "düşüşteyiz" diyor. Tepe tarafı zayıf.
- Kalibrasyon: tepe modellerinin Brier puanı çoğunlukla "hep ortalama" tahmininden kötü → puan olasılık diye sunulamaz. Dip G1 modelleri ortalamadan biraz iyi.
- Grup katkısı (önceden kayıtlı ölçüt: fark>0, %90 alt uç>0, iki yarıda artı): 144 karşılaştırmanın 3'ü geçti (şans düzeyi ~7):
  QQQ tepe 60g genişlik (logit, +0,078), SPY tepe 60g put/call (ağaç, +0,073, ama G1 tabanı 0,455), SPY dip 60g oynaklık (ağaç, +0,023).
  Aynı grup diğer ufuk/model/serilerde tutmuyor → sağlam katkı YOK. "Hepsi" kümesi çoğu yerde fiyat-only'den kötü (aşırı uyum).
- Alarm olayları (20g, G1 logit, %90 eşik, 20 gün sessizlik = yeni olay):
  SPY tepe: 60 alarm, 7 doğru (%12), 29 tepenin 7'si yakalandı, medyan 8 gün önce. SPY dip: 43 alarm, %21 doğru, 9/29, 16 gün önce.
  QQQ tepe: 24 alarm, %25, 7/70. QQQ dip: 44 alarm, %43, 20/70, 5,5 gün önce.
- Sabit kurallar: RSI<30 → 60g içinde dip: SPY 43 alarmın 24'ü (%56), QQQ 43'te 34 (%79); VIX/VIX3M>1 → 60g dip %28 / %43;
  kredi farkı açılıyor (BAA10Y 60g +0,5) → 60g tepe 16 alarmda 7 / 11. Tepe kuralları (RSI>70, uyumsuzluk, SMA200 altı) ≈ şans.

## 2. Kendi adaylarımız (G1'e ek, logit)
A1 savunma/döngüsel sektör, A2 bakır/altın, A3 VIX vadesi düzelmesi, A4 oynaklık sıkışması, A5 dolar. 60 karşılaştırmanın 4'ü ölçütü geçti
(SPY tepe 5g A3 +0,015; SPY dip 5g/20g A4 +0,002/+0,006; QQQ tepe 5g A2 +0,025) — hepsi çok küçük, diğer ufuklarda tutmuyor. Öneri yok.

## 3. Strateji (önceden sabit ağırlıklar %100/70/40/20/60, ertesi seans, bono faizi, yıllık bileşik % / azami düşüş % / Sharpe)
| | al-tut | büyüme-trend | bant+RSI | radar |
|---|---|---|---|---|
| SPY, plan (hepsi), 2015-26, 10 bp | 12,71 / −33,7 / 0,65 | 11,02 / −33,7 / 0,58 | 10,80 / −30,4 / 0,63 | 9,13 / −24,2 / 0,57 |
| SPY, plan dışı (G1), 1990-26, 10 bp | 10,22 / −55,2 / 0,50 | 11,02 / −33,7 / 0,62 | 9,99 / −30,4 / 0,59 | 8,62 / −40,3 / 0,50 |
| QQQ, plan (hepsi), 2015-26, 10 bp | 17,39 / −35,1 / 0,74 | 16,27 / −35,1 / 0,71 | 15,70 / −26,8 / 0,75 | 14,50 / −24,9 / 0,77 |
| QQQ, plan dışı (G1), 1994-26, 10 bp | 14,08 / −83,0 / 0,53 | 16,01 / −60,8 / 0,66 | 14,42 / −55,3 / 0,62 | 14,93 / −46,4 / 0,69 |
- Radar yılda 7-10 kez portföyün tamamı kadar işlem yapıyor (mevcut kural 0,5-1,6); 30 bp'de QQQ'daki küçük Sharpe üstünlüğü de kayboluyor (0,65 vs 0,71; 0,61 vs 0,65).
- SPY'de getiride mevcut kuraldan kötü (2015-26: 9,13 vs 11,02, Sharpe 0,57 vs 0,58, düşüş −24 vs −34). QQQ'da düşüşü azaltıyor ama getiri düşük. Önceden kayıtlı "açıkça iyi" ölçütünü hiçbiri geçmiyor.
- Dönemler (strateji.txt): radar 2020'de iyi (QQQ G1 %51,8 vs al-tut %48,2), 2008 ve 2000'de mevcut kuraldan kötü (SPY 2008 −21 vs −6,5).

## Sınanamayanlar / sınırlar
- Yönetici alımları (geçmiş seri yok), NYSE yükselen-düşen ve yeni zirve/dip (erişilemiyor), yüksek getirili OAS (yalnız BAA10Y vekili),
  ilk yayın işsizlik (ALFRED yok; revize veri), put/call yalnız 2003-10…2019-10.
- Hisse evreni genişliği bugünün 274 hissesinden (hayatta kalma yanlılığı); sektör ETF genişliği yanlısız ama 1999+.
- 1999 öncesi QQQ = Nasdaq-100 endeksi; fiyat endeksi (temettüsüz) sinyal için, işlemde SPY/QQQ toplam getirisi.
- Hisse sepeti aşaması (büyüme/lider, bilanço, beta, küçük şirket) bu turda yapılmadı: geçmiş üyelik verisi olmadan yanlı olur.

## Sonuç
Genişlik, oynaklık, kredi, faiz, makro ve put/call fiyatın ötesinde dönüşleri daha erken yakalamıyor; maliyet sonrası strateji mevcut kuralı geçmiyor.
Değerli tek bulgu: dip tarafında RSI<30 sonrası 60 gün içinde dip görülme oranı yüksek (SPY %56, QQQ %79) — ama bu, #10'daki RSI adayında getiriye dönüşmedi.

# 2. tur (denetim düzeltmeleri, radar2.py, sonuc/tur2.txt, sinif2.csv, aday2.csv)
Düzeltmeler: test yalnız t+h ≤ son teyitli dönüş günü; Brier referansı eğitimde bilinen sıklık; G1'e göre AUC farkı için eşleştirilmiş 1 yıllık blok
bootstrap p (tek yönlü, 1000 tekrar) + Holm; dip için derinlik dilimlerinde PR-AUC ve yanlış alarm bütçesi (eğitimde yılda ≤ 2 yanlış olay).
Not (ChatGPT sayımı): geçerli sınama 168 model + 42 kural-yön = 210; G1'e karşı karşılaştırma 144.
- Grup katkısı: 144 karşılaştırmada ham p<0,05 7 tane, Holm sonrası 0 (en küçük düzeltilmiş p 0,29). Ek grupların sağlam katkısı yok.
- Adaylar: 60'ta ham p<0,05 5, Holm sonrası 2: A4 oynaklık sıkışması SPY dip 5g/20g. Etki AUC +0,002 / +0,006 — istatistikte kalıyor, pratikte önemsiz.
- EK DÜZELTME (tur2b.py, tur2b.txt): ilk hesapta p=k/n idi (1.000 tekrarda 0 olabiliyordu). p=(k+1)/(n+1) ve adaylar 20.000 tekrar:
  A4 SPY dip 5g/20g'de 20.000 tekrarın hiçbirinde fark ≤ 0 çıkmadı → p = 0,00005, Holm 0,003 (geçiyor). 1.000 tekrarla alt sınır 0,001 → Holm 0,06 idi;
  yani 0,06 tekrar sayısının sınırıydı, A4'ün değil. Sınıflama (1.000 tekrar, düzeltilmiş p): Holm sonrası 0, en küçük 0,43.
  A4 çoğu gün 0 olduğu için skoru çok az değiştiriyor: fark küçük ama her örneklemde aynı yönde. Etki büyüklüğü (AUC +0,002/+0,006) pratikte önemsiz; QQQ'da ve diğer ufuklarda yok.
- Kalibrasyon: geçmiş sıklığa göre Brier becerisi tepe modellerinin 84'ünün yalnız 7'sinde artı; dip G1 modellerinde artı (+0,07…+0,22).
- Dip, aynı düşüş derinliğinde (G1, 20g): SPY %10-20 düşüşte PR-AUC 0,37 (taban 0,16), %20+ 0,60 (taban 0,28); QQQ 0,40 (0,25) / 0,56 (0,39).
  Yani fiyat modeli derinliğin ötesinde dip zamanlamasını bir ölçüde ayırıyor; ek gruplar bunu tutarlı biçimde artırmıyor.
- Yanlış alarm bütçesi (eğitimde ≤ 2/yıl; testte gerçekleşen 0,3-2,3/yıl), G1 logit:
  SPY dip 60g 29 dipten 16'sı (%55), ilk alarm medyan 27,5 gün önce; 20g 5/29. QQQ dip 60g 39/70 (%56), 25 gün önce; 20g 23/70.
  SPY tepe 20g 8/29 (%28), 6 gün önce; 60g 9/29. QQQ tepe 60g 25/70 (%36).
- Strateji etkilenmedi (etiket yalnız değerlendirmede). SPY 2015-26 satırı düzeltildi: radar 9,13 / −24,2 / 0,57 vs mevcut 11,02 / −33,7 / 0,58.
Sonuç değişmedi: hiçbir şey bağlanmaz; dip tarafında fiyat modeli "düşüşün içinde dip yakın mı" sorusunda bilgi taşıyor, tepe tarafında taşımıyor.
