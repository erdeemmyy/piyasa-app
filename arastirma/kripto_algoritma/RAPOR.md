# Kripto algoritması: ne iyileştirilebilir, nasıl yapılır

13 Aralık 2026 · kol/kripto-algoritma · Öneri 1 (rejim kapısı) ve 2'nin verisi (trend) motora bağlandı: `engine/kripto_kural.py`. Haftalık izleme: `izle.py`, iş akışı "Kripto izleme".

## Kısa sonuç

1. **Bugünkü kripto kurulumları (motorun günlük "aylık" listesi) rastgele girişten iyi değil.** 79 coin, 2018-2026, 1.999 işlem. 2025-26'da işlem başına ortalama **-%3,4**, kazanma oranı %35; aynı stop/hedefle rastgele giriş +%0,2. Ay bazında kümelenmiş t istatistiği 2022-26'da -2,6 (yani tipik bir ayda kurulum rastgelenin gerisinde).
2. **Kurulum puanı sonucu öngörmüyor.** Puanı 80 ve üstü olanlar 2022-26'da daha kötü (-%1,2 / işlem, kazanan %37).
3. **En sağlam iyileştirme BTC rejim kapısı.** BTC 50 günlük ortalamasının altındayken kurulum listesini kapatmak 2025-26'daki işlem başı kaybı -%3,4'ten -%0,1'e indiriyor. BTC 200 günlüğün altında açılan kurulumlar 2022-26'da işlem başına -%5,0 (kazanan %27). Tek başına anlamlılık sınırında değil ama kullanıcının eski araştırması (arastirma/kripto/RAPOR.md) ve aşağıdaki portföy testleriyle aynı yönde.
4. **Asıl kazanç trend takibinde ve BTC/ETH'de.** Basit "kapanış 50 günlük ortalamanın üstündeyse tut, altındaysa nakit" kuralı BTC+ETH'ye uygulanınca 2022-26'da yıllık **%23, Sharpe 0,77, en büyük düşüş -%41**; BTC al-tut %0,3, Sharpe 0,26, düşüş -%67. 2018-21'de de al-tutu geçti. Altcoin sepetleri 2022-26'da çöktü (eşit ağırlıklı al-tut -%86 düşüş); aynı trend kuralı altcoinlerde bile kaybı küçültüyor ama kazandırmıyor.
5. **Denendi, işe yaramadı:** kesitsel momentum (son 28/90/7 günün en iyi 10 coini), coin/BTC göreli güç filtresi, coin 200 gün üstü filtresi, 10 M$ hacim filtresi, hareketli (ATR) iz süren stop. Hiçbiri iki dönemde de belirgin iyileşme vermedi.

## Bugün motor ne yapıyor (kontrol edildi)

`engine/piyasa2.py` kripto için ABD'nin `trade_engine.setup` kurulumlarını kullanıyor: günlük trade = 1 saatlik mum, haftalık = 4 saatlik, aylık = günlük. Yalnız LONG, likidite ≥ 1 M$, aylıkta "Geri çekilme" çıkarılmış. **BTC rejimine bakmıyor**, puan sıralaması `score` ile. Yön kartı (`yon2.py`) BTC trendi, faiz, DXY, Nasdaq, ETH/BTC ve genişliği ayrı gösteriyor ama kurulum listesine bağlı değil.

## Sınama yöntemi

