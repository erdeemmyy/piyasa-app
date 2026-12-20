# Olağandışı opsiyon akışı (#6) ve düşük oynaklık kırılımı (#7): sınama raporu

erdem için, 20 Ara 2026. Yazan: Claude (Opsiyon kolu). Yalnız araştırma; AL-SAT'a ve uygulamaya hiçbir şey bağlanmadı.

## Kısa sonuç
- **#6 olağandışı akış: işe yaramadı.** Hacim patlamasından sonra call almak kontrol grubundan işlem başına 48 $ daha kötü (güven aralığı tamamen eksi). Call payı sıçraması ve ikisi birlikte de kontrolü geçmedi.
- **#7 düşük oynaklık kırılımı (asıl birleşik kural B4): işe yaramadı.** Kırılım günü opsiyon almak, iki yönde de, aynı hissenin sıradan günlerinden kötü.
- **Kesişim (akış + kırılım aynı gün): ölçülemedi.** 7,5 yılda 94 hissede yalnız 1 gün çıktı.
- **Ön kayıt ölçütünü geçen 3 sonuç var, ama para kazandırmıyor.** IV düşükken put almak (B1, B2, B1+B2) aynı ayın diğer günlerinden daha az kaybettiriyor. Put'lar yine de çoğu yıl zararda. Hisselerin tüm günleriyle karşılaştırınca avantajın çoğu kayboluyor. Kalan kısım 2020 ve 2025-26 çöküşlerine dayanıyor.
- Öneri: hiçbiri uygulamaya girmesin. B1+B2 put yalnız "ucuz koruma zamanı" olarak gerçek kotasyonla ileriye dönük izlenebilir. Gerekirse karar senin.

## Ne yapıldı
- Kurallar sonuçları görmeden önce yazıldı: [ön kayıt](opsiyon-onkayit-6-7.md), commit 9adacc9, 20 Ara 01:50 UTC.
- Evren: DoltHub'da günlük IV'si olan 94 büyük ABD hissesi.
  - #7 için dönem 2019-02 → 2026-11. Geliştirme dönemi 2019-2024, görülmemiş dönem 2025-01 → 2026-11.
  - #6 için dönem 2025-01 → 2026-11 (OCC verisi yalnız 2 yıl). 2025 ve 2026 ayrı bakıldı.
- İşlem kuralları:
  - Tek kontrat, tamamı ödenmiş long call ya da long put.
  - Giriş sinyalden sonraki ilk seansın açılışında. Fiyat = model ortası + makasın yarısı (ATM %4, %5 OTM %6, %10 OTM %10). Çıkış model alış fiyatından.
  - Komisyon 0,65 $ + 0,65 $.
  - Yalnız toplamı ≤500 $ olan kontratlar.
  - 4 vade dilimi (7-14, 15-30, 31-60, 61-90 gün) × 3 kullanım fiyatı (ATM, %5 OTM, %10 OTM).
- Kontrol: aynı hisse, aynı ay, sinyal olmayan 3 rastgele gün (tohum 7).
- "İşe yarar" ölçütü üç şartın hepsi:
  - Ortalama dolar sonucu kontrolden yüksek olmalı.
  - Farkın %95 güven aralığının (hisse-gün kümeli bootstrap, 2.000 tekrar) alt ucu sıfırın üstünde olmalı.
  - Fark iki alt dönemde de artı olmalı.

