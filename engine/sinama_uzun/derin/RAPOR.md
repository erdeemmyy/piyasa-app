# Uzun vade ayrıntılı sınama (19 Ara 2026, Uzun vade kolu)

Hiçbir kural değiştirilmedi. Karar erdem'in.

## Veri ve yöntem
- Evren: uygulamanın bugünkü ABD listesi (WL+SCAN), 522 hisse. Her ay sonu 2010-12 → 2026-11 (192 ay). Hisse sayısı 2011'de 218, 2026'da 517.
- Temel veri: SEC companyfacts, yalnız o güne kadar dosyalanmış kayıtlar (ileriye bakma yok). Fiyat ve hacim: Yahoo, 2008'den.
- Ölçü: sonraki 1 ve 12 ay getirisi. Portföylerde aylık yeniden dengeleme ve %0,2 gidiş-dönüş maliyet.
- İki kıyas var. Birincisi SPY. İkincisi aynı evrenin eşit ağırlıklı ortalaması ("evren"). Asıl ölçü evrene göre fazla getiridir.
- Anlamlılık: Newey-West t. Gecikme 1 aylık seride 2, 12 aylık seride 11. |t| > 2 zayıf da olsa anlamlı sayılır.
- Dönemler: 2011-14, 2015-18, 2019-22, 2023-26.
- Kod: `uzfeat.py` (panel), `uzanaliz.py` (sınamalar), `uzun_derin_sinama.ipynb` (çalıştırılan hücreler ve çıktıları).

## En önemli uyarı: hayatta kalma yanlılığı
- Evren bugün listede olan hisselerden oluşuyor. Batanlar ve listeden düşenler yok; tarama listelerine de çoğu hisse yükseldikten sonra girdi.
- Bu yüzden evrenin eşit ağırlıklı ortalaması yılda %21,6 getiriyor, aynı dönemde SPY %13,6. Aradaki yaklaşık 8 puanın çoğu yanlılık.
- Sonuç: aşağıdaki "yıllık %" rakamları şişiktir. %20-30 gibi mutlak rakamlar gerçek beklenti sayılmamalı. Evrene göre fark daha güvenilir, ama o da yanlılıktan tamamen kurtulmuş değil:
  - Küçük şirket etkisi yanlılıktan en çok etkilenen ölçü: küçükken listeye girip bugün hâlâ duranlar, kazananlardır.
  - "Düşükten al" tipi kurallar da kayırılır: 200 günlüğün altına düşüp sonra batanlar evrende yok.
- fs2 bu veriye bakılarak tanımlandı (seçim yanlılığı). 2019 sonrasındaki gücü kısmen bundan gelir.

## 1. Ölçütler tek tek (sıra korelasyonu, IC)
Dosyalar: `ic_1ay.csv`, `ic_12ay.csv`.

Sonraki 1 ay, 16 yıl boyunca |t| ≈ 2 ve üstü olanlar:

| Ölçüt | IC | t |
|---|---|---|
| eski temel skor fs | 0,027 | 3,05 |
| serbest nakit marjı | 0,021 | 2,36 |
| düşük hisse sulanması | 0,023 | 2,11 |
| 52 hafta zirvesine yakınlık | 0,028 | 2,03 |
| ivme | 0,011 | 2,00 |
| fs2 | 0,014 | 1,97 |
| 12-1 momentum | 0,021 | 1,95 |
| 6 ay momentum | 0,020 | 1,99 |

Hiçbiri dört dönemin dördünde de anlamlı değil.

Sonraki 12 ay: 16 yılın tamamında |t| > 2 olan ölçüt yok.
- fs2: tümü t 0,77. Dönemlere göre −0,6 / −0,2 / 1,45 / 9,0.
- 2023-26'daki 9,0 yalnız 3 yıla dayanıyor ve 11 gecikmeli Newey-West bu kadar kısa seride güvenilmez.

