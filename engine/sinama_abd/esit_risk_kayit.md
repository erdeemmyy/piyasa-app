# Sınama 35 önceden kayıt (19 Ara 2026, sonuçlar görülmeden önce dala yazıldı)

(sonuçlara bakmadan, bu dosya ilk kez çalışmadan önce dala yazıldı; ayrıca esit_risk_kayit.md):
  · Havuz: her gün tarama (canli_havuz + f1 + f2 birleşimi, aynı sembol-gün bir kez), trend filtresi YOK, her gün hacim sırasında ilk 3, kapali'da alım yok.
  · Çıkışlar: 10g×1 (yayında), 10g×2, 20g×1, 20g×2; hepsinde H1'de yarı satış; ertesi gün açılış girişi; boşta nakit ^IRX (önceki seans).
  · Boyutlama A "sabit": işlem başına %1/3 risk (yayındaki %1'in her gün taramadaki karşılığı), %50 tavan.
  · Boyutlama B "eşit risk": aynı %1/3 temel risk × oynaklık çarpanı (hedef yıllık %15, son 60 seansın özsermaye getirisi, YALNIZ önceki seanslar,
    çarpan 0,25-2,0 arasına kırpılır) + toplam açık risk tavanı özsermayenin %15'i (başlangıç stopuna göre). Dört çıkışta aynı parametreler.
  · Maliyet: gidiş-dönüş %0,2 ve %0,5.
  · Dönemler: geliştirme 1993-01-01..2015-12-31, İLERİ TEST 2016-01-01..verinin sonu (parametreler yukarıda sabit; ileri test sonucuna göre değiştirilmez).
  · Karar kuralı ("açıkça iyi"): eşit risk boyutlamasında, iki maliyette de (a) 20g×2 − 10g×1 aylık getiri farkı tüm dönemde NW t ≥ 2,
    (b) ileri test döneminde yıllık getiri farkı > 0 ve Sharpe 20g×2 > 10g×1, (c) geliştirme döneminde de Sharpe 20g×2 > 10g×1. Biri tutmazsa "açıkça iyi değil".
  · Fiyatlar: Actions önbelleğindeki sabit kopya gunluk_1989.pkl (anahtar fiyat-kopya-20261219); sha256 sonuçta yazılır.