- **Veri:** Yahoo günlük, 79 coin (bugünün büyükleri + LUNC, FTT, EOS, WAVES, OMG, XEM gibi çöken/geride kalanlar), 2017-11'den 11 Ara 2026'ya. Bir gün yalnız 20 günlük ortalama hacmi ≥ 1 M$ olan coinler. Sağkalım yanlılığı azaltıldı ama sıfırlanmadı (Yahoo'da hiç olmayan ölü coinler yok).
- **Kurulum testi (`kurulum_test.py`):** Motorun kendi `trade_engine.setup` fonksiyonu her gün, o güne kadarki veriyle (haftalık trend dahil) çağrıldı; motordaki eleme kuralları aynen (LONG, hedef ≥ %10, R/R ≥ 2, Geri çekilme yok). Giriş ertesi açılış (tetik bekleyende 5 gün içinde tetik). Çıkış stop, ikinci hedef ya da 30 gün. Maliyet gidiş-dönüş %0,3. Bir coinde açık işlem varken yeni işlem yok. Kıyas: her işlem için aynı coinde aynı stop/hedef yüzdesiyle 10 rastgele giriş.
- **Portföy testi (`portfoy_test.py`):** Günlük, sinyal kapanışta, pozisyon ertesi gün; yön başına %0,15 maliyet. Eşit ağırlık, sinyal yoksa nakit.
- Yaklaşık 30 kural/dönem satırı denendi; tek tek "anlamlı" görünen satırların bir kısmı şans olabilir. Bu yüzden yalnız **iki dönemde de** ve eski araştırmayla **aynı yönde** çıkanlar öneriye girdi.

## Sonuçlar

### Motorun günlük kurulumları (işlem başına net %, `sonuclar/kurulum_ozet.csv`)

| Kural | Dönem | İşlem | Getiri | Rastgele | Kazanan % |
|---|---|---|---|---|---|
| Bugünkü kurulumlar | 2018-21 | 1045 | 11,8 | 7,1 | 50 |
| Bugünkü kurulumlar | 2022-26 | 954 | 2,2 | -0,4 | 42 |
| Bugünkü kurulumlar | 2025-26 | 240 | **-3,4** | 0,2 | 35 |
| + BTC > 50 gün ort. | 2022-26 | 848 | 4,0 | -0,3 | 44 |
| + BTC > 50 gün ort. | 2025-26 | 192 | **-0,1** | 0,5 | 41 |
| BTC < 200 gün ort. iken açılanlar | 2022-26 | 153 | **-5,0** | -0,5 | 27 |
| Puan ≥ 80 | 2022-26 | 131 | -1,2 | -0,1 | 37 |
| Momentum üst üçte bir | 2022-26 | 582 | 1,3 | -0,2 | 42 |

Yıllara göre (bugünkü kurulumlar, işlem başı %): 2018 -8,1 · 2019 3,0 · 2020 11,6 · 2021 15,5 · 2022 -8,2 · 2023 3,0 · 2024 6,7 · 2025 -4,2 · 2026 -1,5. Kazanç neredeyse tamamen boğa yıllarından; motordaki eski sınama notuyla (pazar.py: 2025 -0,004 R, 2026 -0,062 R) uyumlu.

### Portföy kuralları (`sonuclar/portfoy.csv`, `portfoy_yillik.csv`)

| Strateji | 2018-21 yıllık / Sharpe / düşüş | 2022-26 yıllık / Sharpe / düşüş | 2025-26 yıllık / düşüş |
|---|---|---|---|
| BTC al-tut | %34 / 0,78 / -82 | %0 / 0,26 / -67 | -%30 / -66 |
| Altcoin dahil eşit ağırlık al-tut | %54 / 0,94 / -90 | -%32 / -0,19 / -86 | -%51 / -80 |
| **BTC+ETH, 50 gün ort. üstünde tut** | **%90 / 1,46 / -49** | **%23 / 0,77 / -41** | **%31 / -27** |
| BTC, 50 gün ort. üstünde tut | %82 / 1,43 / -54 | %20 / 0,71 / -51 | %8 / -26 |
| Tüm likit coinler, 50 gün + BTC rejimi | %59 / 1,25 / -49 | %12 / 0,51 / -49 | -%5 / -28 |
| Hacimde ilk 10, 50 gün + BTC rejimi | %18 / 0,58 / -49 | %16 / 0,62 / -41 | %5 / -25 |
| Kesitsel momentum ilk 10 (28 gün) | %124 / 1,31 / -87 | -%50 / -0,58 / -97 | -%59 / -85 |
| Momentum + BTC rejimi | %60 / 1,01 / -78 | -%15 / -0,05 / -77 | -%20 / -62 |
| 50 gün trend + %50 oynaklık hedefi | %67 / 1,44 / -61 | %0 / 0,17 / -54 | -%18 / -46 |

## Öneriler (önceliğe göre)

| # | Öneri | Kanıt | Nasıl yapılır | Zorluk |
|---|---|---|---|---|
| 1 | **BTC rejim kapısı**: BTC 50 günlük ortalamanın altındayken kripto kurulum listesi boş kalsın ya da "Rejim olumsuz, kurulumlar zayıf" etiketiyle gri gösterilsin | Bu testte 2025-26 kaybını büyük ölçüde siliyor; eski RAPOR ve portföy testiyle aynı yön. Tek başına istatistiksel olarak kesin değil | `piyasa2.py` işlem pencereleri döngüsünde, `PZ=='kripto'` iken BTC kapanışı < SMA50 ise `W` listelerine eklemeden önce `s['risk']=True; s['rk']='BTC rejimi olumsuz'` (ya da hiç ekleme). ~10 satır, Motor BIST/Kripto kolunun dosyası | Kolay |
| 2 | **Trend takip listesi**: Kripto sekmesine her coin için "Trend: yukarı/aşağı (50 gün)" ve BTC/ETH için ayrı "tut / nakitte bekle" satırı | En güçlü sonuç (iki dönemde de al-tuttan iyi, düşüş yarıya yakın). Literatür de destekliyor (aşağıda) | Satır üretimine `trend50 = close > SMA50` alanı; arayüzde rozet. Kullanıcının `arastirma/kripto/trend_takip.py` (SuperTrend 10×3) dosyası aynı işi yapıyor, onu motora taşımak da olur | Kolay-orta (motor + Tasarım kolu) |
| 3 | **Puanla sıralamayı bırak** ya da puanı kriptoda gösterme | Puan ≥ 80 daha kötü; puan sonucu öngörmüyor | Kriptoda sıralamayı hedef/stop mesafesi ya da hacme göre yap; puan rozetini gizle | Kolay |
| 4 | **1 saatlik "günlük trade" listesini kriptoda kaldır** | Eski RAPOR: 1 saatlikte maliyetten sonra her dönemde rastgelenin altında (46 bin kırılım). Bu oturumda yeniden sınanmadı | `piyasa2.py` `cand+=[('gunluk',...)]` satırını kriptoda atla | Çok kolay |
| 5 | **Altcoin uyarısı / BTC-ETH önceliği** | Altcoin sepetleri 2022-26'da -%80'in üstünde düştü; aynı kurallar BTC/ETH'de çok daha iyi | Listede BTC/ETH üstte; altcoin kurulumlarında "altcoin: yüksek risk" notu | Kolay |
| 6 | Oynaklığa göre pozisyon boyutu (öneri metni) | Düşüşü biraz azaltıyor, getiriyi artırmıyor | Kurulum kartında "bu coinde önerilen pozisyon = %X" (hedef oynaklık / coin oynaklığı) | Orta, isteğe bağlı |

**Yapılmasın:** kesitsel momentum listesi, göreli güç filtresi, hacim teyidi, formasyon tipi seçme. Testte ya zarar verdi ya fark yaratmadı.

### Sınanamayan ama araştırmaya değer (yalnız teori)

- **Vadeli işlem fonlama oranı ve açık pozisyon (funding / open interest):** aşırı pozitif fonlama "kalabalık long" işareti sayılıyor. Akademik kanıt zayıf ve karışık; Binance/Bybit verisi bu ortamda kapalı. GitHub Actions'ta geçici bir iş akışıyla Binance vadeli geçmişi çekilip sınanabilir.
- **Zincir üstü göstergeler (MVRV, borsalara giriş-çıkış), stablecoin arzı:** ücretsiz geçmiş veri sınırlı; sınanmadı.

## Literatür (özetten okundu, tam metin değil)

- Liu, Tsyvinski, Wu (2022), "Common Risk Factors in Cryptocurrency", Journal of Finance 77(2): piyasa, büyüklük ve momentum faktörleri kesitsel getiriyi açıklıyor. Bizim likit evrenimizde 2022 sonrası kesitsel momentum çalışmadı; makalenin örneklemi daha eski. https://econpapers.repec.org/RePEc:bla:jfinan:v:77:y:2022:i:2:p:1133-1177
- Rozario vd. (2020), "A Decade of Evidence of Trend Following Investing in Cryptocurrencies": trend takibi kriptoda uzun dönemde işe yaramış. https://arxiv.org/abs/2009.12155
- Gbadebo (2026): 2020-2025, 8 coin, zaman serisi momentumu kesitsel momentumdan iyi. https://www.journals.vu.lt/BATP/en/article/view/44540
- Fonlama oranı üzerine: https://arxiv.org/abs/1912.03270 (sonuçları doğrulanmadı).

## Dosyalar

| Dosya | İş |
|---|---|
| `veri.py` | Yahoo'dan 79 coin günlük veri → `veri/gunluk.pkl` (depoya girmez) |
| `kurulum_test.py` | Motorun `trade_engine.setup` kurulumlarını geçmişte birebir üretip sınar (~5 dk, 4 çekirdek) |
| `kurulum_ozet.py` | Filtre ve dönem tabloları |
| `portfoy_test.py` | Portföy düzeyi kurallar |
| `izle.py` | Haftalık izleme: veriyi yeniler, yeniden sınar, kötüleşirse uyarır |
| `sonuclar/` | İşlemler ve tablolar (CSV) |

Çalıştırma: `python veri.py && python kurulum_test.py && python kurulum_ozet.py && python portfoy_test.py`

Yatırım tavsiyesi değildir.

---

## Ek (13 Aralık 2026): BTC'den bağımsız coinler ve ani yükselişler

erdem'in sorusu: bazı kriptolar BTC/ETH'ye bağlı hareket etmiyor; ani yükselenlerde önceden ne oluyor, benzerleri trade listesine girsin mi? Kapı kapalıyken ayrışan coinler muaf tutulmalı mı?

**Yöntem.** Evren 233 coine çıkarıldı (motorun kripto listesi + çöken eski büyükler, `veri_genis.py`). Hayatta kalma yanlılığına karşı yalnız yükselenlere bakılmadı: 2018-2026'daki **tüm likit coin-günlerde** (452 bin) özellikler o güne kadarki veriyle hesaplandı, sonra "sonraki 7 günde %30+ yükseliş" olasılığı ve sonraki 7/30 günün getirisi ölçüldü (`ani_yukselis.py`). Umut veren kural işlem olarak (stop 2,5 ATR, 7/30 gün, %0,3 maliyet, rastgele girişle kıyas) sınandı (`hacimli_kirilim.py`). Motor kurulumları 233 coinde yeniden üretildi ve kapı kapalıyken açılanlar BTC korelasyonu ve göreli güce göre ayrıldı (`ayrisan.py`).

**1. Ayrışan coinler kapıdan muaf tutulmamalı (net sonuç).** BTC < SMA50 iken açılan motor kurulumları (işlem başı net %):

| Grup | 2018-21 | 2022-26 | 2025-26 |
|---|---|---|---|
| Kapı açık (BTC > SMA50), tümü | +16,5 (1353) | +4,2 (2133) | -1,4 (455) |
| Kapı kapalı, tümü | -1,1 (286) | -7,1 (309) | -15,0 (127) |
| Kapı kapalı, BTC korelasyonu < 0,3 | +5,5 (52) | -12,2 (58) | -18,6 (29) |
| Kapı kapalı, göreli güç ≥ +%20 | -0,8 (160) | -7,0 (162) | -17,5 (67) |
| Kapı kapalı, göreli güç ≥ +%20 ve kor < 0,5 | -1,7 (91) | -8,0 (95) | -18,0 (40) |

Ayrışan, BTC'den güçlü görünen coinler de BTC zayıfken açılan kurulumlarda kaybettiriyor; hatta biraz daha kötü. Geniş evrende kapının kendisi daha da güçlü doğrulandı.

**2. Ani yükselişten önce ne oluyor.** Taban: herhangi bir günde sonraki 7 günde %30+ yükseliş olasılığı %15 (2018-21) / %7 (2022-26).

| Önceki gün durumu | Olasılık 2018-21 | 2022-26 | 30 gün ort. getiri 2022-26 (taban -0,6) |
|---|---|---|---|
| 60 gün zirve kırılımı + hacim ≥ 3x | %36 | %24 | +10,0 |
| 20 gün zirve kırılımı + hacim ≥ 3x | %33 | %21 | +8,0 |
| BTC korelasyonu < 0,3 | %22 | %11 | +1,8 |
| Son 7 günde +%40 (pompa sonrası) | %34 | %23 | +5,1 (medyan 7 gün -%5,2) |
| Sıkışma (ATR10/ATR60 ≤ 0,6) | %9 | %6 | +1,0 |
| Kırılım + hacim, BTC < SMA50 | %27 | %20 | **-9,4** |

Hacimli kırılım ani yükseliş ihtimalini 2-3 kat artırıyor; sıkışma artırmıyor. Ama işlem olarak:

| Kural (BTC > SMA50, 30 gün) | Dönem | İşlem | Ort. % | Medyan % | Rastgele % | Kazanan % | Ay kümeli t |
|---|---|---|---|---|---|---|---|
| 60 gün kırılım + hacim ≥ 3x | 2022-26 | 1282 | +8,0 | -12,4 | -0,7 | 35 | -0,6 |
| aynı | 2025-26 | 381 | -3,0 | -13,3 | 0,0 | 25 | -1,5 |
| Pompayı kovalamak (son 7 gün ≥ +%40) | 2022-26 | 1016 | +5,3 | -15,4 | +0,1 | 28 | -0,3 |

Ortalama birkaç büyük kazanana dayanıyor (medyan -%12, işlemlerin üçte ikisi zararda); tipik bir ayda rastgeleden iyi değil ve 2025-26'da eksi. Kanıtlanmış sayılmaz, motora **eklenmedi**. BTC zayıfken hacimli kırılım ve pompa kovalama açıkça zarar ettiriyor (7 gün -%6 / -%11).

**Sonuç:** Motorda değişiklik yok. Kripto trade listeleri zaten tamamen teknik (kırılım, geri çekilme, sıkışma); kapı kapalıyken boş kalmaları doğru davranış. Hacimli kırılım, BTC kapısı açıldığında haftalık izlemeye aday olarak eklenebilir; tekrar bakılacak.
