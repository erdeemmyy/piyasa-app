# Açık çelişkiler – canlı 101 taraması (14.12.2026 00:40 TR)

Sabahki 18 bulgudan 12'si kapanmış. Hâlâ açık: 6 eski + 4 yeni = 10 madde.

| # | Önem | Bulgu | Sahibi | Dosya / ekran | Öneri |
|---|---|---|---|---|---|
| 1 | Orta | Aynı hisse listeden açılınca "AL", aramadan açılınca "ALMA/SHORT AÇ". Şu an: BIST ARTMS (Genel ve BIST ana sayfasında 1. kurulum), LEU (KEY "KADEMELİ AL" ↔ ALMA), DASH (uzun vade "AL (A1)" ↔ ALMA), BIST INFO (Riskli AL ↔ SHORT AÇ), KTLEV, kripto NOM. | Ürün (Tasarım) | docs/app.js `head()` (detail.kind'a göre tradeStatus/ltStatus/keyAct/general), docs/status.js `general()` | Hisse sayfası tek karar göstersin: hisse bir listedeyse o listenin kararı + "Genel teknik görünüm: ALMA" ikinci satır olarak; ya da arama da aynı öncelik sırasıyla kararı seçsin. |
| 2 | Orta | ARTMS: BIST/Genel ana sayfasında en üst kurulum; üç zaman diliminde düşüş (↓↓↓), "Kural 1/5" ve genel karar ALMA iken "AL" rozeti alıyor. | Motor BIST/Kripto | engine/piyasa2.py (BIST trade puanı / sıralama) | Kural uyumu düşük ve ZD ↓↓↓ olanlar "En iyi kurulumlar"ın tepesine çıkmasın ya da Riskli'ye insin. |
| 3 | Orta | Opsiyon kartında aynı anda "Kâr olasılığı %32" ve "Geçmişte bu tipte: kârda %50". Hangisinin neyi ölçtüğü yazmıyor. | Motor (Opsiyon) | docs/opsiyon.js, opsiyon önerisi verisi (data/opsiyon.json) | Etiketleri ayır: "Vadede kâr olasılığı %32 (model)" ve "Takip kuralıyla geçmişte kârda kapanan %50". |
| 4 | Küçük | Veri sürümü 98, uygulama 101: açılışta önbellekteki analiz hemen gösterilmiyor (yanlış bilgi yok, yalnız yavaş açılış). UI-only yayınlarda summary.appver eski kalıyor. | Direktör | docs/app.js `load()` (`S.appver===APPV` şartı) | Önbellek şartını `+S.appver<=+APPV` yap (yeniden yükleme kuralı zaten "yalnız veri daha yeniyse"). |
| 5 | Küçük | İngilizce: "%23," gibi yüzdeler "23,%" oluyor (kripto kuralı kartı, opsiyon "kârda 50,%"). | Ürün | docs/i18n.js satır 173: `%(\d[\d.,]*)` sondaki virgülü de alıyor | `%(\d+(?:[.,]\d+)?)` kullan. |
| 6 | Küçük | İngilizce modda opsiyon sayfası neredeyse tamamen Türkçe (47 satır; sekme adı "Opsiyon", uyarılar, kart metinleri). | Motor (Opsiyon) + Ürün | docs/opsiyon.js (metinler `L()`/`tr()` kullanmıyor) | Metinleri `L('tr','en')` ile yaz. |
| 7 | Küçük | İngilizce modda Türkçe kalanlar: swing rejimi satırı, "Yüksek risk: …" nedenleri (BIST/Kripto Riskli), uzun vade çıkarma kayıtları ("makul fiyatlı büyüme 40 altına"), portföy sayfası ("Fiyat alarmları", "Yedeği indir/yükle"), sınama kartı ay adları ("Şub", "Ara", "Eki"), sektör adları. | Ürün (+ Motor: rk/log metinleri motordan geliyor) | docs/app.js swingNot/pf, docs/i18n.js; engine (rk, longterm log) | i18n sözlüğüne ekle; motor metinleri için kısa kod + arayüzde çeviri. |
| 8 | Küçük | Türkçe ek hatası: "prim hissenin %6’i" (doğrusu %6'sı). | Motor (Opsiyon) | docs/opsiyon.js | Ek yerine "prim = hisse fiyatının %6" yaz. |
| 9 | Küçük | ABD günlük sınama kartı "Ortalama sonuç −0,00R" (eksi sıfır). | Ürün | docs/app.js sınama kartı `r()` | Yuvarlanınca 0 ise işaretsiz "0,00R". |

Kapanan (12): kripto başlığı ↔ BTC kapısı, BIST başlık ↔ ayı rejimi, BIST rejim satırı içi çelişki, Genel ↔ ABD kararı, "short yok" ↔ short listesi, her açılışta yeniden yükleme, EN sınama kartı "US stocks" (BIST, kripto), ABD açıklama göstergeleri, kripto DYM/DOT/LQTY rozetleri.