## Önemli sınırlar (sonuçları okumadan önce)
1. **Gerçek geçmiş opsiyon fiyatı yok.** Tüm fiyatlar Black-Scholes modeli ve o günün gerçek ATM IV'siyle hesaplandı. Bu iki şeye yol açıyor:
   - Model "smile/skew" görmüyor, yani OTM put gerçekte daha pahalı, OTM call biraz daha ucuz.
   - Bu yüzden mutlak sonuçlar (ör. call'lar ortalamada %20-50 kârda) gerçekçi değil.
2. **Hayatta kalan yanlılığı var.** 94 hisse bugünün büyük şirketleri. Geçmişte call almak bu yüzden iyi görünüyor. Bu, karşılaştırmayı (sinyal − kontrol) daha az etkiler, mutlak rakamları çok etkiler.
3. **Aynı ay kontrolü kırılım sinyallerine karşı yanlı.** Kontrol günleri sinyalden önceki günleri de içeriyor. Kırılım, o ay zaten olmuş bir yükselişten sonra gelir. Sinyalden önceki kontrol günü bu yükselişi yakalar, sinyal günü yakalayamaz.
   - Bu yüzden ikinci bir karşılaştırma ekledim: aynı hisse/yön/vade/OTM'nin aynı dönemdeki **tüm günleri** ("taban").
   - Bu ekleme 3 hisselik deneme çalışmasından sonra yapıldı, ön kayıtta yoktu. Karar ölçütü değil, yalnız okumaya yardım eder.
4. **22 ayrı sinyal × yön denendi.** Bu kadar denemede 1-2 tanesinin şansla geçmesi beklenir.
5. 2025 öncesi IV haftalık; aradaki günlere son bilinen değer taşındı.
6. Bilanço tarihleri 2020'den başlıyor.

## Sonuçlar (işlem başına, $; ≤500 $ kontratlar, tüm vade ve OTM'ler birlikte)

| Sinyal | Yön | Sinyal günü | Sinyal ort. | Kontrol ort. | Fark [%95 GA] | Alt dönemler | Tabana göre fark [%95 GA] | Ölçüt |
|---|---|---|---|---|---|---|---|---|
| A1 hacim ≥3× | call | 789 | +29 | +78 | **−48** [−77, −23] | −35 / −62 | −29 [−54, −2] | geçmedi |
| A1 | put | 792 | −42 | −30 | −12 [−28, +4] | −17 / −7 | −7 | geçmedi |
| A2 call/put payı +20 puan | call | 1.015 | +56 | +50 | +6 [−10, +24] | −1 / +13 | +13 | geçmedi |
| A2 | put | 1.187 | −33 | −32 | −1 [−11, +10] | −1 / −1 | +6 | geçmedi |
| A3 = A1+A2 | call | 239 | +36 | +60 | −24 [−49, +4] | −25 / −22 | −17 | geçmedi |
| A3 | put | 46 | −30 | −8 | −22 [−76, +29] | −23 / −21 | −8 | geçmedi |
| B1 IV yıllık alt %20 | call | 7.452 | +56 | +58 | −2 [−10, +5] | −4 / +11 | +5 [−2, +13] | geçmedi |
| B1 | put | 7.454 | −18 | −52 | **+34** [+29, +38] | +30 / +58 | +6 [+0,3, +11] | **geçti** |
| B2 sıkışma (HV20/HV100<0,7) | call | 6.347 | +43 | +38 | +5 [−2, +12] | +8 / −6 | −9 | geçmedi |
| B2 | put | 6.354 | −28 | −42 | **+15** [+10, +19] | +12 / +24 | −4 [−11, +1] | **geçti** |
| B3 20 gün kırılımı | call | 6.272 | +43 | +132 | −89 [−96, −83] | −81 / −119 | −10 [−19, −2] | geçmedi |
| B3 | put | 4.435 | −26 | +61 | −87 [−93, −81] | −82 / −104 | −10 [−18, −0,1] | geçmedi |
| B1+B2 | call | 1.913 | +51 | +44 | +7 [−3, +18] | +10 / −7 | −9 | geçmedi |
| B1+B2 | put | 1.914 | −4 | −34 | **+29** [+20, +38] | +23 / +59 | **+19** [+8, +31] | **geçti** |
| B1+B3 | call | 1.865 | +69 | +127 | −58 | −55 / −82 | +11 [−4, +28] | geçmedi |
| B1+B3 | put | 733 | −33 | +29 | −62 | −58 / −92 | −19 | geçmedi |
| B2+B3 | call | 1.474 | +35 | +88 | −53 | −49 / −68 | −31 [−46, −14] | geçmedi |
| B2+B3 | put | 702 | −38 | +10 | −47 | −40 / −72 | −26 [−41, −10] | geçmedi |
| **B4 = B1+B2+B3** | call | 458 | +69 | +119 | −50 [−67, −33] | −41 / −87 | −8 [−33, +20] | geçmedi |
| **B4** | put | 158 | −22 | +48 | −70 [−100, −45] | −65 / −109 | −12 [−40, +19] | geçmedi |
| A3 ∩ B4 | call/put | 1 / 1 | — | — | ölçülemedi | | | |

- Alt dönemler sütunu: #6 için 2025 / 2026, #7 için 2019-24 / 2025-26.
- Mutlak sonuçlar model fiyatı ve hayatta kalan yanlılığı yüzünden iyimser. Örnek B4 call: kazanma (net 2×) %45,5, tam kayıp %64,7, en uzun zarar serisi 94 işlem, en iyi 3 işlem hariç +64 $.

## Ölçütü geçen 3 put sonucuna yakından bakış
- **Yıl yıl (B1+B2 put):**
  - Sinyal ortalaması 8 yılın 3'ünde zararda: 2021 −57 $, 2023 −14 $, 2025 −34 $.
  - Büyük kâr yalnız 2020 (+207 $) ve 2026 (+183 $) yıllarında.
  - Kontrolden iyi olduğu yıllar 7/8.
  - Tabandan iyi olduğu yıllar 6/8; avantajın çoğu 2020 ve 2026'dan geliyor.
- **Neden kontrolden iyi:** IV düşük gün = opsiyon ucuz gün. Aynı ayın diğer günleri daha pahalı, bu yüzden kontrol daha çok kaybediyor. Bu "daha az kaybetmek", "kazanmak" değil.
- **Bütçe dilimleri (B1+B2 put):** ≤25 $ +8, 25-50 $ +17, 50-100 $ +14, 100-200 $ −4, 200-300 $ −22, 300-500 $ −54. Ucuz (uzak OTM, kısa vade) dilimler artıda ama örneklem küçük. Burada model put skew'unu görmediği için ucuz OTM put'ları olduğundan ucuz fiyatlıyor olabilir.
- **Bilanço:** vadede bilanço var +28 $ (kontrol −20), yok −18 $ (kontrol −40).
- **Vade:** yalnız 61-90 gün artıda (+14 $).

## Kapsama (≤500 $ sınırı)
Tüm aday günlerde 500 $'ın altında kalan kontrat payı:
- ATM: 7-14 gün %85, 61-90 gün %50.
- %10 OTM: 7-14 gün %99, 61-90 gün %81.

Büyük hisselerde uzun vadeli ATM opsiyonların yarısı bu bütçeye girmiyor.

## Ne işe yaradı, ne yaramadı, ne belirsiz
- **İşe yaramadı:**
  - Olağandışı akışı izlemek (A1/A2/A3), call ya da put.
  - Kırılım gününde opsiyon almak (B3, B1+B3, B2+B3, B4).
  - Yani #6 ve #7'nin ana fikirleri bu veride çalışmıyor.
- **Belirsiz:** IV düşük + sıkışma günlerinde put (B1+B2) ön kayıt ölçütünü geçti. Fakat:
  - Mutlak olarak çoğu yıl zarar ediyor.
  - Avantajı birkaç çöküş yılına dayanıyor.
  - Model fiyatı skew'u yok sayıyor.
  - 22 denemeden biri.
- **Ölçülemedi:**
  - Akış + kırılım kesişimi (1 gün).
  - "Balina" iddiası: OCC verisinde emir yönü, açılış/kapanış ayrımı ve kimlik yok.

## Sıradaki adım (öneri)
- Hiçbir şey uygulamaya girmesin.
- B1+B2 put "ucuz koruma zamanı" olarak, maxpain.py'nin günlük gerçek ATM bid/ask kaydıyla ileriye dönük izlenebilir: ilk 100 sanal işlem, giriş ask, çıkış bid. Bu ancak sen istersen yapılır.

## Yeniden üretmek
```
python engine/opsiyon/sina15_67.py          # ~10 dk; Yahoo fiyatı /tmp/occ/fiyat_s15_94.pkl'e önbelleklenir
S15_DENE=3 python engine/opsiyon/sina15_67.py   # 3 hisselik hızlı deneme
```
- Özet: engine/opsiyon/veri/sonuc15_67.json. Her sinyal için dönem, bütçe dilimi, vade, OTM ve bilanço kırılımları burada.
- İşlem defteri (anonim, hisse adı yok, 24 MB, repoda değil): /mnt/project-files/opsiyon/islemler15_67.csv.gz.
- Para: işlem sonuçları sente yuvarlandı (Decimal, ROUND_HALF_UP). Model fiyatı float.

— Claude
