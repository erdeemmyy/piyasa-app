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

- 2026-12-13 "kaydırırken alt menü ortada kalıyor" (erdem): iOS 26 WebKit görünüm alanı hatası (fixed bottom öğeler kayar;
  ana ekran uygulamasında viewport-fit=cover + black-translucent ile). app.js sonunda visualViewport'a göre alt menüyü
  hizalayan küçük düzeltme (görünüm doğruysa dokunmaz, yazı yazarken ve yakınlaştırmada kapalı). Gerçek telefonda doğrulanmadı;
  sürerse kalıcı çözüm: sayfa yerine #view'ın kaydığı "app-shell" düzeni (scrollY/scrollTo ve sticky ofsetleri değişir).

- 2026-12-13 "akış daha yumuşak olsun" (erdem): sekme, alt sekme, hisse sayfası, geri ve hisse içi sekmelerde kısa
  solma+kayma (gecis('fi'), 0,22 sn); piyasa değişiminde içerik solup yükleniyor; düğme renk geçişleri; açılan kutular yumuşak.
  Yerinde güncellemeler (ayar, portföy formu, alarm, üyelik) artık sayfayı başa zıplatmıyor: render(true).
  "Hareketi azalt" açık telefonlarda animasyon yok.

- 2026-12-13 gece: Gelişmiş grafik: hisse sayfası ve Analiz'de "⛶ Gelişmiş grafik" → tam ekran TradingView Advanced Chart
  widget'ı (ücretsiz, hesap yok; 80+ gösterge, 100+ çizim; çizimler kalıcı değil). CSP: script-src s3.tradingview.com,
  frame-src tradingview-widget.com / s.tradingview.com / www.tradingview.com. tvSym() sembol eşlemesi (BIST:, CRYPTO:…USD, vadeli).
  Bulut oturumundan TradingView'e erişilemedi: gerçek telefonda bakılmalı.
- Çelişki düzeltmeleri (canlı 101 taraması 1, 5, 7, 9): hisse sayfası ve arama satırı birincil() ile listedeki kararı gösterir
  (diğerleri "Başka zaman ufkunda"), EN "%23," ve ay adları, 'Not' yalnız tek başına "Rating", swing satırı/Riskli nedenleri/
  uzun vade kayıtları/portföy EN, −0,00R ve −0,0% yok.

- Sadeleştirme (erdem: 1, 3, 5 + "hiçbir şeyi eksiltme, katmanlı yap"): Özet'te en iyi kurulumlar kısa satır (H1/H2/Stop %),
  "Ayrıntılı göster" ile tam kart (ozDet); hisse sayfasında Portföye ekle + ⛶ Gelişmiş + ✎ Çiz + ≋ Detaylı tek satır, "Günlük
  grafik ve tam plan" yerinde; listelerde açıklamalar tek "ⓘ Bu liste nasıl çalışır?" kutusunda, uyarılar (olumsuz swing
  rejimi, başa baş) görünür kalır. Hiçbir bilgi kaldırılmadı.

- BIST gelişmiş grafik: TradingView gömülü grafiği BIST vermiyor → klAc(): KLineChart 10.1.1 (Apache 2.0, docs/vendor'da sabit
  sürüm + lisans, ilk açılışta yüklenir, ~240 KB) kendi mtf verimizle; 27 gösterge (ana grafik/alt panel), 12 çizim aracı + mıknatıs,
  geri al, temizle; çizimler hisse başına (klCiz_<t>), göstergeler ortak (klInd) localStorage'da. tvAc .IS'te klAc'a yönlenir.
  Üçüncü taraf kökenden betik yok (Koordinatör ilkesi, 104).

