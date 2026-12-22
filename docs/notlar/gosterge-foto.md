# Üç grafik + video göstergeleri (22 Ara 2026) — yalnız araştırma, hiçbir şey bağlanmadı
Dal: claude/project-thread-guozx9. Ön kayıt, kod ve sonuçlar: engine/gosterge_foto/ (PLAN.md, genislik.py, kurulum.py, sonuc_*.json).

## Yapılan
1. **Genişlik (S&P 500'de 50 g ortalama üstü hisse payı, 489 bugünkü üye, 1990-2026).** 60 seans sonraki endeks getirisi, bütün günlerin ortalamasına (2,3) göre puan farkı:
   - b<35: 76 olay +1,21 (p 0,07) · b<25: 50 olay +1,91 (p 0,04; 1990-2007 +2,09, 2008-26 +1,72) · b<15 (kendi adayım): 27 olay +2,88 (p 0,04; iki dönem +3,86 / +2,30)
   - 25 altından 35 üstüne dönüş (18 Ara'daki durum): 52 olay +0,81 (p 0,36; 2008-26 −0,29) · 25'ten 15 seansta 50 üstü: +0,61
   - b>84: 51 olay +0,88, artı oranı %78 · b>90: +1,74. Tepe uyarısı değil: 60 g içinde tepe %15,7, rastgele günde %18,1.
   - %10 ZigZag dibine ±10 seans: b<25 %18, b<15 %41, rastgele gün %6,4. RSI14<30: 43 olay +1,50, dibe yakın %18,6 (aynı güçte).
   - Fiyat (RSI, 20 g getiri, zirve ve SMA200 uzaklığı) kontrol edilince 60 g NW t −1,60 (2008-26 −0,18); 20 g t −2,31. Ön kayıtlı ölçütü hiçbiri geçmedi.
   - 11 olay türü × 4 ufuk denendi; p≈0,04 çoklu deneme düzeltmesinden sonra anlamlı değil.
2. **Canlı kurala etkisi** (yıllık % / en büyük düşüş; bu koşunun tabanı 2h 14,5/−26,8, 2a 26,5/−41,7):
   - P1 AL kapalıyken genişlik dönüşünde yarı riskle AL: 2h 15,5/−30,7 (rastgele açma 14,5-15,6), 2a 23,3/−39,6 (rastgele 25,6-27,8) → işaretin katkısı yok
   - P2 b>84 iken AL yok: 14,5/−23,5 ve 24,0/−40,3
3. **Düşen trend kırılımı + rekor hacim (252 g), 200 g üstü:** 518 olay, 60 g göreli −3,34 (NW t −0,23); ek 14,4 / 25,4. Canlı AL'larda rekor hacmi öne almak 11,0 / 22,9 (kötü; 2h t −2,65).
4. **Yükselişin başladığı seviyeyi geri alma, 200 g altı:** 4.323 olay, 60 g göreli +0,26 (t 0,56); ek 2h 9,9/−51,1, 2a 27,7/−41,8 (1993-2009 22,9 < taban 24,9; 2010-26 32,4 > taban 27,9, plasebo en çok 27,3). Rekor hacimle 60 g −4,25 (t −1,97).
## Sınırlar
Bugünkü hisse listeleri (batan yok); genişlik üyelik tarihine göre düzeltilmedi, resmî seriyle tek denetim 18 Ara (41,5 / 41,7). Trend kırılım olayları Sınama 30 dosyasından. Fiyatlar yeniden indirildi: taban eski raporlardan 1-3 puan oynar. İçeriden alım: tarihli geçmiş veri yok.
## Video başlığındaki işaret: Nasdaq'ta düşen trend çizgisi kırılımı (nasdaq_trend.py, ön kayıtsız)
Videonun içeriği değil, yalnız başlıktan okunan işaret. Çizgi bizim çizimimizle aynı (en az 3 temas). Bizim çizim Nasdaq-100'de 17 Ara 2026 kırılımını gösteriyor. 1986-2026, normale göre fark (puan):
- Nasdaq-100, 45 olay: 20 g +1,07 (p 0,26), 60 g −3,45 (p 0,06; 1986-2007 −4,88, 2008-26 −1,33), 120 g −3,14
- Nasdaq Bileşik, 45 olay: 20 g +2,36 (p 0,02), 60 g +1,08 (p 0,53) · S&P 500, 39 olay: 20 g −0,70, 60 g −1,27
Endeksler birbirini tutmuyor; 20 günden sonrası için destek yok.

## Bekleyen
Video izlenemedi: www.youtube.com izinli, ama video sayfası bu ortama robot doğrulaması gösteriyor (aşılmadı). Yalnız başlık alındı. Döküm metni ya da ekran görüntüsü gerekiyor. Diğer kollara not: kural değişikliği isteği yok.
## Yeniden çalıştırma
genislik.py <hisse kapanışları.pkl> <endeks.pkl>; kurulum.py <kol/motor-abd engine/sinama_abd klasörü>, gunluk_1989.pkl gerekir.
