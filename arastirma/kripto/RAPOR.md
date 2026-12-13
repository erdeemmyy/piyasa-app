# Kripto teknik analiz algoritması: formasyon, kırılım, hacim

12 Aralık 2026

## Kısa sonuç

- **Algoritma çalışıyor**: 39 coinde 11 formasyon tipini buluyor, kırılımı ve kırılım hacmini ölçüyor, her sinyali stop, hedef ve hacim paneliyle çiziyor, günlük tarayıcı AL / SAT / İZLE listesi veriyor.
- **Geçmiş test (2017-2026, ~60 bin kırılım)**: Günlük ve 4 saatlik grafikte formasyon kırılımları **2017-21'de** aynı coin, yön, stop ve hedefle yapılan rastgele girişlerden belirgin şekilde iyiydi (günlük long: işlem başına +7,9 puan, ay kümeli t=2,0).
- **2022'den bu yana** bu üstünlük istatistiksel olarak kayboldu (günlük long +0,3 puan, t=0,1; short +1,5 puan, t=0,7). 1 saatlik grafikte maliyetten sonra kenar yok, her dönemde rastgelenin altında.
- **Hacim teyidi** (kırılım mumu hacmi, son 20 mumun medyanının ≥1,5 katı) tutarlı bir iyileşme sağlamadı: bazı satırlarda yardım etti, bazılarında zarar verdi. ABD hisselerindeki bulguyla aynı.
- Portföy simülasyonunda (en fazla 10 pozisyon, her biri %10) tüm günlük kırılımlar 8 yılın 6'sında rastgele girişi geçti ama sonuç birkaç büyük ralliye dayanıyor ve 2025'te -%31. Filtreli algoritma (hacim + trend + BTC rejimi) daha az işlem açtığı için portföyde filtresizden **daha kötü** sonuç verdi.

**Pratik öneri:** Günlük grafiği kullan, 1 saatliği kullanma. Sinyalleri tek başına al-sat kararı olarak değil, stoplu ve küçük pozisyonla, BTC rejimine dikkat ederek kullan. Kanıt "2017-21'de işe yaradı, sonrasında zayıf" düzeyinde.

## Varsayımlar

- **Coinler**: Bugünün 25 büyük coini (BTC, ETH, BNB, SOL, XRP, ADA, DOGE, TRX, AVAX, LINK, DOT, LTC, BCH, XLM, ATOM, ETC, XMR, FIL, ALGO, NEAR, UNI, AAVE, ICP, HBAR, VET) + sağkalım yanlılığını azaltmak için çöken/geride kalan 14 eski büyük (LUNA, FTT, EOS, XEM, IOTA, DASH, ZEC, WAVES, NEO, BCHSV, QTUM, OMG, ZIL, ICX, BAT). Toplam 39.
- **Veri**: Binance spot USDT, resmi toplu veri (data.binance.vision), 2017-08'den 2026-12-11'e saatlik mumlar; 4 saatlik ve günlük bundan üretildi. Yahoo'nun gün içi kripto hacmi bozuk (saatlik mumların yarısı sıfır hacim), bu yüzden kullanılmadı.
- **Zaman dilimleri**: 1 gün, 4 saat, 1 saat. İşlem süresi sınırı sırasıyla 30 gün, 7 gün, 3 gün.
- **Maliyet**: Yön başına %0,10 komisyon + %0,05 kayma (gidiş-dönüş %0,30).

## Algoritma

**Formasyonlar** (`teknik.py`, eski `formasyon.py` yeniden kullanıldı + yeni üçgen/kama modülü)

| Yön | Formasyon |
|---|---|
| Boğa | İkili dip, TOBO, fincan-kulp, çanak |
| Ayı | İkili tepe, OBO |
| Kırılım yönünde | Yükselen / alçalan / simetrik üçgen, dikdörtgen, yükselen / düşen kama |

