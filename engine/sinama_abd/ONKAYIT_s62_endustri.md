# Sınama 62: endüstri kümesi · ön kayıt

1 Ocak 2027. erdem'in onayı ("Evet", 1 Oca 14:38): 2 aylık kuralda endüstri kümesi sınaması. Yalnız ölçüm: kural, motor, ekran değişmez, yayın yok.
Tanımlar sonuç görülmeden yazıldı. Sonradan eklenen her şey raporda "sonradan" diye işaretlenir.

## Soru
Aynı endüstriden birkaç hisse aynı günlerde güçlenirken (örnek SNDK, WDC, STX) gelen kırılım, tek başına gelen kırılımdan iyi mi?

## Taban
Canlı 2 aylık kural, canlıyla eşlenmiş sınama (esle_aday.py / saglam_kapanis.py ile aynı): 5 $ ve 20 milyon $ süzgeci, formasyon yok,
3 işlem gününde bir en hacimli 1 kurulum, 60 gün, hedef ×1,5, yarı satış yok, %2 risk (SPY<200 ve >50 g iken %1), SPY<200 ve <50 g iken AL yok,
ertesi gün açılışta giriş, %0,2 maliyet, boşta para bono (portfoy_mtm sürüm 3). Üç başlangıç günü (faz 0/1/2).
U0 = bizim havuz (canli_havuz, hayatta kalma yanlılığı var). U2 = o günkü S&P 500 üyeleri (batan/çıkan şirketlerin çoğu fiyatsız: 916 çıkıştan
yalnız 150'si fiyatlı; U2 de iyimser).

## Tanımlar (az tutuldu)
- Endüstri: SEC SIC kodunun ilk 3 hanesi (bugünkü kod; şirketin geçmişteki sektörü farklı olabilir). K3'te 4 hane.
- Akran: aynı endüstrideki öbür hisseler; U0'da havuzun hisseleri, U2'de yalnız o gün S&P üyesi olanlar. Hisse kendisi sayılmaz.
- Güçlenme: kapanış önceki 20 seansın en yüksek kapanışının üstünde (20 g kapanış zirvesi).
- Pencere: sinyal günü dahil son 5 seans (t−4 … t). Yalnız sinyal gününe kadarki veri kullanılır.

Adaylar (hepsi 2 aylık):
- K1 küme: ≥ 2 akran 5 seansta 20 g zirvesi yaptı · öne (aynı gün bayraklı kurulum sırada önce)
- K1 küme · yalnız (bayraksız kurulum İZLEME)
- K2 sıkı küme: ≥ 3 akran ve akranların ≥ %30'u · öne
- K3 dar endüstri: SIC 4 hane, ≥ 2 akran · öne

Kendi adaylarım (ayrı başlıkta raporlanır):
- O1 52 hafta zirvesi kümesi: ≥ 2 akran 5 seansta 252 g kapanış zirvesi · öne
- O2 taze küme: K1 doğru ve 20 seans önce (t−20) akranların < %10'u 5 seanslık 20 g zirvesindeydi · öne

Karşılaştırma (aday değil, aynı düzenekle koşulur):
- R41 Sınama 41: akran sektörü (SIC 2 hane, 126 g ortalama getiri) günlük sıranın üst yarısı · yalnız
- R56 Sınama 56 F2: hissenin SPDR sektör ETF'i EMA50 altındaysa AL yok (ETF yoksa serbest)

## Ölçüt
Mevcut ölçüt (yakin_donem.olc, değişmedi): ANA 2010-2026 fark > 0, NW t ≥ 1,64, 10 plasebodan (aynı ay, aynı sayıda rastgele bayrak) en çok 1'i
adaydan iyi, en büyük düşüş tabandan en çok 5 puan kötü, YAKIN 2017-2026 fark > 0, ESKİ 1996-2009 fark ≥ −3. Kararlar ham değerle
(yuvarlanmamış getiri farkı, ham t).
Kural 23 şartları (ANA 2010-2026):
- Ş1 işlem maliyeti 2 katında (%0,4) yıllık getiri > 0 ve aynı maliyetteki tabandan yüksek.
- Ş2 45 işlem günlük örtüşmeyen dönemlerin artıda olan payı, üç başlangıç gününün ortalaması ≥ %60 (erdem 30 Ara "eşiği düşürmek istiyorum").
- Ş3 aylık getirinin 2 haftalık liste tabanıyla korelasyonu < 0,7.
"Geçti" = üç başlangıç gününün üçünde ölçüt + Ş1 + Ş3, ve Ş2 ortalaması. U0 ve U2 ayrı yazılır; yalnız ikisinde de geçen önerilir.

## Örtüşme (41/56 bilgisini tekrarlıyor mu)
2 aylık havuzun tüm kurulumlarında (AL yok günleri hariç): bayrak oranları, K1 ile R41 ve R56 bayraklarının phi korelasyonu ve Jaccard benzerliği,
60 seans ileri getiri (ertesi açılış → 60. seans kapanışı) K1 var/yok farkı: tümü, R41 içinde/dışında, R56 içinde/dışında (aylık farkların t'si).
K1'in farkı R41 ve R56 katmanlarının içinde kayboluyorsa "aynı bilgiyi tekrarlıyor" yazılır.

## Girdi
Sabit fiyat kopyaları (gunluk_1989.pkl, u2_fiyat_1989.pkl), gerçek (bölünmesiz) fiyat kopyası gercek_fiyat.pkl (ilk koşuda indirilir, Actions
önbelleğinde kalır), SIC sic_genis.csv.gz, ETF sektor_etf.csv.gz. Betik s62_endustri.py.

## Sonradan düzeltme (1 Oca, denetim #28 yorum 8284205649; sonuç görülmeden önceki tanımı değiştirmez, uygulamasını düzeltir)
- t kararı ham (yuvarlanmamış) NW t ile: 1,639 geçmez.
- 10 geçerli plasebo yoksa karar "eksik" (eskiden plasebo yokken şart geçmiş sayılıyordu).
- Ş2 gün başına bayraklanmaz; üç başlangıç gününün ham 45 g payları ortalanır (s62_ozet.py, birlesik_s62). Birim sınama test_s62_kume.py.
- (denetim #28 yorum 8285402170) Örtüşme ölçüsünde ileri getiri (hisse, gün) başına bir kez, birleştirme çoktan-bire denetimli; plasebo yalnız sonlu
  getirilerle sayılır (10 sonlu yoksa "eksik"); Ş2 ortalaması ham paylarla (artida_ham), yuvarlama yalnız gösterimde.
