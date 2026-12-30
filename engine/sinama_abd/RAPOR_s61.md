# Sınama 61 · Uzun taban kırılımı (haftalık / aylık mum) — sonuç

Ön kayıt: ONKAYIT_s61.md (b8353aa0, ek 84b14a02). Betik s61_uzun_taban.py. Sonuç sonuc_s61_uzun_taban.json (koşu 52841068162, bot commit 3ee6352e).
Olay: kapanış önceki N mumun zirvesini ilk kez geçer (haftalık 52 / aylık 24 mum), zirve ≥ M mum önce, derinlik aralıkta. Giriş ertesi açılış, maliyet %0,4.
Kıyas: aynı gün o günkü S&P üyelerinden rastgele 5 hisse, aynı çıkış. Karar evreni U2 (o günkü S&P 500), üç başlangıç fazı.

## Ön kayıt kararı: 36 seçenekten 3'ü "aday" (hepsi taban, ortalama altı çıkışı)
Şart: rastgele farkı üç fazda artı, yıl kümeli t ≥ 2, 4 on yılın ≥ 3'ünde artı, portföy düşüşü SPY al-tut'tan (−%55,2) kötü değil.

| Seçenek (U2) | Rastgeleye fark (faz 0/1/2) | t | İşlem başı ort. / medyan | İsabet | Portföy yıllık / düşüş | 45 g artı |
|---|---|---|---|---|---|---|
| Haftalık, 3 ay, ortalama altı çıkış | +1,3 / +1,1 / +0,8 puan | 2,88 / 2,00 / 2,13 | +%1,9..2,4 / +%1,4..2,2 | %55-58 | ölçülmedi | ölçülmedi |
| Haftalık, 12 ay, ortalama altı çıkış | +3,7 / +3,1 / +2,6 | 3,41 / 2,69 / 3,10 | +%6,1..6,5 / −%3,1..−3,6 | %43 | 8,2 / 10,3 / 9,3 · −26 / −27 / −22 | .57 / .64 / .61 (ort .60) |
| Aylık, 12 ay, ortalama altı çıkış | +5,6 / +5,1 / +5,9 | 2,67 / 2,92 / 3,15 | +%8,6..9,0 / −%0,8..−1,5 | %47-48 | 10,0 / 10,2 / 9,7 · −24 / −22 / −23 | .60 / .64 / .60 (ort .61) |

SPY al-tut aynı dönemde yıllık %10,2, düşüş −%55,2. Ortalama altı çıkış: kapanış haftalıkta 40 hafta / aylıkta 10 ay ortalamasının altına inince ertesi açılış.

## Okuma
- Üstünlük gerçek ama küçük: rastgele hisseye göre işlem başı +1..+6 puan; isabet %50'nin altında, kazanç az sayıda büyük işlemden.
- Portföy (sinyal başına %10, en çok 10 pozisyon) SPY al-tut'tan az kazandırıyor (yıllık 8-10 vs 10,2), düşüşü yarı (−22..−27 vs −55).
- Fincan (çanak) alt kümesi hiçbir seçenekte rastgeleyi geçmedi; çoğunda eksi. Sabit süre (süre sonu) ve taban altı stop çıkışları t ≥ 2'yi üç fazda tutturamadı (aylık 12 ay en yakın: t 1,77-2,87).
- U0 (bugünkü havuz) yalnız bilgi: haftalık ortalama altı 3 seçenek geçiyor, aylık hiçbiri.
- Karar erdem'in: uzun vade trade olarak "SPY'den az kazanç, yarı düşüş" profili.
