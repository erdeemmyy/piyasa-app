# Ar-Ge ve Kalite Müdürlüğü

Lider: **Algoritma**. Bu dosyayı lider günceller (kısa tut).

| Kol | Dal | Alanı |
|---|---|---|
| Algoritma | kol/algoritma | `engine/algoritma/` (yalnız araştırma), `buyume_trend.py`, `yon.py` piyasa pozisyon bloğu |
| Kripto-algoritma | kol/kripto-algoritma | `kripto_kural.py`, `arastirma/kripto_algoritma/`, `kripto-izle.yml` |
| Ar-Ge (benzer uygulamalar) | kol/arge | `docs/notlar/arge.md` (rapor) |
| Çelişki (kalite kontrol) | kol/celiski | tarama betikleri ve canlı veri iş akışı; düzeltme yapmaz, ilgili kola yazar |

Müdürlüğün görevi: motorun kurallarını **kanıtlamak** (sınama) ve uygulamadaki **tutarsızlıkları** bulmak.
Kanıtlanmamış kural motora girmez; öneri ilgili Motor koluna müdürlük dosyası üzerinden gider.

## Sürekli araştırma döngüsü
- Her oturumda **tek hipotez**: seç → sına (sağkalım yanlılığı olmadan, örneklem dışı dönemle) → sonuç dosyasına yaz → bu listede güncelle.
- Sıklık: haftada 1–2 (zamanlanmış görev kurulursa da bu sıklıkta).

### Hipotez kuyruğu (sıradaki en üstte)
1. Ani çöküş için seçici kredi tetiği (kredi farkı 20 günde ≥%30 VE fiyat SMA200'ün %5 altı).
2. `tf_an` AL/BEKLE/ALMA eşiklerinin (±15) getiri ayrıştırması.
3. `wl_analyze` sınıflarının (SWING LONG … ZAYIF) sonraki 20/60 gün getirisi.
4. Bilanço dönemine denk gelen aylık kurulumların ortalama R'si (Motor-ABD önerisi).
5. Uzun vade kırılımı + SMA200 / büyüme-trend birleşimi (`uzun_vade.py` `tara()`).
6. Hisse tepe bulgusu (RSI2>70 & SMA200 altı) geniş S&P 500 evreninde.
7. Ar-Ge öneri 1 (canlı sinyal karnesi) ve 5 (içeriden alım sinyali).
8. BIST: `bist_kod` sinyallerinin ileriye dönük kaydı, TL faizli çerçeve, sektör/XU030 testleri.

## Kalite (Çelişki kolu) açık bulguları
- Kripto başlığı "Olumlu (zayıf)" iken BTC kapısı NAKİT → Ürün
- Genel sekmesi ABD "Olumsuz", ABD sekmesi "Olumlu (zayıf)" → Ürün
- Aynı hisse listeden AL, aramadan ALMA (tradeStatus ↔ general) → Ürün
- EN sınama kartında "US stocks"/süre sabit (app.js ~366) → Ürün
- BIST swing "ayi" + "AL" → Motor; "short yok" + dolu short listesi → Motor
- UI-only yayında `summary.appver` eski kalıyor → her açılışta yeniden yükleme → Direktör
- Sıradaki kural: aynı sayının farklı ekranlarda farklı olması (sınama kartı ↔ rapor.html/SURUMLER), portföy ekranı.

## Birleşme bekleyen dallar
- **kol/celiski** – 7 commit (tarama betikleri, canlı veri iş akışı). Pakete girmez; iş akışı yalnız kendi dalında çalışmalı. Dal açık kalır.
- **kol/algoritma** – 1 commit (swing long filtresi sınaması, not). Araştırma; dal açık.
- **kol/kripto-algoritma** – 1 commit (BTC'den ayrışan coin sınaması). Araştırma; dal açık.
- **kol/arge** – 1 commit (rapor). Direktör README tablosuna aldı.

## Bekleyen öneriler (kullanıcı onayı → KARARLAR.md)
- ABD: piyasa dip/tepe uyarısına SMA200 filtresi.
- Kripto: `ktrend` kartı ve `trend50` rozeti (veri hazır, arayüz Ürün'de).

## Müdürlükler arası
- → **Motor:** `dt_poz.py`, `bist_kod/sonuclar/oos_*.csv`, `wl_list.py` biçimi değişirse buraya yazın (sınama bunları okuyor).
- → **Ürün:** yukarıdaki kalite bulgularının dördü sizde.
