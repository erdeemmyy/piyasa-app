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
- Kısa vade (15 Ara, kullanıcı kararı; tf_sinama): `gunluk` penceresi artık GÜNLÜK MUM (aylıkla aynı kurulumlar), 10 gün, kapanışta AL, rejim şartı yok (27 yıl: SPY<200 kötü). Haftalık 4s penceresi boş; saatlik.py/saatlik.yml silindi (run_all'daki saatlik satırı zararsız, kaldırılabilir). Hedefte devam (`takip._devam`): H2'de kapanış EMA20 üstündeyse stop H1'e + izleyen stop (kapanış−2ATR), bir süre daha; `durum='devam'`, `guncellendi`, `summary.takip.guncellenen`. 1990-2026: 10g +0,044→+0,050R, 40g +0,147→+0,162R.
- Puan (15 Ara, kullanıcı kararı): liste puanı sıralamıyor (haftalık/aylık yüksek puan iki dönemde en kötü) → `summary.puan_gizli`, her kurulumda `risk_seviye/risk_sev/risk_neden/stop_yuzde` (abd_liste.risk_etiketi). Yeni puan (puan_sinama, yürüyen ileri, 14 fiyat özelliği): örneklem dışında tutarlı sıralama YOK (yüksek>düşük üçte bir: haftalık 2/4, aylık 3/6 yarıyıl; % getiride 1/4, 1/6). Puan gizli kalır; ileride bilanço/analist verisiyle yeniden denenebilir.
- Kaldıraçlı ETF (etf_sinama, 14 Ara): ters ETF aylık listeden çıktı (aylık ETF +0,15 → +0,24R, iki dönemde); ETF kurulumlarına erime notu (`abd_liste.ETF_NOT`). Dayanak trend/kurulum şartı ek fayda vermedi.
- Uygulanmayanlar (sınamada iyi çıkmadı): bilanço filtresi, ayıda liste daraltma, formasyon.py kırılımlarını listeye eklemek.

## Bekleyen işler
- 15 Ara: liste sırası artık hacim (kırılım günü hacmi / 20g ort., `hacim_kat`, abd_liste.sira). topn_sinama 1990-2026: her gün en iyi 3 hacimli, 10g'de günün ortalamasından +0,06/+0,08/+0,01/+0,01R (1990/2000/2010/2020'ler), 40g'de +0,12/+0,09/+0,03/+0,02R; eski puan her on yılda eksi. Yürüyen ileri (10g) her on yılda hacmi seçti, en iyi 3 hepsini geçti. Aylıkta yürüyen ileri tutmadı; ATR% (yüksek) sabit olarak 4/4 artı, eklenmedi (tek ölçü sade). Bilanço/analist geçmişi yok.
- 15 Ara stop_sinama (1990-2026, 27.501 kurulum): hedefe gelmeden stopu yukarı çekmek (1. hedefte/+1R'de başa baş, kademe, ATR 2/3, EMA20, 10 gün dibi) hiçbir seçenekte yayındaki kuraldan iyi değil. 40g: yayındaki +0,153R; h1bb +0,141, kademe +0,143, atr3r1 +0,117, ema20r1 +0,096 (kazanma oranı artıyor, kazanç düşüyor), atr2 +0,015. Bağlanmadı. Yayındaki: H2'de ivme varsa stop H1'e + 2 ATR izleyen; süre sonunda kârdaysa stop girişe.
- Gece sınaması: yeni kuralların güncel veriyle izlenmesi.

## Diğer kollara notlar
- **Ürün/Tasarım:** günlük: `summary.gunluk_al` false ise günlük liste İZLEME (kurulumda `izleme: true`), true ise AL; günlük tutma 10 gün (app.js SURE_IG, testHTML sure); gün içi AL'lar raw `saatlik/saatlik.json` (`al` listesi, `durum`). 
- **Ürün/Tasarım:** kurulumda `hacim_kat`; listeler artık bu sırayla geliyor. app.js'de score'a göre yeniden dizme (satır ~39 birleşme, ~348 özet `b.s.score-a.s.score`) `hacim_kat` sırasına çevrilmeli; sıra 1-3 "en hacimli" gösterilebilir.
- **Ürün/Tasarım:** `fs2` alanı; takip kaydında `uzatildi`, `bitis2`, `basabas`; `summary.sure_sonu.metin` (bağlandı, APPV 85).
- **Ürün/Tasarım:** takip kaydında `tavsiye` (BEKLE/AL/TUT/KAPANDI), `yeni_tetik`; günlük pencerede de `takip.gunluk` var (app.js `tkOK=w!=='gunluk'` kaldırılmalı); bozuldu artık ABD'de oluşmaz, metindeki "teknik olarak bozulan" ifadesi çıkmalı.
- **Portföy:** `summary.sure_sonu` hazır. Gün içi kırılım bildirimi: `saatlik/saatlik.json` `yeni` (son turda AL olan hisseler). Kırılım bildirimi için `summary.takip.tetiklenen` (w, t, side, giris, stop, t1, t2, tarih) — gün sonu analizinde dolar.
- **BIST/Kripto:** `longterm.update(..., kademe_sart=)` parametresi; takip/swing_kural süreleri 3/10/40 işlem günü (ortak dosyalar). `takip.py` BIST/kripto defterinde eski kuralla çalışır (yalnız haftalık/aylık, bozulma çıkışı); kendi sınamanızdan sonra piyasa2.py'de `TAKIP_KURAL=tek` ile tek kurala geçebilirsiniz.
- **Direktör:** run_all.sh'ye app_build'den önce: `git fetch -q origin saatlik && git show origin/saatlik:saatlik.json > saatlik.json || true` (gece takibe saatlik AL'ları ekler). Yeni iş akışı saatlik.yml (main'de çalışır). `app_build.py`'ye dokunuşlar: hacim_kat + L.sort(key=sira) (15 Ara), gunluk_isaretle + summary.gunluk_al, abd_liste importu, ETF satırı (etf_elendi + ETF_NOT, 14 Ara), temel2, kademe_sart, short_acik, sure_sonu satırları.
