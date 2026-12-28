# Sınama 56: EMA kuralları (Martin Luk gönderisi) · ön kayıt

28 Aralık 2026. Bu dosya hiçbir sonuç üretilmeden yazıldı. Yalnız ölçüm: kural, motor ve ekran değişmez.
Kaynak: erdem'in attığı X gönderisi (@onestoplossx). Gönderi tanım vermiyor; aşağıdaki tanımlar benim okumam.

## Önceden bilinen (kör olmadığım kısım)
Sınama 44-49 ve sınama denetimi: EMA9 geri çekilmesi tek başına ölçüldü (S&P ertesi açılış 2010-26: %0,7 / −27).
Açığa satışın önceki tanımları zarar etti. Yeni olan: canlı AL ile birleşimler, EMA50 tepkisinde satış, SMA/EMA çevirisi.
Kod okunarak bulundu (sonuç değil): canlı kurulum motoru hisse tarafında zaten EMA20 ve EMA50 kullanıyor (`trade_engine.ind`).
SMA olanlar yalnız piyasa kapısı (SPY 200 ve 50 gün) ve hacim ortalaması (20 gün).

## Ortak ölçü
- Veri: Yahoo günlük, temettü ve bölünme düzeltilmiş, 1989 → 18 Aralık 2026.
- Hisse grupları: U0 bizim liste (bugünkü hisseler, batan yok: yukarı şişik), U2 o günkü S&P 500 üyeleri (çıkanların çoğunun fiyatı yok: hafif şişik),
  U3 ayarda kullanılmamış hisseler (`u3_secim_kaydi.csv`; borsadan çıkan yok).
- Ortak şart: 20 g ortalama işlem tutarı ≥ 20 milyon $, en az 300 gün geçmiş, `evren` oynaklık/beta süzgeci (canlıyla aynı).
- Alım ertesi açılış (ana). Maliyet gidiş-dönüş %0,2 (ana) ve %0,4 (2x şartı).
- Dönemler: 2010-26 ana, 1990-2009 kontrol, 2017-26 bilgi. Hisse sayısı 1990'larda azdır, işlem sayısı yazılır.
- Portföy: üç tarama başlangıcı (3 günde bir) ayrı ayrı ve ortalama; boşta nakit hazine bonosu; tek hisse en çok %50; kaldıraç yok.
- Karşılaştırma: SPY al-tut (temettü dahil), en büyük düşüş günlük kapanıştan.

## Geçme şartları
- Kapı A (sinyal): aynı gün aynı gruptaki hisselerin ortalamasına göre fark, ay kümeli t ≥ 2, üç grubun en az ikisinde; hiçbirinde t ≤ −2.
- Kapı B (portföy): 2x maliyette artı; 45 işlem günlük ardışık dönemlerin ≥ %70'i artı; canlı listelerle aylık getiri korelasyonu < 0,7.
- Canlı kurala ek/süzgeç: üç başlangıcın üçünde de iyileşme ve ortalama aylık farkta Newey-West t ≥ 1,64, U0 ve U2'de aynı yön.
- Üç cevap: "işe yarıyor", "yaramıyor", "bu veriyle anlaşılamıyor".

## 1. EMA9 dönüşünde alım
**Trend:** kapanış > EMA50, EMA9 > EMA21 > EMA50, EMA21 5 gün öncesinden yüksek, 63 g getiri grubun o günkü ilk %20'sinde.
**Geri çekilme:** son 10 günün en yükseği 2-7 gün önce; o tepeden beri en az bir dip ≤ EMA9.
**Dönüş günü:** kapanış > EMA9, kapanış > açılış, kapanış > dünkü kapanış ve (dip ≤ EMA9 ya da dünkü kapanış < EMA9).
**Stop:** tepeden beri en düşük − 0,1 ATR; mesafe 0,5-3 ATR'ye kırpılır.
- 1a tek başına: her gün 63 g getirisi en yüksek ilk 3 (ana) ve ilk 5; işlem başına %0,5 risk; çıkış: 3R'de yarısı, stop girişe, kalan EMA9 altı kapanışta.
- 1b tek başına, canlı çıkışlarla: 2 haftalık tesisat (ilk 3, %1) ve 2 aylık tesisat (1. hisse, %2), hedefler 1,5R / 2,5R, canlı piyasa kapısı.
- 1c ikinci giriş: canlı AL (hacimli kırılım) vermiş hisse 20 işlem günü içinde ilk kez EMA9 dönüşü verirse. (i) kırılım yerine, (ii) kırılıma ek aday.
- 1d süzgeç: canlı AL'lardan yalnız son 5 günde EMA9 dönüşü olmuşlar.
- 1e sıralama: canlı AL'larda EMA9 dönüşü olanlar öne, içinde hacme göre.

