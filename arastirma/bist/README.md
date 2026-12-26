# Phantom Finance – BIST algoritmaları (piyasa yönü, swing/momentum, dip/tepe, formasyon)

ABD ve kripto için kurulan dört algoritma ailesi BIST verisiyle yeniden kuruldu ve **parametreleri BIST verisine bakılarak
ayarlanmadan** test edildi. Bütün getiriler **USD bazında** (TL enflasyonu yüzünden TL getirisi yanıltıcı; XU100 2006-2026 TL'de
~25 kat, USD'de yıllık −%1,6). Yatırım tavsiyesi değildir.

## Çalıştırma
```
pip install pandas numpy yfinance scikit-learn matplotlib
python -c "from bist import veri; veri.indir_hepsi()"   # Yahoo: 170+ hisse, XU100/XU030/XBANK, USDTRY, VIX, SPY, EEM (~2 dk)
python piyasa_yonu.py        # rejim kuralları + FIRSAT/kur şoku olayları       -> sonuclar/piyasa_*.csv
python swing_backtest.py     # 6 strateji x 2 dönem + rastgele kıyaslar        -> sonuclar/swing_ozet.csv
python dip_tepe_piyasa.py    # XU100 dip/tepe (bölge + önceden 20/60g)          -> sonuclar/dt_piyasa.csv  (~2 dk)
python dip_tepe_hisse.py     # hisse dip/tepe, A grubunda eğitim, B görülmedi   -> sonuclar/dt_hisse.csv   (~1 dk)
python formasyon_olay.py     # 13 formasyon tipi olay çalışması                 -> sonuclar/formasyon_ozet.csv
python bugun.py [--guncelle] # bugünün durumu ve adaylar                         -> sonuclar/bugun.json
```
Bağımlılıklar: `../swing` (strateji + backtest motoru), `../piyasa-yonu/dip_tepe` (etiket, walk-forward), `../piyasa-yonu/results/v4_sinyaller_SP500.csv`
(ABD rejimi), `../kripto/teknik.py` (formasyon tespiti). Yollar `PF_SWING_DIR`, `PF_PIYASA_DIR`, `PF_KRIPTO_DIR` ile değiştirilebilir.

## Veri ve BIST'e özgü ayarlar
- Yahoo (.IS). USDTRY 2005'ten başlıyor → USD testleri 2006+. TCMB gecelik faiz ve TÜFE: FRED (2 ay yayın gecikmesiyle).
- Yahoo'nun bölünme/bedelsiz düzeltmeleri BIST'te sık hatalı: tek günde |getiri| > %35 olup geri dönmeyen 96 sıçrama ölçeklenerek düzeltildi
  (`data/temizlik_kaydi.csv`). Günlük fiyat limiti ±%10 olduğundan gerçek hareket nadiren bu eşiği aşar.
- **Sağkalım yanlılığı**: evren bugün işlem gören hisseler (borsadan çıkanlar yok; ANACM, TRKCM, KOZAL vb. Yahoo'da yok). Long sonuçları
  olumlu yönde şişirir: eşit ağırlıklı evren XU100'ü yılda ~6-7 puan geçiyor, bunun önemli kısmı bu yanlılık.
- Maliyet: yön başına 15 bp (komisyon + BSMV + makas). Piyasa kurallarında geçiş başına 10 bp. Nakit = USD (3 aylık T-bill).
- Eşikler BIST oynaklığına göre ölçeklendi (ABD'nin ~1,5 katı): endeks zigzag %15 (ABD %10), hisse %25 (ABD %20). Likidite: 20g ort. ≥ 1 milyon USD.
- Açığa satış BIST'te kısıtlı (yalnız belirli hisseler, zaman zaman SPK yasağı); short sonuçlar bilgi amaçlı.

## Bulgular

### 1. Piyasa yönü (XU100, USD; `sonuclar/piyasa_kurallar.csv`)
| Kural | 2006-2015 yıllık / Sharpe / MDD | 2016-2026 yıllık / Sharpe / MDD |
|---|---|---|
| XU100 al-tut | −%1,8 / 0,13 / −%75 | −%1,4 / 0,10 / −%62 |
| USD nakit | %1,1 | %2,3 |
| XU100 USD > 200g | %4,2 / 0,30 / −%33 | −%4,4 / −0,13 / −%52 |
| 10 aylık ort. (aylık) | %5,5 / 0,35 / −%39 | −%3,9 / −0,10 / −%52 |
| Kur şoku (USDTRY 20g > +%7) çıkışı | %6,0 / 0,34 / −%56 | −%4,4 / −0,03 / −%64 |
| ABD v4 AYI'da çık | %3,8 / 0,27 / −%54 | −%5,4 / −0,06 / −%60 |
| EEM > 200g | **%10,8 / 0,56 / −%36** | −%3,5 / −0,06 / −%46 |
| 3'te 2 oylama (USD 200g, EEM 200g, kur) | %6,4 / 0,38 / −%37 | −%4,5 / −0,10 / −%50 |

- 2006-2015'te bütün trend kuralları düşüşü yarıya indirdi ve al-tutu geçti; **2016-2026'da hiçbiri USD nakdi geçemedi**, çoğu al-tuttan da kötü
  (2018, 2021 kur krizlerinde ve 2023 sonrası sert yön değişimlerinde sürekli testere). ABD'deki v4 sonucunun (düşüş yarıya, getiri ≈ al-tut) BIST'te
  tutarlı karşılığı yok.
- **Olay analizi (FIRSAT)**: USD bazında 252g zirveden −%40 düşüş (10 olay): sonraki 250 günde ort. +%32, medyan +%17, %70'i artıda
  (tüm günler ort. +%7). VIX ≥ 40 (8 olay): 250 günde 8/8 artıda, ort. +%32. Kur şoku sonrası (20 olay) 250g ort. +%11, %60 artıda.
  ABD'deki "derin düşüş sonrası fırsat" bulgusu BIST'te de görülüyor, ama örneklem küçük.

### 2. Swing / momentum (`sonuclar/swing_ozet.csv`; 10 slot, USD)
| Strateji | 2007-2016 yıllık / Sharpe | 2017-2026 yıllık / Sharpe | Aynı filtre rastgele (07-16 / 17-26) |
|---|---|---|---|
| **aylik_momentum** | **%6,8 / 0,61** (MDD −%16) | **%9,1 / 0,73** (MDD −%36) | %6,0 / %5,5 |
| aylik_momentum + XU100 USD 200g | %7,4 / 0,65 (−%15) | %10,0 / 0,82 (−%23) | |
| gunluk_donus (RSI2) | −%10,2 | −%19,2 | aynı |
| haftalik_artik_donus | −%1,2 | −%17,2 | aynı |
| klasik teknik (3 vade) | −%8 ile −%37 arası | | |
| XU100 USD al-tut | −%2,2 / 0,11 (−%75) | −%0,5 / 0,14 (−%62) | |
| Eşit ağırlık likit evren | %5,2 / 0,32 | %5,9 / 0,34 | |

- **Tek tutarlı sonuç: aylık momentum.** İki dönemde de XU100'ü, eşit ağırlıklı evreni ve rastgele seçimi geçti; azami düşüş endeksin çeyreği-yarısı.
  Katkının çoğu filtreden (12-1 momentum > 0, 52 hafta zirvesine %10 yakın, endeks trendi): aynı filtreyle rastgele seçim de iyi; sıralama 2017-26'da
  +3,6 puan ekledi. Sağkalım yanlılığı mutlak getirileri şişirir.
- **Kısa vadeli dönüş (1-5 gün) BIST'te çalışmıyor**: işlem başına brüt getiri sıfır veya negatif; 15 bp maliyetle her yerde zarar. ABD'de ince ama
  pozitif olan kenar BIST'te yok (BIST'te kısa vade daha çok devam/momentum davranışı gösteriyor, ayrıca test edilmedi).

### 3. Dip/tepe modeli
**Endeks (XU100 USD, walk-forward 2010-2026, 25 dip / 25 tepe; `sonuclar/dt_piyasa.csv`)**
| Hedef | AUC | Yakalanan | Sinyal sonrası 60g | Tüm günler 60g |
|---|---|---|---|---|
| Dip bölgesi | 0,90 | 8/25 | +%0,3 (%59 artıda) | +%0,8 (%51) |
| Tepe bölgesi | 0,82 | 11/25 | **−%2,5 (%38 artıda)** | +%0,8 (%51) |
| 20 gün içinde dip (önceden) | 0,72 | 11/25 | **+%6,9 (%59 artıda)**, 120g +%9,1 | +%0,8 / 120g +%1,4 |
| 20 gün içinde tepe (önceden) | 0,55 | 7/25 | +%2,1 | |
| 60 gün içinde dip/tepe | 0,49-0,64 | zayıf | | |
- ABD'den farklı olarak BIST'te **tepe bölgesi sinyali sonrası getiri ortalamanın altında** (ABD'de değildi). "20 gün içinde dip" sinyali sonrası
  getiri belirgin yüksek. Ama sadece 25 dönüm var; tek bir kriz yılı sonucu değiştirebilir. Bölge dip AUC'si yüksek ama sinyal sonrası getiri
  ortalamadan farksız → al sinyali olarak işe yaramıyor.

**Hisse (zigzag %25, A grubunda eğitim, B grubu hiç görülmedi; `sonuclar/dt_hisse.csv`)**
| Hedef | AUC (A / B) | İsabet / baz | Sinyal 60g USD | Tüm 60g | Sinyal 60g XU100'e göre | Tüm |
|---|---|---|---|---|---|---|
| 20 gün içinde dip | 0,80 / 0,80 | %36-37 / %10-11 | +%8,1-8,9 | +%3,0-3,6 | +%1,1-1,3 | +%2,3-2,8 |
| 20 gün içinde tepe | 0,74 / 0,73 | %24-25 / %10-11 | +%7,5-8,0 | | +%5,5-5,7 | |
| Dip bölgesi | 0,92 / 0,92 | %22 / %4 | +%3,5-4,1 | | +%0,9-1,4 | |
| Tepe bölgesi | 0,92 / 0,91 | %21 / %4 | +%2,1-4,0 | | +%4,3-5,3 | |
- Model iki grupta aynı çalışıyor (aşırı öğrenme yok) ve ABD hisse modeliyle hemen aynı sonuçlar.
- **Ama hisse dip sinyallerinin fazla getirisi tamamen piyasa zamanlaması**: sinyaller endeksin dibe yakın olduğu haftalarda toplanıyor; XU100'e göre
  hisse seçimi değeri yok (sinyal +%1,1-1,3, tüm hisseler +%2,3-2,8). Hisse **tepe** uyarısı satış sinyali değil: sonrası getiri ortalamanın üstünde
  (ABD'deki gibi hareket/oynaklık riskini gösteriyor).

### 4. Formasyonlar (TL grafikte tespit, USD ve XU100'e göre ölçüm; `sonuclar/formasyon_ozet.csv`)
~19.000 kırılım, 13 tip, iki yön. Rastgele gün kıyası: 60g XU100'e göre +%2,2 / +%2,7 (sağkalım yanlılığı).
- İkili dip (1.944 olay): 60g göreli +%3,9 / +%3,7 (rastgele +%2,2 / +%2,7), işlem başına USD +%2,0 / +%0,5, isabet %64. Küçük, tutarlı fark.
- Dikdörtgen long: +%6,4 / +%4,0 göreli (n=143/162). Fincan-kulp ve çanak: olay sayısı çok az (8-69).
- Diğer bütün tipler (üçgenler, kamalar, TOBO, OBO, ikili tepe) rastgele günden ayırt edilemiyor; **short formasyonlardan sonra hisse endeksten kötü
  gitmiyor**. ABD ve kripto bulgusuyla aynı: formasyon tek başına kenar değil.

## Önerilen kullanım (bulgulara göre)
1. **Ana strateji: aylık momentum**, XU100 USD 200g filtresiyle (yeni girişler yalnız endeks USD bazında 200g üstündeyken). Bugün (2026-12-11) filtre kapalı.
2. **Piyasa uyarıları**: XU100 tepe bölgesi ve "20 gün içinde dip" olasılıkları + derin USD düşüşü/VIX≥40 FIRSAT olayı. Bunlar pozisyon büyüklüğü için
   bilgi, otomatik al-sat değil (25 dönümlük örneklem).
3. Trend/kur şoku/ABD rejimi kuralları BIST'te tek başına önerilmez (2016-2026'da başarısız).
4. Kısa vadeli dönüş, klasik teknik kurallar ve formasyonlar (ikili dip hariç, o da zayıf) kullanılmamalı.

## Dosyalar
- `bist/evren.py` hisse listesi ve sektörler, `bist/veri.py` indirme/temizleme/USD çevirisi, `bist/ortak.py` performans ve ABD rejimi,
  `bist/swing_uyarla.py` swing motoru uyarlaması, `bist/dt_ortak.py` dip/tepe ortak + Türkiye özellikleri (kur, TCMB faizi, reel faiz, VIX, EEM, banka göreli).
- `sonuclar/`: tüm tablolar, işlem listeleri, OOS olasılıklar, `bugun.json`.