erdem'in ölçütleri:
- **Küçük şirket:** 1 ayda yok (t −0,40), 12 ayda zayıf artı (t 1,52). Dilim sınamasında güçlü görünüyor (bölüm 2), ama büyük olasılıkla yanlılık.
- **Para akışı** (3 aylık hacim ≥ önceki 9 ayın 1,3 katı ve hacmin çoğu yükselen günlerde): kanıt yok. 1 ay t −0,54, 12 ay t 1,03.
- **Yazılım hariç tutmak:** geçmişte getiriyi düşürdü. Yazılım hisseleri 2011-18'de evrenden belirgin iyi gitti (12 ay t −3,2 ve −4,7). 2019-26'da fark yok. (Bugünkü yazılım hisseleri de hayatta kalanlar.) Bu bir kural kararı (KARARLAR #13); veri yalnız bedelini gösteriyor.
- **Fon / içeriden alım, hikâye puanı, biyoteknolojide yapay zekâ:** geçmiş verisi yok. Yahoo yalnız bugünü veriyor; hikâye puanı elle ve ileriye dönük. Sınanmadı, kanıt yok.
  - İçeriden alım SEC Form 4 kayıtlarından geriye dönük kurulabilir (data.sec.gov açık). Bu ayrı bir iş, önerirsem yaparım.

## 2. Beşte bir dilim (her ay en iyi %20, eşit ağırlık, evrene göre)
Dosya: `dilim_ust20.csv`.

| Ölçüt | Tümü | t | 2011-14 | 2015-18 | 2019-22 | 2023-26 |
|---|---|---|---|---|---|---|
| küçük şirket | +15,5 | 3,42 | −1,6 | +8,5 | +28,0 | +31,8 |
| 12-1 momentum | +4,9 | 1,79 | −0,6 | +5,2 | +4,8 | +11,1 |
| fs2 | +2,9 | 1,59 | −1,3 | −1,1 | +8,3 | +6,0 |
| ivme | +1,8 | 1,12 | | | | |
| fs | +0,4 | 0,13 | | | | |
| serbest nakit marjı | −2,2 | −1,14 | | | | |

Küçük şirket satırına güvenmiyorum:
- 2011-14'te etki yok.
- Etki, evrenin bugünün kazananlarıyla dolduğu dönemlerde (2019 sonrası) patlıyor.

## 3. Ana liste kuralları (20 hisse, aylık)
Dosyalar: `kural_sim.csv`, `kural_sim_ek.csv`. Fark = evrene göre yıllık fazla getiri, puan.

| Kural | Yıllık % | Fark | t | En büyük düşüş | Yıllık devir |
|---|---|---|---|---|---|
| **S0 mevcut** (fs2 ≥ 70 gir, < 40 çık) | 22,7 | +1,1 | 0,51 | −29,8 | 0,6 |
| S0 + %25 stop | 23,5 | +1,9 | 0,85 | −27,9 | 1,0 |
| S0, 10 hisse | 21,3 | −0,3 | 0,40 | −42,3 | |
| S0, 30 hisse | 24,6 | +3,0 | 1,15 | −26,5 | |
| S0, ters oynaklık ağırlık | 20,5 | −1,1 | −0,24 | −25,8 | |
| S0, puan ağırlık | 22,9 | +1,3 | 0,52 | −29,5 | |
| S0 + SPY 200 günlüğün altındayken nakit | 15,1 | −6,5 | −1,44 | −32,5 | |
| S0 + SPY 200 günlüğün altındayken yarı nakit | 19,1 | −2,5 | −0,57 | −26,2 | |
| S0, yazılım hariç | 22,4 | +0,8 | 0,44 | −29,8 | |
| S0, yalnız 200 günlük üstünde giriş | 20,9 | −0,7 | −0,10 | −27,8 | |
| S0, küçük yarı | 25,5 | +3,9 | 1,39 | −32,4 | |
| S0, para akışı şart | 24,6 | +3,0 | 1,05 | **−55,2** | |
| S0, çıkış eşiği 50 | 25,3 | +3,7 | 1,20 | | |
| S0, çıkış eşiği 60 | 28,3 | +6,7 | 1,91 | | |
| **S1** fs2 çıkışı yok, sıra 40 dışına düşünce sat | **33,1** | **+11,5** | **2,47** | −27,1 | 2,8 |
| S1, sıra 30 dışı | 34,6 | +13,0 | 2,54 | −25,6 | 3,2 |
| S1, sıra 60 dışı | 31,5 | +9,9 | 2,38 | −27,1 | 2,3 |
| S1, 30 hisse | 30,9 | +9,3 | 2,48 | −27,2 | 2,4 |

Dönemlere göre S0 ve S1:
- S0: +1,8 / +2,7 / +3,8 / −4,8.
- S1: +1,9 / **−6,0** / +29,2 / +25,1.

Okumam:
- **Mevcut kural evrenden ayırt edilemiyor** (t 0,51). Sorun 40 eşiği değil, kuralın yapısı. fs2 < 40'a çok az hisse düşüyor (yıllık devir 0,6). Bu yüzden liste, sıralamanın üstünden çoktan inmiş eski hisselerle doluyor.
- S1 ("hep en yüksek fs2'li 20'yi tut, sıralamadan düşünce değiştir") 16 yılda +11,5 puan, t 2,47. Ama 2015-18'de −6,0 ve kazancın hepsi 2019 sonrasından geliyor. Bu dönem fs2'nin tanımlandığı dönem olduğu için seçim yanlılığı riski yüksek.
- S0'dan S1'e geçmek için açık kanıt var diyemem; "en umut verici aday" diyebilirim.
- Piyasa filtresi (SPY 200 günlüğün altındayken nakit) her şekliyle getiriyi düşürdü. Düşüşü de azaltmadı (−29,8 → −32,5).
- Ters oynaklık ağırlığı düşüşü az azaltıyor (−25,8), getiriyi düşürüyor.
- %25 stop küçük bir artı, anlamsız (+0,8 puan).
- Hisse sayısını 10'a indirmek getiriyi artırmadı, düşüşü −42'ye çıkardı. 30 hisse biraz daha iyi.

## 4. Diğer listeler
**Yüksek potansiyel kuralının yaklaşığı** (F/S ucuz yarı + büyüme ≥ %10, ivmeye göre 20):
- Fark +5,7, t 1,65.
- Dönemlere göre −0,8 / −5,5 / +15,3 / +17,3.
- Kanıt yok.

**Haftalık öneriler:**
- Hikâye puanı ve analist/ileri F/K verisi geçmişte yok, puanın kendisi sınanamaz.
- Temel puan yaklaşığı (büyüme + 200 günlük + net nakit): +3,5, t 1,27. Kanıt yok.

**Haftalık önerilerdeki AL / KADEMELİ AL / İZLE teknik etiketi** (sonraki 12 ay, evrene göre):

| Etiket | Ortalama | t |
|---|---|---|
| AL (200 günlüğün üstünde, RSI < 75) | −2,2 | −2,07 |
| KADEMELİ | −2,8 | −1,65 |
| İZLE (200 günlüğün altında) | +2,4 | +1,84 |

Etiket getiriyi doğru yönde ayırmıyor. İZLE'nin iyi çıkmasının bir kısmı hayatta kalma yanlılığı (düşüp batanlar evrende yok). En azından "AL etiketinin değer kattığına dair kanıt yok". Bu bulgu öneri metnine yansımalı; karar erdem'in.

**Tema portföyü:** tezler ileriye dönük, geçmiş sınaması yapılamaz.

## 5. Kendi aday fikirlerim (ayrı)

| Kural | Yıllık % | Fark | t | Düşüş | Dönemler |
|---|---|---|---|---|---|
| F1 12-1 momentum ilk 20 | 28,7 | +7,1 | 1,71 | **−56,2** | +2,7 / +6,2 / +19,4 / +0,9 |
| **F2 fs2 + momentum sıra ortalaması, ilk 20** | 30,2 | +8,6 | **2,21** | −36,4 | −3,8 / +7,9 / +11,8 / +21,1 |
| F2, 30 hisse | 28,5 | +6,9 | 2,19 | −30,9 | −1,6 / +3,4 / +9,0 / +18,8 |
| F2, yazılım hariç | 31,1 | +9,5 | 2,41 | −36,4 | −3,1 / +9,4 / +12,3 / +22,1 |
| F3 eski fs + momentum | 27,8 | +6,2 | 1,95 | −38,7 | **+4,2 / +5,4 / +12,2 / +3,1** (dördü de artı) |
| F2 + SPY 200 günlüğün altındayken yarı nakit | 25,8 | +4,2 | 1,18 | −36,4 | |
| F2, 10 hisse | 25,0 | +3,4 | 1,10 | −46,4 | |
| eski fs + momentum + nakit marjı + düşük sulanma, dilim | | −1,0 | −0,68 | | |

- F2 ve F3 değer ile momentumu birleştiriyor: dört dönemin üçünde (F3'te dördünde) evrenin üstünde.
- Ancak devirleri yüksek (yılda yaklaşık 3,5-3,9 kez değişim) ve düşüşleri S0'dan derin.

## Özet (dürüst)
1. **%20-30 hedefi:** sınamadaki %22-35 rakamlarının yaklaşık 8 puanı hayatta kalma yanlılığı. Yanlılıktan arınmış gerçek beklenti bunun belirgin altında. "Daha fazla getiri" sağladığı kanıtlanmış bir kural bulamadım.
2. **Mevcut Ana liste kuralı** evrene göre bir şey katmıyor (+1,1 puan, t 0,51). fs2 < 40 çıkışı da kanıtsız (önceki sınama).
3. **En umut verici iki aday:** (a) S1, yani en yüksek fs2'li 20'yi sıralamadan düşünce değiştirmek (+11,5, t 2,47, ama 2015-18'de eksi ve seçim yanlılığı riski); (b) F2/F3, yani fs2 ya da eski fs ile momentumun birleşimi (+6 / +9 puan, t 2,0-2,2, dönemlerde daha tutarlı).
   - İkisi de "zayıf kanıt". Canlıya almadan önce önerim: bugünden itibaren gölge portföy olarak izlemek, ya da hayatta kalma yanlılığı olmayan bir evrenle (geçmişte listelenmiş tüm hisseler) yeniden sınamak.
4. **erdem'in ölçütlerinden:**
   - Küçük şirket güçlü görünüyor ama büyük olasılıkla yanlılık.
   - Para akışı kanıtsız.
   - Yazılımı dışlamak geçmişte getiriyi düşürdü.
   - Fon/içeriden alım, hikâye ve yapay zekâ biyoteknolojisi geçmiş verisi olmadığı için sınanamadı.
5. **Haftalık önerilerdeki AL/İZLE teknik etiketinin kanıtı yok.** Geçmişte AL etiketli hisseler evrenin gerisinde kaldı.
