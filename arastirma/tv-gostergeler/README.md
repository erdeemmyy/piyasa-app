# TradingView topluluk göstergeleri: Python karşılıkları ve geçmiş testler (2026-12-12)

En çok beğenilen TradingView topluluk göstergelerinden projede işe yarayabilecek dördü Python'a çevrildi. Pine'daki varsayılan parametreler kullanıldı, sonuçlara göre ayarlanmadı.

| Gösterge | Pine kaynağı | Varsayılanlar |
|---|---|---|
| Williams Vix Fix | CM_Williams_Vix_Fix (ChrisMoody) | 22 gün, BB 20 × 2, yüzdelik 50 gün × 0,85 |
| Squeeze Momentum | LazyBear | BB 20 × 2, Keltner 20 × 1,5 (TR), doğrusal regresyon momentumu |
| SuperTrend | KivancOzbilgic | hl2, ATR(10, RMA) × 3 |
| UT Bot | QuantNomad | kapanış, ATR(10) × 1 |

Kod: `tv_gosterge.py` (nedensel, Series veya tarih × varlık DataFrame kabul eder). **Yatırım tavsiyesi değildir.**

## Testler ve sonuçlar

### 1. Dip/tepe modellerine özellik olarak (`../piyasa-yonu/dip_tepe/tv_dene.py`, sonuçlar `../piyasa-yonu/results/tv/`)
Aynı walk-forward düzeni (1997-2026, yalnız kesinleşmiş etiketle eğitim). Eklenen 13 özellik: WVF düzeyi/bant/eşik/sinyal, BB/Keltner oranı, sıkışma günü, salınma, squeeze momentumu, SuperTrend yönü ve uzaklığı.
- Piyasa bölge modeli: dip AUC 0,953 → 0,956, tepe 0,605 → 0,610.
- Piyasa önceden modeli: dip20 0,801 → 0,801, dip60 0,691 → 0,691, tepe20 0,603 → 0,597, tepe60 0,591 → 0,591.
- Hisse önceden modeli (evren 2 hiç eğitilmedi): dört hedefte, iki evrende ve iki dönemde AUC farkı en fazla ±0,006, isabet farkı en fazla 1 puan.
- Yalnızca TV özellikleriyle piyasa dip60 AUC 0,747 çıktı (tam model 0,691). Ancak daha önce denenen alt kümeler de tam modeli geçiyordu (yalnız teknik 0,724, yalnız balon 0,698). Çok sayıda alt küme denendiği için bu sonuç kanıt sayılmaz.
- **Karar: modele eklenmedi** (katkı yok).

### 2. Tek başına al-sat sinyali (`sinyal_testi.py`, sonuçlar `sonuclar/sinyal_*.csv`, `sistem_*.csv`)
Sinyal kapanışta oluşuyor, giriş ertesi açılışta, çıkış H gün sonra (hisse 20 gün, kripto 30 gün ve 42 mum). Aynı varlıktan seçilen 20 rastgele günle kıyaslandı. t istatistiği gün bazında kümelendi.
- ABD hisseleri (365 hisse, 1993-2026) ve S&P 500: hiçbir sinyal rastgele seçimi tutarlı biçimde geçmedi. WVF dip sinyali 1993-2010'da +0,34 puan (t 2,1) önde, 2011-2026'da -0,22 puan (t -2,5) geride. Squeeze long ile SuperTrend/UT long sinyalleri 2011-2026'da rastgelenin altında kaldı.
- Kripto: 2017-21'de long sinyaller rastgeleyi geçti, 2022-26'da geçemedi. Formasyon kırılımlarındaki tabloyla aynı.
- Trend sistemi (yukarıdayken long, aşağıdayken nakit; ertesi gün uygulanır, maliyet düşülmüş):
  - Hisseler: SuperTrend Sharpe 0,86, al-tut 0,99. Azami düşüş -%26'ya karşı -%51, getiri yarı yarıya düşüyor.
  - **Kripto günlük (39 coin, 14 çöken coin dahil):** SuperTrend Sharpe 1,04, al-tut 0,59. Azami düşüş -%64'e karşı -%91. Her iki dönemde de üstün: 1,61'e karşı 1,14 ve 0,30'a karşı -0,08. Parametreye duyarlı değil (`sonuclar/kripto_trend_duyarlilik.txt`). Ama basit "kapanış > SMA50" kuralı da aynı sonucu veriyor (1,12). Yani bu kenar kriptodaki genel trend takibinden geliyor, SuperTrend'e özgü değil.
  - Kripto 4 saatlik: SuperTrend 0,77, al-tut 0,59; 2022-26'da ikisi de negatif. UT Bot (1 × ATR) aşırı işlem yapıyor ve maliyetle bozuluyor.

### 3. Swing'de çıkış kuralı / giriş filtresi (`../swing/tv_cikis.py`, `../swing/sonuclar/tv_cikis.csv`)
4 strateji × 2 evren × 2 dönem = 16 hücrede Sharpe'ın baz senaryoya göre değişimi:
- SuperTrend dönünce çık: 16 hücrenin 5'inde iyileşti, ortalama -0,12.
- SuperTrend çıkışı, en fazla 63 gün: 8/16, ortalama -0,01.
- UT Bot çıkışı: 1/16 ve 0/16, ortalama -0,3.
- Yalnızca SuperTrend yukarıyken gir: 10/16, ortalama +0,015 (anlamlı değil).
- **Karar: varsayılan stratejilere eklenmedi.** `backtest.calistir` artık isteğe bağlı bir `cikis` parametresi alıyor; eski davranış değişmedi, testler 5/5 geçti.

## Kalıcı eklenen
- `../kripto/trend_takip.py`: her coinin günlük SuperTrend yönü (`python trend_takip.py`) ve geçmiş testi (`--test`). Testten geçen tek kullanım bu.
- `tv_gosterge.py`: ortak gösterge kütüphanesi (dip/tepe deneyi, swing deneyi ve kripto trend takibi bunu kullanıyor).

## Çalıştırma
```
cd tv-gostergeler && python sinyal_testi.py [hisse sp500 kripto_1d kripto_4h]   # PF_KOK=/mnt/project-files varsayılan
cd piyasa-yonu && OMP_NUM_THREADS=1 python dip_tepe/tv_dene.py piyasa           # ~5 dk; hisse için hisse_panel, sonra hisse <hedef> <onceki|tv>, hisse_ozet
cd swing && python indir_veri.py && python tv_cikis.py
cd kripto && python trend_takip.py --test
```