- Dönüm noktaları ATR tabanlı zigzag (2,5 ATR). Yüzde eşikleri günlükte ders kitabı değerleri, 4s ve 1s grafikte medyan ATR oranıyla küçültüldü. Parametreler ayarlanmadı.
- **İleriye bakma düzeltmesi**: Zigzag dönüm noktası ancak fiyat 2,5 ATR geri dönünce kesinleşir. Sinyal mumu = kırılım mumu ile son dönüm noktasının kesinleştiği mumdan sonraki. Bu arada stop/hedef görüldüyse sinyal sayılmaz.
- Üçgen/kama: en az 15 mum, her çizgiye en az 2 dokunuş, aradaki kapanışlar çizgiyi 0,35 ATR'den fazla aşamaz, kırılım tepe noktasından (apex) önce olmalı.

**Sinyal kuralları** (önceden belirlendi, geçmiş teste göre ayarlanmadı)

- **AL**: boğa yönlü kırılım + kırılım hacmi ≥ 1,5x + kapanış EMA200 üstünde + BTC 200 günlük ortalamanın üstünde
- **SAT**: ayı yönlü kırılım + hacim ≥ 1,5x + kapanış EMA200 altında + BTC 200 günlük ortalamanın altında
- **İZLE**: kırılım var ama koşullardan biri eksik
- Giriş: sinyal mumundan sonraki açılış. Stop: formasyon stopu. Hedef: ölçülen hareket (formasyon yüksekliği).

**Çizim** (`cizim.py`): ders kitabı şekli (yumuşak U kase, ayrı kulp eğrisi, OBO/TOBO omuz etiketleri, üçgen için dolgulu iki sınır çizgisi), boyun/kırılım çizgisi, kırılım halkası, hedef oku, stop çizgisi, EMA200. Hacim panelinde 20 mumluk medyan hacim çizgisi ve kırılım mumunun hacim çubuğu vurgulu, "Kırılım hacmi 2,4x" etiketiyle. Örnekler: `ornekler/` (17 grafik).

## Geçmiş test yöntemi

Her sinyal için 20 rastgele giriş: aynı coin, aynı yön, aynı stop ve hedef yüzdeleri, aynı süre; ayrıca sinyalle aynı trend (EMA200 üstü/altı) ve aynı BTC rejimindeki günlerden seçildi. "Fark" = sinyal getirisi − bu rastgele girişlerin ortalaması. Kripto coinleri aynı günlerde birlikte kırıldığı için t istatistiği gün ve ay bazında kümelenerek hesaplandı (|t| > 2 anlamlı sayılır).

## Sonuçlar: işlem başına net getiri (%)

**Günlük grafik**

| Kural | Yön | Dönem | İşlem | Ort. getiri | Rastgele | Fark | t (gün) |
|---|---|---|---|---|---|---|---|
| Tüm kırılımlar | long | 2017-21 | 306 | 9,55 | 1,71 | **7,85** | **3,22** |
| Tüm kırılımlar | long | 2022-26 | 793 | 0,83 | 0,60 | 0,25 | -0,45 |
| Tüm kırılımlar | short | 2017-21 | 181 | 2,61 | -1,73 | 4,35 | 1,76 |
| Tüm kırılımlar | short | 2022-26 | 614 | 0,72 | -0,80 | 1,52 | **2,03** |
| + hacim ≥1,5x | long | 2022-26 | 445 | 0,72 | 0,15 | 0,62 | -0,24 |
| + hacim ≥1,5x | short | 2022-26 | 282 | 1,69 | -1,42 | 3,12 | **2,25** |
| ALGORİTMA (hacim+trend+rejim) | long | 2017-21 | 104 | 6,73 | 2,66 | 4,07 | 1,39 |
| ALGORİTMA | long | 2022-26 | 164 | 1,79 | 0,13 | 1,66 | 0,87 |
| ALGORİTMA | short | 2017-21 | 16 | 9,36 | -2,43 | 11,79 | 1,22 |
| ALGORİTMA | short | 2022-26 | 106 | 1,98 | -2,61 | 4,60 | **2,10** |

Ay bazında kümelenince 2022-26'da tek anlamlıya yakın satır ALGORİTMA short (t=2,15, 106 işlem, 49 farklı gün). Yaklaşık 16 satır sınandığı için bunun şans olma ihtimali yüksek.

