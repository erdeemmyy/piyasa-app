# Kâr zinciri sınaması: ön kayıt

23 Aralık 2026, sonuçlara bakılmadan yazıldı. erdem: "Trade'den elde edilen kâr yarı uzun vadeye yarı altın gümüşe, uzun vadeden elde edilen kârlar agresiflere gibi bir zincirleme yapalım", "Başka bir sırayla da olabilir hangisi mantıklıysa onu söyle". Yalnız sınama.

## Parçalar
- **Trade:** canlı kuralın Motor ABD'de canlıyla eşlenmiş hâli (`baz_hat.py`, kol/motor-abd 35dfbc0; `portfoy_mtm` sürüm 3): ertesi açılışta giriş, %0,2 gidiş-dönüş maliyet, boş nakit hazine bonosunda, 3 başlangıç günü. Trade parası 2 haftalık ve 2 aylık listeye yarı yarıya bölünür, sonra birbirine aktarılmaz.
- **Uzun vade çekirdeği:** canlı çekirdek kural (`../plan/`, A tabanı; 20 hisse, 8 başlangıç haftası).
- **Altın+gümüş:** GLD ve SLV, her katkı yarı yarıya, sonra dokunulmaz.
- **Agresif: VEKİLDİR.** Uygulamadaki agresif liste bugünün bilgisiyle seçildi, geçmişe taşınamaz. Yerine her çeyrek başında, o gün uygun hisseler içinde son 252 günün en oynak 20 hissesi, eşit ağırlık.
- Maliyet her alım ve satımda %0,1; SPY, altın ve para aktarımları dahil. Vergi sonuçlara katılmaz, ayrı satırda.

## Kurallar
- Başlangıç: bütün para trade'de, 3 Ocak 2011. Bitiş: trade kurulum kaydının bittiği 23 Eylül 2026 (iki grupta aynı).
- **Gerçekleşmiş trade kârı:** iki listenin kapanan işlemlerinin ve yarı satışlarının net kârı (birikmiş). Yalnız önceki zirvesini aşan kısım, ay sonunda, eldeki nakitle sınırlı çekilir: önceki zarar kapanmadan çekim yok. Çekilen para ertesi işlem günü açılışında yatırılır. Bono faizi trade'de kalır.
- **Gerçekleşmiş uzun vade kârı:** çekirdekte satılan ve ay başında azaltılan hisselerin ortalama maliyete göre net kârı; aynı zirve kuralı. Çekilecek para çekirdekten orantılı satılır.

## Düzenler
- a: kâr trade'de kalır
- b: kârın tamamı çekirdeğe, çekirdek kârı içeride
- c: kârın tamamı SPY'ye
- d: erdem'in zinciri: yarı çekirdek, yarı altın+gümüş; çekirdek kârı agresife
- e: d + agresif toplam paranın %15'ini geçemez; fazlası çekirdeğe döner
- f: Genel Müdür'ün sırası: %50 çekirdek, %30 altın+gümüş, %20 agresif; agresif %20'yi geçince fazlası çekirdek ve altına 5:3 oranında; çekirdek kârı içeride
- Bilgi için: 0a bütün para baştan SPY'de, 0b baştan çekirdekte
- **g (kendi fikrim):** kârın yarısı SPY'ye, yarısı altın+gümüşe, başka aktarım yok. En az parça ve en az satış.

f'nin yüzde duyarlılığı (en iyisi seçilmez, yalnız aralık verilir): 60/30/10, 60/20/20, 50/40/10, 50/20/30, 40/40/20, 40/30/30; agresif sınırı %10 ve %30.
Başlangıç duyarlılığı: a-g, paranın yarısı trade, yarısı (düzenin çekirdek ya da SPY hedefi; a'da trade) ile.
  Ortak başlangıç için hepsinde yarı trade, yarı çekirdek kullanılır.

## Ölçü
Üç trade günü × sekiz çekirdek haftası = 24 yolun ortalaması (para 24'e bölünmüş gibi). Yıllık getiri, en büyük düşüş, dönem sonunda paranın dağılımı, a'ya ve SPY'ye aylık fark (NW t, 3 gecikme). İki grup: bizim liste (şişik) ve o günkü S&P 500 üyeleri.

**Karar:** bir düzen "mantıklı" sayılır: iki grupta da a'dan yüksek getiri ve daha az ya da eşit düşüş, ikisinde de t ≥ 2. "Sınırda": aynı yön, t şartı yok. d ile f arasında seçim de aynı ölçütle.
