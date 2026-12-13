> **ORGANİZASYON DEĞİŞTİ (2026-12-13, Direktör):** `kol/koordinator` dalındaki `docs/notlar/README.md` ve `docs/notlar/mudurluk-urun.md` dosyalarını oku (main'e girene kadar `git show origin/kol/koordinator:docs/notlar/README.md`). Bundan sonra yalnız README, kendi müdürlük dosyan ve bu notu oku. Bu notu ~60 satıra indir, eski kısımları `docs/notlar/arsiv/tasarim.md` dosyasına taşı ve bu kutuyu sil. Bu müdürlüğün LİDER koluysun: müdürlük dosyasını güncel ve kısa tut.

# Kol: Kullanılabilirlik ve tasarım (kol/tasarim)

## Durum (2026-12-12)
Kullanıcı "yüksek + orta öncelikliler"i onayladı; uygulandı (kol/tasarim). Ayrıca arkadaşının telefonuna
güncelleme gelmesi için sürüm güncelleme bandı eklendi. Sürüm 64 → 65.

### Yapılanlar
- Özet sadeleşti: endeks yönü → portföyde aksiyon gerekenler → en iyi 5 kurulum (3 pencere tek liste, hisse başına bir,
  puana göre, GÜNLÜK/HAFTALIK/AYLIK rozetli) → 3 haber. Piyasa yönü kartları, Makro ve Yüksek risk katlanır bölümlerde
  (açık/kapalı durumu hatırlanır). Uzun açıklama notu "ⓘ Açıklama" altında. (madde 1, 2, 9)
- İşlem / hisse / uzun vade satırlarında talimat ("Giriş bölgesinde… Stop…") artık tam genişlikte, kesilmiyor;
  kurulum türü talimatın başında. (6)
- Alt menü 6 → 5: Özet · İşlemler · Uzun vade · Portföy · Daha fazla (Haberler, Analiz, Ayarlar). Yeni haber noktası
  "Daha fazla"da da görünür. (3)
- Yazı boyutu en az 11px, alt menü 11,5px; sayfa yakınlaştırma açıldı. (7, 8)
- Ayarlar: ntfy ve GitHub bölümleri "Gelişmiş" katlanır kutuda; bildirim izni Türkçe yazılıyor. (14, 15)
- EN sözlüğüne yeni metinler + sektör adları + "20Y Tahvil" eklendi. (13, kısmi)
- Piyasa değiştirince buton hemen seçili olur ve "… yükleniyor" görünür. (4, kısmi)
- style.css'te alt menünün 4 katmanlı tanımı tek yerde toplandı. (10, kısmi)
- Sürüm güncelleme: sw.js değişince uygulama açılışın ilk 8 sn'sinde (ya da 10 dk+ arka plandan dönüşte) sormadan
  yenilenir; kullanım sırasında altta "Yeni sürüm hazır · Güncelle" bandı çıkar. Arka planda 30 dk'da bir ve her
  öne gelişte kontrol eder. Eski "summary.appver" denetimi de duruyor.

### Bekleyen işler
- (4) Piyasa geçişi hâlâ sayfayı yeniden yüklüyor; MK sabiti her yerde kullanıldığı için tam çözüm büyük bir yeniden yapılanma.
- (13) EN modu hâlâ sözlükle değiştirme; kalıcı çözüm anahtar tabanlı metinler + motordan EN alanlar.
- (10) style.css'teki diğer üst üste binen katmanlar.
- Düşük öncelikliler (5, 11, 12) uygulanmadı.
- Sahte veriyle sınandı; gerçek veriyle mobilde bakılmalı (özellikle piyasa yönü/dip-tepe kartları katlanır kutu içinde).

### ÖNEMLİ: sürüm kuralı (bütün kollar)
docs/ altında her yayında **app.js içindeki APPV ve sw.js içindeki önbellek adı (pf-vNN) birlikte** artırılmalı.
Güncelleme bandı sw.js değişince tetiklenir; değişmezse arkadaşların telefonu eski sürümde kalır.

## Güncelleme 16 (2026-12-13): H1/H2 beklenen kâr oranı, sürüm 87
erdem istedi. Trade kartında Stop/H1/H2 yanında girişe göre yüzde (stop kırmızı, hedefler yeşil). Hisse detayı Plan'da
"girişe göre %" ve "İkisi de gelirse ortalama %" (yarısı H1, yarısı H2) satırı; Giriş satırında şimdiki fiyata uzaklık.
SHORT'ta yön ters hesaplanır (kp() app.js başında). EN karşılıkları eklendi.
Portföy kolu için not: portföy kartında (app.js ~950, x.stop/x.t1/x.t2) kullanıcının kendi giriş fiyatına göre aynı yüzde
gösterilebilir; kp({side,entry:alış},seviye) kullanılabilir. O kart Portföy kolunun, dokunmadım.

## Güncelleme 15 (2026-12-13): Güvenlik önerileri (CSP + link süzgeci), sürüm 86
Güvenlik kolunun raporu (kol/guvenlik guvenlik/rapor-2026-12-13.md, bulgu 5 ve 6):
- index.html'e meta CSP: betikler yalnız siteden + satır içi tema betiği sha256 karmasıyla; bağlantılar yalnız api.github.com,
  raw.githubusercontent.com, ntfy.sh, finnhub.io, wss://ws.finnhub.io, scanner.tradingview.com, wss://stream.binance.com(:9443),
  translate.googleapis.com; object-src none, base-uri self, form-action none. Stil için 'unsafe-inline' gerekli (satır içi style).
- DİKKAT (tüm kollar): index.html'deki satır içi <script> değişirse CSP'deki sha256 karması yeniden hesaplanmalı, yoksa tema
  betiği çalışmaz. Yeni bir dış adrese bağlanan kod eklenirse connect-src'ye eklenmeli.
- Linkler: safeU() (app.js başı) yalnız http(s) adresi geçirir, diğerleri '#'. Haber, kaynak, EDGAR, şirket sitesi ve market.js linkleri.
- Sınama (Playwright, yerel): izinli adreslerin hiçbiri CSP'ye takılmadı, izinsiz adres engellendi; servis çalışanı kaydoldu;
  tema betiği çalıştı; javascript: linki '#' oldu. Canlı TradingView/Finnhub/GitHub yanıtı buradan denenemedi (ağ kapalı),
  yalnız CSP izni doğrulandı.

## Güncelleme 14 (2026-12-13): Süre sonu uzatma ve başa baş, sürüm 85
Motor ABD (kol/motor-abd a683b12) takip.py'ye "süre dolunca kârdaysa stop girişe, bitis2'ye kadar tut" kuralını ekledi.
Ekran: k.uzatildi ve açık → "SÜRE UZADI" rozeti, "Süre doldu, kârda: stop girişe çekildi (stop2), {bitis2} tarihine kadar
izleniyor" satırı, Stop seviyesi stop2, kalan süre bitis2'den. k.basabas → "BAŞA BAŞ" / "H1 + BAŞA BAŞ" rozeti ve açıklaması.
summary.json sure_sonu.metin takip kutusunda "Süre dolunca:" ve pencere açıklamasında gösteriliyor (alan yoksa görünmez).
Motor ABD'nin a683b12 değişikliğiyle birlikte yayınlanmalı; eski veride alanlar yoksa ekran eskisi gibi kalır.

## Güncelleme 13 (2026-12-13): Takip süresi işlem günü, sürüm 84
Motor ABD tutma süresini tek tanıma indirdi (engine/tutma.py: 3/10/40 işlem günü; takip özetinde sure + birim).
Takip kutusu artık sabit 7/30 takvim günü yerine S.takip[w].sure kullanıyor (yoksa SURE_IG): "N işlem günü boyunca",
satırda "gün/toplam" işlem günü olarak sayılıyor, "kalan N iş günü". Pencere açıklamasındaki "Takip 7/30 gün" metni 10/40 işlem günü oldu.
Not: bu, Motor ABD'nin takip.py değişikliğiyle birlikte yayınlanmalı (eski veride sure alanı yoksa SURE_IG'ye düşer, sorun çıkmaz).

