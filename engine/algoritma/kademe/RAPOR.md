# PR #15 kademeli plan — sınama (20 Ara 2026, kesim 2026-12-11). Yalnız araştırma; hiçbir şey bağlanmadı.
Kod: kademe.py (panel → oos → sina). Tablo: sonuc/kademe.txt. Hisse sinyalleri: sonuc/hisse_oos.pkl (yeniden üretim).

## Ne ölçüldü
- Kural (docs/app.js kdCalc): hedef pay = min(piyasa w, hisse w); pay hedefe tek adımda en çok 25 puan yaklaşır; 5 seansta bir kontrol.
- piyasa w: büyüme-trend v1 + dt_poz piyasa (canlıdaki). hisse w: dt_poz hisse + hisse dip/tepe modeli sinyali (nedensel %95 eşik).
- Hisse modelinin eğitim verisi depoda yok → aynı 133 özellik ve aynı etiketle 274 hissede yıllık ileri yürüyüşle yeniden üretildi (2003-2026).
  rel20/60/250, beta120, dd_tum tanımları depoda yoktu, yeniden tanımlandı. Canlı modelle birebir aynı değil.
- Portföy: eşit ağırlıklı, her hisse kendi bütçesinde; boşta para bono faizi; günlük değerleme; maliyet tek yön 10 ve 30 bp; tam adet yuvarlaması yok.
- Evren bugünün listesi (hayatta kalma yanlılığı): al-tut %19 abartılı; seçenekler arası fark daha güvenilir, düzey değil.

## Sonuç (10 bp, 2003-2026; yıllık % / azami düşüş % / Sharpe / yıllık işlem hacmi)
| seçenek | tüm | 1. yarı | 2. yarı |
|---|---|---|---|
| al-tut | 19,29 / −49,7 / 0,88 / 0 | 18,55 | 20,24 |
| hisse kuralı (w_h) | 18,41 / −48,9 / 0,87 / 0,56 | 17,88 | 19,16 |
| piyasa kuralı (w_m) | 18,72 / −37,0 / 0,99 / 1,37 | 19,41 | 18,25 |
| min, her gün, sınırsız | 18,08 / −36,6 / 0,98 / 1,77 | 18,90 | 17,47 |
| **PR #15 (min, %25, 5 seans)** | **18,31 / −36,6 / 0,99 / 1,04** | 19,16 | 17,67 |
| min, %25, her gün | 18,30 / −36,6 / 0,99 / 1,44 | 19,14 | 17,67 |
| min, sınırsız, 5 seans | 18,60 / −36,6 / 1,01 / 1,18 | 19,42 | 17,99 |
- PR #15 ≈ piyasa kuralı (düşüş aynı, getiri 0,4 puan düşük, iki yarıda da). Hisse katmanı katkı vermiyor: tek başına al-tuttan 0,9 puan düşük, düşüşü değiştirmiyor.
- %25 adım ve 5 seans gecikme zarar vermiyor; işlem hacmini azaltıp "her gün sınırsız min"den biraz iyi. 30 bp'de sıralama aynı.
- Gecikme: hedef değişince pay hedefe ±2 puan medyan 4 seansta yaklaşıyor (ortalama azaltmada 21, alımda 16 seans; uzun kuyruk).
- 2008: piyasa kuralı −4,8, PR #15 −5,8 (5 seans gecikme), al-tut −31,0. 2020: PR #15 24,4 vs al-tut 31,9. 2022: −13,9 vs −15,1.
- Önceden kayıtlı "açıkça iyi" (mevcut kuraldan iki yarıda da iyi) sağlanmıyor. Öneri: hisse hedefini min'e katmadan yalnız piyasa w;
  adım/gecikme istenirse "5 seansta bir kontrol" zararsız.
