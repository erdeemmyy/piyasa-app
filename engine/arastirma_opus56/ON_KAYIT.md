# Ön kayıt: "How to Turn Claude Opus 5.6 Into a 24/7 Autonomous Trader" (Khairallah AL-Awady) yazısındaki fikirler

23 Aralık 2026. Sonuçlar görülmeden yazıldı. Yalnız sınama: canlı kurala, uygulamaya, yayına dokunulmaz.
Kaynak: erdem'in ekran kaydı ve gönderdiği dört kod parçası (durum sınıflandırıcı, sağlık oranı, pencere bölücü, devre kesici).
Sınıflandırıcı kodda sayısal eşik yok, kararı dil modeline bırakıyor. Geçmişi modele sınıflandırtmak sızıntı olur (model o yılları biliyor);
durumlar yazının metnindeki eşiklerle sabit kuralla kurulur. "(benim)" = yazıda sayı yok, ben seçtim.

## Veri ve düzen
- U2: o günkü S&P 500 üyeleri, fiyatı bulunan batanlar dahil (Motor ABD, sp500_fiyat_durum). Fiyat Yahoo. ANA 2010-2026 (karar), ESKİ 1996-2009 (kontrol).
- Faz 0/1/2: her 3 işlem gününde bir taramanın üç başlangıç günü. Canlı kural portföyü portfoy_mtm sürüm 3 hesabıyla (Decimal, ROUND_HALF_EVEN), ertesi açılış, %0,2 maliyet, boşta bono.
- Kıyas: aynı hisseleri eşit tut, SPY al-tut, rastgele.
- Karar kapanışta bilinen veriyle verilir, işlem ertesi açılışta.

