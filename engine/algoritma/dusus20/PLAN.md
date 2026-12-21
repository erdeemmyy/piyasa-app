# Issue #21 · SPY 20 seansta %5 düşüş olasılığı — ÖN KAYIT (sınamadan önce, 21 Ara 2026)

**Olay:** t kapanışından sonraki 20 seansın (t+1…t+20) herhangi bir kapanışı ≤ 0,95 × kapanış(t). Seri: ^GSPC fiyat endeksi 1990-2026
(SPY 1993 sonrası ile ayrıca, temettüsüz kapanış). VIX: ^VIX kapanışı (CBOE, 1990'dan).

**Bağımsız yaklaşım (ChatGPT'nin vade yapısı / kredi / genişlik kolundan ayrı): AŞAĞI YÖNLÜ GERÇEKLEŞEN OYNAKLIK + OYNAKLIK PRİMİ + TREND.**
Gerekçe: VIX ileriye dönük beklenen oynaklık + risk primi; düşüş olasılığını belirleyen ise oynaklığın yönü ve kalıcılığı (kaldıraç etkisi,
oynaklık kümelenmesi). Aşağı yarı-sapma (yalnız eksi günlerin karesi) son kayıpların şiddetini, VIX/RV oranı primin bol/kıt olduğunu,
200 günlük ortalamaya uzaklık rejimi ölçer.

**Modeller (hepsi lojistik, aynı tarihler, aynı eğitim kuralı):**
- M_VIX: log VIX
- M_RV: log RV20 (20 günlük gerçekleşen oynaklık, yıllık)
- M_ANA (hipotez): log VIX, log RVaşağı20 (aşağı yarı-sapma), log(VIX/RV20), kapanış/SMA200 − 1
- Ayrı rapor (aday fikirler, ana karara girmez): Parkinson/Garman-Klass aralık oynaklığı, 20 gündeki en büyük tek gün düşüşü,
  52 hafta zirvesinden uzaklık, RVaşağı60, son 5 gün getirisi.

**İleri yürüyen sınama:** ısınma 1990-1999 (eğitim), sınama 2000-01-03 … sonucu bilinen son gün. Her yılın başında yeniden kestirim;
eğitime yalnız sonucu kestirim gününden ÖNCE kesinleşmiş gözlemler girer (t+20 < kestirim günü). Özellikler yalnız t kapanışına kadarki veriyle.

**Ana ölçüt:** Brier hatası; Brier beceri puanı M_VIX'e göre (BSS = 1 − Brier_M / Brier_VIX).
**Belirsizlik:** ΔBrier için hareketli blok bootstrap (blok 60 seans, 5.000 tekrar; örtüşen 20 günlük pencereler nedeniyle), %95 aralık.
**Alt dönemler:** 2000-2007, 2008-2016, 2017-2026; ayrıca 2020 hariç. Olay sayısı ve olay sıklığı her dönem için. Kalibrasyon: 10 dilim gözlenen/tahmin.

**BAŞARISIZLIK ÖLÇÜTÜ (önceden):** M_ANA "VIX'ten daha iyi" sayılmaz eğer (a) 2000-2026 ΔBrier %95 aralığı 0'ı içeriyorsa YA DA
(b) üç alt dönemin en az birinde M_ANA, M_VIX'ten kötüyse YA DA (c) 2020 hariç tutulunca BSS ≤ 0 ise. Parametreler sınamadan sonra değiştirilmez;
değişen her şey "sonradan" diye ayrı raporlanır.

**Daha önce incelenmiş dönem:** Piyasa Radarı (#11, VIX/vade yapısı/kredi; 1990-2026, dip/tepe etiketi — bu olaydan farklı) ve
Ulcer sınaması (Algoritma sınama, 129ce48; sıra korelasyonları Ulcer 0,327 / RV20 0,394 / VIX 0,471). Aynı veri dönemine bakıldı;
bu sınama tamamen yeni bir hedef değişkenle önceden kayıtlı yapılıyor.
**Yatırım simülasyonu:** yapılırsa tahmin sonucundan ayrı, verilen varsayımlarla (yılda 500 $, borçsuz, kesirli SPY, emir 1,50 $ + %0,10, nakit %0, ertesi seans).