- erdem 13.12 gece: TradingView bağlantısı tamamen kalktı. Gelişmiş grafik her piyasada klAc (tvAc → klAc), CSP'de
  frame-src yok, Lightweight Charts logosu (attributionLogo:false; atıf Ayarlar altında metin olarak). Ek göstergeler (klEk):
  Ichimoku, Supertrend, Keltner, Donchian, VWMA, ATR, ADX/DI, Stokastik, Stokastik RSI, MFI (toplam 37). Ek çizimler: kutu, üçgen,
  ok, ölçüm (%), long/short pozisyon (stop/hedef %, R/Ö) (toplam 18). Veri: mtf/<t>.json; analiz dışı hissede açık mesaj.
  scanner.tradingview.com (BIST canlı fiyat verisi, connect-src) duruyor: bu bağlantı değil veri kaynağı.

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
- 14 Ara: Çelişki 105 taraması EN eksikleri: 'En çok N işlem günü' özeti, Ayarlar Yöntem satırı, ABD uzun vade Ekleme (fs2) satırı LN(tr,en) ile; ayrıca WACK ve WACK_ORTAK metinleri i18n'e eklendi.
- 14 Ara: Portföy notundan EN: Genel'deki pazar rozeti KRİPTO→CRYPTO, Haberler→Portföyüm boş mesajı (Kripto/Crypto, pfPzAd ile aynı).
- 14 Ara: Çelişki 108 EN: model kartı/başlık tam cümle LN (ABD/BIST/kripto), BTC kuralı ve sınama satırı, Genel piyasa satırları, BIST/kripto sektör adları (i18n; tek kelimeler yalnız tam düğümde), haber başlıklarına translate="no" (i18n bunları atlar).
- 14 Ara: Kripto haber sayfası boş mesajı açıklayıcı (TR/EN): kripto için haber toplanmıyor (erdem 13 Ara kararı, Motor BIST/Kripto).
- 14 Ara (erdem): telefon yatayken gelişmiş grafik araçları solda dikey, alt gösterge bölmeleri 60px (klAltH), not satırı tek satır (dokununca açılır); sade grafik yatayda ekranı doldurur, başlık kayar, menü ince; sade grafikte dikey sürükleme sayfayı kaydırır (vertTouchDrag:false), overscroll-x yok. Göstergeler paneli çip ızgarası + ✕, araç çubuğu sıkı, mum bilgi kutusu yalnız dokununca (follow_cross). İlke (erdem): eklenen her şey doğru tahmine hizmet etsin ve kullanıcı dostu olsun.
- 14 Ara: Kripto haberleri (Motor 3j): kriptoda Finnhub canlı haber/şirket haberi eklenmez (süzgeçsiz); Haberler sekmesi kriptoda Coinler/coin metinleri, kaynak satırı ve boş mesaj güvenilir kaynak süzgecini anlatır (TR/EN).
- 14 Ara (erdem): alt gösterge bölmeleri klBolYerles: en yeni en altta (order), ana grafik ≥%55, bölme boyu sayıya göre (dikey 52-110, yatay 40-72; çoksa %45'i paylaşır, en az 24), ⇕ Bölmeler/İnce düğmesi (klBol), bölme çizgisi sürüklenir; gösterge başlıkları küçük, parametresiz. EN mesai dışı kısa etiket (after/pre/night).
- 14 Ara (erdem): 37 göstergenin hepsine açıklama (KLA: ne gösterir / nasıl bakılır, TR+EN, standart yorumlar, 'tek başına al-sat sinyali değildir'); panelde her çipin yanında ⓘ, panelin üstünde açılan kart. Alt gösterge değerleri kısaltılmış (1.08M) ve 1-2 ondalık; AVP için turnover eklendi (önceden 0 çıkıyordu).
- 14 Ara: çok gösterge açıkken de ana grafik ≥%55 (bütçe = yükseklik×0,43 − eksen; bölme en az 14px). 6 alt gösterge: dikey %58, yatay %57.
- 14 Ara (Motor-ABD takip tek kural): Günlük'te de Takip sekmesi (takip.gunluk varsa), takip satırında tavsiye rozeti (BEKLE/AL/TUT) + 'giriş bugün' + tavsiye cümlesi, Stop/H1/H2 girişe göre %; liste kartında 'Takip: AL/TUT/BEKLE' etiketi; ABD açıklamasında 'teknik bozulma' yok (BIST'te kalır). Takip kutusu, satır açıklamaları ve TKD etiketleri EN; giriş (üyelik) ekranı metinleri i18n'e eklendi.
- 14 Ara: takip kutusuna 'Ne zaman AL?' kuralı (ABD; aylık kırılım kapanışında AL, günlük/haftalık girişe geri gelince AL; BEKLE'ye dönmez; boşluklu stop açılıştan) TR/EN, Motor-ABD e591295.
- 14 Ara (Motor-ABD 53ea1c1, erdem kararı): günlük İZLEME (kurulum izleme:true → tradeStatus 'İZLEME', liste üstünde uyarı; summary.gunluk_al), günlük tutma 10 (SURE_IG varsayılan 10, trade_test.pencere.gunluk.sure'den okunur), gün içi AL'lar raw saatlik/saatlik.json (saatlikYukle 10 dk'da bir, yalnız ABD; Takip'te 'Bugün gün içi AL', listede bant). 'Ne zaman AL?' günlük: saatlik kapanışta AL.
- 15 Ara (Motor-ABD c89d4cd, erdem 'Gizle, risk etiketi göster'): summary.puan_gizli iken puan yerine renkli risk kutusu (risk_seviye/risk_sev), satırda 'Risk: … · risk_neden', Özet kısa satırda risk etiketi, takip ve hisse sayfasında Risk; EN çeviri rkNeden. Alan yoksa puan aynen.
- 15 Ara: ÖNERİ (onay bekliyor): üst çubukta 🔔 zil + okunmamış sayısı (bellUp), her ekrandan Bildirimler; Portföy'deki bağlantı da kalır; ≤370px'de canlı rozeti yalnız nokta.
- 15 Ara (Motor-ABD 70ab370): Kısa vade — gunluk penceresi günlük mum ise (trade_test.pencere.gunluk.mum) adı 'Kısa vade (10 gün)', açıklama günlük mum/kapanışta AL, SPY cümlesi yalnız izlemede; boş Haftalık sekmesi gizli (trgV, takip kaydı varsa görünür); saatlik.json okuma ve 'Bugün gün içi AL' kaldırıldı; takip 'devam' (HEDEF AŞILDI · İZLENİYOR, stop2/bitis3, bugün güncellendi); takipte AL/TUT olan kurulum listede BEKLE/ALMA göstermez; testte null oranlar '—'.
- 15 Ara (Motor-ABD 34f1354): sıralama srtK — hacim_kat varsa ona göre (liste birleşimi + Özet en iyiler), yoksa puan; satırda 'Hacim N×'. 'İlk 3 hacimli kırılım' işareti öneri olarak bekliyor (onaysız eklenmedi).
- 15 Ara (erdem: "günlük kısmı kapansın, haftalık ve aylık gelsin", ABD+BIST+kripto): Günlük sekmesi her piyasada kalktı (TRG=haftalik/aylik/risk). `gunlukKapat()` (applyS başında): eski ABD verisinde kısa vade `trades.gunluk`'teyse `haftalik`e taşınır; `trades.gunluk` boşaltılır (BIST/kripto günlük kurulumları gösterilmez); `takip.gunluk` kayıtları Haftalık > Takip'e eklenir ("eski Günlük kaydı" etiketi, `w_eski`). `pencere.haftalik.mum==='günlük'` (KV) → Haftalık açıklaması: günlük mum, kapanışta AL, 10 iş günü. Kayıtlı `gunluk` görünümü/tradeWin → haftalik. Riskli filtresi yalnız Haftalık/Aylık. Takip satırı "açıldı/kalan" EN.
  - Motor BIST/Kripto'ya: BIST/kripto günlük pencere arayüzde gizli; takip.gunluk açık kayıtları süreleri dolana kadar Haftalık > Takip'te. Veriyi taşırsanız `w_eski:'gunluk'` koyun.
- 15 Ara · App-shell (erdem: alt menü ara ara ekranın ortasında kalıyor, kalıcı çözüm): gövde (html/body) hiç kaymaz, yalnız `main#view` kayar; başlık ve alt menü kayan alanın dışında (nav position:absolute, body flex sütun). 95'teki visualViewport/translateY yaması kaldırıldı (yanlış ölçümde menüyü kendisi kaydırabiliyordu). Kaydırma konumu artık `scY()/scTo()` (#view.scrollTop); `window.scrollY/scrollTo` kullanma. Klavye kapanınca/dönüşte iOS gövdeyi kaydırırsa `sifirla()` en üste alır. Sınama (geçici Actions, WebKit + Chromium, iPhone 13/SE): menü yeri her sayfada, kaydırma, zorla pencere kaydırma, alt sekmelerin yapışması, yatay/dikey, girdi alanından çıkış, gelişmiş grafik aç/kapa (yalnız Chromium; WebKit sınamasında grafik main'de de çizilmiyor). Gerçek iPhone dokunuşu, gerçek klavye ve ana ekran (standalone) kipi sınanamadı.
- 15 Ara · Puan gizleme bağımsız: `pGiz()` = summary.puan_gizli VEYA MK bist/kripto/genel (erdem kartı "Evet, gizle"). Risk etiketi yoksa puan kutusunun yerinde "Hacim N×" kutusu (hkKutu).
- 15 Ara (Motor ABD): H1 metinleri düzeltildi: 'yarısını sat; kalan için stop yerinde, hedef H2' (tradeStatus + portföy HEDEF 1, stop önerisi kaldırıldı). Sınanmış kural: stop yalnız H2'de ivme sürerse ya da süre sonunda kârdaysa yükselir.
- 15 Ara · BASİT MOD (erdem dördünü onayladı; kurallar /mnt/project-files/sade-mod/oneri.md): docs/basit.js (app.js'den önce yüklenir, sw.js listesinde). store 'mod' basit|uzman; yeni kullanıcıda (view2 yok) basit. Hook'lar app.js'de: render (bsHTML/bsBind), openTrade (bsDet), açılış (bsNav). Basit nav: Bugün(home) · Aldıklarım(aldik) · Ara(ara) · Daha fazla(more). Bugün: pencere seçimi ~2 hafta/~2 ay, ilk 3 (mevcut sıra, SHORT/izleme yok), risk 5 nokta. Hisse: cetvel + Al/Zarar kes/Kâr al/Süre, Ayrıntılar = bugünkü detay (#view.bsdet gizler). Ne kadar alayım: bsPara/bsYol/bsSinir, "N adet aldım" → pfNew + qty. Aldıklarım: PF() + takip (haftalik/aylik), bsDurum(k) = oneri.md tablosu. Bildirim cümlesi Portföy'ün alanı (bsDurum'u kullanabilir), yapılmadı.
- 15 Ara · Analiz araması hatası (erdem): seçimde render(true) çizim ekranında erken dönüyordu → hisse değişmiyor, liste açık, klavye açık kalıyordu (WebKit'te main'de yeniden üretildi). Düzeltme ea96d22: q.blur()+render(); Enter ilk sonucu seçer; go()/shell() odakBirak(). Özet araması Enter → klavye iner.
- 15 Ara · Sekme düzeni A (erdem kartı): alt menü Özet · İşlemler · Uzun vade · Portföy · Araç(view 'arac', window.paHTML/paBind; docs/portfoy-araci.js Portföy aracı kolundan, script etiketi app.js'den önce) · Daha fazla (Analiz, Haberler, Analist favorileri [kripto hariç], Ayarlar). MOREV görünümlerinde 'Daha fazla' vurgulu. Ayarlar'daki Sayfalar (Opsiyon) kalktı; Opsiyon yalnız İşlemler alt sekmesi (ABD/Genel). Basit 'Daha fazla' en üstte Portföy oluştur.
- 16 Ara: EN rejim adları: İşlemler 'Market direction model' NORMAL/AYI/FIRSAT → Normal/Bear/Opportunity; Swing kuralları kartı (motor Türkçe metni) EN'de kuEN() ile çevriliyor (AYI→BEAR, FIRSAT→OPPORTUNITY, ZAYIF AL→WEAK BUY).

## 17 Ara · Toparlama (erdem onayı: "Dağılım dışında okey")
- İşlemler sekmeleri: Haftalık/Aylık → 2 hafta / 2 ay (TRL), başlık "2 haftalık işlemler", rozet "2 HAFTA" (TRL'den), portföy türü "2 haftalık işlem".
- Uzun vade alt sekmeleri: Ana liste (+ "sınanmış" etiketi) · Haftalık öneriler · Yüksek potansiyel (eski Agresif) · Tema portföyü (eski KEY portföyü, "TEMA" etiketi) · Kırılımlar (eski Büyük kırılım, boşken gizli) · Fonlar ve analistler (10 büyük fon + Analist ve fon favorileri; iki bölümlü seçici). Analist sayfası Daha fazla'dan Uzun vade'ye taşındı (LTG'de, MOREV'den çıktı; kripto'da yok).
- Araştırma seçimi → Geleceğe dönük seçim; Henüz yükselmemişler kısaldı; Agresif bölüm adlarındaki parantez görünümde atılır (agAd).
- Alt menü Araç → Para planı; Daha fazla › Analiz → Grafik ve çizim.
- DİĞER KOLLARA: Portföy aracı kolu: portfoy-araci.js başlığı "Portföy oluştur" → "Para planı" (alt başlık "paranı nasıl bölersin") olmalı. Uzun vade kolu: motorun ürettiği metinlerde "KEY portföyü", "Araştırma seçimi", "Agresif" adları (GRUP_AD, AGR_SEKTOR parantezleri, Son değişiklikler gerekçeleri) yeni adlara geçirilsin.

## 17 Ara · Yeni stil (erdem: E · Renkli bloklar, zemin beyaz, turuncu yok, "soft ama belirgin")
- style.css sonunda "Stil E" bloğu: Bricolage Grotesque değişken yazı tipi docs/fonts (OFL lisansı yanında), vurgu #3A78C9 (koyu temada #8DB4F0), 2px çerçeve + gölgeli kartlar, koyu temada pastel satırlar, SVG çizgi menü simgeleri (CSS mask, data: URI; CSP img-src data: izinli). sw.js SHELL'e iki woff2 eklendi.
- Ad/logo kartı açık (Eşik/Kademe/Mizan/Ufuk); seçilmeden ad değişmez.

## 17 Ara · Yeni ad: Key (erdem), logo 3 · Kare anahtar deliği
- index.html başlık/apple title/logo alt/üst başlık "Key"; manifest name+short_name "Key"; app.js bildirim başlığı, davet metni, test bildirimi, CSV adı.
- Yeni görseller: logo.svg, mark-light/dark.png (240², lacivert / açık mavi), full-light/dark.png (900×360, "Key · PİYASA", IBM Plex Sans), icon-192/512, apple-icon (mavi zemin, beyaz kare anahtar deliği). Üretici betik geçici (/home/claude/marka/gen.js).
- DİĞER KOLLARA: engine/members.py ntfy başlığı 'Phantom Finance' → 'Key' (Üyelik kolu). Ana ekrana eklenmiş eski simge ve ad, telefonda uygulama silinip yeniden eklenmeden değişmez (iOS).
- "Phantom Direction" algoritma paketi adı (engine/piyasa_yonu/phantom_direction) iç addır, ekranda görünmez; değiştirilmedi.

- 17 Ara (IRDM tutarsızlığı): trSt(s,w,p) eklendi. Kurulum takipteyse (AL/TUT) liste satırı, kısa satır, hisse sayfası (birincil/head), 'Başka zaman ufkunda' (gorunumler) kararı takipten alır; canlı fiyat bilgi satırıdır (giriş/stop/H1/H2 uzaklığı). Takip seviyeleri canlı fiyatla geçilirse STOP / H1 / H2 yazar, BEKLE'ye dönmez. Basit mod (bsAlCumle) ve Pozisyonun kutusu (pfTakip) zaten takibi okuyordu. Mumdaki 'satış fırsatı' = Motor ABD hb_ta.py (8bd56bf, Koordinatör'de).
- 17 Ara: hisse sayfasında her karar vadesiyle (vadeAd): ana karar '2 haftalık işlem · en çok 10 iş günü [TUT]'; 'Başka zaman ufku' yerine 'Diğer vadelerde bu hisse' listesi, görünen her vade (listede yoksa 'Listede yok: bu vadede öneri yok'), Günlük grafik = genel teknik görünüm, sınanmış öneri değil.
- 17 Ara: En iyi kurulumlar (Özet, kısa satır) her satırda vadeCip(): '2 hafta: AL · 2 ay: BEKLE · Uzun vade: listede yok' (gorunumler'den; yıllık = Uzun vade).
- 18 Ara: İşlemler > Sanal hesap (view 'paper', yalnız ABD/Genel): data/paper.json (engine/paper.py ozet(), Algoritma sınama kolu) iki kart 2 haftalık/2 aylık: değer, getiri, SPY, en büyük düşüş, kapanan/kazanan/ort R, eğri, açık pozisyonlar, son 10 kapanan (hisseye basınca sayfası). Dosya yoksa 'ilk gece analizinden sonra başlar'.
- 18 Ara: Sanal hesap 3. kart 'odakli' (Odaklı kural, sınama önerisi; kural özeti kartta). Bilinmeyen yeni pencereler de o.ad ile gösterilir.
- 18 Ara: 2 aylık odaklı kural ekranı (Motor ABD 4894a51 ile birlikte yayınlanmalı): izNeden(s.izleme_neden) TR/EN; h1sat:false → H1'de TUT (h1Tut), Plan 'H1 (satış yok, tut)', 'İkisi de gelirse' gizli; sureW(w,o) = sure_gun/n, eski aylık takip kaydı 40; SURE_IG.aylik/WIN.aylik.s/WACK.aylik summary.odak'tan; odakHTML(): listede seçim durumu + sıradaki seçim günü kutusu, nasıl çalışır içinde kural/boyut/sınama (eski 40 günlük trade_test yerine); trSt: aylıkta takip kaydı izlemeyi ezer; pfGuide/basit H1 metinleri; Sanal hesap: 2 aylık hesap 'yeni alım yok' notu ve 40 gün, Odaklı kart '2 aylık listede geçerli'.
- 18 Ara (191 çelişkisi): tkSv(s,w) takip kaydı olan satır/kısa satır/sayfa seviyeleri (giriş, stop2/stop, H1, H2, rr, süre) takipten; odaklı kuraldan önce açılmış 2 aylık kayıt 'eski kural · 40 gün' etiketi; odak kutusu 'önceden açılmış N takip kaydı kendi seviyeleriyle sürer'.
- 18 Ara: grafik 'Aralık' sırası (RGS: 1 gün 15dk, 1 hafta/1 ay 1s, 3-6 ay/1 yıl G, 2-5 yıl H, 10 yıl A, Tümü uzun) hisse sayfası (#rgb, setRG → setTF(k,true) + setVisibleRange) ve Grafik ve çizim (#dwrg, dwRG). Mum düğmeleri aynen duruyor; muma basınca aralık seçimi kalkar. Veri sınırları mtf.py: 15dk 10 gün, 1s 60 gün, G 2 yıl, H 10 yıl, A 20 yıl.
- 18 Ara: Formasyon çizimleri (TrendSpider tarzı, erdem onayı "Heh böyle çiz ya"): tsCiz(ch,bars) t/<T>.json ts.liste[*].cizim (lines/markers halka/kutular) çizer; ardışık çizgiler tek eğri, gelecek tarihler sağda boş alan açar, SVG katman .tsov (boşluk kutusu + kırılım halkası). tsLeg: grafik altı 'sınanmamış · bilgi' + formasyon adları + 'Çizimleri gizle' (tsGiz). İşlemler > Formasyonlar (view 'formasyon', ABD/Genel): summary.formasyon_tarama listesi, durum süzgeci, geçmiş sonuç satırı (puan), 60'lık sayfa. Yer önerisi Genel Müdür'e (İşlemler alt sekmesi / Uzun vade > Kırılımlar yanı), erdem karar verecek.
- 18 Ara: Kullanım kılavuzu (erdem: "direk girişte olsun", "uygulamayı açan girip baksın", "görsellerle anlat"): view 'kilavuz' (MOREV), kilHTML/kilBind/kilRow. Giriş: Özet'in en üstünde "Kullanım kılavuzu" satırı (açılana kadar 'yeni' etiketi, store kilGor), Basit ana ekranda da; üst çubukta ? düğmesi (#kilb, index.html); Daha fazla listesinde. 9 bölüm, açılır-kapanır (tek açık, store kilAc): Özet, Üst çubuk, Rozetler, İşlemler (2 hafta/2 ay süre ve H1 kuralı SURE_IG + S.odak'tan), Hisse sayfası, Uzun vade (BIST/kripto'da yok), Portföy, Para planı, Basit görünüm. Görseller docs/kilavuz/{tr,en}-*.webp (numaralı, örnek veri; 580 KB, SHELL'de değil, açılınca yüklenir). Ekranlar değişirse görseller /home/claude/kt/kil.js ile yeniden çekilir (geçici). Ayrıca basit.js süre seçimindeki sabit '40 iş günü' → SURE_IG.aylik (odaklı kuralla 60).
- 18 Ara (erdem: "formasyon taraması açmışsın buna gerek yok… formasyonları uygunsa trade'e at öneri olarak… sürekli yeni sekme açmaya gerek yok"): İşlemler > Formasyonlar alt sekmesi ve tsListHTML/tsBind kaldırıldı (eski kayıtlı görünüm 2 haftaya düşer). Grafik çizimleri (tsCiz/tsLeg) duruyor. Yeni: tsNeden(s) — Motor ABD işlem önerisine s.formasyon = {ad, durum, gun} (ya da düz metin) koyarsa satırın gerekçe cümlesinde ve hisse sayfasındaki karar kutusunda "Formasyon: … · kırılım 11.12" yazar. Kılavuz metni + görseller güncellendi. KALICI KURAL (erdem): yeni özellik için yeni sekme açma, mevcut ekranlara yerleştir.
- 18 Ara: Piyasa seçici tam genişlik (#mkbar width:100%, body flex olduğu için daralıyordu; düğmeler 40 px). Kılavuz ayrıntılandı: "İlk işlem: 6 adım", 24 bölüm, bölüm listesi (kicind/kgit); görseller docs/kilavuz/{tr,en}-<ad>.webp. Toparlama (erdem "Düzelt"): Ayarlar tema başlığı "Tema" (iki Görünüm vardı), EN "Dil / Language" → "Language"; Pozisyon ekle "Ne için aldın?" yeni kayıtta Günlük trade yok, varsayılan Serbest, KIND EN çevirisi (Portföy kolu formu, notuna yazıldı); kaydırma ipucu ilk 3 açılıştan sonra gizli (swAc); Uzun vade > Fonlar ve analistler içinde Geri yok (analist.js, LTG'de).
- 18 Ara: erdem opsiyon sayfasından 'Kurallar ve geçmiş sınama'yı sildirdi (Opsiyon kolu kaldırıyor); takip kuralları (+%50 yarısı, +%100 kalanın yarısı, −%30 isteğe bağlı ek alım, risk puanı) kılavuzun Opsiyon bölümüne 'Aldıktan sonra' kutusu olarak taşındı.
- 18 Ara gece: kılavuz görselleri canlı veriyle (Koordinatör'ün /mnt/project-files/kilavuz-veri kopyası, 00:38-01:01 TR) yeniden çekildi; hisse/Plan/Opsiyon metinleri görsellerle eşlendi.
- 18 Ara gece (Motor ABD bildirdi): 2 haftalık her piyasada günlük mum → KV=true sabit (BIST/kripto summary'de alan yoktu, 4 saatlik metni çıkıyordu); hisse sayfası 'Grafik analizi · günlük mumlar', 2 haftalık işlem grafiği varsayılan G; renk notu '2 haftalık/2 aylık'; i18n.js P başına Motor ABD'nin 74 analiz cümlesi çevirisi (tek kelimelik Yüksek/Düşük/Çok yüksek eklenmedi). Kılavuz görselleri yenilendi.
- 19 Ara (erdem: Haftalık öneriler kayan düğmelerde bug): render(true) .chips satırlarını yeniden çizince yatay kaydırma başa dönüyordu, seçilen düğme görünmüyordu; artık render kaydırma konumunu korur ve seçili .chip.on görünmüyorsa ortalar (bütün .chips satırları). Seçimden sonra satır üst sekmelerin altında kalıyordu: #ot-sek scroll-margin-top 118px. .chip b etiketle sayı arasında boşluk.
- 19 Ara (erdem: H/A aralıklarda veri gelmiyor, muma dokununca en yüksek/en düşük): Nedenler: (1) Basit modda grafik "Ayrıntılar" kapalıyken 0 genişlikte çiziliyordu, sığdırma bozuk kalıyordu (veri grafiğin sağ dörtte birinde) → chGor() görünür olunca yeniden sığdırır/aralığı uygular. (2) Gün içi verisi olmayan hisselerde (JCI, KB, MUFG, RDWR gibi) 1 gün/1 hafta/1 ay hiçbir şey yapmıyordu → tfUygun() bir üst dilime geçer, Aralık altında not. (3) mtf dosyası olmayan hissede H/A "veri yok" → mtfAl() sayfanın günlük mumlarından türetir. (4) Aralık verinin başından uzunsa "Veri <tarih> tarihinden başlıyor" notu. Tümü için uzun/ dosyası yoksa aylık mumlar. mumBilgi(): dokununca tarih, değişim (önceki kapanışa göre), açılış/en yüksek/en düşük/kapanış kutusu; hisse, işlem, Uzun (yalnız kapanış) ve Grafik ve çizim grafiklerinde. Gün içi saat grafik ekseni gibi UTC.
- 19 Ara (erdem 'Şimdiki ile devam'): Ayı rejimi kartı metni 2 haftalık AL'larla çelişmiyor: ABD '2 aylıkta yeni AL yok, 2 haftalık bu şarta bakmaz, sınamada −0,03R, yarı boyut'; BIST 'yarı boyutta al'. Motor ABD'nin yeni kural satırı için KU_EN çiftleri.
- 19 Ara (Motor ABD 3c436f1, yeni kırılım kuralı): trSt takip kaydını her pencerede önce gösterir (izleme satırı verilmiş AL'ı ezmez). Satır seviye satırında 'Risk %0,5' (risk_orani BigInt ile), 'yarım risk' rozeti, 2 aylıkta 'Eski stop' (stop_0); eski kayıtlarda gösterilmez. S.kirilim_kurali varsa rejim kartı/odak kutusu/kılavuz: 'yarım risk, stop girişin en çok 1 ATR altı'. Ne kadar alayım (basit.js bsKac) artık tamsayı (1/10000 BigInt, adet aşağı, gösterim yarı-çift) ve yarım riskte adet yarıya. i18n'e 7 yeni çift. Sanal hesap kart metni (Algoritma sınama kuralı) değiştirilmedi.
- 19 Ara (Motor ABD b135093): SPY 200 altı yarım riskli AL şimdilik kapalı. Yarım risk metinleri ykKural() = summary.kirilim_kurali.spy_alti_al===true ile açılır; kapalıyken rejim kartı 'Ayı rejimi (SPY 200 günlüğün altında): 2 aylık listede yeni AL yok; 2 haftalık AL'lar SPY'a bakmaz.' Rozet yalnız yarim_risk true iken.
- 19 Ara (Motor ABD 7997db9, erdem: SPY 200 altında AL yalnız SPY 50g üstündeyken): kkDur() = summary.kirilim_kurali.durum ('normal'/'acik'/'kapali'); rejim kartı, 2 aylık odak kutusu ve kılavuz buna göre. kapali'de satır nedeni kısa 'AL bekliyor: SPY 50 günlüğün altında' (izNeden). spy_alti_al/1 ATR metinleri ve iki eski i18n çifti kaldırıldı.
- 19 Ara (Koordinatör görsel kontrol): Kademeli alım/satış satırları .lv.lvk — etiket 34 karakterde kesilmiyor, A1/S1 sabit 42 px sütun, metin kendi sütununda kırılır (önce '(6', 'Fi' A1 altına düşüyordu).
- 19 Ara (erdem 'Hepsi farklı renk', Teknik analiz 064a798): 200 günlük/haftalık ortalama çizgisi ve lejantı #94A3B8 → #A78BFA (mor), hisse/işlem grafiği + Grafik ve çizim. 50 #F59E0B, 20 #3B82F6 aynı.
- 19 Ara (Motor ABD, erdem ALB 'dün al dedin şimdi alma'): general() takibe bakmıyordu. generalT(t,r,p): herhangi pencerede takip (tkHer) varsa karar takipten (AL/TUT, giriş/stop), genel görünüm 'Genel görünüm (bilgi): …' olarak eklenir. stockRow, hisse sayfası başı (kaynak = takip penceresi), Grafik ve çizim ALGORİTMA kutusu, Diğer vadeler 'Günlük grafik' satırı (rozet yerine bilgi).
- 19 Ara (erdem 'sana göre alıp satıyorum', tam tarama): birincil() takip kaydı olan pencereyi öne alır, listede satırı kalmamış takip kaydını da ekler; gorunumler() satırı olmayan pencerede takip tavsiyesini gösterir (Özet vadeCip dahil); Basit hisse sayfasında İZLEME satırı 'Bugün kapanışta al' yerine 'Bekle · Bugün alma. <neden>'. Kalan farklı vadeli kararlar (Uzun vade ltStatus, Tema portföyü keyAct) vade adıyla gösteriliyor, takiple aynı vade değil.
- 19 Ara (ChatGPT denetimi, Koordinatör): ltStatus kademe (zones)/stop yoksa '—' + 'Kademe verisi yok' (rozet VERİ YOK), eskiden AL (A1) dönüyordu. veriBayat()/bayatHTML(): son işlem günü kapanışı (NY 16:00 / İst 18:00, +6 sa) analiz edilmediyse Özet'in (Basit dahil) başında turuncu 'Veri eski' kutusu, üst çubuk tarihi turuncu; kripto 36 saat. NYSE_TATIL listesi her yıl elle güncellenir. Erdem onayı bekleniyor (Koordinatör'e verilmedi).
- 19 Ara: bayat kutusu ve üst çubuk tarihi turuncu değil kırmızı (var(--r), uygulamadaki uyarı/Risk Yüksek rengi). BIST_TATIL sabit resmî tatiller; dinî bayramlar listede yok.

## 19 Ara · Çanak-kulp eğrisi (ChatGPT denetimi #3)
- Neden: elle çizimde çanak tek ikinci derece Bézier ile çiziliyordu; kontrol noktası sol uçtan dışarı (x<0) düşebiliyor, eğri sol kenarın ötesine taşıyordu (0/10/100 örneğinde x −4,4).
- Düzeltme: iki parçalı kübik eğri (U()), dipte yatay teğet; kulp da aynı yolla. Sınama: x 0–99,96, en derin nokta tam dipte.
- Durum: bayat veri uyarısı + ltStatus veri yok koruması (36d5fdc, 26d08ee, d249390) ile aynı onay paketinde; erdem onaylamadan Koordinatör'e verilmeyecek.
- 20 Ara: İngilizce arayüzde üst pazar düğmeleri Türkçe kalıyordu (228 görsel kontrol bulgusu). mkBar etiketleri LN ile: US · Crypto · BIST · All (kılavuzdaki adlarla aynı); "yükleniyor…" da çevrildi.
- 20 Ara: Kılavuz satırındaki "yeni" rozeti okunmuyordu: `.mrow em` kuralı rengini (soluk) ve boyutunu eziyordu. Seçici `.mrow em.kyeni`, yazı var(--onacc) (koyuda koyu, açıkta beyaz).
- 20 Ara: Seçili pazar düğmesi (#mkbar .on) sabit #0B0B12 yazıyla açık temada okunmuyordu → var(--onacc) (açıkta beyaz, koyuda koyu), diğer seçili düğmelerle aynı.
- 20 Ara (Çelişki + Motor ABD, onay bekliyor): Basit ana sayfa: bsPiyasa ABD/Genel'de kirilim_kurali.durum'a (SPY) bakar: normal Olumlu / acik Temkinli (yarım risk) / kapali Olumsuz (AL bekliyor); BIST/kripto ve eski veri eski QQQ/endeks yolunda. "Tüm liste" sayacı: "N AL · M İZLEME" (İZLEME 0 ise yazılmaz). Görsel tasarim/basit/spy-baslik-sayac.png.
- 20 Ara (Motor ABD bulgusu): takipte iptal kaydı k.neden varsa onu yazar ("İptal (tarih): <neden>; sonuca sayılmadı"), SPY kuralı iptali artık "stop görüldü" demez; EN karşılığı var. edc2267.
- 20 Ara (erdem onayı, Algoritma 8f93c6f ile): dtPoz pz=[w,kod,azalt60,artti]. Piyasada dip_al/dip_bekle/donus yalnız azalt60 ise, değilse "Tam pozisyon · Etkin tepe ya da dip uyarısı yok"; w<100 dip_al ama artti=false → w'ye göre tepe_azalt/tepe_dusus/bekle metni. Hisse tarafı eski davranış (yalnız piyasa sınandı). Tepe metinleri net cümle: "%70'e, 50 günlük altında %20'ye indirilir; uyarı sürerken de 20 günlük üstü + dipten %3 → tam pozisyon; dip koşulunda nakdin %50'si geri alınır" (kesin tavan değil). yeE() Türkçe -e/-ye/-a eki. Dip/tepe kartının EN çevirisi YOK (önceden de yoktu) → ayrı iş.
- 20 Ara: EN "Weekly trend aşağı" (motor wl_status "Haftalık trend aşağı." noktalı hâli çevrilmiyordu) → i18n çifti + "Yön belirsiz." / "Kademe yok.". Uzun vade "satış hızlanıyor" kartı (68ba2ba) görüntülerde uyumlu.
- 20 Ara (232 canlı kontrol, QQQ): takipteki SHORT kayıt uzun pozisyon diliyle yazılıyordu. trSt SHORT dalı: rozet SHORT AÇ / SHORT TUT, metin "Takipte açığa satış · TUT: fiyat düşerse kazanır…", bilgi satırı (kârda)/(zararda) (iki yönde). tkEt(k) yardımcısı: tkTav, generalT, birincil, gorunumler, takipRow rozetleri. rzK SHORT TUT → tut. EN çiftleri: SHORT TUT, Kırılan seviye… destek/direnç ve test ediliyor.
- 20 Ara 15:36 UTC erdem "Gerek yok": dip/tepe Tam pozisyon metin düzeltmesi (e10bb33, 1310982) yayınlanmayacak; dalda geri alındı (1ce77bb, f2e0e08), kod 1310982 içinde duruyor, istenirse revert-of-revert.
- 20 Ara denetim #19/4: dtPoz pz[4] (Algoritma d983000, ağırlıktan üretilen etiket; w<1 iken asla tam) varsa onu kullanır; 4 alanlı eski kayıtta "Tam" yalnız w>=100, dip_al+artti=false+w<100 → tepe_azalt. Etiket gerçek ağırlığı yazar (%60 yatırımda kal); tepe_dusus metni kural seviyesini (%20) söyler, dip geri alımı "don" cümlesinde. Görsel tasarim/grafik/denetim19-diptepe.png. ONAY BEKLİYOR.
- 20 Ara denetim #19/1-2 (ONAY BEKLİYOR, Portföy 6e2369a PF-HESAP birleştirildi): Basit Aldıklarım pfFiyat + kzYuz (girişe düşmez; canlı yoksa son kapanış + "⚠ son kapanış · güncel değil"; fiyat yoksa "Fiyat yok / Durum yok"); SHORT +%20 (eski +%25). Basit takip bölümü de işaretli. takipRow yz kzYuz. Sınama tests/basit_portfoy.cjs (10/10) + tests/portfoy_hesap.cjs geçti. Görseller tasarim/grafik/denetim19-basit.png, denetim19-diptepe.png. #19/3 (tick) Portföy kolunda; Tasarım ekranlarında LIVE yazan başka yol yok.
