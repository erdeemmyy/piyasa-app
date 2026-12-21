# Ön kayıt: üç grafikten çıkan göstergeler (22 Ara 2026, sonuçlar görülmeden)
Yalnız araştırma. Canlı kurala, ekrana hiçbir şey bağlanmaz.

## A. Genişlik: S&P 500'de 50 günlük ortalamasının üstündeki hisse yüzdesi (b)
- Veri: bugünkü S&P 500 listesinden 489 hisse (Yahoo), 1990-2026. Resmî seri erişilemiyor. Görülen tek denetim: grafikte 18 Ara 41,74, bizde 41,49.
- Bölgeler grafikten okundu: alt bölge 25-35 ("risk on"), üst bölge 84-90 ("risk off").
- Olaylar (aynı olay 20 seans sessizlikten sonra yeniden sayılır): S1 b<35; S2 b<25; S3 son 20 seansta b<25 iken b yeniden 35 üstü (bugünkü durum);
  U1 b>84; U2 b>90; U3 b 84 üstünden altına iner.
- Kendi adaylarım: K1 b<25'ten 15 seans içinde b>50; K2 endeks 60 g kapanış dibi yaparken b, önceki 60 g (son 10 g hariç) dibinden ≥5 puan yüksek; K3 b<15.
- Fiyat kontrolü: F1 endeks RSI14<30; F2 endeks 20 g −%5.
- Ölçü: ^GSPC 5/20/60/120 seans sonraki getiri − bütün günlerin ortalaması; artı oranı; sonraki 60 seansta en kötü düşüş; 1990-2007 ve 2008-2026 ayrı.
  Güven: olay tarihlerinin dairesel kaydırması (2000 tekrar, iki yönlü p). Dip isabeti: %10 ZigZag dibi olaydan ±10 seansta.
- Fiyatın ötesinde bilgi: günlük 20/60 g ileri getiri ~ b + RSI14 + 20 g getiri + 52h zirveden uzaklık + SMA200 uzaklığı, Newey-West t.
- "İşe yarar" ölçütü: 60 g fark iki dönemde de doğru yönde, p<0,05 ve fiyat kontrollü t doğru yönde |t|>2.
- Canlı kuralda: P1 SPY<200 ve <50 (AL kapalı) iken S3 olduysa 20 seans AL yarı riskle açılır; P2 b>84 iken yeni AL yok. Plasebo P1: kapalı günlerden rastgele aynı sayıda 20 seanslık pencere (3 tekrar).

## B. Düşen trend çizgisi kırılımı + rekor hacim günü
- Düşen trend çizgisi kırılımı tek başına Sınama 30'da sınandı (katkısız). Yeni parça: rekor hacim = hacim önceki 252 günün en yükseği.
- TW1 kırılım + son 20 günde rekor hacim; TW2 TW1 + kapanış > SMA200; kendi adayım TW3 TW2 + rekor hacim günü yukarı kapanış.
- L1: canlı AL adaylarında son 20 günde rekor hacim olan öne alınır.
## C. Yükselişin başladığı seviyeye tam geri dönüş ("round trip")
- Tepe p = son 504 günün en yüksek kapanışı (≥40 gün önce). s = tepeden önce kapanışın tepe/2,5 altında olduğu son gün. Seviye B = s'den önceki 60 günün en yüksek kapanışı.
- RT1: kapanış SMA200 altında, son 40 günde B altına inmiş, bugün B üstüne ilk kez kapanmış. RT2 RT1 + hacim > 1,3 × 20 g; kendi adayım RT3 RT1 + son 20 günde rekor hacim.
- İçeriden alım ve haber: tarih tarih geçmiş verisi yok, SINANAMAZ.
## B ve C ölçüsü
- 20/60 seans getiri − aynı gün aynı evrendeki hisselerin ortalaması (evren ATR% ≥ 2 ve (beta ≥ 1 ya da ATR% ≥ 3,5)); aylık ortalamalarda NW t; 1993-2009 / 2010-2026.
- Portföy: Motor ABD Sınama 40 ile aynı düzen (portfoy_mtm; ertesi açılış, bono, %0,2; canlı kurallara EK). Plasebo 3 tekrar, aynı ay ve sayıda: B'de rekor hacimsiz kırılımlar, C'de evrenden SMA200 altı satırlar.
- "Açıkça iyi": ek biçimi iki dönemde de tabandan iyi, 2010-2026'da üç plasebonun en iyisinden iyi, düşüş ≤ taban + 5 puan.
Yanlılık: bugünkü hisse listesi (batanlar yok) dip göstergelerini ve C'yi olduğundan iyi gösterir.
