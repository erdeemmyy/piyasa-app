# Fidelity "Technical Analysis for Options Trading" (2020) sunumu: opsiyon kısmı değerlendirmesi

25 Ara 2026, Claude (Opsiyon kolu). erdem: "Opsiyon için güncelleme yap". Yayına verilmedi; dal kol/opsiyon.

## 1. Sunumdakiler bizde var mı?

| Sunum | Bizde | Durum |
|---|---|---|
| s.14, 24: yöne göre strateji (yükselişte call al ya da put sat, düşüşte put al ya da call sat, yatayda condor/butterfly) | Yalnız call alımı var: trend/dip, ucuz uzun vade, bilanço öncesi, hedefli, küçük bütçe | Farklı. Put alımı sınamada zararlıydı (#6/#7 raporu). Prim satışı ve çok bacaklı stratejiler bilerek yok (bkz. 4). |
| s.17: kullanım fiyatı ve bacaklar destek/dirence göre | Seçim ATM ya da sabit OTM. Hedefli grup hissenin 1. hedefini kullanıyor (direnç gibi). | Seçimde yok, sınandı (2. bölüm: kötü). Bilgi olarak kartlara eklendi. |
| s.21: hareketli ortalamanın süresini opsiyon vadesiyle eşle | Trend: kapanış > SMA50 > SMA200 ve 63 günlük getiri > 0; vade ~91 gün | Kısmen uyumlu. SMA63 ile sınandı: kötüleşti. |
| s.22-24: kırılımda opsiyon | Yok | Daha önce sınandı, işe yaramadı (sina13; #7 B3: kırılım günü alınan opsiyon sıradan günlerden kötü). Yeniden koşulmadı. |
| s.25-27: Bollinger daralması, banda yaslanma, hedefi banttan seçme | Yok | Sınandı (2. bölüm): hiçbiri ölçütü geçmedi. Sıkışma tek başına #7'de de (B2) call için işe yaramamıştı. |
| s.30-31: giriş/çıkışı baştan yaz, küçük pozisyon | Çıkış kuralları motorda ve portföy takibinde vardı. Trend/dip ve küçük bütçe kartlarında yazmıyordu. Küçük bütçe 500 $ sınırı ve "en çok kayıp" var. | Eksik bilgi eklendi: "Çıkış planı" satırı. |
| s.32: oynaklığa göre strateji | "Opsiyon ucuz/pahalı (kendi geçmişine göre)" etiketi var (sina14, sınırda) | Var. |

## 2. Sınama (sina16_ta.py; sonuç veri/sonuc16_ta.json)

### Yöntem
- Evren: 94 büyük ABD hissesi. Dönem 2019-02 → 2026-09.
- Giriş aynı hissede 5 işlem gününde bir, sinyal ertesi açılışta.
- Fiyat Black-Scholes modelinden, o günün ~1 aylık ATM IV'siyle.
- Alış-satış farkı orta fiyatın %8'i + 0,6 × OTM oranı; ATM %8. Gerçek bilanço arifesi ATM makası medyanı %11'di. Komisyon 0,65 $.
- "2×": makas ve komisyon iki katı.
- Ölçütler (erdem 25 Ara):
  - 2× maliyette ortalama > 0.
  - 45 günlük dönemlerin ≥ %70'i artıda.
  - Liste temel listenin kopyası değil.
- Temel = bugünkü trend grubu: ~91 gün ATM call, +%50'de yarısı, +%100'de kalanın yarısı satılır.

### Sonuçlar
"Ort." işlem başına, primin yüzdesi olarak.

| Varyant | İşlem | 1× ort. | 2× ort. ($ / %) | 45 günlük dönem artı (2×) | 2019-22 / 2023-26 (1×) | Temelle ortak | Ölçüt |
|---|---|---|---|---|---|---|---|
| T0 temel (bugünkü) | 13.035 | %15,8 | +36 $ / %9,7 | %64,5 | %12,5 / %18,9 | — | **geçmedi** |
| T0 vadeye tut (karşılaştırma) | 13.035 | %35,3 | +191 $ / %30,0 | %67,7 | %27,5 / %42,6 | aynı | geçmedi |
| V1 kullanım fiyatı = 3 aylık direnç | 13.035 | %15,8 | +7 $ / %7,7 | %59,7 | %10,4 / %20,9 | aynı hisseler | geçmedi |
| V1s boğa call spread (ATM al, dirençte sat) | 13.035 | −%2,6 | −96 $ / −%20,4 | %21,0 | −%1,4 / −%3,7 | aynı | geçmedi (zarar) |
| V2 Bollinger daralması | 4.187 | %14,6 | +45 $ / %8,6 | %63,9 | %13,8 / %15,5 | %35 | geçmedi |
| V3 vadeye uygun SMA63 | 16.899 | %14,7 | +27 $ / %8,4 | %61,3 | %11,5 / %17,8 | %22 | geçmedi |
| V4 üst banda yaslanma | 1.061 | %17,1 | +57 $ / %11,2 | %62,9 | %13,2 / %20,5 | %21 | geçmedi |
| V5 çıkış: kapanış üst banda değince | 13.035 | %4,1 | −67 $ / −%4,2 | %45,2 | %2,1 / %6,0 | aynı | geçmedi (zarar) |
| K2 (benim) kullanım fiyatı = üst bant | 13.035 | %15,8 | +3 $ / %7,7 | %58,1 | %10,7 / %20,6 | aynı | geçmedi |
| K3 (benim) SMA20'ye geri çekilmede al | 5.611 | %13,5 | −0,4 $ / %7,2 | %59,7 | %11,5 / %15,5 | %32 | geçmedi |
| K4 (benim) ~182 gün vade | 12.558 | %28,2 | +207 $ / %22,0 | %75,0 | %19,6 / %37,0 | aynı hisseler | **geçti, ama şüpheli** |

### Okuma
- **Bugünkü kural da üç şartı geçmiyor.** 45 günlük dönemlerin yalnız %64,5'i artıda.
- **Sunumdaki seçim fikirlerinin hiçbiri ölçütü geçmedi:** destek/dirence göre kullanım fiyatı, spread, Bollinger, vadeye uygun ortalama. Spread ve "üst banttan çık" zarar ettirdi.
- **K4 (6 aylık vade) geçti ama güvenmiyorum.** Üç neden var:
  1. 6 aylık opsiyonu 1 aylık IV ile fiyatladım. Sakin dönemde uzun vadeli IV genelde daha yüksektir, yani model 6 aylık opsiyonu ucuz gösteriyor olabilir.
  2. Hisseler bugünün büyük şirketleri (hayatta kalan yanlılığı). Uzun call bu yükselişten en çok payı alır.
  3. 2022'de −%18,5.
  - Gerçek 6 aylık kotasyonla ileriye dönük izlenmeden seçime girmemeli.
- Mutlak rakamlar (ör. %15) iyimser: model fiyatı, skew yok, hayatta kalan yanlılığı. Karşılaştırma (varyant − temel) daha anlamlı.
- Bugün piyasa "dip" modunda; bu sınama trend grubunu ölçüyor.

### Daha önce sınanan, yeniden koşulmayanlar
- Kırılım sonrası call: katkısı yok (sina13).
- Kırılım günü opsiyon: sıradan günlerden kötü (#7 B3, B4).
- Sıkışma (HV20/HV100 < 0,7): call'da avantaj yok (#7 B2).
- IV yıllık alt %20: +16 puan, 7/8 yıl, sınırda (sina14). Etiket olarak var.

## 3. Kartlara eklenenler (bilgi, seçimi değiştirmez)
- **"3 aylık destek X$ (−%) · direnç Y$ (+%)":** son 63 işlem gününün en düşük/en yüksek kapanışı. Tüm öneri kartlarında, veri varsa.
- **"Çıkış planı":**
  - Trend/dip: +%50'de yarısını, +%100'de kalanın yarısını sat, kalanı vadeye.
  - Küçük bütçe: 2 katında sat, vadeye 7 gün kala kapat.
  - Her ikisinde de "en çok kayıp ödenen prim" yazıyor.
  - Diğer kartlarda çıkış zaten yazılı (+%200 yarı, bilanço ertesi gün, hedef/stop).

## 4. Prim satışı riski ve sunumdaki dayanaksız iddialar

### Prim satışı
- **Çıplak call satışında zarar sınırsızdır.**
- **Put satışında** en kötü zarar (kullanım fiyatı − prim) × 100'dür. Örnek: 50 $'lık put → 5.000 $'a yakın.
- Teminat (marjin) çağrısı ve erken atama riski vardır.
- Condor/butterfly'da zarar sınırlıdır, ama dört bacak = dört makas ve dört komisyon. Küçük hesapta getiriyi büyük ölçüde yer.
- Sunum "yükselişte put sat" diyor, bu zarar boyutunu söylemiyor.

### Dayanaksız iddialar (sunumda rakam ya da sınama yok)
- "Bantlar daralınca sert hareket ihtimali artar." Bizim sınamada daralmadan sonra alınan call/put sıradan günden iyi değil. Oynaklık kümelenmesi literatürü düşük oynaklığın sürme eğiliminde olduğunu söyler.
- "Birçok başarılı sistem kırılıma dayanır." Kaynak yok. Bizim opsiyon sınamalarımızda kırılım işe yaramadı.
- "Destek/direnç kırılımı trend başlangıcı, trend çizgisi kırılımı trend sonu." Kanıt yok.
- "Ortalamanın süresini vadeyle eşle." Öneri olarak makul, ama bizde iyileştirmedi.
- Grafikler "yalnız örnek" (illustrative). Seçilmiş örnekler sonuç kanıtı değildir.

## Yeniden üretmek
```
python engine/opsiyon/sina16_ta.py
```
Süre ~5 dk. Yahoo fiyatı /tmp/occ/fiyat_s16.pkl dosyasına önbelleklenir.
