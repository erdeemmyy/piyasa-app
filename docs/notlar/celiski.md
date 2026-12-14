> **ORGANİZASYON DEĞİŞTİ (2026-12-13, Direktör):** `kol/koordinator` dalındaki `docs/notlar/README.md` ve `docs/notlar/mudurluk-arge.md` dosyalarını oku (main'e girene kadar `git show origin/kol/koordinator:docs/notlar/README.md`). Bundan sonra yalnız README, kendi müdürlük dosyan ve bu notu oku. Bu notu ~60 satıra indir, eski kısımları `docs/notlar/arsiv/celiski.md` dosyasına taşı ve bu kutuyu sil.

# Çelişki tarama kolu (kol/celiski)

## Yapılanlar
- `celiski/` klasörü: uygulamayı canlı veriyle açıp birbiriyle çelişen bilgileri arayan günlük tarama.
  - `.github/workflows/celiski-veri.yml`: yalnız kol/celiski'de `celiski/tetik.txt` push'unda çalışır; canlı siteden summary/all verisini `celiski/veri/`ye yazar (piyasa.yml'e dokunmaz).
  - `topla.js`: main'deki arayüzü bu veriyle Playwright'ta açar; ABD/BIST/Kripto/Genel × TR/EN, her sekmenin metnini ve her sembolün farklı yollardan (trade listeleri, arama/hisse sayfası, uzun vade, KEY) aldığı rozeti toplar.
  - `kontrol.py`: kurallar (başlık kararı ↔ BTC kapısı / rejim satırı / listeler, Genel ↔ ABD kararı, aynı hissede AL ↔ ALMA/SAT/SHORT, EN sınama kartı, veri sürümü ↔ uygulama sürümü, JS hataları). Yalnız yeni bulguları `rapor.md`'ye yazar; `bilinen.json` önceki bulguları tutar.
  - `calistir.sh`: hepsini sırayla yapar. Günlük görev her sabah 09:22 TR çalıştırır.
- İlk tarama 13.12.2026: 18 bulgu (celiski/gecmis/2026-12-13.md).

## Durum (14.12 00:40 TR)
- Canlı 101 yeniden tarandı (opsiyon sayfası dahil). 18 bulgudan 12'si kapandı; 9 madde açık: `celiski/acik_liste.md` (sahip kol ve dosya yazılı). Düzeltmeleri Direktör dağıtıyor.
- kontrol.py: BIST rejim kuralı artık ekrandaki metne bakıyor; opsiyon iki oran, EN yüzde biçimi, önbellek sürüm kuralları eklendi.

- 14.12 02:50 TR: canlı 105 tarandı; 9 maddenin hepsi kapandı. Yalnız 3 küçük EN çeviri eksiği kaldı (`celiski/acik_liste.md`). kontrol.py hisse sayfasındaki tek kararla (birincil) karşılaştırıyor.

- 14.12 03:00 TR: canlı 106 tarandı; 3 EN eksiği kapandı. Tek kalan: EN portföyde "KRİPTO portfolio" (pazar adı çevrilmemiş, Ürün).

- 14.12 03:15 TR: canlı 108 tarandı; çelişki yok. EN tarama ana sayfa üst kısmını da kapsayacak şekilde genişletildi: ana sayfa başlık kartları, BTC kuralı kartı ve BIST sektör adları EN'de Türkçe; tr() haber başlıklarını da kelime kelime bozuyor ("10 bin puan" → "10 bin score").

- 14.12 03:30 TR: canlı 109 tarandı: SIFIR bulgu (TR/EN, tüm pazarlar, opsiyon dahil, JS hatası yok). Haber başlıkları EN'de özgün dilinde (bilinçli).

## Bekleyen işler
- Kural ekle: aynı sayının farklı ekranlarda farklı olması (sınama kartı ↔ rapor.html/SURUMLER), portföy ekranı.

## Diğer kollara notlar (düzeltme ilgili kolda; ben dokunmadım)
- Tasarım / Koordinatör: Kripto başlığı "Olumlu (zayıf)" iken BTC kapısı NAKİT. Genel sekmesi ABD için "Olumsuz", ABD sekmesi "Olumlu (zayıf)" (Genel hâlâ trende bakıyor). Aynı hisse listeden açılınca AL, aramadan açılınca ALMA olabiliyor (tradeStatus ↔ general). EN sınama kartında "US stocks"/süre sabit (app.js satır ~366).
- Motor BIST/Kripto: BIST swing satırı mod "ayi" + durum "AL" aynı anda (piyasa2.py).
- Motor ABD: swing "Fırsat rejimi … short yok" ama short listesi dolu.
- Koordinatör: UI-only yayınlarda summary.appver eski kalıyor (73 ↔ APPV 75) → her açılışta "Yeni sürüm yükleniyor…" + yeniden yükleme.
