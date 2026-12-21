# Büyüme Radarı sınaması (issue #4) ve denetim #8 deneyi — 20 Ara 2026

## 1. ChatGPT'nin panel kontrolü (temel_panel.csv.gz, git blob a97bc755)
Birebir aynı çıktı: Temmuz 2019 – Ekim 2025, önceki aya göre yoy değişen kayıt, şirketin ilk sinyali.

| Grup | 6 ay sonra büyüme ≥%20 | 1 ay sonraki panelde r12 > 0 |
|---|---|---|
| Eşiği yeni geçti | 154/279 | 121/282 |
| İki çeyrek güçlü | 178/225 | 112/227 |
| Rozetli | 98/128 | 68/130 |

(r12 = sonraki 12 ay hisse getirisi − SPY.) Sonuç: büyüme çoğunlukla sürüyor, fiyat getirisi SPY'yi yarıdan az durumda geçiyor.

## 2. SEC bildirim tarihli yeniden hesap (radar_veri.py, radar_sinama.py)
- Veri: SEC companyfacts, 585 hisse (bugünkü evren → hayatta kalma yanlılığı var; batan şirket yok).
- Her çeyrek değeri **ilk bildirildiği** haliyle; sonraki düzeltmeler geçmişe taşınmaz. Rapor kimliği (accn) saklanır.
- Bilinme günü = kullanılan dört çeyreğin en geç ilk bildirimi; giriş = sonraki ilk seans kapanışı.
- Mükerrer dönemler (aynı çeyrek 29/30 Haz gibi iki bitişle) birleştirildi; YTD farkından türetilen çeyrekte tüm çiftler denendi.
- Sıfır/eksi baz: büyüme hesaplanmaz (356 kayıt). Nakit marjı: yatırım harcaması eksikse hesaplanmaz (OCF'yi FCF sanmamak için).
- Seyrelme: sulandırılmış ortalama hisse, fiyat verisindeki bölünmelerle düzeltildi.
- Kıyas: aynı sektör + aynı büyüklük (son 4 çeyrek gelir) üçte birlik dilimindeki şirketlerin aynı dönem getirisi; ayrıca evren eşit ağırlık ve SPY.

Testler: eşik sınırları (20, 100, +5, önceki %20) birim testleri geçti; **gelecek veriyi silme testi** (2016-03, 2021-06, 2024-09 kesimleri) 585/585 hissede sinyaller aynı.

### Sonuç (2011–2025, 12 ay, %0,2 maliyet, aynı sektör/büyüklüğe göre fark)
| Grup | n | şirket | ort | medyan | pozitif | t (NW) |
|---|---|---|---|---|---|---|
| Eşiği yeni geçti | 765 | 327 | −0,5 | −5,6 | %44 | −0,33 |
| İki çeyrek güçlü | 803 | 295 | +1,9 | −6,7 | %42 | −0,23 |
| Rozetli | 272 | 151 | −5,1 | −7,4 | %39 | −0,21 |
| Baz (%100 üstü) | 563 | 192 | +2,3 | −15,9 | %36 | +1,04 |

Ek: %0,5 maliyet, günlük ≥5 M$ işlem, en etkili 3 şirket hariç, şirketin ilk sinyali, 6/24/36 ay ufukları ve 2019+ alt dönemi radar_sinama_ozet.csv / radar_sinama_ek.csv'de; hiçbiri anlamlı üstünlük göstermiyor. SPY'ye göre artı görünmesi (+15 puan, t ~3) evren yanlılığından: aynı şirketlerin evren ortalaması da aynı kadar artı.
Büyüme sürekliliği gerçek: 6 ay sonra hâlâ ≥%20 → yeni geçenlerde %58, iki çeyrek güçlülerde %83, rozetlilerde %82.

**Karar önerisi:** Radar bilgi ekranı olarak, "geçmişte üstünlük yok" yazısıyla; AL sinyali yok.

## 3. Denetim #8 evs+yoy deneyi (evs_yoy_deney.py)
Birebir: temel +4,21 / %54,7 / %16,3 / −43,54 (n 1170); fcfm>0 +0,36 / %50,7 / %10,8 / −41,76; +seyrelme≤5 +0,58 / %50,9 / %7,8 / −40,19.
- Rozet (eleme yerine bilgi): rozetli 482 seçim medyan +0,97, rozetsiz 688 seçim +8,76 → rozet getiriyi düşürüyor ama kuyruğu azaltıyor (10. yüzdelik −37 vs −49).
- En etkili şirketler tek tek çıkarılınca medyan: AXTI −→3,94, +SMCI 3,51, +WDC 2,76, +FCEL 2,37, +RDW 1,97.
- Olgun dönemler: 36 ay (2023-11'e kadar, n 810) medyan +10,5, %21'i +100 üstü, %19'u −50 altı; 60 ay (2021-11'e kadar, n 450) medyan −33,4, %43'ü −50 altı.
- Uyarılar: dönemler örtüşüyor, aynı şirket tekrar ediyor, evren bugünkü hisseler.

## 4. temel_puan eksik veri düzeltmesinin etkisi (temel_etki.py)
98 hikâye hissesinden 13'ünün puanı değişti (çoğu büyüme verisi eksik → −2; PSQL −8). Puan sırasında ilk 60: PSQL, RAPP çıkar; ASTS, CRWD girer. Haftalık sabit liste (SECIM) bir sonraki haftalık güncellemeye kadar değişmez.