## Piyasa durumu (SPY, günlük; 4 saatlik geçmiş yok)
- RV20 = 20 günlük gerçekleşen oynaklık. ER20 = yön verimliliği = |20 günlük net değişim| / günlük mutlak değişimler toplamı.
- VOL_EXPANSION: VIX > VIX3M, ya da VIX > 60 günlük ortalama + 1,5 sigma (60 gün benim). VIX3M'nin olmadığı yıllarda yalnız ikinci koşul.
- QUIET_TREND: değilse ve RV20 < RV20'nin 60 günlük ortancası ve ER20 ≥ 0,30 (0,30 benim; duyarlılık 0,20 ve 0,40).
- MEAN_REVERT_CHOP: geri kalan. (Yazı durumlar birbirini dışlar diyor; dar tanımın kaç günü kapsadığı ayrıca yazılır: ER20 < 0,30 ve 10 günde 5 günlük VWAP'ı ≥ 3 kesme.)
- Durum ancak 2 gün üst üste gelirse değişir. 
- MACRO_EVENT_RISK: ertesi seans FOMC kararı ya da istihdam raporu. CPI takvimine bu ortamdan erişilemedi. İstihdam günü BLS kuralıyla hesaplanır
  (ayın 12'sini içeren haftadan sonraki üçüncü cuma), FOMC günleri 2010-2026 için bellekten yazıldı, kaynaktan doğrulanamadı. Bu yüzden yalnız ayrı bir duyarlılık (G2), ANA dönemde.

## 1. Canlı kurallara (2 hafta, 2 ay) eklenen adaylar
- G1 yazının kırılım kapısı: yeni alım yalnız QUIET_TREND ve VOL_EXPANSION'ın ilk 5 gününde ("early"; 5 benim).
- G2: G1 + ertesi seans FOMC/istihdam ise alım yok.
- G3 sağlık oranı: son 30 takvim gününde kapanan gölge işlemlerin ortalama R'si / o güne kadar kapanan tüm işlemlerin ortalama R'si. ≥0,80 tam, 0,40-0,80 yarım, altı sıfır.
  Uzun ortalama ≤0 ise sıfır. 30 günde kapanan işlem yoksa tam. İlk 50 işlem tam (benim).
- G4 devre kesici: günlük ≤−%2 ya da RV20'nin 60 günlük yüzdeliği ≥90 → ertesi gün yeni alım yarım; günlük ≤−%4 → ertesi gün alım yok; 5 seanslık getiri ≤−%6 → ertesi açılışta hepsi
  satılır, kilit. Yeniden başlama (benim): 5 seans sonra kendiliğinden; duyarlılık 20 seans. Kilit açılınca haftalık ölçü sıfırdan başlar.
  Ayrıca iki parçası ayrı: G4v yalnız oynaklık, G4p yalnız hesap kaybı. Veri gecikmesi, kayma, eşleşme şartları ölçülemez.
- G5: G1+G3+G4 birlikte. G6: yazının risk tavanı (işlem başı %1; 2 haftada %0,5).
- Kendi adaylarım: K1 boştaki nakit bono yerine SPY'de (SPY geçişi tek yön %0,05). K2 = K1 ama SPY 200 günlük altındayken bono. K3 tek ve sade kapı: VIX > VIX3M ise yeni alım yok (2007+).
### Ölçüt
- YARIYOR: ANA üç faz ortalaması canlıdan yüksek, en az 2 fazda yüksek, aylık fark Newey-West t ≥ 1,64, ESKİ ortalaması canlıdan düşük değil, ve kapılarda (G1, G3, G4v, K3)
  aynı kapının takvimde rastgele kaydırılmış 100 halinin en az 95'inden iyi.
- RİSKİ DÜŞÜRÜYOR: ANA ve ESKİ'de en büyük düşüş canlıdan en az 3 puan az VE aynı düşüşe riski sabit oranda küçülterek ulaşmaktan daha çok getiri bırakıyor.
- Tersi YARAMIYOR; arası SINIRDA. 11 aday × 2 liste denendiği için t değerlerine Holm düzeltmesi de yazılır.
- Canlı kural zaten eşit tutun ve SPY'nin gerisinde: bir aday canlıyı geçse bile SPY'yi geçmiyorsa bu açıkça yazılır.

## 2. Yazının stratejileri, tek başına
- A sıkışma kırılımı (yalnız long): 10 günlük oynaklık son 30 değerin en düşük %15'inde (önceki 5 günün birinde); bugün kapanış önceki 10 günün en yükseğinin üstünde, gün aralığı > ATR14,
  hacim > 1,3 × 20 günlük ortalama. Hacim oranı en yüksek 3 hisse, ertesi açılışta al, 5. gün kapanışta sat (yazının en uzun tutuşu). Duyarlılık 10 gün. (pencereler benim)
- B çiftler: 9 SPDR sektör ETF'si (36 çift) ve kripto (BTC ile ETH, LTC, XRP, BCH, ADA, BNB, DOGE, LINK, SOL). Pencere: 180 eğitim, 10 boşluk, 45 sınama (kendi işlem günü).
  Eğitimde: log fiyat regresyonu, artık birim kök t < −3,37, yarı ömür < 3 gün. Sınamada |z| ≥ 2,2 → ertesi açılış; z sıfırı geçince, 5 gün dolunca ya da |z| > 4 → ertesi açılış çıkış.
  Çift brüt tutarının %0,2'si gidiş-dönüş; açığa satış kirası yok sayılır (iyimser). En çok 10 çift, her biri %10. Duyarlılık: yarı ömür < 10 gün.
- C vadeli/fonlama farkı: fonlama geçmişine erişim yok → ÖLÇÜLEMEDİ.
- D haber sonrası devam: SEC 8-K 2.02 bilanço günü tepkisi ≥ +%5 (benim), sonraki 2-4. günde en yüksek tepkili 3 hisse, 5 gün. Motor ABD Sınama 46 bilanço sonrasını genel olarak yaramıyor
  buldu; burada yeni olan yalnız "sadece VOL_EXPANSION'da" kapısı.
- Her biri: kapısız, kendi durum kapısıyla (A: G1; B: CHOP; D: VOL_EXPANSION), kapının 200 rastgele kaydırması, 100 rastgele hisse (A, D), %0,4 maliyet.
- Durum ayrımı YARIYOR: kapılı işlem başı getiri kapalı günlerdekinden yüksek (t ≥ 1,64) ve kapılı portföy 200 kaydırmanın %95'inden iyi.
- Strateji YARIYOR: ANA ve ESKİ'de (B kriptoda yalnız ANA) maliyet sonrası artı, rastgelenin ≥95'inden iyi ve SPY'yi geçiyor.
- Masa: A, B, D en çok %35'er, durum kapısı + sağlık oranı; kapısız sabit ağırlıkla ve SPY ile kıyas.

## 3. Yazının doğrulama kapıları
45 günlük pencerelerin ≥%70'i artı, 2 kat maliyette artı, diğer stratejilerle günlük ilişki <0,35. Sınadığım stratejilerde serbest ayar yok; bu yüzden eğitim penceresi yalnız B'de kullanılır,
diğerlerinde pencereler yalnız sınama dilimidir. Kapıların kendisi de sınanır: 100 rastgele hisse stratejisinin ve SPY'nin kaçı geçiyor? Boşluk = 2 × en uzun tutuş (2 hafta: 20, 2 ay: 120 gün).
