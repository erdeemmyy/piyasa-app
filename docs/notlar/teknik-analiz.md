# Teknik analiz denetimi kolu (claude/project-thread-bqrvor)

## 19 Ara 2026 · TrendSpider farkı (erdem: "Senin yaptığın ve sana attığım aradaki farka bak", "Genel çizdiklerini de tanı, tara")
Yapılanlar (yalnız çizim / sınanmamış bilgi listesi; al-sat kurallarına dokunulmadı, kama_ucgen ve abd_liste.formasyon_kurulumu aynı):
- engine/ts_formasyon.py `_fincan_yayi`: yay dibi fincanın en düşük mumunun hemen altında. Eskiden kenara yakın mumların altında kalmak için
  yay derinleşiyordu (CCL: dip 21,45, yay 7,6; 715 hissede 70 fincanın yarısında yay dipten derinliğin %40'ından fazla aşağıdaydı, VKTX'te eksiye).
  Şimdi önce yay genişler, gerekirse dip en çok derinliğin %29'u kadar iner (taramada en kötü 0,30).
- Yeni türler: `trend_kirilim` (düşen trend çizgisi, ≥3 temas, kırılım/temas; QQQ örneği), `yatay_bant` (eski direnç yeni destek, ≥3 tepe; SPY örneği),
  `tobo2` (patterns2 bulamazsa TrendSpider tarzı ters OBO; MU örneği). Ters OBO yayları genişletildi.
  715 hissede: trend 9 kırılım + 5 temas, bant 31, ters OBO 14 + 39 (önce 12 + 39).
- docs/app.js `tsCiz/tsLeg/draw`: grafikte bir seferde TEK formasyon (önce kırılım verenler, sonra fincan > TOBO > kama/üçgen > bayrak > trend > bant >
  ortalama > boşluk); altındaki listeden dokunarak diğerine geçilir. Grafiğin solundan taşan çizgiler kırpılır (CCL'de sol boşluk). Formasyon çizimi
  varken sade grafikte el kitabı trend/destek çizgileri ve eski formasyon çizgileri gizli, "Detaylı"da görünür (hiçbir şey silinmedi). Giriş/Stop/H1/H2 kalır.
- docs/style.css: alt menü ile ekranın altı arasındaki şerit dolduruldu (kaydırılan yazı menünün altında görünmesin); seçili formasyon vurgusu.
- APPV / sw.js değişmedi (Koordinatör).

Önce/sonra: /mnt/project-files/teknik-analiz/once-sonra-19ara/

Bekleyen / kapsam dışı: haftalık mumda tarama (INTC fincanı, NVDA 200 hafta ortalaması; uygulamada 2 yıllık günlük veri var), RSI uyumsuzluğu (ASML),
simetrik üçgen (UAL) hâlâ bulunmuyor, SHOP kulp %50 sınırıyla bilinçli olarak eleniyor. Yeni türlerin geçmiş sınaması yok (sinama_abd/sonuc_ts.json'da satır yok).
Diğer kollara: Motor ABD ts_formasyon.py dosyasına dokunuldu (Genel Müdür isteğiyle); Tasarım app.js tsCiz/tsLeg ve style.css sonuna iki satır.

## 19 Ara 2026 · 2. tur (erdem: "1 eklensin 2 kalksın 3 bilemedim 4 tema seçilebilir olsun 5 eklensin")
Yalnız çizim/bilgi; al-sat kuralları, kama_ucgen ve abd_liste aynı.
- Yeni türler (engine/ts_formasyon.py): `rsi_uyumsuzluk` (fiyat yeni dip, RSI daha yüksek dip / tersi; çizgi RSI panelinde, yalnız "Detaylı"da),
  `avwap` (son tepeden sabitlenmiş VWAP; kırılım/temas). 715 hissede RSI 94, aVWAP 122.
- Haftalık tarama: `tara_h/uygulama_h` (200 hafta ortalama, 100 hafta üssel ortalama teması, haftalık fincan, kama/üçgen, RSI, trend, bant).
  engine/mtf.py haftalık dosyaya `ts_w` yazar; app.js H grafiğinde `detail.tsW` çizer, uzun ortalama teması önce seçilir. NVDA 200h, AVGO 100h eşleşti.
- "Satış fırsatı" oku kaldırıldı (engine/hb_ta.py); açığa satış metinleri "alım yok" diliyle değişti (i18n.js 3 çift).
- engine/canak.py genis(): kulp geri çekilmesi en çok %50 (önce %75).
- app.js plBirles/plSira: sağ eksende 14 px'ten yakın fiyat etiketleri tek etikette birleşir ("Stop · A1"), çizgiler kalır (Koordinatör görsel kontrol, NFLX).
- GOOG "boş" görünmesi: evrende GOOG yok, GOOGL'de düşen kama 18.12 var; hata değil.
Diğer kollara: Motor ABD hb_ta.py, canak.py, ts_formasyon.py, mtf.py; Tasarım app.js (tsSec/tsCiz/tsLeg/setTF/plBirles), i18n.js. APPV/sw.js değişmedi.
- Fincan yayı 2. düzeltme (Koordinatör canlı CCL bulgusu): dip kenarlar arasında ortada değilse simetrik yay dibe uymak için mumların 2-3 puan altına iniyordu
  (canlı CCL: kenar 27.02, dip 24.09, yay 18,68). Şimdi yay dibi en düşük mumda, sol/sağ yarı ayrı genişlikte; 715 hissede en derin sapma derinliğin %6'sı (önce %30).
- plBirles eşiği 13 px, grup ilk etikete göre (zincirleme birleşme yok); seviye son fiyata 13 px'ten yakınsa son fiyat etiketi gizli; çizimden 80/300/700 ms sonra ve boyut değişince yeniden hesaplanır.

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
