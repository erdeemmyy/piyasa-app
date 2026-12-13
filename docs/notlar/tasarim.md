# Kol: Kullanılabilirlik ve tasarım (kol/tasarim) · Ürün Müdürlüğü lideri

Eski ayrıntılar: `docs/notlar/arsiv/tasarim.md` (sürüm 65–87, ilk inceleme listesi).

## Durum (2026-12-13)
- kol/tasarim main (90 · Kalkan) ile birleşik. Üstüne bekleyen: H1/H2/stop için girişe göre % (trade kartı + Plan,
  "İkisi de gelirse ortalama %"), takip süre uzatma/başa baş ekranı, takip süresi işlem günü. Sürüm numarası Direktör'de.
- Görünüm: TradingView paleti, sistem yazı tipi, 6 sekme (Ayarlar ⚙), 6 rozet (rzK), sade grafik + "Detaylı".
- Sınama yalnız sahte veriyle (yerel Playwright); canlı site ve canlı fiyat adresleri bulut oturumundan kapalı.

- 2026-12-13 "BIST'te ABD hisseleri" (erdem): BIST/kripto'da ABD'ye özel bölümler gizlendi: Uzun vade alt sekmeleri
  (Büyük kırılım yalnız ABD/Genel; KEY portföyü ve Büyük yatırımcılar yalnız verisi varsa, ltVar()), Finnhub genel (ABD)
  haberi BIST'te çekilmiyor (kriptoda crypto kategorisi), Haberler → Portföyüm yalnız seçili piyasanın pozisyonları,
  BIST haber kaynağı yazısı düzeldi.

## Bekleyen işler
- BIST haberlerinde kaynak "KAP / Google Haberler" + KAP rozeti (müdürlük listesi 3).
- (4) Piyasa geçişinde sayfa yeniden yükleniyor (MK sabiti her yerde; büyük iş).
- (13) EN modu sözlükle değiştirme; kalıcı çözüm anahtar tabanlı metin + motordan type_en/why_en.
- Portföy kolunun yeni metinlerinin EN karşılıkları.
- (10) style.css katmanları; düşük öncelikliler (5, 11, 12).
- Gerçek veriyle mobilde kontrol (katlanır kutular, piyasa yönü kartları, canlı fiyat rozeti CSP sonrası).

## Kurallar ve dikkat
- APPV (app.js) ve pf-vNN (sw.js) Direktör'ündür; kol dalında değiştirme, main'den al.
- index.html'deki CSP: satır içi tema betiği değişirse sha256 karması yeniden hesaplanmalı; yeni dış adres → connect-src.
- Linkler safeU() ile yalnız http(s); dış metin esc() ile basılır.
- Yüzde yardımcıları: kp(s,seviye) girişe göre (SHORT ters), kpS() renkli küçük etiket. Süre: SURE_IG (3/10/40 işlem günü),
  takipte S.takip[w].sure öncelikli.

## Diğer kollara notlar
- Portföy: portföy kartında (app.js ~950) kullanıcının kendi alışına göre H1/H2/stop yüzdesi gösterilebilir:
  kp({side,entry:alış},seviye). Kart Portföy kolunun, dokunmadım.
- Motor: EN mod için type_en / why_en alanları.
- Direktör: docs/market.js index.html'de yüklenmiyor (ölü dosya mı?); safeU süzgeci yine de eklendi.
