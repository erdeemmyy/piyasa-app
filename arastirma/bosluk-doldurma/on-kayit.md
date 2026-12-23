# Boşluk doldurma sınaması: ön kayıt (23 Aralık 2026, sonuçlar görülmeden yazıldı)

Yalnız sınama. Uygulama, kural ve yayın değişmez.

## Soru
Açılış boşluğu hangi büyüklükte, kaç günde gerçekten doluyor? Beklemek kazandırıyor mu? Olağandışı hacim (balina vekili) bunu değiştiriyor mu?

## Veri
- O günkü S&P 500 üyeleri, batanlar dahil, fiyatı bulunabilenler (Motor ABD Sınama 42 listesi, 616 hisse). Fiyatı bulunamayan eski üyeler eksik; bu yüzden eski yıllar daha az güvenilir.
- Yahoo günlük mum. Ana dönem 2010-2026; yarılar 2010-2017 ve 2018-2026; kontrol 2000-2009.
- Süzgeç: önceki kapanış gerçek fiyatla ≥ 5 $, 20 gün ort. işlem tutarı ≥ 20 milyon $. Temettü ve bölünme günleri olay sayılmaz.

## Tanımlar
- Boşluk = açılış / önceki kapanış − 1. Yukarı ve aşağı ayrı.
- Aralıklar: %0,5-1, %1-2, %2-4, %4-7, %7-10, %10 üstü. İkinci bakış: boşluk / önceki 14 günlük ATR (0,25-0,5, 0,5-1, 1-2, 2 üstü).
- Doldu = fiyat önceki kapanışa değdi. Süre: aynı gün, 5, 20, 60 işlem günü.
- Kontrol 1 (boşluksuz gün): aynı hisse, 60 işlem günü içindeki, boşluğu %0,25'ten küçük rastgele bir gün; açılıştan aynı uzaklığa aynı yönde değme.
- Kontrol 2 (ayna): aynı gün, açılıştan aynı uzaklığa ters yönde (boşluğun yönünde) değme. Boşluk gününün yüksek oynaklığını eler.

## Kazanç (gidiş dönüş %0,2 maliyet düşülür)
- DOLMA İŞLEMİ: açılışta boşluğa ters gir (aşağıda al, yukarıda açığa sat), hedef önceki kapanış, dolmazsa 5. gün kapanışında çık. Stop yok. Ek süre: aynı gün ve 20 gün.
- BEKLEYİP ALMA (yukarı boşluk): 20 gün içinde dolarsa dolma fiyatından al ve 20. gün kapanışında sat; dolmazsa işlem yok (0). Karşılığı: boşluk günü açılışta al, 20. gün kapanışında sat.
- Fazla getiri = işlem getirisi − aynı sürede SPY (açığa satışta artı SPY). Açığa satışın ödünç ücreti sayılmaz, yani açığa satış sonucu iyimserdir.

## Balina vekili
Emirleri göremiyoruz. Vekil: boşluk günü hacmi / önceki 20 gün ortalaması. ≥ 2 kat = olağandışı, < 1,5 kat = olağan. Hacim ancak kapanışta bilindiği için yalnız gün sonunda hâlâ dolmamış boşluklara bakılır; dolma ve getiri kapanıştan sonra ölçülür. Bilanço günleri de hacmi artırır, bu balina demek değildir.

## Karar ölçütü (ana dönem, t değeri aya göre kümelenmiş)
- DOLMA GERÇEK: 5 günde dolma oranı iki kontrolden de en az 5 puan yüksek ve ikisinde t ≥ 3.
- KAZANDIRIR: 5 günlük dolma işlemi net > 0, SPY'den fazlası > 0 ve t ≥ 3, iki yarıda ve 2000-2009'da da artı. En az 300 olay.
- BALİNA ETKİLİ: aynı aralıkta olağandışı ve olağan hacmin 5 günlük dolma farkı ≥ 5 puan, t ≥ 3, iki yarıda aynı yönde.
- Ölçütü geçmeyen "yok" ya da "sınırda" diye açık yazılır. Çok aralık denendiği için t eşiği 2 değil 3.

## Kendi aday fikirlerim (ayrı raporlanır, karar ölçütüne girmez)
1. Piyasa boşluğu (SPY de aynı yönde ≥ %0,5) ile hisseye özel boşluk.
2. Tam boşluk (açılış önceki günün en yüksek/en düşüğünün dışında) ile kısmi boşluk.
3. Bilanço boşluğu (SEC 8-K 2.02 aynı gün ya da önceki işlem günü) ile habersiz boşluk.

## Kripto eki
CME Bitcoin vadeli (Yahoo BTC=F): hafta sonu boşluğu, aralıklar %0,5-1, %1-3, %3-5, %5 üstü; dolma 1, 5, 20 gün; kontrol yalnız ayna. Olay azsa sonuç bilgi amaçlıdır.
