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
- Uygulanmayanlar (sınamada iyi çıkmadı): bilanço filtresi, ayıda liste daraltma, formasyon.py kırılımlarını listeye eklemek.

## Bekleyen işler
- Kırılım takibi (kullanıcı, 14 Ara): listeye giren kurulum kaybolmasın, bekleyen kırılınca AL + stop/hedef ile takipte kalsın, bildirim. Takip kuralları sınanıyor (`takip_sinama.py`).
- Gece sınaması: yeni kuralların (fs2, kademe/ayı, uzatma) güncel veriyle izlenmesi.

## Diğer kollara notlar
- **Ürün/Tasarım:** `fs2` alanı; takip kaydında `uzatildi`, `bitis2`, `basabas`; `summary.sure_sonu.metin` (bağlandı, APPV 85).
- **Portföy:** `summary.sure_sonu` hazır.
- **BIST/Kripto:** `longterm.update(..., kademe_sart=)` parametresi; takip/swing_kural süreleri 3/10/40 işlem günü (ortak dosyalar).
- **Direktör:** `app_build.py`'ye dokunuşlar: abd_liste importu, temel2, kademe_sart, short_acik, sure_sonu satırları.
