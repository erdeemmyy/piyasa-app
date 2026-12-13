# Phantom Finance - Swing trade algoritmalari (1 gun / 1 hafta / 1 ay, ABD hisseleri)

Akademik literaturdeki kisa vadeli donus, artik getiri donusu ve momentum bulgularina dayanan uc vade icin
kural tabanli stratejiler, portfoy backtest'i ve gunluk tarayici. **Yatirim tavsiyesi degildir.**
Arastirma raporu: Claude Docs "Swing trade algoritmalari: literatur ve backtest" (proje kutuphanesi).

## Hizli baslangic
```
pip install pandas numpy yfinance pytest
python indir_veri.py                 # 365 hisse OHLCV -> data/evren1.pkl, data/evren2.pkl (~2 dk)
python calistir_backtest.py          # 6 strateji x 2 evren x 2 donem + rastgele kiyaslar -> sonuclar/ (~1 dk)
python tara_bugun.py --sermaye 100000 --risk 0.01 --json sonuclar/bugun.json   # bugunun adaylari
pytest tests/
python ablasyon.py                   # rapor kurallarinin tek tek etkisi
python beta_kontrol.py               # beta dilimleri ve short adaylarinin ileri getirisi
```
Hisse listeleri ve sektor eslemesi `../piyasa-yonu/hisse/evren*.py`, sektor ETF kapanislari ve piyasa durumu (NORMAL/AYI/FIRSAT)
`../piyasa-yonu/` klasorunden okunur (`PF_PIYASA_DIR` ile degistirilebilir). `tara_bugun.py` piyasa acikken calistirilirsa son mum
tamamlanmamistir; sinyaller kapanistan sonra (veya kapanistan birkac dakika once, gunluk strateji icin) uretilmelidir.

## Stratejiler (`swing/stratejiler.py`)
| Ad | Vade | Kural | Dayanak |
|---|---|---|---|
| `gunluk_donus` | 1-2 gun | Kapanis > SMA200, RSI(2) < 10, IBS < 0,25; en asiri 1 gunluk artik dusus once. Stop 2,5 ATR(10) | Lehmann 1990, Jegadeesh 1990, Collin-Dufresne & Daniel 2014; Connors RSI(2) |
| `haftalik_artik_donus` | 5 gun | Kapanis > SMA200, sektore gore 5 gunluk artik getiri z < -1,5. Stop 2 ATR(14) | Avellaneda & Lee 2010, Da-Liu-Schaumburg 2013 |
| `aylik_momentum` | 21 gun | SPY > SMA200, 12-1 ay getirisi > 0, 52 hafta zirvesine %10 icinde; momentum + zirve orani sira ortalamasi. Stop 3 ATR(22) | Jegadeesh & Titman 1993, George & Hwang 2004, Moskowitz-Ooi-Pedersen 2012 |
| `gunluk_teknik`, `haftalik_teknik`, `aylik_teknik` | ayni | Onceki rapordaki klasik EMA/RSI geri cekilme kurallari (karsilastirma) | Elder Uclu Ekran, yaygin pratik |
| `*_kurallar` (3 adet) | ayni | Ustteki literatur stratejisi + "tarama, long/short ve beta" raporu kurallari: piyango elemesi (MAX21 ve ozgul oynaklik en ust %20 disarida), rejime gore beta araligi (NORMAL 0,5-1,2; AYI <0,5; FIRSAT 1,2-1,8), NORMAL/AYI'da hisse SMA200 ustu, sektor basina en fazla 3 pozisyon | Frazzini-Pedersen, Bali-Cakici-Whitelaw, Ang ve dig. |
| `short_tepki` | 5 gun, short | Rejim AYI ve SPY son 10 gunde -%5'ten fazla dusmemis; momentum en alt %20, SMA200 alti, MAX en ust %40, RSI(2) > 90, beta 1,0-1,5. Risk long'un yarisi, stop 2 ATR, odunc maliyeti yillik %0,5 | Stambaugh-Yu-Yuan, Daniel-Moskowitz |