## Güncelleme 12 (2026-12-13): Günlük/Haftalık/Aylık ne demek, sürüm 83
erdem sordu: "günlük al-sat mı yapmam lazım, hedefler günlük mü?" Ekranda netleştirildi (motor koduna göre, tahminsiz):
- Her liste sekmesinin başında katlanır "Ne kadar tutulur? En çok N işlem günü · gün içi al-sat değil" satırı (pencereNot).
  Açılınca: hangi grafikte bulunduğu (1 saatlik / 4 saatlik / günlük), sınamadaki tutma süresi (3 / 10 / 40 işlem günü),
  seviyelerin stop, 2. hedef ya da süre dolana kadar geçerli olduğu, listenin 07:41 ve 00:35'te yeniden hesaplandığı.
- Kurulum kartında "Süre ≤N iş g.", hisse detayında "Planlanan süre: en çok N işlem günü" satırı.
- Sabitler app.js'te SURE_IG / WACK / WACK_ORTAK. EN sözlüğüne karşılıkları eklendi.
- Diğer kollara not (Motor ABD / Koordinatör): tutma süreleri üç yerde farklı: sınama (kisa_sinama.py PEN) 3/10/40 işlem günü,
  Takip (takip.py SURE) –/7/30 takvim günü, swing_kural.py SURE 5/10/30. Ekranda sınamadaki süre yazıldı; tek değere
  inilirse SURE_IG güncellenmeli.

