# Binom ağacı hedef ihtimali kriptoda işe yarıyor mu?

23 Aralık 2026 · yalnız sınama; uygulama, kural ve yayın değişmedi. Ölçütler sonuçlardan önce yazıldı (`OLCUT.md`, 213b8c4).

## Sonuç: hayır, eklenmesin

1. **İhtimal tutmuyor.** Yönsüz ağaç iki ana olayda da, iki dönemde de yazılı ölçütü (en çok 5 puan sapma) geçemedi.
2. **"%60" denilenler %60 çıkmıyor.** Gönderideki gibi yön son veriden alınınca %55-65 denilen kurulumların 2 haftada 1. hedefe ulaşması %46 (340 kurulum), 2 ayda 2. hedefe ulaşması %40 (189 kurulum).
3. **Elemede kanıtlanmış fayda yok.** 6 denemenin hiçbiri ölçütü geçmedi.
4. **Sıralamada bugünkü hacim sırasından kötü.**

## 1. İhtimal tutuyor mu?

Tahmin → gerçekleşen, %. 79 coin, 2017-2026; 2 haftada 1.937, 2 ayda 1.578 kayıt.

| Olay (stoptan önce) | Model | 2018-21 | 2022-26 |
|---|---|---|---|
| 2 hafta, 1. hedef | Yönsüz | 27 → 43 | 24 → 37 |
| 2 hafta, 1. hedef | Yönlü (son 30 gün) | 50 → 43 | 46 → 37 |
| 2 ay, 2. hedef | Yönsüz | 22 → 39 | 20 → 31 |
| 2 ay, 2. hedef | Yönlü (son 30 gün) | 60 → 39 | 59 → 31 |

- Yönsüz ağaç düşük, yönlü ağaç fazla iyimser. Yönsüz ağaçta %55-65 denilen kurulum neredeyse yok (10 ve 1 kayıt), oradan sonuç çıkmaz.
- Ayırt etme (0,50 = yazı tura): 2 hafta 1. hedefte 0,60 (%95 aralık 0,56-0,64), 2 ay 2. hedefte 0,52 (0,44-0,58). İlkinde en düşük grup %28, en yüksek grup %53 isabet etti; bu zayıf ama gerçek ayrım aşağıdaki gibi paraya dönmedi.
- İki model de herkese "geçmiş isabet oranı"nı yazmaktan daha iyi değil (Brier).

## 2. Eleme (BTC > 50 gün ort., işlem başı net %, %0,3 maliyet sonrası)

| Pencere | Kural (ortanca üstünü tut) | Tutulan | Elenen | Fark 2018-21 | Fark 2022-26 | Farkın %99 aralığı |
|---|---|---|---|---|---|---|
| 2 hafta | Yönsüz ihtimal | 8,2 | 6,2 | +4,5 | **-2,7** | -5,2 … +9,0 |
| 2 hafta | Yönlü ihtimal | 7,5 | 6,8 | +3,6 | **-4,9** | -7,3 … +9,2 |
| 2 hafta | Yönlü beklenen getiri | 8,5 | 5,8 | +2,3 | +0,7 | -5,2 … +10,5 |
| 2 ay | Yönsüz ihtimal | 9,5 | 8,5 | +3,2 | **-4,4** | -8,1 … +8,4 |
| 2 ay | Yönlü ihtimal | 10,3 | 7,2 | +2,3 | +1,6 | -6,7 … +12,5 |
| 2 ay | Yönlü beklenen getiri | 10,8 | 6,9 | +4,7 | +0,7 | -7,6 … +14,9 |

İki dönemde artı kalan üç satırda da aralık sıfırı içeriyor ve R (riske göre) ölçüsünde fark eksi: yalnız daha oynak coinleri seçiyor.

## 3. Sıralama (aynı gün 2+ kurulum; her gün 1. sıradaki, işlem başı net %)

| Pencere | Gün | İhtimale göre 1. | Bugünkü hacim sırası 1. | Farkın %99 aralığı |
|---|---|---|---|---|
| 2 hafta | 328 | 4,5 | 7,8 | -8,1 … +1,2 |
| 2 ay | 274 | 6,5 | 12,1 | -11,5 … -0,2 |

## Kendi eklediğim adaylar (keşif)

- Hızlı uyarlanan oynaklık (EWMA) ve coinin gerçek getirilerinden yol çekme: sapma sürüyor (ana olaylarda 10-18 puan).
- Geçmiş isabetle düzeltilmiş ihtimal: 2022-26'da ortalama sapma ~5 puana indi, ama 2018-21'de 11-15 puan ve kurulumları ayırt etme gücü yok (0,43-0,56). Aday değil.

## Neden

- Yönsüz ağaç tanımı gereği her kuruluma maliyet öncesi sıfır kazanç yazar. Kazanç ancak karşı tarafın fiyatı yanlışsa çıkar; bahis piyasasında bu mümkün, coin alımında ihtimali satan bir karşı fiyat yok.
- Yönlü ağaç son 30 günün hızını ileri taşır; kırılım kurulumları zaten hızlı yükselişten sonra geldiği için iyimser kalır.
- Rastgele günlerde (aynı coin, aynı mesafeler) yönsüz ağacın ortalaması 2022-26'da tuttu (23,5 → 22,7; 18,1 → 19,9), 2018-21'de 2 aylıkta tutmadı (20,1 → 33,8). Yani hesap doğru, ama piyasanın yönünü bilmiyor.

## Güvenilirlik

- İşlem başı ortalamalar yüksek görünür, beklenti olarak kullanılmamalı: kazanç birkaç boğa ayında (2020-21, 2024) toplanıyor, tipik (ortanca) işlem 0 civarında, 2025 ve 2026'da ortalama eksi. Yahoo'da olmayan ölü coinler eksik, bu da sonucu iyi gösterir.
- Karşılaştırmalar aynı veride yapıldığı için eleme/sıralama kararı bu yanlılıktan daha az etkilenir.
- Günlük mum: aynı günde hem stop hem hedef görülürse stop sayıldı. Canlı takip kuralı (`takip.degerlendir`) birebir kullanıldı.
- Gönderideki kazanç (127 günde 241.778 $) doğrulanmadı. Polymarket kapsam dışı.

Çalıştırma: `python ../veri.py && python binom_uret.py && python binom_olc.py` (~7 dk). Tablolar: `../sonuclar/binom_*.csv`. Yatırım tavsiyesi değildir.
