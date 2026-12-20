# ABD Piyasa Radarı — deney planı (sonuçlar görülmeden yazıldı, 20 Ara 2026)
Issue #11. Yalnız araştırma; canlı kod, ekran, emir yok. Bu dosya sonuçlardan önce commit'lenir; sonradan değişen her şey "PLAN DIŞI" diye raporlanır.

## Evren ve veri (kesim 2026-12-11, Yahoo + depodaki FRED önbelleği)
- Hedef seriler: SPY (1993-02), QQQ (1999-03). Uzun geçmiş için vekil: ^GSPC (1961) ve ^NDX (1985), fiyat endeksi. 1990-öncesi yalnız ısınma.
- Gruplar (her serinin başladığı tarihten; karşılaştırmalar ortak aralıkta):
  G1 fiyat: SMA50/200 uzaklığı, 5/20/60/120/250g momentum, 52h zirveden/dipten uzaklık, 20g oynaklık, RSI14 (Wilder).
  G2 genişlik: 9 SPDR sektör ETF'inin 50/200g üstü oranı (1999+), RSP/SPY (2003+), IWM/SPY (2000+; öncesi ^RUT/^GSPC 1988+),
     hisse evreni 50/200g üstü oranı, yükselen−düşen, 52h yeni zirve−dip (depodaki 274 hisse, 2000+). UYARI: hisse evreni bugünün listesi
     (hayatta kalma yanlılığı) → bu alt grup ayrıca etiketlenir; NYSE A-D ve yeni zirve/dip verisi erişilemiyor.
     Uyumsuzluk: endeks 52h zirveye %3 yakınken genişlik 60g önceye göre düşük (tepe yönü); endeks 52h dipte iken genişlik 60g önceye göre yüksek (dip yönü).
  G3 oynaklık: VIX düzeyi/20g değişimi (1990+), VIX/VIX3M (2006+), SKEW (1990+).
  G4 opsiyon akışı: CBOE put/call toplam/hisse (2003-10…2019-10, depodaki dosya; sonrası yok).
  G5 kredi ve faiz: BAA10Y (1986+, yüksek getirili OAS erişilemiyor → vekil), HYG/IEF (2007+), T10Y3M, DGS10 60g değişimi, DTB3.
  G6 makro: UNRATE 12 ay ortalamasına göre (45 gün gecikme; ilk yayın verisi ALFRED erişilemiyor → revizyon yanlılığı açıkça not edilir).
  Yönetici alımları: kamuya açık geçmiş seri bu ortamda yok → SINANAMADI. Kurumsal akış: doğrudan veri yok; vekil kullanılmaz.