## Güncelleme 11 (2026-12-13): BIST "trend aşağı + model olumlu" uyarısı, sürüm 82
- erdem kararı ("Liste kalsın, uyarı yazılsın"; Algoritma kolu sınaması: çelişki günlerinde long ort. +0,44R, oynak).
  swingNot(): S.mkt varken swing.mod==='ayi' ve swing.durum AL/ZAYIF AL ise "Ayı rejimi: yeni long açma" yerine turuncu
  "Temkinli: … trend aşağı ama piyasa yönü modeli olumlu. Alım listesi görünür; pozisyonları küçük tut…". İkisi de olumsuzsa eski uyarı.
  Motor (swing_kural.py) değişmedi.
- APPV 82, sw.js pf-v82 (main 81 üstüne).

## Güncelleme 10 (2026-12-13): Motor-ABD notları, sürüm 78
- Fırsat rejiminde (swing.mod==='firsat') boş short listesinde "Fırsat rejimi …: bu rejimde short açılmaz, liste bilerek boş."
- Uzun vade satırındaki puan kutusu fs2 (makul fiyatlı büyüme) gösteriyor, yoksa eski fs. Sayfa altındaki ekleme/çıkarma notu
  fs2 varsa yeni kural (≥70 ekle, <40 çıkar, haftada en çok 3 rotasyon), yoksa eski kural (BIST).
- APPV 78, sw.js pf-v78.

## Güncelleme 9 (2026-12-13): Kripto başlığı BTC kuralı, sürüm 77
- erdem kararı (13.12): "BTC kuralı esas olsun". Kripto Özet başlığı ve Genel'deki Kripto satırı summary.ktrend.coin.BTC'den:
  "Olumlu (BTC kuralı: TUT)" / "Olumsuz (BTC kuralı: NAKİT)". 6 göstergeli yon2 modeli altında bilgi satırı olarak yazıyor.
  ktrend yoksa eskisi gibi yon2. modelKarar(X, salt) — salt=true yalnız modeli döner.
- BIST swing rejimi ↔ yon2: erdem "önce sınansın" dedi; Algoritma kolu sınıyor, BIST ekranı değişmedi.
- APPV 77, sw.js pf-v77.

## Güncelleme 8 (2026-12-13): Çelişki taraması bulguları (arayüz), sürüm 76
- (7) Sürüm döngüsü: veri sürümü uygulamadan YENİ ise yenilenir (sayısal karşılaştırma); yalnız arayüz yayınında eski appver artık her açılışta yeniden yükletmez.
- (4) Aynı hissede AL/ALMA: kararlar farklı kaynaklardan (günlük/haftalık/aylık kurulum, uzun vade, KEY, genel günlük görünüm). Hisse
  sayfasındaki karar kartı artık kaynağını yazıyor ve diğer kaynaklarda farklı karar varsa "Başka zaman ufkunda farklı görünüm"
  altında rozetleriyle listeliyor (gorunumler()). Hangi kaynağın üstün olduğuna arayüz karar vermiyor.
- (3) Genel sekmesi: pazar satırları da modelKarar() kullanıyor (ABD/BIST/Kripto aynı başlık); Genel'de ayrı ABD trend kartı kaldırıldı.
- (6) EN sınama kartı: varlık türü ve süre veriden (T.varlik, T.sure) çevriliyor; "US stocks / 40 days" sabiti kalktı.
- Küçük: model ayrışma cümlesi pazara göre (ABD: oynaklık ve kredi farkı; BIST: TCMB faizi, kur, genişlik; Kripto: ABD faizi, dolar endeksi, Nasdaq).
  Swing rejimi satırındaki "Piyasa yönü: AL" → "Piyasa yönü modeli: Olumlu".
