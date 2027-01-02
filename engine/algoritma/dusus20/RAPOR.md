# #21 · SPY 20 seansta %5 düşüş olasılığı: VIX'ten iyi tahmin edilebilir mi?

Yalnız araştırma; canlıya bağlanmadı. Ön kayıt: `PLAN.md` (7d5ebb5, sınamadan önce). Kod: `dusus20.py` (`python3 dusus20.py`, ~30 sn, Yahoo ^GSPC/^VIX/SPY, auto_adjust=False).

## Tanım
- Olay (t günü): t+1…t+20 kapanışlarından herhangi biri ≤ 0,95 × kapanış(t).
- Modeller (lojistik, her yıl yeniden kurulur, ileri yürüyen):
  - **M_VIX**: log VIX. **M_RV20**: log 20g gerçekleşen oynaklık.
  - **M_ANA** (ön kayıtlı): log VIX + log 20g aşağı yarı-sapma + oynaklık primi (log VIX − log RV20) + 200g ortalamadan uzaklık.
- Eğitim: yalnız sonucu (t+20) yeniden kurma tarihinden ÖNCE bilinen gözlemler (son 20 seans sızmaz). Özellikler eğitim kümesinde standartlaştırılır. Isınma 1990-1999, sınama 2000-01-03 → sonucu bilinen son gün (2026-11-19).
- Ana ölçü Brier. ΔBrier×10⁴ = (Brier_VIX − Brier_model)×10⁴, artı = model iyi. %95 aralık: hareketli blok bootstrap (60 seans, 5000 tekrar; 20 günlük örtüşen sonuçlar için).
- Başarısızlık ölçütü (ön kayıtlı): (a) 2000-2026 aralığı 0'ı içeriyor, (b) 2000-07 / 2008-16 / 2017-26'dan birinde VIX'ten kötü, (c) 2020 hariç BSS ≤ 0 — biri bile tutarsa "VIX'ten iyi sayılmaz".

## Sonuç: ön kayıtlı karar **VIX'TEN İYİ SAYILMAZ** (^GSPC ve SPY)

| Seri | Dönem | Olay günü payı | Olay başlangıcı sayısı* | Brier VIX | Brier ANA | ΔBrier×10⁴ | %95 aralık |
|---|---|---|---|---|---|---|---|
| ^GSPC | 2000-2026 | 0,184 | 169 | 0,1433 | 0,1428 | +4,8 | −11,0 … +20,4 |
| ^GSPC | 2000-2007 | 0,203 | 56 | 0,1572 | 0,1586 | **−14,3** | −48,5 … +14,8 |
| ^GSPC | 2008-2016 | 0,189 | 61 | 0,1373 | 0,1359 | +13,5 | −13,7 … +41,9 |
| ^GSPC | 2017-2026 | 0,165 | 53 | 0,1376 | 0,1364 | +12,4 | −9,6 … +34,1 |
| ^GSPC | 2000-2026, 2020 hariç | 0,182 | – | 0,1410 | 0,1404 | +5,8 (BSS 0,004) | −9,8 … +20,9 |
| SPY | 2000-2026 | 0,188 | 173 | 0,1447 | 0,1444 | +2,8 | −15,7 … +24,3 |
| SPY | 2000-2007 | 0,208 | 60 | 0,1599 | 0,1624 | **−25,4** | −69,6 … +24,6 |
| SPY | 2008-2016 | 0,191 | 63 | 0,1385 | 0,1372 | +13,6 | −18,9 … +48,7 |
| SPY | 2017-2026 | 0,167 | 51 | 0,1380 | 0,1365 | +15,7 | −6,9 … +39,1 |
| SPY | 2000-2026, 2020 hariç | 0,185 | – | 0,1424 | 0,1421 | +2,7 (BSS 0,002) | −15,4 … +24,6 |

*Olay başlangıcı = önceki gün olay değilken olay olan gün. 20 günlük pencereler örtüştüğü için bu sayı bağımsız olay sayısı değildir.

