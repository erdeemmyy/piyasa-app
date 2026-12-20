# @cevikfinance "MARKET CONTEXT" rejim sinyali: kaynak, yeniden kurulum, sınama (20 Ara 2026)

İstek (erdem): "Bu sinyaller nerden geliyor", "Bul öğren uygula". Koordinatör: kaynağı bul, kendi verimizle yeniden kur, "üst üste 3 gün Rebound" sınansın, kural/ekran bağlanmasın.

## 1. Kaynak
- Açık bir tanım bulunamadı. Tablo Cuma Cevik'in X hesabından (@cevikfinance); kendisi ücretli "Future Alpha Club" (Nasdaq/S&P swing topluluğu, Skool) kurucusu. Web aramasında (normal + kapsamlı) Market Regime / Rebound / Risk-off / Caution tanımı yok; skool.com bu ortamdan erişilemiyor. Büyük olasılıkla kendi ya da topluluğun aracı. **Aşağıdaki kural bir tahmin, kaynak değildir.**
- Tablodaki SPY/QQQ yüzdeleri 7-17 Ara kapanışlarıyla birebir; 18 Ara +%1,05 (kapanış +%1,48) → tablo gün içinde alınmış.

## 2. Yeniden kurulum (açık eşdeğer)
- d200 = kapanış/SMA200 − 1. Risk-off: d200 < −z2; Caution: −z2 ≤ d200 < −z1; Rebound: son `bak` seansta Risk-off varken günlük getiri ≥ `yuk`.
- Tablo günleri: Caution (7-9 Ara) SPY SMA200'ün %1,1-1,6 altında; Risk-off (10-15 Ara) %3,8-6,1 altında; Rebound (16-18 Ara) Risk-off sonrası artı günler.
- 240 varyanttan 108'i 10 günün hepsini tutuyor → tanım bu veriyle **belirlenemez**; sonuçlar 108 varyantın dağılımı (medyan, en düşük-en yüksek).

## 3. "Üst üste 3 gün Rebound" sonrası (ertesi kapanış giriş, %0,2 gidiş-dönüş, olaylar arası ≥20 seans)
Medyan varyant; parantez: tüm günler ortalaması. Ölçü: endeks/ETF fiyat getirisi (temettüsüz), olay başına.

| Seri | Dönem | Olay | 5g | 20g | 60g |
|---|---|---|---|---|---|
| ^GSPC | 1962-1989 | 15 | −0,03 (0,14) | −0,36 (0,55) | 4,57 (1,64) |
| ^GSPC | 1990-2007 | 5,5 | −0,18 (0,18) | 0,13 (0,70) | 4,10 (2,08) |
| ^GSPC | 2008-2026 | 14 | −0,33 (0,20) | 1,07 (0,81) | 3,49 (2,51) |
| SPY | 1994-2007 | 3,5 | −1,88 (0,22) | 0,56 (0,83) | 2,03 (2,46) |
| SPY | 2008-2026 | 14 | −0,34 (0,24) | 1,85 (0,95) | 3,61 (2,95) |
| QQQ | 2000-2026 | 26,5 | 0,91 (0,22) | 0,29 (0,86) | 0,74 (2,53) |
| ^NDX | 1986-2007 | 20 | 1,56 (0,32) | 1,27 (1,25) | 8,52 (3,75) |
| ^NDX | 2008-2026 | 13 | 0,34 (0,32) | 3,46 (1,28) | 4,68 (4,00) |

- Aynı koşul tabanı (son `bak` seansta Risk-off olan tüm günler), SPY 2008-26: 20g 1,23, 60g 2,82 → olayın farkı +0,6 / +0,8 puan.
- Mevcut piyasa kuralının olay günlerindeki ağırlığı medyan 0,47-0,81; bugün w = 1,00 (kural zaten tam yatırımda).
- Bugün (18 Ara gün içi, ilk tutan varyant): son 5 etiket R R B B B → bugün bir "3 Rebound" olayı.

**Değerlendirme:** olay sayısı küçük (3-27), varyanta göre geniş aralık (SPY 1994-07 20g −1,6..+4,1), 20 günde ^GSPC 1962-89 ve 1990-07 tüm günlerin altında, QQQ 20/60 günde tüm günlerin altında, 5 günde çoğu dönem eksi. 60 günde ^GSPC/^NDX'te tüm günlerin üstünde ama bu, dipten sonraki genel toparlanmayla (aynı koşul tabanı) büyük ölçüde açıklanıyor. **Açıkça iyi değil.**

## 4. Kendi adaylarımız (ayrı)
| Aday | Sonuç |
|---|---|
| A1 üç gün üst üste ≥+%1 | SPY 1994-07 20g 3,00 (10 olay), 2008-26 2,32 (14); ^GSPC 1962-89 20g −0,25; QQQ 20g 0,17 / 60g 1,87 (tüm günlerin altında) → karışık |
| A2 10 günde ≥+%8, SMA200 altında | SPY 2008-26: 8 olay, 20g 5,34 (%100 artı), 60g 10,36; ^GSPC 2008-26 9 olay 5,08/9,91; önceki dönemlerde yalnız 60g üstün (5,9-6,0 vs 1,6-2,1); QQQ 25 olay −0,71/−2,50 → en güçlü ama az olay ve QQQ'da eksi |
| A3 SMA200 üstüne dönüş | ^GSPC 1962-89 iyi, SPY 2008-26 20g −0,88 → karışık |
| A4 VIX/VIX3M 1 üstünden 0,9 altına | tüm günlerin altında |
| A5 %10+ düşüşte 3 günün 2'sinde ≥+%1 | QQQ −1,33/−1,60, SPY tüm günlerin altında |

## 5. Radar ile ilişki
Piyasa Radarı (issue #11): fiyatın ötesindeki göstergeler katkısız; dip tarafında fiyat modeli biraz bilgi taşıyor (PR-AUC tabanın ~2 katı), tepe tarafında yok. Bu çalışma aynı yönde: "düşüş sonrası güçlü toparlanma" 60 günde biraz bilgi taşıyor, kısa vadede ve QQQ'da yok.

## 6. Öneri
Bağlanmasın. Rebound etiketi mevcut kurala bilgi eklemiyor (kural olay günlerinde zaten ağırlığı artırıyor; bugün w=1). İstenirse yalnız "bilgi · sınanmamış" olarak izlenebilir; A2 ileride daha fazla olayla yeniden bakılacak aday. Karar erdem'in.

Betik: `rejim.py`; çıktı `sonuc/rejim.txt`, olay listesi `sonuc/uc_rebound.csv`.
