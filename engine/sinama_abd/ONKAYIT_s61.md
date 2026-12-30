# Sınama 61 ön kaydı (30 Ara 2026; erdem "bu tarz oluşumlar uzun vade trade olarak verilebilir"; sonuç görülmeden yazıldı)

Betik: s61_uzun_taban.py. Evren: U2 o günkü S&P 500 (batanlar dahil, ana sonuç), U0 canlı havuz (bilgi). 1996-2026.
Mumlar: haftalık (3 faz: hafta Pazartesi / Çarşamba / Cuma biter) ve aylık (3 faz: ay 1. / 11. / 21. günü başlar).
Uzun taban kırılımı: mum kapanışı önceki N mumun en yükseğinin ilk kez üstünde; o zirve en az M mum önce; zirveden sonraki dip derinliği aralıkta.
- haftalık: N=52, M=26 (≥6 ay taban), derinlik %15-50, taban altı = son 13 haftanın dibi, uzun ortalama = 40 hafta
- aylık: N=24, M=12 (≥1 yıl taban), derinlik %20-60, taban altı = son 3 ayın dibi, uzun ortalama = 10 ay
Fincan (tabanın alt kümesi): dip tabanın ortasında (sol ve sağ kol ≥ taban uzunluğunun 1/3'ü), son bölgenin dibi derinliğin üst yarısında (kulp).
Giriş: kırılım mumunun ertesi seansı açılış. Tutma 3/6/12 ay (63/126/252 seans). Çıkış: (1) süre sonu, (2) günlük kapanış taban altında → ertesi açılış,
(3) günlük kapanış uzun ortalamanın (mum kapanışında bilinen) altında → ertesi açılış; (2) ve (3) en çok süre sonuna kadar.
Maliyet gidiş-dönüş %0,4 (2×). Kıyas: aynı giriş/çıkış günlerinde SPY; aynı gün o günkü üyelerden rastgele 5 hisse aynı çıkış kuralıyla
(taban altı rastgelede son 13 hafta/3 ay dibi). Ölçüler: ortalama/medyan getiri, isabet, SPY ve rastgele farkı, yıl kümeli t (rastgele farkı), on yıllar,
portföy (sinyal başına %10, en çok 10 pozisyon, Decimal nakit): yıllık getiri ve en büyük düşüş; SPY al-tut.
Karar: rastgele farkı U2'de iki aralıktan en az birinde üç fazın hepsinde artı, yıl t ≥ 2, dört on yılın en az üçünde artı ve portföy SPY al-tut düşüşünden
kötü değilse "aday"; değilse uzun vade trade olarak önerilmez. Toplam: 2 tür × 3 süre × 3 çıkış × 2 aralık = 36 seçenek (her biri 3 fazda).
Ek (30 Ara 21:08 UTC, koşu başlamadan önce; erdem "eşiği düşürmek istiyorum", Genel Müdür okuması %60): kural 23 Ş2 eşiği %70 yerine %60, üç fazın ortalaması ≥ %60.
Portföy eğrisinde 45 günlük dönemlerin artı payı raporlanır; Ş1 (2× maliyet) zaten bu sınamanın maliyeti.
