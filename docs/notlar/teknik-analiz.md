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
