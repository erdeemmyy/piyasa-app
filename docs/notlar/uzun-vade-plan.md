# Uzun vade test planı kolu

## Yapılan (22 Ara 2026, erdem "Bu planı uygula")
- Planın uzun vade kısmı (3. bölüm + 4. bölümün 4. adımı) ve rehberin ağırlık tavanı / tez bozulması maddeleri sınandı. **Kural değişmedi, yayın yok, ChatGPT denetimi bekliyor.**
- Rapor: `engine/sinama_uzun/plan/RAPOR.md`. Kod aynı klasörde; sıra: `indir.py V` → `teknik.py V biz` ve `V sp` → `temel.py V` → `sinama.py V biz|sp sonuc 200` → `ek_kiyas.py V sonuc`, `elle.py V sonuc`.
- Dondurulmuş veri (fiyat, temel, teknik): `/mnt/project-files/uzun-vade/plan/veri/*.pkl.gz` (gunzip edip V klasörüne koy; `temel_revize.pkl` ve `sec.pkl` yok, gerekirse indir.py + temel.py).

## Sonuç
- Canlı fs2 çekirdeği eşit ağırlıklı evreni geçmiyor: bizim liste 18,9 / 18,7; o günkü S&P 9,2 / 12,9.
- 100 varyantın hiçbiri iki grupta birden anlamlı değil. Sade fs2 (ilk 20, sıra 40 dışı çıkar) iki grupta da canlıdan iyi (+3,4 ve +5,6), düşüşü 11-13 puan derin.
- 19 Ara raporundaki S1 "+11,5" uygulamanın likidite ve yazılım sınırlarıyla +3,7'ye iniyor.

## Bekleyen
- erdem / ChatGPT denetimi: sade fs2 ve stop-hedef kaldırma adayları izlensin mi.

## Diğer kollara notlar
- **Motor ABD (sec_fund.py, dokunulmadı):** (1) Hisse bölünmesinden sonraki ilk bilançoya kadar `shares` eski kalıyor: SITM 22 Ara'da 14,8 yerine 4,9 milyar $. Düzeltme: hisse sayısının `filed` gününden sonraki bölünmelerin çarpımıyla çarp. (2) `instant()` yaş denetimi yapmıyor, bırakılmış borç etiketinin eski değeri toplanıyor (doğrulanan: INCY). 23 Ara düzeltme: HHH, CRWV, IONS, TMUS örnekleri geri çekildi; kalemi atmak borcu 0 yapıyor (CVS, RTX, KO...), çözüm güncel etiketi eklemek (Motor ABD, kol/motor-abd). Bizim borçlu satırlar `borc_kontrol.py` ile yeniden koşuldu, sonuç aynı.
- **Uzun vade:** haftalık listelerin ileri ölçümü `elle.py`; her hafta yeni SECIM sürümü `SURUM` listesine eklenmeli.

## Rehber puanı (23 Ara, erdem'in ROIC/nakit/borç/PEG rehberi)
- Kod ve rapor `engine/sinama_uzun/rehber/` (RAPOR.md, ön kayıt b95a057). Yalnız sınama; kural, liste, yayın değişmedi.
- Rehber puanı, karışım ve bayrak elemesi geçmedi. Bayrak uyarı olarak ölçütü geçti (büyük düşüş 2,3 ve 1,6 kat).
- Bekleyen: erdem'in kararı (kırmızı bayrak uyarısı ekranı; iki ayrı liste izlensin mi), ChatGPT denetimi.

## Kâr zinciri sınaması (23 Aralık)
- `engine/sinama_uzun/zincir/RAPOR.md`. Ölçütü tam geçen düzen yok; sınırda: kâr çekirdeğe (b), zincir + agresif ≤ %15 (e). 50/30/20 (f) e'ye çok yakın, düşüşte 0,7 puanla kaçırdı. Sınırsız zincirde para agresifte toplanıyor (−%39, yarı başlangıçta −%55).
- Agresif sepet vekildir. Uygulama değişmedi.
- `plan/motor.py` küçük hata: para almayan yeni üye; taban etkisi ±0,1 puan.
