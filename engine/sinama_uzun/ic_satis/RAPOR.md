# İçeriden satış cezası sınaması (26 Ara 2026)

Soru: 6 ayda çok içeriden satış olan ve hiç alım olmayan hisseyi listeden düşürmek (ya da puan kırmak) getiriyi artırır mı?
Yalnız sınama; hiçbir şeye bağlanmadı.

## Veri ve yöntem
- SEC Form 3/4/5 toplu veri setleri (sec.gov insider-transactions-data-sets), 2010 1Ç – 2026 1Ç (2026 2Ç+ henüz yayımlanmadı). Yalnız Form 4/4A, borsada alım (P) ve satış (S).
- Evren: panel_birlesik (521 hisse, bugün yaşayan; hayatta kalma yanlılığı var, medyan piyasa değeri ~13 milyar $). Ay sonları 2011-01 … 2026-03 (183 ay).
- Zaman: yalnız ay sonuna kadar BİLDİRİLMİŞ (filing date) işlemler. Giriş ertesi seans kapanışı.
- İşaretler (180 gün): ceza25 = ≥25 satış işlemi ve 0 alım (haftalık taramada kullandığım kural); ceza10 = ≥10 satış, 0 alım; cezaMC = satış tutarı ≥ piyasa değerinin %0,5'i, 0 alım.
- Fark = aynı ay işaretli − işaretsiz ortalama getiri; Newey-West t. A = 2011-01…2018-06, B = 2018-07…2026-03.

## 1) İşaretli hisseler sonra kötü mü?
| işaret | denetim | 3 ay | t | 12 ay | t | 12 ay A / B |
|---|---|---|---|---|---|---|
| ceza25 | yok | −0,91 | −1,59 | −5,86 | −2,23 | −1,57 / −10,21 |
| ceza25 | boy+sektör | −0,70 | −1,79 | −3,65 | −2,59 | −3,16 / −4,15 |
| ceza25 | boy+momentum | −0,92 | −1,87 | −3,68 | −1,87 | −1,13 / −6,25 |
| ceza10 | boy+sektör | −0,97 | −2,84 | −3,90 | −2,59 | −3,32 / −4,48 |
| cezaMC | boy+sektör | +0,88 | +1,26 | +1,84 | +0,80 | −1,72 / +5,43 |
Sayıya dayalı işaret: işaretli hisseler 12 ayda ~3,5–4 puan geride, iki dönemde de eksi; kanıt orta (t −1,9…−2,6), B dönemine ağırlıklı. Tutara dayalı işaret: etki yok.

## 2) Listelerde ceza (ceza25'i listeden çıkar, sıradakini al), 20 hisse, aylık
Taban listeler: fs2 en iyi 20; 12-1 momentum en iyi 20; küçük üçte birlikte fs2 en iyi 20. Aynı evren eşit ağırlık %22,8 / −36,7.
| liste | maliyet/yön | taban YBG/DD | cezalı YBG/DD | fark/yıl | t | A / B | 45 günlük dönem artı | benzerlik (Jaccard) |
|---|---|---|---|---|---|---|---|---|
| fs2 | %0,1 | 33,4 / −44,6 | 34,1 / −44,0 | +0,42 | 0,30 | −0,2 / +1,0 | %54 | 0,75 |
| fs2 | %0,2 | 32,7 / −44,6 | 33,4 / −44,1 | +0,39 | 0,28 | −0,3 / +1,0 | %54 | 0,75 |
| momentum | %0,1 | 38,8 / −43,0 | 39,0 / −42,0 | −0,61 | −0,31 | −1,1 / −0,1 | %54 | 0,49 |
| momentum | %0,2 | 37,8 / −43,0 | 38,0 / −42,1 | −0,69 | −0,35 | −1,3 / −0,2 | %54 | 0,49 |
| küçük | %0,1 | 38,7 / −48,1 | 39,5 / −49,5 | +0,53 | 0,39 | +0,4 / +0,6 | %49 | 0,71 |
| küçük | %0,2 | 38,0 / −48,1 | 38,8 / −49,5 | +0,50 | 0,36 | +0,4 / +0,6 | %48 | 0,71 |

## Üç ek şart (25 Ara)
- 2× maliyette kazanç: fs2 ve küçükte +0,4–0,5 puan/yıl ama t ≈ 0,3 → kazanç gösterilemedi; momentumda eksi.
- 45 günlük dönemlerin ≥%70'i artı: %48–54 → GEÇMEDİ.
- Listeler arası düşük benzerlik: cezalı liste tabanla %49–75 aynı → GEÇMEDİ (ceza yalnız birkaç hisseyi değiştiriyor).

## Sonuç
Çok satış + hiç alım olan hisseler ortalamada geride kalıyor (zayıf-orta kanıt), ama bu, gerçek listelerde getiriye dönüşmüyor. Kural olarak eklenmesin. Haftalık taramadaki "hikâye −1" kuralım (sınanmadan eklemiştim) bu sınamayla desteklenmiyor; kaldırılması ya da yalnız bilgi satırı olması önerilir (karar erdem'in).

## Sınanmayanlar / sınırlar
- Evren bugün yaşayan 521 hisse; gerçek küçük şirketler (0,3–2 milyar $) ve batanlar yok → asıl uzun vade evreninde etki farklı olabilir.
- 10b5-1 planlı satışlar ayrılmadı (toplu veride dipnotta; ayrıştırılmadı). Yönetici rolü (CEO/CFO) ayrılmadı.
- 2026 2Ç sonrası Form 4 toplu verisi yok; son 9 ay sınamada değil.
