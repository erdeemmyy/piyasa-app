# Sürüm notları

Her yayının bir numarası ve adı var. Uygulamada Ayarlar'ın en altındaki "Uygulamayı güncelle" düğmesinde görünür.
Yatırım tavsiyesi değildir.












## 281 · Sade AL Kartı (30 Ara 2026, erdem onayı "Bir de 34 ü yayınla", "Yayınla")
- issue #34 (ChatGPT, deney/chatgpt-sade-al-karti 550a4678; ChatGPT denetim kolu baktı): Bugünün AL'ları ve İzleme kartları mobilde sade: ilk AL → son fiyat, AL'dan beri %, stop, H1, H2; fiyat zamanı ve eski fiyat uyarısı, kişisel pozisyon getirisi, satış uyarıları, detay açma korunur. İzleme'de ilk AL tarihine göre gün seçici (liste içinde, yeni sekme değil). Karar gerekçesi, günlük % ve puan kartta değil ayrıntıda.
- Telefon düzeltmesi (Tasarım 787180a2, görsel kontrolde bulundu): gün seçicide yatay kaydırma artık pencere değiştirmiyor; "AL fiyatının altında" kesilmeyen, görünür kırmızı satır.
- Sinyal, takip defteri ve işlem kuralları değişmedi.
## 280 · Venu Çanağı (30 Ara 2026, erdem onayı "Yayınla" — yeni çanak çizimleri)
- Teknik analiz (claude/project-thread-bqrvor 28e635db, 703b5f8e, 6a996dee, de662a0f, c8feeb1f; yalnız engine/ts_formasyon.py): kırılmamış fincan ve zirveye yakın dar bant; geniş, simetrik yuvarlak yay mumların altından, ince yeşil direnç, sert düşen kulp elenir, bozuk haftalık çizimler (MSFT, FANG) çizilmez; yay rengi koyu temada da görünür.
- Tasarım 71c211e3 (varsayılan çizim sırası: kırılmamış dar bant / bayrak / fincan eski kırılımların önünde) + 2aaed14e (fincan dolgusu, seçili çanakta zaman ve fiyat ekseni çanağa açılır, sabit çizgiler motorun kalınlığında).
- Yalnız çizim; AL-SAT kuralı değişmedi. Çizimler bir sonraki analizden sonra görünür.

## 279 · Saat Onarımı (30 Ara 2026, 276 paketinin acil düzeltmesi)
- 276'daki alBy() seans içinde canlı fiyat saatini yazarken tanımsız hm() çağırıyordu: kripto 2 hafta/2 ay/Riskli sayfaları (7/24 açık) ve ABD/BIST seans içinde İşlemler sayfası JS hatasıyla açılmıyordu (görsel kontrol: "Can't find variable: hm"). Saat artık doğrudan biçimleniyor.

## 278 · Rozet Düzeni (30 Ara 2026, 276-277 paketinin düzeltmesi, Genel Müdür)
- Tasarım 4b3167f2 (yalnız style.css): işlem satırlarında etiketler (eski kural, LONG, Takip: AL) dar ekranda alt satıra iner; AL rozeti ve fiyatın altına girmez. Canlı ölçüm (277): 2 haftada 29 satırın 28'inde çakışma vardı.

