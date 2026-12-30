# Sınama 60 ön kaydı (30 Ara 2026; erdem @Venu_7_ görselleri; sonuç görülmeden yazıldı)

Betik: s60_adr_darbant.py. Düzen Sınama 59 ile aynı (U0/U2, 3 faz, canlı fiyat/tutar ve oynaklık/beta kapısı, 2h ilk 3 %1 10 g, 2a 3 günde bir ilk 1 ×1,5 60 g,
ertesi açılış, %0,2, bono, 500 $ hesap, kural 23 üç şartı). Mevcut havuz kama/üçgen formasyon kurulumlarını içerir.

ADR = 100·(son 20 günün ortalama yüksek/düşük − 1), günlük mum.
- a: mevcut kural, yalnız ADR %3-7 adaylar
- b: mevcut kural, eleme yok, ADR > %10 iken risk yarım (canlı boyut zaten stop mesafesine göre: risk sabit, pozisyon = risk / stop mesafesi)
- K (kendi): mevcut kural, ADR < %3 ele

"Güçlü hissede dar bant" (Genel Müdür önerisi; eşikler engine/saglam_tarama.py, canlı tarama ile aynı kod):
güçlü = 126 g getirisi − SPY'ninki o gün evrende üst %20 (U2'de o günkü üyeler); dar bant = son 5 mumun (en yüksek − en düşük) ≤ 2,5 ATR ve bant üstü ≥ 252 g zirvenin %90'ı.
- D kırılım: dünkü bant dar ve güçlü, bugün kapanış bant üstünde (ilk kırılım); stop bant altı − 0,1 ATR (1-3,5 ATR); H1 +1R, H2 +2R; sıra göreli güç
- D+hacim: kırılım günü hacmi ≥ 1,3 × 20 g ortalama
- D önce al: bant ilk oluştuğu gün (kırılmadan), ertesi açılış girişi; stop bant altı − 0,1 ATR
- E (canlı tarama tanımı) = D + EMA20 > EMA50 ve EMA20 5 günde yükseliyor + bantta hacim önceki 20 günden az + ADR %3-7; kırılım ve önce al ayrı
Önce-kırılım ölçüsü (U0 ve U2, faz 0, tüm günler): bandın ilk günü, sonraki 10 işlem gününde önce bant üstünde kapanış (yukarı) mı, bant altında kapanış (aşağı) mı;
rastgele güçlü hisse günleri (bant dar değil) kendi 5 günlük bandıyla kıyas. 10 g getiri ortalama/medyan.
Toplam: 8 seçenek × 2 liste × 2 evren = 32 karşılaştırma, her biri 3 fazda. Karar kuralı Sınama 59 ile aynı. Ayrıca 23 örnek hissenin bugünkü durumu ve bugünkü tarama.
Örnek hisseler sonucu görülerek seçilmiş; kural onlara göre ayarlanmaz.
