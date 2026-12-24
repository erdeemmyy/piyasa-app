# Teknik analiz denetimi kolu (claude/project-thread-bqrvor)

## Fincan/çanak çizimi yeniden (19 Ara, erdem: "İlk 3 ve DPZ kötü", "Dümdüz çanak çiz eğik hala", "Değmesin, trend öyleyse üstüne oturt", "son anda kırılım gibi olmasın")
- `_fincan_yayi`: iki kenarın ortasına göre TEK SİMETRİK parabol (TrendSpider APP/SOFI/MSFT gibi), hiçbir mumu kesmez (genişlik 1-1,3 kat), dibi mumların en çok derinliğin %15'i altında.
  Yay en geç son mumda/kırılım mumunda biter. Elenir: sağ taraf kenara dönmedi, 50 mumdan dar (haftalık 20, aylık 12), dip kenara çok yakın, V (alt üçte birde <%25 mum), çift dip, kulp derinliğin üçte birinden derin.
- Kulp ayrı küçük yay (`_kulp_yayi`). Yeni bulucu `u_fincan` (sol kenar tepe ya da son haftaların direnç kutusu). Fincan yoksa `dip_trendi`: dipten çıkan, mumları kesmeyen yükselen destek çizgisi (CCL); `yukselen_trend` fiyat üstünde sürerken de 'destek' olarak çizilir.
- 717 hissede (yerel veri): fincan 7 (önce 59), çanak 0. TrendSpider'ın gönderdiği APP/SOFI/NVDA/MSFT fincanlarını bizim veride o tarihlerde bulamıyoruz (açık iş).

