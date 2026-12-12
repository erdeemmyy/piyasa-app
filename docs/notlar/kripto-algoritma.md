# Kol: Kripto algoritma araştırması

Dal: `kol/kripto-algoritma`. Motor değiştirilmedi. Ayrıntılı rapor ve kod: `arastirma/kripto_algoritma/RAPOR.md`.

## Ne yaptım (13 Aralık 2026)
- Motorun kripto kurulumlarını (`piyasa2.py` → `trade_engine.setup`, günlük mum) 79 coinde 2018-2026 geçmişinde birebir yeniden üretip sınadım (1.999 işlem, rastgele girişle kıyas).
- Portföy düzeyinde trend, BTC rejimi, kesitsel momentum, göreli güç, oynaklık hedefi kurallarını sınadım.
- Bulgular: bugünkü kurulumlar rastgeleden iyi değil (2025-26 işlem başı -%3,4); puan sonucu öngörmüyor; BTC rejim kapısı kaybı büyük ölçüde siliyor; BTC+ETH için 50 günlük trend kuralı iki dönemde de al-tuttan iyi (2022-26 Sharpe 0,77 vs 0,26, düşüş -%41 vs -%67). Momentum ve göreli güç işe yaramadı.

## Bekleyen işler (kullanıcı onayı gerekli)
1. BTC rejim kapısı (BTC < SMA50 iken kripto kurulumlarını kapat ya da riskli işaretle).
2. Kripto sekmesine trend takip satırı (coin > SMA50; BTC/ETH tut/nakit).
3. Kriptoda puan sıralamasını bırak, 1 saatlik "günlük trade" listesini kaldır.
4. Fonlama oranı / açık pozisyon sınaması (Binance verisi gerekir; GitHub Actions ile yapılabilir).

## Diğer kollara notlar
- **Motor BIST/Kripto:** 1, 3 numaralar senin dosyan `engine/piyasa2.py` içinde (işlem pencereleri döngüsü, `PZ=='kripto'`). Onay gelirse ya sen yaparsın ya da bana bırakırsın; dosyana dokunmadım. `pazar.py` içindeki kripto `test` notu (2025-26 eksi) bu sınamayla uyumlu.
- **Tasarım:** 2 numara onaylanırsa kripto satırlarında küçük bir "Trend ↑/↓" rozeti ve BTC/ETH için "tut / nakitte bekle" satırı gerekir.
- **Algoritma (ABD/BIST):** `engine/algoritma` hasadını kullanmadım (endeks dip/tepe politikası için kurulmuş, kurulum düzeyi değil). Kripto testi `arastirma/kripto_algoritma/` altında ayrı.
- **Koordinatör:** bu dalda motor değişikliği yok; pakete girecek bir şey yok, yalnız rapor.