Rejim (`B["rejim"]`): piyasa yonu algoritmasi FIRSAT ise FIRSAT; AYI ise veya SPY < SMA200 ise AYI; aksi halde NORMAL (durum bir gun gecikmeli).
Tarayici ayrica bilanco tarihi elde tutma suresine denk gelen adaylari ve acik pozisyon orani %20 ustu short adaylarini eler
(Yahoo, en iyi caba; `--olaysiz` ile atlanir) ve long adaylar icin beta-notr SPY hedge adedi onerir. Odunc (borrow) ucretine ucretsiz
kaynak yok, araci kurumda kontrol edilmeli.

Parametreler literaturden/rapordan alindi ve backtest'e bakilarak **ayarlanmadi**.

## Backtest (`swing/backtest.py`)
10 slot, her biri portfoyun %10'u; sinyal t kapanisinda, giris t+1 acilisinda (veya `giris_zamani="kapanis"`), ATR stopu,
sabit tutma suresi, yon basina 5 bp maliyet. Iki bagimsiz hisse evreni (193 + 172 hisse), 2001-2018 ve 2019-2026.
Kiyaslar: ayni filtreyle rastgele secim (`R_filtre`, siralamanin katkisi), tum likit hisselerden rastgele secim (`R_tum`), SPY al-tut.

## Bulgular (yillik getiri / Sharpe; evren1 | evren2)
| Strateji | 2001-2018 | 2019-2026 |
|---|---|---|
| gunluk_donus (kapanista giris) | %4,4 / 0,43 \| %2,2 / 0,26 | %6,5 / 0,58 \| %2,2 / 0,24 |
| gunluk_teknik | -%9,3 \| -%7,8 | -%4,4 \| -%6,4 |
| haftalik_artik_donus | -%0,8 / -0,01 \| %4,7 / 0,48 | %6,0 / 0,52 \| %1,0 / 0,14 |
| aylik_momentum | %9,1 / 0,69 \| %6,2 / 0,47 | %8,3 / 0,55 \| %7,8 / 0,53 |
| SPY al-tut | %5,7 / 0,39 | %15,3 / 0,84 |

- Gunluk donus kenari gercek ama ince: islem basina brut +%0,15-0,21. Ertesi acilista girince yarisi kayboluyor; 5 bp maliyet kalaninin cogunu yiyor.
- Aylik momentum 2001-2018'de SPY'yi getiri ve Sharpe'ta gecti, azami dusus -%24/-27 (SPY -%55). 2019-2026'da SPY'nin gerisinde.
- Klasik teknik kurallar rastgele secimden iyi degil; gunluk_teknik her yerde zarar etti.
- Piyasa yonu AYI filtresi 2001-2018'de cogu stratejiyi iyilestirdi, 2019-2026'da karisik.
- Hicbir strateji 2019-2026'da SPY al-tut'u gecemedi.

## Rapor kurallarinin etkisi (`ablasyon.py`, `sonuclar/kural_ablasyon.csv`)
Sharpe (evren1 / evren2), kurallarsiz -> tum kurallar:
| Strateji | 2001-2018 | 2019-2026 | Azami dusus etkisi |
|---|---|---|---|
| aylik_momentum | 0,69 -> 0,70 / 0,47 -> 0,66 | 0,55 -> 0,38 / 0,53 -> 0,34 | kucuk iyilesme |
| gunluk_donus (kapanista) | 0,43 -> 0,46 / 0,26 -> 0,22 | 0,58 -> -0,04 / 0,24 -> -0,13 | -%28 -> -%12 (E1, 2001-18) |
| haftalik_artik_donus | -0,01 -> 0,17 / 0,48 -> 0,41 | 0,52 -> 0,08 / 0,14 -> 0,13 | -%49 -> -%14 (E1, 2001-18) |
Kurallar dususleri belirgin azaltti ama 2019-2026'da getiriyi dusurdu; en buyuk maliyet beta filtresinden (yuksek betali kazananlari
ve AYI alarmlarinda butun piyasayi disarida birakiyor). short_tepki yilda ~20 islem, islem basina -%0,6 ile +%0,6 arasi: kenar yok.
Beta-notr SPY hedge getiriyi sifir civarina indirdi (secim becerisi yok, getirinin kaynagi piyasa).

Uyarilar: hisse listeleri bugun islem gorenlerden olusuyor (sagkalim yanliligi; mutlak getiriler sisik, rastgele kiyasa bakin).
Veri Yahoo (ticari kullanim kisitli). Vergi, borc alma/acil satis ve likidite etkisi modellenmedi.

