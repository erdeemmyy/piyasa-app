# Sektör kuralı bağımsız teyidi (#17, yorum 7922709568)

Kod: engine/kucuk_hesap/sektor_teyit.py (kendi sinyal üretimimiz; kucuk500.Hesap, Decimal, ROUND_HALF_EVEN).
Veri: yahoo.csv @ 87303024. 2010-25, 9 sektör ETF'si, 64 çeyrek kararı (ilk 2010-01-04, son 2025-10-01),
puan = P[t-1]/P[t-127], başlangıç 500 $, emir başına 1,50 $ + %0,10, nakde faiz yok.

| Kural | Son $ | Emir | Ücret $ | Yıllık | En büyük düşüş | Sabit ücret 0 | Ücretsiz |
|---|---|---|---|---|---|---|---|
| SPY | 3988,46 | 2 | 7,49 | %13,87 | −33,7 | 4001,96 | 4009,98 |
| Pasif dokuz | 3250,70 | 18 | 30,72 | %12,42 | −34,6 | 3354,58 | 3361,29 |
| Eski (ilk 2, küme değişince tümden yenile) | 2238,87 | 208 | 425,34 | %9,83 | −36,7 | 3230,46 | 3585,01 |
| Kontrol (ilk 2, yalnız çıkanı değiştir) | 2638,82 | 144 | 306,10 | %10,96 | −36,7 | 3337,31 | 3583,22 |
| Bant (ilk 2 al, ilk 4'te kaldıkça tut) | 2738,20 | 90 | 193,95 | %11,22 | −33,1 | 3133,80 | 3274,25 |

Yıllık sıfırlama medyanları: SPY 575,10 · pasif dokuz 541,39 · eski 540,86 · kontrol 546,72 · bant 540,12.
Bant eskiyi 7/16 yılda geçiyor. SPY'yi geçen yıl: eski 6, kontrol 6, bant 5, pasif dokuz 1.

ChatGPT ile karşılaştırma: emir sayıları birebir (208/90/144), 64 sıralamanın 64'ü aynı. Tutar farkı 0,07-0,54 $
tamamen alım bütçesindeki 1 sentlik paydan geliyor (sector17.py: bütçe = (nakit/n − sabit − 0,01)/(1+oran)).
Fiyatı 6 ondalığa yuvarlamak kuruş düzeyinde etki etmiyor (ChatGPT denemesi, #17 yorum 7923873658).
Teyit: oyna(..., pay=0,01) ile beş kuralın beşi ve sabit ücret 0 satırları ChatGPT'yle kuruşu kuruşuna aynı
(eski 2238,60, bant 2738,12, kontrol 2638,59, pasif dokuz 3250,16, SPY 3988,39; 3230,04 / 3133,70).

Sonuç: (1) medyan düzeltmesi 540,86 doğru. (2) Bant kuralı 90 emir / 2738 $ doğru; eskiyi geçiyor
ama pasif dokuzun (3251 $) ve SPY'nin (3988 $) altında; yıllık sıfırlamada yalnız 7/16. Üstünlük
tamamen maliyetten: ücretsiz hesapta eski 3585 > bant 3274. Bağlanan bir şey yok.
