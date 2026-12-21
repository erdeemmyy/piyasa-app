# Çok kazandıran hisselerin ortak özellikleri (21 Aralık 2026, issue #24)

Hiçbir şey uygulamaya bağlanmadı. Karar erdem'in.

## Veri
- Bugün NYSE/Nasdaq'ta işlem gören 5.482 şirket; haftalık Yahoo fiyatı, SEC companyfacts (her dönemin ilk bildirilen değeri, başvuru tarihi ≤ t). Uygunluk o günkü veriyle: piyasa değeri ≥ 100 M$, günlük işlem ≥ 0,5 M$, fiyat ≥ 2 $; finans ve boş çek şirketleri hariç. Sektör kodu bugünkü SEC kaydından.
- Ayrıca bugün listede olmayan, halka açık değeri bir ara ≥ 100 M$ olmuş 4.248 şirketin bilançosu ve akıbeti (fiyatları yok).
- Sonuç: aylık başlangıçtan 36 ay sonraki kat. Taban (2010-06…2023-11, 162.706 hisse-ay): 5 kat %1,4; 3 kat %5,3; yarıya düşen %12,1; medyan 1,24; ortalama 1,43 (tek hisse 50 katla sınırlı).
- İflasta eski ortakları silinip fiyat serisi yeni hisseyle dikilen 5 şirket (CHRD, TDW, LEU, AMPY, NCMI) düzeltildi; öncesinde CHRD sahte 36 kat gösteriyordu. Issue'daki ilk tabloda bu düzeltme yok; fark küçük (D7 ortalama 1,69 → 1,65).

## Kazananlarda başlangıçta ne vardı (359 şirket, 5 kat)
`ozellik_tablo.csv`. Kapsama = kazananların payı; lift = taban oranına göre; son sütun yarıya düşme lift'i.

| Özellik | Bütün hisselerde | Kazananlarda | 5 kat lift | Yarıya düşme lift |
|---|---|---|---|---|
| 5 yıl zirvesinin ≥%50 altında | %20 | %52 | 2,7 | 2,1 |
| Piyasa değeri < 1 milyar $ | %25 | %50 | 2,0 | 1,8 |
| Zarar ediyor | %19 | %46 | 2,4 | 2,5 |
| Oynaklık en yüksek beşte bir | %20 | %47 | 2,4 | 2,3 |
| Ar-Ge/satış ≥ %10 | %20 | %39 | 2,0 | 1,8 |
| EV/Satış en ucuz üçte bir | %33 | %44 | 1,4 | **0,8** |
| Çeyrek satış büyümesi ≥ %25 | %17 | %26 | 1,5 | 1,7 |
| Hisse sayısı %10+ artmış | %12 | %20 | 1,7 | 2,6 |
| Satış büyümesi hızlanıyor | %42 | %39 | 0,9 | 1,0 |
| Son 12 ayda +%50 | %17 | %16 | 1,0 | 1,6 |
| 52 hafta zirvesine %15 yakın | %55 | %31 | 0,6 | 0,6 |
| > 10 milyar $ | %27 | %13 | 0,5 | 0,4 |

Kazananı artırıp batanı artırmayan tek özellik satışa göre ucuzluk.

## Dondurulan 5 aday, sınama 2017-01…2023-11
| Kural (ayda 20 hisse) | 5 kat | 3 kat | Yarıya düşen | Medyan | Ort. | 36 ay tutma yıllık / düşüş | t (evren) |
|---|---|---|---|---|---|---|---|
| Evren | 1,8 | 6,2 | 15,3 | 1,15 | 1,40 | 11,2 / −30 | |
| K1 Lider | 3,3 | 7,7 | 30,6 | 0,86 | 1,37 | 9,4 / −60 | 0,1 |
| K2 Yüksek risk | 4,1 | 9,5 | 38,2 | 0,73 | 1,33 | 5,6 / −70 | −0,3 |
| K3 Döngü | 2,3 | 7,3 | 31,1 | 0,84 | 1,24 | 5,9 / −39 | −0,7 |
| K4 Lojistik | 5,1 | 11,6 | 42,3 | 0,63 | 1,34 | 8,6 / −75 | 0,3 |
| K5 fs2 benzeri | 3,3 | 10,5 | 14,3 | 1,41 | 1,70 | 17,7 / −39 | 2,5 |

