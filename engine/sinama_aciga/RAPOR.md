# Açığa satış sınaması: sonuç

25 Aralık 2026. Ölçütler veri indirilmeden yazıldı (`ON_KAYIT.md`). Uygulamada hiçbir şey değişmedi.

## Kısa sonuç
- **Hisse seçtirmiyor.** Ne uzun vadede ne kırılımlarda güvenilir bir getiri farkı var. Kural eklenmesi önerilmiyor.
- **Büyük düşüş uyarısı olarak işe yarıyor.** Açığa satışı yüksek hisseler, aynı oynaklıktaki hisselerden daha sık %40'tan çok düşüyor.
- **Uzun vade puanındaki "−2" için karar: anlaşılamıyor.** Getiri verisi cezayı ne doğruluyor ne çürütüyor.

## Veri
FINRA, 216 rapor (29 Aralık 2017 – 15 Aralık 2026), 1.014 hisse, 191.487 satır. Rapor, takas gününden 9 işlem günü sonra biliniyor sayıldı. Oran = açık pozisyon / SEC'teki toplam hisse sayısı (uygulama halka açık paya bölüyor; bizim oran daha düşük çıkar). BİZ grubunda satırların %81'inde, S&P'de %94'ünde oran hesaplanabildi.

## 1. Uzun vade: %20 sınırı
Fark = seçilenlerin ortalaması − aynı gün gerisinin ortalaması, 120 işlem günü sonra.

| Grup | Ölçü | Fark | t | 2018-21 | 2022-26 | >%40 düşen (seçilen / gerisi) |
|---|---|---|---|---|---|---|
| Bizim liste | oran > %20 | +12,2 puan | 1,7 | +23,8 | +4,0 | %29,7 / %9,4 (t 7,5) |
| Bizim liste | en yüksek %10 | +10,7 | 2,3 | +11,2 | +10,4 | %26,1 / %8,7 (t 9,0) |
| O günkü S&P 500 | en yüksek %10 | −0,1 | −0,1 | +0,6 | −0,7 | %8,2 / %3,7 (t 5,0) |

S&P'de oranı %20'yi geçen hisse gün başına 5'ten az olduğu için ölçülemedi.

**Oynaklık denetimi (sonuç görüldükten sonra eklendi):** aynı gün, aynı oynaklık onda birindeki hisselerle karşılaştırınca bizim listedeki getiri artısı kayboluyor: > %20 için −1,8 puan (t −0,4). Yani artı, açığa satıştan değil oynak hisselerin çok kazandığı dönemden geliyordu. Düşüş farkı ise kalıyor: bizim listede +7,3 puan (t 4,8), S&P'de en yüksek %10 için +2,3 puan (t 3,2).

## 2. Kırılımlar
Canlı kuralın 57.944 adayı (üç tarama fazı birleşik), 46.137'sinde oran var. Yüksek üçte bir − düşük üçte bir, ay ay.

| Adaylar | 10 gün | 60 gün |
|---|---|---|
| Hepsi | +0,2 puan (t 0,5) | +0,5 (t 0,3) |
| Yalnız kırılım (12.441) | +0,5 (t 1,2) | +2,2 (t 1,5) |
| Hacimde ilk 3 (4.719) | +1,6 (t 2,1) | +1,6 (t 0,9) |

Ölçütü geçmedi. İlk 3'teki t 2,1, bu tablodaki 27 ölçümden biri ve riske göre (R) bakınca t 1,2'ye iniyor.

## 3. Kendi adaylarım (eşik |t| ≥ 2,5 ve iki grupta aynı yön)
| Aday | Bizim liste, 120 gün | S&P, 120 gün | Karar |
|---|---|---|---|
| Kapatma süresi en uzun %10 | +2,9 (t 1,0) | −1,9 (t −2,6) | geçmedi, yönler ters |
| Açık pozisyonu en çok artan %10 | +4,2 (t 2,7) | −0,2 (t −0,7) | geçmedi |
| Açık pozisyonu en çok azalan %10 | 0,0 (t 0,1) | −0,3 (t −1,1) | geçmedi |
| Sıkışma: yüksek oran + 50 günlük zirve | +11,0 (t 1,9) | +1,9 (t 1,4) | geçmedi; yalnız 51 ve 65 ölçüm günü |
| Açık artıyor + 200 gün altında: > %40 düşme | %15,0 / %10,9 (t 4,2) | %6,0 / %3,9 (t 3,3) | uyarı olarak geçti, etkisi küçük; oynaklık denetimi yapılmadı |

Kırılımlarda kapatma süresi ve açık pozisyon değişimi de ölçütü geçmedi (`sonuc/kirilim.csv`).

## Güvenilirlik
- Bizim liste bugünden geriye seçilmiş, kazananlarla dolu: getiri sayıları şişkin, düşüş sayıları olduğundan küçük.
- Batan şirketlerin çoğu veride yok; açığa satışın gerçek zararı burada görünenden büyük olabilir.
- 9 yıl, tek veri kaynağı. 120 günlük pencereler örtüşüyor; t değerleri buna göre düzeltildi ama yine de iyimser olabilir.
- FINRA düzeltilmiş kayıtları (satırların %2'si) son hâliyle veriyor; o gün bilinen sayı biraz farklı olabilir.

## Haber etiketi düzeltmesi
`haber_etiketi.patch` (engine/market_news.py; dosyaya dokunulmadı). Kelime parçası yerine tam kelime eşleşir. 3.280 metinde 90 etiket değişiyor. Yalnız örneklerle denendi; etiketlerin genel doğruluğu ölçülmedi.

## Yeniden çalıştırma
`indir.py` → `sina.py` → `kirilim.py` (kullanım dosya başlarında).
