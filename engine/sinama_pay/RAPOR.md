# Pay dağıtımı sınaması: sonuç

25 Aralık 2026. Ölçütler sonuç görülmeden yazıldı (`ON_KAYIT.md`). Uygulamada hiçbir şey değişmedi.

## Kısa sonuç
- **Dokuz yöntemin hiçbiri ölçütü geçmedi.** Tema ve Agresif'te bugünkü payların değişmesi önerilmiyor.
- Riski azaltan yöntemler düşüşü biraz azaltıyor ama getiriyi de düşürüyor.
- **Sınırda kalan tek yöntem:** Riskfolio "en yüksek Sharpe". Oynak S&P hisselerinde iyi, Agresif'te iyi, Tema'da kötü.
- **Yan bulgu:** Tema ile Agresif neredeyse aynı hareket ediyor (günlük bağıntı 0,89; 2024'ten beri 0,94). Sekiz hisse ikisinde de var: CRDO, KTOS, MP, MU, NTRA, OUST, RKLB, TER (Tema'nın %37'si, Agresif'in %26'sı).

## O günkü S&P 500 üyeleri, 2010-2026 (karar burada verildi)
Her yıl 20 hisselik 60 rastgele sepet, çeyrekte bir dengeleme. Yıllık getiri / en büyük düşüş, sepetlerin ortancası. t: eşit paya karşı.

| Yöntem | Tüm üyeler | t | Oynak üçte bir | t | Karar |
|---|---|---|---|---|---|
| **Eşit pay (taban)** | %13,0 / −%39,5 | | %13,5 / −%44,6 | | |
| Riskfolio: en düşük oynaklık | %11,8 / −%37,1 | −1,3 | %11,4 / −%40,0 | −1,9 | geçmedi |
| Riskfolio: en düşük CVaR | %11,7 / −%36,4 | −1,3 | %11,6 / −%41,0 | −1,8 | geçmedi |
| Riskfolio: risk eşitleme | %12,5 / −%37,5 | −1,4 | %13,0 / −%43,3 | −1,6 | geçmedi |
| Riskfolio: HRP | %12,1 / −%37,2 | −1,5 | %11,9 / −%42,9 | −2,1 | geçmedi |
| Riskfolio: en yüksek Sharpe | %13,1 / −%37,6 | −0,3 | %14,3 / −%40,3 | 0,5 | **sınırda** |
| Kendi: oynaklığa ters | %12,6 / −%38,1 | −1,5 | %13,0 / −%43,8 | −1,9 | geçmedi |
| Kendi: yarı eşit yarı HRP | %12,6 / −%37,9 | −1,5 | %12,8 / −%43,4 | −2,2 | geçmedi |
| Kendi: momentum eğimli | %13,0 / −%38,6 | −0,2 | %13,9 / −%42,8 | 0,5 | geçmedi |
| Kendi: eşit + nakit freni | %11,3 / −%39,5 | −2,3 | %9,5 / −%44,9 | −3,1 | geçmedi, zararlı |
| SPY al-bekle | %13,6 / −%33,7 | | aynı | | |

"En yüksek Sharpe" oynak grupta düşüş koşulunu iki dönemde de sağladı (3,1 ve 4,0 puan az düşüş), tüm üyelerde sağlamadı (1,6 puan; gereken 3).

## Tema ve Agresif (bugünden seçilmiş hisseler; yalnız farklara bakılır)
| Pay | Tema 2017-26 | Tema 2024-26 | Agresif 2017-26 | Agresif 2024-26 |
|---|---|---|---|---|
| **Bugünkü** | %47,8 / −%46,8 | %81,1 / −%40,3 | %39,5 / −%45,4 | %81,2 / −%34,8 |
| Eşit | %47,0 / −%49,0 | %77,3 / −%42,0 | %37,4 / −%46,0 | %80,1 / −%34,9 |
| En düşük oynaklık | %39,1 / −%43,8 | %60,3 / −%26,9 | %37,1 / −%45,0 | %69,9 / −%31,5 |
| En düşük CVaR | %40,1 / −%45,2 | %49,3 / −%27,4 | %36,8 / −%46,0 | %67,6 / −%32,4 |
| Risk eşitleme | %46,3 / −%48,5 | %75,7 / −%32,0 | %40,6 / −%45,9 | %84,7 / −%33,5 |
| HRP | %40,8 / −%55,3 | %67,1 / −%29,7 | %38,4 / −%47,2 | %84,9 / −%30,2 |
| En yüksek Sharpe | %46,0 / −%56,3 | %56,7 / −%37,6 | %45,4 / −%44,9 | %98,0 / −%38,2 |

Bugünkü pay ile eşit pay arasındaki fark (0,9-3,7 puan) şans sınırında (|t| ≤ 0,8). Getiriler gelecek beklentisi değildir. Kendi adaylar ve ayrıntı: `sonuc/sonuc.csv`.

## Üç doğrulama şartı
| | İki kat maliyet | 45 günlük dönemlerin artıda olanı (en az %70) |
|---|---|---|
| Eşit pay, S&P tüm / oynak | %12,8 / %13,3 | %70,2 geçti / %65,6 kaldı |
| En yüksek Sharpe, S&P tüm / oynak | %12,7 / %13,9, geçti (eşit paya farkı −0,3 / +0,8) | %71,0 geçti / %66,7 kaldı |
| Tema bugünkü pay, 2017-26 | %47,7 | %71,2 geçti |
| Agresif bugünkü pay, 2017-26 | %39,3 | %67,9 kaldı (2024-26'da %76,4) |
| SPY | işlem yok | %75,4 |

Listelerin benzerliği şartı pay dağıtımına uymaz: yeni hisse listesi üretmiyoruz. Bilgi olarak Tema-Agresif bağıntısı 0,89 (2017-26) ve 0,94 (2024-26).

## Güvenilirlik
- S&P sepetlerinde batan ve devralınan şirketlerin bir kısmının fiyatı yok; bütün yöntemler biraz iyi görünür, aralarındaki fark daha az etkilenir.
- Tema'da 2017'de 24 hisseden 8'i, Agresif'te 40'tan 15'i vardı; eski dönem az hisseye dayanıyor. HAWK, FRVO, INFQ, XE, FPS ve SPCX geçmişi kısa olduğu için hiç girmedi.
- Dokuz yöntem denendi; tek yöntemin sınırda çıkması şansla da olur.
- Riskfolio 41.320 hesabın 59'unda çözüm bulamadı; o çeyreklerde eşit pay kullanıldı.
- Çeyrekte bir dengeleme varsayıldı. Uygulamada dengeleme takvimi yok.

## Yeniden çalıştırma
`indir.py` → `sina.py` (kullanım dosya başlarında; `pip install riskfolio-lib yfinance`, motor gereksinimlerine eklenmedi).
