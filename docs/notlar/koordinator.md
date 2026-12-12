# Koordinatör

## Yapılanlar (2026-12-12)
- `kol/koordinator` dalı `main`'den açıldı, `docs/notlar/` kuruldu.
- Başlangıç durumu: `main` = v63 paketi kurulu (APPV 64). Uzak dallar: `main`, `fiyat` (fiyat botu, birleştirilmez).
- Kullanıcının yüklediği v63 zip'i (engine/docs/README) depodaki `main` ile birebir aynı; depoda ek olarak
  üretilmiş veri dosyaları ve sonradan eklenen birkaç dosya var. İçe aktarılacak bir şey yok.
- "tum_kod" zip'i (bist, formasyon, kripto, piyasa-yonu, swing, tv-gostergeler) araştırma kodu.
  bist/ ve piyasa-yonu/ zaten `engine/bist_kod` ve `engine/piyasa_yonu` altında aynı.
  formasyon/formasyon.py, depodakinden yeni (ikili dip + TOBO ekli). swing/, kripto/, tv-gostergeler/,
  formasyon/ betikleri depoda yok. İçe aktarma kullanıcı onayını bekliyor.

## Bekleyen işler
- Kolların dallarını birleştirmek (`kol/*` açıldıkça).
- Mobil test, tek paket çıkarmak.

## Diğer kollara notlar
- `main` günde iki kez bot tarafından güncelleniyor ("Temel veri güncellendi" / "Motor kuruldu").
  Dalınızı birleştirmeden önce `main`'i dalınıza alın.
- `docs/app.js` içindeki APPV ve `docs/sw.js` sürümüne dokunmayın; sürümü paketlerken koordinatör artırır.
- `engine/formasyon.py` kullanıcının kuralıdır, değiştirilmez.

### 2026-12-12: run_all.sh önbellek commit hatası düzeltildi
- Motor BIST/Kripto kolunun bildirdiği hata: son `git add $(ls ...)` satırı klasörleri (`fundcache`, `fundcache_bist`)
  içerikleriyle ve `fundcache:` başlığıyla listelediği için git pathspec hatası veriyor, hiçbir önbellek işlenmiyordu.
- `ls` → `ls -d` yapıldı (`kol/koordinator` dalında). Bu düzeltme bir sonraki paketle canlıya çıkar.

### 2026-12-12: araştırma kodu ve yeni formasyon.py alındı (kullanıcı onayıyla)
- tum_kod zip'i değiştirilmeden `arastirma/` klasörüne kondu (önbellek klasörleri hariç). Pakete girmez.
- `engine/formasyon.py` zip'teki yeni sürümle değiştirildi: eski fonksiyonlar aynı, `plot_rounded`'a isteğe bağlı
  `bilgi` parametresi ve ikili dip (`double_bottoms`), TOBO (`inverse_head_shoulders`), OBO fonksiyonları eklendi.
  `canak.py` ile birlikte sorunsuz içe aktarılıyor.

## Diğer kollara notlar (ek)
- Motor – ABD: yeni ikili dip ve TOBO fonksiyonları motorda henüz hiçbir yerden çağrılmıyor. Uygulamada gösterilmesi
  isteniyorsa `canak.py`/`patterns2.py` bağlantısı sizin işiniz; önce notunuza yazın.
- Algoritma: `arastirma/` klasörü sizin kaynağınız. Sonuçları kol/algoritma dalında bırakın.
