# Phantom Finance - ABD piyasasi icin AYI / FIRSAT tespit algoritmasi

Bu klasor, piyasa yonu gostergeleriyle (VIX, kredi farki, getiri egrisi, petrol, dolar, Fear & Greed, haber duygusu vb.)
S&P 500 ve 11 sektor ETF'i icin gunluk durum ureten algoritmayi ve backtest'ini icerir.
**Sonuclar yatirim tavsiyesi degildir.**

## Hizli baslangic
```
pip install pandas numpy scipy scikit-learn yfinance matplotlib openpyxl requests
python bugun.py                 # veriyi yeniler, bugunku durumu yazar (NORMAL / AYI / FIRSAT + firsat puani)
python run_final.py --refresh   # surum 3 backtest (20 varlik) -> results/v3_*.csv (data/extra.csv'yi de olusturur)
python run_final_v4.py          # surum 4 (nihai) backtest, v3 ile yan yana -> results/v4_*.csv
python hata_analizi.py && python hata_ogrenme.py   # yanlis sinyal analizi + FIRSAT kalite puani sinamasi
python make_report_assets.py    # grafikler + gosterge tablosu
```

## Dosyalar
| Dosya | Icerik |
|---|---|
| `phantom_direction/data.py` | Veri indirme/onbellek: Yahoo Finance, FRED, CNN Fear & Greed gecmisi, SF Fed haber endeksi, (istege bagli) GDELT |
| `phantom_direction/regime4.py` | **Nihai algoritma (surum 4)**: surum 3 + makro kapili AYI girisi, kaliteli FIRSAT ile AYI'dan cikis, opsiyon tabanli ERKEN FIRSAT bayragi |
| `phantom_direction/regime3.py` | Surum 3 durum makinesi (NORMAL / AYI / FIRSAT), sok ve firsat bayraklari; surum 4 bunun kosullarini kullanir |
| `run_final_v4.py`, `v4_varyant_karsilastirma.py` | Surum 4 backtest'i ve denenen 8 varyantin karsilastirmasi |
| `phantom_direction/context.py` | Kuresel baglam parametreleri (enflasyon, faiz, kredi, petrol, dolar...) ve **FIRSAT kalite puani (0-3)** |
| `phantom_direction/features.py`, `features2.py` | Gostergeler (look-ahead onlemli), haber bozucu terimi, hedef etiketleri |
| `phantom_direction/model.py`, `model2.py`, `regime.py` | Elenen surumler: on-yargili skor, walk-forward lojistik / IC-agirlikli modeller, ogrenen ayi modeli |
| `phantom_direction/backtest.py`, `episodes.py` | Metrikler, strateji simulasyonu, dusus donemi tespiti, olay calismasi |
| `run_final.py` | Surum 3 backtest: SPY 2002-2026 (tasarim) + bagimsiz sinamalar + sektorler |
| `run_v1_yon_tahmini.py`, `run_v2_ogrenen_model.py` | Elenen surumlerin backtest'leri (tekrar uretilebilirlik icin) |
| `scripts/fetch_gdelt.py` | Sektor bazli haber tonu indirici (GDELT hiz siniri nedeniyle bu calismada veri alinamadi) |
| `results/` | Tum sonuc tablolari (CSV) ve grafikler (PNG) |
| `data/` | Indirilen verinin onbellegi (2026-12-09 itibariyla) |

## Look-ahead onlemleri (ozet)
- Sinyal t gunu kapanisinda uretilir, islem t+1 kapanisinda yapilir; getiri t+2'den itibaren sayilir.
- Tum ortalamalar/z-skorlar geriye donuk kayan pencere; FRED serileri 1-2 is gunu, TUFE/issizlik 45 gun, SF Fed haber endeksi 7 gun gecikmeli.
- Ogrenen modellerde egitim yalnizca etiketi kesinlesmis gunlerle (purge = ufuk + gecikme), esikler yalnizca gecmis dagilimdan.
- Sonradan revize edilen seriler (ornegin NFCI) kullanilmadi.
- Surum 3 kurallari SPY 2002-2026'ya bakilarak yazildi; S&P 500 1990-2001, 7 baska endeks ve 11 sektor degistirilmeden sinandi.

## Gunluk guncelleme altyapisi
```
python guncelle.py     # veriyi indirir, surum 4 durumlarini hesaplar, canli/ klasorunu gunceller
```
- `canli/sinyal_gunlugu.csv`: her islem gunu ve varlik icin o gun gorulen durum/bayraklar. Satirlar sonradan degistirilmez; gercek ileriye donuk kayit budur.
- `canli/son_durum.md`, `canli/son_durum.csv`: en guncel tablo (6 ay / 1 yil / 5 yil getirileri ve zirveden dususler dahil) ve son calistirmadan beri degisiklikler.
- `canli/canli_performans.csv`: gunluge yazilmis bayrak ve durum gecislerinin sonradan gerceklesen 1 ay / 6 ay / 1 yil getirileri.
- `ufuk_analizi.py`: sinyallerin 6 ay / 1 yil / 5 yil ufkundaki gecmis sonuclari -> `results/v4_ufuk_analizi.csv`.

## Uygulama entegrasyonu
Tahmin motoru (`phantom_direction/engine.py`) ve HTTP servisi (`api/server.py`) icin bkz. `ENTEGRASYON.md`.


## Dip/tepe modeli (dip_tepe/)

Agirliklari veriden ogrenen (gradyan artirma) dip ve tepe bolgesi modeli; piyasa (S&P 500) ve hisse icin ayri modeller.

- `python dip_tepe/indir.py` : endeks + 365 hissenin 1990'dan bugune verisi
- `python dip_tepe/piyasa.py` : piyasa ozellikleri, etiketler, 1997-2026 walk-forward (results/dt_piyasa_ilk.csv)
- `python dip_tepe/piyasa_grup.py` : parametre grubu ekleme/cikarma karsilastirmasi (results/dt_piyasa_grup.csv)
- `python dip_tepe/hisse_dt.py` sonra `python dip_tepe/hisse_wf.py` : hisse paneli ve walk-forward (results/dt_hisse_ilk.csv)
- `python dip_tepe/tahmin.py egit` : nihai modelleri egitir (dip_tepe/model/)
- `python dip_tepe/tahmin.py` veya `python dip_tepe/tahmin.py NVDA` : guncel skorlar
- `python dip_tepe/gunluk.py` : veriyi indirir, skorlar, canli/dip_tepe_gunlugu.csv'ye ekler (guncelle.py bunu cagirir)

Kucuk veride OMP_NUM_THREADS=1 ile calistirin (aksi halde cok yavaslar). Yatirim tavsiyesi degildir.