- Kararı erdem'e bırakılanlar (iki kolun kuralı çelişiyor, Koordinatöre yazıldı): Kripto başlığı (yon2 modeli) ↔ BTC 50 gün kapısı;
  BIST swing rejimi "ayı" (endeks 200 gün altı) ↔ yon2 "Olumlu"; ABD "fırsat rejimi, short yok" ↔ short listesi.
- APPV 76, sw.js pf-v76.

## Güncelleme 7 (2026-12-13): Piyasa başlığı ile model çelişkisi, sürüm 75
- Neden (arayüz): Özet'teki "Piyasa: …" yalnız endeksin 50/200 günlük ortalamaya göre konumuydu (summary.regime). "Piyasa yönü ve
  modeller"deki kart ise çok göstergeli model (BIST/kripto: yon2.rozet = endeks trendi + TCMB faizi + dolar bazında trend + kur +
  banka endeksi + EEM + oynaklık + genişlik; ABD: yon.varliklar[0].sinyal). Güncelleme 3'te ikisine de aynı kelimeleri
  (Olumlu/Olumsuz) verdiğim için çelişki gibi göründü. Motor doğru çalışıyor, motor koluna iş yok.
- Düzeltme: Özet başlığı artık modelin kararı (modelKarar()); model yoksa trend. Endeks trendi altta olgu olarak yazılıyor
  ("Endeks trendi aşağı: …"), ikisi ayrışırsa nedenini tek cümleyle söylüyor. Genel sekmesindeki piyasa satırları "Trend yukarı/zayıflıyor/aşağı".
- APPV 75, sw.js pf-v75.

## Güncelleme 6 (2026-12-13): "Daha fazla" kaldırıldı, sürüm 74
- erdem'in isteği: alt menü yeniden 6 sekme: Özet · İşlemler · Uzun vade · Portföy · Analiz · Haberler. Ayarlar sağ üstteki ⚙ ile.
- moreHTML/MOREV kodda duruyor ama menüde yok; kayıtlı görünüm "more" ise açılışta Özet'e döner.
- Dar ekranda (≤380px, iPhone SE) etiketler 10,5px ve tek satır. APPV 73 → 74, sw.js pf-v74.

## Güncelleme 5 (2026-12-13): Hisse sayfasında sekmeler her zaman, sürüm 69
- Neden yoktu: (1) Kurulum satırından (Özet "En iyi kurulumlar", İşlemler) açılan sayfa (openTrade) hiç sekme kullanmıyordu,
  düz kart + bölümler gösteriyordu; Özet sadeleşince çoğu dokunma buraya gittiği için sekmeler hiç görünmez oldu. Şirket tanıtımı
  da bu yolda hiç çağrılmıyordu. (2) dtabs() yalnız içeriği olan sekmeleri, en az 2 tane varsa gösteriyordu. (3) Analiz listesinde
  olmayan hissede yalnız düz yazı vardı. ABD/BIST/Kripto aynı kodu kullanıyor, üçünde de aynı sorun.
- Düzeltme: Şirket · Plan · Temel · Teknik · Analist · Haberler sekmeleri her hissede, her yoldan; veri yoksa sekmede
  "… verisi yok" (yüklenirken "yükleniyor…"). Sekme çubuğu karar kartının hemen altında (ilk ekranda); grafik yalnız Plan ve
  Teknik sekmesinde görünür. Portföye ekle / Üstüne çiz tek satırda. Grafik yüksekliği 420 → 330.
- openTrade artık t/<hisse>.json gelince profHTML + sections ile sekmeli çizer (curD grafik verisi korunur, prof ve news eklenir).
- Profil koluna: şirket tanıtımının içeriğine dokunmadım; yalnız kurulumdan açılan sayfada da profHTML çağrılıyor.
- Koordinatöre: APPV 69, sw.js pf-v69.

## Güncelleme 4 (2026-12-13): Kripto trend kuralı ekranda (kol/kripto-algoritma verisiyle)
- Özet (Kripto): "Kripto trend kuralı" kartı, summary.ktrend'den BTC/ETH satırı (TUT mavi / NAKİT gri rozet, 50 gün ort. uzaklığı),
  kural cümlesi ve sınama özeti. Rejim kapalıysa "BTC rejimi olumsuz… Riskli sekmesinde →" bağlantısı.