SPY 14,3 / −23. Ön kayıt ölçütünün (t ≥ 2,6 dahil) tamamını geçen yok. K5 iki plasebonun %100'ünü geçti; ama fs2 2019-2026 verisiyle tasarlanmıştı ve dokunulmamış 2014-2016 başlangıçlarında evrenin 0,97'si.

## 2. tur: D7 "Düşmüş ama büyüyen"
5 yıl zirvesinin ≥%50 altında + EV/Satış ucuz yarıda + son çeyrek satış ≥ +%15 + hisse sayısı artışı ≤ %10. ~40 denemenin en iyisi.
- 2010-2023 başlangıçları (494 şirket, ayda ~16): 5 kat %4,8, 3 kat %13,8, yarıya düşen %19,7, medyan 1,10, ortalama 1,65 (aynı oynaklıktaki hisseler 1,46). Fark 0,19 kat, şirket bootstrap %95 [0,04; 0,36]; deneme sayısı için düzeltilmedi.
- Eşikler oynatılınca sonuç benzer (ort. 1,61-1,72). En çok kazandıran 10 şirket çıkınca üstünlük ilk ölçümde neredeyse sıfırlandı (1,49'a karşı 1,46).
- **Hiç kullanılmamış pencere:** 2023-12…2024-11 başlangıç, 24 ay: 1,92 kat (aynı oynaklık 1,46), K5 1,93 (1,43). 2024-12…2025-11 başlangıç, 12 ay: D7 1,26 (1,34), K5 1,24 (1,29) → ilki iyi, ikincisi geride.
- 36 ay tutma portföyü 2011-07…2026-11: D7 %17,2 / −53, K5 %16,7 / −39, evren %12,7 / −30, SPY %13,9 / −23. SPY'ye göre t 1,1 ve 1,2: kanıt yok. Aynı oynaklıktan 100 rastgele portföyün en iyisi %14,6 / %14,2.

## Borsadan çıkanlar
36 ayda kaybolan: bütün şirketlerde %16 (13 satın alma, 1,7 iflas), D7 benzerinde %25 (20 satın alma, 2,6 iflas, 3 diğer). Fiyat yerine halka açık değer kullanıldığı için D7 eşleşmesi yaklaşıktır. Satın alma 1,2 / iflas 0 / diğer 0,5 varsayımıyla ortalama kat D7 1,65 → 1,43, evren 1,43 → 1,34. 5 kat oranı alt sınırı: D7 %2,3, evren %0,9. Yani üstünlüğün yarıdan fazlası hayatta kalma yanlılığı olabilir.

## Örnek hisseler
D7 ve K5, erdem'in saydığı 8 hissenin **hiçbirini** hiçbir ay seçmedi: PLTR ve RKLB satışa göre pahalıydı, MU'nun satışı düşüyordu, SNDK/NBIS/IREN'in geçmişi yeni ya da eksikti, AAPL/AMD ölçütlere girmedi. Yakaladıkları: ASTS, CVNA, VRT, TSLA (2019), ATRO, POWL, HIMS, MOD, FSLR, NFLX (2012).

## Kendi ek fikirlerimiz (sınanmadı)
1. İçeriden alım (Form 4) ve fon girişi: SEC toplu verisi (www.sec.gov) gerekiyor.
2. Döngü dönüşü için stok/satış ve ürün fiyatı (MU, SNDK tipi); K3 yalnız satış ivmesiyle bunu yakalayamadı.
3. Bölünme/ayrılma ve yeniden listeleme (SNDK, NBIS): Form 10-12B listesiyle ayrı olay sınaması.
4. Sipariş defteri (RPO) büyümesi: 2018 sonrası var, kapsama düşük.
5. Tek hisse yerine 15-20 hisselik sepet: D7'de her 5 hisseden 1'i yarıya düşüyor.
