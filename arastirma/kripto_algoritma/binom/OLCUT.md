# Binom ağacı hedef ihtimali: ölçütler (sonuçlara bakılmadan yazıldı, 23 Aralık 2026)

Soru (erdem): BTC için anlatılan binom ağacı bizde işe yarar mı? Bahis/emir botu yok; yalnız kripto önerilerinde sınama.
Önceden bilinen: kurulumlar rastgele girişten iyi değil (RAPOR.md). Bu sınamanın sonuçları bilinmiyor.

## Veri ve kurulumlar
- Yahoo günlük, `veri.py`'deki 79 coin (batan/gerileyenler dahil), 2017'den bugüne. 20 günlük ort. hacim ≥ 1 M$.
- Kurulum: motorun `trade_engine.setup`'ı, her gün yalnız o güne kadarki veriyle; canlı elemeler (LONG, Geri çekilme yok, 2. hedef ≥ %10, R/R ≥ 2).
- Sonuç: canlı `takip.degerlendir` (tek kural). İki pencere: 2 hafta (10 iş günü), 2 ay (40 iş günü). Aynı coinde kayıt açıkken yenisi yok. Maliyet gidiş-dönüş %0,3.
- Tetik bekleyende ihtimal tetik günü kapanışında hesaplanır. Süresi dolmamış kayıtlar dışarıda.

## Olasılık (giriş günü kapanışına kadar bilinen veriyle)
Binom ağacı, stop ve hedef emici sınır, süre sonunda ikisi de görülmemişse "hiçbiri". Oynaklık son 30 günün günlük log getirisinden.
- M0: yönsüz (beklenen fiyat değişimi 0). ANA MODEL.
- M1: yönlü, gönderideki gibi "son veriden": son 30 günün ortalama getirisi.
Aynı günde hem stop hem hedef: stop (canlı kural).

## Soru 1: ihtimal tutuyor mu?
Ana olaylar: (a) 2 hafta içinde 1. hedef stoptan önce, (b) 2 ay içinde 2. hedef stoptan önce. Diğer iki birleşim bilgi.
- TUTUYOR: M0'da iki ana olayda ve iki dönemde (2018-21, 2022-26) ortalama tahmin ile gerçekleşen farkı ≤ 5 puan VE beş eşit gruptaki ortalama mutlak sapma ≤ 5 puan.
- AYIRT EDİYOR: Brier puanı, o gün bilinen geçmiş isabet oranını herkese yazmaktan iyi ve ay kümeli %95 aralığı sıfırın üstünde.
- Ayrıca %55-65 denilenlerin gerçekleşme oranı yazılır.

## Soru 2: eleme ve sıralamada fayda
Yalnız BTC > 50 gün ort. iken gelen kurulumlar (canlı ana liste). Eşik: o güne kadarki kurulumların ortancası (en az 100 kurulum), ileri bilgi yok.
- S1: M0 2. hedef ihtimali eşik üstü · S2: M1 2. hedef ihtimali eşik üstü · S3: M1 beklenen getirisi eşik üstü.
- FAYDALI: tutulan eksi elenen işlem başı net getiri farkı iki dönemde de artı VE tüm dönemde ay kümeli %99 aralığı sıfırın üstünde (3 kural × 2 pencere = 6 deneme olduğu için %99) VE tutulanların ortalaması artı. R cinsinden de aynı yönde olmalı.
- Sıralama: aynı gün 2+ kurulum varsa M0 ihtimaline göre 1. ile bugünkü hacim sırasının 1.'si karşılaştırılır; aynı ölçüt.

## Kendi ek adaylarım (keşif; geçse bile yalnız aday)
- E1: oynaklık EWMA (0,94). E2: ağaç yerine coinin son 250 günlük gerçek getirilerinden yol çekme (kalın kuyruk).
- E3: M0 ihtimalini geçmiş isabetle düzeltme (her yıl başında, yalnız kapanmış kayıtlarla lojistik).
- Rastgele giriş kıyası: aynı coin, aynı stop/hedef yüzdesi; sapma modelden mi kurulumdan mı.