## Etiketler (yalnız değerlendirme için)
- %10 ZigZag (kapanış), #10 ile aynı. Her dönüş için: dönüş tarihi (tepe/dip günü), teyit tarihi (%10 ters hareketin tamamlandığı gün).
- Hedef: y_tepe(t,h)=1 ⇔ (t, t+h] içinde bir ZigZag tepesi var; y_dip aynı şekilde. h ∈ {5, 20, 60} işlem günü. Dip ve tepe ayrı modeller.
- Eğitimde yalnız o tarihte kesinleşmiş etiket: T anında eğitimde kullanılan örnekler s+h ≤ (T'den önce teyit edilen son dönüşün tarihi).
- Örtüşme: eğitim ile test arasında h günlük boşluk (purge).

## Modeller ve ileri yürüyüş
- (a) Basit kurallar (önceden sabit): K1 kapanış<SMA200 (tepe), K2 VIX/VIX3M>1 (dip), K3 RSI14<30 (dip) / >70 (tepe),
  K4 genişlik uyumsuzluğu (iki yön), K5 BAA10Y 60g değişimi > +0,5 puan (tepe).
- (b) Lojistik regresyon (standartlaştırılmış, L2, C=1). (c) Ağaç: sklearn HistGradientBoosting (max_depth 3, 200 iter, lr 0,05, sabit).
- Özellik kümeleri: G1; G1+G2; G1+G3; G1+G5; G1+G6; G1+G4 (2003-2019); hepsi (G4 hariç). → 7 küme × 2 model + 5 kural.
- İleri yürüyüş: her yılın başında yeniden eğit (genişleyen pencere), o yılı tahmin et. İlk test yılı: kümenin verisinin başlamasından 8 yıl sonra.
- Toplam varyant: 2 seri × 2 hedef × 3 ufuk × (14 model + 5 kural) = 228. Hepsi raporlanır; en iyiyi seçip öne çıkarmak yok.

## Ana başarı ölçütü (önceden)
- Sınıflama: test dönemi AUC (dönüş öngörüsü) ve G1'e göre AUC farkı; güven için 1 yıllık blok bootstrap (%90 aralık).
  Bir grup "katkı veriyor" sayılır ⇔ AUC farkı > 0 ve %90 aralığın alt ucu > 0, iki alt dönemde de (test döneminin ilk ve ikinci yarısı) artı.
- Puanlar olasılık diye sunulmaz; kalibrasyon (Brier, güvenilirlik tablosu) ayrıca raporlanır.
- Alarm: puan ≥ eğitim dönemindeki puanların %90 yüzdeliği. Tekrarlayan alarm: 20 işlem günü sessizlikten sonra gelen alarm yeni olay.
  Olay doğru ⇔ ilk alarm gününden sonraki h gün içinde aynı yönde ZigZag dönüşü. Rapor: alarm sayısı, doğru oranı, yakalanan dönüşler,
  yanlış alarm, dönüşten kaç gün önce ilk alarm (medyan).

## Strateji (önceden sabit ağırlıklar, yalnız endeks)
- Puanlar: tepe20 ve dip20 = "hepsi" kümesi lojistik modelinin alarmı (yukarıdaki %90 kuralı).
- Durum ve ağırlık (öncelik sırasıyla): 1) Toparlanma: dip20 alarmı VEYA (kapanış<SMA200 ve kapanış>SMA50) → %60.
  2) Sert düşüş: kapanış<SMA200 ve 52h zirveden ≥%20 aşağıda → %20. 3) Düşüş başlangıcı: kapanış<SMA200 → %40.
  4) Tepe riski: tepe20 alarmı (kapanış≥SMA200) → %70. 5) Güçlü yükseliş: diğer → %100.
- İşlem: sinyal t kapanışı, ertesi seans kapanışında işlem, tek yön 10 ve 30 bp, nakit ^IRX (1993-) faizi.
- Karşılaştırma: SPY/QQQ al-tut, mevcut büyüme-trend (dt_poz + buyume_trend v1), #10 bant+RSI (ChatGPT tanımı),
  aynı oynaklıkta sabit karışım (SPY + bono, ağırlık = strateji oynaklığı / SPY oynaklığı).
- Dönemler: tüm test, 2000, 2008, 2018, 2020, 2022, 2023-2026 ayrı. Ölçüler: yıllık bileşik getiri, azami düşüş, Sharpe, yıllık işlem hacmi
  (ağırlık değişimi toplamı), kaçırılan yükseliş (yatırım dışı günlerde al-tut getirisi).
- Açıkça iyi ⇔ maliyet sonrası Sharpe ve getiri, mevcut kurala göre tüm testte VE ilk/ikinci yarıda daha iyi, 30 bp'de de.

## Bu turda YAPILMAYAN (sonraki tura): hisse sepetleri (büyüme/sektör lideri, bilanço, yüksek beta, küçük büyüme).
Sebep: geçmiş endeks üyeliği ve batan şirketler verisi yok; bugünün evreniyle ölçmek yanlı sonuç verir. Ayrı ve açıkça etiketli yapılacak.

## Kendi aday fikirlerimiz (ayrı rapor)
- A1 Sektör dönüşü: savunma sektörleri (XLU+XLP+XLV) / döngüsel (XLY+XLI+XLF) oranının 60g değişimi (tepe öncesi savunmaya kayma).
- A2 Bakır/altın oranı 60g değişimi (büyüme beklentisi).
- A3 VIX vadesi tersine dönüp düzelmesi: VIX/VIX3M 1'in üstünden altına iniş (dip teyidi).
- A4 Oynaklık sıkışması: 20g oynaklık 1 yıllık en düşük %10'da iken endeks zirvede (tepe yönü).
- A5 Dolar endeksi 60g momentumu.
Her biri G1'e eklenerek aynı ölçütle (AUC farkı, iki yarı) sınanır.