## 2. EMA50 kaybı sonrası tepkide açığa satış
**Kayıp:** son 40 gün içinde kapanış EMA50 altına inmiş, inişten önceki 25 günün en az 20'sinde kapanış üstündeymiş; sonra kapanış EMA50'nin en az 1 ATR altını görmüş.
**Tepki:** bugün tepe ≥ EMA50 − 0,25 ATR, kapanış < EMA50, kapanış < dünkü kapanış. Her kayıpta ilk tepki. Ertesi açılışta satış.
**Stop:** max(son 5 günün tepesi, EMA50) + 0,5 ATR. **Çıkış:** stop; kapanış > EMA50; +3R'de yarısı ve stop girişe; en çok 20 işlem günü.
**Ödünç:** hisse yıllık %3, ETF %1, 3x ETF %5 (varsayım; gerçek ödünç faizi geçmişi elimde yok).
- 2a sektör ve tema ETF'leri (27 adet, 1998+). 2b hisseler (U0, U2, U3), günde en oynak ilk 3. 2c aynısı yalnız SPY < EMA50 iken.
- 2d kaldıraçlı: sinyal ana ETF'te, işlem gerçek fiyatla 3x ETF'i açığa satarak ve ters ETF alarak (SMH→SOXL/SOXS, GDX→NUGT/DUST, XLF→FAS/FAZ, XLK→TECL/TECS,
  QQQ→TQQQ/SQQQ, IWM→TNA/TZA, XBI→LABU/LABD, XLE→ERX/ERY). Gerçek fiyat kullanıldığı için erime sonucun içindedir; ayrıca ters ETF ile ideal −k·günlük getiri farkı yazılır.
- 2e eski yıllar: Fidelity Select sektör fonları 1989+ (yalnız kapanış fiyatı var; tepki şartı kapanışla).
- Canlı 2 aylık ve 2 haftalık ile birlikte: aynı hesapta, işlem başına %0,5 risk.

## 3. EMA mı SMA mı
Canlı kuralın tamamı aynı, yalnız ortalama türü değişir: (a) SPY kapısı SMA200/50 → EMA200/50; (b) hacim ortalaması SMA20 → EMA20 (seçilen kurulumların hacim sırası);
(c) ters yön: hisse EMA20/EMA50 → SMA20/SMA50 (EMA'nın bir şey katıp katmadığını gösterir).

## 4. Kendi aday fikirlerim (gönderiden değil)
- F1 "9 sihirli mi": 1. tanımda 9 yerine 5, 7, 12, 15, 21 ve SMA9. Beklenti: komşular benzerse 9'un özelliği yok.
- F2 sektör kapısı: hissenin sektör ETF'i EMA50 altındaysa AL verme (açığa satmak yerine uzak dur). Canlı iki listede.
- F3 canlı 2 aylıkta EMA21 izleyen çıkış: kâr 1R'yi geçtikten sonra kapanış EMA21 altına inince sat.
- F4 stop sonrası geri dönüş: canlı AL'dan stop olmuş hisse 10 gün içinde EMA9 dönüşü verirse yeniden al.

Deneme sayısı raporda toplam olarak yazılır. Tek başına t ≈ 2 kanıt sayılmaz.

## Ek (sonuçların bir kısmı görüldükten SONRA, bu ek tanımın sonucu görülmeden yazıldı)
Gönderideki SOXL (Temmuz 2026) ve DUST örneklerine baktım: 2. maddedeki tanımım SMH ve GDX'te 2026'da hiç sinyal vermiyor, yani onun yaptığını tam temsil etmiyor.
**2g gevşek tanım:** son 10 kapanışın en az 5'i EMA50 altında, bugün tepe ≥ EMA50 − 0,25 ATR, kapanış < EMA50, kapanış < dünkü kapanış; son 5 günde sinyal yok.
"1 ATR uzaklaşma" ve "öncesinde 20 gün üstünde" şartları yok. Stop, çıkış, ödünç ve gruplar aynı. ETF'ler, 3x ETF'ler ve hisselerde ölçülür.
Aynı ek için 2h: 2g + EMA50 5 gün öncesinden düşük (düşen ortalama).
Fon verisinde (yalnız kapanış) tepe = dün ve bugünkü kapanışın büyüğü; ilk koşuda günün kapanışı alınmıştı ve sinyal neredeyse hiç çıkmıyordu, düzeltildi.

## Ek 2 (28 Aralık, bağımsız denetimden sonra; ana sonuçlar biliniyordu)
**Ödünç düzeltmesi:** giriş günü 1 takvim günü, taşınan pozisyonda önceki işlem gününden bu yana geçen gün. R hesabıyla aynı toplam.
**Ertesi açılış çıkışı (`CIKIS=ertesi`):** kapanıştan üretilen her çıkış (EMA, süre dolması, canlı kuralın süre ve izleme çıkışları, F3) ertesi günün açılışında. Stop ve hedef emirleri aynı. Ertesi günü olmayan işlem son kapanışla açık sayılır.
Nakit de bir gün geç gelir. F4 yalnız gerçek stop çıkışlarını sayar.

## Ek 3 (28 Aralık, denetimden sonra; ana sonuçlar biliniyordu)
**2. hedef kararı (`T2KARAR`):** `sat` = hedefe değince her zaman hedeften sat. `kapanis` = gün kapanışında EMA20 üstündeyse iz sür, değilse o kapanışta (`CIKIS=ertesi` ile ertesi açılışta) sat. İkisi de ölçülür; eski kod kapanışı gün içinde biliyordu.