**4 saatlik grafik**: 2017-21 long anlamlı (tüm kırılımlar +1,39 puan, t=3,5; algoritma +1,97, t=3,3). 2022-26'da hiçbir satır anlamlı değil (fark +0,1 ile +0,5 puan arası).

**1 saatlik grafik**: 46 bin kırılım. Ortalama getiri maliyetten sonra negatif (-0,1 ile -0,4), gün kümeli t 2022-26'da -2,3 ile -6,3 arası. Kullanılmamalı.

**Formasyon tipleri (günlük)**: Hiçbir tip iki dönemde de anlamlı değil. 2017-21'in en iyileri (alçalan üçgen long +15 puan, simetrik üçgen long +8,9) 2022-26'da negatife döndü. Tip seçmek veri madenciliği olur, yapılmadı. Ayrıntı: `sonuclar/tip_1d.csv`.

## Portföy simülasyonu (günlük, en fazla 10 pozisyon × %10, kaba)

| Strateji | 2018-21 toplam | yıllık | maks. düşüş | 2022-26 toplam | yıllık | maks. düşüş |
|---|---|---|---|---|---|---|
| Tüm kırılımlar (long+short) | %303 | %48 | -%35 | %174 | %23 | -%46 |
| Algoritma (filtreli) long+short | %108 | %24 | -%22 | %43 | %8 | -%42 |
| Algoritma yalnız long | %88 | %28 | -%23 | %7 | %2 | -%44 |
| Rastgele giriş (aynı stop/hedef) | %22 | %6 | -%8 | -%2 | %0 | -%17 |
| BTC al-tut | %245 | %36 | -%81 | -%2 | %0 | -%67 |

Tüm kırılımlar yıllara göre: 2019 +%48, 2020 +%101, 2021 +%15, 2022 +%58, 2023 +%20, 2024 +%68, 2025 **-%31**, 2026 +%33. Uyarılar: kâr/zarar çıkışta yazılıyor (gün içi düşüş az görünür); rastgele satırı 20 çekilişin ortalaması olduğu için düşüşü olduğundan küçük görünür; işlem bazındaki istatistik 2022 sonrası bu farkı desteklemiyor.

## Bugünkü tarama (11 Aralık kapanışı)

BTC 200 günlük ortalamanın altında (ayı rejimi), bu yüzden AL sinyali çıkamaz. Kurallara tam uyan sinyal yok. İZLE listesi: NEAR günlük simetrik üçgen aşağı kırılım (hacim 0,6x, teyitsiz), ETH 4s yükselen kama aşağı kırılım (hacim 1,1x), LINK 4s simetrik üçgen aşağı kırılım (hacim 1,0x). Grafikler: `tarama-2026-12-12/`.

## Kod ve kullanım (`/mnt/project-files/kripto/`)

| Dosya | İş |
|---|---|
| `veri_binance.py` | Tüm geçmişi indir (~25 dk) ya da `guncelle` ile yalnız eksik günleri ekle |
| `teknik.py` | Formasyon tespiti, gerçek zamanlı sinyal mumu, hacim/trend göstergeleri |
| `cizim.py` | Formasyon + hacim paneli çizimi |
| `tara.py` | `python tara.py 1d` → bugünün AL/SAT/İZLE listesi (CSV) + grafikler |
| `test_et.py`, `analiz.py`, `ozet.py`, `portfoy.py` | Geçmiş test, rastgele kıyas, tablolar, portföy |
| `ornek_ciz.py` | Her formasyon tipinden örnek grafik |
| `sonuclar/` | Tüm işlemler (`islemler_*.csv`), ablasyon ve tip tabloları, portföy |

Günlük kullanım: `python veri_binance.py guncelle && python tara.py 1d && python tara.py 4h`

## Sınırlar

- Binance toplu verisi bir gün gecikmeli; tarayıcı dünkü kapanışa kadar görür.
- Spot USDT çiftleri; vadeli işlem fonlaması ve short maliyeti hesaba katılmadı.
- Evren bugünün büyükleri + 14 eski büyük; 2017-18'de listelenip kaybolan küçük coinler yok.
- Fincan-kulp kriptoda çok nadir çıktı (4s grafikte 5 adet), günlükte hiç.