## KAPSAM LİSTESİ (19 Ara, erdem: "Şunu hepsine uygula artık", "Grafikleri", "Bir daha eksik olmasın")
KURAL: her yeni çizim türü baştan TÜM pazar ve zaman dilimlerine eklenir; Koordinatör görsel kontrolü her yayında bu tabloya göre bakar.
Hepsi sınanmamış bilgi ("sınanmamış · bilgi" etiketi), al-sat kuralı değil. Alan adı = veri dosyası anahtarı.
| Pazar | Günlük (t/<T>.json `ts`) | Haftalık (mtf `ts_w`) | Aylık (mtf `ts_mo`) | 4s / 1s / 15dk (mtf `ts_h4/ts_h1/ts_m15`) |
| ABD ana liste | app_build `uygulama` | mtf.py `uygulama_h` | mtf.py `uygulama_a` | mtf.py `uygulama_i` |
| ABD ETF / makro | app_build (listeye girmez) | mtf.py | mtf.py | mtf.py |
| ABD 2. kademe (tüm hisseler) | all_stocks.bir | all_stocks.bir (2 yıllık günlükten haftalık: <120 hafta → boş) | all_stocks.bir | yok (gün içi verisi indirilmiyor) |
| BIST | all_stocks.bir | all_stocks.bir | all_stocks.bir | piyasa2 `ek()` |
| Kripto | all_stocks.bir | all_stocks.bir | all_stocks.bir | piyasa2 `ek()` |
Türler: günlük `tara` (kama/üçgen, bayrak, fincan, TOBO, boşluk, ortalama, trend, bant, RSI/MACD uyumsuzluğu, aVWAP'lar, BB, sıkışma, 52h zirve, kesişim, yükselen trend);
haftalık `tara_h` (+ uzun ortalama, evreler, yatay kutu); aylık `tara_a`; gün içi `tara_i` (fincan, boşluk, 52h zirve, BB hariç; ortalamalar "50 mumluk üssel / 200 mumluk").
Ekranlar: hisse sayfası ve işlem sayfası grafiği (tsVeri: mum aralığına göre ts/tsW/tsMo/tsI), Grafik ve çizim ekranı ("Algoritma çizimleri" açıkken, tsCiz o={el,cs,T}).
Kapsam dışı: KLineChart "Gelişmiş" grafik (kendi çizim araçları), "Uzun" (uvDraw) aylık log grafik (uzun_vade çanak aralığı zaten mavi), ABD 2. kademe gün içi.
Gri çizgi adı (.malg): draw() her grafikte sol üstte (200 günlük/haftalık/aylık/mumluk ortalama), Grafik ve çizim ekranında da.
Diğer kollara: Motor ABD app_build.py, mtf.py, all_stocks.py; Motor BIST/Kripto piyasa2.py `ek()` (gün içi çizim satırı, try içinde). Hata çizimi atlar, analizi durdurmaz.

## 19 Ara 2026 · 3. tur (erdem: TrendSpider Instagram gönderileri, "Bunların hepsini tara öğren uygula")
20 ekran görüntüsünde 21 grafik tarandı. Bizde olmayan ya da farklı çizilenler YALNIZ ÇİZİM olarak eklendi (sınanmamış bilgi, al-sat aynı, yeni sekme yok):
- Günlük: `macd_uyumsuzluk` (MACD paneli, Detaylı), `bollinger_alt` (yükselen 200g üstünde alt bant teması, MU), `sikisma` (Bollinger Keltner içinde, NBIS),
  `yil_zirvesi` (52 hafta zirvesi kırılımı / tavana dayanma, PLTR/AAPL), `avwap_bosluk` (büyük yukarı boşluk gününden VWAP desteği; bilanço/halka arz VWAP yerine),
  200 g üssel ortalama teması (AVGO). 715 hissede: MACD 73+32, BB 54, sıkışma 19+3, zirve 5+8, boşluk VWAP 6, 200g EMA 39.
- Haftalık: 50 hafta üssel (RKLB) ve 30 hafta ortalama teması, `evre_h` Weinstein evreleri (PLTR, 30 hafta ortalaması evre rengiyle + etiket), MACD uyumsuzluğu,
  `zirve_fincani` (ATH'den fincan). Birden çok ortalama "destek" ise yalnız en çok temaslı olan.
- Aylık (yeni): mtf.py `ts_mo` = `uygulama_a` (aylık fincan canak 'mo' ya da zirve_fincani, kama/üçgen, trend, bant). app.js `tsAylik/tsMo/tsSelMo`. GLD 2024-04 fincan kırılımı bulundu.
- yuvarlak_dip kenarı artık son 5 mum hariç (kırılım mumu kenarı yükseltmesin).
- app.js: kutular `uzat:false` (evre etiketleri uzamaz), halka yarıçapı en çok 26 px, TSAD/tsDur ('sürüyor') yeni adlar.
Almadıklarımız: içeriden alım işaretleri (GME/SOFI/BABA: veri uzun_akis'te; çizim adayı), F/K etiketleri (AMZN), gelir büyümesi (BABA), göreli performans paneli.
- 2. parti (kalan 58 görüntü): `yukselen_trend` (yükselen trend çizgisi desteği, temas / aşağı kırılım; günlük, haftalık, aylık), `avwap_dip`
  (dipten sabitlenmiş VWAP, temas / "GONE" aşağı kırılım; günlük, haftalık), `kesisim` (altın / ölüm kesişimi 50/200, günlük), `yatay_kutu`
  (uzun yatay bant: haftalık ≥52 hafta ve %35 aralık, aylık ≥36 ay ve %50; MSFT 2013 kırılımı bulundu). 715 hissede: trend 39+10, dip VWAP 73+17, kesişim 14+20.
  Zaten vardı: fincanlar (ANT), RSI uyumsuzluğu kamada (GOOG), sıkışma, 200 hafta/100 hafta/200 g EMA, evreler (CAT, TSLA), tepe/IPO/bilanço VWAP, ters OBO (ADBE), yükselen kamalar.
  Almadıklarım: kapitülasyon göstergesi (SPY/NKE), düşüş ölçüm kutuları (BTC −%40, IREN), F/K ve gelir panelleri, opsiyon akışı notları, içeriden alımlar, art arda kırmızı haftalar.
- erdem "Buradaki gri çizgi ne" (CCL H, 5 yıl): gri eğri fincan değil, 200 mumluk ortalama (haftalıkta 200 hafta; 2020 düşüşünden önceki fiyatlardan geldiği için 45'ten başlıyor). Adı yoktu → draw() grafiğin sol üstüne .malg etiketi (200 günlük/haftalık/aylık ortalama; Detaylı'da 20/50 de). Canlı mtf_CCL.json'da ts_w yok (o sürüm henüz canlıda değil).
- Eski turlar (1. ve 2. tur): arsiv/teknik-analiz.md
- 19 Ara fincan 3. tur (erdem "dümdüz çanak, değmesin" + Genel Müdür 4 madde): `_fincan_yayi` artık düz taban + iki eşit elips kol. Taban en düşük mumun
  hemen altında, kolun alt %45'i mum kesmez, kol en az yarı genişliğin %45'i (kutu değil). Süzgeçler: çift dibin yarısı (DPZ), V (alt yarıda ≥%30),
  W, sol kenardan alt yarıya <%8 süre, tek mumda derinliğin >%45'i çöküş (FFIV, FTNT, IRTC). 717 hisse: 13 günlük fincan; haftalık/aylık 0.
  TrendSpider dördü: APP bulundu (kenar 454,8), SOFI/NVDA/MSFT bulunmadı (kenar sonradan aşılmış ya da sağ taraf kenara dönmemiş). erdem onayı bekleniyor.
- 19 Ara fincan 4. tur (erdem "TrendSpider'a göre kural güncelle", "Attıklarıma bak", "Olmayanlar aynı kalsın"): `ts_fincan` + `_ts_yay` (önce bu,
  bulamazsa eski yollar). Kural APP/SOFI/NVDA/MSFT'den: sağ taraf kenara tam dönmese de derinliğin %75'i yeter (NVDA), sağ taraf kenarı aşabilir
  (MSFT, SOFI), iki dip tek kasenin altında olabilir (MSFT), kulp en çok fincan süresinin %35'i ve derinliğin %65'i, derinlik %18-65 (aylık log %85),
  kenar = sol tepe ile sağ taraf en yükseğinin büyüğü. V, tek mum çöküşü, DPZ yarım çift dip elenir. Yay tek parabol, sol kenardan, alt kısmı mum
  kesmez (en çok 2 mum/%4). Dördü o tarihlerde bulunuyor (aylık SOFI log). 717 hisse: 66 günlük, 15 hissede haftalık 2, 14'te aylık 3. erdem onayı bekleniyor.
- 19 Ara 5. tur (erdem "diğerleri için de, olmayanlar aynı kalsın"): TrendSpider setindeki 83 örnekte bulunan 27→35. Değişen: ortalama teması (kapanış ≥ ort×0,97; 200g'de ≥3 temas + yükselen ortalama = 'destek'), evre_h yeni geçişi gösterir, aylık ts_fincan W=300/son_k=12 (XLE), fincan yayı merkezi ±%15. Dokunulmadı: kama_ucgen (2 haftalık AL kuralında kullanılıyor; kama/üçgen kaçanları Genel Müdür'e yazıldı), aVWAP (çapa değişikliği sonuç sayısını ikiye katladı, geri alındı). Tablo /mnt/project-files/teknik-analiz/trendspider-tur-tablosu.md.
- 19 Ara 6. tur (Genel Müdür: dip mumlardan uzak, sağ kol mumların içinden geçiyor): _ts_yay artık sol kenara çivili değil; merkez/yarı genişlik/üs (2-2,5) taranır, yay en düşük mumların hemen altına oturur, mumları kesmez (en çok 3 mum ya da %6), sağ kenarda biter. kama_ciz: kama_ucgen bulamazsa _kama_serbest (yalnız Yükselen kama, `tanim='cizim'`); TrendSpider yükselen kama 0/9 → 4/9, 717 hissede +94 çizim. Setin 83 örneğinde 35 → 39.

## Diğer kollara notlar
- Motor ABD: işlem listesindeki "formasyon" gerekçesi ve 2 haftalık AL yalnız kama_ucgen'den gelir (abd_liste.formasyon_kurulumu, değişmedi). Çizimdeki `tanim='cizim'` kayıtları (kama_ciz → _kama_serbest) AL'a girmez; AL'a alınması ayrı sınama konusu.
- 19 Ara 7. tur (erdem "bazıları yarım kalmış", "öylesine çizme, fincan-kulp varsa düzgün çiz"; 07fa068 geri alındı): _ts_yay iki yarı ayrı U (y = dip + (kenar − dip)·|u|^p, p 2-3,5), sol uç sol kenarda, sağ uç kenara döndüyse sağ kenarda yoksa son mumda; alt yarı mumları kesmez (en çok %8 fitil). Çizilmez: yay dibi en düşük mumun derinliğin %18'inden fazla altında, mumlar yaya uymuyor (uyum > 0,4), sağ kenar sol kenarın derinliğin %25'inden fazla üstünde, günlükte fiyat fincanın alt %80'inde. Günlükte yalnız ts_fincan (eski canak/u_fincan yedekleri kapalı). 717'de 73 → 47.
- 8. tur (Genel Müdür): p en çok 3 (kova olmasın), yay uçları kırılım bandında (SOFI). Çift dip süzgeci yazıldı (_CIFT) ama KAPALI: CHWY/CMCSA ile TrendSpider NVDA/MSFT aynı yapıda (ortada tepe olan iki dip). p≤3 ile MSFT yay dibi %27 aşağı iniyor → MSFT artık çizilmiyor. Karar Genel Müdür'de.
- 19 Ara renk (erdem "Otomatik çizilen şeyler hepsi farklı renk olsun", "Trend ve 200 günlük"): ts_formasyon.TUR_RENK + KESIK (Tasarım düzeltmesiyle 2. tur): her tür ayrı renk ya da aynı renkte kesik çizgi; MA_RENK 200 mor, 50 amber, 20 mavi, 30 hafta = evre eflatun. Liste görseli /mnt/project-files/teknik-analiz/renk/renk-listesi.png.
- Tasarım'a: docs/app.js'te 200 günlük çizgi '#94A3B8' (trend/fincan grisiyle aynıydı) → '#A78BFA': draw() SMA200 satırı + .malg lejant + Grafik ve çizim ln('SMA200'). Önce/sonra görseli /mnt/project-files/teknik-analiz/renk/renk-once-sonra.png (uygulama kısmı yerel kopyada denendi, app.js'e dokunulmadı).
- 19 Ara 9. tur (Genel Müdür 223 denetimi: MPWR yatay bant/W, CSCO yatay seyirden V, ANET dip boşta): ts_fincan'a `_benzerlik` (yayın iki yarısında orta fiyat–yay korelasyonu, küçüğü ≥0,65) ve günlükte dip boşluğu ≤%10 derinlik (haftalık/aylık %18 kaldı). 717 günlükte 47→31 fincan; MPWR ve ANET çizilmiyor, CSCO yalnız ekim–aralık V'si. TrendSpider APP 0,78, NVDA 0,69, SOFI ≥0,82, CCL 0,67 (eşiğe en yakın). Haftalık/aylık sayılar değişmedi.
- 19 Ara 10. tur (erdem "hâlâ biçimsiz var", "varsa yine çiz ama düzgün çiz"): _benzerlik sözlük döner (ben, sap, tepe, dip, uc). Günlükte (sik=True): sap>0,4 (yatay bant) ve tepe>0,62+sap>0,3 (W) elenir; sağ kol fiyatın üstünde bitiyorsa (uc>0,1) sağ yarı son mumun tepesinde biter (_ts_yay Kr); tek mumluk iğne dipte (dip<3) yay gövdelerin dibine oturur. Haftalık/aylıkta bu dördü kapalı (AVGO/INTC/SHOP/PLTR düşüyordu). 717'de 31→27; TrendSpider APP/NVDA/SOFI ve CCL kalıyor.
- 19 Ara 11. tur (ChatGPT denetimi #3): kulp artık _kulp_iki (iki yarı ayrı genişlik; sol uç ana yayın bittiği nokta, sağ uç son mumun tepesi). Kulp varsa ana yay sağ kenarda (r) biter, aynı aralık iki kez çizilmez; günlükte kulp için en düşük mum son mum olmamalı ve düşüşün yarısı geri alınmış olmalı. 360 yapay örnek: kopukluk 155→0, uzak bitiş 185→0 (engine/sinama_ta/yapay_kulp_360.py). V süzgeci (orta fiyata U/V uyum hatası oranı >2). Negatif kontroller (engine/sinama_ta/negatif_kontrol.py, 40'ar): V/W/yatay bant/yarım U/kutu 0, U 35, U+kulp 37. 717'de 28 fincan.
- Tasarım'a not: docs/app.js elle fincan çizimi (Q Bézier, kontrol x = 2·dip.x − (sol.x+sağ.x)/2) dip açıklığın ilk/son %25'indeyse geriye döner (sol 0, dip 10, sağ 100 → x −30; t=0,1'de x −4,4). Öneri: iki quadratic parça, kontroller (ortalar, dip.y): dipte yatay teğet, x tekdüze.
- 226 bulgusu: evre_h yazısı ortalama çizgisinin altına alındı (1,5 ATR ya da %6 aşağı, kutu saydam); üstte "Giriş · H1" fiyat etiketine değiyordu (CCL haftalık).
- 21 Ara (erdem "Bullish rsi ekler misiniz", TrendSpider ORCL haftalık): RSI pozitif uyumsuzluğu dipten 1 mum sonra görülür (_piv_ss 2 sol/1 sağ; Motor ABD sınama 36 'taze' tanımı). Günlük, haftalık, gün içi; negatif ve MACD aynı (2 mum). 717 hissede pozitif çizim günlük 55→63, haftalık 23→28. Aylıkta RSI uyumsuzluğu yok (önceden de yoktu).
- 24 Ara (erdem "Kulp derin olması sert yükseliş yaratır mı"): sınama engine/sinama_ta/kulp_derinlik/ (717 bugünkü hisse, Yahoo günlük 1993-2026, her mumda ts_fincan, kulp sınırı kapalı; günlük 4.594, haftalık 3.776 kırılım). Önceden yazılan ölçü: sert = 60 iş gününde en yüksek kapanış ≥ +%25; sahte = 20 gün içinde kapanış ağzın %5 altı. Ham: kulp >%50 sert oranı +7/+8 puan (t ~2), ama fincan derinliği ve oynaklık sabitlenince +2 puan (t 0,7-0,8), kulp >%65 için 0 ya da eksi. SPY'ye göre 60/120 gün farkı anlamlı değil. Sonuç: derin kulbun kendi etkisi yok, yükseliş uyarısı konmadı; kod/kural değişmedi. Yan bulgu (sınanmış kural değil): kırılım günü hacmi yüksek üçte birde 60 gün SPY farkı +2,9 (günlük) / +6,1 (haftalık) puan, düşükte +1,1 / +0,8.
