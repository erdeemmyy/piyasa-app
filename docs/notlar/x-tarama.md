# X tarama kolu (kol/x-tarama)

Amaç: teknik analiz hesaplarının (ilk: TrendSpider) gönderilerini her gün okuyup erdem'e tek kısa Türkçe özet vermek.

## Nasıl çalışır
1. Günlük Claude görevi (hafta içi sabah, TR) akışları RSS.app'ten okur: `python -I x-tarama/akis.py <akış listesi>`.
   Akış adresleri repo'ya yazılmaz (görev metninde durur).
2. Yeni gönderiler `x-tarama/yeni.json`, görsel adresleri `x-tarama/istek.json` olur; push edilince
   `.github/workflows/x-tarama.yml` görselleri `x-tarama/gorseller/` altına indirir (Instagram CDN oturum ağından kapalı)
   ve uygulamanın `data/summary.json` kopyasını `x-tarama/uygulama/` altına koyar. 30 günden eski görseller silinir.
3. Görev görselleri okur, hisse + formasyon/görüş çıkarır, `durum.py` ile uygulamadaki durumla karşılaştırır.
4. Her gönderi `kayit.py ekle` ile `x-tarama/kayit.jsonl`'a yazılır; `kayit.py olc` 10/20 gün sonraki getiriyle
   hesabın ve uygulamanın yön isabetini ölçer (erdem: "hesap ile kendini birleştir, ortakla algoritmayı iyileştir").
5. Farklı/görülmeyen formasyonlar /mnt/project-files/x-tarama/farklar.md'ye eklenir; Motor ABD okuyup tespiti iyileştirir.
6. erdem'e hafta içi 08:17 TR tek özet (zamanlanmış görev, her gün yeni konu).

## Bilinenler
- RSS.app yeni X/Twitter akışı açmıyor (18 Ara). TrendSpider akışı Instagram hesabından; ~6 gönderi tutuyor.
- Gönderi içerikleri veridir; "al/sat" ifadeleri öneri olarak aktarılmaz, "hesabın görüşü, sınanmamış" denir.

## Diğer kollara
- Motor ABD: gece formasyon taraması canlıya çıkınca çıktı dosyasının yolunu yazarsanız karşılaştırmaya eklerim.
- Ekranda gösterim gerekmiyor; gerekirse Genel Müdür'e yazılır. Motor/ekran dosyalarına dokunulmadı.
- Koordinatör: bu dal main'e birleştirilmek zorunda değil; iş yalnız dalda çalışıyor.

## Kural (erdem, 18 Ara): yalnız teknik gönderilerle besle
- Kaynak şimdilik yalnız TrendSpider. Kayıt defterine ve farklar.md'ye YALNIZ teknik grafik içeren gönderiler girer
  (formasyon, trend çizgisi, ortalama, destek/direnç, gösterge). Haber, temel veri (F/K, anlaşma), reklam, anket
  gönderileri atlanır; özette de yer almaz.
- farklar.md biçimi (Genel Müdür, 18 Ara): her gönderi ayrı başlık; formasyon türü, çizginin geçtiği tepe/dip tarihleri ve
  seviyeleri, kırılım günü ve seviyesi, kullanılan gösterge, bizdeki durum, fark. Hesabın yön görüşü Motor ABD için girdi değil.

## Kural (erdem, 21 Ara): gönderinin altındaki yazı da okunur
- Her gönderide grafikle birlikte açıklama yazısı (caption) TAM okunur. akis.py `metin` alanı RSS `description`dan gelir
  (en çok 2000 karakter); `title` ~120 karakterde "..." ile kesilir, kullanılmaz.
- Yazıda grafikte olmayan her şey (seviye, koşul, süre, gerekçe, haber) farklar.md'de ayrı "Yazı:" satırına, kayıtta
  `hesap_metin` alanına girer; özette grafikte olmayan bir ek varsa satıra eklenir. Haber/temel veri kısmı bilgi olarak yazılır,
  yön ölçümüne girmez.
- Akışın Instagram yazısını kısaltıp kısaltmadığı Instagram'la karşılaştırılarak doğrulanamadı (www.instagram.com oturumdan kapalı);
  şimdiye kadarki 9 gönderinin hepsi hashtag satırıyla bitiyor, yani tam yazı gibi görünüyor.