## 277 · Sağlam Tarama (30 Ara 2026, erdem onayı "Baktığı aralıklara bakarak haftalık ya da aylığa ekle", "Yayınla o zaman")
- Motor ABD 7c8f049f + 210173b7: engine/saglam_tarama.py (+4 test), app_build summary.saglam_tarama. Güçlü (126 g göreli güç üst %20), dar bant (5 mum ≤2,5 ATR, 52 h zirvenin %90'ı üstü), EMA20>EMA50, bantta azalan hacim, ADR %3-7. Günlük mum → 2 haftalık, haftalık/aylık mum → 2 aylık; vade başına en çok 8.
- Ekran (Tasarım dd9e3461 + b4beb28b): İşlemler 2 hafta / 2 ay sayfalarında "Sağlam oluşum · sınanmadı" bölümü (yeni sekme yok); günlük, haftalık, aylık mumda bulunduğu ve 'bugün / bu hafta / bu ay kırdı' durumu.
- Sınandı (Motor ABD Sınama 60), al-sat kuralı olarak mevcuttan zayıf: ekranda "bilgi · sınandı, mevcut AL kuralından zayıf", AL değil; takip, AL listesi, sanal hesap, sayım ve sinyal üretimi değişmez. Veri bu geceki analizden sonra görünür.

## 276 · İlk AL Günü (30 Ara 2026, erdem onayı "32 yi ekle ama uygulamaya", "Yayınla o zaman")
- İşlemler AL listesi ilk AL gününe göre (issue #32, Tasarım efb6b896): her vadede "Bugünün AL'ları" yalnız o pazarın son seansında ilk kez AL olanlar (seans tarihi yazılı); önceki günlerin açık AL'ları "İzleme"de gün gün, en yeni üstte, açılır/kapanır.
- Her satırda ilk AL günü, AL fiyatı → son fiyat, "AL'dan beri %" (kişisel hesap kârı değil), fiyat zamanı; AL fiyatının altındaysa uyarı; sektör satırda etiket.
- Kapanan kayıtların tekil satırları ("Listeden çıkanlar") kalktı; yalnız ilk AL günü ve vade bazında toplu sonuç: 1. ya da 2. hedefe ulaşan isabet, H2 sayısı ayrı; sonucu bilinmeyen sayılmaz. Bugün kapanan bir gün SAT satırıyla görünür.
- Sinyal, portföy, çıkış kuralları değişmedi. Yalnız arayüz.

## 275 · Agresif 54 (27 Ara 2026, erdem onayı "Ekle ekle")
- Agresif portföy 48 → 54 hisse: geniş taramadan HNGE ve HTFL %2, CBLL, ALMR, LIFE, PTRN %1 (elle seçildi, sınanmadı). Birer puan inen: XENE NAMS HALO DCTH BLLN STRL POWL VST. Tema–Agresif benzerlik notu 0,90 (Agresif portföy kolu 8d65754 + 9813199). Fiyat hatası düzeltmesi (066ac56) onay bekliyor, dahil değil. Liste sonraki analizle görünür.

## 274 · Agresif 48 (27 Ara 2026, yalnız motor, erdem onayı "Yapılsın")
- Agresif portföy 40 → 48 hisse, 10 bölüm (yeni: Yapay zekâ uygulamaları). Giren: GH, GMAB, PLTR, SNOW, SHOP, DASH, TWST, BLLN; MU 5 → 3 pay, 15 hisse birer puan indi, çıkan yok. Başlangıç fiyatı 24 Ara; en az tutar ~25.010 $ (Agresif portföy kolu d53d771). Sonraki analizle görünür.

## 273 · Dinamik VIX (27 Ara 2026, erdem onayı "Yayinla … dinamik vix i" + "Düzeltilsin")
- Özet > Göstergeler ve Fed takvimi kartında Dinamik VIX (yalnız bilgi): özet satırında yüksek/normal, kart açılınca 20 seansta S&P 500'ün %5 düşme olasılığı ve sınama. AL-SAT ve pozisyon ağırlığı etkilenmez; yalnız ABD (Algoritma 40ff6b5, engine/dinamik_vix.py, yon.py dvix).
- Dip göstergeleri kartının açıklaması gece sınamasına göre düzeltildi: piyasa genişliği ve put/call işaretleri eskisinden zayıf anlatılıyor, "yalnız bilgi içindir" (Algoritma fb9ae8a, app.js + engine/dip.py). Kural ve sinyal aynı.

## 272 · Temiz Açılış (27 Ara 2026, erdem onayı "Yayinla çözdüğün sorunları")
- Hisse/işlem sayfası: geç gelen veri artık sonradan açılan başka sayfanın grafiğine yazılmıyor (ChatGPT #3, Tasarım 9cfb724 + 2571e47, test tests/acilis_sirasi.cjs).
- S&P 500 dip/tepe kartı notu güncel sınamayla: 20 günde dip sinyalinin %38'i doğru (rastgele %7), tepe uyarısı 2014'ten beri rastgeleden iyi değil (Algoritma d1eab44).
- Büyüme Radarı: SEC verisi gelmeyen gün liste silinmiyor, ölçülemeyen hisse yerini koruyor, veri yokluğu ile gerçek çıkış ayrı (Uzun vade 331bbef, ChatGPT denetimi temiz; ekran değişmedi).
- PR testleri engine/ altındaki tüm pytest dosyalarını ve tests/*.py'yi kendiliğinden çalıştırıyor (ChatGPT #1).

## 271 · Kalkan Hisse (26 Ara 2026, yalnız motor)
- Takip: 5 takvim gününden uzun süredir fiyat gelmeyen (işlemden kalkmış/birleşmiş) hissenin açık kaydı son bilinen fiyattan kapanır, sebebi yazılır (IRDM: Rocket Lab satın alması, ≈0R). Motor ABD f30f62a.

## 270 · Açılan Satır (26 Ara 2026)
- Hata düzeltmesi (erdem: "trade kısmında hisselere basınca hisse gelmiyor"): İşlemler'de bugünkü listede olmayan takip satırları da açılıyor; grafik dosyası yoksa günlük mumlarla (Tasarım 9cb3e9e).

## 269 · Yalnız Ok (26 Ara 2026, yalnız motor)
- Detaylı grafikte trend çizgisi teması artık yazısız ok; son mumdaki "Çizgi teması" yazısı sağ kenarda kesiliyordu (Teknik analiz 60d957e).

## 268 · Sabit Sürüm (26 Ara 2026, yalnız iş akışı)
- Fiyat iş akışları (fiyat, fiyat-seans, fiyat-gece, fiyat-bist) paketleri engine/requirements.txt ile aynı sabit sürümlerle kuruyor: yfinance 1.9.0, pandas 3.1.2, requests 2.34.2 (Güvenlik bulgusu).

## 267 · Sektör Etiketi (26 Ara 2026)
- Sektörü boş gelen ABD hisselerine yalnız gösterim için sektör etiketi (wl_list.SECTOR_EK, 78 hissenin 70'i; MIR Sanayi gibi). İşlem/uzun vade seçimi ve sektör sınırı eski anahtarla, değişmedi; takip defterinde boş sektörler bir kez dolar (Motor ABD 16d860d/f3c5d14, yalnız sektör satırları alındı). Yeni sektör adlarının İngilizcesi (Tasarım 90aca88). Etiketler sonraki analizle görünür.

## 266 · Gizli Çizgi (25 Ara 2026, yalnız motor)
- Teknik analiz: "Çizgi altı" stop seviyesi motordan kaldırıldı; Detaylı açılınca fazladan kırmızı kesik çizgi çıkmayacak. Ok ve metin aynı (Teknik analiz a6ef020).

## 265 · Diğer Sonda (25 Ara 2026)
- İşlemler: sektörü bilinmeyen sağlam AL'lar artık "Diğer" başlığıyla en sonda; öteki sektör grupları hacim sırasıyla (Tasarım f4eec01).

## 264 · Sektöre Göre AL (26 Ara 2026)
- erdem: "trade de sektörlere göre ayır ... çok doldurma", "Sektör başı 2 al değil senin iyi seçtiklerini sektörüne göre sınıflandır". İşlemler'in açık bölümündeki hacimli AL'lar sektör başlıkları altında gruplu; sektör sınırı yok, toplam en çok 12, seçim ölçütü ve AL-SAT kuralı aynı. (Tasarım 359c7dc, 44e9e4d)

## 263 · Şirket İlişkileri (26 Ara 2026)
erdem: "Yayınla her şeyi" (ilişki ağı görüntüsü sorulduktan sonra), "trade de al da 40 tane hisse var ... hacimli olanları seç", "Özetteki makro ... piyasa olumsuzun altında".
- Özet'teki Piyasa kartına 3. bölme "Şirket ilişkileri" (yalnız ABD/Genel): şirketler arası ilişki ağı, şirkete dokununca bağlantıları ve SEC kaynakları (docs/iliski.json). (Tasarım c8650d7)
- İşlemler 2 hafta / 2 ay / Riskli: açıkta yalnız hacimli AL'lar (kırılım günü hacmi ≥1,3× ve fiyat girişin üstünde, hacme göre, en çok 12); kalanlar "Diğer N AL · takip sürüyor" katlısında. AL-SAT kuralı değişmedi. Takip kaydına kırılım günü hacim katı (hacim_kat) eklendi; eski kayıtlar ilk analizde doldurulur. (Tasarım c8650d7, 1ce7133; Motor ABD fa45abe)
- Özet'te Makro bölümü piyasa yönü kartının hemen altında. (Tasarım c8650d7)

## 262 · Net Etiket (25 Ara 2026)
erdem onayı: 25 Ara 00:04 TR "Yayınla her şeyi" (Genel Müdür'ün sorduğu açık yayınlar).
- İşlemlerde yalnız AL / BEKLE / SAT: takipteki AL stop, hedef ya da süre sonuna kadar AL kalır; bugün çıkan SAT görünür; İZLEME → BEKLE; TUT yalnız portföyde (Varlıklarım). AL-SAT kuralı değişmedi. (Tasarım 1295e88)
- Riskli sekmesi kısaldı: her pencerede en yeni 5 AL açık, kalanı katlı. (Tasarım 850ef3a)
- Teknik analiz yeni çizimleri: ikili/üçlü dip-tepe ve boğa flaması (yalnız çizim), "Alım fırsatı" yazıları sınamaya göre düzeltildi, İngilizce metinler. Çizimler analizden sonra görünür. (Teknik analiz 13e3ad3, Tasarım f3e56fe)
- Opsiyon kartlarına iki bilgi satırı: 3 aylık destek/direnç ve çıkış planı (bilgi, kural değişmedi). (Opsiyon 7eb6164)

## 261 · Sade Özet (25 Ara 2026)
- erdem: "En iyi kurunmlar yüksek risk getiri özetten tamamen çıksın". Özet'ten "En iyi kurulumlar" ve "Yüksek risk / yüksek getiri" kalktı. Kurulumlar zaten İşlemler > 2 hafta / 2 ay'da; riskli listenin başka yerde olmayan hisseleri kaybolmasın diye İşlemler > Riskli altına katlanır "Kurulumu olmayan riskli hisseler" bölümü. Yeni sekme yok; Basit görünüm aynı. (Tasarım e6db4d9)

## 260 · Beş Dakika (25 Ara 2026)
erdem onayı: 25 Ara 22:43 TR "6-7 yi geç diğerleri yayınla" (Genel Müdür listesinin 1-5. maddeleri).
- Fiyat botu: ABD seansı boyunca tek iş açık kalır, 5 dakikada bir fiyat yazar (.github/workflows/fiyat-seans.yml; zamanlanmış */5 işler gerçekte 35-55 dk'da bir çalışıyordu). fiyat.yml seans saatleri dışına çekildi. Kripto 7/24: BTC-USD artık eski "resmi kapanışta" kalmaz; kripto fiyat dosyası 144/726 yerine 726/726 (BTC'de kesiliyordu). (engine/fiyat.py, Motor ABD dosyası, Koordinatör yaması)
- Üst rozet gerçek fiyat yaşını yazar: "● 3 dk önce" (yeşil), 7-30 dk sarı, sonra "seans kapalı"/"canlı kapalı"; nabızda "~5 dk gecikmeli" kalktı. (Tasarım edb7f9d)
- Uzun vade Agresif: +SNDA (Sonida Senior Living, küçük), LEGN tahmini rakip onayıyla düşürüldü. (Uzun vade 75848a7)
- Açığa satış düşüş uyarısı: FINRA raporunda açığa satılan pay %20'yi geçen ABD hissesinin sayfasında Plan altında uyarı (yalnız bilgi, AL-SAT ve puan aynı); haber etiketi artık kelime parçasına bakmıyor. (claude/project-thread-hencpc d93c5a7 + aciga-kanca.patch)
- BIST dip/tepe uyarısı metni: her uyarı bir kez sayılır (dip 14 uyarının 6'sı artıda, ort. +%1,8; tepe 17'nin 5'i, −%2,5), "şanstan ayrılmıyor" notu; kural aynı. (claude/project-thread-kbpc8i 6a0c9a4)
- Portföy ekranı: "Tema ve Agresif birlikte inip çıkıyor" notu (günlük benzerlik 0,89, ortak hisse sayısı). (Agresif portföy 9f6eb13)

## 259 · Taze Fiyat (24 Ara 2026)
- 258 düzeltmesi: Piyasa nabzı 20 dakikadan eski fiyatı canlı saymaz, analiz değerini gösterir (fiyat dosyasında BTC-USD 22 Ara damgalı kalmıştı, çip +%6,67 gösteriyordu). (Tasarım cc5b89e)

## 258 · Canlı Nabız (24 Ara 2026)
- erdem: "Piyasa nabzı kısmını yeşil ve kırmızı yapar mısın bir de piyasa nabzı ve spy canlı hareket etsin seansta". Nabız bölmesi ve büyük fiyat seçili dönemde yükselişte yeşil, düşüşte kırmızı. Seans açıkken SPY fiyatı, yüzdesi, çizginin ucu ve QQQ/GLD/BTC çipleri uygulamanın mevcut canlı fiyat yoluyla güncellenir (yeni dış adres yok); fiyatın altında "fiyat saati HH:MM · ~5 dk gecikmeli" ya da Finnhub anahtarı varsa "canlı · HH:MM", seans kapalıyken "seans kapalı · son kapanış". Yükselen/düşen sayısı son kapanıştan. (Tasarım 553d1f8)

## 257 · Çelişkisiz Nabız (24 Ara 2026)
- 256 düzeltmesi: Piyasa nabzı kartında "Piyasa: Olumlu" yerine "AL kuralı: AL var · tam risk / AL var · 2 ayda yarım risk / yeni AL yok" (yalnız ABD/Genel). Üstteki "Piyasa:" kartı yön modelidir; iki kart artık zıt söylemiyor. (Tasarım 2cd9415)

## 256 · Piyasa Nabzı (24 Ara 2026)
- erdem: "Piyasa nabzı ve sektör ısı haritası eklensin" (24 Ara 12:43 TR). Özet'te "Piyasa:" kartının altında tek kart, iki bölme yana kaydırılır: Piyasa nabzı (endeks çizgisi 1G/1H/1A/1Y, yükselen/düşen çubuğu, yan çipler) ve Sektör ısı haritası (kutu = hisse sayısı, renk = ortalama günlük değişim; küçük sektörler tek kutuda, kutuya dokununca ayrıntı). Yalnız gerçek veri; veri yoksa yazar. Basit görünümde yok. (Tasarım fd7eed1)

## 255 · Tek SPY Cümlesi (24 Ara 2026)
- ABD 'Piyasa rejimi' satırı ve 2 hafta / 2 ay notu artık listelerin kullandığı SPY 200/50 kuralından yazılır (normal / AL var, 2 aylıkta yarım risk / yeni AL yok); piyasa yön modeli yalnız bilgi satırı. AL-SAT davranışı değişmedi. EN karşılıkları eklendi. (Motor ABD ea8d619 engine/swing_kural.py, Tasarım 0b9c1af; Çelişki bulgusu)
- Uzun vade Yüksek potansiyel (Agresif) listesine ANGX (Angel Studios, küçük şirket) eklendi. (Uzun vade 263aab3, günlük tarama 24 Ara)
- erdem onayı: 24 Ara 11:38 TR "Yayınla".

## 254 · Portföy Sekmeleri (24 Ara 2026)
- erdem'in isteği ("Agresif ve tema portföyü sekmeler şeklinde yap çok uzun olmuş"): Portföy ekranının üstünde Agresif | Tema sekmeleri; dokunarak ya da sağa-sola kaydırarak geçilir, seçim hatırlanır. Para önerisi iki sekmede ortak ve katlı; Tema bölümleri, karar takvimi, son değişiklikler ve notlar katlı. Bilgi silinmedi, alt menü değişmedi. Sayfa boyu her şey kapalıyken 11.500 px → ~1.470 / 1.340 px. (Agresif portföy kolu aaa68a3, 521a82b; Tasarım dosyaları app.js, style.css)

## 253 · Doğru En Az Tutar (24 Ara 2026)
- 252 düzeltmesi: ağırlıklı portföyde en az para hesabında artan para hedefin +%20'sini aşan hisseye gitmez; Tema'nın en az tutarı iki katına sıçramaz (canlıda 22.750 $ görünüyordu, doğrusu ~11.410 $). (Portföy aracı dosyası docs/portfoy-araci.js, Agresif portföy kolu e186c28)
- 200 günlük fiyat geçmişi olmayan hisse BEKLE yerine VERİ YOK yazar; alım listesi başlıkları "Tam adetle / Kesirli adetle alım listesi". (e9c483c)

## 252 · En Az Para Tablosu (23 Ara 2026)
- Portföy sekmesi: Agresif listeye gen çalışmaları, fiziksel yapay zekâ ve uzaydan 7 küçük şirket eklendi (40 hisse). Agresif ve Tema için en az parayla hangi hisseden kaç adet/ne kadar alınır tablosu (tam ve kesirli adet; tutarlar + artan nakit = toplam, cent cent). Etiketler sınanmamış (Agresif portföy 914d840; erdem "Yayınlayabilirsin").

## 251 · Kâr Zinciri (23 Ara 2026)
- Portföy sekmesi: kâr zinciri (trade kârı %50 Tema, %30 altın-gümüş, %20 Agresif; Agresif toplamın %20'sini geçince fazlası uzun vade/altına; uzun vade kârı içeride kalır; yüzdeler başlangıç önerisi, sınama sonucu ekranda) ve şirket incelemesiyle 33 hisselik Agresif liste (MU POWL GKOS TER OUST girdi, SYM ABCL UUUU çıktı) (Agresif portföy 7c89c0e; erdem "Olur").
- BIST/kriptoda alt menüde Portföy düğmesi gizli; ☰ listesi başlığı "Menü" (Tasarım 5c1167c).
- Tema portföyü SYM metni düzeltildi (10-K: 22,3 milyar $ sipariş defteri, gelirin %87'si Walmart) (909b272).

## 250 · Portföy Sekmesi (23 Ara 2026)
- Alt menü: Özet · İşlemler · Uzun vade · Portföy (yeni: Agresif portföy + Tema portföyü; alım etiketleri, "Yarının işleri" bölümü, nakit ve tutar önerisi; yalnız ABD/Genel) · Varlıklarım (eski Portföy). "Daha fazla" yerine sol üstte ☰ ile soldan açılan liste (Para planı, Grafik ve çizim, Kılavuz, Haberler, Ayarlar). Uzun vade'deki "Portföy" bölümü "Ana liste" adını aldı. Portföy sekmesindeki etiket değişimi bildirim olarak gelir. Etiketler sınanmamış (Tasarım 8db6bf1 + Agresif portföy a73e379; erdem onayı 23 Ara).

## 249 · Doğru Bilanço (23 Ara 2026, yalnız motor)
- SEC bilanço verisi düzeltmesi (Motor ABD 9e7508c..da87450e, yalnız sec_fund.py): bölünmeden sonra hisse sayısı doğru (SITM, SNDK), yıllardır güncellenmemiş hisse sayısı yerine seyreltilmiş ortalama (CMCSA, NKE, VICR), güncel borç/yatırım etiketleri (GM, SO, WMB), eski bilanço kalemi yalnız güncel alternatif yoksa düşer. CAPV 4: ilk gece bütün SEC kayıtları yenilenir. Ölçülen etki: 40 hissede temel puan 1 puandan fazla değişir.
- Uzun vade günlük tarama 23 Ara: HOS (Hornbeck Offshore, küçük şirket) eklendi; AXTI tahmini Çin misilleme riskiyle düşürüldü (Uzun vade 9b73d82). Tahminler sınanmamış.
- erdem "Yayınla" (23 Ara 16:45 TR); 248 likidite kuralı ve sınama işleri bu sürümde yok.

## 248 · Hacimli Hisseler (22 Ara 2026, yalnız motor)
- GERİ ALINDI (22 Ara 22:45 TR, erdem: "Hiçbir şey yayınlama hepsi beklesin ChatGPT'yi"): hiç devreye girmeden main'den çıkarıldı; kod kol/motor-abd'de, ChatGPT denetimi bekliyor.
- ABD 2 haftalık, 2 aylık ve Riskli: son 20 seans ortalama işlem tutarı (kapanış × hacim) günde 10 milyon $ altındaki hisse/ETF AL almaz, İZLEME'de nedeniyle görünür. Açık AL kayıtları etkilenmez; bekleyen kayıt düşük tutarla tetiklenirse AL verilmez, kayıt kapanır. Sınama 43 (2010-2026, bizim havuz): 2 aylık %23,4→%21,7, 2 haftalık %14,9→%9,5 (erdem kararı, bedel bilinerek) (Motor ABD b5fb877).

## 247 · Günlük Tarama 22 Ara (22 Ara 2026, yalnız motor)
- Uzun vade Yüksek potansiyel: TH (Target Hospitality, küçük şirket) eklendi; VST tahmini Amazon nükleer anlaşmasıyla yenilendi (olasılık 0,60→0,70, başarı katı 2,2→2,0, referans 148,90 $). Tahminler sınanmamış (Uzun vade 233e983). Bir sonraki analizde görünür.

## 246 · Dar Ekran (21 Ara 2026)
- 360px ve altındaki telefonlarda alt menü etiketleri kesilmeden iki satıra iner; "2 hafta" rozeti tek satırda kalır (Tasarım 44f8e69, 245 bulguları).

## 245 · Sığan Menü (21 Ara 2026)
- Alt menü etiketleri 10px ve sıkı harf aralığıyla, 360px altındaki ekranlarda 9px; dar telefonda etiketler birbirine değmiyor, taşan yazı "…" ile kesiliyor (Tasarım 542878d, 244 bulgusu).

## 244 · Yeni Görünüm (21 Ara 2026)
- Stil K (erdem'in taslağı): koyu lacivert zemin, sıcak sarı vurgu, sade kartlar, sistem yazı tipi; alt menünün yeri/adı/simgesi aynı, hiçbir bilgi kalkmadı (Tasarım bb1252b).
- Uzun vade > Portföy altında katlanır "Bu portföyü kur": en az para ve eldeki paraya göre hisse başına adet/tutar (kuruş bazlı tamsayı, aşağı yuvarlama; ABD'de kesirli adet seçeneği; kriptoda yok) (Tasarım 64419ed + Para planı 47115eb).

## 243 · Tek Uzun Liste (21 Ara 2026)
- Uzun vade (ABD/Genel): Ana liste ile Haftalık öneriler tek ekranda. Sekme adı "Haftalık öneriler 60"; üstte Portföy · Haftalık öneriler · Henüz yükselmemişler atlama çipleri, önce Portföy (eski Ana liste), sonra son değişiklikler, altta 60'lık liste (portföydekiler "portföy" etiketli). BIST/kripto değişmedi (Tasarım 05ee69f, erdem onayı).

## 242 · Rastgele Kimlik (21 Ara 2026)
- E-postadan türetilmiş eski üye kimlikleri, telefon kimliğinden türeyen kimliğe bir kez çevrilir (engine/uye_goc.py, uyeler.yml'in ilk çalışmasında; owner.json goc=1). Aynı telefon yeni kimliği kendisi hesaplayıp girer, kimse yeniden kayıt olmaz (Üyelik 80db9ad, erdem kararı #8).

## 241 · Kendi Önbelleği (21 Ara 2026)
- Yeni sürüme geçerken uygulama artık yalnız Key'in kendi servis çalışanı kaydını ve önbelleklerini siliyor (ad pf-vNNN/pf-data ve içinde Key adresi); aynı adresteki başka uygulamalara dokunmuyor (ChatGPT denetim #3, Tasarım dc30074 + Koordinatör sw.js). Testler: sw_kapsam, hardreload_kapsam.

## 240 · Herkese Güncelleme
- Uygulama açılışta ve 10 dakikadan uzun arka plandan dönünce sw.js'teki sürüm numarasına bakar; yeni sürüm varsa bir kez yenilenir (tekrar döngüsü yok). BIST/kripto özetinde sürüm bilgisi olmadığı ve iOS servis çalışanı geç güncellendiği için bazı telefonlar eski sürümde kalıyor, örneğin kullanım kılavuzunu görmüyordu. Servis çalışanı kurulumda dosyaları önbellekten değil sunucudan alır (Tasarım 1e50b8e).

## 239 · Günlük Tarama 21 Ara
- Uzun vade Yüksek potansiyel (agresif) listesine FEIM eklendi, "sınanmamış" etiketiyle (Uzun vade aaab7d1, günlük tarama). Motor değişikliği; bir sonraki analizle görünür.

## 238 · Seviye Şeridi
- Basit > Aldıklarım: portföy ve "Önerilerin durumu (takip)" kartlarında dört kutulu şerit: Giriş · Zarar kes · 1. hedef (görüldüyse ✓) · 2. hedef; TUT metni kısaldı (Tasarım e85dcb0).
- Grafik çizimi: RSI pozitif uyumsuzluğu son dipten 1 mum sonra çizilir (TrendSpider gibi; önceden 2 mum); günlük, haftalık ve gün içi. Yalnız çizim, AL-SAT kuralına bağlı değil (Teknik analiz f036a37).

## 237 · Önceden Kayıtlı Davet
- Davet kaydı düzeltildi: ntfy.sh 16 Aralık'tan beri tarayıcıdan gelen kayıt isteklerini 403 ile reddediyordu, bu yüzden davetle kayıt "Kayıt iletilemedi" diyordu. Artık davetli, link oluşturulurken uygulama sahibinin telefonundan listeye önceden yazılır; linki 30 dakika içinde açan telefon ağa bir şey yazmadan, yalnız adını yazarak girer. Eski tür linkler "yeni davet linki iste" der.
- Ayarlar > Üyeler'de isteğe bağlı "Kimi davet ediyorsun?" kutusu (ad sahibin anahtarıyla şifreli, yalnız sahip görür); members.py ntfy okuma hatasını loglar ; davet linki 30 dakika geçerli (erdem) (Üyelik 3526aa7, 2b15360; sınama geçti).

## 236 · Doğru Hesap
- Portföy hesapları tek ortak yoldan (BigInt tamsayı ölçek, yarım sıfırdan uzağa yuvarlama): canlı fiyat yoksa son kapanış ve "⚠ son kapanış · güncel değil", toplamda uyarı; fiyat hiç yoksa "Fiyat yok"; SHORT yüzdesi giriş tutarına göre (100→80 = +%20); eski zaman damgalı fiyat yazılmaz; bildirim hesapları (alerts.py) Decimal (Portföy 6e2369a, ChatGPT denetim #19).
- Basit Aldıklarım ve takip kartları aynı hesabı kullanır (Tasarım c424d52).
- Dip/tepe kartı gerçek ağırlığı yazar ("%60 yatırımda"); "Tam pozisyon" yalnız %100'de; kartta bugünkü durum ve nedeni, kuralın tamamı Ayrıntı'da. Motor etiketi ağırlıktan üretir, ağırlık değişmedi (Algoritma d983000).

## 235 · Sessiz Kapı
- Üyelik kapısı açıkken (giriş yapılmamışken) kırılım ve hedefte devam bildirimleri ve baloncukları gösterilmez; giriş yapılınca normal çalışır. Baloncuk satır satır gösterilir, uzun listede en çok 3 satır, tamamı Bildirimler'de (Portföy f8ef87b).
- Davet ekranındaki "Bu daveti bırak" linki uygulamanın vurgu renginde, okunur (Üyelik 5c52506).
- Takip: AL ve "bugün tetiklendi" bildirimi yalnız tetiğin ilk görüldüğü analiz gününde; hafta sonu ve tatilde yeni mum gelmeden AL tekrarlanmaz, ertesi analizde TUT (ABD, BIST, kripto; Motor ABD fff488d).

## 234 · Güvenli Davet
- Davet ekranı: eski davetle gelen "Bu daveti bırak" ile çıkabilir; kod kutusuna davet linkinin tamamı yapıştırılabilir; kayıt ya da kod bildirimi iletilemezse "Hoş geldin" denmez, bağlantı hatası yazar ve tekrar denemede aynı kimlik kullanılır (kod iki kez harcanmaz); bağlantı kesintisinde "geçersiz" yerine bağlantı hatası; yönetici davet listesinde "Kopyala" düğmesi.
- Üye kayıtları iş akışı (uyeler.yml) main'in en son hâli üzerinde 3 kez dener, yazamazsa kırmızı biter (Üyelik bff8f00; 14 durumluk sınama geçti).

## 233 · Pozisyon Kuralı
- Dip/tepe kartı motor bayraklarıyla çalışır: motor önceki 60 işlem gününde pozisyonun azaltılıp azaltılmadığını ve bugün artırılıp artırılmadığını yazar; etkin uyarı yoksa kart "Tam pozisyon" der (Algoritma 8f93c6f; ağırlık ve kural değişmedi).
- Hisse sayfası Temel sekmesinde "Satış büyümesi hızlanıyor" satırı: son çeyrek ve önceki çeyrek gelir büyümesi; bilgi, AL değil, sınamada üstünlük yok (Uzun vade 68ba2ba, engine/uzun_radar.py).
- Takipteki açığa satış (SHORT) kaydı artık kendi diliyle görünür: rozet "SHORT AÇ / SHORT TUT", metin "fiyat düşerse kazanır, yükselirse kaybeder", girişe göre (kârda)/(zararda) eki (uzun kayıtlarda da); EN "Kırılan seviye" çevirisi düzeldi (Tasarım 1188922).

## 232 · Kurala Bağlı Makro
- Makro kaynaklar (QQQ, SPY, GLD, SLV, BTC) artık hisselerle aynı hacimli kırılım ve SPY 50 kuralına tabi; kural dışı açılan QQQ 2 haftalık AL kaydı (sinyal 18 Ara) giriş fiyatından 0R ile bir kez kapatılır (Motor ABD e1f1ae2, 9c49f9d).
- Opsiyon sayfasında "Küçük bütçe · sınanmamış" bölümü: 25-500 $ bütçe düğmeleri ve özel tutar; tek kontrat call, giriş ask, çıkış bid, iki yönlü komisyon dahil başabaş; kâğıt kaydı tutulur (Opsiyon 2f93d13, c3dcd7e). Bölüm bir sonraki analizle dolar.
- Para planı: canlı fiyatı stopta ya da altında olan uzun vade hissesi seçilmez ve "Portföyüme ekle" kayıt açmaz; kayıtlarda hedef 1/2 uzun vade hedefinden dolar (Portföy aracı 71292a0, db230fb).
- Basit ana sayfa: "Tüm liste" sayacı AL ve İZLEME sayısını gösterir; ABD/Genel piyasa başlığı SPY kuralına bakar (Olumlu / Temkinli / Olumsuz). Takipte iptal kaydı nedenini yazar ("stop görüldü" yanlışı gitti). Dip/tepe kartı pozisyon kuralına göre: etkin uyarı yoksa "Tam pozisyon". İngilizce hisse sayfasında "Haftalık trend aşağı." gibi motor cümleleri çevrilir (Tasarım c851d5e, edc2267, 51408de, 70d7dc8).
- Uzun vade (Denetim #8): eksik temel veri 0 puan, 200 günlük veri yoksa "veri yok"; Yüksek potansiyel beklenen katı tahmin günündeki fiyata göre (Uzun vade 77d7e84).
## 231 · Seçili Pazar Rengi
- Üstteki seçili pazar düğmesinin yazısı diğer seçili düğmelerle aynı renk: açık temada beyaz yazı mavi zeminde, koyu temada koyu yazı açık mavi zeminde (Tasarım f6eb322).

## 230 · Okunur Rozet
- Özet'teki Kullanım kılavuzu satırındaki "yeni/new" rozeti okunur: genel `.mrow em` kuralı rozetin rengini ve boyutunu eziyordu; yazı artık seçili düğme rengiyle aynı (Tasarım f157d01).

## 229 · İngilizce Pazar Adları
- İngilizce arayüzde üstteki pazar düğmeleri US · Crypto · BIST · All (kılavuzla aynı); pazar değişirken çıkan "yükleniyor" yazısı da çevrildi. Türkçede değişiklik yok. (Tasarım 3eb2ba9; 228 canlı kontrolünde bulundu)
## 228 · Fincan ve Denetim
erdem onayı: "Hepsi evet" (20 Ara 04:45 TR).
- Fincan çiziminin son hâli: yatay bant, W ve V elenir; yay fiyata benzemeli ve dibe oturmalı, sağ kol son fiyatta biter; kulp ana yaya bağlı. 717 hissede 28 fincan. Evre yazısı ortalama çizgisinin altında. Yalnız çizim, analizden sonra görünür. (Teknik analiz e24804a, bd6d990, dd87ea0, 26ba626)
- Kademe verisi yoksa karar yerine "VERİ YOK" (eskiden yanlış "AL (A1)"). Eski veri uyarısı: kırmızı bant; ABD kapanıştan 6, BIST 10, kripto 36 saat sonra; NYSE/BIST tatilleri dahil. Çanak-kulp elle çiziminde eğri sol kenardan taşmaz. (Tasarım 36d5fdc, 26d08ee, d249390, 4aa41f6)
- İzleme seçimi sonucu bekleyen kayıtları sıradan atmaz; odaklı sanal hesap SPY 200 altında ve 50 üstündeyken yarım risk (canlı kuralla aynı); testler. (Algoritma sınama 35658bb, ChatGPT A01/A02)
- Serbest nakit akışı (FCF): SEC yatırım harcaması etiketleri birlikte okunur (yazılım/diğer üretken varlık, petrol-gaz), eksikse boş bırakılır ve denetlenmiş Yahoo FCF kullanılır. 541 hissenin 83'ünde FCF değişir, 8'inde işaret döner; uzun vade listesi değişmez. İlk analizde SEC önbelleği yenilenir. (Motor ABD b8f5fb1)
- İleri sınama: 2 haftalık "20 gün + hedef ×2" kuralı gece kâğıt üzerinde izlenir (ön kayıt issue #9); Sanal hesapta 4. kart "2 haftalık · 20 gün, hedef ×2 (ileri sınama)". Canlı AL-SAT kuralı değişmedi. (Algoritma sınama c8cd669; erdem: "Başlat")
- Uzun vade seçimi: gelir büyümesi son 4 çeyrek (TTM), ivme = son çeyrek − TTM (eskiden ivme hep 0 çıkıyordu). (Uzun vade 10606f3)
- Para planı tutar girişi dile göre okunur (İngilizcede "10,000" artık 10.000 $), kuruş korunur. (Portföy aracı abb87a1)
## 227 · Taze Davet Kodu
- "Davet kodu geçersiz" hatası giderildi: yeni üretilen kod raw.githubusercontent önbelleği yüzünden ilk ~5 dakika görünmüyordu. Kod bulunamazsa ya da süresi dolmuş görünürse güncel owner.json GitHub API'den okunur (anahtarsız, yalnız kayıtta). (Üyelik 956cc03; erdem: "Davet kodu geçersiz diyor bug var çöz artık")
## 226 · Evre Etiketi
- Haftalık Weinstein evre yazısı şimdiki evrenin başlangıcına konur; çizim adı ile grafikteki yazı çelişmez (223 canlı kontrolünde CCL'de "Evre 2" adı, "Evre 1" yazısı). Üssel ortalama temaları kendi döneminin renginde kesik çizgi (200 üssel mor kesik, 50 üssel amber kesik), 100 hafta üssel koyu pembe kesik; basit 200 düz mor. Yalnız çizim, bir sonraki analizden sonra. (Teknik analiz 36f185a)
## 225 · Denetim
ChatGPT denetimi (GitHub issue #1) düzeltmeleri. Yalnız motor; arayüz değişmedi.
- D05: engine/requirements.txt ile bütün paket sürümleri sabit (scikit-learn 1.9.1 dahil); piyasa.yml bunu kurar, kurulamazsa analiz başlamaz. Sınandı: 12 dip/tepe modeli yüklendi. (Yayın Direktörü)
- D08: engine/saglik.py. ABD günlük veride beklenen/gelen sembol sayısı yazılır, %90 altında analiz durur (19 Ara: 719/740). Sonda ABD/BIST/kripto summary satırları alt sınırın (500/450/550) altındaysa ya da dosya yoksa analiz durur: yayın yapılmaz, site önceki veriyle kalır. run_all.sh'de adımlar ikiye ayrıldı: durduranlar (veri, analiz, app_build, BIST/kripto paketi) ve yok sayılabilenler (önbellekle süren ya da yalnız kendi bölümü boş kalan); yok sayılan hatalar Actions uyarısı ve docs/data/saglik.json'a yazılır. (Yayın Direktörü)
- D01: sınama iş akışı betik çökünce kırmızı biter, özet satırı yazar, push hatasını gizlemez. (Motor ABD d41bcc3)
- D04: temel sınamaya Newey-West t değeri. (Motor ABD 27a145c)
- D02: sanal hesapta 1. hedefteki yarı satış o gece nakde geçer, komisyon satış başına; 9 birim testi (engine/test_paper.py). (Algoritma sınama e345482)
- D07: izleme raporunda canlı R'den sınamayla aynı %0,2 maliyet düşülür, maliyetsiz değer yanında. (Algoritma sınama 1f06e8e)
## 224 · Takipten Karar
- Hissenin herhangi bir pencerede açık takip kaydı (AL/TUT) varsa liste satırı, hisse sayfası başı, Grafik ve çizim ALGORİTMA kutusu ve "Diğer vadelerde" satırı kararı takipten alır; genel görünüm "Genel görünüm (bilgi)" olarak altında kalır. Motor ABD'nin bulduğu ALB tutarsızlığı kapandı. Arama satırı ve Özet "En iyi kurulumlar" da takip kaydını öne alır. Basit modda İZLEME hissesinde "Bugün kapanışta al" yerine "Bekle · Bugün alma" yazar. (Tasarım cdb05f0, f5250d6)
- SPY hem 200 hem 50 günlüğün altındayken bekleyen hisse kaydı tetiklenirse AL ve bildirim verilmez, kayıt nedeniyle kapanır (İZLEME kuralıyla tutarlı; kaldıraçlı ETF/makro ve açık TUT kayıtları etkilenmez). Bir sonraki analizden itibaren. (Motor ABD d830717)
## 223 · Fincan ve Renkler
- Fincan çizimi sıkılaştı: iki yarı ayrı U, uçlar kenarda ve kırılım bandında; düzgün çizilemeyen fincan gösterilmez (717 hissede 47). (Teknik analiz e58ceda, 916036f)
- Her otomatik çizim türü kendi renginde; motorun çizdiği 200 ortalama mor, 50 amber. (Teknik analiz 064a798, 04d820c: yakın renkler ayrıldı, renk paylaşan türler kesik çizgi)
- 200 günlük ortalama çizgisi griden mora (#A78BFA) geçti, lejant ve Grafik ve çizim dahil. (Tasarım 4af8ac4)
- erdem onayı: "Okeyyyyy", "Yayınla" (19 Ara).
## 222 · Tek Evre Yazısı
- Haftalık grafikte Weinstein evre çiziminde yalnız son evre değişimi yazılır; yazılar üst üste binmez (221 canlı kontrolünde CCL haftalıkta bulundu). Yalnız çizim. Teknik analiz 274b756 (cherry-pick; daldaki onaylanmamış fincan değişiklikleri alınmadı).

## 221 · Her Grafikte Çizim
- Formasyon çizimleri artık tüm piyasalarda: BIST, kripto ve ABD 2. kademe hisselerinde günlük/haftalık/aylık; ABD ETF ve makro grafiklerinde günlük; 15 dk / 1 saat / 4 saat grafiklerinde de (ABD 2. kademe gün içi hariç). Grafik ve çizim ekranında "Algoritma çizimleri" açıkken de görünür.
- Yeni çizimler (TrendSpider örnekleri): MACD ve RSI uyumsuzluğu, Bollinger alt bandı teması, sıkışma, 52 hafta zirvesi, boşluktan/dipten sabitlenmiş VWAP, 200 günlük üssel ortalama teması, 50/30 haftalık ortalama, Weinstein evreleri, yükselen trend çizgisi desteği, altın/ölüm kesişimi, uzun yatay bant, yükselen kama, aylık grafikte fincan.
- Fincan kuralı TrendSpider örneklerine göre yenilendi (erdem "Çizimler iyi"): yay dibe oturur, mumları kesmez (erdem'in onayladığı Teknik analiz 3330ac5 hali; yay uçlarını uzatan 07fa068 yayından sonra geri alındı, motor hiç çalışmadan).
- Grafiğin sol üstünde gri çizginin adı ("200 günlük / haftalık / aylık ortalama"). "Object is disposed" sayfa hatası giderildi.
- Yalnız çizim; AL-SAT kuralı değişmedi, yeni sekme yok. Teknik analiz 07bdba8 … 3330ac5 (747269d).

## 220 · Dipteki Fincan
- Fincan yayı en düşük mumun hemen altına oturur; sol ve sağ yarısı ayrı genişlikte (dip ortada değilse yay mumların altına inmiyor; 715 hissede en büyük sapma derinliğin %6'sı, önce %30). Yakın fiyat etiketleri "Stop · A1" gibi tek etikette birleşir, seviye etiketi son fiyata çok yakınsa son fiyat etiketi gizlenir. RSI uyumsuzluğu, sabitlenmiş VWAP, haftalık formasyon taraması, kulp %50; "Satış fırsatı" oku kaldırıldı (erdem "kalksın"). AL-SAT kuralı değişmedi. Teknik analiz 0d5bf24 + ba69440 + ac9f9ac.
- Kademeli alım/satış tablosunda uzun etiketler kesilmiyor. Tasarım 9b63c1e.
- Opsiyon kartlarında "kendi geçmişine göre ucuz/pahalı" etiketi (IV sırası), ucuzlar öne; seçim kuralı aynı (erdem onayı). Opsiyon 54a86b7.
- WDCC (WDC 2x ETF) analiz evrenine eklendi (erdem "5 eklensin"). Motor ABD 32552a2.
- Gece izleme raporu: canlı kural her gece yeniden sınanır, kapanan işlemler raporlanır (engine/izleme.json). Algoritma sınama 760c5c0.
- Uzun vade haftalık tarama güncellemesi. Uzun vade afe8d59.

## 219 · SPY 50 Şartı
- Kural (erdem "Listeye ekle"): SPY 200 günlüğün altındayken AL yalnız SPY 50 günlük ortalamanın üstündeyse verilir; 2 aylıkta yarım risk (%1), 2 haftalıkta tam risk. SPY hem 200 hem 50 günlüğün altındaysa AL'lar "AL bekliyor" (İZLEME). 1 ATR stop kaldırıldı. Verilmiş AL takipte kalır. Motor ABD 7997db9.
- Ekran: rejim kartı, 2 aylık odak kutusu ve kılavuz bu kuralı yazar; İZLEME satırında "AL bekliyor: SPY 50 günlüğün altında". Tasarım 80cae88.
- Para planı: "Yılda bir dengele" altında boşta bekleyen işlem parasını para piyasası fonunda ya da hazine bonosunda tut notu. Portföy aracı 4db47b2.

## 218 · Rejim Metni
- SPY 200 günlüğün altındayken rejim kartı: "2 aylık listede yeni AL yok; 2 haftalık AL'lar SPY'a bakmaz" (216'daki "2 haftalıkta yarı boyut" metni 217 kuralıyla çelişiyordu). Yarım risk metinleri ve rozeti yalnız motor anahtarı açılınca görünür; 2 aylık odak kutusundaki "Bugün AL yok" uyarısı da buna bağlandı. Tasarım 1551f15.

## 217 · Yarım Risk Kapalı
- 216'daki "SPY 200 günlüğün altında yarım riskle AL" kısmı erdem yeniden karar verene kadar kapatıldı (abd_liste.SPY_ALTI_AL=False): 2 aylıkta SPY<200 iken AL yok (eski hali), 2 haftalıkta AL tam riskle, 1 ATR stop yok. Hacimli kırılım şartı açık kalıyor. Motor ABD b135093.
- Rejim kartı, 2 aylık odak kutusu ve kılavuz "yarım risk" metnini yalnız bu anahtar açıkken gösterir; kapalıyken "SPY 200 altında yeni alım yok" yazar. (Koordinatör, Tasarım 924ea96 metinlerine koşul.)
- 216 motor kısmı hiç çalışmadı (elle analiz yazmadan iptal edildi); ilk etki pazartesi gece analizinde.

## 216 · Hacimli Kırılım
- Kural (erdem kararı "Yine kırılım", "Yani ilki olsun"): AL yalnız hacimli kırılımda (20 günlük zirve, geri çekilme tepesi, kama/üçgen; hacim 20 günlük ortalamanın 1,3 katından fazla). Geri çekilme, tetik bekleyen ve hacimsiz kırılım İZLEME. SPY 200 günlüğün altındayken iki listede de AL var ama yarım riskle (2 hafta %0,5, 2 ay %1); 2 aylıkta stop girişin en çok 1 ATR altı, eski stop "Eski stop" olarak görünür. Etki bir sonraki analizden sonra. Motor ABD 51859cb + 3c436f1.
- Ekran: takip kaydı her pencerede önce gösterilir (verilmiş AL İZLEME'ye dönmez), "Risk %0,5" ve "yarım risk" rozeti, rejim kartı ve kılavuz yeni kuralı anlatır; "Ne kadar alayım" tamsayı hesap. Tasarım 366a3eb + 924ea96.
- Formasyon çizimi (TrendSpider karşılaştırması): fincan yayı dibe oturur, grafikte tek formasyon çizilir, diğerleri listeden seçilir; yeni çizimler düşen trend çizgisi, eski direnç yeni destek bandı, ters OBO; el kitabı çizgileri Detaylı modda; alt menü altındaki şerit dolduruldu. AL-SAT kuralını değiştirmez. Teknik analiz 121380e.
- Grafik: muma dokununca tarih/açılış/en yüksek/en düşük/kapanış kutusu; Aralık düzeltmesi (gizli çizilen grafik, gün içi verisi olmayan hisse, kısa veri notu). Tasarım 4b748dc.
- Haftalık öneriler: kayan alan düğmesine basınca satır başa dönmüyor, seçili düğme ortada kalıyor. Tasarım 7ba31c6.
- Yayın öncesi yeni görsel kontrolden geçti (169 ekran, iPhone 13/SE, dokunmatik kaydırma).

## 215 · Günlük Mum
- 2 haftalık her piyasada (ABD, BIST, kripto) günlük mum olarak yazılıyor: liste başlığı, "nasıl çalışır" metni, hisse sayfasında "Grafik analizi · günlük mumlar", Riskli renk notu "2 haftalık/2 aylık"; 2 haftalık işlem grafiği günlükle açılır.
- İngilizcede hisse analizindeki 74 motor cümlesi çevrildi (ör. "SMA20 crossed above SMA50"); Türkçe kalan madde yok. Kılavuz görselleri yenilendi. Tasarım 6bf9b5c.

## 214 · Canlı Kılavuz
Kullanım kılavuzunun 42 görseli (TR/EN, 21 ekran) canlı veriyle yeniden çekildi; hisse, Plan ve Opsiyon maddeleri görsellerle eşlendi. Tasarım 82a8cf1.

## 213 · Opsiyon Onarımı
Elle analizde opsiyon motoru takipteki bir kaydın hissesinde fiyat verisi boş gelince çöktü ve opsiyon sayfası boş kaldı. Düzeltme: boş fiyat serisinde fiyat yok sayılır, takip döngüsünde her kayıt ayrı denenir (hatalı kayıt atlanıp sayılır). Analizden sonra sayfa dolar. Opsiyon 477917b.

## 212 · Karışık Borsa
Para planı (erdem 19 Ara 00:18): her piyasa görünümünde (Genel, ABD, BIST, kripto) aynı sayfa; ABD ve BIST hisselerini karışık önerebilir; yeni seçenek "Hangi borsadan hisse? Karışık / Yalnız ABD / Yalnız BIST". BIST görünümünde ABD içeriği yok kuralına Para planı için istisnayı erdem verdi. Portföy aracı 9cc31e9.

## 211 · Sade Opsiyon
erdem: "Sil kurallar ve geçmiş sınamayı". Opsiyon sayfasındaki "Kurallar ve geçmiş sınama" bölümü kaldırıldı; uyarı etiketleri yerinde, motor verisi aynen üretiliyor. Takip kuralları kaybolmasın diye kılavuzun Opsiyon bölümünde "Aldıktan sonra" kutusu: +%50'de yarısını sat, +%100'de kalanın yarısını sat, −%30'da isteğe bağlı ek alım, risk puanının anlamı. Opsiyon d8914c8, Tasarım 2778f5d.

## 210 · Hedef Getiri
Para planı (erdem 18 Ara 23:53-23:59): beklenen yıllık getiriyi kullanıcı yüzde olarak yazar; karışım o hedefe en yüksek ihtimalle ulaştıranlardan seçilir (hisse tavanı yok, gümüş eklendi); kazanma/kaybetme ihtimali ve "Riskli" etiketi; ₺ girilirse hedef ₺, $ girilirse $; ₺ hedef 3 yıldan kısada bugünkü mevduatın altındaysa TL mevduat önerilir. Yeni alanlar analizden sonra gelir. Portföy aracı 9188048. Ayrıca toparlamalar (erdem "Düzelt"): Ayarlar başlığı "Tema", EN "Language"; Pozisyon ekle'de kapanmış Günlük trade yok, varsayılan Serbest; "sağa-sola kaydır" ipucu ilk 3 açılıştan sonra gizli; Fonlar ve analistler'de Geri yok. Ayrıntılı kullanım kılavuzu: 24 bölüm, "İlk işlem" 6 adım (görseller örnek ekran, canlı veriyle yenilenecek). Tasarım 4a033aa.

## 209 · Geniş Piyasa Seçici
erdem'in isteği: ABD · Kripto · BIST · Genel satırı tam genişlikte, düğmeler eşit ve büyük (40 px, 14 px yazı). Yalnız style.css. Tasarım 92dc9ee.

## 208 · Anahtar Uyarısı
GitHub anahtarı geçersizse uygulama nedeni ve ne yapılacağını yazıyor: üyelikte 401 → "anahtarın süresi dolmuş ya da silinmiş; yenisini Ayarlar > Gelişmiş > Analizi şimdi çalıştır kutusuna yapıştır"; anahtar yoksa aynı yol; "Analizi başlat"ta 401/403/404/422 için ayrı açıklama. Anahtarın kendisi hiçbir mesajda görünmez. Üyelik f3d2f95.

## 207 · Formasyon Önerisi
erdem: "formasyonları uygunsa trade'e at öneri olarak". Düşen kama, alçalan ve daralan üçgen yukarı kırılımları 2 haftalık listeye işlem önerisi olarak girer; satırda ve hisse sayfasında "Formasyon: … · kırılım …" gerekçesi. Sınama 1990-2026, taramada ilk 3: işlem başı +0,052R → +0,088R, dört on yılın hepsinde iyileşme. Aynı hissede mevcut kurulum kalır. Analizden sonra görünür. Motor ABD 2418df5.

## 206 · Davet Rehberi
erdem onayı ("Olur", 18 Ara): Üyeler'deki "Paylaş" ile giden davet metni artık kurulum anlatımını içeriyor: linke dokun/adını yaz/Gir, ana ekrana ekleme (Android, iPhone), herkesin kendi ücretsiz Finnhub anahtarını alıp Ayarlar > Canlı fiyat'a eklemesi, davet kodu. Kimsenin anahtarı metne girmez. Üyelik beb9cd3.

## 205 · Sekmesiz Formasyon
erdem: "Formasyon taraması açmışsın buna gerek yok … sürekli yeni sekme açmaya gerek yok", "Devam etsin". İşlemler > Formasyonlar alt sekmesi kaldırıldı (kayıtlı görünüm 2 haftaya düşer); grafikteki formasyon çizimleri kalıyor. Bir işlem önerisinde formasyon alanı gelirse gerekçe cümlesinde ve karar kutusunda "Formasyon: … · kırılım …" yazar (Motor ABD sınamasından sonra). Kılavuz güncellendi. Tasarım 1313c19.

## 204 · Opsiyon Akışı
erdem ("sen yine de koy, her gün verisiyle test edelim"): Opsiyon sayfasında "Opsiyon akışı · sınanmamış · bilgi" bölümü: OCC müşteri put/call göstergesi, call/put ağırlığı en çok artan 10'ar hisse ve her gün yenilenen sınama (call ağırlığı artan beşlinin put ağırlığı artana göre 5 günlük farkı; şu an +7,7 bp, t 0,28, avantaj yok). Veri ve sınama hafta içi opsiyon-oi iş akışında (occ.py), 2 yıllık veri tohumlandı. AL-SAT'a bağlı değil. Opsiyon 9f2286f.

## 203 · Hedefli Ucuz Opsiyon
erdem onayı ("Olur yayına koy", 18 Ara): Opsiyon sayfasında ayrı bölüm "ucuz, yüksek riskli, hedefli": yalnız uygulamanın AL verdiği hisselerde, hisse 1. hedefe gelirse en az %70 kazandıran en ucuz call; kaldıraçlı ETF yok, fiyat tavanı yok. Sınanmamış etiketli. Ayrıca maxpain OTM hacmi + Pan-Poteshman'a göre hacim değişkeni (veri toplama). Analizden sonra dolar. Opsiyon bd6eb57.

## 202 · Süreye Göre Plan
erdem onayı ("Olur yayınla", 18 Ara 21:55): Para planı mod sonucunda süre ve yıllık beklenti ($) soruluyor, karışım ızgaradan seçiliyor, kayıp kartı gösteriliyor; 3 yıldan kısa sürede ve küçük paylarda endeks fonu. Yeni veri alanı analizden sonra gelir; o zamana kadar eski akış. Portföy aracı e622a3e.

## 201 · Zincir İhtimali
erdem (iki makaleyle "opsiyon kısmını düzenle"): opsiyon önerilerinde "kâr ihtimali" artık doğrudan opsiyon zincirinden (Breeden-Litzenberger; fiyatlar önce arbitrajsız yapılır, Bertsimas-Popescu), zincir yetmezse Black-Scholes. Tanım metni güncellendi. Sentetik zincirde Black-Scholes'tan sapma en çok 0,5 puan. Bir sonraki opsiyon analizinden sonra görünür. Opsiyon d300a39 + 13b7ea7.

## 200 · Put Call Hacmi
Opsiyon veri toplama: maxpain.py (opsiyon-oi iş akışı, hafta içi) her hissenin put ve call hacmini de kaydediyor; Pan-Poteshman ileri sınaması için. Arayüze ve kurallara dokunmaz. Opsiyon f4b4190 (d300a39 kâr ihtimali değişikliği bekletildi).

## 199 · Kullanım Kılavuzu
Yeni sayfa "Kullanım kılavuzu": 9 bölüm, numaralı ekran görüntüleri (TR/EN). Girişler: Özet'in en üstünde satır (Basit ana ekranda da), üst çubukta ? düğmesi, Daha fazla listesi. Kılavuzdaki süre/H1 metinleri canlı kuraldan okunur. Basit'teki sabit "40 iş günü" artık kuraldan (odaklı kuralla 60). Tasarım a47fb0a.

## 198 · Formasyon Çizimleri
erdem onayı ("Heh böyle çiz ya", "Hemen sürüme geçelim"): TrendSpider tarzı formasyon taraması ve çizimleri. Kama (düşen/yükselen), üçgen (daralan/yükselen/alçalan), günlük boğa bayrağı, fincan ve yuvarlak dip (tek yay), ters OBO (üç yay), doldurulmamış boşluk kutusu, uzun ortalamaya temas. Hisse grafiğinde çizimler (kırılım halkası, sağda boş alan), altında "sınanmamış · bilgi" ve "Çizimleri gizle". İşlemler > Formasyonlar alt sekmesi (yalnız ABD/Genel): liste, durum süzgeci, 1990-2026 geçmiş sonuç satırı. Bilgi listesi, AL değil; al-sat kuralları değişmedi. Analizden sonra görünür. Motor ABD 8f73dea, Tasarım c4c879b.

## 197 · Düzgün Çizgiler
erdem: "çizgiler daha düzgün olsun". Fincan eğrisi mum diplerine oturuyor ve gövdeyi kesmiyor, kulp fiyatın kendi yolunu izliyor; trend çizgisi iki temas arasında kapanışı kesmiyor. Fincan bulma kuralları, oklar ve al-sat kuralları değişmedi. Analizden sonra görünür. Motor ABD 9938031.

## 196 · Ok Tutarlılığı
Grafik trend çizgisi okları metinle tutarlı: "Alım fırsatı" oku ve "Stop (çizgi altı)" yalnız fiyat yükselen çizginin üstündeyken, "Satış fırsatı" oku yalnız fiyat alçalan çizginin altındayken (RKLB, NFLX, AAPL, TLT çelişkisi). Analizden sonra görünür. Motor ABD ae3c7ec.

## 195 · Grafik Aralığı
Hisse sayfası ve Grafik ve çizim ekranında "Aralık" sırası: 1 gün (15 dk mum), 1 hafta, 1 ay (1 saat), 3 ay, 6 ay, 1 yıl (günlük), 2 yıl, 5 yıl (haftalık), 10 yıl (aylık), Tümü. Mum düğmeleri duruyor; muma basınca aralık seçimi kalkar. Gelişmiş grafikte yok. Tasarım ea80bc1.

## 194 · Eski Kural Etiketi
191 çelişkisi: takip kaydı olan satırda (liste, Özet, kurulum sayfası/Plan) giriş, stop, H1, H2, R/R ve süre takip kaydından gelir. Odaklı kuraldan önce açılmış 2 aylık kayıtlarda "eski kural · 40 gün" etiketi, Plan'da "H1 – yarı kâr" ve "Süre ≤40". "Odaklı kural" kutusu önceden açılmış takiplerin kendi seviyeleriyle sürdüğünü yazar. Tasarım 5b6f533.

## 193 · Kuruş Hesabı
Para planı tutarları tamsayı kuruş/cent ile hesaplanıyor: paylar toplamı girilen tutara kuruşu kuruşuna eşit (bankacı yuvarlaması, artan kuruş en büyük paya; kur çevirisi ve adet aşağı yuvarlanır, artan mevduata). Geçersiz/negatif/çok büyük tutar, kur ya da fiyat yoksa ayrı uyarı. veri.py Decimal ile yazıyor. Portföy aracı edb6659.

## 192 · Dolar Planı
Para planı (erdem 18 Ara 13:16): tutar kutusu sayfanın başında, ₺ ya da $ seçilebilir (kur veri dosyasındaki usdtry); tutar girilince mod kartlarında her payın parası yazar; getiriler önce $, sonra ₺. Mod kartlarındaki $ rakamları bir sonraki analizden sonra dolar. Portföy aracı 06e1cc6.

## 191 · Odaklı Kural
erdem'in kartı "Hemen uygulamaya al" (18 Ara): ABD 2 aylık listede odaklı kural. SPY 200 günlük ortalamanın altındayken AL yok; 3 işlem gününde bir günün en hacimli 1. kurulumu seçilir; işlem başına %2 risk (tek işlem en çok %50); 60 iş günü; hedefler %50 daha uzak; 1. hedefte yarı satış yok (TUT); süre sonu uzatmasında hedefte ivme sürüyorsa devam. Ekranda 2 aylık listenin üstünde "Odaklı kural" kutusu (bugünün seçimi / SPY altında AL yok / seçim günü değil), İZLEME nedeni, liste açıklamasında kural ve sınaması. Eski 2 aylık takip kayıtları 40 gün ve yarı satışla kalır. Sanal hesap: odaklı hesap canlı kuralla aynı, 2 aylık sanal hesap yeni alım yapmaz. Motor ABD 8b0cf0b, Tasarım 711e293, Algoritma sınama add85b4.

## 190 · Agresif 50
Yüksek potansiyel listesine günlük taramadan 3 küçük şirket: XENE, HAWK, CARL (47 → 50, "Küçük şirketler" bölümü). Tahminler sınanmadı. Analizden sonra görünür. Uzun vade c0ec786.

## 189 · Odaklı Kart
Sanal hesap sekmesinde üçüncü kart "Odaklı kural · sınama önerisi" ve kural özeti (TR/EN). Sıra: 2 haftalık, 2 aylık, Odaklı. Tasarım 05c6b86.

## 188 · Odaklı Hesap
Sanal işlemlere üçüncü hesap 'odakli' (yalnız izleme, karşılaştırma için): SPY 200 günlük ortalamanın altındayken alım yok; her gün 2 haftalık listeden yalnız 1. AL; işlem başına %2 risk; 60 işlem günü, hedefler %50 daha uzak, 1. hedefte yarı satış yok, 2. hedeften sonra izleyen stop. Sınanmış önerinin canlı karşılaştırması; gerçek para yok. Algoritma sınama ab4509b.

## 187 · Sanal Hesap
İşlemler'de "Sanal hesap" alt sekmesi (yalnız ABD/Genel): 2 haftalık ve 2 aylık sanal hesabın değeri, getirisi, aynı dönem SPY, en büyük düşüş, kapanan/kazanan/ortalama R, değer eğrisi, açık pozisyonlar ve son kapananlar. Veri ilk gece analizinden sonra gelir. Tasarım fa96b36.

## 186 · Sanal İşlem
Kâğıt üzerinde işlem (paper trading, erdem 18 Ara): engine/paper.py her analizden sonra iki sanal hesap (2 haftalık, 2 aylık; 100.000 $) işletir. Her gün AL'ı gelenlerden liste sırasına göre ilk 3, işlem başına hesabın %1'i risk, %0,1 maliyet, sonuç takip kaydıyla (stop, 1. hedefte yarı satış, süre sonu). Kayıt engine/paper.json, uygulamaya docs/data/paper.json. Ekranda gösterim Tasarım'da. Gerçek para yok. Algoritma sınama ee62492.

## 185 · Vadeler
- Hisse sayfasında ana karar vadesiyle yazılır ("2 haftalık işlem · en çok 10 iş günü"); "Diğer vadelerde bu hisse": 2 haftalık, 2 aylık, Uzun vade, Tema portföyü, Günlük grafik (genel görünüm, sınanmış öneri değil); listede olmayan vadede "Listede yok". Özet > En iyi kurulumlar satırında "2 hafta: AL · 2 ay: BEKLE · Uzun vade: listede yok". Tasarım b70468c.

## 184 · Takip Kararı
- Liste satırı, kısa satır, hisse sayfası ve "Başka zaman ufkunda" kararı takip kaydından gelir: AL/TUT olan BEKLE'ye dönmez (IRDM/ATRO tutarsızlığı). Canlı fiyat satırında giriş, girişe uzaklık, stop, H1/H2; seviye canlı fiyatla geçilirse STOP / H1 / H2 yazar. Tasarım 51640f4.

## 183 · Trend Çizgisi
- Hisse analizindeki trend çizgisi metni düzeltildi: fiyat çizginin kırılan tarafındayken "alım/satış fırsatı" yerine "çizgi yukarı/aşağı kırılıyor" yazar (IRDM çelişkisi). Motor ABD 8bd56bf (+ kurulum formülü sınama dosyaları).

## 182 · Tam Yedek
- Portföy yedeği genişledi (key-yedek-TARİH.json): portföy, kapananlar, fiyat alarmları, bildirim ayarları, Bildirimler geçmişi, Basit/Uzman, dil, tema, Para planı, çizimler ve grafik tercihleri. GitHub/yönetici/Finnhub anahtarları, üyelik/cihaz kimliği ve davet kodları yedeğe girmez, yüklemede de alınmaz. Eski yedekler yüklenebilir. iPhone'da paylaşım sayfası (Dosyalar'a kaydet). Portföy 5e5b144.

## 181 · Key+
- Key adı üyelikte: yeni üye bildirimi başlığı (ntfy), davet metni, paylaşım başlığı, CSV adı (Üyelik 636f8de); iPhone kurulum yönergesinde "P&F" → "Key".

## 180 · Key
- Uygulamanın adı Key, logosu kare anahtar deliği (erdem seçimi, 3. taslak): sayfa başlığı, manifest adı, üst başlık, giriş ekranı logosu, simgeler, bildirim başlığı, davet metni, üye CSV adı. Tasarım ac8cd0d.

## 179 · Pozisyon Kutusu
- Portföy: satıra basınca hisse sayfası açılır (kurulum varsa o kurulum). Hisse sayfasında "Pozisyonun" kutusu: durum, senin seviyelerin, analiz seviyeleri (kaynağıyla), "Analiz seviyelerini pozisyonuma yaz" (kurulum yoksa formülle doldur), "Pozisyonu düzenle". Basit modda da görünür. Portföy f882cac.

## 178 · Grafik Kısayolu
- Grafik ve çizim görünürde: her sayfada başlıkta zilin yanında grafik simgesi, Özet'te arama kutusunun altında "Grafik ve çizim" satırı; ikisi de çizim sayfasını açar. Tasarım c2d5ff2.

## 177 · Yeni Stil
- erdem'in seçtiği stil (E · Renkli bloklar): Bricolage Grotesque yazı tipi (docs/fonts, OFL, dış adres yok), beyaz temada beyaz zemin, turuncu yok, vurgu yumuşak mavi #3A78C9, kalın çerçeveli kartlar, çizgi menü simgeleri; Ayarlar'da Beyaz tema düğmesi düzeltildi. Tasarım 41f24e0.
- Tema portföyü tema adları, gerekçeleri, hisse kartları ve takvimi İngilizce (key_pf_en.py; veri sonraki analizde). Uzun vade 0a0622b.

## 176 · Tema Çevirisi
- İngilizce: Tema portföyü başlığı, alt satırı, notları, hisse sayfasındaki tez bölümü, durum cümleleri ve 10 büyük fon notu. Tasarım e73aa11.

## 175 · Toparlama+
- Toparlamanın kalanı: motor metinlerinde yeni adlar (Geleceğe dönük seçim, Tema portföyü), eski günlük kayıtları ekranda yeni adla (uzun vade 1e13dd8); Para planı sayfa başlığı (TR/EN Money plan; portföy aracı e4be164).

## 174 · Toparlama
- İsimler sadeleşti (erdem onayı): İşlemler sekmeleri 2 hafta / 2 ay; Uzun vade alt sekmeleri Ana liste · Haftalık öneriler · Yüksek potansiyel · Tema portföyü · Kırılımlar (boşken gizli) · Fonlar ve analistler; alt menü Araç → Para planı; Daha fazla > Analiz → Grafik ve çizim; Araştırma seçimi → Geleceğe dönük seçim. Tasarım 1b88060.
- Haftalık öneriler 60 yenilendi (X gönderileri araştırması): giren LEGN, PEPG, ALNY, CLS, GFS, FRNM, LPTH, IPGP, OUST; çıkan TER, USAR, OKTA, ZS, BE, LUNR, NVMI, LEU, RXRX. Uzun vade a17b16f.

## 173 · Sektör Süzgeci
- Haftalık öneriler: sektör çipine ya da satırdaki sektör adına basınca yalnız o sektörün hisseleri kalır, "Tümü" ile geri dönülür. Uzun vade a403e08.

## 172 · Agresif 47
- Uzun vade günlük taraması (17 Ara): Agresif'e AXTI (Sıradaki dalga, InP darboğazı) ve DCTH (Küçük şirketler, karaciğer kemoterapisi); 45→47. Tahmin, sınanmadı. Uzun vade 3b48594.

## 171 · Gerekçe Çevirisi
- İngilizce modda uzun vade ve KEY portföyü "Son değişiklikler" gerekçeleri çevriliyor (Çelişki bulgusu). Uzun vade 4908f45.

## 170 · Bir Sonraki Aşama
- Haftalık öneriler altında "Henüz yükselmemişler · bir sonraki aşama" bölümü: 25 hisse (52 hafta zirvesinin en az %25 altında, 12 ayda %25'ten az yükselmiş; biyoteknoloji, yapay zekâ, robotik, sensör vb.), aynı puan, öneri etiketi ve teknik satır. Sınanmadı. Uzun vade 1661541.

## 169 · Haftalık Öneriler
- "Seçilmiş" sekmesi "Haftalık öneriler" (EN "Weekly picks") oldu: her hissede AL / KADEMELİ AL / İZLE önerisi (200/50 günlük ortalama ve RSI kuralı, sınanmadı, ekranda yazıyor; erdem isteği) ve teknik satır (50/200 gün, RSI, 52 hafta zirvesine uzaklık, 1 ay/12 ay getiri). Liste haftada bir sabitlenir; teknik/akış/temel her analizde güncel. Sayfa sonunda standart "Yatırım tavsiyesi değildir" notu. Uzun vade 5854ef4.

## 168 · Seçilmiş 60
- Seçilmiş sekmesi 60 hisse; puan = hikâye 35 + para akışı 30 + temel 35 (gelir büyümesi, ileri F/K ya da F/S, analist hedefi, 200 gün trendi, net nakit, açığa satış). Tahmin, sınanmadı. Uzun vade ea528f2.

## 167 · Seçilmiş 30
- Uzun vade altında "Seçilmiş" sekmesi: 10 sektör (biyoteknoloji, donanım, robotik, bellek, veri merkezi vb.) taraması, hikâye + para akışı puanıyla sıralı 30 hisse, sektörleriyle (engine/uzun_otuz.py). Tahmin, sınanmadı. Mevcut bölümler duruyor. Uzun vade 1e4dce6.

## 166 · Yazılım Hariç
- erdem kararı: yazılım şirketleri uzun vade listesine, gruplarına ve Agresif'e girmez; siber güvenlik hariç. ZETA uzun vadeden bu gece çıkar; Agresif'ten HUBS ve VIA çıktı, S ve ATEN girdi. longterm.py (çıkarma + ekleme kontrolü), uzun_secim.py. Uzun vade 40f6b2b.

## 165 · Para Akışı
- Agresif hisselerde para akışı satırı: fon/kurum sahipliği ve içeriden alım (Form 4, 6 ay), TR/EN (engine/uzun_akis.py, ~45 Yahoo isteği; bilgi, sınanmadı). Agresif'e 7. bölüm "Küçük şirketler (para girişi)": TTMI, FPS, SEI, VIA, SENS, LEGN, UUUU, INOD, KGS, HHH; toplam 45. Uzun vade 1415e70.

## 164 · Sıradaki Dalga
- Agresif'e 6. bölüm "Sıradaki dalga (öngörü)": AMKR, POET, ONTO, FORM, HUBS, GLW (yapay zekâ donanımı sonrası yönelim tahmini); Agresif toplam 35. Tahmin, sınanmadı. Uzun vade 654defa.

## 163 · Robotik Doğrulama
- Haber doğrulandı: uzun vade robotik yerleri TER + ARM (ISRG çıktı), Agresif'e AGLT eklendi. Tahmin, sınanmadı. Uzun vade 12c0976.

## 162 · Robotik
- erdem isteği: "çığır açıcı" kelimesi kalktı (etiket "Araştırma seçimi", Agresif başlığı "Agresif hisseler"). Uzun vade listesine 2 Robotik yeri (ARM, ISRG; tahmin, sınanmadı; liste 20 kalır). Agresif'e robotik +CGNX, SERV, HSAI (robotik 8). Uzun vade a6d794b.

## 161 · Agresif 25
- Agresif hisseleri likidite filtresinden muaf (21→25, sonraki tam analizde), açıklaması olmayan hisseye yedek açıklama, uzun vade alt sekme adları İngilizce. Uzun vade 5df5ad8.

## 160 · Portföy Çevirisi
- Portföy İngilizce: fiyat alarmı ve pozisyon formunda kalan Türkçe etiketler (Stock, Price, Why did you buy?). Portföy 0f5ecd9.

## 159 · Formül Sınaması
- Portföy: kurulum formülü etiketi sınama sonucuyla (Motor ABD, 1990-2026 kurulumsuz giriş: 10 günde +%0,5, 40 günde +%1,0, her on yılda artı, kazanma %34-36; seviyesiz tutmak ortalamada daha çok getirdi ama kaybı sınırlamadı). "sınanmadı" etiketi kalktı. Portföy 3d869d3.

## 158 · Kurulum Formülü
- Portföy: kurulumu olmayan trade pozisyonu eklenince ya da "Analizden seviyeleri doldur"a basılınca stop/hedefler motorun kurulum formülüyle alış fiyatına göre hesaplanır (erdem kartı). Kartta "Seviyeler: kurulum formülü · sınanmadı". Hisse sonradan kurulum/takip alırsa "Seviye hazır" bildirimi. Eksik pencereye dayanıklı öneri. Portföy e44eedb.

## 157 · Agresif Sekmesi
- Uzun vade altında ayrı "Agresif" alt sekmesi: değerlemesi düşük, işleri tutarsa birkaç kat getirebilecek 25 yenilikçi hisse; açıklama ve tez metinleri TR/EN; olasılık ve beklenen kat tahmindir, sınamaya dayanmaz, uzun vade listesine dahil değil. Uzun vade listesi sektöre göre gruplu; sektör çipine basınca o bölüme gider (Uzun vade, Agresif, KEY). Uzun vade b8e14fa.

## 156 · Uzun Vade 20
- Uzun vade listesi 20 hisse (erdem kartı: hibrit): mevcut kuralın en iyileri (sektör başına en çok 3) + 4 Sağlam + 4 Ucuz yenilikçi + 4 Çığır açıcı (araştırma seçimi, kanıtlanmış üstünlüğü yok). Her hissede grup etiketi, Ne yapıyor / Neden seçildi / Son düşüş. Fazlalık en zayıftan çıkar. engine/uzun_secim.py, longterm.py, app_build.py, run_all.sh (uzun_aciklama.json). Çığır açıcılar başarı/getiri tahminine göre seçilir (temadan en çok 2). Uzun vade 9157584.

## 155 · Rejim Çevirisi
- İngilizce: piyasa yönü rejim adları (AYI→Bear, FIRSAT→Opportunity, NORMAL) ve Swing kuralları kartı tam çeviri. Tasarım 77f2d2a.

## 154 · Hisse Bölme
- Portföy aracı: hisse payı en az 3, en çok 10 hisseye bölünür (ABD ~300 $, BIST ~5.000 ₺ başına bir hisse). ABD'de tam adete yetmeyen tutarda kesirli adet ve not; BIST'te pahalı hisse atlanır, sıradaki alınır. Dağılım oranları aynı. Portföy aracı 8b7cdef.

## 153 · Mod Etiketleri
- Portföy aracı: İngilizcede US ve 25% biçimi; hisse adı kodla aynıysa tekrar yazılmıyor; dağılım çubuğunda %20 ve üstü paylarda ad + yüzde. Portföy aracı 090665c.

## 152 · Portföy Modları
- Portföy aracı (Genel ve ABD görünümü): Sağlam / Dengeli / Agresif / Dolar + Altın mod kartları; hesap TL ile, çıta TL mevduat (2005–2026 sınaması, modlar.json). BIST görünümünde 5 soru akışı aynen. veri.py usdtry ve modları yazar. Portföy aracı 09a7849.

## 151 · Altın Payı
- Portföy aracı (BIST): herkese %40 hisse / %60 altın dağılımı (erdem kararı). Portföy aracı ee9436a.

## 150 · Portföy İngilizce (2026-12-15)
- **EN modu:** pozisyon kartındaki analiz satırı tam İngilizce; adet tekil/çoğul doğru ("1 share"). Yalnız arayüz.

## 149 · Portföy Aracı (2026-12-15)
- **Yeni: Portföy oluşturma aracı (erdem'in onayı "Evet, taslaktaki gibi kur"):** alt menüde "Araç" sekmesi; kişiye özel portföy önerisi. Veri gece analizinden sonra dolar.
- **Sekme düzeni A (erdem'in kararı):** alt menü Özet · İşlemler · Uzun vade · Portföy · Araç · Daha fazla (Analiz, Haberler, Analist, Ayarlar). Ayarlar'daki Sayfalar kalktı; Basit modda Daha fazla'da "Portföy oluştur".

## 148 · Basit Mod (2026-12-15)
- **Basit | Uzman görünümü (erdem'in onayı):** yeni kullanıcı Basit görünümle başlar (sade ana sayfa, Aldıklarım, arama), mevcut kullanıcılar Uzman'da kalır; üstteki düğmeyle geçilir.
- **Hata düzeltme:** Analiz ekranında aramadan hisse seçince hisse değişmiyor, liste ve klavye açık kalıyordu; düzeldi.
- **Metin:** 1. hedefte "yarısını sat, stop yerinde" (sınanmış kural); "stopu girişe çek" ifadesi her yerden kalktı.
- BIST/kriptoda Opsiyon her yerden kalktı; Ayarlar'da boş başlık gizli.

## 147 · Net Durum (2026-12-15)
- **Portföy:** her pozisyonun durumu motorun takip kuralıyla aynı: 1. hedefte "Yarısını sat · kalanı tut" (stop yerinde); stop yalnız hedefte devam ya da süre sonunda kârdayken yükselir. Sınanmamış eski stop yükseltme kuralları kaldırıldı.
- **Bildirim:** durum değişince bir kez (uygulamada, Bildirimler sayfasında ve arka plan bildiriminde aynı metin). TR ve EN.

## 146 · Sabit Çerçeve (2026-12-15)
- **iPhone alt menü kalıcı çözüm:** uygulama gövdesi artık kaymıyor, yalnız içerik alanı kayıyor; alt menü ve üst çubuk yerinde kalır (eski geçici yama kalktı).
- **BIST/kripto (erdem'in kararı "Evet, gizle"):** puan gizlendi, listeler hacim sırasıyla.

## 145 · Hacim Sırası BIST (2026-12-15)
- **Motor (BIST, kripto):** listeler de kırılım günü hacminin 20 günlük ortalamaya oranına göre sıralanıyor; satırlarda "Hacim N×". Sınama 2017–2026 (21.500 kurulum): her gün ilk 3'te hacim sırası 8 karşılaştırmanın 8'inde eski puandan iyi (ör. BIST aylık işlem başı %+5,50 / %+4,69). Analizden sonra görünür.

## 144 · Analist Favorileri (2026-12-15)
- **Yeni sayfa (Daha fazla menüsü):** "Analist ve fon favorileri" (ABD ve BIST): analistlerin en çok önerdiği hisseler, ortalama hedef ve güncellenen hedefler; ABD'de büyük fonların (13F) pozisyonları. Her hissenin üstünde motorun teknik durumu. Bilgi amaçlıdır, al sinyali değildir.
- **Bildirimler:** ikinci bölüm "Analist hedefleri" son 14 günün hedef değişikliklerini gösterir.
- Veri gece analizinden sonra dolar.

## 143 · Okundu (2026-12-15)
- **Bildirimler:** her bildirim dokununca okundu sayılır, "Tümünü okundu say" düğmesi; okunanlar soluk, okunmamışlar ●. Okunmamış sayısı zilde, Portföy bağlantısında ve sayfada aynı. Sayfada ikinci bölüm "Analist hedefleri" (veri gelince dolar). Yalnız arayüz.

## 142 · ETF Sayfaları (2026-12-15)
- **Hata düzeltme (ABD):** listede ve takipte görünen bazı kaldıraçlı ETF'lerin (METU, CONI, SQQQ, QID vb. 11 sembol) sayfası "veri yok" diyordu; analiz sayfaları artık yazılıyor. Analizden sonra açılır.

## 141 · Gün Sonu (2026-12-15)
- **Motor (BIST, kripto):** 1 ve 4 saatlik kurulumlar kalktı; Haftalık = kısa vade (günlük mum, kırılım kapanışında AL, en çok 10 iş günü), ABD ile aynı düzen. Sınama Ara 2023–Ara 2026: BIST 5.855 kurulum +0,19R (%39 kazanan), kripto 650 kurulum +0,17R. Açık eski takip kayıtları sürer.

## 140 · Günlük Kapandı (2026-12-15)
- **erdem'in isteği:** Günlük bölümü kapandı; ABD, BIST ve kriptoda yalnız Haftalık, Aylık, Riskli (ABD'de + Opsiyon). ABD Haftalık = kısa vade (günlük mum, kapanışta AL, en çok 10 gün); Aylık = 40 gün. Açık günlük takip kayıtları "eski Günlük kaydı" etiketiyle süresi dolana kadar sürer. BIST/kripto günlük kurulumları gizli (motor tarafı Motor BIST/Kripto'dan gelecek).

## 139 · Hacim Göstergesi (2026-12-15)
- **ABD listeleri ve Özet:** kurulumlar hacim oranına göre sıralanır (veri yoksa eski puan); trade satırında "Hacim 2,1×" bilgisi. BIST/kripto değişmedi. Yalnız arayüz; gece analizinden sonra dolar.

## 138 · Hacim Sırası (2026-12-15)
- **Motor (ABD):** listeler eski puana göre değil, kırılım günü hacminin 20 günlük ortalamaya oranına göre sıralanıyor. Sınama 1990–2026: her gün en hacimli 3 kurulum dört on yılın hepsinde ortalamayı geçti (10 gün +0,01…+0,08R, 40 gün +0,02…+0,12R); eski puan her on yılda eksi. Gece analizinden sonra görünür; arayüzdeki sıralama Tasarım'dan gelecek.

## 137 · Kısa Vade Ekranı (2026-12-15)
- **İşlemler (ABD):** günlük pencere "Kısa vade (10 gün)" adıyla, günlük mumlar · kapanışta AL · en çok 10 iş günü. Haftalık sekmesi kurulum ve açık takip kaydı yokken gizli.
- **Takip:** hedefi aşıp devam eden pozisyonda "HEDEF AŞILDI · İZLENİYOR" rozeti, yükseltilmiş stop ve yeni bitiş tarihi. Takipte AL/TUT olan kurulumun listede ve Özet'te ana rozeti o tavsiye.
- Saatlik tarama bölümü kaldırıldı. TR ve EN. Yalnız arayüz.

## 136 · Hedefte Devam Bildirimi (2026-12-15)
- **Bildirim:** 2. hedefi aşıp devam eden pozisyonda stop yükseldiğinde bildirim ("hedefte devam — H2 aşıldı, stop … yükseldi"), uygulama içi ve ntfy, her yeni stop için bir kez. Bildirimler sayfasında HEDEFTE DEVAM. Kaldırılan saatlik taramanın okunması bildirimlerden çıkarıldı.

## 135 · Kısa Vade (2026-12-15)
- **Motor (ABD), erdem'in kararı ("Evet, kısa vadeyi günlük muma çevir"):** günlük pencere artık günlük mum kurulumu; kapanışta AL, 10 iş günü, SPY şartı yok (sınama 2022–26: işlem başı +0,10R). 4 saatlik haftalık pencere boşaldı (açık takip kayıtları süresi dolana kadar sürer). Saatlik tarama kaldırıldı.
- **Hedefte devam:** 2. hedef görüldüğünde kapanış 20 günlük üssel ortalamanın üstündeyse pozisyon kapanmaz; stop 1. hedefe, sonra izleyen stopa çekilir (sınama: 10 günlükte +0,044R → +0,050R, 40 günlükte +0,147R → +0,162R). 16 Ara ve sonrası açılan kayıtlarda geçerli.
- Gece analizinden sonra görünür; arayüz karşılığı Tasarım'dan gelecek.

## 134 · Bildirim Çevirisi (2026-12-15)
- **EN modu:** Portföy'deki bildirim sayacı ve Bildirimler sayfası tamamen İngilizce (gün başlıkları, filtreler, not). Yalnız arayüz.

## 133 · Bildirim Zili (2026-12-15)
- **Üst çubuk:** ⚙ yanında 🔔 zil ve okunmamış bildirim sayısı; her ekrandan Bildirimler sayfası açılır. Portföy'deki bağlantı duruyor. Yalnız arayüz.

## 132 · Risk Kutusu (2026-12-15)
- **ABD listeleri:** puan kutusu yerine renkli risk kutusu (Düşük/Orta/Yüksek/Çok yüksek); satır altında "Risk: … · stop olursa kayıp % · kaldıraç". Özet, Takip ve hisse sayfasında da Puan yerine Risk. TR ve EN. BIST/kripto değişmedi. Risk verisi gece analizinden sonra dolar; o zamana kadar puan eskisi gibi görünür.

## 131 · Risk Etiketi (2026-12-15)
- **Motor (ABD), erdem'in kararı ("Gizle, risk etiketi göster"):** her kurulumda risk seviyesi (Düşük/Orta/Yüksek/Çok yüksek) ve nedeni (stop olursa kayıp %, kaldıraç ve erime, ters ETF, küçük şirket/zarar/oynaklık). Liste puanı sınamada sıralama yapmadığı için gizlenecek. Arayüz kısmı Tasarım'dan gelecek; veriler gece analizinden sonra dolar.

## 130 · Bildirimler (2026-12-15)
- **Bildirimler sayfası:** son 14 günün kırılımları (güne ve pencereye göre gruplu, uzun gruplar katlanır) ve portföy/fiyat alarmları tek yerde; satıra dokununca hisse açılır. Portföy sayfasının üstünde "🔔 Bildirimler · N yeni" bağlantısı.
- Telefon ve ntfy bildirimine dokununca ilgili hisse (birden çok kırılımda Bildirimler sayfası) açılır.

## 129 · İzleme Bandı (2026-12-14)
- **Günlük pencere:** SPY 200 günlük ortalamanın üstündeyken günlük liste İZLEME rozeti ve açıklama bandıyla gösterilir (AL değil). Günlük tutma süresi 10 iş günü. "Bugün gün içi AL" bölümü saatlik taramanın sonuçlarını gösterir. Yalnız arayüz.

## 128 · Gün İçi Bildirim (2026-12-14)
- **Kırılım bildirimi:** saatlik taramada AL olan kurulumlar için de bildirim (uygulama açıkken 15 dakikada bir ve uygulamaya dönünce; kapalıyken ntfy). Aynı kurulum için gece ve gün içi 5 gün içinde tek bildirim. Liste boşken bildirim gitmez.

## 127 · Günlük Kural (2026-12-14)
- **Motor (ABD), erdem'in kararı:** günlük pencerede AL yalnız S&P 500 (SPY) 200 günlük ortalamanın altındayken; kapanışta hemen, 10 iş günü tutulur (sınama: SPY altında +0,29R, üstünde −0,03R). SPY üstündeyken günlük liste yalnız izleme, takibe girmez.
- **Saatlik tarama:** ABD seansında saat başı günlük pencere taraması (yalnız SPY 200 altındayken AL üretir); gün içi AL'lar gece takibe eklenir.
- Gece analizinden sonra görünür; arayüzdeki izleme görünümü Tasarım'dan gelecek.

## 126 · Ters ETF Ayıklama (2026-12-14)
- **Motor (ABD):** ters ETF'ler (−1x/−2x/−3x) aylık ETF listesinden çıktı (sınama 83 ETF, 2022–26: aylık ETF ortalaması +0,15R → +0,24R, iki dönemde de iyi). Kaldıraçlı ETF kurulumlarının gerekçesine "zamanla erime" notu eklendi. Gece analizinden sonra görünür.

## 125 · Takip Metni (2026-12-14)
- **Takip açıklaması:** BIST ve kriptoda da ABD ile aynı kural metni ("Ne zaman AL?" her piyasada; "teknik bozuldu" ifadesi kalktı). TR ve EN. Yalnız arayüz.

## 124 · Sabit Takip (2026-12-14)
- **Takip (ABD):** AL anı: aylık pencerede kırılım günün kapanışında hemen AL; günlük/haftalıkta kırılımdan sonra fiyat giriş seviyesine dönünce AL (sınama: +0,227R → +0,251R). Stop açılışta boşlukla geçilirse çıkış açılış fiyatından sayılır.
- **Takip (BIST, kripto):** ABD ile aynı tek kurala geçti; "teknik bozuldu" çıkışı kalktı, günlük pencere de takipte (sınama 120 varlık, 2017–2025: dört durumun dördünde önde, BIST aylık +0,31R → +0,37R).
- **Arayüz:** takip açıklamasında "Ne zaman AL?" kuralı. Gece analizinden sonra görünür.

## 123 · Bilanço Opsiyonu (2026-12-14)
- **Opsiyon:** yeni "Bilanço öncesi (kısa süreli)" bölümü: teknik olumlu, son 4 bilançonun en az 3'ünde yükselmiş ve bilançosu 30 gün içinde olan hisselerde ~%5 yukarı call; bilanço ertesi günü satılır. Sınamada avantaj kanıtlanmadı (2.221 bilanço: −%0,9 / −%4,2), bölüm başında bu yazar; erdem'in isteğiyle eklendi.
- Her öneride risk kategorisi ve puanı (1–5 düşük, 6 orta, 7–8 yüksek, 9–10 çok yüksek) ve risk düğmeleri; kartlar kısaldı, uzun metin "Açıklama" altında.

## 122 · Takip Rozeti (2026-12-14)
- **İşlemler:** günlük pencerede de Takip sekmesi. Takip satırında BEKLE / AL / TUT rozeti, "giriş bugün" notu, tek cümlelik tavsiye; stop, H1, H2 yanında girişe göre %. Liste kartında "Takip: AL/TUT/BEKLE" etiketi.
- ABD takip açıklaması yeni kurala göre güncellendi; EN modda takip ve giriş ekranı çevirileri düzeltildi. Yalnız arayüz; günlük takip verisi gece analizinden sonra gelir.

## 121 · Kırılım Bildirimi (2026-12-14)
- **Bildirim:** gün sonu analizinde girişi gerçekleşen (BEKLE → AL) takip kurulumları için pencere başına tek bildirim (uygulama içi; uygulama kapalıyken ntfy). Ayarlar'da "Kırılım bildirimi" ile kapatılabilir.
- **Portföye ekle:** takipte girişi olmuş hissede giriş, stop ve hedefler takipteki seviyelerle dolar.
- Alarm mesajlarında Türkçe sayı biçimi (1.234,56).

## 120 · Takip Kuralı (2026-12-14)
- **Motor (ABD):** işlem takibi tek kurala geçti. Günlük kurulumlar da takibe girer (3 iş günü; haftalık 10, aylık 40). Kurulum ertesi gün listeden düşse de süresi dolana kadar takipte kalır. Her kayıtta durum: BEKLE (giriş gelmedi), AL (giriş bugün geldi), TUT (pozisyon açık), KAPANDI. Giriş gelmiş kayıt BEKLE'ye dönmez.
- "Teknik bozuldu" çıkışı ABD'de kaldırıldı; tek çıkış stop. Sınama: aylık işlem başına +0,20R → +0,26R, haftalık +0,07R → +0,10R. BIST/kripto eski kuralla devam eder.
- Gece analizinden sonra görünür.

## 119 · Davetle Giriş (2026-12-14)
- **Üyelik:** davet linkine dokununca yalnız "Ad soyad" yazıp "Gir"e basılır; e-posta, telefon ve onay kutusu kalktı. Eski e-postalı üyeler "Giriş yap" ile devam eder. iPhone Safari'de linkle açılınca "Ana Ekrana Ekle" yönergesi ve "Kodu kopyala" düğmesi çıkar. Davet linki yine tek kullanımlık ve 10 dakikalık. Yalnız arayüz.

## 118 · Opsiyon Fiyat Aralığı (2026-12-14)
- **İşlemler → Opsiyon:** 1 kontrat fiyatı için "En az $" ve "En çok $" kutuları + Göster düğmesi; boş kutu sınırsız. Hazır aralık düğmeleri kutuları doldurur, Tümü temizler. Riskli ucuz bölüme de uygulanır; aralıkta öneri yoksa en yakın fiyatlar yazılır.
- **Motor:** filtre için tüm geçerli adaylar listeye girer (en çok 48). Liste gece analizinden sonra dolar.

## 117 · Opsiyon Fiyat Filtresi (2026-12-14)
- **İşlemler → Opsiyon:** "1 kontrat fiyatı" düğmeleri (Tümü, 0–300, 300–500, 500–1.000, 1.000–1.500, 1.500–2.000, 2.000–3.000, 3.000–5.000, 5.000$ üstü); her düğmede öneri sayısı. Seçim bugünkü önerilere ve riskli ucuz bölüme uygulanır; kartta "1 kontrat: X$" yazar; boş aralıkta öneri olan aralıklar gösterilir.
- **Motor:** öneri adayları fiyat aralıklarına dağıtılarak aranıyor (aralık başına en çok 6). Liste analizden sonra dolar.

## 116 · Geniş Grafik (2026-12-14)
- **Gelişmiş grafik:** çok gösterge açıkken alt bölmeler ana grafiği artık sıkıştırmıyor; fiyat grafiği yüksekliğin yarısından fazlasını (~%55) koruyor. 1–3 göstergede değişiklik yok. Yalnız arayüz.

## 115 · Gösterge Rehberi (2026-12-14)
- **Gelişmiş grafik:** 37 göstergenin hepsinde ⓘ ile açılan kısa kart: "Ne gösterir?" ve "Nasıl bakılır?" (TR/EN), altında "tek başına al-sat sinyali değildir" notu. Bölme değerleri ve sağ eksen kısaltılmış (50,45M gibi). AVP göstergesinin hep 0 çıkması düzeltildi. Yalnız arayüz.

## 114 · Bölmeler (2026-12-14)
- **Gelişmiş grafik:** Eklenen gösterge bölmeleri en altta; boyları gösterge sayısına göre ayarlanıyor ve toplamı ekranın en çok %45'i, ana grafik en az %55 kalıyor. Araç çubuğunda ⇕ "Bölmeler/İnce" düğmesi; bölme çizgisi sürüklenebiliyor. Hiçbir gösterge eksilmedi. İngilizcede mesai dışı etiketi düzeltildi. Yalnız arayüz.

## 113 · Temiz Haber (2026-12-14)
- **Kripto haberleri:** Kriptoda artık süzülmüş haberler var: yalnız güvenilir yayıncılar (Google Haberler, TR + EN); dolandırıcılık, ön satış, fiyat tahmini ve sponsorlu içerik eleniyor. Haberler sayfasında kriptoda "Coinler" sekmesi; süzgeçsiz canlı haber eklenmiyor. Yeni analizle dolar.

## 112 · Toplu (2026-12-14)
- **Gelişmiş grafik:** Telefon yatayken araçlar solda dikey sütun, grafik alanı büyüyor, döndürünce düzen yenileniyor; göstergeler paneli sıkı ızgara; OHLC kutusu yalnız dokununca. Sade grafik yatayda ekranı dolduruyor; dikey sürükleme sayfayı, yana sürükleme grafiği kaydırıyor. Hiçbir gösterge ya da araç çıkarılmadı.
- **Portföy stopları:** "Ne için aldın?" seçimi seviyeleri belirliyor: trade pozisyonlarına artık uzun vade kademe stopu (fiyatın ~%19 altı) önerilmiyor, o pencerenin sınanmış kurulum seviyeleri öneriliyor. Eski pozisyonlarda stop çok uzaksa "STOP UZAK" uyarısı ve önerilen stop çıkıyor; senin girdiğin değerler değişmiyor.

## 111 · Kolay Üyelik (2026-12-14)
- **Üyelik:** Kayıt, giriş ve yönetici ekranlarında kısa açıklamalar; Üyeler sayfasında 3 adımlık "Nasıl çalışır?" ve durumların anlamı. Üye olmayan telefonda uygulamanın bir an görünüp sonra kayıt ekranının gelmesi giderildi (önce "Yükleniyor…"); Üye ol / Giriş yap arası geçiş beklemeden. Yalnız arayüz.

## 110 · Kripto Haber Notu (2026-12-14)
- **Haberler:** Kripto seçiliyken boş listede "Haber yok." yerine neden boş olduğu yazıyor (haber yalnız ABD ve BIST için toplanıyor). Yalnız arayüz.

## 109 · Tam Çeviri (2026-12-14)
- **İngilizce:** Başlık kartı tam cümle çeviriyle (ABD, BIST, Kripto); kripto piyasa/BTC kuralı satırları; BIST ve kripto sektör adları İngilizce; haber başlıkları kendi dilinde kalıyor (yarım çeviri yok). Yalnız arayüz.

## 108 · Tek Dil (2026-12-14)
- **İngilizce:** Genel görünümdeki pazar rozeti İngilizce modda İngilizce ("CRYPTO"); Haberler → Portföyüm boş mesajı dile göre. Yalnız arayüz.

## 107 · English+ (2026-12-14)
- **İngilizce:** Boş portföy mesajı İngilizce modda İngilizce ("Crypto portfolio has no positions."). Yalnız arayüz.

## 106 · English (2026-12-14)
- **İngilizce:** Çelişki taramasında kalan çeviri eksikleri giderildi ("En çok N işlem günü", Ayarlar'daki Yöntem satırı, ABD uzun vade Ekleme satırı) ve liste açıklamaları İngilizce. Yalnız arayüz.

## 105 · Kendi Grafiğimiz (2026-12-13)
- **Gelişmiş grafik:** TradingView bağlantısı kalktı. "⛶ Gelişmiş" düğmesi her piyasada (ABD, BIST, kripto) uygulamanın kendi tam ekran grafiğini açıyor: 37 gösterge, 18 çizim aracı (trend, kanal, Fibonacci, not, kalem…), mıknatıs, geri al; çizimler ve göstergeler hisse başına telefonda saklanıyor. Grafiğe dokununca dışarı gitmiyor. Analiz dışı hisselerde "veri yok" yazar. Lisans gereği grafik kütüphanelerinin atfı Ayarlar'ın altında.

## 104 · Tek Karar (2026-12-13)
- **Tutarlılık:** Hisse sayfası nereden açılırsa açılsın tek karar gösteriyor (listenin kararı esas, genel teknik görünüm ikinci satırda); İngilizce düzeltmeleri; işaretsiz 0. BIST/kriptoda genel kararı ALMA olan ya da ↓↓↓ gösteren kurulumlar artık en iyi kurulumlarda değil, Riskli'de (sınama: ortalama sonuç değişmiyor; analizle yansır).
- **Gelişmiş grafik:** Hisse sayfasında ve Analiz'de "Gelişmiş" düğmesi tam ekran TradingView grafiği açıyor (göstergeler, çizim). ABD ve kripto için; TradingView'in gömülü grafiğinde BIST verisi olmadığı için BIST'te düğme yok. Grafik güvenlik için ayrı çerçevede açılıyor.
- **Düzen:** Özet'te kurulumlar kısa satır ("Ayrıntılı göster" eski kartları getiriyor), hisse sayfasında düğmeler tek satırda, listelerde açıklamalar tek "ⓘ Bu liste nasıl çalışır?" kutusunda. Hiçbir şey kaldırılmadı.

## 103 · Opsiyon Netliği (2026-12-13)
- **Opsiyon:** Kartlarda iki ayrı etiket: "Vadede kârda olma ihtimali" ve "Geçmiş sınamada kârla kapanan (takip kuralıyla)"; İngilizce modda opsiyon sayfası tamamen İngilizce; yüzdeler doğru işaretle yazılıyor. Yalnız arayüz.

## 102 · Hızlı Açılış (2026-12-13)
- **Açılış:** Uygulama sürümü yenilense de son analiz önbellekten hemen gösteriliyor, güncel veri arkadan geliyor (önceden sürüm farkında önbellek atlanıyor, açılış yavaşlıyordu). Yalnız arayüz.

## 101 · Riskli Ucuz Opsiyon (2026-12-13)
- **Opsiyon:** Opsiyon sayfasında yeni "Riskli ucuz opsiyonlar (uzun vade)" bölümü: yaklaşık 1 yıl vadeli, fiyatın %20 üstünde call; son 4 bilançoda beklentiyi aşmış şirketler; en çok 6 öneri, risk 9–10. Piyango gibi: ortanca işlem primin tamamını kaybediyor, kazanç az sayıda çok büyük işlemden ve piyasa yükselişinden geliyor. Takip: +%200'de yarısını sat. Yeni analizle dolar.

## 100 · İşlemlerde Opsiyon (2026-12-13)
- **Opsiyon:** ABD veya Genel seçiliyken İşlemler'de beşinci alt sekme "Opsiyon" (Günlük / Haftalık / Aylık / Riskli / Opsiyon). ⚙ girişi de duruyor. BIST ve Kripto'da yok.

## 99 · Opsiyon Girişi (2026-12-13)
- **Opsiyon:** ⚙ ekranının en üstünde "Sayfalar → Opsiyon önerileri (ABD)" düğmesi (hangi piyasa seçili olursa olsun); opsiyon sayfasında "‹ Geri".

## 98 · Opsiyon Onarım (2026-12-13)
- **Opsiyon:** Öneriler analizin başında hesaplanıyor (sonda veri kaynağı yanıt kesiyordu); boş gelen veri iki kez yeniden deneniyor; o gün veri gelmezse son öneriler tarihiyle gösteriliyor.

## 97 · Yumuşak (2026-12-13)
- **Davet linkleri:** Link 10 dakika geçerli. Linkler Ayarlar → Üyeler'de kapalı duran "Davet linkleri" bölümünde: aktifler kalan dakika ve Paylaş ile, kullanılanlar kimin kullandığıyla; süresi dolanlar siliniyor.
- **Akış:** Sekme, sayfa ve piyasa geçişleri kısa solma ve hafif kaymayla; açılan kutular yumuşak; sayfa yerinde güncellenirken başa zıplamıyor. "Hareketi azalt" açıksa animasyon yok. Yalnız arayüz.

## 96 · Opsiyon (2026-12-13)
- **Yeni Opsiyon sayfası (ABD):** Günlük en çok 12 call önerisi; her biri için risk puanı (1–10), piyasanın örtük oynaklığına göre kâr olasılığı, başabaş fiyatı ve geçmiş sınamada aynı tip işlemlerin sonucu (kârda kapanan oranı, ortalama, ortanca). Portföye eklenen opsiyonlar her gün takip edilir: +%50'de yarısını sat, +%100'de kalanın yarısını sat, isteğe bağlı −%30'da kademeli al. Sınamada opsiyonların çoğu zararla kapandı; kazanç az sayıda büyük kârdan geliyor. Önerilerin canlı başarısı henüz kanıtlanmadı. Yeni analizle (~1 saat) dolar.

## 95 · Sabit Menü (2026-12-13)
- **Hata düzeltmesi:** iPhone'da kaydırırken alt menünün ekranın ortasında kalması giderildi; menü görünen alanın altına hizalanıyor. Yalnız arayüz.

## 94 · Yerli (2026-12-13)
- **BIST ekranı:** BIST seçiliyken ABD haberleri çekilmiyor; Haberler → Portföyüm seçili piyasaya göre süzülüyor; Uzun vade'de yalnız ABD'ye ait alt sekmeler (Büyük kırılım, KEY portföyü, Büyük yatırımcılar) BIST'te gizli. Yalnız arayüz.

## 93 · GYO Ayarı (2026-12-13)
- **BIST uzun vade:** GYO'lar değer artışı kazancı ayıklanmış esas faaliyet kârıyla, kendi içlerinde ve NAV iskontosu dahil sıralanıyor (sınama 2009–2025: yıllık %15,4, önceki %14,5; en kötü yıl −19,5, önceki −21,6). Liste ~17'den ~11'e iner. Yeni analizle (~1 saat) yansır.

## 92 · Kendi Yüzdem (2026-12-13)
- **Portföy:** Pozisyon kartında Stop, H1 ve H2'nin sizin alış fiyatınıza göre yüzdesi. Yalnız arayüz.

## 91 · Yüzde (2026-12-13)
- **Trade kartı:** Stop, H1 ve H2'nin yanında girişe göre yüzde; Plan'da satır başına yüzde ve "ikisi de gelirse ortalama" satırı (short'ta ters yön). Yalnız arayüz.

## 90 · Kalkan (2026-12-13)
- **Güvenlik:** Uygulama yalnız izinli adreslerle konuşur (içerik güvenlik politikası); dış linkler yalnız http(s). Eski Drive paket kurulum adımı analiz iş akışından kaldırıldı.

## 89 · Kilit+ (2026-12-13)
- **Üyelik:** Davet kodları 16 karakter; kodu harcamak için kodun kanıtı gerekiyor, kod bildirimde açık yazılmıyor; süresi dolan kullanılmamış kodlar listeden düşüyor.

## 88 · Kilit (2026-12-13)
- **Üyelik:** Uygulamaya yalnız davetliler girer. Davet linki tek kullanımlık ve 7 gün geçerli; kullanılmış link başkasına iletilse de işe yaramaz. Mevcut üyeler ve sahibi etkilenmez; "Giriş yap" yalnız bilinen üyeye çalışır (liste, sahibi Ayarlar → Üyeler'i ilk açınca oluşur).

## 87 · Davet Linki (2026-12-13)
- **Üyelik:** Ayarlar → Üyeler'de "Davet linki oluştur" ve "Linki paylaş". Link tek kişilik; açan kişinin kayıt ekranı kod dolu gelir. Yalnız arayüz.

## 86 · Başa Baş (2026-12-13)
- **Süre sonu kuralı:** Tutma süresi dolduğunda işlem kârdaysa stop giriş fiyatına çekilir, 2. hedefe ya da bir süre daha izlenir (sınama: haftalık +0,075→+0,101R, aylık +0,236→+0,246R, günlük 0→+0,010R).
- **Takip:** "SÜRE UZADI" ve "BAŞA BAŞ" rozetleri; takip açıklamasında süre sonu metni.
- **Portföy:** "SÜRE DOLDU" kartı bu kuralı gösteriyor.
- Motor kısmı yeni analizle (~1 saat) yansır.

## 85 · Yol Gösterici (2026-12-13)
- **Portföy:** Her pozisyon için günlük yönlendirme: STOP ÇEK / TUT / DİKKAT / SÜRE DOLDU. Telefonda, sizin giriş fiyatınıza göre hesaplanır. Yalnız arayüz değişikliği.

## 84 · İşlem Günü (2026-12-13)
- **Tutma süresi tek tanım:** Günlük/haftalık/aylık işlemler 3/10/40 işlem günü tutulur (eskiden takipte 7/30 takvim günü). Motor (tutma.py, takip, swing raporu) ve ekrandaki takip kutusu aynı süreyi kullanır. Takip listesine yeni analizle yansır.

## 83 · Süre (2026-12-13)
- **Tutma süresi:** Her trade listesinin başında "Ne kadar tutulur?" satırı, kartlarda "Süre ≤N iş g.", hisse detayında "Planlanan süre". Yalnız arayüz değişikliği.

## 82 · Temkin (2026-12-13)
- **BIST uyarısı:** Trend aşağı ama model olumluyken "Ayı rejimi: yeni long açma" yerine turuncu "Temkinli: trend aşağı, model olumlu; alım listesi görünür, pozisyonları küçük tut" uyarısı. İkisi de olumsuzsa eski uyarı kalır. Yalnız arayüz değişikliği.

## 81 · BIST Kalite (2026-12-13)
- **BIST uzun vade:** Liste artık BIST'e özgü kalite skoruyla seçiliyor, alım kademesi şartı yok (17 yıllık sınamaya dayanıyor). Canlı veriyle deneme listesi 17 hisse. Düzenli sınamada kalite seçimi likit BIST'in gerisine düşerse eski kurala dönülecek.

## 80 · Kademesiz (2026-12-13)
- **ABD uzun vade:** "Fiyat alım kademesinde olsun" şartı, S&P 500 (SPY) 200 günlük ortalamanın üstündeyken kaldırıldı (kullanıcı kararı); piyasa ortalamanın altına inerse şart yeniden uygulanır (düşüş dönemlerini sınırlamak için). Temel skoru 70 ve üstü, trendi sağlam hisse listeye hemen girer; A1–A3 kademeleri kademeli alım seviyesi olarak görünmeye devam eder. Sınamada şartsız hal iki dönemde de daha çok kazandırdı.

## 79 · BIST Tarama (2026-12-13)
- **BIST uzun vade:** Temel veri artık bütün BIST hisseleri için yenileniyor (160 yerine ~700). Hisse sayısı TradingView'den alınıyor, dolar/avro raporlayan şirketler TL'ye çevriliyor, böylece değerleme puanı hesaplanabiliyor. Liste 10 hisseden kısayken şartı geçenler haftayı beklemeden girer. Kurallar değişmedi (alım kademesi şartı duruyor). Beklenen: liste 3-4 hisseden ~15'e.

## 78 · Açıklık (2026-12-13)
- **Boş short listesi:** Fırsat rejiminde "bu rejimde short açılmaz, liste bilerek boş" açıklaması.
- **Uzun vade:** Puan kutusunda yeni temel skor (makul fiyatlı büyüme; yoksa eski skor), sayfa altındaki ekleme/çıkarma notu yeni skora göre. Yalnız arayüz değişikliği.

## 77 · BTC Pusulası (2026-12-13)
- **Kripto başlığı:** Kripto Özet'te ve Genel'deki Kripto satırında başlık artık BTC kuralını gösterir ("Olumsuz (BTC kuralı: NAKİT)" / "Olumlu (BTC kuralı: TUT)"); 6 göstergeli model bilgi satırı olarak altta.
- **ABD açığa satış:** Piyasa "fırsat" rejimindeyken ABD short listesi boş kalır (motor değişikliği, yeni analizle yansır).

## 76 · Uyum (2026-12-13)
- **Çelişki taraması düzeltmeleri:** Açılışta yeniden yükleme döngüsü giderildi. Hisse karar kartı kararın kaynağını yazıyor, diğer zaman ufkundaki farklı görünümü de gösteriyor. Genel sekmesi pazar sekmeleriyle aynı model başlığını gösteriyor. Sınama kartı İngilizcede de doğru; küçük metin düzeltmeleri. Yalnız arayüz değişikliği.

## 75 · Tek Ses (2026-12-13)
- **Piyasa etiketi:** BIST'te (ve ABD'de) üstteki "Piyasa" başlığı artık "Piyasa yönü ve modeller" kartıyla aynı kararı gösterir. Endeksin 50/200 günlük ortalamaya göre konumu altında ayrıca yazar; ikisi ayrışırsa nedeni tek cümleyle açıklanır. Yalnız arayüz değişikliği.

## 74 · El Altında (2026-12-13)
- **Menü:** "Daha fazla" kaldırıldı; alt menü 6 sekme: Özet, İşlemler, Uzun vade, Portföy, Analiz, Haberler. Ayarlar sağ üstteki ⚙ simgesinde. Yalnız arayüz değişikliği.

## 73 · Tanıtım (2026-12-13)
- **Kripto tanıtımları:** 1.400'den fazla coinin ne olduğu Şirket sekmesinde; şirket açıklaması olan kayıt sayısı 11.500'ü geçti.
- **Uzun vade listesi rotasyonu:** Liste doluyken, puanı en zayıf üyeden belirgin yüksek (≥10) aday onun yerine geçer; haftada en çok 3 değişiklik. Alım kademeleri aynen gösterilmeye devam eder.
- **Motor düzeni:** ABD liste kuralları ayrı dosyaya taşındı; aylık listede puan bandı ataması düzeltildi (sınama kartı aylık +0,204R).

## 72 · Kırılım (2026-12-13)
- **Büyük kırılım:** Uzun vade sekmesinde yeni "Büyük kırılım" alt sekmesi: bütün ABD piyasasında uzun yıllık formasyon kırılımları taranır. Yalnız bilgi olarak gösterilir, AL sinyali değildir.
- **Şirket açıklamaları:** 9.880 ABD ve BIST şirketinin (606 BIST) ne iş yaptığı önceden toplandı; hisse sayfasındaki Şirket sekmesi artık neredeyse her hissede dolu. Kripto tanıtımları sonraki sürümde.
- **ABD işlem listeleri sıkılaştı:** "Orta" puanlı kurulumlar listeye girmiyor; günlük ve haftalık listede "tetik bekliyor" kurulumları çıkarıldı. Sınamada haftalık +0,056R → +0,074R, aylık +0,20R → +0,24R.
- **Uzun vade listesi yeni temel skorla:** "Makul fiyatlı büyüme" skoru (düşük değer/satış + gelir büyümesi). 70 üstü listeye girer, 40 altı çıkar. Sınamada iki dönemde de getiriyi sıraladı, eski skor sıralamadı. İlk çalışmada bazı eski üyeler çıkabilir.
- **Düzeltme (02:15):** İlk tam analiz puan satırındaki bir yazım hatası yüzünden durdu; düzeltildi, analiz yeniden başlatıldı.

## 71 · Davet (2026-12-13)
- **Üyelik:** Ayarlar → Üyeler'de "Kayıt için davet kodu gerekli" anahtarı ve "Davet kodu üret" düğmesi (XXX-XXX, paylaş). Açılınca yeni kayıt yalnız tek kişilik kodla olur, kodu olan onay beklemeden girer. Anahtar varsayılan kapalı; mevcut üyeler ve sahip etkilenmez.

## 70 · Tek Telefon (2026-12-13)
- **Üyelik:** Ayarlar → Üyeler'de "Her üyelik tek telefonda" anahtarı. Açılınca her üye son kullandığı telefona bağlanır; aynı üyelikle başka telefondan girilirse o telefon bekler, yönetici "Yeni telefona taşı" ile izin verir. Anahtar varsayılan kapalı, açılana kadar hiçbir şey değişmez. iPhone'da Safari ile ana ekran uygulaması ayrı telefon sayılır.

## 69 · Sekme (2026-12-13)
- **Hisse sayfası:** Hisseye hangi yoldan girilirse girilsin Şirket, Plan, Temel, Teknik, Analist ve Haberler sekmeleri görünür; verisi olmayan sekmede "veri yok" yazar. (Şirket açıklamalarının tüm hisselere yayılması ayrı bir işte, sonraki sürümde.)

## 68 · Anahtar (2026-12-13)
- **Üyelik düzeltmesi:** Telefonunda GitHub anahtarı kayıtlı olan uygulama sahibi artık üyelik ekranına takılmadan doğrudan girer (Pusula'da yönetici anahtarı olmayan sahip kayıt ekranında kalıyordu).

## 67 · Pusula (2026-12-13)
- **Görünüm:** TradingView/Midas havasında yeni yazı tipi, renkler ve başlıklar. Al/sat/tut uyarıları 6 rozete indi, grafik sade açılıyor (Detaylı düğmesiyle tam görünüm).
- **ABD piyasa yönü:** Tepe/dip uyarısı artık büyüme-trend kuralından geliyor (S&P 500 200 günlük ortalamanın altında ve işsizlik 12 aylık ortalamasının üstündeyse "tepe, çık"). Görülmemiş yıllarda yıllık %8,3 / en derin düşüş −%34; önceki kural %7,6 / −%49.
- **Kripto:** BTC 50 günlük ortalamanın altındayken kripto kurulumları ana listelerden çıkıp "Riskli" bölümüne geçer; Özet'te BTC/ETH tut/nakit kartı, satırlarda "50G ↑/↓" etiketi. Kapı kapalıyken Günlük/Haftalık/Aylık listelerin boş olması beklenen durumdur.
- **BIST canlı fiyat:** Uygulama açıkken BIST fiyatları telefondan doğrudan TradingView'den 30 saniyede bir yenilenir (ücretsiz kaynaklar gibi ~15 dk gecikmeli); TradingView çalışmazsa seans boyunca dakikada bir güncellenen yedek bot devreye girer. Önceden fiyat 1,5 saate kadar bayat kalabiliyordu.
- **Uzun vade grafiği:** ABD hisse detayında "Uzun" düğmesi: 1980'e uzanan aylık grafikte 5-40 yıllık çanak ve fincan-kulp formasyonları (kenar, dip, kırılım, hedef). Sınamada kırılım sonrası getiri sıradan aylardan iyi çıkmadığı için yalnız bilgi olarak gösterilir, AL sinyali değildir. BIST ve kriptoda henüz veri yok.
- **Portföy:** Portföy ve alarmlar GitHub'a kendiliğinden gönderilir, düğmeye basmak gerekmez.
- **Üyelik:** Kayıt ekranı açıldı. Yeni kullanıcı ad ve e-postayla bir kez üye olur; Ayarlar → Üyeler'de liste, onay ve kaldırma.
- **Hız:** Yalnız arayüz değişen sürümler ~2 dakikada yayına çıkar (motor değişiklikleri yine tam analiz, ~1 saat).

## 65 · Birlik (2026-12-12)
- İlk birleşik sürüm: kolların işleri tek dalda toplandı.
- **Portföy:** Kademeli alım, pozisyon kapatma ve gerçekleşen kâr/zarar, fiyat alarmı, yedek indir/yükle, gün sonu özeti; arka plan alarmlarında kaçan/tekrarlanan bildirim düzeltildi.
- **Tasarım:** Kısa Özet, 5 sekmeli alt menü, sade Ayarlar ("Gelişmiş" bölümü), yeni sürüm uyarı bandı.
- **BIST/Kripto:** BIST evreni TradingView'dan genişledi (625 hisse), KAP bildirimleri haber olarak geliyor, kripto listesinde kopya eleği düzeltildi.
- **Motor:** Formasyonlara ikili dip ve TOBO eklendi (henüz ekranda gösterilmiyor); önbellek dosyalarının kaydedilmeme hatası düzeltildi.

## 63 ve öncesi
- Tek paket dönemi (Drive). Ayrıntı yok.
