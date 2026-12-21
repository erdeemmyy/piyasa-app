# Ulcer(14) mi, gerçekleşen oynaklık mı? Sonraki 20 seans düşüş riski (issue #17, 21 Ara 2026)
Kod: `engine/kucuk_hesap/ulcer_sinama.py` (öngörü), `ulcer_ust_katman.py` (canlı kurallarla), sonuç `sonuc_ulcer.json`. Yalnız araştırma.

## Cevap: Hayır. Ulcer, gerçekleşen oynaklıktan daha iyi ayırmıyor; çoğu dönemde biraz daha kötü. En iyisi VIX.
Hedef: t'den sonraki 20 seansta en derin düşüş (FDD20). ^GSPC 1990-2026, n = 9.285 gün. Newey-West t, gecikme 20.

| Dönem | Spearman UI14 | RV20 | RV14 | VIX | Yarış (birlikte) t RV20 / t UI14 |
|---|---|---|---|---|---|
| 1990-2026 | 0,327 | 0,394 | 0,392 | 0,471 | 3,86 / 2,29 |
| 1990-2026, 2020 hariç | 0,328 | 0,394 | 0,391 | 0,475 | 4,92 / 2,05 |
| 1990-2009 | 0,389 | 0,498 | 0,480 | 0,541 | 4,58 / 1,87 |
| 2010-2026 | 0,240 | 0,256 | 0,275 | 0,367 | 1,29 / 1,92 |
| 2010-2026, 2020 hariç | 0,232 | 0,237 | 0,256 | 0,360 | 1,89 / 1,38 |
| 1990-99 | 0,227 | 0,390 | 0,363 | 0,447 | 3,17 / 0,90 |
| 2000-09 | 0,471 | 0,528 | 0,516 | 0,571 | 3,60 / 1,58 |
| 2010-19 | 0,217 | 0,221 | 0,243 | 0,342 | 2,77 / −0,22 |
| 2020-26 | 0,241 | 0,246 | 0,261 | 0,316 | −0,65 / 2,54 |
| 2021-26 | 0,238 | 0,243 | 0,245 | 0,341 | 0,21 / 2,00 |
Tek başına sıra korelasyonlarının hepsi anlamlı (NW t 2,9-15,7). Üst %20'lik dilimde FDD20 ≤ −%5 olasılığı (tüm dönem): UI14 %46,0, RV20 %49,1, VIX %48,0, taban %23,5.
Ulcer'in bir üstünlüğü yalnız 2020 sonrası yarışta (t 2,0-2,5; RV20 anlamsız). 1990-2019'da RV20 baskın. Tek dönemlik, kararlı değil.

## Canlı kurallarla birlikte
A) SPY piyasa kuralı (aylık, canlı) + gösterge geçmiş yüzdeliği > %80 iken yarım ağırlık (1994-2026, 100.000 $, Decimal, %0,10 ücret, bono). Yıllık % / en büyük düşüş:
| | tüm | 2020 hariç | 1994-2009 | 2010-2026 | 2010-26, 2020 hariç | 2020-26 | emir |
|---|---|---|---|---|---|---|---|
| Piyasa kuralı (canlı) | 11,85 / −33,7 | 11,93 / −24,5 | 11,99 / −23,7 | 11,62 / −33,7 | 11,77 / −24,5 | 8,53 / −33,7 | 21 |
| + UI14 yarım | 10,19 / −23,3 | 10,32 / −23,3 | 10,06 / −23,3 | 10,21 / −21,2 | 10,46 / −20,3 | 7,88 / −21,2 | 100 |
| + RV20 yarım | 10,56 / −22,8 | 10,73 / −22,8 | 10,83 / −14,0 | 10,20 / −22,8 | 10,51 / −22,8 | 8,39 / −22,8 | 71 |
| + VIX yarım | 10,05 / −21,6 | 10,24 / −21,6 | 9,96 / −18,7 | 10,03 / −21,6 | 10,40 / −21,6 | 6,62 / −21,6 | 60 |
| SPY al-tut | 10,54 / −55,2 | 10,31 / −55,2 | 7,51 / −55,2 | 13,38 / −33,7 | 13,08 / −24,5 | 13,39 / −33,7 | 1 |
| al-tut + UI14 yarım | 9,55 / −39,5 | 9,38 / −39,5 | 7,58 / −39,5 | 11,33 / −21,2 | 11,11 / −20,3 | 10,92 / −21,2 | 114 |
| al-tut + RV20 yarım | 9,51 / −39,6 | 9,51 / −39,6 | 7,19 / −39,6 | 11,63 / −22,8 | 11,77 / −22,8 | 12,18 / −22,8 | 74 |
Her katman düşüşü ~10 puan azaltıyor, yılda 1,3-1,8 puan getiri alıyor. UI14, RV20'den iyi değil: aynı düşüşte daha az getiri ve daha çok emir. Düşüşteki azalmanın büyük kısmı 2020'den (2020 hariç: canlı −24,5 vs katmanlı −20..−23).

B) 2 aylık liste (Motor ABD islemler_gerkirilim, canlı kural yaklaşık): SPY göstergesi yüksekken risk ×0,5. BASİT portföy (günlük değerleme yok; düşüş küçük görünür, yalnız göreli):
| | 1993-2009 | 2010-2026 | 2010-26, 2020 hariç | tüm |
|---|---|---|---|---|
| canlı | 29,7 / −20,7 | 29,2 / −29,3 | 23,2 / −39,8 | 29,5 / −29,3 |
| RV20 > 1y ort (K4b) | 27,4 / −21,0 | 20,8 / −25,5 | 16,7 / −34,1 | 24,2 / −25,5 |
| RV20 > %80 | 27,2 / −24,6 | 30,1 / −30,6 | 26,0 / −34,5 | 28,8 / −30,6 |
| UI14 > 1y ort | 25,8 / −22,4 | 23,4 / −30,3 | 19,6 / −37,9 | 25,4 / −30,3 |
| UI14 > %80 | 29,0 / −21,6 | 28,3 / −34,0 | 22,9 / −37,6 | 28,8 / −34,0 |
| VIX > 1y ort | 29,6 / −25,7 | 25,7 / −30,8 | 22,3 / −33,3 | 27,9 / −30,8 |
Hiçbiri iki dönemde de canlıdan açıkça iyi değil; Ulcer burada da RV'den üstün değil. ("2020 hariç" = 2020'de açılan işlemler çıkarıldı.)

## Kendi adaylarım (öngörü, Spearman tüm dönem / 2010-2026)
VIX 0,471 / 0,367 (her alt dönemde en iyi) · aşağı yarı oynaklık 20g 0,387 / 0,275 · 252g zirveden uzaklık 0,341 / 0,273 · RV5/RV60 0,114 / 0,176 (zayıf).
VIX geçmiş fiyat değil, piyasanın ileriye dönük beklentisi; düşüş riskini en iyi o ayırıyor. Ama katman olarak getiri maliyeti en yüksek olan da o (A tablosu).

## Sınırlar
- Örtüşen 20 günlük hedef: NW t kullanıldı; etkin bağımsız gözlem ~460, dönem içi ~120-210.
- ^GSPC fiyat endeksi (temettüsüz) öngörüde; SPY düzeltilmiş üst katmanda. Eşikler (%80, 1 yıl ortalaması) tek seçim, tarama yapılmadı.
- B tablosu kaba ölçü; kesin portföy rakamı için Motor ABD portfoy_mtm (günlük değerleme) gerekir.
