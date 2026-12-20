# Ön kayıt: Olağandışı opsiyon akışı (#6) ve düşük oynaklık kırılımı (#7)
Yazıldı: 20 Ara 2026, sonuçlar görülmeden önce. Commit zamanı bu dosyanın tarihidir. Yazan: Claude (Opsiyon kolu).

## Veri (yalnız ücretsiz ve izinli)
- OCC günlük hacim, müşteri hesabı call/put, hisse bazında: 2024-12-18 → 2026-12-17 (engine/opsiyon/veri/occ).
- DoltHub günlük ~1 aylık ATM örtük oynaklık (IV), 94 büyük hisse: 2019-02 → 2026-12-11 (veri/iv.csv.gz).
- Yahoo günlük fiyat (düzeltilmiş açılış/kapanış).
- GERÇEK geçmiş opsiyon kotasyonu YOK (bilanco_zincir.csv.gz yalnız bilanço çevresi, 2.588 kaydın 375'i tam). Bu yüzden tüm geçmiş opsiyon fiyatları MODEL fiyatıdır (Black-Scholes, o günün gerçek IV'si, faiz 0). Model sonucu gerçekleşmiş sonuç sayılmaz.

## Evren
OCC ve IV'nin kesiştiği hisseler (en çok 94). Kaldıraçlı ETF ve ETF yok.

## Ortak işlem kuralları
- Tek standart kontrat (100 hisse), tamamı ödenmiş long call ya da long put; ayrı raporlanır.
- Giriş: sinyal günü kapanışından sonraki ilk seans; fiyat = model orta × (1 + makas/2), makas varsayımı ATM %4, %5 OTM %6, %10 OTM %10 (orta fiyata oranla).
- Çıkış: vade sonu ya da (ayrı ölçüm) model alış fiyatı (orta × (1 − makas/2)) ilk kez net 2× olduğu kapanış; "hedefe dokunma" ile "kapanışta gerçekleşebilir çıkış" ayrı yazılır.
- Ücret: kontrat başına 0,65 $ giriş + 0,65 $ çıkış. Toplam (prim + ücretler) ≤ 500 $; sonuçlar ≤25, >25–50, >50–100, >100–200, >200–300, >300–500 $ dilimlerinde (üst sınır dahil).
- Vade dilimleri 7–14, 15–30, 31–60, 61–90 gün; her dilimde hedef vadeye en yakın standart cuma (sentetik; model).
- Kullanım fiyatı: ATM, %5 OTM, %10 OTM.
- Aynı hisse + yön + vade diliminde 5 işlem günü içinde tekrar eden sinyal tek sayılır.

## Sinyaller
#6 Olağandışı akış (yalnız yayımlanmış veri; D günü OCC verisi D+1'de bilinir):
- A1: müşteri toplam hacmi ≥ 3 × kendi önceki 20 seans ortalaması.
- A2: müşteri call payı, kendi önceki 20 seans ortalamasından ≥ 20 puan yüksek → call; put payı ≥ 20 puan yüksek → put.
- A3: A1 ve A2 birlikte.
- "Balina" iddiası yok: emir yönü, açılış/kapanış, çok bacaklı işlem ve kimlik bilinmiyor.
#7 Düşük oynaklık kırılımı:
- B1: IV kendi önceki 252 gününün alt %20'sinde.
- B2: sıkışma: 20 günlük gerçekleşen oynaklık / 100 günlük < 0,7.
- B3: yönlü kırılım: kapanış önceki 20 günün en yükseğinin üstünde (call) ya da en düşüğünün altında (put).
- B4: B1 + B2 + B3 birlikte; ayrıca her ikili.
Kesişim: A3 ∩ B4 (aynı gün ve yön).

## Kontrol grubu
Aynı hisselerde, sinyal olmayan günlerden rastgele (tohum 7) seçilmiş, aynı yön, vade dilimi, kullanım fiyatı ve aynı ay; sinyal başına 3 kontrol.

## Dönemler
- #7: geliştirme 2019-02 → 2024-12, görülmemiş dönem 2025-01 → 2026-11.
- #6: OCC verisi yalnız 2 yıl → görülmemiş dönem yok; 2025 ve 2026 ayrı raporlanır.

## Başarı ölçütü (önceden)
Bir sinyal "işe yarar" sayılır ancak: maliyet sonrası işlem başına ortalama dolar sonucu kontrol grubundan yüksek, fark %95 güven aralığının (hisse-gün kümeli bootstrap, 2.000 tekrar) alt ucu sıfırın üstünde, ve iki alt dönemde de aynı yönde. Model fiyatı kullanıldığı için "işe yarar" çıksa bile canlı kullanımdan önce ileriye dönük gerçek kotasyonla (maxpain atm bid/ask kaydı ve kâğıt defteri) doğrulanır.

## Raporlanacaklar
Örneklem, ortalama ve medyan dolar sonucu, net 2×/3×/5×/10× sıklığı, tam kayıp oranı, en uzun zarar serisi, en iyi 3 işlem hariç sonuç, %95 güven aralığı, bilanço (60 gün içinde) etiketli/etiketsiz ayrımı, kapsama oranı.

## İleriye dönük izleme planı
İlk 100 yeni sanal işlem: her gün maxpain.py'nin gerçek ATM bid/ask kaydı + Küçük Bütçe kâğıt defteri (giriş ask, çıkış bid).
