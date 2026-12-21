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

| Seri | Dönem | Olay günü payı | Bağımsız olay | Brier VIX | Brier ANA | ΔBrier×10⁴ | %95 aralık |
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

Ölçütler: a = tutmadı (aralık 0'ı içeriyor), b = tutmadı (2000-07 kötü), c = tuttu. Kazanç Brier'in ~%0,3'ü; ölçüm belirsizliğinin içinde.

M_RV20 (yalnız gerçekleşen oynaklık) de VIX'ten ayrılmıyor: ^GSPC +4,8 (−27,2 … +32,7), SPY +2,3 (−29,1 … +28,6).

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

## Dosyalar
- `PLAN.md` ön kayıt · `dusus20.py` kod · `sonuc/sonuc.txt` tüm tablolar · `sonuc/tahmin_gspc.csv.gz`, `sonuc/tahmin_spy.csv.gz` günlük tahminler (Date, her model olasılığı, y = olay; 2000 öncesi satırlar boş).
