# Piyasa – İzleme & Tarama

Telefon uygulaması (PWA): makro panosu, puanlı kategoriler (swing long/short, alım bölgesi, teknik olumlu, izle, zayıf),
canlı fiyat (Finnhub), anlık aksiyon ("AL / BEKLE / SAT"), TradingView grafikleri (formasyon, trend çizgisi, çapalı VWAP, POC, kademeler).

- `engine/` – Python analiz motoru (Murphy kuralları + çoklu zaman dilimi, VWAP, hacim profili, mum formasyonu; temel veri SEC EDGAR)
- `docs/` – uygulama (GitHub Pages ile yayınlanır); `docs/data/` her çalışmada yeniden üretilir
- `.github/workflows/piyasa.yml` – her sabah 07:41 ve gün sonu 00:35 (TR) otomatik çalışır, elle de başlatılabilir

Yatırım tavsiyesi değildir.