## Teknik + temel birlesimi testi (`temel_backtest.py`, 2026-12-12)
Aylik momentumu SEC bilanco verisinden deger (E/P, B/P, S/P, CF/P; sektor ici sira) ve kalite (brut kar/aktif, Piotroski F)
skorlariyla birlestirir. Veri: `temel/sec_indir.py` (SEC XBRL, 10-K, dosyalama tarihinden sonraki gunden itibaren, 15 ay eskime),
`temel/fiyat_ham.py` (piyasa degeri icin bolunme-duzeltmeli kapanis + bolunmeler). Donemler 2011-2018 / 2019-2026 (XBRL 2009'da basliyor).
```
python -m temel.sec_indir --cikti data/sec_yillik.parquet    # ~5 dk, SEC'e saniyede ~6 istek
python -m temel.fiyat_ham --cikti data/ham_kapanis.pkl
python temel_backtest.py --veri data                         # -> sonuclar/temel_birlesik_ozet.csv, temel_kapsam.csv
```
Sonuc (Sharpe, evren1 | evren2): mevcut aylik momentum 2011-18 0,85 | 0,62, 2019-26 0,71 | 0,53. %50/%50 momentum + deger
karisimi 0,70 | 0,67 ve 0,91 | 0,58 (4 hucrenin 3'unde daha iyi). Butunlesik skorlar, kalite elemesi ve deger sirasi tutarli
iyilesme saglamadi; yalniz deger sirasi rastgele secimden iyi degil. Uzun-yalniz portfoylerde momentum ile deger getirileri
pozitif korele (0,32-0,60), akademideki negatif korelasyon uzun-kisa portfoylere ait. Hicbiri 2019-26'da SPY'yi (%15,4) gecmedi.
SEC'te yeni CIK'e tasinan birkac sirket (XOM, BLK) ve eski adli 16 hisse kapsam disi.

### Ikinci tur: kazanc surprizi ve rejim (`temel_backtest2.py`)
`python -m temel.sec_ceyrek --cikti data/sec_ceyrek.parquet` (ceyreklik net kar, ilk raporlanan hali; Q4 = yillik - 3 ceyrek; SUE),
sonra `python temel_backtest2.py --veri data` -> `sonuclar/temel_birlesik_ozet2.csv`.
Sonuc: SUE filtresi/sirasi momentumu her hucrede kotulestirdi (Sharpe 0,85/0,62/0,71/0,53 -> 0,68/0,35/0,53/0,29); dosyalama
sonrasi 60 gunluk kayma bu buyuk sirket evreninde yok (en ust - en alt SUE dilimi 0,2-0,9 puan). Panik rejiminde momentumu %25'e
indirmek duz 50/50'den kotu. Momentum oynaklik olcekleme (hedef %12, kaldiracsiz) azami dususu 4 hucrede de azaltti
(ornek evren2 2019-26 -%26,6 -> -%17,0), getiriyi 1-4,5 puan dusurdu, Sharpe'i degistirmedi.

### Oynaklik olcekleme kalici olarak eklendi (2026-12-12, kullanici istegi: yalniz dususu azaltmak icin)
`aylik_momentum` parametrelerinde `oynaklik_hedef=0.12`. `backtest.calistir` once olceksiz golge portfoyu calistirir, son 126 gunluk
oynakligindan carpan = min(1, %12 / oynaklik) hesaplar ve her yeni pozisyonu girdigi gunun carpaniyla kucultur (kaldiracsiz,
pozisyon girildikten sonra boyut degismez). `tara_bugun.py` ayni carpani adetlere uygular ve JSON'da `oynaklik_olcekleme` alaninda yazar.
`aylik_momentum_kurallar`'da kapali: orada 2019-2026'da dususu artirdi. Karsilastirma `sonuclar/oynaklik_olcekleme.csv`:
| evren / donem | olceksiz getiri, Sharpe, azami dusus | olcekli |
|---|---|---|
| evren1 2001-18 | %8,4, 0,65, -%22,9 | %7,1, 0,66, -%14,6 |
| evren1 2019-26 | %11,6, 0,71, -%21,5 | %7,4, 0,64, -%19,1 |
| evren2 2001-18 | %6,2, 0,47, -%27,3 | %5,3, 0,51, -%17,6 |
| evren2 2019-26 | %7,8, 0,53, -%26,6 | %6,3, 0,56, -%17,6 |
