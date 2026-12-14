# Motor – ABD kolu notları

Dal: `kol/motor-abd` · Motor Müdürlüğü lideri · Kapsam: ABD teknik + temel analiz, günlük/haftalık/aylık trade listeleri, uzun vade listesi.
Eski ayrıntılar ve sınama tabloları: `arsiv/motor-abd.md`; sınama kodu ve sonuçları `engine/sinama_abd/` (`sonuc_*.json`).
Sınamalar Actions "Sinama ABD" iş akışında çalışır (yalnız `kol/motor-abd`, `sinama_abd/calistir.txt`'teki betikler).

## Durum (2026-12-14)
- Liste kuralları `engine/abd_liste.py`'de (`elendi`, `short_acik`, `TRADE_TEST`); `app_build.py` yalnız içe aktarır.
- Yayında: orta/zayıf bant ve 1s/4s "tetik bekliyor" elemesi; fırsat rejiminde short yok; kart: günlük −0,002R, haftalık +0,074R, aylık +0,204R.
- Temel skor v2 (`temel2.py`, fs2 = ucuzluk EV/Satış + büyüme): uzun vade listesi ve puan bunu kullanır; eski fscore getiriyi sıralamadı.
- Uzun vade (`longterm.py`): fs2 ≥ 70 ekle, < 40 çıkar, rotasyon (haftada ≤ 3); alım kademesi şartı yalnız SPY 200 günlük altındayken.
- Tutma süresi tek tanım `tutma.py` (3/10/40 işlem günü); takip süre sonunda kârdaysa stop girişe, bir süre daha (`takip.UZAT`).
- Takip tek kural (14 Ara, `takip.py`): günlük/haftalık/aylık her kurulum 3/10/40 iş günü takipte kalır, listeden düşse de; tavsiye BEKLE → AL (giriş bugün) → TUT → KAPANDI, BEKLE'ye dönmez. Teknik bozulma çıkışı kaldırıldı (sınama C: günlük −0,004R, haftalık +0,099R, aylık +0,255R; bozulmalı aylık +0,199R). Çıkış yalnız stop/H2/süre (+uzatma). Bugün tetiklenenler `summary.takip.tetiklenen`. AL anı (takip2_sinama): aylıkta sinyal kapanışında hemen AL (+0,227 → +0,251R); günlük/haftalıkta hemen AL kötü (haftalık +0,065 → +0,021R), AL fiyat girişe dönünce. Gece gap çıkışı kötüleştirdi (aylık 0,25 → 0,17R), eklenmedi. Stop boşlukla geçilirse çıkış açılıştan. Gerçekçi muhasebeyle günlük pencere iki dönemde eksi (−0,07/−0,03R).
- Kaldıraçlı ETF (etf_sinama, 14 Ara): ters ETF aylık listeden çıktı (aylık ETF +0,15 → +0,24R, iki dönemde); ETF kurulumlarına erime notu (`abd_liste.ETF_NOT`). Dayanak trend/kurulum şartı ek fayda vermedi.
- Uygulanmayanlar (sınamada iyi çıkmadı): bilanço filtresi, ayıda liste daraltma, formasyon.py kırılımlarını listeye eklemek.

## Bekleyen işler
- Günlük pencere (gunluk_sinama, 14 Ara): SPY>200'de 18 seçeneğin hepsi eksi; SPY<200'de hepsi artı (hemen AL + 10 gün +0,29R). Kullanıcı kararı bekleniyor (kart). Sonra saatlik seans içi tarama (kullanıcı istedi).
- Gece sınaması: yeni kuralların (fs2, kademe/ayı, uzatma) güncel veriyle izlenmesi.

## Diğer kollara notlar
- **Ürün/Tasarım:** `fs2` alanı; takip kaydında `uzatildi`, `bitis2`, `basabas`; `summary.sure_sonu.metin` (bağlandı, APPV 85).
- **Ürün/Tasarım:** takip kaydında `tavsiye` (BEKLE/AL/TUT/KAPANDI), `yeni_tetik`; günlük pencerede de `takip.gunluk` var (app.js `tkOK=w!=='gunluk'` kaldırılmalı); bozuldu artık ABD'de oluşmaz, metindeki "teknik olarak bozulan" ifadesi çıkmalı.
- **Portföy:** `summary.sure_sonu` hazır. Kırılım bildirimi için `summary.takip.tetiklenen` (w, t, side, giris, stop, t1, t2, tarih) — gün sonu analizinde dolar.
- **BIST/Kripto:** `longterm.update(..., kademe_sart=)` parametresi; takip/swing_kural süreleri 3/10/40 işlem günü (ortak dosyalar). `takip.py` BIST/kripto defterinde eski kuralla çalışır (yalnız haftalık/aylık, bozulma çıkışı); kendi sınamanızdan sonra piyasa2.py'de `TAKIP_KURAL=tek` ile tek kurala geçebilirsiniz.
- **Direktör:** `app_build.py`'ye dokunuşlar: abd_liste importu, ETF satırı (etf_elendi + ETF_NOT, 14 Ara), temel2, kademe_sart, short_acik, sure_sonu satırları.