Ölçütler: a = tutmadı (aralık 0'ı içeriyor), b = tutmadı (2000-07 kötü), c = tuttu. Kazanç Brier'in ~%0,3'ü; ölçüm belirsizliğinin içinde.

M_RV20 (yalnız gerçekleşen oynaklık) de VIX'ten ayrılmıyor: ^GSPC +4,8 (−27,2 … +32,7), SPY +2,3 (−29,1 … +28,6).

### 2020 hariç duyarlılığı (denetim)
Ön kayıtlı tanım yalnız tahmin günü 2020'de olanları dışarıda bırakıyordu. 2019 sonundaki 20 günün hedef penceresi 2020'ye taşıyor. Pencereyi de dışlayınca (t ≤ 2020-12-31 ve t+20 ≥ 2020-01-01):
| Seri | 2000-2026 ΔBrier×10⁴ (aralık) | BSS | 2017-2026 |
|---|---|---|---|
| ^GSPC | +5,8 (−9,9 … +21,4) | 0,004 | +16,1 (−4,1 … +36,1) |
| SPY | +2,7 (−15,9 … +24,9) | 0,002 | +17,0 (−3,6 … +38,2) |
Eklenen 20 günde olay yok; sonuç ve c ölçütü değişmedi.

## Kalibrasyon (2000-, 10 dilim, ^GSPC; SPY aynı biçim)
| Dilim | VIX tahmin / gözlenen | RV20 | ANA |
|---|---|---|---|
| 0 | 0,038 / 0,047 | 0,044 / 0,099 | 0,039 / 0,074 |
| 3 | 0,095 / 0,130 | 0,102 / 0,108 | 0,094 / 0,121 |
| 5 | 0,135 / 0,214 | 0,144 / 0,160 | 0,131 / 0,204 |
| 6 | 0,162 / 0,263 | 0,170 / 0,191 | 0,155 / 0,226 |
| 9 | 0,458 / 0,352 | 0,419 / 0,352 | 0,471 / 0,362 |

Üç model de orta dilimlerde olasılığı düşük, en üst dilimde yüksek veriyor (gözlenen en üst dilimde ~%35'te doyuyor). Sorun özelliklerde değil, log-doğrusal biçimde. Tam tablo `sonuc/sonuc.txt`.

## Aday fikirler (ayrı; ana karara girmez, 7 aday = çoklu deneme)
^GSPC 2000-2026 ΔBrier×10⁴ (aralık) · alt dönemler 2000-07 / 2008-16 / 2017-26:
- A1 M_ANA + Parkinson aralık oynaklığı: +8,6 (−14,0 … +32,8) · +0,3 / +6,5 / +17,2
- A2 + 20g en büyük tek gün düşüşü: −0,2 · kötü 2 dönemde
- A3 + 52h zirveden uzaklık: −26,3 · kötü
- A4 + 60g aşağı oynaklık: +5,4 (−20,9 … +32,3) · +17,8 / +5,5 / −4,8
- A5 + son 5 gün getirisi: −0,7
- A6 VIX + 200g uzaklık: +7,3 (−5,9 … +20,5) · +4,1 / +4,9 / +12,2 (SPY +12,5, −4,1 … +29,6; üç dönemde artı)
- A7 VIX + 20g aşağı yarı-sapma: +9,0 (−1,8 … +18,1) · +3,6 / +15,1 / +7,9 (SPY +6,4, −1,4 … +14,0; 2000-07 −1,5)

En umut verici A6 (her iki seride üç alt dönemde artı) ama hiçbir aday aralığı 0'ı dışlamıyor ve 7 aday denendi. Sınamak için yeni bir ön kayıt + yeni dönem gerekir (ör. 1990-1999 tersine sınama ya da 2027 sonrası canlı izleme).
Denenmemiş fikir: kalibrasyon bozukluğu için doğrusal olmayan bağlantı (VIX dilimlerine izotonik ya da spline). Brier kazancı büyük ihtimalle buradan gelir, ancak bu özellik değil biçim değişikliği; ayrı ön kayıt ister.

## Daha önce bakılan dönemler / çalışmalar (aynı veride çoklu bakış)
- Piyasa Radarı #11 (1. ve 2. tur, 1990-2026): genişlik, VIX, kredi, faiz, makro, put-call fiyatın ötesinde katkısızdı. Bu sınama, oynaklık tabanlı özellikleri aynı dönemde yeniden kullanıyor, yani bağımsız bir dönem değil.
- Ulcer sınaması (129ce48): sıra korelasyonları Ulcer 0,327, RV20 0,394, VIX 0,471. Burada da VIX en güçlü tek değişken.
- 2000 öncesi yalnız ısınma/eğitim için kullanıldı, sınamaya girmedi.

## İşlem benzetimi
Yapılmadı. Ön kayıtlı tahmin sınaması geçilmediği için, aynı sinyalle 500 $/yıl SPY benzetimi sonuca yeni bilgi katmaz; şans payını büyütür. İstenirse A6 için ayrı ön kayıtla yapılabilir.

## ChatGPT risk21b / risk21c bağımsız tekrarı (denetim, dal deney/chatgpt-spy-500 6a8e83c, veri 87303024)
- Rakamlar aynen çıktı: risk21b VIX 0,116518, 200g etkileşim 0,115179 (spline 0,118146, ağaçlar 0,118306); risk21c üç bölge 0,116905; 500 $ 2914,44 / 1885,33 / 2001,07. risk21b matplotlib olmadan çizim satırları çıkarılarak çalıştırıldı (hesap aynı).
- Etiket kesimi doğru: `rolling(20).min().shift(-20)` = t+1…t+20; son 20 gün `end` boş olduğu için düşüyor; eğitim `end < sınama başı` (sızıntı yok).
- Fark 1, fiyat: ChatGPT SPY temettü düzeltmeli (toplam getiri), bizde SPY düzeltmesiz kapanış. 2013-25 ortak 3270 günde 16 gün etiket farklı (bizde olay, onda değil: temettü düşüşü). ^GSPC'de bu sorun yok.
- Fark 2, eğitim başlangıcı: ChatGPT'de tüm modeller VIX3M/genişlik verisi yüzünden 2006'dan eğitiliyor; bizde 1990'dan. Aynı 2013-25 günlerinde ve onun etiketiyle bizim M_VIX 0,115582 (onunki 0,116518). Yani onun 200g etkileşim modelinin kazancı (+13,4) bizim VIX tabanına göre ~+4'e iniyor. Onun modelleri 2013-25'te ortalama +0,02 fazla olasılık veriyor (2008 ağırlıklı kısa eğitim).
- Fark 3, dönem: bizim etiketle 2013-25'te M_VIX 0,119026, M_ANA 0,118030 (+10,0), A6 0,117908 (+11,2); 2013-18 +1,8, 2019-25 +19,2 (A6). ChatGPT'de de 200g etkileşim 2013-18 −8,9, 2019-25 +32,5. İki çalışma aynı deseni gösteriyor: trend bilgisi yalnız 2019 sonrası yardım ediyor, 2000-07 ve 2013-18'de etmiyor.

### 500 $ hesabındaki fark (risk21c 1885,33 / 2001,07 vs kucuk500 1886,84 / 2002,44)
`denetim/hesap500.py` (Decimal, pay 1e-6'ya sıfıra doğru):
| Yöntem | VIX | Üç bölge |
|---|---|---|
| Hedef ücret SONRASI özsermayeye (risk21c) | 1885,33 | 2001,07 |
| Aynı + nakit/ücret kuruşa (banker's) | 1885,30 | 2001,04 |
| Satışta hedef ücret ÖNCESİ | 1885,72 | 2001,42 |
| kucuk500 (ChatGPT'nin bildirdiği) | 1886,84 | 2002,44 |
Görüş: hedef tanımı olarak risk21c doğru. `(q+u)·f = w·(V − 1,5 − 0,001·|u|·f)` çözümü tam olarak `u = δ / (f·(1 ± 0,001·w))`; işlemden sonra ağırlık tam w olur. kucuk500 satışta ücret öncesi özsermayeyi hedefliyor, ağırlık w'nin biraz üstünde kalıyor. Para hesabı olarak ise kucuk500'ün Decimal + kuruş yuvarlaması doğru (proje kuralı). En doğrusu ikisinin birleşimi (tablo 2. satır). Ücret öncesi hedefleme farkın ~0,4 $'ını açıklıyor; kalan ~1,1 $'ı tek tek ayırmadım (kucuk500'de satış ve alım ayrı bacak, alımda nakit tavanı). Fark 13 yılda ≤1,5 $ (%0,08). Al-tut 2914,44'ün çok altında kaldığı için sonuç değişmiyor.

### Uzlaşı (21 Ara) ve risk21e tekrarı
- 500 $ farkı tamamen açıklandı: kucuk500 satışta δ = w·V − q·f (sabit ücret hedeften düşülmüyor), ilk ayrışma 26.06.2013 (2,156895 vs 2,162750 pay, ücret ikisinde 1,78 $); tasfiyede brüt ve ücret ayrı kuruşa → üç bölge 2001,05. `denetim/hesap500.py` artık tüm kipleri veriyor (kuruş·sonra 1885,30 / 2001,05; kuruş·once_k 1886,84 / 2002,44).
- risk21e (ca2a4f0d) aynı veriyle aynen çıktı: VIX 0/20, RV20 0/20 ortak kazanç; GT VIX −1,87 [−3,71, −0,20], RV −1,07 [−3,07, +0,79]; ilk başlangıç VIX 1885,30 (eşlenmiş 2399,41), RV20 1925,39 (2289,71), %80 sabit 2431,34, SPY 2914,44. `denetim/risk21e_kontrol.py` ayrı defterle 1885,30 / 1925,39, ortalama pay 0,8895 / 0,86278, GT −1,866 / −1,065 üretti. Hiza doğru: sinyal t kapanışı, işlem t+1 kapanışı, ağırlık w_t sonraki günün getirisiyle eşleniyor. Eşlenmiş al-tut geriye bakarak kuruluyor (betikte yazılı).

- Denetim (7917009746): hesap500 sinyali satır sırasından okuyordu; tahmin dosyasında eksik satır sinyali bir gün kaydırıp ileri bilgi kullandırıyordu (16.01.2013 çıkarılınca 26 emir / 2026,27). Düzeltme: sinyal tarihle (önceki seansın tahmini), `takvim_denetle` tahmin tarihlerinin sıralı, benzersiz ve fiyat takvimiyle birebir olmasını şart koşuyor (aynı denetim risk21e_kontrol.py'de). `test_hesap500.py` 5 test: eksik/fazla/sırasız/tekrar satır reddedilir, sinyal tarihle okunur. Tam veride sonuçlar değişmedi.

- Denetim (7918812211): NaN olasılık `< 0,2` karşılaştırmasında sessizce %50 seçtiriyordu. `olasilik_denetle` artık eksik/sonlu olmayan/[0,1] dışı değeri reddediyor (hesap500 + risk21e_kontrol, 2 yeni test; bb51b16).
- risk21f erken dönüş (4626a16, 7919192892) aynen çıktı ve `denetim/donus_kontrol.py` ayrı Decimal defterle bağımsız üretti. İlk başlangıç son değer / emir / en büyük düşüş:
| Model | Eski | Koşulsuz 5. seans dönüşü | Kırılımla dönüş | SPY al-tut |
|---|---|---|---|---|
| VIX | 1885,30 / 30 / −25,5 | 2264,43 / 76 / −34,1 | 2134,62 / 76 / −34,6 | 2914,44 / −33,7 |
| RV20 | 1925,39 / 41 / −23,2 | 2128,55 / 91 / −34,1 | 2006,06 / 91 / −34,7 | |
20 başlangıçta kırılım eskiyi 18/20 (VIX) ve 16/20 (RV20) geçiyor, koşulsuz dönüşü 0/20 ve 1/20 geçiyor; ortak başarı 0/20. Dönüş kuralları düşüş korumasını tamamen siliyor (al-tutun bile altında). Kırılım yönü bilgi katmıyor. Not (7920501660): kırılım koşulundaki 5 seans beklemesi yalnız serinin başı içindir; döngü içinde %50 kararından bir seans sonra da kırılımla dönülebilir (sentetik örnek: 20. seansta %50, 21. seansta dönüş). Sonuç değişmez.

### risk21g sektör dağılımı (26868606, yorum 8082621456) bağımsız tekrarı
`denetim/dagilim_kontrol.py` ayrı kodla yazıldı: etiketler döngüyle, ölçekleme elle, doğrusal model numpy lstsq, lojistik C=1. 2013-25 (3270 gün, olay payı 0,1346) rakamları aynen çıktı. risk21g'nin kendisi de bizim hesap500 çapraz denetimiyle çalıştı ("7 Claude ledger comparisons passed"); 500 $ dağılım modeli 2151,09.
| Model | Brier | Sapma | AUC | log-RV MSE | Sapma | MZ eğim / kesişim |
|---|---|---|---|---|---|---|
| VIX | 0,116518 | +0,0206 | 0,598 | 0,143306 | +0,013 | 0,948 / −0,27 |
| RV20 | 0,117221 | +0,0274 | 0,618 | 0,191934 | +0,060 | 0,779 / −1,12 |
| VIX + dağılım | 0,116877 | +0,0338 | 0,624 | 0,144946 | +0,032 | 0,936 / −0,34 |
- İleri oynaklık etiketi = log std(t+1…t+20 günlük getiri, ddof=1); risk21g'nin `rolling(20).std().shift(-20)` tanımıyla aynı.
- Kalibrasyon (10 dilim, tahmin/gözlenen): VIX en üst dilim 0,337/0,208, dağılım 0,376/0,196. Dağılım sıralamayı iyileştiriyor (AUC) ama üst dilimde daha fazla abartıyor ve ortalama sapması +3,4 puan (VIX +2,1). Brier kaybı kalibrasyondan geliyor. Yıllık sapma büyük ve işaret değiştiriyor (2013 +0,14, 2018 −0,17, 2022 −0,21): sabit bir kesişim düzeltmesi tek başına yetmeyebilir.

### risk21h yeniden kalibrasyon (e67aa271, yorum 8084721027) bağımsız tekrarı
risk21h bizim hesap500 ile çalıştı ("153 paired ledger checks passed"), rakamlar aynen çıktı. `denetim/yeniden_kalibrasyon_kontrol.py` ayrı kodla yazıldı: tahminler dagilim_kontrol'den, logit(p) üzerinde kendi Newton-Raphson'umuz, ceza yalnız eğimde (C=1) ve cezasız.
- 2016-25 (2514 gün, olay payı 0,149) Brier: VIX 0,126159 → 0,130324 (cezasız 0,130460), VIX+dağılım 0,127495 → 0,127982 (cezasız 0,127949). Düzeltme sonrası sapma −4,1 / −3,8 puan, AUC 0,50 / 0,55.
- Olgunlaşma sınırı doğru: 2016 eğitiminin son tahmini 2015-12-02 (t+20 < 2016'nın ilk seansı), 736 gün. risk21h'nin kendi denetimi (2021 başında bilinmeyen sonuçlar ters çevrilince 2021 dahil tahmin aynı) de geçti; bunu ayrıca tekrarlamadık.
- Eğim işareti doğru: 2016'da VIX −1,449, dağılım −0,316; 2017 VIX −0,266, sonra artı (2021 0,457, 2025 0,575). Ceza işareti değiştirmiyor. Kaynak: olgunlaşmış 2013-15 tahminlerinin o dönem içi AUC'si VIX 0,302, dağılım 0,441 (2014 0,462, 2015 0,331); yani o üç yılda yüksek tahmin günleri daha az düşüş getirdi. 
- Daha büyük sorun taban oranı: eğitim olay payı 2016'da 0,067, 2025'te 0,132, sınama dönemi 0,149. Genişleyen pencere hep geride kalıyor ve düzeltilmiş tahminleri aşağı çekiyor (sapma −4 puan). Sıradaki soru (yıllar arası oran kayması / yıl içi ayrım) bununla tutarlı.

### risk21i yıl içi eşlenmiş çiftler (6c7282e0, yorum 8086775035) bağımsız tekrarı
risk21i bizim hesap500 ile çalıştı ("100 ledger checks passed"), rakamlar aynen çıktı (göreli risk VIX 1887,65 / RV20 1507,95, SPY 1986,41; ortak kazanç 7/20 ve 12/20, SPY'a karşı 0/20). `denetim/cift_kontrol.py` çiftleri tek tek döngüyle sayıyor (tahminler dagilim_kontrol'den).
| 2016-25 | VIX | RV20 |
|---|---|---|
| Havuz AUC | 0,615 | 0,639 |
| Yıl içi, ≥20 seans (60763 çift) | 0,4545 | 0,4627 |
| Yıl ağırlıksız ortalama | 0,453 | 0,482 |
| Yıl sınırı 12 kaydırma (en az / medyan / en çok, >0,5) | 0,455 / 0,564 / 0,610, 9/12 | 0,463 / 0,571 / 0,610, 9/12 |
| Takvimsiz 20-63 seans | 0,492 | 0,458 |
| Takvimsiz 20-126 | 0,528 | 0,531 |
| Takvimsiz 20-252 | 0,588 | 0,597 |
| Takvimsiz 60-252 | 0,608 | 0,627 |
| Yalnız olay başlangıçları, yıl içi (8169 çift) / takvimsiz 20-252 (17576) | 0,4625 / 0,552 | 0,5063 / 0,576 |
Olay başlangıcı = tam 2013-25 seride 0→1 geçişi, sonra 2016-25'e kesilmiş (tek maske; ilk sürüm kesilmiş dizide 2016-01-04 ve 2022-01-03'ü yanlışlıkla başlangıç sayıyordu, denetim 8087477264). 10 yılda 47 başlangıç (2022'de 119 olay günü, 8 başlangıç); yıl bazlı uyumlar küçük örneklem.
Yorum: uyum, çiftler arası uzaklıkla artıyor. Tahmin aylar arası rejimi (sakin / gergin dönem) ayırıyor, birkaç hafta içindeki iki günü ayıramıyor (20-63 seansta ≤0,5). Ama takvim etkisi yalnız uzaklıkla açıklanmıyor: denetçinin sınamasında 20-180 seans uzaklık dağılımı ocak sınırına sabitlendiğinde bile sınırı ocaktan hazirana kaydırmak VIX uyumunu 0,457'den 0,592'ye çıkarıyor. Yani hangi olay kümelerinin aynı bloğa düştüğü de sonucu belirliyor.

### risk21j tepe öncesi uyarı (d5fd9de6, yorum 8088846671) bağımsız tekrarı
risk21j bizim hesap500 ile çalıştı ("100 ledger checks passed"), rakamlar aynen çıktı (zirve şartlı dinamik VIX = al-tut 1986,41 / −%33,72; dinamik VIX 1887,65 / −%19,47). `denetim/tepe_kontrol.py` kendi zigzag kodumuz (tam seri 2006-, %5 düşüş teyidi, %5 toparlanmada yeniden kurulma):
- 2016-25 tepeli 33 teyitli düşüş, 32'si ≤20 seansta (aynı tarih listesi).
- Erken uyarı (tepeden önceki 5 seansta p ≥ 0,20) / geç (tepe…teyit−2) / kaçan: VIX 14 / 6 / 12, RV20 20 / 0 / 12. Dairesel kaydırma: VIX 0,782, RV20 0,972 (eşik 0,99375). 2020 ve 2022 hariç: VIX 1/15, RV20 5/15. Hepsi risk21j ile aynı.
- Kendi ek ayrımımız, tekrar eden şok = tepe kapanışı önceki 252 seansın zirvesinin altında (tam toparlanmadan gelen düşüş): 32 düşüşün 19'u tekrar eden, 13'ü ilk şok (benzersiz olay sayısı). Model değerlendirmesi ayrı: ilk şoklarda erken uyarı VIX 1/13 (yalnız 02.09.2020), RV20 1/13 (yalnız 03.01.2022), en az biri 2/13; tekrar edenlerde VIX 13/19, RV20 19/19.
Yorum: oynaklık tabanlı olasılık, tam toparlanma olmadan gelen bir sonraki %5 düşüşü çoğunlukla önceden işaretliyor, ama 252 seans zirvesinden başlayan 13 ilk şokun yalnız 1'ini (her model için) önceden görüyor. Not: 252 seanslık zirve ayrımı önceki oynaklığın düşük olduğunu tek başına göstermez; burada yalnız fiyatın önceki zirveye dönüp dönmediğini ayırıyor (denetim 8089586037; ilk sürüm iki modelin sayımını toplayıp "26 ilk şok" diyordu, yanlıştı). Bu, 20-63 seans çift uyumunun ≤0,5 çıkmasıyla ve dinamik kuralların al-tutu geçememesiyle tutarlı: kural çoğunlukla düşüş başladıktan sonra yarıya iniyor.

### risk21k toparlanmamış kayıp dönemi (08644a4f, yorum 8090977504) bağımsız tekrarı
risk21k bizim hesap500 ile çalıştı ("100 ledger checks passed"), rakamlar aynen (sıralı dönem kuralı 1894,32 / −%19,47, dinamik VIX 1887,65; dinamik VIX'e karşı bakiye 15/20, birlikte 5/20). `denetim/donem_kontrol.py` ayrı kod: bayrak döngüyle yalnız o güne kadarki kapanışlarla (2006'dan zirve; ≤%95'te açılır, yeni zirvede kapanır), modeller elle ölçekleme, kendi dairesel blok bootstrap'ımız (60 seans, 20.000, oran tahmincisi, 0,025/16).
- 2016-25: bayrak açık 1201 / 2514 gün; olay payı kapalı 0,108, açık 0,194.
- Brier kapalı / açık: VIX 0,099177 / 0,155657; RV20 0,098607 / 0,155971; VIX+vade 0,098086 / 0,157872; VIX+bayrak 0,100273 / 0,154953.
- Koşullu fark (model − taban, eksi = iyi): vade−VIX kapalı −0,001091 [−0,00497, +0,00357], açık +0,002215 [−0,00445, +0,01078]; bayrak−VIX kapalı +0,001096, açık −0,000704. Nokta değerler risk21k ile aynı; 8 aralığın hepsi sıfırı içeriyor (risk21k'nin 16'sı da).
Yorum: vade bilgisi sakin dönemde küçük iyileştirme, çalkantıda küçük kötüleşme gösteriyor; dönem bayrağı tersini. Hiçbiri belirsizliğin dışına çıkmıyor ve ilk şoklarda yine yalnız 02.09.2020 yakalanıyor.

### risk21l alarm takvimi ve SKEW (02499ab, yorum 8092993485) bağımsız tekrarı
risk21l bizim hesap500 ile çalıştı ("100 ledger checks passed"), rakamlar aynen (SKEW sıralı 1463,75 / −%33,92; dinamik VIX'e karşı birlikte 9/20). `denetim/alarm_kontrol.py` ayrı kod: tahminler dagilim_kontrol'den, VIX+SKEW kendi modelimiz (SKEW bir seans gecikmeli, 55 eksik eğitim medyanıyla; Brier 0,126269 aynı), eşik np.quantile ile önceki 252 tahminin %80'i, 19 seans sessizlik 2013'ten taşınıyor.
| 2016-25 | Alarm | Sinyal kapanışından ≥%5 (plasebo ≥) | İlk uygulanabilir kapanıştan (t+1) ≥%5 (plasebo ≥) | t+1 getiri medyanı | t+1 sonrası en kötü kapanış medyanı |
|---|---|---|---|---|---|
| VIX | 51 | 11 = 0,216 (0,117) | 9 = 0,176 (0,339) | +0,40% | −1,39% |
| RV20 | 33 | 11 = 0,333 (0,018) | 10 = 0,303 (0,029) | +0,04% | −2,39% |
| VIX+SKEW | 47 | 12 = 0,255 (0,030) | 9 = 0,191 (0,248) | +0,50% | −1,58% |
Taban oranı iki tanımda da 0,149. Sinyal kapanışı sayıları ve plasebo oranları risk21l ile aynı. Uygulanabilir tanımda (t+1 kapanışında işlem, t+2…t+21'de ≥%5 kayıp) VIX ve SKEW alarmları tabandan ayrılmıyor (plasebo 0,34 / 0,25); yalnız RV20 alarmları ayrılıyor (0,303, plasebo 0,029), ama RV20 her zaman olduğu gibi ilk şokları görmüyor ve 500 $ hesabında al-tutu geçmiyor. Not: plasebo dairesel ve rejim kaymasına duyarlı, kesin çıkarım değil.

### risk21m uygulanabilir hedefe yeniden eğitim (f12f7ea, yorum 8095565167) bağımsız tekrarı
risk21m bizim hesap500 ile çalıştı ("220 ledger checks passed"), rakamlar aynen (11 aralığın hepsi 0'ı içeriyor; dinamik kurallar eski sürüme göre birlikte 0/0/1/1/0, ilk ızgarada sonuçlar eski sürümle aynı). `denetim/yeni_hedef_kontrol.py` ayrı kod:
- Yeni hedef döngüyle: min(kapanış t+2…t+21) ≤ 0,95·kapanış t+1. 2016-25: eski 375 olay, yeni 374; 48 kaybolan, 47 eklenen (aynı).
- Sızıntı sınaması: sınama yılı başında henüz kesinleşmemiş (t+21 ≥ ilk gün) bütün yeni etiketler ters çevrilince tahminlerdeki en büyük fark 0,0 → eğitim sınırı sızdırmıyor. Bir gün gevşek sınırla (t+21 ≤ ilk gün) en büyük fark 0,00056 (sınır gerçekten etkin).
- Eşit hedef kıyası (hepsi yeni etiketle puanlanır): VIX eski model 0,1264426 → yeni 0,1263697 (−0,0000729, 20 ızgaranın 17'sinde iyi), RV20 0,1265447 → 0,1264765 (−0,0000683, 18/20). risk21m ile aynı; fark Brier'in ~%0,06'sı ve aralıklar 0'ı içeriyor.

### risk21n hedef bloklarını kaydırma (2d4535d, yorum 8097888073) bağımsız tekrarı
risk21n bizim hesap500 ile çalıştı ("40 original ledger checks passed"), rakamlar aynen. `denetim/kaydirma_kontrol.py` ayrı kod (tahminler dagilim_kontrol'den, eşik np.quantile, kendi Decimal defterimiz):
- İlk başlangıç: dinamik VIX 1887,65 $ / −%19,47 / 25 emir; kaydırma medyanı 1637,14 $ / −%33,72; kısmi son blok 12 gün (20 başlangıçta 0…19 gün, hep sabit; %50 gün sayısı her kaydırmada korunuyor, kodda denetleniyor).
- Kaydırma medyanına karşı: son değer 4/20, düşüş 20/20, birlikte 4/20; medyan fark −132,35 $ / +7,17 puan. Eşit emir sayılı kaydırmalara karşı: 3/20, 20/20, 3/20; −165,51 $ / +6,53 puan. Yerel düşüş daha sığ: 2016-19 15/20, 2021-25 6/20. Hepsi risk21n ile aynı.
- Ek gözlem: kaydırma medyanının düşüşü 20 başlangıcın hepsinde tam −%33,717 (SPY'ınkiyle aynı); gerçek kuralın düşüşü −%33,04 … −%19,39. Yani "düşüşte 20/20" büyük ölçüde 2020 çöküşünde %50'de olup olmamaya dayanıyor; kaydırılan takvimlerin çoğu o hafta tam yatırımda.

### risk21o maliyet ayrıştırma ve çoğunluk kuralı (2f31944, yorum 8100400673) bağımsız tekrarı
risk21o bizim hesap500 ile çalıştı ("60 external checks passed"), rakamlar aynen. `denetim/maliyet_kontrol.py` ayrı kod (tahminler dagilim_kontrol'den, kendi Decimal defterimiz, dört senaryo):
| Dinamik VIX − SPY (20 başlangıç) | Geçtiği | Medyan fark |
|---|---|---|
| Masrafsız | 1/20 | −445,05 $ |
| Yalnız 1,50 $ | 0/20 | −521,89 $ |
| Yalnız %0,1 | 0/20 | −465,20 $ |
| İkisi (net) | 0/20 | −541,66 $ |
- Sürtünme ortalaması (iki ekleme sırası): sabit 78,01 $, oransal 24,00 $, toplam 102,01 $. SPY'ın kendi sürtünmesi 12,01 $ düşülünce ek maliyet 90,00 $; aynı 20 başlangıçta ortalama net açık 497,39 $ → ek maliyet payı %18,1. Kalan %81,9 masrafsız performans farkıdır (daha düşük hisse ağırlığı, kaçan yükselişler ve kaçınılan düşüşler birlikte; ayrıştırılmadı). (Denetim 8101217895: ilk sürüm ortalama sürtünmeyi medyan açıkla bölüp kalanı zamanlamaya bağlıyordu.)
- Çoğunluk kuralı (son 20 seansın ≥11'i): masrafsızda bile SPY'ı 0/20 geçiyor (medyan −373,60 $); sıra kuralına göre daha az emir 20/20, daha yüksek son 13/20, daha sığ düşüş 6/20, üçü birden 6/20. Medyan net son / düşüş: SPY 2101,29 / −%33,72, sıra 1577,02 / −%26,55, çoğunluk 1645,55 / −%33,38. Hepsi risk21o ile aynı.

### risk21p kaçan yükseliş / önlenen kayıp (ed9e182, yorum 8102751289) bağımsız tekrarı
risk21p bizim hesap500 ile çalıştı ("60 external checks passed"), rakamlar aynen. `denetim/ayristirma_kontrol.py` ayrı kod: dönemler döngüyle hedef değişene kadar birleştiriliyor, ayrıştırma vektör çarpımı yerine adım adım ikame (ileri ve geri), masrafsız kesirli pay.
- 20 başlangıç ortalaması: kaçan yükseliş 505,816 $, önlenen kayıp 98,428 $; net açık 497,391 = 505,816 − 98,428 + yuvarlama 0,004 + ek sürtünme 89,9995. Aynı.
- 20 seanslık düşüş sonrası başlayan dönemler: kaçan 463,557 (%91,6), önlenen 75,101; yarım gün 8180 / 9480 (%86,3); iki sırada da çoğunluk 20/20. Aynı. Bu dönemler örtüşen ızgaralardan geliyor, bağımsız olay sayısı değil.
- Düşüşte kesme iptali: sıraya karşı son 19/20, düşüş 0/20, birlikte 0/20; medyan son 1934,49 $. SPY'a karşı birlikte 1/20 (aynı). Not: SPY'a karşı düşüş sayısı (risk21p 7/20, bizde 5/20) eşitlik gürültüsü: 20 başlangıcın 17'sinde iptal kuralının düşüşü SPY'ınkiyle aynı (|fark| < 1e-6 puan, ikisi de 2020 çöküşünü tam yatırımda geçiriyor); kesin olarak daha sığ olan 3/20.

Düzeltme (üçüncü taraf denetimi): ayristirma_kontrol'deki 20 seans düşüş işareti k<20'de negatif indeksle ilk seansları son seanslarla karşılaştırıyordu (Ocak 2006'da sahte işaret; 2016-25 etkilenmedi, rakamlar aynı). Artık ilk 20 satır NaN, karar günlerinde NaN varsa hata; `test_ayristirma.py` son fiyatlar değişince geçmiş işaretlerin sabit kaldığını sınıyor (4 test). Aynı kalıp denetim/ altında başka yerde yok; tepe_kontrol'deki 5 seanslık geri dilim için tepe ilk 5 seansta ise hata veren koruma eklendi (sonuç değişmedi).

### risk21q sektör katılımıyla kesme iptali (a8883f5, yorum 8105042130) bağımsız tekrarı
risk21q bizim hesap500 ile çalıştı ("100 external checks passed"), rakamlar aynen. `denetim/katilim_kontrol.py` ayrı kod: katılım ve 5/20 seanslık fiyat farkları döngüyle (ısınma satırları NaN, son fiyat değişince geçmiş sabit denetimi), uygulanabilir etiket döngüyle, kendi Decimal defterimiz.
- Tahmin (2016-25, uygulanabilir etiket): VIX Brier 0,126370 / ECE10 0,021896; VIX+katılım 0,126538 / 0,022198. Fark +0,000169, dairesel 60 seans blok %95 aralığı [−0,000212; +0,000515], sıfırı içeriyor: katılım tahmini iyileştirmiyor.
- Örtüşme: düşüş ve sıra bayrağının birlikte olduğu 354 günün 334'ünde iki iptal kuralı aynı kararı veriyor; ikisi de 97 kesmeyi iptal ediyor, 87'si ortak. Farklı 20 günün 10'unu yalnız katılım, 10'unu yalnız SPY 5 seans işareti iptal ediyor. Katılım kuralı SPY'ın 5 seans yönüyle karar düzeyinde büyük ölçüde örtüşüyor; sonuçta başlangıca göre iki yönde fark var: katılım kuralının son bakiyesi 8 başlangıçta yüksek, 6'sında düşük, 6'sında eşit; bakiye farkı −61,08…+129,19 $, en büyük düşüş farkı −2,52…+2,96 puan.
- 500 $ (20 başlangıç), sıraya karşı: son 16/20, düşüş 12/20, birlikte 10/20; medyan +89,33 $ ve +0,002 puan. Düşüş kazançlarının 11'i ≤0,07 puan (eşitliğe yakın); 1 başlangıçta +1,72 puan; 7 başlangıçta 0,1 puandan fazla kötü, 3'ünde 7-9 puan kötü. Düşüşte >1 puan iyi ve yüksek son 1/20.
- SPY 5 seans kuralına karşı: birlikte 5/20, medyan fark 0. Eşit süreli kaydırmaya karşı: son 10/20, düşüş 16/20, birlikte 9/20, medyan +15,59 $. Zamanlama, aynı süreli rastgele yerleşimden ayrışmıyor.

### risk21r SPY etkisi çıkarılmış sektör artığı (f680c41, yorum 8107700748) bağımsız tekrarı
risk21r bizim hesap500 ile çalıştı ("100 external checks passed"), rakamlar aynen. `denetim/artik_kontrol.py` ayrı kod: her gün ve sektör için döngüyle numpy lstsq.
- Sızıntı: regresyon t−256…t−5 (252 gün), artık t−4…t; pencereler örtüşmüyor. Denetim: t−4…t getirileri +0,05 kaydırılınca artık tam 5×0,05 değişiyor (katsayılar aynı), t sonrası veri bozulunca değişmiyor. Sızıntı yok.
- Tahmin (Brier / ECE10): VIX 0,126370 / 0,021896; VIX+SPY5 0,126249 / 0,019156; VIX+SPY5+artık 0,126310 / 0,023212. Artıklının farkı VIX'e −0,000060 [−0,001187; +0,000859], VIX+SPY5'e +0,000061 [−0,000166; +0,000317] (Bonferroni 3, dairesel 60 seans): sıfırı içeriyor.
- Örtüşme: 354 günün 176'sında artık ve SPY 5 seans kuralı aynı kararı veriyor. Artık kuralı 187 kesmeyi, SPY 5 seans kuralı 97 kesmeyi iptal ediyor, 53'ü ortak; yani artık kuralı neredeyse iki kat daha sık iptal ediyor.
- 500 $ (20 başlangıç), sıraya karşı: son 17/20, düşüş 8/20, birlikte 8/20; medyan +186,31 $, −0,20 puan. 10 başlangıçta düşüş 0,1 puandan fazla kötü (7'sinde 4,8-11,9 puan); kesin iyi 1. Kaydırmaya karşı birlikte 8/20, medyan −33,25 $. SPY 5 seans kuralına karşı son 14 yüksek / 6 düşük; fark −318,01…+344,38 $, düşüş farkı −11,69…+7,20 puan.

### risk21s faiz etkisi çıkarılmış HYG−LQD kredi vekili (8c8143b, yorum 8109955037) bağımsız tekrarı
risk21s bizim hesap500 ile çalıştı ("140 external checks passed"), rakamlar aynen. `denetim/kredi_kontrol.py` ayrı kod: her gün QR ayrıştırmalı en küçük kareler döngüsü.
- Ortak başlangıç 2008-05-08: HYG verisi 2007-04-11'de başlıyor; vekil 272 günlük tam getiri penceresi istediği için ilk değer 2008-05-08. Diğer özellikler daha önce dolu, ortak örneklemi vekil belirliyor.
- Regresyon: eğitim t−271…t−20 (252 gün), artık t−19…t (20 gün), örtüşme yok. Denetim: artık günlerine +0,01 eklenince vekil tam 0,2 değişiyor, t sonrası veri bozulunca değişmiyor. Sızıntı yok.
- Tahmin (Brier / ECE10): VIX 0,126406 / 0,026391; VIX+HYG/IEF 0,126514 / 0,027660; VIX+HYG/LQD ham 0,126538 / 0,029708; VIX+vekil 0,126446 / 0,026978. Vekilin farkı VIX'e +0,000040 [−0,000088; +0,000209], diğerlerine de sıfırı içeren aralıklar (Bonferroni 4).
- Karar farkı (2.512 gün): vekil bayrağı aynı hedef ve eğitimle kurulan VIX bayrağından 8 gün (2020-05-15, 2022'de 7 gün), eski dinamik VIX'ten 12 gün farklı. Aynı.
- 500 $: iki kıyasta da son 2/20, düşüş 1/20, birlikte 0/20; son bakiye 11-13 başlangıçta tamamen aynı. Vekil, VIX bayrağına neredeyse hiçbir şey katmıyor.

### risk21t düşük VIX + zayıf kredi bayrağı, eğitim geçmişi (50887a3, yorum 8112063164) bağımsız tekrarı
risk21t bizim hesap500 ile çalıştı ("160 external checks passed"), rakamlar aynen. `denetim/dusuk_vix_kredi_kontrol.py` ayrı kod (eşikler, alarm ve eğitim döngüyle).
- Bayraklı örneklem 2009-05-08'de başlıyor (vekil 2008-05-08 + 252 günlük eşik ısınması).
- Alarm: 16 örtüşmeyen alarm, 3 isabet (2019-04-29, 2019-07-17, 2022-04-04); ön koşul (20 alarm, 5 isabet) sağlanmadı, portföy benzetimi yok. Bayraklı günler 5/67 (%7,5), diğer düşük VIX günleri 112/1299 (%8,6): bayrak düşük VIX içinde riski artırmıyor.
- Brier/ECE10: VIX+vekil+bayrak 0,126000 / 0,035787; VIX 0,125397 / 0,032454; RV 0,125148 / 0,023948; VIX+vekil 0,125978 / 0,036269. Üç aralık da sıfırı içeriyor.
- Eğitim geçmişi: aynı sınama günlerinde eğitim 2008-05 yerine 2009-05'ten başlayınca VIX Brier 0,126406 → 0,125397, RV 0,126472 → 0,125148; ortalama sapma +0,0052 → −0,0151 (VIX), +0,0091 → −0,0136 (RV). Fark yaratan 252 gün 2008-05-08…2009-05-07: olay oranı %59,5, ortalama VIX 39 (sonraki 2009-15 oranı %13,4). Etki yıllara dağılmıyor: uzun geçmiş 2020'de kötü (VIX +0,0138, RV +0,0172), 2022'de iyi (−0,0169, −0,0235). Sıralamayı tek bir kriz yılının eğitimde olup olmaması değiştiriyor; model kıyasları bu ölçekte (≤0,001 Brier) eğitim başlangıcına duyarlı.

### risk21u eğitim grubu çıkarımı ve pencere ortalaması (4e585a5, yorum 8113884779) bağımsız tekrarı
risk21u bizim hesap500 ile çalıştı ("200 external checks passed"), rakamlar aynen. `denetim/pencere_kontrol.py` ayrı kod (örneklem 2008-05-08'den, kendi ölçekleme ve lojistik döngüsü).
- Grup çıkarımı (ortalama mutlak olasılık değişimi, puan): VIX 2,1217 / 0,4491 / 0,6017 / 0,8302 / 0,9073 / 0,6577 / 0,4800; RV 2,5029 / 0,6041 / 0,5203 / 0,8678 / 0,9394 / 0,7550 / 0,4688. İlk grup (2008-05…2009-05) en etkili, diğerleri ≤0,94. İlk grubu çıkarmak kısa eğitimle (S) aynı şey.
- Pencere ortalaması: başlangıç farkı VIX 2,122 → 0,354, RV 2,503 → 0,465 puan (term 0,426, kredi 0,462, genişlik 0,442). Ama beş modelin hiçbiri ön kuralı geçmiyor: ortalama, kısa eğitimde beşinde de Brier'i kötüleştiriyor (ör. VIX 0,125397 → 0,126644, RV 0,125148 → 0,126719) ve bütün ortalama modellerin sapması eksi (−0,013…−0,022): kriz içermeyen son pencereler 2016-25 olay oranını düşük tahmin ediyor. Duyarlılık azalıyor, isabet artmıyor.
- 500 $ (kendi tek penceresine karşı birlikte): VIX uzun 0/20, kısa 1/20; RV uzun 2/20, kısa 5/20. Eski dinamik VIX'e karşı RV ortalamaları 10/20 (RV'nin kendisi de VIX'ten iyi; ortalamadan değil).

### risk21v uzun model eğimleri + kısa sıklığa sabit kaydırma (c9a398e, yorum 8115980509) bağımsız tekrarı
risk21v bizim hesap500 ile çalıştı ("160 external checks passed"), rakamlar aynen. `denetim/kaydirma_sabit_kontrol.py` ayrı kod (sabit ikiye bölmeyle; δ 2016-25 arasında −0,23…−0,11).
- Brier/ECE10 (C): VIX 0,126091/0,033767, RV 0,126037/0,027489, vade 0,126774/0,040139, kredi 0,126208/0,034652, genişlik 0,126224/0,032980; beşinde de kısa modelden kötü. Kısaya uzaklık VIX 2,122 → 1,354, RV 2,503 → 1,654 puan.
- Bayrak farkı (C vs L): VIX 9 gün, RV 2 gün. Eşik geçmiş 252 günün o yılın modeliyle yeniden puanlanmasıyla kurulunca fark 0: farkların tamamı yıl sınırında eski yılın arşivlenmiş tahminleriyle yeni yılın tahminlerinin karışmasından.
- Yıllık model geçişi etkisi (yeni bulgu): uzun modelde arşiv eşik ile yeniden puanlanmış eşik VIX'te 30, RV'de 15 gün farklı bayrak veriyor. 500 $'da son bakiye farkı VIX −80,41…+116,14 $ (medyan +22,92, 4/20 aynı), RV −75,85…+295,07 $ (medyan 0, 11/20 aynı); düşüş farkı VIX −1,18…+2,71, RV −0,01…+8,62 puan. Yani yalnız eşiğin nasıl hesaplandığı, kıyaslanan kurallar arasındaki farklar kadar sonucu oynatıyor. (Canlı dinamik VIX göstergesi araştırmayla aynı arşiv eşiğini kullanıyor; bilgi göstergesi olduğu için değiştirilmedi.)
- 500 $ birlikte: C vs L VIX 1/20, RV 0/20; C vs S VIX 2/20, RV 3/20.

### risk21w vade / HYG-IEF / genişlik alarmları (bc8f2c0, yorum 8118132273) bağımsız tekrarı ve olay bazında genişlik
risk21w bizim hesap500 ile çalıştı ("220 checks passed"), rakamlar aynen. `denetim/alarm_olay_kontrol.py` ayrı kod (uzun eğitim, arşiv (A) ve yeniden puanlanmış (R) eşik).
- Doğru/yanlış alarm günü (VIX'e göre fark, A sonra R): vade +1/+11 ve +5/+13; HYG/IEF −2/−2 ve −1/−1; genişlik +4/+13 ve −1/+18. VIX kendisi A 119/355, R 128/350. Genişlik Brier/ECE10 0,1266754/0,0238465 (VIX 0,1264059/0,0263912). 500 $ birlikte VIX'e karşı en çok 4/20. Aynı.
- Olay bazında: 374 pozitif gün 22 ayrı düşüşe ayrılıyor (bir dip, önceki olayın son dibinden en çok 20 seans sonra geliyorsa aynı olay; ≤20). VIX ve genişlik her iki eşikte de aynı 10/22 olayı yakalıyor; yalnız genişliğin yakaladığı olay 0, yalnız VIX'in 0. Yanlış alarm kümeleri de eşit (A 30/30, R 29/29).
- Genişliğin VIX'e eklediği doğru günler hep VIX'in zaten yakaladığı olaylarda: A'da 9 gün (2016 başı 1, 2021-22 kışı 3, 2022 baharı 1, 2022 yazı 1, 2025 baharı 3), R'de 6 gün. +4'ten −1'e dönüş yeni bir düşüşü yakalama ya da kaçırma değil, aynı olayların içinde alarm günlerinin yer değiştirmesi; bu yer değiştirme zamanlamada tek yönlü:
- Olay tanımı duyarlılığı: ≤19 seans 22 olay, VIX ve genişlik 10/22; ≤10 seans 29 olay, ikisi de 15/29. Hepsinde yalnız genişliğin yakaladığı olay 0.
- İlk doğru alarm gecikmesi (genişlik − VIX, seans; artı = genişlik geç), yakalanan olaylarda:

| Olay tanımı | Eşik | Genişlik geç | Aynı gün | Genişlik erken | Geç olaylar (gecikme) |
|---|---|---|---|---|---|
| ≤20 | A | 2/10 | 8 | 0 | 2022-03 (+8), 2024-07 (+7: 19 Tem → 30 Tem) |
| ≤20 | R | 4/10 | 6 | 0 | 2018-01 (+1), 2022-03 (+13), 2024-07 (+7), 2025-02 (+1) |
| ≤19 | A | 2/10 | 8 | 0 | aynı |
| ≤19 | R | 4/10 | 6 | 0 | aynı |
| ≤10 | A | 2/15 | 13 | 0 | aynı iki olay |
| ≤10 | R | 4/15 | 11 | 0 | aynı dört olay |

Genişlik hiçbir olayda VIX'ten erken uyarmıyor; farklı olduğu olaylarda hep geç.

### risk21x ilk %5 ihlalinden önce yakalanan olaylar ve 20 seanslık karar takvimi (285d5fd, yorum 8120504841) bağımsız tekrarı
risk21x bizim hesap500 ile çalıştı ("220 checks passed"), rakamlar aynen. `denetim/ihlal_takvim_kontrol.py` ayrı kod: ilk ihlal her pozitif gün için döngüyle (t+2…t+21'de kapanış ≤ 0,95·kapanış t+1), kümenin en erkeni; takvim, defterin kendi karar dizisinden (Z.iloc[j:], her 20. gün, son iki gün hariç).
- Kontroller: her pozitif günün ihlali dibinden önce ya da aynı gün; 22/22 (≤10'da 29/29) olayın ilk ihlalden önce en az bir pozitif günü var; defter takvimi risk21x'in gün sırası mod 20 tanımıyla aynı sayıları veriyor.
- ≤20 (≤19 aynı), olay yakalama "herhangi / zamanında günlük / takvim medyanı", A sonra R: VIX 10/6/1 ve 10/7/2; RV 10/6/2 ve 10/7/2; vade 11/8/2 ve 11/8/2; kredi 10/6/1 ve 10/7/2; genişlik 10/6/1 ve 10/6/1. Vade iki kıyası birlikte A 2/20, R 1/20; genişlik 1/20 ve 1/20; kredi 0. ≤10: vade 16/14/4 (A, kıyas 0/20), R 16/14/4 (1/20). Aynı.
- Kesim duyarlılığı (≤20): "kesin önce" yerine "aynı gün de olur" denince günlük sayılar en çok 1 olay artıyor (VIX A 6→7, vade R 8→9), takvim medyanları değişmiyor. Zaman filtresiz kontrol (günün kendi ihlali en erken t+2 olduğundan "t+1 < ihlal" hep doğru; zamanlama sınaması değil): yakalanan olay VIX 10, takvim medyanı 5. Zaman filtreli sayılarla (6-8 / 1-2) farkı, alarmların çoğunun kümenin ilk %5 ihlalinden sonra, düşüş sürerken yandığını gösteriyor; 20 seanslık takvim de zamanında yakalamayı 6-8 olaydan 1-2 olaya indiriyor.

### İlk alarmda 20 seans risk azaltımı (ön kayıt d7236829 + açıklamalar 5484fdb8; sonuç d23578b8) — GEÇMEDİ
Kendi uygulamamız (`denetim/ilk_alarm.py`, kural/kapsama/ölçüt `ilk_alarm_kural.py`, 4 test) üçüncü tarafın risk21y'sinden (85e06a5) önce hesaplandı; sonra risk21y bizim hesap500 ile çalıştırıldı, bütün ortak sayılar aynı.
- Birincil (R eşik, VIX), 2016-25, 20 başlangıç medyanı: günlük ilk alarm 1.292,16 $ / −%20,84; takvimli dinamik VIX 1.588,17 $ / −%25,99; al-tut 2.101,29 $ / −%33,72. Günlük kural al-tut'a karşı 0/20, takvime karşı 0/20, kesişim 0/20 → **geçmedi**. Düşüşü azaltıyor, bakiyeyi çok daha fazla düşürüyor.
- Maliyet ve süre: 67 emir, 127,73 $ ücret (takvim 28,5 emir / 57,42 $); günlerin %39'u yarım pozisyon (takvim %18,8).
- Bloklar (medyan): 49 blok, hepsi tam (eksik 0), 16'sı yenileme (t+20'de bayrak yine yanık, emir yok); 38'inde hiçbir olayın ilk ihlali yok (yanlış alarm), 33'ü SPY yükselişiyle bitiyor (ihlalsizlerin 28'i). Kapsanan olay 10/22 (takvim 3/22).
- A eşik (duyarlılık): 1.279,08 $ / −%21,28; 50 blok, 39 ihlalsiz, 10/22 olay; 0/20.
- İkincil (geçme iddiası yok): RV günlük 1.862,37 $ / −%19,39, 33 emir, 34 blok (29 ihlalsiz), 5/22 olay; kendi takvimine karşı birlikte 16/20, takvimli VIX'e karşı 18/20 (risk21y bu kıyası kullanıyor), al-tut'a karşı 0/20. Vade günlük 1.438,60 $ / −%17,22, 51,5 blok, 13/22 olay; takvimli VIX'e karşı 2/20.
- Alt dönemler (R VIX günlük, al-tut / takvim kesişimi): 2016-20 767,30 $ / −%17,21 (0/20, takvime karşı 0/20); 2021-25 805,13 $ / −%21,32 (0/20, takvime karşı 5/20). İki yarıda da geçmiyor.
- Sonuç: Günlük izleme zamanında kapsamayı 3'ten 10 olaya çıkarıyor ama 49 bloğun 38'i boşa; maliyet ve kaçan yükseliş düşüş kazancını aşıyor.

### Günlük RV kuralı ile eğitimde sabitlenmiş ortalama ağırlık (risk21z tekrarı, denetim/rv_sabit_kontrol.py → sonuc/rv_sabit.txt)
Soru: günlük RV kuralı (ilk alarmda 20 seans %50) yalnız ortalama olarak daha az hisse tuttuğu için mi düşüşü azaltıyor? Kıyas: 2013-15'teki günlük RV kuralının ortalama ağırlığı (%88,9257, 2016 öncesi sabitlendi) ile (a) başta bir kez alıp tutmak, (b) her yılın ilk kapanışında bu ağırlığa dengelemek. 500 $ Decimal defter, 20 başlangıç; bizim defter ilk_alarm.defter2 ile bayt bayt aynı, üçüncü taraf betiği aynı sayıları verdi.
- 2016-25 medyan: RV 1.862,37 $ / −%19,39 / Sharpe0 1,090; yıllık 1.800,19 / −%30,12 / 0,894; sabit-tut 1.923,79 / −%31,67 / 0,891; al-tut 2.101,29 / −%33,72 / 0,896. Gerçekleşen ortalama ağırlık %86,21 / 89,54 / 93,92.
- Ölçüt (üç ölçüt birden, iki kıyasa karşı aynı başlangıçlarda ≥15/20): yıllığa karşı 20/20, sabit-tut'a karşı 1/20 (son bakiyede geride) → ortak 1/20, GEÇMEDİ.
- Ayrı 500 $ ile: 2016-20 ortak 20/20 (RV 1.029,70 vs 986,45 / 1.010,80); 2021-25 0/20 (RV 867,23 vs 892,30 / 907,10; düşüş farkı yalnız −19,4 vs −21,9).
- Yıl yıl (aynı defterde yıl getirisi, RV − yıllık, medyan; önde olduğu başlangıç): 2016 −2,26 (1/20), 2017 +0,55 (20), 2018 +4,85 (20), 2019 −4,20 (0), 2020 +4,55 (20), 2021 +2,02 (20), 2022 +2,09 (20), 2023 +3,06 (20), 2024 −6,33 (0), 2025 −2,38 (0). Kazancın büyüğü 2018 ve 2020'den; 2024-25'te sürekli geride.
- Ağırlık kayması (TANI AMAÇLI, geriye dönük hedef eşlemesi; işlem yapılabilir kıyas ya da zamanlama kazancı değildir): RV'nin karar ağırlığı 2016-25'te ortalama %86,41 (eğitimde %88,93), gerçekleşen %86,21. Bu ortalamalar ancak dönem bitince bilinir. Yıllık dengeleme her başlangıçta RV'nin o yoldaki gerçekleşen ağırlığıyla kurulursa 1.737,28 $ / −%29,23 (dondurulmuş %88,93 hedefle 1.800,19). Bu ayrıştırmaya göre ortalama ağırlığın düşmesi yıllık kıyasa göre yaklaşık −63 $ tutuyor; kalan fark (RV 1.862,37 vs 1.737,28; düşüş 10 puan hafif) yalnız ağırlık düzeyiyle açıklanmıyor. 2021-25'te bu geriye dönük eşlemeye karşı da son bakiyede 0/20 (867,23 vs 874,54).
- Brüt zamanlama katkısı (252 × gün sonu ağırlık ile ertesi gün getirisinin kovaryansı, ücret öncesi): RV +0,816 puan/yıl (2016-20 +1,03, 2021-25 +0,57); pasifler −0,08…−0,10. Bu işlem yapılabilir bir kıyas değil, yalnız ayrıştırma.
- Sonuç: geriye dönük tanıya göre RV'nin düşüş azaltması ortalama ağırlık düzeyiyle tek başına açıklanmıyor; ama ön tanımlı kesişim ölçütünü geçmiyor ve getiri üstünlüğü ilk yarıya (2018, 2020) dayanıyor. Görülmemiş veri yok (aynı 2016-25 yeniden kullanıldı). Canlıya bağlanmadı.

### RV zamanlama katkısı birkaç güne mi dayanıyor? (risk21aa tekrarı, denetim/zamanlama_kirilganlik_kontrol.py → sonuc/zamanlama_kirilganlik.txt)
Geriye dönük tanı: gerçekleşmiş ağırlık ve emirler sabit, yeni işlem yok. Zamanlama = 252×100×Cov(w(t−1), r(t)); w(t−1) t−1 kapanışındaki gerçekleşen ağırlık, r(t) t−1→t SPY getirisi; her silmeden sonra kalan çiftlerde yeniden merkezlenir. Üçüncü taraf betiğiyle tüm sayılar 5 haneye kadar aynı.
- 2016-25 medyan: tam +0,816 puan/yıl; en kötü 10 getiri silinince −1,444 (0/20 artı); en iyi 10 silinince +3,296; ikisi birlikte +1,035 (20/20 artı).
- Her bitişik 20 getiri tek tek silinince en düşük değer 20 başlangıcın hepsinde 25 Şubat–23 Mart 2020 bloğu: −0,549 (0/20 artı). İşaret çeviren blok sayısı medyan 7 (2-10).
- RV − yıllık birikimli log servet farkı ×100: tam +3,08; 2020 bloğu hariç −11,95 (0/20); iki kuyruk hariç +2,55.
- Ayrı 500 $: 2016-20 tam +1,03, blok hariç −1,81 (aynı 2020 bloğu), işaret çeviren 16 blok. 2021-25 tam +0,57, iki kuyruk hariç +0,07, en kötü blok 10 Mart–4 Nisan 2025 hariç −0,44, işaret çeviren 37 blok; servet farkı tam −2,85.
- Ölçüt (kuyruklar birlikte silinince VE en kötü blok silinince > 0, ≥15/20): 0/20, üç dönemde de GEÇMEDİ.
- Sonuç: RV'nin zamanlama katkısı geniş tabanlı değil; esasen 2020 çöküşündeki tek 20 seanslık bloğa dayanıyor. Canlıya bağlanmadı.

### Alarmlar zirveden mi, ihlalden mi önce? (risk21ab tekrarı, denetim/olay_zamani_kontrol.py → sonuc/olay_zamani.txt)
Olay (üçüncü taraf tanımı, eski 22 dip kümesinden farklı): kapanış ≤ önceki 20 kapanışın en yükseği × 0,95, önceki 20 günde bu koşul yok, zirve sırası ≥ 20 → 2016-25'te 19 olay. Kural: ilk alarm (R eşik). Olay tarihlerini ve yarım pozisyon sürelerini ayrı kodla (döngüyle) ürettim; üçüncü taraf betiğiyle tüm sayılar aynı. (Onun betiği pandas 3'te `flags &= down[j:]` satırında salt-okunur dizi hatası veriyor; yerelde `flags = flags & down[j:]` ile çalıştırıldı.)
- Zirve kapanışında / ihlalden önceki kapanışta yarım olunan olay (19'dan, medyan): RV 3/4, VIX 5/9, vade 5/11, kredi 5/9, genişlik 5/9; takvim VIX 2/2. Yarım gün oranı RV %27,17, VIX %39,02, vade %41,16.
- Kredi ve VIX ağırlık yolları 20/20 başlangıçta aynı (bayrak günleri 8 gün farklı ama blok yapısını değiştirmiyor).
- RV 2020: 19 Şubat zirvesinde tam; 21 Şubat bayrağıyla 24 Şubat kapanışında yarıma iniyor, 25 Şubat ihlalinden önce. Diğer zirvede-yarım olaylar 2022-01, 2022-03, 2022-11.
- RV erken kapsama (zirvede yarım ≥ olayların yarısı): 0/20, GEÇMEDİ.
- Tepki kuralı (RV alarmı yalnız o gün %5 ihlal varken): 1.927,19 $ / −%23,39 (RV 1.862,37 / −%19,39). RV'ye karşı son 19/20, düşüş 0/20; takvim VIX'e karşı 17/20 ikisi birden; ortak 0/20, GEÇMEDİ.

### Vade alarmının ihlal öncesi kapsaması kaydırmaya karşı (risk21ac tekrarı, denetim/kaydirma_kapsama_kontrol.py → sonuc/kaydirma_kapsama.txt)
Tanımlayıcı; işlem yok. İlk alarm yarım pozisyon yolu sabit, olay yeri = ihlal − 2; sayım her kaydırmada yeniden; fark = özellik − VIX aynı kaydırmada. Üçüncü taraf betiğiyle tüm sayılar aynı. (risk21ab'nin d302c0d7 düzeltmesi pandas 3.0.5'te yamasız çalıştı, çıktı önceki çıktıyla aynı.)
- Dairesel (19 olay): vade 11, kaydırma ortalaması 7,82, %95 dilim 11, ≥11 payı %9,13; vade−VIX +2, ortalama +0,455, %95 dilim +2, pay %13,49.
- Yerel ±63 seans (18 iç olay): vade 10, ortalama 8,055, %95 dilim 13, pay %34,65; fark +2, %95 dilim +2, pay %7,09.
- Ölçüt (düzey ve fark iki tasarımda %95 diliminden kesin büyük, ≥15/20): 0/20, GEÇMEDİ. VIX, RV, kredi, genişlik de hiçbir başlangıçta geçmiyor.
- Sonuç: vadenin VIX'ten 2 olay fazla kapsaması rastgele zaman kaydırmasıyla sık görülen düzeyde.

### Göreli örtük oynaklık var olan düşüşün yankısı mı? (risk21ad tekrarı, denetim/dusus_ekli_kontrol.py → sonuc/dusus_ekli.txt)
Baz: log VIX + dd, dd = log(SPY / bugünü de içeren son 20 kapanışın en yükseği) (2016-25'te 617 gün dd = 0). Baza vade, kredi, genişlik ayrı ayrı eklendi; eğitim, R eşik ve ilk alarm öncekilerle aynı. Üçüncü taraf betiği (günlük durumlu hesap500 aynası ile, 80 defter eşleşmesi) ve bizim kod aynı sayıları verdi.
- Brier / ECE10: baz 0,125738 / 0,020146; VIX 0,126406 / 0,026391; RV 0,126472 / 0,038421; baz+vade 0,127156 / 0,031061; baz+kredi 0,125720 / 0,021812; baz+genişlik 0,126181 / 0,021538.
- Izgara (her 20. gün, 20 ayrık ızgara) Brier'da üç kıyasın (VIX, RV, baz) hepsinden düşük: vade 3/20, kredi 8/20, genişlik 1/20. Günlük Brier+ECE ölçütü üçünde de tutmuyor.
- 500 $ medyan: baz 1.385,22 / −%17,20; baz+vade 1.388,29 / −%17,61; baz+kredi 1.336,04 / −%17,20; baz+genişlik 1.323,96 / −%19,72; RV 1.862,37 / −%19,39. Üç kıyasa karşı ortak 0/20 (üç aday da); baz+vade baza karşı son bakiyede 15/20 ama düşüşte 0/20.
- Tanımlayıcı: vadenin bazdan Brier farkı zirveye %2 yakın günlerde +0,000196, daha aşağıda +0,004475 (vade düşüş derinleştikçe daha kötü).
- Sonradan tanı: baz, VIX ve RV'nin ikisini 12/20 ızgarada geçiyor; bu ölçüt önceden yazılmadı, kanıt sayılmaz.
- Sonuç: üç ekleme de GEÇMEDİ; vadenin VIX'e kattığı bilgi büyük ölçüde var olan düşüşte.

### Kayıp tek günde mi, yayılarak mı geldi? (risk21ae tekrarı, denetim/pay_esleme_kontrol.py → sonuc/pay_esleme.txt)
pay = son 20 kapanıştaki en son zirveden beri en büyük günlük negatif log hareketin negatif hareketler toplamına oranı (zirvede 0,5). Eşleme geriye dönük tanıdır, işlemde kullanılmaz: baskın (pay > 0,5) ile yaygın (≤ 0,5) günler aynı yıl, derinlik farkı ≤ 25 bp, VIX farkı ≤ 1, ≥ 20 seans arayla, açgözlü, gün tekrarı yok. Üçüncü taraf betiği (40 defter eşleşmesi) ve bizim kod aynı sayıları verdi.
- Üçüncü taraf tanımı: 292 çift; sonraki 20 seansta %5 ihlali baskın 25, yaygın 47 (+7,53 puan); yıl çıkınca +5,24 … +9,02; 22 farkın 20'si 2022, 2023, 2025'ten. Çiftlerde zirveden geçen süre ortalama 7,5 seans farklı.
- Süre eşit (ek): 42 çift, 1'e karşı 5 (+9,52). Süre farkı ≤ 2: 111 çift, 4'e karşı 20 (+14,41; yıl çıkınca +11,65 … +16,84). Yani fark süre eşlenince kaybolmuyor.
- Ufku örtüşmeyen alt örnek (seçilen tüm günler, çift içi dahil, sıralı aralıkta ≥ 22 seans; ilk sürümde çift içi aralık denetlenmiyordu, 2016'da iki çift 20-21 seans arayla örtüşüyordu, düzeltildi): üçüncü taraf tanımı 28 çift, 3'e karşı 4 (+3,57); süre eşit 15 çift, 0'a karşı 2; süre ≤ 2 22 çift, 2'ye karşı 3. Bağımsız örnek çok küçük, fark ayırt edilemiyor.
- Model (baz + pay): Brier / ECE10 0,125211 / 0,026141 (baz 0,125738 / 0,020146; ECE kötüleşiyor), ızgara 7/20, 500 $ 1.348,54 / −%17,43 (baz 1.385,22 / −%17,20); ortak 0/20, GEÇMEDİ.
- Sonuç: örtüşen çiftlerde yaygın kayıp sonrası ihlal daha sık görünüyor ve süre eşlemesi bunu silmiyor; ama bağımsız alt örnekte yalnız 5-7 ihlal var ve model ölçütleri geçmiyor. Kanıt sayılmaz; yeni veride sınanacak bir hipotez olarak not edildi.

### Zirveden geçen süre modele eklenince (risk21af tekrarı, denetim/sure_model_kontrol.py → sonuc/sure_model.txt)
süre = son 20 kapanışın en son zirvesinden bu yana seans. Modeller: süre (log VIX + dd + süre), süre+pay (+ pay). Üçüncü taraf betiği (80 defter eşleşmesi) ve bizim kod aynı sayıları verdi.
- Brier / ECE10: süre 0,125991 / 0,024531; süre+pay 0,125469 / 0,027962 (baz 0,125738 / 0,020146). Süre+pay süreden 8/10 yılda düşük Brier (2016, 2022 hariç), ama ECE kötü; ızgara süre 2/20, süre+pay 6/20.
- 500 $ medyan: süre 1.419,11 / −%17,19 (61 emir); süre+pay 1.358,79 / −%17,57 (57 emir); baz 1.385,22 / −%17,20 (69 emir). Ortak ölçüt ikisinde de 0/20 (RV'ye karşı son bakiyede 0/20), GEÇMEDİ.
- Masraf ayrıştırması (aynı ağırlık yolları, süre − baz, medyan ve artı başlangıç): masrafsız −1,515 $ (0/20); yalnız 1,50 $ sabit ücret +27,06 $ (19/20); yalnız %0,1 oransal masraf +4,925 $ (18/20); ikisi birlikte +32,48 $ (19/20). Toplam masraf etkisi +33,99 $ (masrafsıza göre sabit ücret tek başına +28,6, oransal masraf tek başına +6,4; bileşik oldukları için toplanmaz). Süre modeli 8 daha az emir veriyor; masrafsız defterde zamanlama katkısı yok, hatta hafif eksi. Süre+pay − baz: masrafsız −80,51, sabit −35,87, oransal −68,61, ikisi −25,45.
- Sonuç: süre eklemesi tahmin ya da zamanlama getirmiyor; görülen bakiye farkı toplam masraf etkisinden (çoğu sabit ücretten, oransal masraftan da 18/20 artı).

### RV − VIX farkı yıl içi zamanlamadan mı? (risk21ag tekrarı, denetim/yil_ici_kontrol.py → sonuc/yil_ici.txt)
SONRADAN YAPILMIŞ TANI: aynı 2016-25 verisi, yeni kural seçimi yok; yıl ortalamalarına göre ayrıştırma geriye dönüktür. Masrafsız defterde w(t−1)·r(t) kovaryansı (puan/yıl) yıl içi ve yıllar arası parçalara ayrıldı. Üçüncü taraf betiği (120 masraflı yol defterle eşleşti) ve bizim kod aynı sayıları verdi.
- RV: toplam +0,816 = yıl içi −0,355 + yıllar arası +1,169. VIX: toplam −0,876 = yıl içi −1,689 + yıllar arası +0,819.
- RV − VIX yıl içi farkı +1,462 puan (7/10 yıl artı); en etkili yıl çıkınca medyan +1,023. Başlangıç başına en küçük farkların (20 sonuç) aralığı 0,848 … 1,023; en küçük fark 12 başlangıçta 2016, 8 başlangıçta 2018 çıkınca oluşuyor. Yılların teker teker çıkarıldığı tüm 200 sonucun aralığı 0,848 … 1,937. Brüt son bakiye farkı +455,74 $, net +567,99 $ (VIX'in fazla emirlerinden kaçınılan masraf +113,82 $). Ölçüt 20/20.
- Ağırlık düzeyi (ek): ort. brüt ağırlık RV %86,21, VIX %80,32. RV hedefleri her başlangıçta VIX'in ortalama hedefine ölçeklenince (ort. %80,77): yıl içi fark +1,436, en etkili yıl çıkınca medyan +0,981 (en küçük farklar 0,857 … 0,984; tüm 200 sonuç 0,857 … 1,876), brüt fark +301,05 $, net +420,49 $; ölçüt yine 20/20. Yani brüt farkın ~155 $'ı (~%34) daha yüksek ortalama ağırlıktan; yıl içi zamanlama farkı düzeyden bağımsız.
- Yorum: RV, VIX'ten açıkça daha iyi zamanlıyor (VIX'in yıl içi zamanlaması belirgin eksi). Ama RV'nin kendi yıl içi katkısı ocakta başlayan ölçüm yılında eksi (−0,355); işaret takvime bağlı (aşağıdaki bölüm) ve risk21aa'da toplam katkının 2020 bloğuna dayandığı görülmüştü; RV al-tut'u geçmiyor. Bu tanı yeni bir kural önermiyor.

### Yıl içi katkının işareti takvime bağlı mı? (risk21ah tekrarı, denetim/takvim_bolme_kontrol.py → sonuc/takvim_bolme.txt)
SONRADAN TANI: işlemler aynı, yalnız ölçüm yılının sınırı kayıyor. Üçüncü taraf betiği ve bizim kod aynı sayıları verdi.
- Ay bölmesi (RV yıl içi, 20 başlangıç medyanı): ocak −0,355, şubat +0,038, mart +0,250, nisan +0,431 … aralık +0,184; yalnız ocakta eksi (1/12).
- Uç bloklar = ilk ve son gözlem blokları (uzunluğu başlangıca göre değişir; ilk ölçülen getiri başlangıca göre 6 Ocak – 3 Şubat 2016 arasında). Uç bloklar çıkınca RV 12/12 ayda artı (ocakta +0,025). Uç blok uzunlukları (seans, 20 başlangıçta en az–en çok; ilk / son):

| ay | oca | şub | mar | nis | may | haz | tem | ağu | eyl | eki | kas | ara |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ilk | 231–250 | 1–253 | 18–37 | 40–59 | 61–80 | 82–101 | 104–123 | 124–143 | 147–166 | 168–187 | 189–208 | 210–229 |
| son | 250 | 230 | 211 | 190 | 169 | 148 | 128 | 106 | 85 | 64 | 41 | 22 |

- 252 seans kaydırması: RV medyanı 40/252'de eksi (−0,301 … +0,435); uç bloklar çıkınca 13/252 eksi.
- RV − VIX en etkili blok çıkınca: her ayda ve her seans kaydırmasında 20/20 artı; medyan ay bölmesinde +1,023 … +1,535, seans bölmesinde +1,027 … +1,464.
- Sonuç: RV'nin kendi yıl içi katkısının işareti ölçüm takvimine bağlı, küçük ve sıfıra yakın; RV'nin VIX'ten iyi zamanlaması ise bölmeye duyarlı değil. Bu, RV'yi canlı kural yapmaz (al-tut'u geçmiyor, çoklu deneme).

### Yavaş RV kuralı: 63 seansta bir geçmiş hedef ortalamasına dengele (risk21ai tekrarı, denetim/yavas_kural_kontrol.py → sonuc/yavas_kural.txt)
Kural: ilk alarm hedefleri (1 / 0,5) 2013'ten kesintisiz (sıcak) hesaplanır; Zj gün 0, 63, 126 … kapanışında hedef = önceki 252 seansın ortalaması (karar günü hariç), emir ertesi kapanışta; aynı hedefte de dengelenir, brüt ≤ ücret ise atlanır. Üçüncü taraf betiği ve bizim kod aynı sayıları verdi; yavaş defter hesap500 sabit ve yuvarlamalarıyla yazılmış ayrı döngüyle 20/20 aynı son bakiye ve emir sayısı.
- Medyan: yavaş 1.579,56 $ / −%31,45 / Sharpe0 0,826 / ort. ağırlık %86,07 / 38 emir; RV 1.862,37 / −%19,39 / 1,090 / %86,21 / 33; sıcak RV 1.851,35 / −%19,39; al-tut 2.101,29 / −%33,72.
- Yavaş − RV: üç ölçütte 0/20; net −273,57 $, masrafsız −284,30 $ (sıcak RV'ye karşı da 0/20).
- Hiza duyarlılığı: ortalama karar gününü de içerirse 1.579,41 / −%31,52; sonuç aynı.
- Sonuç: GEÇMEDİ. Aynı ortalama ağırlığı yavaşça taşımak RV'nin düşüş korumasının büyük kısmını kaybettiriyor (−%31,45 vs −%19,39), ama yavaş aday düşüşte al-tuttan hâlâ 20/20 daha hafif (−%31,45 vs −%33,72). Üçüncü taraf betiğine göre VIX'e karşı net bakiyede 20/20 önde, düşüş ve Sharpe0'da 0/20. Bu testte 252 seanslık ortalama ile 63 seanslık dengeleme birlikte değiştiği için günlük tepkinin zorunlu olup olmadığı buradan ayrıştırılamaz.

### Zirve → dip → eski zirve döngüleri (risk21aj tekrarı, denetim/dongu_kontrol.py → sonuc/dongu.txt)
SONRADAN SEÇİLMİŞ TARİH, TANI: döngüler sonuç bilinerek seçildi, kurala bilgi girmez. Döngü: ardışık iki tüm zaman kapanış zirvesi arasında en düşük kapanış zirvenin ≤ %90'ı. 2016-25'te beş tamamlanmış döngü: 2018-01-26 → 02-08 → 08-06 (−%10,10); 2018-09-20 → 12-24 → 2019-04-12 (−%19,35); 2020-02-19 → 03-23 → 08-10 (−%33,72); 2022-01-03 → 10-12 → 2023-12-13 (−%24,50); 2025-02-19 → 04-08 → 06-26 (−%18,76). Üçüncü taraf betiği ve bizim kod aynı sayıları verdi.
- RV − al-tut (eşli medyan, puan; dipte / toparlanmada / tam döngüde): 2018-01 +3,99 / −3,61 / +1,06; 2018-09 +6,40 / −9,27 / −0,11; 2020 +14,32 / −24,42 / +1,97; 2022 +7,51 / −5,78 / +5,28; 2025 +5,97 / −10,89 / −2,12.
- 2020 çıkınca: RV dipte 4/4, tam döngüde 2/4 önde; çoğunluk ölçütü GEÇMEDİ. VIX de 4/4 ve 2/4.
- Yorum: kural her büyük düşüşte kaybı azaltıyor, ama toparlanmanın bir kısmını kaçırıyor; tam döngü kazancı döngüye bağlı (2025'te dipte +5,97, tam döngüde −2,12).

### Döngü içi / dışı ayrıştırma, iki pasif taban (risk21ak tekrarı, denetim/dongu_disi_kontrol.py → sonuc/dongu_disi.txt)
SONRADAN SEÇİLMİŞ TARİH, TANI. Tabanlar 2013-15'te dondurulmuş %88,9257 SPY ağırlığıyla: yıllık dengeleme (her yılın ilk seansı) ve ilk alımdan sonra dokunmadan tutma. Son değer medyanları: RV 1862,37 $, yıllık 1800,185, sabit-tut 1923,785, al-tut 2101,285, VIX 1292,155 $ (100 defter, üçüncü tarafla aynı).
- 2020 çıkınca RV iki tabanı birden dipte 4/4, dönüşte 2/4 geçiyor; ≥3/4 ölçütü GEÇMEDİ.
- Göreli servet (beş döngü, 969 günlük getiri; çarpan oranı, toplanmaz): al-tuta karşı döngü içinde +%6,01, dışında −%16,72; yıllığa karşı +%6,09 / −%2,81; sabit-tuta karşı +%6,13 / −%9,11.
- Sınır: getiri r(i) = gün i kapanışından i+1'e. Zirve gününe gelen getiri dışarıda, zirveden sonraki ilk getiri ve dönüş gününe gelen getiri içeride. Sonraki zirve kendi döngüsünü başlatır. Emir masrafı uygulandığı kapanışa gelen getiriye yazılır. 20 başlangıçta RV ve VIX emirlerinin hiçbiri zirve ya da dönüş gününe veya ertesi güne düşmüyor. Sınır bir gün kaydırılınca sonuç aynı (al-tuta karşı +%5,99 / −%16,70).
- Yorum: RV'nin kazancı düşüşlerde, kaybı döngü dışındaki yükselişlerde. Yıllık taban ile RV'nin yalnız başlangıç hedefi aynı; gerçekleşen medyan ağırlıklar farklı (RV %86,21, yıllık %89,54). Bu yüzden döngü dışı kaybın ne kadarının ağırlık farkından, ne kadarının zamanlama ya da masraftan geldiği bu testle AYRIŞTIRILAMIYOR.

### Döngü dışı farkın bileşenleri (risk21al tekrarı, denetim/dongu_disi_bilesen_kontrol.py → sonuc/dongu_disi_bilesen.txt)
SONRADAN SEÇİLMİŞ TARİH, TANI. Decimal defter yeniden oynatıldı (100 defterin günlük bakiyesi eski defterle tam aynı). Günlük log getiri tam olarak log(1 + x·y) + yuvarlama + masraf diye ayrılıyor. Burada x, gün t kapanışında emirden sonra tutulan ağırlık; y, t → t+1 SPY getirisi. Kapanış emrinin ücreti ve kuruş yuvarlaması o kapanışa gelen getiriye yazılıyor. Döngü dışı log toplamı ağırlık düzeyi (x̄·Σy), zamanlama (Σ(x−x̄)y), bileşik etki, masraf ve yuvarlama diye ayrılıyor. Fark her yolda expm1(fark)/fark ile yüzdeye çevriliyor; bileşenlerin toplamı farka eşit kalıyor. Sayılar puan, 20 başlangıç ortalaması; üçüncü tarafla aynı.
- RV − al-tut: ağırlık −9,40, zamanlama −5,02, bileşik +0,58, masraf −2,50, yuvarlama −0,001; toplam −16,34 (medyan −16,72). Döngü dışında ağırlık farkı −7,04 puan. Ağırlık bileşeni farkın yarısından fazlası: 20/20.
- RV − yıllık: ağırlık +4,20, zamanlama −4,90, bileşik −0,19, masraf −1,57; toplam −2,46. Döngü dışında RV'nin ağırlığı yıllıktan +2,91 puan YÜKSEK, yani ağırlık baskın 0/20. Yıllığa karşı döngü dışı kayıp zamanlama ve masraftan geliyor.
- RV − sabit-tut: ağırlık −0,98, zamanlama −5,25, masraf −2,62; toplam −8,73.
- Yorum: al-tuta karşı döngü dışı kaybın yarıdan fazlası düşük ağırlıktan. Pasif tabanlara karşı ise kaybın çoğu zamanlamadan: döngü dışında RV'nin ağırlığı, SPY'nin daha çok yükseldiği günlerde daha düşük. Bu yalnız bir tanıdır; kurala bilgi girmez.

### Yalnız ilk alarm bloğu (risk21am tekrarı, denetim/ilk_blok_kontrol.py → sonuc/ilk_blok.txt)
Kural: takvim aynı. Bayrak günü 20 seanslık blok açılıyor, blok içindeki bayraklar süreyi uzatmıyor. Bir blok, önceki blok biter bitmez ertesi gün açılıyorsa (kesintisiz yenileme) tam SPY tutuluyor. Arada bayraksız en az bir karar günü varsa sonraki blok yeniden ilk alarm sayılıyor. İlk alarm tarihleri RV ile aynı; 20 başlangıcın hepsinde denetlendi. Sayılar 20 başlangıcın medyanı; üçüncü tarafla aynı.
- 2016-25: yeni kural 2340,17 $ / −%22,20 / Sharpe0 1,069; RV 1862,37 / −19,39 / 1,090; al-tut 2101,285 / −33,72 / 0,896. Ortalama ağırlık %86,21'den %93,58'e çıkıyor.
  RV'ye karşı son değerde 20/20 önde, düşüşte 0/20, Sharpe0'da 0/20; ortak 0/20 → GEÇMEDİ.
  Tam blok medyanı: 16 ilk, 18 yenileme. Yenileme bloklarının 12'si artı; SPY blok getirisi medyanı ilkte +%1,20, yenilemede +%2,29.
- 2016-20, sıfırdan: yeni 1244,585 $ / −19,60 / 1,277; RV 1029,695 / −19,39 / 1,228. Sharpe0 20/20 önde, düşüş 0/20, ortak 0/20.
- 2021-25, sıfırdan: yeni 898,12 $ / −22,55 / 0,818; RV 867,225 / −19,44 / 0,903; al-tut 958,115 / −24,50 / 0,852.
- Ağırlığı eşlenmiş kıyas (SONRADAN TANI, hedef kuralın kendi ortalamasından): yeni kuralın ortalama karar ağırlığı sabit hedef yapıldı.
  - 2016-25: eş-yıllık 1913,87 $ / −31,64 (gerçekleşen ağırlık %93,95), eş-tut 1998,665 / −32,56. Yeni kural ikisine de 20/20 önde (+420 $ / +337 $), düşüşü de daha sığ.
  - 2016-20: yeni kural eş-yıllığa karşı +215 $, 20/20.
  - 2021-25: yeni kural eş-yıllığa karşı −13,9 $ (0/20), eş-tuta karşı −26,8 $ (0/20); düşüşte 20/20 daha sığ.
- Yorum: bakiye artışı RV'ye göre çoğunlukla ağırlığın yükselmesinden. Aynı ağırlıktaki pasif karışıma karşı üstünlük yalnız 2016-20'de var (2020 çöküşü); 2021-25'te yok.

### İlk blok kuralı başka fonlarda (risk21an tekrarı, denetim/fon_aktarim_kontrol.py → sonuc/fon_aktarim.txt)
UYARI: RSP ve IWM, SPY ile yüksek bağıntılı. 2016-25 dönemi daha önce defalarca kullanıldı. Bu yüzden bu sınama bağımsız bir kanıt değildir.
Kurulum:
- Her fon kendi RV alarmını kullanıyor: log 20 günlük oynaklık, önceki 252 günün 0,8 yüzdeliğinde ya da üstünde. SPY'de bu bayrak model bayrağıyla 3270 günün hepsinde aynı.
- Her alt dönem 500 $ ile sıfırdan başlıyor; alarm takvimi alt dönemin ilk bayrağından yeniden kuruluyor.
- Yıllık taban: 2013-15'te o fonun ilk blok kuralının ortalama karar ağırlığı. Bu ağırlık SPY'de %91,58, RSP'de %90,45, IWM'de %86,74.
Sonuçlar, 2016-25 (20 başlangıç medyanı; gerçekleşen ağırlık parantezde; üçüncü tarafla aynı):
- SPY: yeni 2340,17 $ / −22,20 (%93,58); RV 1862,37 / −19,39 (%86,21); al-tut 2101,285; yıllık 1864,78 / −30,98 (%92,02).
- RSP: yeni 1563,255 / −33,39 (%92,79); RV 1279,64 / −20,15 (%85,41); al-tut 1591,49 / −39,04; yıllık 1419,04 / −35,39 (%90,86).
- IWM: yeni 1290,675 / −33,93 (%92,78); RV 1047,79 / −30,65 (%85,96); al-tut 1375,64 / −41,13; yıllık 1205,56 / −35,88 (%87,07).
Değerlendirme:
- Kendi RV'sine karşı ortak ölçüt her üç fonda 0/20 → GEÇMEDİ. Son değer 20/20 önde, ama düşüş 0/20.
- Al-tutu son değerde geçme: SPY 20/20, RSP 8/20, IWM 0/20.
- Yıllık tabanı üç fonda da üç ölçütte 20/20 geçiyor. Ama gerçekleşen ağırlıklar farklı, kıyas ağırlık eşlemeli değil.
Alt dönemler:
- 2016-20: IWM'de kendi RV'sine karşı 20/20 geçiyor (tek çöküş dönemi); SPY ve RSP'de 0/20.
- 2021-25: al-tut üç fonda da 20/20 başlangıçta önde (SPY 958,115 vs 898,12; RSP 787,43 vs 763,83; IWM 616,635 vs 501,505).

### SPY alarmıyla RSP/IWM (risk21ao tekrarı, denetim/ortak_alarm_kontrol.py → sonuc/ortak_alarm.txt)
UYARI: SONRADAN TANI. Fonlar SPY ile yüksek bağıntılı. 2016-25 dönemi en az 46 sorudan sonra yeniden kullanıldı. Bağımsız sınama değildir.
Kurulum:
- Kural yalnız ilk blok. Alarm SPY'nin RV bayrağından geliyor; işlem fonun kendi fiyatıyla, ertesi kapanışta.
- Takvim hizası: 2015-25'te yalnız birinde olan gün 0. Fon fiyatının değişmediği günler: RSP'de 10, IWM'de 5; hiçbiri SPY'nin değişmediği günle çakışmıyor.
- SPY alarmlı yarım günlerin fonun kendi alarmıyla örtüşen payı (medyan): RSP %69, IWM %64.
Sonuçlar, 20 başlangıç medyanı (gerçekleşen ağırlık parantezde; üçüncü tarafla aynı):
- 2016-25, RSP: SPY alarmlı 1844,175 $ / −21,91 (%93,58); kendi ilk 1563,255 / −33,39 (%92,79); al-tut 1591,49.
  - Ağırlığı eşlenmiş: eş-yıllık 1466,865 / −36,60 (%93,89), eş-tut 1521,48.
  - Hepsine üç ölçütte 20/20 önde; kendi RV'sine karşı düşüş 0/20.
- 2016-25, IWM: SPY alarmlı 1723,91 / −31,12 (%93,56); kendi ilk 1290,675 / −33,93; al-tut 1375,64; eş-yıllık 1281,585 / −38,72 (%93,77).
  - Aynı şekilde 20/20; kendi RV'sine karşı düşüş 0/20.
- Üçüncü tarafın ölçütü (iki fonda kendi ilk blokuna karşı ≥15/20) 2016-25'te TUTUYOR: 20/20 ve 20/20.
Alt dönemler, alt dönem farkı:
- 2016-20: RSP 20/20 önde. IWM'de kendi ilke karşı son değer ve Sharpe 20/20, düşüş 0/20 (−26,41 vs −26,29).
- 2021-25, RSP: SPY alarmlı 721,09 $; kendi ilk 763,83 $ ile 0/20; al-tut 787,43 $; eş-yıllık 756,96 $ ile 0/20.
- 2021-25, IWM: SPY alarmlı 598,335 $; kendi ilke 20/20; al-tut 616,635 $; eş-yıllık 602,11 $ ile 1/20.
- Bütün dönemdeki üstünlük 2016-20'den, yani 2020 çöküşünden geliyor. 2021-25'te SPY alarmı aynı ağırlıktaki pasif karışımı iki fonda da geçmiyor.
- Yorum: ölçüt tuttu, ama dayandığı tek olay 2020. Görülmemiş veri yok ve aday sayısı 47. Bu yüzden kural önerilmez; yalnız yeni veriyle yeniden sınanabilir.

### Tek blok atlama stresi (risk21ap tekrarı, denetim/blok_atlama_kontrol.py → sonuc/blok_atlama.txt)
SONRADAN SEÇİLMİŞ STRES, TANI. Bağıntılı fonlar ve aynı dönem; işlem kuralı değildir.
Yöntem:
- SPY alarmlı ilk blok kuralında her yarım blok tek tek atlandı: o bloğun 20 karar günü tam ağırlık, takvim ve sonraki bloklar aynı, adet ve ücretler yeniden hesaplandı. Fon başına 321 yol.
- En etkili blok iki ayrı yolla seçildi: atlanınca son değeri en çok düşüren blok, ve blok süresince fonun en çok düştüğü blok. İki yol da 20/20 başlangıçta aynı bloğu buldu: 24 Şub – 23 Mar 2020 (işlem günleri).
- En kötü yol hesap500 formülüyle son nakit ve emir sayısında 20/20 aynı.
Sonuçlar (al-tuta göre son değer, medyan; üçüncü tarafla aynı):
- RSP: +%15,45 (20/20) iken bu blok atlanınca −%10,44 (0/20). Son değer 1430,69 $, DD −%39,04 (al-tutla aynı).
- IWM: +%24,40 (20/20) iken −%5,33 (0/20). Son değer 1312,08 $, DD −%42,47.
- Ölçüt (en kötü atlamada bile ≥15/20) iki fonda da GEÇMEDİ.
- Yorum: SPY alarmlı kuralın fonlardaki bütün üstünlüğü tek bir yarım bloğa, 2020 çöküşünün ilk ayına dayanıyor.

### Kademeli ilk blok ağırlığı (risk21aq tekrarı, denetim/kademeli_blok_kontrol.py → sonuc/kademeli_blok.txt)
SONRADAN TANI. Fonlar bağıntılı, dönem aynı.
Kural: ilk alarm gününde blok ağırlığı = min(1, (önceki 252 günde RV20'si daha yüksek gün sayısı + 0,5) / 51); alarm SPY'den.
- 2020-02-21 ağırlığı %85,29. 2016-25'te 34 ayrı ilk alarm günü var; ağırlıklar %34,3 ile %99,0 arasında, medyan %65,7. Yani sıralar düzgün dağılmıyor.
Sonuçlar, 20 başlangıç medyanı; son $ / DD / gerçekleşen ağırlık; üçüncü tarafla aynı. 120 normal defter hesap500 formülüyle aynı.
- RSP:
  - Kademeli 1659,48 / −34,19 / %97,15; sabit %50 1844,175 / −21,91 / %93,58; al-tut 1591,49.
  - En kötü tek blok atlamada kademeli 1534,115, sabit 1430,69.
- IWM:
  - Kademeli 1490,72 / −36,61; sabit 1723,91 / −31,12; al-tut 1375,64.
  - En kötü atlamada kademeli 1369,04, sabit 1312,08.
- Ölçüt GEÇMEDİ, iki fonda da 0/20. Kademeli atlama sabitin atlamasını 20/20 geçiyor, al-tutu RSP'de 0/20, IWM'de 9/20 geçiyor. Kademeli düşüş sabitten her başlangıçta daha derin.
- Ağırlığı eşlenmiş kıyas (tanı): ortalama karar ağırlığı aynı olan sabit karışım (eş-yıllık, gerçekleşen ağırlık %97,27 / %97,21). Kademeli kural bu karışımı RSP'de +129,78 $, IWM'de +162,86 $ farkla, üç ölçütte 20/20 geçiyor. Bu üstünlük de 2020 bloğunu içeriyor.

### Sıralı 10+10 ilk blok (risk21ar tekrarı, denetim/sirali_blok_kontrol.py → sonuc/sirali_blok.txt)
SONRADAN TANI. Fonlar bağıntılı, dönem aynı.
Kural: ilk alarm günündeki SPY RV20'si, önceki ilk alarm günleriyle sıralanıyor (2013-15'te 7 gün, sonra her yeni alarm ekleniyor). İlk 10 karar günü ağırlık a, sonraki 10 gün 1 − a. Planlı ağırlık sabit %50'yle aynı.
- 2020-02-21'de a = 0,7308, sonraki 10 gün 0,2692.
Sonuçlar, 20 başlangıç medyanı (son $ / DD); üçüncü tarafla aynı:
- RSP: sıralı 1946,655 / −22,10; sabit 1844,175 / −21,91; 11. günde dengeleyen sabit 1786,12; en kötü atlama 1510,06; al-tut 1591,49.
- IWM: sıralı 1787,61 / −31,54; sabit 1723,91 / −31,12; en kötü atlama 1368,575; al-tut 1375,64.
- Gerçekleşen ağırlık farkı 0,04 puandan az.
- Sabite karşı: son değer 20/20 ve 19/20, Sharpe0 20/20 ve 17/20, düşüş 0/20, atlamada al-tutu geçme 1/20 ve 12/20.
- Ortak ölçüt iki fonda da 0/20 → GEÇMEDİ.
Kuruş sınırı:
- 8 alımda ayrı ayrı yuvarlanan brüt ve ücret toplamı nakdi 1 kuruş aşıyordu. Defterde adet artık en büyük uygun adede iniyor.
- Olaylar (29 Ara'da düzeltildi; önceki eşleme yanlıştı):
  - RSP, başlangıç 18, 2018-10-12 bloğu atlanmış yol: 2022-12-12'de 36,53 $ nakit, adet 0,255868 → 0,255867 (35,00 + 1,54 = 36,54 → 34,99 + 1,53).
  - IWM, başlangıç 18, normal sıralı yol: 2022-11-01'de 96,59 $ nakit, adet 0,543463 → 0,543462 (95,00 + 1,60 = 96,60 → 94,99 + 1,59 = 96,58).
  - Aynı IWM olayı altı atlama yolunda da var (atlanan bloklar 2022-11-10, 2024-04-30, 2024-07-24, 2024-11-07, 2024-12-27, 2025-03-05).
- Üçüncü tarafın küçültmesi farklı: adetten tavana yuvarlanmış 0,01/fiyat kadar düşüyor (IWM'de 0,543405; 94,98 + 1,59 = 96,57, 2 kuruş artıyor). Bizimki koşulu sağlayan en büyük adedi seçiyor, hedefe en yakın olan bu. Üçüncü tarafın bildirdiğine göre son değer, emir ve ücret iki yöntemde aynı (IWM j=18: 1739,52 $, 52 emir, 108,33 $), ara bakiyeler kuruş düzeyinde farklı; bunu ayrıca denetlemedim.
- 160 normal defterin hepsi hesap500_genel ile aynı.

### Sıra bilgisi mi, geç koruma mı? (risk21as tekrarı, denetim/sira_kaydirma_kontrol.py → sonuc/sira_kaydirma.txt)
SONRADAN TANI, p DEĞERİ YOK. Kaydırmalar gelecekteki blokların ağırlığını kullanıyor, işlem yapılabilir aday değil. Başlangıçlar bağımlı, ayrı blok sayısı az (15-16). Fonlar bağıntılı, dönem aynı.
Yöntem: alarm tarihleri ve 11. gün dengelemeleri sabit. Blok ağırlık dizisi blok sırasında dairesel kaydırıldı (fon başına toplam 301 kaydırma). Kıyaslar: 0,75 / 0,25 geç koruma ve uçları sabit komşu kaydırmalar. Sonuçlar üçüncü tarafla aynı.
- RSP:
  - Son değer: sıralı 1946,655 $, geç koruma 1647,98, kaydırma medyanı 1759,73.
  - Kaydırma payı medyanı 1,00 (en az 0,8667).
  - Geç korumayı ve komşu kaydırmayı 20/20 geçiyor; ölçüt 20/20.
- IWM:
  - Son değer: sıralı 1787,61, geç koruma 1519,375, kaydırma medyanı 1642,92.
  - Kaydırma payı medyanı 0,9333.
  - Geç korumayı ve komşu kaydırmayı 20/20 geçiyor; ama pay ≥ %75 yalnız 14/20.
  - Eşiğin altındaki altı başlangıç: j = 4, 6, 7, 8, 10, 11 (2016-01-08 … 2016-01-20). Hepsinde 15 kaydırmanın 11'i geçiliyor (0,7333); %75 için 12 gerekirdi.
- Ölçüt iki fonda birlikte sağlanmıyor → GEÇMEDİ.
- Yorum: sıralı kuralın sabit geç korumaya üstünlüğü bir tanı olarak tutarlı, ama bir sınama sayılmaz. risk21ar'daki düşüş ve atlama sorunları da sürüyor.

### Tek blok değişimi (risk21at tekrarı, denetim/tek_blok_degisim_kontrol.py → sonuc/tek_blok_degisim.txt)
SONRADAN TANI. En kötü değişim sonradan seçiliyor; fonlar bağıntılı, dönem aynı.
Yöntem:
- Sıralı 10+10 kuralında her seferinde yalnız bir ilk alarm bloğu kıyas kuralına çevrildi: ya sabit %50 (11. gün dengelemesiz) ya da %75 / %25. Planlı ağırlık aynı kaldı; değişimden önceki bakiye her yolda değişmiyor (denetlendi).
- Fon başına 642 senaryo. En kötü yollar hesap500_genel ile 40/40 aynı.
- Sonuçlar üçüncü tarafla aynı.
Sonuçlar (eşli medyan $, artı olan başlangıç sayısı):
- RSP, sabite karşı: en kötü tek değişimde +55,67 (18/20), değişimsiz +108,52 (20/20).
- RSP, geç korumaya karşı: en kötü tek değişimde +211,055 (20/20).
- RSP'de en kötü değişim 14/20 başlangıçta 2020-06-12'de başlayan blok.
- IWM, sabite karşı: en kötü tek değişimde −6,06 (9/20), değişimsiz +67,245 (19/20).
- IWM, geç korumaya karşı: en kötü tek değişimde +134,22 (20/20).
- IWM'de en kötü değişim 14/20 başlangıçta 2019-08-19 bloğu.
- Şubat 2020 bloğu (işlem 24 Şub) %50'ye çevrilince sabite karşı fark büyüyor: RSP +113,49, IWM +83,60, ikisi de 20/20. Yani sıralı kuralın üstünlüğü Şubat 2020 bloğundan gelmiyor.
- Ölçüt (iki kıyas birlikte ≥15/20, iki fonda): RSP 18/20, IWM 9/20 → GEÇMEDİ.
- Yorum: IWM'de sabite karşı üstünlük tek bir bloğa (2019-08) dayanıyor.

### Her yıl ayrı açılan hesaplar (risk21au tekrarı, denetim/yillik_hesap_kontrol.py → sonuc/yillik_hesap.txt)
SONRADAN TANI. Başlangıçlar örtüşüyor: her yılın ilk 20 karar günü, aynı 230 seanslık pencerenin bir gün kaydırılmış halleri; yani yıl başına 20 hesap bağımsız değil. Fonlar bağıntılı, dönem aynı.
Kurulum:
- SPY alarm takvimi ve geçmiş ilk alarm listesi 2013'ten bütün seride kuruluyor (22 ilk alarm), hesap bu planın diliminden alınıyor.
- Pencere: 229 karar, 230 fiyat, aynı takvim yılı. 800/800 defter hesap500_genel ile aynı. Sonuçlar üçüncü tarafla aynı.
Taşınan durum:
- 30/200 hesap açılırken süren bir yarım blokla başlıyor: 2016 başında 2015-12-18 bloğu (11 … 1 gün kalan), 2022-01-03 (1 gün), 2022-01-31 (19 gün), 2025 Ocak'ta 2024-12-27 bloğu (17 … 1 gün).
- Sıfırlamada (takvim pencerede yeniden kurulur, sıra bilgisi aynı) 55/200 yol değişiyor. Bunların 30'u yukarıdaki hesaplar. Kalan 25'i (2016-01-20 … 02-01 ve 2019 Ocak) açılışta bayrak açık ama taşınan durumda yarım blok yok; sıfırlanınca yeni ilk alarm sayılıyor.
Sonuçlar, yıl içi eşli medyanlar:
- RSP: üç koşulu birlikte yalnız 2020 sağlıyor (1/10). Sabite karşı 4/10, al-tuta karşı 2/10.
- IWM: 2019 ve 2025 (2/10). Sabite karşı 3/10, al-tuta karşı 4/10.
- Ölçüt (≥7/10) GEÇMEDİ.
- 2020 al-tuta karşı: RSP +162,715 $, IWM +163,005 $. Diğer yılların çoğunda fark ya sıfır ya eksi.

### Dört maliyet durumunda yıllık hesaplar (risk21av tekrarı, denetim/yillik_maliyet_kontrol.py → sonuc/yillik_maliyet.txt)
Aynı 200 yıllık hesap (2016-25, yıl başına ilk 20 başlangıç, 230 seans, 500 $) dört durumda yeniden kuruldu: brüt (ücretsiz), yalnız oransal (%0,1), yalnız sabit (1,50 $), net (ikisi). Her durumda bütün emirler yeniden boyutlanıyor. Üçüncü taraf betiği aynen çalıştı; bağımsız kodla rakamların hepsi aynı çıktı ve 2400/2400 defter her fonda hesap500_genel ile eşleşti. **Uyarı:** yıllar içindeki 20 başlangıç birbiriyle örtüşüyor, fonlar bağıntılı ve dönem aynı 2016-25; bu sonradan yapılmış bir tanı.
- Al-tutu geçen yıl sayısı (brüt / oransal / sabit / net): RSP 6 / 6 / 3 / 2, IWM 7 / 7 / 4 / 4.
- Net yıl medyanı eksi olan yıllarda brüt artıya dönen (eşitler hariç): RSP 6 yılın 3'ü (2018, 2019, 2022), IWM 3 yılın 1'i (2018). Ölçüt yarıdan FAZLASIYDI; iki fonda da tutmuyor. Eşit yıllar (net medyan 0): RSP 2016, 2023; IWM 2016, 2021, 2023. Brütte de artıya dönmeyen yıllar: 2017 ve 2024 (iki fonda eksi), RSP 2021 (brüt 0).
- Ortalama ayrışma (sıralı − al-tut, 200 hesap; iki ekleme sırasının ortalaması): RSP brüt +19,43 $ → sabit ücret −6,83, oransal −1,21 → net +11,40; IWM +22,10 → −7,01, −1,21 → +13,88. Maliyetin çoğu sabit 1,50 $ ücretten geliyor. Ortalama 2020'ye dayanıyor (yıl medyanı brüt ~+180 $).
- Hesap düzeyinde net eksi: RSP 126/200 (77'si brütte artı), IWM 74/200 (28'i brütte artı).
- Sonuç: maliyet yıllık kayıpların bir bölümünü açıklıyor ama çoğunu değil; brütte de 2017 ve 2024 eksi. Kural değişmedi.

### Yıllık hesaplarda zamanlama ayrıştırması (risk21aw tekrarı, denetim/yillik_zamanlama_kontrol.py → sonuc/yillik_zamanlama.txt)
Aynı 200 yıllık hesapta kuralın log getirisi (×100) al-tuta göre dört parçaya ayrıldı: ortalama pay, zamanlama, kuruş yuvarlaması, maliyet (1,50 $ + %0,1). Ortalama pay ve zamanlama ücretsiz defterden ölçülüyor. Üçüncü taraf betiği aynen çalıştı; bağımsız kodla bütün sayılar aynı çıktı. **Uyarılar:**
- Ortalama pay GERİYE DÖNÜK: hesap bittikten sonra gerçekleşen günlük payların ortalaması. Kural bu sayıyı önceden bilemez.
- Gerçekleşen pay, hedefin yanında iki emir arasındaki fiyat sürüklenmesini ve adet yuvarlamasını da içeriyor.
- Başlangıçlar ve yıllar örtüşüyor. Bu sonradan yapılmış bir tanı.

Denetimler:
- Hizalama: işlem sonrası pay ertesi işlem fiyatına kadarki getiriyle eşleniyor. Emir olmayan günlerde nav = önceki nav·(1 + pay·getiri) her fonda 600/600 defterde tutuyor. Sapan 1965 günün hepsi emir günü. Negatif kontrolde başlangıç bakiyesi, bitiş bakiyesi ve getiri aynı kalıyor, yalnız pay bir gün kaydırılıyor. Bu durumda eşitlik emirsiz 134 847 günün RSP'de 10 567'sinde, IWM'de 10 507'sinde bozuluyor (eşik 1e-9). Al-tutta hiç bozulmuyor (0/45 400), çünkü nakit yalnız birkaç kuruş ve pay gün içinde 1e-9'dan az kayıyor. Sabit kural ve sıralıda bozulma oranı yaklaşık %11-12. Kontrol zayıf ama yönü doğru. İlk yazılan %99,6 yanlıştı: o kontrol iki dönem sonraki bakiyeyi tek dönemin getirisiyle karşılaştırıyordu.
- Toplam: dört parçanın toplamı her hesapta log(net kural / net al-tut) ile en çok 3e-14 farkla aynı.
- Yuvarlama ayrı bir parça: en büyük |fark| 0,004, ortalaması 0,001 (log ×100). Sonucu etkilemiyor.

Sıralı − al-tut, 2020 hariç 180 hesabın ortalaması (ortalama pay / zamanlama / yuvarlama / maliyet / net):
- RSP: −0,220 / +0,605 / −0,000 / −1,357 / −0,973
- IWM: −0,072 / +0,947 / +0,000 / −1,379 / −0,504

Yıl sonuçları:
- 2020'de zamanlama +28,5 (RSP) ve +27,8 (IWM).
- 2020 hariç zamanlaması artı olan yıl: iki fonda da 7/9. Eşik 6/9'du; tutuyor.
- Bu yıllardan bazıları sıfıra çok yakın. RSP'de 2016 (+0,013) ve 2021 (+0,013), IWM'de 2016 (+0,017). Bunlar çıkarılınca RSP 5/9, IWM 6/9 kalıyor. 2023'te alarm yok, fark 0.
- Net üstünlük RSP'de 1/9, IWM'de 3/9. Maliyet 9 yılın hiçbirinde artı değil.
- Sabit kural (betimleyici): zamanlama 4/9 ve 5/9, net 2/9 ve 3/9.

Sonuç: zamanlama 2020 dışında küçük ve artı. Maliyet bunu silip net getiriyi eksiye çeviriyor. Kural değişmedi.

### Ara emri geçmişe göre verme (risk21ax tekrarı, denetim/ara_emir_kontrol.py → sonuc/ara_emir.txt)
Kural: ilk alarm bloğunun ortasında (t+10) ağırlık a'dan 1 − a'ya geçiriliyor. Bu ara emir ancak geçmişteki aynı yönlü, tamamlanmış bloklarda ara emrin atlamaya göre net kuruş farkı toplamı artıysa veriliyor. Bir örnek bloğu t'den t+22'ye 23 fiyat ve 500 $ ile kuruluyor; etiketi t+22 kapanışında belli oluyor ve yalnız m'den önce biten etiketler kullanılıyor. Üçüncü taraf betiği aynen çalıştı. Bağımsız kodla bütün sayılar aynı çıktı ve 1000/1000 defter her fonda hesap500_genel ile eşleşti.
- Sızıntı: 22/22 karar, yalnız m'den önceki fiyatlarla (p[:m]) ve m'den sonrası bozulmuş fiyatlarla aynı çıkıyor.
- 2016-25'teki 16 kararda her kararın 2-11 geçmiş örneği var. Ara emri tutulan karar sayısı RSP'de 4/16, IWM'de 1/16. Örnek az ve hesaplar örtüşüyor.
- 2020 hariç medyan ücret: sıralıda 9,62 / 9,555 $, kapılı kuralda 8,10 / 8,03 $. Yani yaklaşık 1,52 $ tasarruf.
- 2020 kaybı iki atlanan karardan geliyor. Eşli medyanlar sıralıya göre (RSP / IWM):
  - Yalnız 2020-03-06 ara satışı atlanırsa (pay 0,708 → 0,292 yapılmaz): −63,500 / −66,455 $. DD 6,872 / 6,758 puan daha derin. Kuralın gördüğü önceki 5 satış yönlü örneğin toplamı RSP'de −36,01 $, IWM'de −53,91 $'dı. Bu bloğun kendi sonucu ise +39,59 / +38,56 $. Toplamlar elle değil betikle basılıyor (sonuc/ara_emir.txt). İlk yazılan −35,01 bir toplama hatasıydı.
  - Yalnız 2020-06-25 ara alımı atlanırsa: −18,575 / −11,955 $. DD değişmiyor.
  - İkisi birlikte: −80,245 / −77,155 $.
  - Mart kararı baskın, Haziran kararı da etkili. Ayrı medyanlar toplanamaz: medyan doğrusal değil ve iki karar aynı hesaplarda etkileşiyor (−63,5 − 18,6 ≠ −80,2).
- 2020 hariç 9 yıl: sıralıyı geçen 4 / 4, al-tutu geçen 1 / 2, DD sıralıdan derin olmayan 7 / 7 yıl. Ortak koşul 0/9 ve 0/9; eşik 6/9'du, tutmuyor.
- Sonuç: kural değişmedi. Ara emri atlamak masrafı azaltıyor ama tek bir krizde korumayı siliyor.

### Yalnız ara artışı ertelemek (risk21ay tekrarı, denetim/ara_artis_kontrol.py → sonuc/ara_artis.txt)
Bu kuralda ilk tahsis ve ara azaltımlar (a > 0,5 → 1 − a) olduğu gibi kalıyor; yalnız ara hedef artışları (a < 0,5 → 1 − a) bloğun sonuna kadar erteleniyor. Bastırma hesabın kendi içinde yapılıyor: ara gün hesabın 1. kararından sonraysa uygulanıyor. Hesap ara günde ya da sonrasında açılıyorsa ilk tahsis 1 − a oluyor. Üçüncü taraf betiği aynen çalıştı. Bağımsız kodla bütün sayılar aynı çıktı ve 1000/1000 defter her fonda hesap500_genel ile eşleşti.
- 2016-25'te 6 artış ve 10 azaltım olayı var. 2020 dışında artış yalnız 2016, 2019 ve 2022'de görülüyor. Bu yüzden ≥6/9 şartı baştan karşılanamaz.
- Başlangıç etkisi: 2016-01-05 artışının bloğu 2015-12-18'de başlıyor. Bu artış yalnız 2016-01-04'te açılan hesapta bastırılıyor (j = 1). 2016-01-05…01-19 arasında açılan 10 hesap tahsise doğrudan 1 − a ile başlıyor. Bu yüzden 2016'nın yıl medyanı 0.
- Artış ertelenince sıralıya göre yıl medyanı (RSP / IWM): 2019'da −24,105 / −34,635 $, 2022'de −13,34 / −10,11 $; diğer 7 yılda eşit. 2020 hariç sıralıyı geçen yıl 0/9, ortak koşul 0/9. 2020'de −18,575 / −11,955 $, DD değişmiyor.
- Karşılaştırma: azaltımı atlamak 2020 DD'sini 6,872 / 6,758 puan derinleştiriyor.
- Ortalama katkı (iki sıra ortalaması, 2020 hariç): ara artışı tutmak +3,90 / +4,78 $, ara azaltımı tutmak −2,43 / −3,07 $. 2020'de +17,69 / +11,43 ve +62,67 / +66,47 $.
- Sonradan tanı (her olayda taze 500 $, blok t…t+22; artış − erteleme, RSP / IWM):
  - 2016-01-05: −30,60 / −40,12 (blok 2015'te açılıyor)
  - 2019-08-30: +20,98 / +31,60
  - 2020-06-25: +13,36 / +8,18
  - 2022-02-11: −6,96 / −3,53
  - 2022-10-17: +19,16 / +19,61
  - 2022-11-25: +2,65 / −4,41
  - Artış olumlu RSP'de 4/6, IWM'de 3/6.
- Sonuç: kural değişmedi.

### Temiz günlerde tahmin ve ilk alarm (risk21az tekrarı, denetim/temiz_gun_kontrol.py → sonuc/temiz_gun.txt)
"Temiz gün": son 20 seansın hiçbirinde kapanış, önceki 20 kapanışın zirvesinin %95'ine ya da altına inmemiş. Tahminler, R bayrakları, ilk alarm kuralı ve 500 $ defteri ilk_alarm.py'deki ön kayıtlı uygulamamızdan. Üçüncü taraf betiği aynen çalıştı; bağımsız kodla bütün sayılar aynı çıktı.
- 2016-25'te 2514 sınama günü var, 374'ü pozitif. Temiz gün 1672 (191 pozitif), temiz olmayan 842 (183 pozitif).
- Gruplar: 374 pozitif gün, ardışık iki pozitif arası 20 sınama gününden kısaysa aynı gruba konuyor. Böyle 21 grup çıkıyor (2-51 gün; en büyükleri 2022 Mart-Haziran 51, 2018 Eylül-Aralık 48, 2025 Şubat-Nisan 41). Gruplar arası en küçük boşluk 23 gün, grup içi en büyük boşluk 18 gün. Sınırlar sonuc/temiz_gun.txt'de.
- Tek grup silindiğinde Brier farkı (RV − VIX) −0,000825 … +0,001033 arasında kalıyor; tamamında +0,000066. Yani sıralama tek bir düşüş grubuna bağlı.
- Temiz günlerde Brier / ECE10:
  - VIX 0,102443 / 0,026698
  - RV 0,100370 / 0,035482
  - vade 0,102482 / 0,019309
  - kredi 0,102510 / 0,026590
  - genişlik 0,102919 / 0,024969
  - Ek değişkenlerin hiçbiri hem VIX'ten hem RV'den düşük Brier'i ECE10 kötüleşmeden vermiyor.
- Sonradan tanı (keşif, 20 başlangıç, SPY):
  - RV ilk alarmı yalnız temiz günlerde başlatılınca medyan son 2367,86 $ / DD −19,70. Sınırsız RV 1862,37 / −19,39, al-tut 2101,285 / −33,72.
  - Al-tuta göre yıl medyanı göreli fark: 2020'de +%14,85. Tam dönemde filtreli RV al-tutu 20 başlangıcın 20'sinde geçiyor (medyan +%12,69). 2020 çarpanı çıkarılınca yalnız 1/20 başlangıç artıda kalıyor (en iyisi +%0,31, medyan −%1,88). Bu hesap 2020 boyunca taşınan pozisyonları korur; 2020 atlanıp işlemler yeniden benzetilmez.
  - Sınırsız RV'ye göre ise 2020 hariç +%13,32. Bu, temiz olmayan günlerdeki alarmların maliyetini gösteriyor.
  - Kredi bayrağı bu simülasyonda VIX ile aynı sonucu veriyor (1292,155).
- Sonuç: önerilmiyor. Seçim sonradan yapıldı ve aynı veri kullanıldı.

### Temiz günlü RV alarmının fonlara ve dönemlere aktarımı (risk21ba tekrarı, denetim/donem_fon_kontrol.py → sonuc/donem_fon.txt)
SPY sinyalleri olduğu gibi kullanıldı: tam seriden RV bayrağı ve temiz gün koşulu, 2020 dahil bütün geçmişiyle. Yalnız işlem gören fon değiştirildi. Her dönem için ayrı 500 $ hesap açıldı, 20 başlangıçla. Üçüncü taraf betiği aynen çalıştı; ilk_alarm.defter2 aynası 540/540 eşleşti. Bağımsız kodla bütün sayılar aynı çıktı.
- Sıfırlama: hesap pozisyonsuz açılıyor ve ilk alarm takvimi yalnız hesap içindeki bayraklarla kuruluyor. İlk gün ağırlığı hesap içi bayrağa uyuyor (her dönem ve fonda 40/40). 2016-19'da 20 başlangıcın 19'u, 2016-25 takviminde açılıştan önce başlamış ve süren bir blokun içinde açılıyor (2016-01-04 bloğu). Bu blok hesaba taşınmıyor. 2021-25'te böyle bir blok yok (0/20).
- Geçmiş korunuyor: hesap içindeki bayrak tam seri bayrağıyla aynı. Geçmiş dönem başında kesilseydi ilk 252 günde eşik hesaplanamazdı. Bu durumda kaybolacak bayrak günü sayısı:
  - 2016-19: RV 37, temiz 1
  - 2021-25: RV 19, temiz 19
  - Bu sayım geçme sonucunu yeniden hesaplamıyordu. 2021-25 IWM için yeniden hesaplandı:
    - İki RV kolunda ilk 252 seansta bayrak kapatılınca IWM yine 20/20 geçiyor (temiz medyan son 635,73 $, DD −28,70, Sharpe0 0,3315).
    - RV ve 252 günlük eşik yalnız 2021 verisinden kurulunca da yine 20/20 geçiyor (aynı temiz değerler; bayrak günü 244, tam geçmişte 265).
    - RSP iki durumda da 0/20.
    - Sonuç: geçmiş bakiyeyi değiştiriyor, bu örnekte geçme sonucunu değiştirmiyor.
- Ölçüt: temiz RV, hem al-tutu hem sınırsız RV'yi aynı anda üç ölçüde geçmeli (son > , Sharpe0 > , DD ≥). Bu üçünün birlikte tuttuğu başlangıç sayısı:
  - 2016-19: SPY 0, RSP 0, IWM 0 (her biri /20). Temiz RV'nin DD'si al-tutla aynı; RV'den 6,20 (RSP) ve 7,86 (IWM) puan daha derin.
  - 2021-25: SPY 0, RSP 0, IWM 20 (her biri /20).
- 2021-25 medyan son değerler (al-tut / RV / temiz):
  - RSP 787,43 / 704,07 / 743,78
  - IWM 616,635 / 586,605 / 640,485
- Sonuç: 4 fon-dönem hücresinin 3'ünde geçmiyor. Geçen tek hücre (IWM 2021-25) yeni bir sınama değil, aynı veriden çıkıyor. Önerilmiyor.

### IWM 2021-25 geçişi tek koruma dönemine mi dayanıyor (risk21bb tekrarı, denetim/donem_tek_koruma_kontrol.py → sonuc/donem_tek_koruma.txt)
Temiz RV ağırlığındaki her kesintisiz yarım pay dönemi tek tek kaldırıldı. Diğer dönemler ve tarihler aynen kaldı; emir, ücret ve adet defterde yeniden hesaplandı. Üçüncü taraf betiği aynen çalıştı ve 140 yolun hepsi defter2 aynasıyla eşleşti. Bağımsız kodla bütün sayılar aynı çıktı. Sonradan yapılan bir tanıdır.
- Tarih sınırları: 20 başlangıcın hepsinde aynı 7 dönem var, her biri 20 gün. Satış ve alım tarihleri:
  - 2021-12-07 → 2022-01-05
  - 2022-04-12 → 2022-05-11
  - 2022-11-15 → 2022-12-14
  - 2024-07-25 → 2024-08-22
  - 2024-09-11 → 2024-10-09
  - 2024-11-08 → 2024-12-09
  - 2024-12-30 → 2025-01-30
- 2022-04-12…05-11 dönemi kaldırılınca medyan son 640,485 $'dan 597,515 $'a iniyor (al-tut 616,635). 20 başlangıcın 20'si de al-tutun altında kalıyor, DD −31,42.
- 2024-11-08…12-09 dönemi kaldırılınca DD −29,18'e iniyor ve sınırsız RV'den derin oluyor (0/20). Son değer yine al-tutun üstünde.
- Ortak ölçüt 140 yolun 100'ünde tutuyor. Bütün kaldırmalarda birden geçen başlangıç 0/20.
- SPY farkı: log(IWM kural / IWM al-tut) − log(SPY aynı ağırlık / SPY al-tut). Bu fark bütün kaldırmalarda ve bütün başlangıçlarda artı. En küçük dönem medyanı +4,74 log puan; kaldırma yokken +7,91. Beta düzeltmesi yapılmadı. Bu fark bir zamanlama becerisi değil, IWM ile SPY'nin o dönemlerdeki göreli hareketini gösteriyor.
- Sonuç: #59'daki IWM geçişi tek bir 20 günlük korumaya (Nisan-Mayıs 2022) dayanıyor. Sağlam değil.

### IWM − SPY farkından piyasa payını ayırmak (risk21bc tekrarı, denetim/beta_ayristirma_kontrol.py → sonuc/beta_ayristirma.txt)
#60'taki etkin log farkı şu parçalara ayrıldı:
- Piyasa payı: Σ(Δa_IWM·β − Δa_SPY)·r_SPY. Δa, kuralın gerçekleşen payı ile al-tutun payı arasındaki fark (işlem sonrası pay, ertesi işlem fiyatına kadarki getiriyle eşleşiyor). β, önceki 252 günün basit getirilerinden sabit terimli OLS ile, t günü hariç tutularak hesaplanıyor.
- Artık: fark − piyasa payı. Artık da özgül, maliyet ve bileşik parçalarına bölündü.

Üçüncü taraf betiği aynen çalıştı. Bağımsız kodla da bütün sayılar aynı çıktı: kendi Decimal defterimiz pay da veriyor ve nav'ı defter2 ile birebir aynı. Parçaların toplamı 2e-15 farkla tutuyor.

- 2016-19 (61 senaryo; 2016-01-05 dönemi yalnız j=0'da var):
  - Kaldırmasız medyanlar (fark / piyasa / artık): −1,947 / +0,523 / −2,470.
  - Artık her senaryoda 0/20.
- 2021-25 (160 senaryo):
  - Kaldırmasız medyanlar (fark / piyasa / artık): +7,907 / −0,645 / +8,551.
  - Artık her tek kaldırmada artı (20/20). En küçük dönem medyanı Temmuz 2024 kaldırıldığında: +4,921.
- Zamanlama duyarlılığı (kaldırmasız piyasa payı medyanı, 2016-19 / 2021-25):
  - Doğru zamanlama: +0,523 / −0,645.
  - β'ya t günü de katılırsa (ileriye bakar): +0,171 / −0,657.
  - Pay bir gün geç kullanılırsa: +0,446 / −0,287.
  - Zamanlama piyasa payını değiştiriyor ama hiçbir durumda artığın işaretini çevirmiyor.
- Sonuç: iki dönem şartı sağlanmıyor. 2021-25'teki artı artık bir tanıdır, alfa tahmini değil: β sabit terimli ve basit getiriyle, SPY vekil, nakit getirisi sıfır.

### Eşlenmiş rastgele takvimlere karşı IWM zamanlaması (risk21bd tekrarı, denetim/eslenik_takvim_kontrol.py → sonuc/eslenik_takvim.txt)
Temiz RV takvimi, 999 eşlenmiş rastgele takvimle karşılaştırıldı. Rastgele takvimlerde yarım dönem uzunlukları ve sıraları, açılış durumu ve emir sayısı aynı tutuldu; tam günler rastgele bölündü. Hesap: IWM, taze 500 $, iki dönem, 20 başlangıç. Bu bir sonradan tanı, biçimsel anlamlılık testi değil.

Üçüncü taraf betiği aynen çalıştı. Bağımsız kodda iki takvim kümesi kullanıldı:
- (A) kendi üreticimiz,
- (B) üçüncü tarafın aynı takvimleri.
Defterimiz rv_sabit_kontrol.defter (hesap500.alim_sinirla ile).

Sonuçlar (son değer ve Sharpe0 yüzdeliği, medyan):
- 2016-19: (B) %60,210 / %62,513, üçüncü tarafla birebir aynı; (A) %59,710 / %61,862.
- 2021-25: (B) %90,591 / %90,791, birebir aynı; (A) %90,891 / %90,691.
- Ölçüt: son ve Sharpe0 ikisi de > %95 ve DD ≥ al-tut. İki dönemde de 0/20 başlangıçta tutuyor.
- DD ≥ al-tut tek başına (tolerans 1e-9 puan): 20/20 ve 20/20. Toleranssız float karşılaştırmada 2016-19 14/20 çıkıyordu: 6 başlangıçta fark yalnız −1,07e-14 puan, yani yuvarlama (risk21p dersi). Geçme sonucu değişmiyor.
- Medyan son değer (al-tut / temiz RV / rastgele):
  - 2016-19: 857,835 / 844,18 / 838,535
  - 2021-25: 616,635 / 640,485 / 581,465

Kuruş örneği (üçüncü taraf): 256,75 $ nakit, 254,995 $ fiyat, 1 adet. Brüt 255,00 + ücret 1,76 = 256,76 $, nakdi 1 sent aşıyor. alim_sinirla adedi 0,999999'a indiriyor: brüt 254,99 + ücret 1,75 = 256,74 $, 1 sent nakit kalıyor. Üçüncü tarafın düzeltmesi de 0,999960 adetle sığıyor. İki yöntem farklı adet seçiyor ama bu deneyde yüzdelikler birebir aynı çıktı.

Sonuç: 2021-25'te temiz RV takvimi rastgele takvimlerin yaklaşık %91'inden iyi, ama %95 eşiğine ulaşmıyor. 2016-19'da rastgele takvimlerden ayrılmıyor.

### Yıllık ayıklanmış beta kalibrasyonu (risk21be tekrarı, denetim/beta_kalibrasyon_kontrol.py → sonuc/beta_kalibrasyon.txt)
Hedef risk21az'ınki (t+2…t+21 kapanışlarından biri ≤ 0,95·kapanış(t+1)). Ham olasılıklar ilk_alarm.py'deki beş model. Her yıl, yalnız sonucu tamamlanmış 2016+ tahminlerle iki kalibrasyon kuruluyor:
- Platt (logit),
- beta (iki log eğimi, ikisi de ≥ 0, L2).

Bağımsız kod kendi cezalı Newton çözücümüzü kullanıyor; beta için etkin küme ve KKT denetimi var. sklearn ya da scipy optimize kullanılmıyor. Kesit ve hesap sayıları üçüncü tarafınkiyle 6 basamağa kadar aynı. Sınama dönemi 2019-25: 1760 gün, 287 pozitif.

Eğitim kesimi:
- Eğitim satırı sayısı: 2019'da 733, 2025'te 2243.
- Test başlangıcından sonra biten etiketler rastgele bozuldu (2019, 2022, 2025). Kalibrasyon birebir aynı kaldı (5 model × 3/3).
- Kesim bir gün gevşetilirse (bit ≤ başlangıç) her yıl tam 1 satır ekleniyor.

Dönemsel sapma, VIX (gerçekleşen / ham / logit / beta ortalaması):
- 2019-21: %11,23 / %19,56 / %13,20 / %12,99
- 2022-25: %20,14 / %16,47 / %14,83 / %14,63
- Sapmanın çoğu 2022'den geliyor: gerçekleşen %47,0, beta %12,4.

Brier (ham → beta):
- 2019-21'de beş modelin beşinde iyileşiyor (−0,0037 … −0,0111).
- 2022-25'te beşinde de kötüleşiyor (+0,0067 … +0,0123).
- Ölçüt (iki kesitte Brier ve ECE10, hem ham hem logit'ten düşük): 0/5. Ek değişkenler beta VIX ve RV'yi de geçemiyor.

Hesap, p ≥ 0,20 → 20 seans yarım, 20 başlangıç medyanı:
- VIX beta: 1216,64 $, DD −33,72
- Ham: 862,49 $, DD −20,90
- Logit: 1194,55 $, DD −27,30
- Al-tut: 1438,77 $, DD −33,72

Sonuç: kalibrasyon, kesimin ilk yarısındaki sapmayı düzeltiyor ama ikinci yarıda tersine dönüyor. Kural bağlanmaz.

### VIX bantlarıyla Kitagawa ayrıştırması (risk21bf tekrarı, denetim/kitagawa_kontrol.py → sonuc/kitagawa.txt)
Bantlar 15/20/25 kesimleriyle kuruldu. SPY'de 20 seans içinde −%5 sıklığı 2019-21'de %11,23, 2022-25'te %20,14; fark +8,911 puan. Bu fark iki parçaya ayrılıyor:
- Dağılım (hangi VIX bandında kaç gün geçtiği): −1,040.
- Bant içi (aynı VIX bandında olayın daha sık görülmesi): +9,951.

Bağımsız kod: etiket ve bit ilk_alarm.py'den. 2022 sınırı kendi tanımımızla kuruldu: karar günü ya da t+1…t+21 penceresi 2022'ye değiyor mu, konumdan sayıldı. Bu tanım üçüncü tarafın "end < 2022 / 2023+" tanımıyla aynı satırları seçiyor. Çıkarılan karar sayısı: 2019-21'den 21 (2021-12-02'den sonrası), 2022-25'ten 251.

2022'ye değen kararlar çıkarılınca:
- Fark +0,708 puana iniyor: dağılım −1,272, bant içi +1,980.
- 2022-25'te yüksek bantlar inceliyor. Bant 2'de 103 gün kalıyor, bant 3'te yalnız 27 gün (oran %11,1).

Sınır duyarlılığı: VIX tam 15/20/25 olan 6 gün var. Kesim ±0,01 kaydırılınca bant içi fark +9,913 … +9,948 (2022'siz +1,960 … +1,974); değişiklik önemsiz.

Faz alt örnekleri (her 20. karar, örtüşmeyen pencereler):
- 20/20 faz geçerli, 19'u pozitif (medyan +10,24).
- 2022 çıkarılınca 17 geçerli, 11'i pozitif (medyan +2,78). Fazlar 9, 10 ve 11'de 2022-25 bant 3 boş.

Ölçüt (fark > 0, bant içi ≥ fark/2, 2022'siz bant içi > 0) tutuyor. Ancak 2022'siz kanıt ince bir yüksek-VIX hücresine dayanıyor.

Bant adayı (yıllık ileri yürüyen, (pozitif+1)/(n+2)):
- Brier / ECE10, 2019-25: 0,137836 / 0,044285. VIX: 0,136564 / 0,024844. RV: 0,137510 / 0,044594.
- Ölçüt geçmiyor.
- Hesap: 806,10 $, DD −20,91. VIX: 862,49 $. Al-tut: 1438,77 $.

Sayıların tamamı üçüncü tarafınkiyle aynı. Sonuç: 2022-25'teki artış çoğunlukla aynı VIX düzeyinde daha sık düşüşten geliyor; bu da sabit VIX→olasılık eşlemesinin neden kaydığını açıklıyor. Kurala eklenecek bir şey yok.

### Eğitimi yalnız temiz günlerle kurmak (risk21bg tekrarı, denetim/temiz_egitim_kontrol.py → sonuc/temiz_egitim.txt)
Aynı 1100 temiz karar günü kullanıldı (2019-21: 514 gün / 57 pozitif; 2022-25: 586 / 90). Yalnız eğitim değişti: son 20 seansta %5 eşiği aşılmış günler çıkarıldı. 2025 için eğitim satırı 4170'ten 2689'a iniyor.

Bağımsız kod ilk_alarm.py'nin X ve fit() parçalarını kullanıyor; temiz tanımı X'in tüm günleri için konumdan yeniden sayıldı. Tüm Brier, ECE10 ve hesap değerleri üçüncü tarafınkiyle aynı.

Puanlar:
- Havuz Brier 2019-25 toplamı beş modelin beşinde kötüleşiyor.
- RV ECE10: 0,036284 → 0,025213 (iyileşiyor).
- RV Brier 2022-25: 0,125491 → 0,127252 (kötüleşiyor).
- Ölçüt 0/5.

Hesap (temiz günlerde p ≥ 0,20 → 20 seans yarım, 20 başlangıç medyanı):
- RV, havuz eğitimiyle: 1599,54 $, DD −20,89.
- RV, temiz eğitimiyle: 1264,205 $, DD −33,72.
- Al-tut: 1438,77 $, DD −33,72.

Yuvarlama: 1264,205'teki yarım sent defterden gelmiyor. Medyan, 10. ve 11. başlangıcın ortalaması (1259,55 ile 1268,86). Defter Decimal, kuruş ROUND_HALF_EVEN; her başlangıçta nav kuruşa tam iniyor.

RV düşüş farkının kaynağı tek gün:
- İki modelde de en derin düşüş 2020-02-19 → 2020-03-23 arasında; 20 başlangıcın hepsinde aynı.
- Havuz RV, 2020-02-24'te 0,2072 veriyor (eşik 0,20). Bu, 20 seanslık yarım bloğu başlatıyor: Şubat-Mart'ta 20 yarım gün.
- Temiz eğitimli RV aynı gün 0,1902 veriyor. Ertesi gün (2020-02-25) artık temiz değil, bu yüzden hiç yarım blok başlamıyor (0 gün).
- Neden: yeniden eğitimde dört parça birlikte değişiyor. Havuzdan temize: ortalama −4,787 → −5,069, std 0,559 → 0,366, sabit −1,759 → −1,984, eğim 0,728 → 0,325. Ham ölçekte eğim/std 1,301'den 0,889'a iniyor.
- Parçalar sırayla değiştirilince 2020-02-24 olasılığı: havuz 0,2072 → yalnız ortalama 0,2739 → + std 0,3635 → + sabit 0,3132 → + eğim 0,1902. Yani düşük ortalama tek başına olasılığı artırıyor; düşüşü eğimin zayıflaması getiriyor. (Önceki metin düşük ortalamayı tek neden gibi gösteriyordu; üçüncü taraf düzeltmesi.)
- Sonuç: havuz RV'nin 2020 koruması, eşiğin 0,0072 üstündeki tek karara dayanıyor.

### Kaçırılan tek bildirim (risk21bh tekrarı, denetim/kacan_bildirim_kontrol.py → sonuc/kacan_bildirim.txt)
Bayrak: temiz gün ve havuz olasılığı ≥ 0,20. Her gerçek blok başlangıcı tek tek kaçırıldı ve iki durum karşılaştırıldı:
- Düşür: o günün bildirimi işlenmiyor.
- Telafi: bildirim bir seans sonra işleniyor, kapı kapanmış olsa bile.

Sonuçlar 20 başlangıcın medyanı; en kötü değer senaryolar arasından alındı. Bu bir betimsel stres sınaması, çıkarım değil.

Bağımsız kod kural_agirlik ve defter2 kullanıyor. Tüm sayılar üçüncü tarafınkiyle aynı.
- Telafide blok ertesi seans başlıyor ve 20 seans oradan yeniden sayılıyor. Bu 2040 senaryo × başlangıç çiftinde denetlendi.
- Senaryo sayısı 102 (VIX 23, RV 11, vade 22, kredi 22, genişlik 24).
- Telafi − düşür son değer farkı: 25 kazanç, 59 eşit, 18 kayıp. Eşitlik hem tam hem 1e-9 $ toleransla aynı çıkıyor.

RV:
- Kesintisiz: 1599,54 $ / −20,89.
- En kötü düşür, 2020-02-24 senaryosu: 1407,155 $ / −33,72.
- Aynı senaryoda telafi: 1582,55 $ / −21,06.
- En kötü telafi son değeri 1581,62 $ (2022-08-05 senaryosu).

Ölçüt (telafi, en kötü son ve DD'de düşür'den kesin iyi) beş modelde de tutuyor. 2020-02-24 senaryosu çıkarılınca:
- Kredide en kötü değerler birebir eşit: iki durumda da 1262,735 $ / −23,70. Kesin iyi değil.
- Diğer dört modelde tutuyor.

Sonuç: en büyük zarar yine 2020-02-24 tek kararından geliyor. Kaçırılan bildirimi bir seans sonra işlemek bu zararın hemen hepsini geri alıyor. Kurala eklenecek bir şey yok; bu bildirim işlemesi için bir işletim notu.

### Negatif getiri payı eklenmiş RV (risk21bi tekrarı, denetim/negatif_pay_kontrol.py → sonuc/negatif_pay.txt)
Log RV'ye son 20 günde getiri karelerinin negatif günlere düşen payı eklendi; bu, aşağı yönlü oynaklığın günlük vekili (Patton-Sheppard). Model 1760 günde yıllık ileri eğitiliyor; yıl sonunu aşan etiketler eğitimden çıkarılıyor.

Bağımsız kod payı kapanışlardan döngüyle hesaplıyor; standartlaştırma ve lojistik kendi kurulumumuz. Bütün sayılar üçüncü tarafınkiyle aynı.

Ek değişkenin ağırlığı küçük. 2025 eğitiminde standart katsayılar: RV 0,638, negatif pay 0,058.

Puanlar (Brier / ECE10):
- 2019-21: RV 0,111103 / 0,099500 → aday 0,111009 / 0,098312. VIX 0,108042 / 0,096004; aday onu geçmiyor.
- 2022-25: RV 0,157441 / 0,044810 → aday 0,156518 / 0,046902. Brier iyileşiyor, ECE10 kötüleşiyor.
- Ölçüt geçmiyor. Vade, kredi ve genişlik de geçmiyor.
- Yıllık Brier'de aday 7 yılın 4'ünde RV'den iyi.

Hesap (temiz günlerde p ≥ 0,20 → 20 seans yarım, 20 başlangıç medyanı):
- RV: 1599,54 $, DD −20,89, 22 emir.
- Aday: 1435,245 $, DD −23,59, 18 emir.
- Al-tut: 1438,77 $, DD −33,72.

Bayrağı değişen temiz gün sayısı 14; hepsinde olasılık 0,20 eşiğinin ±0,02 yakınında.
- RV'de açık, adayda kapalı (9 gün): 2021-03-10, 2022-04-11, 2022-08-05/08/10/11/22, 2023-02-13/14.
- Adayda açık, RV'de kapalı (5 gün): 2021-12-14, 2023-02-24/27, 2025-01-15/16.

Ağustos 2022'de son 20 günün negatif payı düşük (0,11-0,19), bu yüzden aday o ayki yarım bloğu kaçırıyor. Başlangıç 0'da en derin dip 2020-03-23'ten 2022-10-12'ye kayıyor. 2020 Şubat-Mart korumasını (20 yarım gün) iki model de koruyor.

Sonuç: kural bağlanmaz.

### Kayan 252 seanslık blok silme (risk21bj tekrarı, denetim/blok_silme_kontrol.py → sonuc/blok_silme.txt)
#67'deki tahminler ve işlemler değiştirilmedi, yeniden eğitim yapılmadı. Her 252 seanslık blok sırayla silinip kalan günlerde puan ve getiri yeniden hesaplandı. Bu bir yerel silme stresi; Giacomini-Rossi'nin istatistiksel testi değil.

Neyin çıkarıldığı:
- Puanlamada, etiket penceresi (t+1…t+21) bloğa değen kararlar çıkarılıyor.
- Bağımsız kodda bu tarihlerin kesişmesiyle (X.bit) bulunuyor. Sonuç "t ∈ [lo−21, lo+252)" ile her blokta aynı: 252 + 21 karar. İlk 21 blokta öncesinde daha az karar olduğu için daha az çıkıyor.
- Getiride, blok içinde gerçekleşen günlük log getiriler çıkarılıyor. Kalan aday − RV log farkı 20 başlangıcın medyanı.

Bütün sayılar üçüncü tarafınkiyle aynı. 1509 blok var.

Aday (negatif paylı RV) RV'ye karşı:
- Brier 1509/1509 blokta iyi; Brier farkı −0,00092 … −0,00010.
- Brier ve ECE10 birlikte 1398/1509 blokta iyi.

VIX'e karşı aday:
- Brier 657 blokta, ECE10 277 blokta, ikisi birlikte 21 blokta iyi.

Ortak koşul (VIX ve RV'ye karşı her silmede Brier ve ECE10 iyi):
- Vade 315/1509, kredi 225, genişlik 233, aday 21.
- Hiçbiri her silmede geçmiyor.

Getiri:
- Kalan log fark (aday − RV) 1509 blokun 1505'inde negatif.
- Pozitif olduğu 4 blok: 2022-04-13, 04-14, 04-20 ve 04-21'de başlayanlar. En büyük değer +0,0077 (2022-04-20..2023-04-20).

Yıl silme:
- Kalan medyan log fark yedi yılda da negatif: −0,0326 (2022 silinince) … −0,1133 (2021).
- 2019, 2020 ve 2024 silmeleri aynı değeri veriyor (−0,10838). Bu yıllarda bayrak farkı yok; iki modelin o yıllardaki getiri katkısı aynı.
- 2021 silinince ECE10 farkı pozitif (+0,0029).

Sonuç: adayın RV'ye göre Brier üstünlüğü yerel olarak sağlam. Getiri kaybı ise büyük ölçüde 2022'den geliyor. Kural bağlanmaz.

### Yalnız karar verilebilir günlerde puan (risk21bk tekrarı, denetim/uygun_gun_kontrol.py → sonuc/uygun_gun.txt)
Bu deney #67'deki olasılıkları değiştirmeden, yalnız gerçekten karar verilebilen günlerde puanlıyor. Başlangıç 0 için bir gün şu üç koşulu sağlıyorsa "uygun":
- temiz,
- yarım blok içinde değil (blokun başlangıç günü uygun, sonraki 19 gün kilitli),
- son iki gün değil.

Bağımsız kod uygun günleri kural_agirlik bloklarından çıkarıyor ve "sonraki uygun gün" sayacıyla denetliyor. Bütün sayılar üçüncü tarafınkiyle aynı.

Gün grupları:
- Altı yöntemin ortak uygun olduğu günler: 670 gün, 82 artı etiket.
- Yalnız RV ve adayın uygun olduğu günler: 971 gün, 94 artı.

RV − aday Brier katkısı (×1e6 / 1760):
- Ortak günler: +186
- Temiz ama kilitli: −446
- Temiz değil: +827
- Toplam: +566

Aday (RV + negatif pay), ortak günlerde:
- 2019-21 ECE10: aday 0,04973, RV 0,04792; aday kötü.
- 2022-25'te hem Brier hem ECE10 iyi.
- İkili 971 günde 2019-21 Brier yön değiştiriyor: aday 0,092910, RV 0,092827.

Vade, ortak günlerde:
- Toplam ECE10: VIX 0,02914 → 0,00648.
- 2019-21'de Brier (0,12423) RV'den (0,12264) kötü.

Ölçüt iki gün kümesinde de 0/4.

Kutu duyarlılığı (vade ECE, VIX ve RV'ye göre; ortak günler):
- Toplam dönemde vade, eşit genişlikli 5…25 kutunun 5'inde (8, 10, 15, 20, 25) ve eşit sayılı 4/5/10/20 kutunun hepsinde ikisinden de düşük.
- İki kesitin ikisinde birden yalnız eşit genişlikli 12, 15, 20, 25 kutuda ve eşit sayılı 20 kutuda düşük.
- 10 kutuda 2019-21'de VIX'ten kötü (0,03554 ile 0,02537).
- RV'nin eşit sayılı ECE'si 5 ve 10 kutuda aynı (0,05956). Sebep: RV her kutuda aynı yönde fazla tahmin ediyor, bu yüzden ECE ortalama sapmaya eşitleniyor.

Sonuç: vadenin kalibrasyon üstünlüğü kutu seçimine duyarlı. Hangi kutu seçilirse seçilsin, 2019-21 Brier'de RV'nin gerisinde kaldığı için ölçüt yine geçmiyor. Kural bağlanmaz.

### CORP ayrıştırması (risk21bl tekrarı, denetim/corp_kontrol.py → sonuc/corp.txt)
Bu bölüm Brier skorunu sabit kutu kullanmadan üç parçaya ayırıyor (Dimitriadis-Gneiting-Jordan 2021): Brier = MCB − DSC + UNC.
- MCB: kalibrasyon hatası (küçük olan iyi).
- DSC: ayırt etme gücü (büyük olan iyi).
- UNC: belirsizlik, ȳ(1−ȳ); tahminden bağımsız.

Yeniden kalibre edilmiş olasılık izotonik bir uyumla bulunuyor. Bağımsız kodda bunun için kendi PAV algoritmamızı yazdık; eşit tahminler önce tek blokta toplanıyor, sklearn kullanılmıyor. İzotonik uyum yalnız puanı ayrıştırmak için kullanılıyor; tahmine, seçime ya da hesaba girmiyor. Bütün sayılar üçüncü tarafınkiyle aynı.

670 ortak günde, 2022-25:
- MCB: vade 0,004588, VIX 0,004076. Bu kesitte vade VIX'in gerisinde.

Tüm günlerde, 2022-25:
- MCB: vade 0,005919, VIX 0,007382.
- Tüm günlerde iki kesit birlikte alındığında vade MCB koşulunu geçiyor. Ancak 2022-25 Brier'i (0,16281) hem VIX'ten hem RV'den kötü.

Genişlik (9 sektörün 50 günlük ortalama üstü oranı), ortak günlerde:
- MCB iki kesitte de VIX ve RV'den düşük: 0,003973 ve 0,002212.
- DSC iki kesitte de VIX'ten düşük: 0,000831 / 0,001819 ve 0,002279 / 0,004226.
- Yani genişlik iyi kalibre ama ayırt etme gücü daha zayıf; Brier'i bu yüzden VIX'ten kötü.

Brier ve MCB birlikte: ortak günlerde de tüm günlerde de 0/4.

Bir karar yılı çıkarılınca (ortak günler), vadenin MCB'si:
- RV'den yedi silmenin yedisinde düşük kalıyor.
- VIX'ten 6/7 silmede düşük; 2019 çıkarılınca +0,00016 ile VIX'in üstüne çıkıyor.

Sonuç: kural bağlanmaz.

### Sektör korelasyonu eklenmiş VIX + genişlik (risk21bm tekrarı, denetim/sektor_korelasyon_kontrol.py → sonuc/sektor_korelasyon.txt)
VIX + genişlik modeline yeni bir değişken eklendi: 9 sektör ETF'sinin son 20 seanstaki 36 ikili korelasyonunun ortalaması (ρ̄).

Bağımsız kod ρ̄'yu kendi döngüsüyle hesaplıyor (ortalamadan arındırma, birim norm, Aᵀ A). Ana model yeniden kuruldu ve Pt breadth ile eşitliği denetlendi. Bütün sayılar üçüncü tarafınkiyle aynı.

ρ̄'nun standart eğimi her yıl negatif (−0,19 … −0,36). Yani yüksek eş hareket daha düşük olasılık veriyor; bu, Preis ve ark.'nın eşzamanlı stres sezgisinin tersi.

Tüm 1760 gün:
- Brier: 0,136813 → 0,138866 (kötüleşiyor).
- MCB: 0,004524 → 0,006882 (kötüleşiyor).

Sabit 670 ortak gün:
- DSC artıyor: birlikte 0,001062 → 0,001073; 2019-21 0,000831 → 0,001582; 2022-25 0,002279 → 0,002747.
- MCB kötüleşiyor: birlikte 0,001921 → 0,004840.
- Brier kötüleşiyor: birlikte 0,108268 → 0,111176.

Yıllık Brier 7 yılın 3'ünde iyileşiyor: 2019, 2022, 2025. En büyük kötüleşme 2021'de (+0,0170).

Hesap (temiz günlerde p ≥ 0,20 → 20 seans yarım):
- Temiz günlerin 164'ünde eşik kararı değişiyor.
- Genişlik: 1226,98 $, 42 emir. Yeni model: 1156,455 $, 58 emir, ücret 111,64 $.
- DD iki modelde de −20,90.
- RV 1599,54 $; al-tut 1438,77 $.

Ortak ölçüt (Brier ve MCB, iki kesit, iki gün kümesi; genişlik, VIX ve RV'ye karşı) geçmiyor. Kural bağlanmaz.

### 500 $ son değer farkının maliyet ayrıştırması (risk21bn tekrarı, denetim/maliyet_ayristirma_kontrol.py → sonuc/maliyet_ayristirma.txt)
#71'deki sinyaller ve işlem günleri değiştirilmedi. Her kural ve her başlangıç dört ücret ayarıyla yeniden hesaplandı:
- brüt (ücretsiz),
- yalnız %0,1 oran,
- yalnız 1,50 $ sabit ücret,
- net (ikisi birlikte).

İki kural arasındaki fark brüt, sabit ücret ve oran payına bölündü. Ücretler hangi sırayla eklenirse farklı pay çıkacağı için iki ekleme sırasının ortalaması alındı (Shapley).

Bağımsız kod ilk_alarm.defter2'nin ücret parametrelerini kullanıyor. Doğrulamalar:
- 7 kural × 20 başlangıç × 4 ayak = 560 son değer.
- Brüt ayak her yolda, ağırlık değişimleri arasında al-tut çarpımıyla 1 $ içinde tutuyor.
- Üçüncü tarafın betiği bizim sektor_korelasyon_kontrol.py'mizle çapraz denetim yaptı: 560/560 son değer birebir eşit, çıktı aynı.

Genişlik − korelasyonlu model (ortalama $):
- Net fark 70,74. Brüt 29,97, sabit ücret 31,50, oran 9,27.
- Net fark 20/20 başlangıçta pozitif (69,40 … 73,43).
- Maliyetler 20/20 başlangıçta farkın yarısından fazlasını açıklıyor.
- Yani korelasyonlu modelin geride kalmasının çoğu, fazladan 16 emrin ücretinden geliyor.

VIX, pasif al-tuta karşı:
- Brütte 20/20 başlangıçta pasiften iyi (fark +34,77 $).
- Nette 0/20 (net −91,37 $; sabit ücret 97,27, oran 28,87).
- VIX zamanlamasının brüt kazancını ücretler tamamen siliyor.

RV, pasife karşı: brütte (+237,92 $) ve nette (+161,97 $) 20/20 başlangıçta iyi.

VIX'e karşı vade, kredi ve genişlik: farkın kaynağı brüt; maliyet payı 0/20.

Sonuç: kural bağlanmaz.

### Ortalama SPY payıyla eşlenmiş statik hesap (risk21bo tekrarı, denetim/agirlik_esleme_kontrol.py → sonuc/agirlik_esleme.txt)
Soru: kuralın zamanlaması, ortalama SPY payının ötesinde bir şey katıyor mu? Bunu görmek için her kural için bir "statik eş" kuruldu.
- Statik eş, ilk işlem günü tek seferde alıyor, sonuna kadar tutuyor ve son gün satıyor.
- Adet sayısı (6 basamak), gerçekleşen ortalama payı kuralınkini aşmayan en büyük değer.
- Kuralın gerçekleşen payı beta_ayristirma'daki defter_pay ile hesaplandı; nav defter2 ile denetlendi.
- Statik eşin adedi kendi ikili aramamızla bulundu. Eşleme hatası en çok 1,1e-5.

Bütün sayılar üçüncü tarafınkiyle aynı.

RV, tam dönem:
- Ortalama pay %93,69.
- Medyan son değer: RV 1599,54 $, statik eş 1345,095 $.
- 20/20 başlangıçta RV önde.

2020 ve 2022 getirileri çıkarılınca:
- Ortalama pay: kural %96,74, ilk statik eş %94,06.
- Kural hâlâ 20/20 başlangıçta önde (medyan log fark +0,026).
- Ama bu aralığa göre statik eş yeniden eşlenince fark −%0,40'a dönüyor; yalnız 1/20 başlangıçta pozitif.
- Ölçüt (üç farkın üçü de 15/20'de pozitif) geçmiyor.

Diğer modeller:
- VIX ve kredi tam dönemde 20/20 önde, ama 2020 ile 2022 çıkarılınca 0/20.
- Vade 0/20; genişlik tam dönemde 1/20.

Brüt zamanlama katkısı (yıllık) bütün modellerde pozitif: RV +0,029, VIX +0,022.

Sonuç: RV'nin pasif eşine üstünlüğü büyük ölçüde 2020 ve 2022'den geliyor. Bu iki yıl dışında, aynı ortalama payı sabit tutmak RV'yi yakalıyor. Kural bağlanmaz.

### #74 (risk21bp): 2026 eğitim dışı yıl (araştırmada kısmen kullanılmış), statik eşe karşı
Soru: 2016-25'te seçilen kural (temiz günde p ≥ 0,20 → 20 seans yarım pay) eğitim dışı 2026'da (2 Oca – 11 Ara, 238 seans; yıl daha önceki bir sınamada kullanıldığı için araştırmada kısmen görülmüş) işe yarıyor mu? Modeller yalnız etiketi 2026'dan önce biten 4420 günle eğitildi; parametre ayarı yok. Karşılaştırma: #73'teki RV gerçekleşen ortalama payı (2019-25, 20 başlangıç medyanı 0,9369301) ilk gün sabitlenen al-tut; 500 $, 1,50 $ + %0,1, Decimal defter. Puan yalnız olgun etiketlerle (217 gün, 37 pozitif, son 11 Kas).
Bağımsız tekrar: `denetim/yil2026_kontrol.py` (özellikler etiketi olmayan günler için aynı tanımla yeniden kuruldu, 2008-26 ortak günlerde eski özelliklerle birebir) → `sonuc/yil2026.txt`. Üçüncü tarafın betiği de olduğu gibi çalıştırıldı; tüm sayılar aynı.
- Tahmin (olgun 217 gün, Brier / MCB / ECE10): VIX 0,13545 / 0,01183 / 0,0215; RV 0,14350 / 0,01588 / 0,0429; vade 0,13182 / 0,01453 / 0,0359; kredi 0,13488 / 0,01422 / 0,0185; genişlik 0,13631 / 0,01072 / 0,0200. Vade Brier'de en iyi ama kalibrasyonu VIX'ten kötü; RV en kötü Brier.
- Hesap (20 başlangıç medyanı; son $, en derin düşüş, Sharpe0): RV 512,265 / −%11,46 / 0,248; statik eş 508,805 / −%10,82 / 0,203; al-tut 509,60 / −%11,46 / 0,211; VIX, kredi, genişlik 508,84 / −%11,46 / 0,205 (aynı emirler); vade 503,715 / −%11,12 / 0,128 (10 emir, 18,13 $ ücret).
- RV − statik: son değer ve Sharpe0 20/20 iyi, düşüş 0/20 (RV hiçbir başlangıçta daha sığ değil) → birlikte 0/20, ölçüt (≥15/20) GEÇMEDİ. RV − al-tut: düşüş 5/20.
- Okuma: 2026'da kuralın tek işi yıl içi düşüşte payı yarıya indirmek; en derin düşüş tam paylı dönemde geldi, RV onu al-tut kadar yaşadı. Statik eşin daha sığ düşüşü yalnız %6 nakitten. Fark küçük (son değerde +3,46 $, %0,7), tek yıl, 37 pozitif etiket: ne iyi ne kötü kanıt. Kural önerilmiyor; durum değişmedi.

### #75 (risk21bq): temiz gün filtresi düşüşte korumayı bastırıyor mu?
Soru: RV kuralındaki filtre (son 20 seansta önceki 20 seans zirvesinin ≤ %95'i kapanış varsa yeni yarım blok açılmaz) 2026'nın 6 Eki – 20 Kas düşüşünde korumayı engelledi mi, filtre tümden kalkarsa ne olur? Tahminler #74 ile aynı (donmuş), 500 $, 1,50 $ + %0,1, Decimal defter, 20 başlangıç. Ölçüt (üçüncü taraf): filtresiz ("ham"), RV'ye göre hem düşüş hem Sharpe0 daha iyi ≥ 15/20, iki dönemde de.
Bağımsız tekrar: `denetim/filtre_kontrol.py` → `sonuc/filtre.txt`. Üçüncü tarafın betiği bu ortamın pandas 3.0.5'inde salt okunur dizi hatası verdi; tek satırlık `.copy()` yamasıyla koşuldu, tüm sayılar aynı.
- Tanı (2026, ilk başlangıç): al-tut düşüşü 6 Eki → 20 Kas −%11,46. Bu düşüşe etki edebilecek 33 kararın 10'unda RV p ≥ 0,20 ve 10'u da filtreyle engellendi. İlk eşik üstü gün 5 Kas (p 0,2225), aynı gün yılın en kötü SPY günü; dolum günü 6 Kas'ta SPY zirveden zaten −%5,62'deydi.
- Filtre kalkarsa (20 başlangıç medyanı; son $, düşüş, Sharpe0): 2026 RV 512,265 / −%11,46 / 0,248 → ham 494,82 / −%8,88 / −0,022 (19/20 başlangıç zararda); 2019-25 RV 1599,54 / −%20,89 / 1,079 → ham 1058,245 / −%20,90 / 0,896.
- Ham − RV (düşüş ve Sharpe birlikte): 2019-25 0/20, 2026 0/20 (2026'da düşüş 20/20 iyi ama son değer ve Sharpe 0/20) → ölçüt GEÇMEDİ.
- Sonradan tanı (seçim için kullanılamaz): yalnız 5 Kas bloğu açılsaydı 513,855 $ / −%9,55 / 0,284 (RV'den +1,60 $). Bunu önceden seçmenin yolu yok; filtresiz kural ilk başlangıçta dört blok açıyor (31 Mar, 29 Haz, 5 Kas, 4 Ara; 29 Haz RV'de de var) ve toplamda son değer düşüyor.
- Okuma: filtre 2026 düşüşünde gerçekten korumayı engelledi, ama kaldırmak iki dönemde de hesabı bozuyor. Filtre kalsın; kural önerisi değişmedi.

### #76 (risk21br): ilk %5 ihlalinden sonra ek düşüşü kredi göstergesi öngörüyor mu?
Soru: SPY ilk kez %5 ihlal ettiğinde (önceki 20 seansta ihlal yok) sonraki 20 seansta ertesi kapanışa göre bir %5 daha düşüş olacak mı; VIX+kredi (HYG/IEF 20 günlük değişim) bunu VIX ve RV'den iyi öngörüyor mu? Modeller yalnız etiketi olay yılından önce biten geçmiş ilk ihlal olaylarıyla (2008-05 sonrası; 2019'da 20 olay, 2026'da 36) eğitildi. Birincil ölçüt (üçüncü taraf): kredi Brier ve MCB'de hem VIX'ten hem RV'den düşük, 2019-22 ve 2023-25'te. Ekonomik ölçüt: mevcut kural + olay günü olasılık ≥ 0,20 ise ek yarım blok; son, düşüş, Sharpe0 üçü de mevcut kuraldan iyi ≥ 15/20.
Bağımsız tekrar: `denetim/ilk_ihlal_kontrol.py` → `sonuc/ilk_ihlal.txt`. Üçüncü tarafın betiği olduğu gibi çalıştı; olay tablosu, skorlar ve defter sayıları birebir aynı. #75 betiğinin pandas düzeltmesi (a7079e72, tek satır `to_numpy(copy=True)`) de koşuldu; çıktı yamalı koşuyla aynı.
- Olaylar: 2019-25'te 16 ilk ihlal, 4'ünde ek %5 düşüş (2020-02-25, 2022-04-12, 2022-08-26, 2025-03-04); 10'unda 20. seans ertesi kapanışın üstünde. 2026'da 2 olay (20 Mar'ta ek düşüş yok, 5 Kas'ta var).
- Brier / MCB 2019-25: VIX 0,19507 / 0,0284; RV 0,20162 / 0,0610; kredi 0,20853 / 0,0313; vade 0,20217 / 0,0236; genişlik 0,22835 / 0,0409; geçmiş sıklık (taban) 0,19497 / 0,0075. Hiçbir model sabit geçmiş sıklığı Brier'de geçmiyor.
- Kesitler: kredi 2019-22'de en kötü ikinci (0,2510 / 0,0510; VIX 0,2265 / 0,0550), 2023-25'te Brier en iyi (0,1378) ama MCB VIX'ten kötü (0,0266 vs 0,0094) → birincil ölçüt GEÇMEDİ.
- Kredi ≥ 0,20 (2019-25): 3 alarm, 3'ü de yanlış; 4 ek düşüşün 0'ı yakalandı.
- Hesap (20 başlangıç medyanı; son $, düşüş, Sharpe0): 2019-25 mevcut kural 1599,54 / −%20,89 / 1,079; + kredi alarmı 1481,335 / −%20,90 / 1,024 (son farkı medyanı −118,205 $); + VIX 1503,73; + RV 1585,45; al-tut 1438,77. Kredi − kural üçü birden 0/20. 2026 (tanı, 2 olay): + kredi 492,21 / −%9,58 / −0,067 (19/20 zararda) vs kural 512,265; düşüş 20/20 iyi, son ve Sharpe 0/20.
- Okuma: 16 olayda 4 pozitif; ilk ihlalden sonra ek düşüşü hiçbir gösterge geçmiş sıklıktan iyi öngörmüyor. Kural değişmedi.

### #77 (risk21bs): net zarar çoğunlukla ara düşüşsüz mü, vade net zararı öngörüyor mu?
Soru: 20 seanslık tek başına 500 $ gidiş-dönüşün (ertesi kapanışta tam alım, 20 seans sonra satış; 1,50 $ + %0,1) net zararı, mevcut %5 ara düşüş etiketinden ne kadar farklı, ve VIX+vade bu net zararı VIX, RV ve geçmiş sıklıktan iyi öngörüyor mu? Modeller yıllık, yalnız etiketi yıl başından önce biten günlerle; puan temiz günlerde. Birincil ölçüt (üçüncü taraf): vade Brier ve MCB'de üçünden de düşük, 2019-22 ve 2023-25. Ekonomik: mevcut RV blokları yalnız tahmini net zarar ≥ %50 ise kalsın.
Bağımsız tekrar: `denetim/net_zarar_kontrol.py` → `sonuc/net_zarar.txt`. Üçüncü tarafın betiği olduğu gibi çalıştı; tüm sayılar aynı, bir istisna: 2026 ekonomik satırında "DD kazanılan 8/20" kayan nokta gürültüsü (iki kuralın düşüşü −%11,4595, fark ≤ 2e-14). Toleransla 0/20.
- 2019-25, 1100 temiz gün: %5 ara düşüş 147, net zarar 439. Net zararların 297'sinde (%67,7) ara düşüş yok; 91'i masraf öncesi eksi değil (yalnız masraf zararı). Ara düşüş olup net zarar olmayan 5. Örtüşmeyen 20'li gruplarda ara düşüşsüz pay medyanı %66,2 (%50–%82,6).
- Net zarar Brier / MCB (2019-25): VIX 0,240980 / 0,001449; RV 0,241233 / 0,001700; vade 0,242201 / 0,003690; kredi 0,241152 / 0,003315; genişlik 0,240707 / 0,005006; geçmiş sıklık 0,240795 / 0,000978. Vade iki kesitte de sıklıktan kötü → birincil ölçüt GEÇMEDİ. Genişliğin Brier'i sıklıktan 0,00009 iyi, MCB'si kötü; betimsel.
- Ekonomik: %50 vetosu 2019-25'in 74 aday gününün tümünü, 2026'nın 5'ini eliyor → kural al-tut olur (1438,77 vs 1599,54). Üstünlük 0/20.
- 2026 (tanı): 186 temiz gün, 125 net zarar, 96'sı ara düşüşsüz.
- Okuma: 20 seanslık net zarar büyük ölçüde masraf ve küçük oynamalardan; hiçbir gösterge sıklıktan iyi değil. Mevcut etiket (%5 ara düşüş) değişmedi.

### #78 (risk21bt): bir kapanış gecikme ve tek dönemin ağırlığı
Soru: savunma geçişlerinin ikisi de (yarıya iniş ve geri alım) bir kapanış geç yapılırsa kural dayanıyor mu; kazanç kaç yarım döneme dayanıyor? Sinyaller dondurulmuş; 500 $, 1,50 $ + %0,1, Decimal defter, 20 başlangıç. Ölçüt (üçüncü taraf): gecikmeli RV son, DD, Sharpe0 üçü de al-tuttan iyi ≥ 15/20 (2019-25). #79 ile birlikte `denetim/gecikme_kontrol.py` → `sonuc/gecikme.txt`; üçüncü tarafın iki betiği de olduğu gibi çalıştı, tüm sayılar aynı. #77 düzeltmesi (953be432, karşılaştırmaya 1e-9 tolerans) de koşuldu: tek fark 2026 "DD 8/20" → 0/20.
- RV'nin 2019-25 ilk başlangıçtaki 10 yarım dönemi tek tek kaldırılınca geri alım günündeki net etki: 4'ü artı (Şub–Mar 2020 +67,26 $, Nis 2022 +47,00, Ağu 2022 +22,36, Şub 2023 +24,04), 6'sı eksi (en kötü May–Tem 2020 −40,18). Dönem sonunda Şub–Mar 2020 tek başına +206,98 $.
- 20 başlangıç medyanı (son $, DD, Sharpe0): al-tut 1438,77 / −%33,72 / 0,870; RV 1599,54 / −%20,89 / 1,079; RV +1 kapanış 1611,825 / −%21,06 / 1,088 (al-tuttan üçü birden 20/20 → ölçüt GEÇTİ). En faydalı dönem (her başlangıçta Şub–Mar 2020) çıkarılınca RV 1407,155 / −%33,72 / 0,885: al-tutun altında.
- Diğer modeller +1 ile de al-tutu üçü birden geçmiyor (0/20). 2026: RV +1 507,64 (geri alım gecikince Tem bloğu −2,05 $), al-tut 509,60; 0/20.
- Okuma: bir kapanış gecikme kuralı bozmuyor, ama kuralın al-tuta üstünlüğü büyük ölçüde tek bir olaya (Şub–Mar 2020) dayanıyor.

### #79 (risk21bu): satış ve geri alım gecikmesi ayrı ayrı
Soru: satışta ve geri alımda 0 ya da 1 ek kapanış gecikmesinin dört birleşimi; ölçüt (üçüncü taraf): dördü birden son, DD, Sharpe0'da al-tuttan iyi ≥ 15/20, 2019-25 ve 2021-25 (2020 sonrası, yine de daha önce kullanılmış veri).
- 2019-25 (son / DD / Sharpe0): taban 1599,54 / −20,89 / 1,079; satış+1 1602,075 / −21,06 / 1,080; alım+1 1609,36 / −20,89 / 1,088; ikisi+1 1611,825 / −21,06 / 1,088; al-tut 1438,77. Dördü birden 20/20.
- 2021-25 (500 $ ile sıfırdan): taban 978,54 / −18,84 / 0,920; satış+1 974,19; alım+1 988,08; ikisi+1 983,615; al-tut 958,115 / −24,50 / 0,852. Dördü birden 20/20 → ölçüt GEÇTİ.
- 2026 (betimsel): taban 512,265; satış+1 511,91; alım+1 507,985; ikisi+1 507,64; al-tut 509,60. Düşüşler eşit (−%11,46), 0/20.
- Okuma: 2019-25 ve 2021-25'te uygulama gecikmesi sonucu değiştirmiyor; 2021-25'te kazanç 2020'siz de var ama küçük (+20 $, %4 / 5 yıl) ve DD farkından geliyor. 2026'da kural al-tutla aynı düşüşü yaşadı. Veri tekrar kullanıldığı için kural önerisi değişmedi.

### #80 (risk21bv): 2021-25 üstünlüğü 2022 dışında da var mı?
Soru: #79'da 2021-25'te RV'nin al-tuta üstünlüğü 2022'den mi geliyor? Al-tuta göre göreli servet (log oranı, günlük farklarla yıllara tam bağlanır) yıllara bölündü; ayrıca 2022'ye değen yarım dönemler (çıkış getirisi dahil) tamamen kaldırılıp ücretler defterde yeniden hesaplandı. Ölçüt (üçüncü taraf): RV'nin dört gecikme birleşiminin hepsinde hem 2022 dışı göreli büyüme hem kaldırılmış dönemli göreli sonuç > 0, aynı başlangıçta ≥ 15/20. Sinyaller dondurulmuş.
Bağımsız tekrar: `denetim/yil2022_kontrol.py` → `sonuc/yil2022.txt`. Üçüncü tarafın betiği olduğu gibi çalıştı; tüm sayılar aynı.
- 2021-25 RV (gecikmesiz) al-tuta göre göreli %, 20 başlangıç medyanı: 2021 −4,32; 2022 +7,20; 2023 +0,82; 2024 0; 2025 −1,24 → 2022 dışı −4,73, tümü +2,13. Dört gecikmede de 2022 dışı −4,7…−5,1.
- 2022'ye değen yarım dönemler kaldırılınca son değer 978,54 → 938,95 (al-tut 958,115), düşüş −%18,84 → −%24,50 (al-tutla aynı). Diğer gecikmelerde 932,4–943,8. Ölçüt 0/20 → GEÇMEDİ.
- 2023-25 sıfırdan (2022 yok, betimsel): RV 895,40 / −%18,85 / 1,385; al-tut 886,675 / −%18,76 / 1,343. Göreli +%0,98 (gecikmelerde +0,29…+1,44), düşüş al-tuttan biraz derin.
- Uygun günlerde (temiz & olgun) Brier / MCB 2021-25 (816 gün): RV 0,103725 / 0,005596; VIX 0,109902 / 0,003209; vade 0,110409, kredi 0,110019, genişlik 0,110703 → hiçbiri VIX Brier'ını geçmiyor. 2023-25 (536): RV 0,093155, VIX 0,094264.
- Okuma: #79'daki 2021-25 üstünlüğü 2022'nin ayı piyasasından geliyor; 2022 dışında kural al-tutun gerisinde (2021'de −%4,3). Kural önerisi değişmedi.

### #81 (risk21bw): sektörlerin 12 aylık yönü RV modeline eklenince
Soru: RV modeline 9 sektör ETF'sinden son 252 seansta yükselenlerin payı eklenirse yanlış alarm azalır mı? Model [log RV20, trend] lojistik, yıllık, yalnız geçmiş etiketle. Birincil (üçüncü taraf): temiz olgun günlerde Brier ve MCB RV'den düşük, 2019-22 ve 2023-25. Ekonomik: her kesitte sıfırdan 500 $, son ve Sharpe0 yüksek, DD daha derin değil; hem RV'ye hem al-tuta ≥ 15/20.
Bağımsız tekrar: `denetim/sektor_trend_kontrol.py` (kendi standart + lojistik kurulumu) → `sonuc/sektor_trend.txt`. Üçüncü tarafın betiği olduğu gibi çalıştı; tüm sayılar aynı.
- 2019-22 (564 gün, 92 pozitif): Brier 0,133642 → 0,133407, MCB 0,008059 → 0,011420 (kötü). p ≥ 0,20 yanlış alarm günü 49 → 36, doğru alarm 22 → 28. Ama Şub–Mar 2020 bloğu kayboluyor (RV'de bu blok tek başına +110,80 $): 500 $'dan son 861,895 → 773,13, DD −%20,89 → −%33,72 (al-tut 774,945 / −%33,72).
- 2023-25 (536 gün, 55 pozitif): Brier 0,093155 → 0,093310, MCB 0,004581 → 0,006628 (ikisi de kötü). Son RV 895,40, aday 881,87, al-tut 886,675.
- Birincil ölçüt iki kesitte de GEÇMEDİ; ekonomik ortak 0/20 (her iki kesit). 2026 (tanı): aday RV ile aynı bloğu açıyor (512,265).
- Okuma: 12 aylık sektör yönü yanlış alarmı azaltıyor ama 2020 gibi hızlı çöküşlerde korumayı siliyor. Kural değişmedi.

### #82 (risk21bx): olasılık × kayıp büyüklüğü
Soru: RV olasılığı sabit tutulup kaybın büyüklüğü (t+1 kapanışına göre 20 seanstaki en kötü kapanış kaybı, %5 altıysa 0) VIX ve vadeyle kestirilirse beklenen kayıp daha iyi ölçülür ve koruma daha iyi zamanlanır mı? Büyüklük yıllık, yalnız geçmiş kayıp günlerinde en küçük kareler, [%5, %100]'e kırpılır. Birincil (üçüncü taraf): vade beklenen kayıp MSE'si sabit ortalamadan ve VIX'ten düşük, 2019-22 ve 2023-25. Ekonomik: temiz günde beklenen kayıp ≥ 0,20 × eğitim ortalaması → 20 seans yarım; RV'ye ve al-tuta ≥ 15/20.
Bağımsız tekrar: `denetim/kayip_buyukluk_kontrol.py` (kendi en küçük kareler çözümü) → `sonuc/kayip_buyukluk.txt`. Üçüncü tarafın betiği olduğu gibi çalıştı; tüm sayılar aynı.
- Beklenen kayıp MSE (yüzde puan²): 2019-22 sabit 20,066 → vade 20,188 (kötü; VIX 20,376); 2023-25 sabit 4,581 → vade 4,414 (iyi; VIX 4,435). İki kesitte birden değil → birincil GEÇMEDİ.
- Aday günleri RV kuralından temiz günlerde 34 (2019-22) ve 11 (2023-25) gün farklı.
- 500 $ medyan son (DD): 2019-22 RV 861,895 (−%20,89), aday 830,49 (−%24,50), al-tut 774,945; 2023-25 RV 895,40, aday 837,075 (−%19,72), al-tut 886,675. 2023-25 ilk başlangıçta adayın 3 bloğunun her biri tek başına eksi (−0,53; −29,14; −20,67 $). Ekonomik ortak 0/20 iki kesitte de.
- 2026 (tanı): vade MSE 7,464, sabit 7,878; aday hiç blok açmıyor (509,60 = al-tut).
- Okuma: büyüklük kestirimi sabit ortalamayı tutarlı biçimde geçmiyor; tetik olarak kullanılınca RV kuralından kötü. Kural değişmedi.

### #83 (risk21by): sektör teyitli kademeli geri alım
Soru: RV alarmı ve 20 seans takvimi aynı kalırken, yarım dönem içinde SPY ve 9 sektör ETF'sinden en az 5'i önceki 5 kapanışın en yükseğini aşınca pay %50'den %75'e çıkarılırsa (o gün karar, ertesi kapanışta işlem) sonuç iyileşir mi? Denetim: yalnız SPY teyidi. Ölçüt (üçüncü taraf): son ve Sharpe0 yüksek, DD daha derin değil, hem RV'ye hem al-tuta ≥ 15/20; 2019-22 ve 2023-25 ayrı ayrı sıfırdan.
Bağımsız tekrar: `denetim/kademeli_geri_alim_kontrol.py` (kendi kademe ve ağırlık kurulumu, defter2) → `sonuc/kademeli_geri_alim.txt`. Üçüncü tarafın betiği olduğu gibi çalıştı; tüm sayılar aynı.
- 500 $ medyan son (DD): 2019-22 RV 861,895 (−%20,89), kademeli 796,105 (−%27,15), yalnız SPY 782,38, al-tut 774,945; 2023-25 RV 895,40, kademeli 882,585, al-tut 886,675. Ortak 0/20 iki kesitte de.
- İlk başlangıçlarda 9 ek alımın 6'sı son bakiyeyi düşürüyor; en büyüğü 5 Mar 2020 (−53,51 $: 2020 çöküşünün ortasında pay artırıldı). Artılar: 11 May 2020 +16,03, 12 Mar 2021 +8,58, 22 Oca 2025 +0,72.
- 2026 (tanı): geniş teyit hiç tetiklenmiyor (RV ile aynı, 512,265); yalnız SPY bir ek alımla 507,99.
- Okuma: kısa vadeli sektör toparlanması düşüşün bittiğini göstermiyor; erken geri alım korumayı bozuyor. Kural değişmedi.

### #84 (risk21bz): savunma dönemindeki nakde bono faizi
Soru: 500 $ RV hesabında yarım dönemlerde nakitte duran para 91 günlük bonoya konsaydı faiz, iki ek emrin (1,50 $ + %0,1) maliyetini karşılar mıydı? Oran: karar gününden önceki seansın ^IRX iskontosu, dönem boyunca sabit; gerçek BIL/SGOV fiyatı, fon gideri, vergi yok. Ölçüt (üçüncü taraf): dönemler toplamı net fark > 0, ≥ 15/20 başlangıç, 2019-22 ve 2023-25.
Bağımsız tekrar: `denetim/nakit_faiz_kontrol.py` (bono getirisi fiyat oranından, nakit defterin kendi payından) → `sonuc/nakit_faiz.txt`. Üçüncü tarafın betiği olduğu gibi çalıştı; tüm sayılar aynı.
- Dönem başına (ilk başlangıç): 2020-21 oranları %0,04–%1,5 → bono getirisi %0,003–%0,12, net −3,26…−4,01 $; 2022 sonu–2025 oranları %4,1–%4,6 → %0,17–%0,38, net −2,37…−3,16 $. Hiçbir dönem artı değil.
- Dönem toplamı medyanı: 2019-22 −26,83 $ (makassız −20,24), 2023-25 −4,99 $ (makassız −3,68); artı başlangıç 0/20 her ikisinde → ölçüt GEÇMEDİ. 2026: −2,74 $.
- Sınır: sonuç 500 $ hesaba bağlı; 3 $ sabit ücret baskın. Örnek: 2023-02 dönemi (%0,378 getiri) için başa baş nakit ≈ 1.694 $ (makaslı). Daha büyük hesapta ya da emirsiz faiz ödeyen nakit hesabında sonuç tersine dönebilir; bu sınanmadı.
- Okuma: 500 $ ölçeğinde nakdi bonoya taşımak ücretini çıkarmıyor. Kural değişmedi.

### #85 (risk21ca): savunmayı yalnız hafta sonlarına yoğunlaştırmak
Soru: RV savunması sürerken pay yalnız cuma kapanışından sonraki seansın kapanışına kadar %50 olsa (cuma kapanışında satış, sonraki seans kapanışında geri alım; tatil pazartesileri dahil, kapalı cuma atlanır) sonuç iyileşir mi? Açılış fiyatı olmadığı için gece/gün içi ayrılamıyor. Ölçüt (üçüncü taraf): son ve Sharpe0 yüksek, DD daha derin değil, hem al-tuta hem RV'ye ≥ 15/20; 2019-22 ve 2023-25.
Bağımsız tekrar: `denetim/cuma_kontrol.py` → `sonuc/cuma.txt`. Üçüncü tarafın betiği olduğu gibi çalıştı; tüm sayılar aynı.
- 2019-22 (ilk başlangıçta 31 cuma aralığı, 15'inde SPY düştü): cuma 715,58 $ / −%29,18 / 0,529 (64 emir, 118,97 $ ücret); al-tut 774,945, RV 861,895. Net fark al-tuta −59,37 $, RV'ye −146,32 $.
- 2023-25 (8 aralık, 4 düşüş): cuma 857,435 / −%19,47; al-tut 886,675, RV 895,40. Net fark al-tuta −29,24 $, RV'ye −37,97 $.
- Masrafsız (günlük hedef paylı brüt): cuma al-tuttan 20/20 iyi (+71,58 / +13,07 $) ama RV'den 0/20 (−47,71 / −6,23 $). Ücretler farkı silip ters çeviriyor. Ortak 0/20 iki kesitte de → GEÇMEDİ. 2026: 501,86 (al-tut 509,60, RV 512,265).
- Okuma: hafta sonu riskinden kaçınmak masrafsız bile 20 seanslık yarım bloktan kötü; 500 $'da emir ücreti bunu büsbütün zarara çeviriyor. Kural değişmedi.

### #86 (risk21cb): tek cuma ve 20 seanslık tahmin bloğuna duyarlılık
Soru (geriye dönük tanı, kural değişmez, yeniden eğitim yok): (1) #85'in cuma savunmasında en yararlı tek cuma kapatılınca masrafsız üstünlük al-tuta karşı sürüyor mu? Ölçüt (üçüncü taraf): brüt fark ≥ 15/20 başlangıçta artı, 2019-22 ve 2023-25. (2) Her modelde VIX'e göre Brier kazancı en büyük 20 ardışık seans çıkarılınca model VIX'i hâlâ geçiyor mu?
Bağımsız tekrar: `denetim/tek_cuma_blok_kontrol.py` → `sonuc/tek_cuma_blok.txt` (her cuma tek tek kapatılır, brüt doğrudan çarpımla, net Decimal defter2 ile; pencere döngüyle, MCB kendi PAV'ımızla). Üçüncü tarafın betiği olduğu gibi çalıştı; tüm sayılar aynı.
- (1) En yararlı cuma 20 başlangıcın hepsinde aynı gün: 2019-22'de 13 Mart 2020 (ertesi seans SPY −%10,94), 2023-25'te 17 Şubat 2023 (−%2,01). Çıkarılınca brüt fark medyanı +71,58 → +22,28 $ ve +13,07 → +3,90 $; yine 20/20 artı → birincil ölçüt GEÇTİ. Net fark 0/20 (−100,87 / −32,13 $). 2026: 10 Temmuz, +0,36 brüt, net −6,39.
- (2) Çıkan pencere ve kalan günlerde BS (VIX → model): 2019-22 RV 0,12184 → 0,11627 (hâlâ iyi), term/credit/breadth kötü. 2023-25 RV (16 Ağu–13 Eyl 2023 çıkınca) 0,082100 → 0,082126 (kötü), yalnız kredi 0,071934 → 0,071912 (0,00002 iyi; 2019-22'de kötü). İki dönemde birden VIX'i geçen model yok.
- Okuma: cuma savunmasının brüt üstünlüğü tek bir günden (Mart 2020) çok büyük pay alıyor ama tamamen ona bağlı değil; net sonuç (500 $'da ücret) değişmiyor: medyan net son değer 674,11 / 854,56 $, yani al-tutun medyan olarak 100,87 ve 32,13 $ gerisinde (mutlak kayıp değil). RV'nin 2023-25 Brier üstünlüğü tek bir ayın (Ağustos-Eylül 2023) eseri. Pencere seçimi sonuca bakılarak yapıldığı için bu bir tanıdır, sınama değil. Kural değişmedi.

### #87 (risk21cc): örtüşen düşüş pencerelerini küme başına eşit ağırlıkla RV eğitimi
Soru: Uzun satış dalgaları (bir kümede 120'ye kadar örtüşen pozitif gün) günlük RV eğitimine baskın mı? Her yıllık eğitimde yalnız kesinleşmiş etiketler; etiket pencereleri örtüşen pozitifler bir küme, her kümeye eşit toplam ağırlık (pozitif toplamı ve negatifler aynı). Ölçüt (üçüncü taraf): günlük BS ve MCB'de hem RV'den hem VIX'ten iyi, 2019-22 ve 2023-25; ekonomi: son ve Sharpe0 yüksek, DD daha derin değil, RV'ye ve al-tuta ≥ 15/20.
Bağımsız tekrar: `denetim/kume_agirlik_kontrol.py` → `sonuc/kume_agirlik.txt` (kümeleme döngüyle, lojistik regresyon kendi standartlaştırmamızla; ağırlıksız hali dondurulmuş RV olasılıklarıyla 1e-8 içinde aynı; MCB kendi PAV'ımızla; Decimal defter2). Üçüncü tarafın betiği olduğu gibi çalıştı; 72/72 satır aynı.
- Eğitim: 2019'da 463 pozitif / 20 küme, 2026'da 763 / 37; en büyük küme 120 gün.
- 2019-22 (564 gün, 92 pozitif, 10 küme): aday BS 0,13628 (RV 0,13364, VIX 0,14091), MCB 0,00245 (RV 0,00806). Kalibrasyon daha iyi ama ayırma gücü düştü, BS RV'den kötü.
- 2023-25 (536 gün, 55 pozitif, 6 küme): aday BS 0,09655 (RV 0,09315, VIX 0,09426), MCB 0,01037 → iki ölçüt de kötü.
- Olasılıklar sıkışıyor: temiz günlerde en yüksek aday olasılığı %19,91 / %19,55 (2026: %18,50), %20 eşiğine hiç ulaşmıyor → hiç alarm yok, sonuç al-tutla aynı (774,945 / 886,675 $). Ekonomi 0/20, birincil ölçüt GEÇMEDİ.
- Okuma: küme ağırlığı RV modelini düzeltmiyor; günlük RV'nin Brier üstünlüğü uzun satış dalgalarının ağırlığından da geliyor. Kural değişmedi.

### #88 (risk21cd): RV'nin Brier kazancı nereden geliyor
Soru: RV'nin VIX'e göre Brier üstünlüğü düşüşleri yakalamaktan mı, sakin günlerde yanlış alarmı azaltmaktan mı geliyor? Dondurulmuş olasılıklar; kazanç pozitif (düşüş penceresi) ve diğer günlere ayrılır; %20 eşiğinde ham alarm (soğuma öncesi); #87 kümeleri. Dar ölçüt (üçüncü taraf): RV'nin toplam BS'si VIX'ten düşük, pozitif günlerdeki kazancı > 0, alarmlı küme sayısı VIX'ten az değil; 2019-22 ve 2023-25.
Bağımsız tekrar: `denetim/brier_ayrisim_kontrol.py` → `sonuc/brier_ayrisim.txt` (gün gün döngüyle ayrıştırma, toplamın BS farkına eşitliği denetli; Decimal defter2). Üçüncü tarafın betiği olduğu gibi çalıştı; 73/73 satır aynı, tek fark aşağıda.
- 2019-22 (564 gün, 92 pozitif, 10 küme): kazanç 0,007265 = pozitif günler 0,000177 + diğer 0,007088 (%97,6'sı düşüş dışı günlerden). Yanlış alarm günü VIX 105 → RV 49; doğru alarm 18 → 22; alarmlı küme 6/10 → 6/10 (RV 2020-08 kümesini kaçırıyor, 2021-12'yi yakalıyor).
- 2023-25 (536 gün, 55 pozitif, 6 küme): kazanç 0,001109 = 0,000678 + 0,000431. Yanlış alarm 15 → 1, doğru 0 → 2, alarmlı küme 0/6 → 1/6 (yalnız Şubat 2023). Dar ölçüt GEÇTİ.
- MCB iki dönemde de RV'de kötü (0,00806 / 0,00458; VIX 0,00499 / 0,00267). 2026 tanısı: alarmlı küme RV 0/2, VIX 1/2, vade 2/2; RV'nin pozitif günlerdeki kazancı −0,01325.
- Ekonomi (al-tuta karşı son, Sharpe0 yüksek, DD derin değil): 2019-22 RV 20/20, 2023-25 0/20. 2026'da üçüncü taraf 12/20, bizim Decimal defterimiz toleranssız 15/20 buldu; fark DD'lerin eşit olduğu başlangıçlarda kayan nokta gürültüsü (±1e-14). 1e-9 toleransla 20/20.
- Okuma dönem dönem farklı. 2019-22: kazancın %97,6'sı düşüş dışı günlerden (bu tüm düşüş dışı günlerin payı); en az bir modelin %20 alarmı verdiği düşüş dışı günler tek başına toplam kazancın %62,1'i, yani yanlış alarm azalması ana kaynak. 2023-25: kazancın %61,1'i düşüş pencerelerinden; bunun %78,6'sı (+0,00053248) iki modelin de %20 altında kaldığı 53 düşüş gününden, eşik altındaki 465 düşüş dışı gün −0,00018742 ekliyor; iki modelin de alarm vermediği günlerin net payı toplam kazancın %31,1'i. Alarm yalnız 1/6 kümede (Şubat 2023).

### #89 (risk21ce): ilk %5 düşüş kapanışına girerken savunma açık mıydı
Soru: Her pozitif kümede (#87/#88 kümeleri) kapanışın bir kararın t+1 kapanışının %95'ine ilk indiği seanstan önceki kapanışta gerçekleşen SPY payı %60'ın altında mıydı (yarım pay + fiyat kayması)? Ölçüt (üçüncü taraf): RV'nin korunmuş küme sayısı ≥ VIX'in ve ≥ küme sayısının yarısı, ≥ 15/20 başlangıçta, 2019-22 ve 2023-25. 2026 tanı. Korunmuş olmak kaybın tamamından kaçınıldığı anlamına gelmez.
Bağımsız tekrar: `denetim/ilk_ihlal_pay_kontrol.py` → `sonuc/ilk_ihlal_pay.txt` (ihlal günü takvim taramasıyla, pay Decimal defter_pay'den q·f/nav). Üçüncü tarafın betiği olduğu gibi çalıştı; 91/91 satır aynı.
- Korunmuş küme (20 başlangıçta sabit): 2019-22 RV 3/10, VIX 5/10, vade 5/10, kredi 4/10, genişlik 5/10; 2023-25 RV 1/6, VIX 2/6, vade 3/6, kredi 2/6, genişlik 2/6. Ölçüt 0/20 iki dönemde → GEÇMEDİ. 2026: RV 0/2, VIX 1/2, vade 2/2.
- RV'nin ham alarm verdiği 7 kümeden 4'ünde (2020-06, 2022-04, 2022-08, 2023-03) ihlal öncesi pay ≈%50; diğer 3'ünde (Şubat 2020, Ocak 2022, Aralık 2022) alarm ihlalden sonra geldi ya da süresi dolmuştu, pay %100.
- Okuma: RV'nin Brier ve getiri üstünlüğü, düşüşün ilk sert gününe savunmalı girmekten gelmiyor; bu ölçüde VIX ve vade daha sık korumalı. Kümeler bağımsız değil, örneklem 16 küme. Kural değişmedi.

### #90 (risk21cf): vade savunmasının zamanlaması, aynı süreli rastgele takvimlere karşı
Soru: Vade modeli (VIX/VIX3M) ilk %5 ihlalden önce daha çok kümeyi koruyorsa (#89: 5/10, 3/6), bu zamanlamadan mı yoksa yalnızca çok gün savunmada kalmaktan mı? Her başlangıçta yıl yıl savunma bloklarının uzunluğu, sırası ve yıl uçlarındaki durum korunur, tam risk boşlukları rastgele dağıtılır (999 takvim). Ölçüt (üçüncü taraf): gözlenenden kesin az koruyan takvim oranı > %95, ≥ 15/20 başlangıçta, iki dönemde; eşitlik galibiyet sayılmaz. p değeri değil, geriye dönük eş takvim karşılaştırması.
Bağımsız tekrar: `denetim/esit_takvim_kontrol.py` → `sonuc/esit_takvim.txt` (kendi üretecimiz ve tohumumuz, bu yüzden dağılım olarak karşılaştırılır; pay kayan noktalı kendi defterimizle; Decimal defter_pay ile 240 yolda (her başlangıçta gözlenen + ilk 3 rastgele takvim) en büyük fark 2,09e-5 (2026, j=7), 86 yolda > 7e-6; sınır 1e-4; net son Decimal defter2). Üçüncü tarafın betiği olduğu gibi çalıştı; 67/67 satır aynı.
- 2019-22 (272 savunma günü medyanı): gözlenen 5/10, rastgele takvim ortalaması 3,04 (bizde 3,06); geride bırakılan takvim medyanı %91,34 (bizde %91,09; aralık 89-92); >%95 0/20.
- 2023-25 (160 gün): gözlenen 3/6, rastgele 1,33 (bizde 1,34); medyan %90,44 (bizde %90,19); 0/20 → GEÇMEDİ. 2026: %68,2 (bizde %68,7).
- Net: vade 714,21 / 816,65 $, al-tut 774,95 / 886,68 $; vade al-tuta 0/20.
- Okuma: vade rastgele yerleştirilmiş aynı süreli savunmadan biraz daha iyi zamanlanıyor (~%90. yüzdelik) ama eşiği geçmiyor; koruduğu kümelerin önemli kısmı yalnızca çok gün savunmada kalmasından. Getiride al-tutun gerisinde. Kural değişmedi.

### #91 (risk21cg): vade savunmasının masrafsız getirisi, önlenen düşüş ve kaçırılan yükseliş
Soru: Vade modeli (VIX/VIX3M) ücretler olmasa al-tutu geçer mi; savunmada önlenen düşüş kaçırılan yükselişten büyük mü? Gölge hesap ücretsiz, sürekli adetle: savunma başında hisse değerinin yarısı nakde, nakit savunma boyunca sabit, sonunda yeniden alım. Katkılar dönem sonu SPY dolarında; "eşleşen" savunma #89 ilk ihlal seansını kapsayan savunma. Ölçüt (üçüncü taraf): vade brüt farkı ≥ 15/20 başlangıçta artı, 2019-22 ve 2023-25.
Bağımsız tekrar: `denetim/brut_katki_kontrol.py` → `sonuc/brut_katki.txt` (gölge hesap gün gün, katkı toplamı + al-tut = gölge son değer denetli; net Decimal defter2). Üçüncü tarafın betiği olduğu gibi çalıştı; 82/82 satır aynı.
- Vade, 2019-22: önlenen +636,52, kaçırılan −651,58 $ → brüt −15,06 $ (eşleşen savunmalar −16,18, diğerleri +1,12); uygulama farkı −45,67; net −60,74 $. Brüt 0/20.
- Vade, 2023-25: önlenen +225,01, kaçırılan −264,57 → brüt −39,56 $ (eşleşen +26,66, diğerleri −66,23); net −70,03 $. Brüt 0/20 → GEÇMEDİ. 2026: brüt +7,88, net −5,89.
- Karşılaştırma: RV brüt +118,69 / +19,37 $ (20/20 ve 20/20), VIX +65,81 / −49,75.
- Tanım duyarlılığı: eşleşme kümenin tek ilk ihlaline göre. Her pozitif pencerenin kendi ilk ihlali sayılırsa 2019-22'de eşleşen +90,61 $, diğer −105,67 $ olur (ör. 25 Şubat–24 Mart 2020 savunması kümenin ilk ihlal kapanışında başladığı için ilk tanımda "diğer"de, ama 26-28 Şubat'ta örtüşen pencerelerin kendi ihlallerini kapsıyor); 2023-25 ve 2026 değişmiyor, brüt toplam ve ölçüt aynı. "Diğer" grubu "hiç ihlal yok" anlamına gelmez.
- Okuma: vadenin geride kalması yalnız ücretten değil; ücretsiz bile kaçırdığı yükseliş önlediği düşüşten büyük. 2023-25'te ilk ihlali yakalayan savunmalar kazandırıyor (+26,66) ama ihlalsiz savunmalar bunu silip geçiyor (−66,23). Kural değişmedi.

### #92 (risk21ch): VIX + göreli sektör genişliği
Soru: 9 SPDR sektör ETF'sinden son 20 seansta SPY'yi geçenlerin oranı (dar yükselişlerin işareti) VIX'e bilgi katıyor mu? Model: log VIX + bu oran, yıllık yeniden eğitim (yalnız kesinleşmiş etiketler). Ölçüt (üçüncü taraf): temiz günlerde BS ve MCB'de hem VIX hem RV'den iyi, 2019-22 ve 2023-25; ekonomi ayrıca: son ve Sharpe0 yüksek, DD derin değil, al-tuta ve RV'ye ≥ 15/20.
Bağımsız tekrar: `denetim/sektor_genislik_kontrol.py` → `sonuc/sektor_genislik.txt` (özellik, eğitim kümesi ve lojistik regresyon kendi kodumuzla; MCB kendi PAV'ımızla; Decimal defter2). Üçüncü tarafın betiği olduğu gibi çalıştı; 64/64 satır aynı. Yeni modelin olasılıkları için ilk karşı teyit bu tekrar.
- 2019-22: BS 0,141008 / MCB 0,005390 → VIX'ten iki ölçüte de kötü (0,140908 / 0,004990); RV'ye karşı BS kötü (0,133642) ama MCB daha iyi (0,008059). Alarm günü doğru 17, yanlış 99 (VIX 18 / 105).
- 2023-25: BS 0,092487 / MCB 0,002222 → VIX ve RV'den iyi; doğru 3, yanlış 13. İki dönemden yalnız birinde → GEÇMEDİ.
- Ekonomi (son, 20 başlangıç medyanı): 792,59 / 810,92 $; VIX'i 20/20 ve 20/20 geçiyor, RV'yi 0/20 (861,90 / 895,40), al-tutu 20/20 ve 0/20. Ortak 0/20. 2026: 491,03 $ (al-tut 509,60), MCB 0,0392.
- Tanı (ilk başlangıç): vade savunmalarının sinyal gününde sektör çoğunluğu SPY'yi geçiyordu: ilk ihlali kapsamayanlarda 2/7 ve 1/4, kapsayanlarda 1/5 ve 2/3 → ayırt etmiyor.
- Okuma: sektör genişliği VIX'i ekonomide iyileştiriyor ama RV'ye yetişmiyor; olasılık puanı dönemler arası tutarsız. Kural değişmedi. 76-92 birincil ölçütlerde 4 geçti (#78, #79, #86, #88), 13 geçmedi.

### #93 (risk21ci): VIX + sektör çiftlerinin ortak stresi
Soru: 9 sektör ETF'sinden çiftlerin aynı gün kendi alt %5 günlük getiri eşiğinin (önceki 252 seans) altında kalma oranı (36 çift, son 20 seans ortalaması) VIX'e bilgi katıyor mu? Model: log VIX + bu oran, yıllık yeniden eğitim. Ölçüt (üçüncü taraf): BS ve MCB'de hem VIX hem RV'den iyi, 2019-22 ve 2023-25; ekonomi ayrıca al-tuta ve RV'ye ≥ 15/20.
Bağımsız tekrar: `denetim/sektor_cift_stres_kontrol.py` → `sonuc/sektor_cift_stres.txt` (eşik, çift sayımı ve 20 seans ortalaması kendi döngülerimizle, pandas rolling olmadan; lojistik regresyon kendi standartlaştırmamızla; Decimal defter2). Üçüncü tarafın betiği olduğu gibi çalıştı; 58/58 satır aynı. Yeni modelin olasılıkları için ilk karşı teyit bu tekrar.
- 2019-22: BS 0,139623 / MCB 0,004102 → VIX'ten (0,140908 / 0,004990) iki ölçüte de iyi; RV'ye karşı BS kötü (0,133642), MCB iyi (0,008059). Alarm günü doğru 11, yanlış 68 (VIX 18 / 105).
- 2023-25: BS 0,093932 / MCB 0,002208 → VIX'ten iyi, RV'den BS'de kötü (0,093155). Yanlış alarm 15 → 4 ama doğru alarm 0. → GEÇMEDİ.
- Ekonomi (son, medyan): 709,80 / 844,58 $; al-tut 774,95 / 886,68, RV 861,90 / 895,40. Ortak 0/20. 2026: 510,39 $ (al-tut 509,60).
- Okuma: çift stresi VIX'in olasılık puanını biraz iyileştiriyor ama RV'ye yetişmiyor; getiride al-tutun gerisinde. Kural değişmedi. 76-93: 4 geçti (#78, #79, #86, #88), 14 geçmedi.

### #94 (risk21cj): #93 adayının eşikten bağımsız sıralama gücü (ortalama kesinlik)
Soru: #93'ün VIX + sektör çifti stresi modeli düşüş günlerini VIX'ten ve RV'den daha iyi sıralıyor mu? Ölçü ortalama kesinlik (AP; eşit olasılıklar grup olarak), eşik ayarından bağımsız. Ölçüt (üçüncü taraf): aday AP'si VIX ve RV'den yüksek, 2019-22 ve 2023-25. Dayanıklılık: #87 kümeleri tek tek çıkarılarak ve yıl yıl (anlamlılık testi değil).
Bağımsız tekrar: `denetim/ortalama_kesinlik_kontrol.py` → `sonuc/ortalama_kesinlik.txt` (AP kendi sıralama döngümüzle, olasılıklar #93 tekrarımızdan). Üçüncü tarafın betiği olduğu gibi çalıştı; 72/72 satır aynı.
- AP, 2019-22 (92 pozitif, taban oranı 0,163): aday 0,16023, VIX 0,16009, RV 0,24494. Küme çıkarınca aday VIX'ten 8/10 iyi, RV'den 0/10; yıl yıl VIX'e 2/4.
- AP, 2023-25 (55 pozitif, taban 0,103): aday 0,09950, VIX 0,10181, RV 0,15273 → aday VIX'in de gerisinde; küme çıkarınca 0/6, yıl yıl 0/3. → GEÇMEDİ. 2026: aday 0,434, VIX 0,449, RV 0,152.
- Okuma: #93'teki Brier/MCB iyileşmesi sıralamadan değil, olasılık düzeyinden (kalibrasyon) geliyor; aday düşüş günlerini VIX'ten daha iyi sıralamıyor. RV'nin AP'si iki dönemde de belirgin yüksek (taban oranının ~1,5 katı). Kural değişmedi. 76-94: 4 geçti, 15 geçmedi.

### Seçim yanlılığı uyarısı (aynı 2016-25 verisinde çoklu deneme)
Bu raporda aynı 2016-25 SPY verisi üzerinde en az 94 ayrı soru ya da aday denendi: 7 ön kayıt dışı model adayı ve üçüncü taraf turları risk21b–risk21cj (87 tur). Turların çoğunda birden çok kural, eşik ya da özellik varyantı var (ör. ilk alarm: 3 özellik × 2 eşik; risk21ab: 5 özellik + tepki); tam varyant sayımı yapılmadı, bu yüzden 94 bir alt sınırdır. Durum üç ayrı başlıkta:
1. Dönem içi başarı: tek aday ölçütünü geçti. risk21ao (SPY alarmlı ilk blok, RSP ve IWM) 2016-25'te iki fonda 20/20 geçti; bu bir sonradan tanıdır. Diğer adayların hiçbiri ön tanımlı ölçütünü geçmedi.
2. Stres testi: risk21ap'te bu adayın en etkili tek bloğu (24 Şub – 23 Mar 2020) atlanınca, al-tuta karşı iki fonda da 0/20 kaldı. 2021-25'te de aynı ağırlıktaki pasif karışımı geçmiyor.
3. Canlı kullanım: kural önerilmiyor. Aynı veride en az 94 deneme yapıldı ve görülmemiş veri yok; tek geçen adayın geçmesi şansla açıklanabilir. Görülmemiş veri (ör. 2026 sonrası ya da başka endeks) olmadan canlıya bağlanmamalı. Eğitim dışı ama araştırmada kısmen kullanılmış 2026'da (#74) RV statik eşten daha sığ düşüş veremedi (0/20).

## Dosyalar
- `PLAN.md` ön kayıt · `dusus20.py` kod · `sonuc/sonuc.txt` tüm tablolar · `sonuc/tahmin_gspc.csv.gz`, `sonuc/tahmin_spy.csv.gz` günlük tahminler (Date, her model olasılığı, y = olay; 2000 öncesi satırlar boş).