- Satırlarda "50G ↑/↓" etiketi (rows[].trend50; kurulum satırında listedeki karşılığından okunur). Riskli satırlarda da görünür.
- Rejim kapalıyken boş Long listesi ve boş "En iyi kurulumlar" yerine açıklama + "Riskli sekmesinde gör" düğmesi.
- ktrend yoksa (ABD, BIST, Genel ya da eski veri) hiçbir şey görünmez. APPV 67 aynı kaldı (henüz main'e girmedi).

## Güncelleme 3 (2026-12-12): Sade al/sat uyarıları, sürüm 67
- Bütün uyarılar 6 rozete indi (app.js rzK/rz): AL (yeşil dolu) · BEKLE (turuncu) · ALMA (gri) · TUT (mavi, portföy)
  · KÂR AL (yeşil çerçeve) · SAT/STOP (kırmızı dolu); short kurulumlarda SHORT (kırmızı çerçeve). Ayrıntı rozetin altındaki
  cümlede kalıyor. Motor metinleri değişmedi; eşleme arayüzde (AL (yakın), TETİKLENDİ, KAÇTI, UZAK DUR, SAT / ALMA vb. hepsi eşlenir).
  Yeni bir aksiyon metni eklenirse rzK'ya bakın, eşleşmezse BEKLE gösterilir.
- Hisse sayfası: tek karar rozeti. Zaman dilimi satırı artık AL/ALMA değil "… grafik: görünüm olumlu/olumsuz/belirsiz".
- Sınıf etiketleri (ZAYIF / BEKLE, TEKNİK OLUMLU…) karar gibi okunmasın diye "trend zayıf / trend olumlu / alım bölgesi yakın / yön belirsiz".
- Piyasa yönü: "LONG ağırlık / TEMKİNLİ / SHORT ağırlık" ve yön modelleri AL/ZAYIF AL/TUT/SAT → Olumlu / Olumlu (zayıf) / Temkinli / Olumsuz.
- Grafik varsayılan sade: SMA200, Giriş/Tetik/Stop/H1/H2/A1/formasyon hedefi çizgileri, son işaret, hacim. "Detaylı" düğmesi
  (chartDet) EMA/SMA50, RSI, MACD, tüm seviye ve işaretleri geri getirir. Analiz (çizim) sayfası değişmedi.
- Takip kayıtlarının durum etiketleri (GİRİŞ BEKLİYOR, HEDEF 1 ✓…) karar değil kayıt olduğu için aynen bırakıldı.
- Koordinatöre: kol/portfoy da APPV 66 kullanıyor; bu dal 67. Birleştirirken en yüksek sürümü ve sw.js pf-vNN eşini koruyun.
- Motor kollarına: engine/all_stocks.py ve app_build.py aksiyon metinlerinin başına göre sıralama yapıyor (SHORT/SAT, BEKLE/DİKKAT/ALMA, KÂR);
  arayüz eşlemesi bunu etkilemez.

## Güncelleme 2 (2026-12-12): TradingView / Midas havası, sürüm 66
- Gömülü yazı tipleri (Manrope, Bricolage, JetBrains Mono) kaldırıldı; docs/fonts silindi. Yerine TradingView'in kullandığı
  sistem yazı tipi yığını: iPhone'da SF Pro, Android'de Roboto (--ui değişkeni). Sayılar eşit genişlikte (tabular), mono değil.
- Renkler TradingView dili: vurgu mavi #2962FF (eski mor yerine), yükseliş #22AB94 / #089981, düşüş #F23645,
  koyu tema #0B0D12 zemin + #1E222D panel + #2A2E39 çizgi; açık tema beyaz kart + #F0F3FA.
- Bölüm başlıkları büyük harf yerine Midas gibi sade, kalın, cümle düzeni. Fiyatlar daha büyük ve kalın.
- Değişiklik çoğunlukla style.css'te. app.js'te yalnız: grafik fontFamily (2 yer), mum renkleri (#2FD6A3→#22AB94, #FF5D7C→#F23645),
  APPV 65→66. status.js: G/R_ renkleri. sw.js: pf-v66, font dosyaları önbellek listesinden çıktı. index.html/manifest: theme-color.
- Portföy koluna not: app.js'e dokunuşum yukarıdaki küçük satırlar; çakışırsa APPV'yi en yüksek sürümde tutun ve sw.js ile eşleyin.
- Logo (mark/full png) değişmedi; mavi vurguyla uyumu kullanıcıya soruldu.

## İlk inceleme: sorun listesi ve öneriler
Öncelik: Y = yüksek, O = orta, D = düşük

### Akış ve sekmeler
1. (Y) Özet sayfası çok uzun: piyasa seçici, endeks yönü, piyasa yönü/dip-tepe/yön2/momentum kartları, 4 haber, 6 makro, 9 kurulum, riskli liste, not. Gerçek veriyle 4–6 ekran boyu kaydırma.
   Öneri: Özet = "bugün ne yapmalıyım" ekranı. Sıra: endeks yönü → portföyümde aksiyon gerekenler → en iyi 3 kurulum → 3 haber. Makro ve yön kartları tek satırlık katlanır kutulara.
2. (Y) "En iyi long kurulumlar" pencere etiketi taşımıyor (günlük/haftalık/aylık ayırt edilemiyor), puana göre sıralı değil, aynı hisse birden çok kez çıkabiliyor.
   Öneri: tek liste, puana göre sırala, hisse başına bir satır, satırda GÜNLÜK/HAFTALIK/AYLIK rozeti.
3. (O) Alt menüde 6 sekme + üstte 4'lü piyasa seçici + İşlemler'de 4 alt sekme + 3–4'lü Long/Short/ETF/Takip = 4 kat gezinme.
   Öneri: alt menüyü 5'e indir (Özet · İşlemler · Uzun vade · Portföy · Daha fazla[Analiz, Haberler, Ayarlar]) ya da Haberler'i Özet'e bağla.
4. (O) Piyasa değiştirme (ABD/Kripto/BIST/Genel) sayfayı baştan yüklüyor; her geçişte beyaz/boş an.
5. (D) "Analiz" sekmesi (çizim) ile hisse sayfasındaki "Analiz sayfasında aç" adlandırması belirsiz. Öneri: sekme adı "Çizim".

### Okunabilirlik
6. (Y) İşlem satırında en önemli talimat ("Giriş bölgesinde… Stop…") dar sütunda 2 satıra kesiliyor ("Giriş…"). Kullanıcı ne yapacağını satırda okuyamıyor.
   Öneri: aksiyon + kısa talimat satırın tam genişliğinde; teknik tür (Bayrak kırılımı vb.) küçük etiket.
7. (O) Küçük yazılar: alt menü 10px, etiketler 9,5px, alt başlıklar 10,5–11,5px. Öneri: en az 11px, alt menü 11–12px.
8. (O) Sayfa yakınlaştırma kapalı (user-scalable=no). Erişilebilirlik sorunu; öneri: açmak (grafik kendi yakınlaştırmasını korur).
9. (D) Her listenin altında uzun açıklama notu tekrarlanıyor. Öneri: "?" ile açılan tek bir açıklama.

### Tema
10. (O) style.css'te üst üste eklenmiş düzeltme katmanları var (ör. alt menü yazı boyutu iki kez tanımlı, renkler hem gold hem mor). Görünüm tutarlı ama bakım zor. Öneri: tek değişken setinde toplamak (görünüm değişmeden).
11. (D) Açık temada arama kutusu bej, kartlar beyaz: ton uyumsuz.
12. (D) Ayarlar'da tema butonlarından "Sistem" diğerleriyle aynı biçimde değil.

### TR / EN
13. (Y) İngilizce mod, ekrana basılan Türkçe metni sözlükle parça parça değiştiriyor. Sonuç karışık: haber başlıkları, sektör ("Teknoloji"), formasyon adları ("Çapalı VWAP geri çekilme", "Destekten dönüş"), "20Y Tahvil" Türkçe kalıyor; "ve→and", "var→yes" gibi kelime değişimleri cümleleri bozabiliyor.
    Öneri: kısa vadede eksik terimleri sözlüğe ekle; orta vadede arayüz metinlerini anahtar tabanlı (t('key')) yap. Motor metinleri (formasyon/haber) için motor kollarından EN alan iste.
14. (D) Türkçe modda ayarlarda "İzin: denied" gibi İngilizce ham değer görünüyor.

### Ayarlar
15. (O) Ayarlar'da tema/dil gibi gündelik seçeneklerle GitHub anahtarı, ntfy, "Analizi başlat" gibi geliştirici işleri aynı sayfada. Öneri: "Gelişmiş" katlanır bölümü.

## Diğer kollara notlar
- Motor kolları: formasyon/kurulum türü ve "why" metinleri için İngilizce karşılık alanı (ör. type_en, why_en) gelirse EN mod düzgün olur. app_build.py'ye dokunmadım.
- Koordinatör: docs/market.js index.html'de yüklenmiyor; ölü dosya gibi görünüyor, sahibi teyit etsin.
