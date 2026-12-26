# Pay dağıtımı sınaması: ön kayıt

25 Aralık 2026, hiçbir getiri görülmeden yazıldı. Yalnız sınama; uygulamada bir şey değişmez.

## Soru
Tema ve Agresif'te payları elle verdik. Eşit pay ya da riske göre hesaplanan pay (Riskfolio-Lib 8.0.1) daha iyi mi?

## Neden asıl karar S&P 500'de
Tema ve Agresif hisseleri bugünden seçildi; geçmişte getirileri şişkin. Orada yalnız **yöntemlerin birbirine göre farkı** okunur. Karar, o günkü S&P 500 üyelerinden rastgele kurulan sepetlerde verilir.

## Düzen
- Fiyat: dondurulmuş veri, 18 Aralık 2026'ya kadar, Adj Close. Eksik Tema/Agresif hisseleri Yahoo'dan aynı güne kadar eklenir.
- S&P: 2010-2026; her yıl başı o günkü üyelerden 20 hisselik 60 rastgele sepet; aynı sepetler bütün yöntemlere. İki grup: **tüm üyeler** ve **oynak üçte bir** (son 252 günün oynaklığına göre; Agresif'e benzer).
- Paylar çeyrek başında yalnız önceki 252 günün getirisiyle hesaplanır, ertesi kapanıştan uygulanır, çeyrek içinde kendi hâline bırakılır. Maliyet: işlem gören tutarın %0,1'i. Fiyatı biten hisse son fiyatından nakde döner.
- Tema/Agresif: 2017-2026 ve 2024-2026; 253 günlük geçmişi olmayan hisse o çeyrek alınmaz, bugünkü paylar kalanlar arasında oranlanır.

## Yöntemler
- **Bugünkü pay** (yalnız Tema/Agresif) · **Eşit pay** (taban)
- Riskfolio: en düşük oynaklık (tek hisse en çok 2/N) · en düşük CVaR (aynı tavan) · risk eşitleme · HRP · en yüksek Sharpe (aynı tavan)
- Kendi adaylarım, ayrı raporlanır: A oynaklığa ters pay · B yarısı eşit yarısı HRP · C son 12 ayın (son ay hariç) sırasına göre eğimli pay (0,5-1,5 kat) · D eşit pay, sepetin 60 günlük oynaklığı %25'i geçince kısmen nakit (faizsiz)

## Ölçü
Yıllık getiri ve en büyük düşüş (sepetlerin ortancası), eşit paya karşı günlük fark serisinden t (60 sepetin ortalaması, Newey-West 20 gün), 2010-17 ve 2018-26 ayrı.

## Karar
- **Geçti:** iki S&P grubunda da (a) getiri farkı artı ve t ≥ 2, **ya da** (b) en büyük düşüş en az 3 puan az, getiri kaybı en çok 0,5 puan; ve seçilen koşul iki dönemde de aynı yönde. Ayrıca Tema ve Agresif'te bugünkü paya göre yön ters olmamalı.
- **Sınırda:** S&P gruplarından yalnız birinde. **Geçmedi:** kalan.
- 9 yöntem denendiği için t ≥ 2 tek başına zayıf kanıt; raporda yazılır.

## Ek: üç doğrulama şartı (25 Aralık, sonuçlar görülmeden eklendi; erdem onayı aynı gün)
1. **İki kat maliyet:** işlem gören tutarın %0,2'siyle de yıllık getiri artıda ve taban paydan geri düşmemiş (getiriyle geçen yöntem için), düşüşle geçen yöntem için kayıp yine en çok 0,5 puan.
2. **45 işlem günlük dönemler:** her günden başlayan pencerelerin en az %70'i artıda (sepetlerin ortancası). Kıyas için eşit pay ve SPY de yazılır.
3. **Listelerin benzerliği:** pay dağıtımı yeni hisse listesi üretmez, bu yüzden geçti/kaldı verilmez. Bilgi olarak Tema ile Agresif'in günlük getiri bağıntısı yazılır.
