# Portföy sekmesinin içeriği: Agresif + Tema, alım etiketi, tutar önerisi (23 Ara 2026)

İstek (erdem, 23 Ara): 23:06 agresif sektörel uzun vade portföyü; 23:08 en az gereken para; 23:21 "alım zamanı geldiğinde uyarı ver, kademeli alım al tut gibi; yüksek potansiyel listesinden de alabilirsin"; 23:24 Tema + Agresif ayrı "Portföy" sekmesi, nakit ve para olarak öneri, "hemen yayınla". Menü Tasarım'da, yayın Koordinatör'de.

## Bu daldaki dosyalar
- `engine/agresif_pf.py`: 40 hisse / 9 bölüm (24 Ara, aşağıda), tek veri kaynağı. 23 Ara sürümü: HALO ve "Yarının işleri" (INFQ XE FRVO BEAM %2, LPTH HSAI %1) girdi; RXRX, MBLY, TTMI çıktı; ABCL %2, SNDK CRDO CLS S %4. `BOZULAN`: tezi bozan olay elle yazılır, ekranda TEZ BOZULDU çıkar.
- `docs/agresif-pf.js`: `agParaHTML()` tutar önerisi, `agPfHTML()` Agresif bölümü, `agEnAzHTML(M)` en az para, `agEtiket(t)` ortak etiket, `agBildir()` uyarı. BIST ve kripto görünümünde bölümler boş döner.
- `tests/agresif_pf.cjs`: kanca yaması uygulanmadan geçmez.

## Kurallar
- Etiket: `uzun_akis.oneri` (Haftalık öneriler kuralı), değişmesi için 3 kapanış. İZLE burada BEKLE diye yazılır. Tema, Agresif ve Haftalık öneriler'de aynı hisse aynı etiketi taşır (`haftalik_esitle`). Elinde varsa TUT; satma nedeni yalnız `BOZULAN` ile gelir.
- Uyarı: BEKLE'den alıma geçince hisse başına bir kez (30 gün); eldeki hisseye gitmez. Mevcut "Kırılım bildirimi" ayarına bağlı.
- Tutar: tamsayı cent. AL payın tamamı, KADEMELİ 1/3, BEKLE 0. Etiketi alım ama fiyatı o gün iki ortalamanın altına inen hisse de alınmaz. Nakit = BEKLE payı + KADEMELİ'nin kalanı + adetten artan. Şimdi + nakit = girilen tutar. Adet aşağı yuvarlanır. Para planı ABD kuralı "Çık" ise alım 0. Yarı yarıya bölüşüm ve nakit oranı sınanmadı; ekranda yazıyor.

- Yarının işleri (erdem 23:30, "bugün değil yarın önemli işler"): tek hisse en çok %2, bölüm en çok %10; `denetle()` zorlar. `GEREK`: her birinde ne olmalı, ne zaman belli olur.
- Üstüne ekle (erdem 23:31, trade kazancı uzun vadeye): yeni para, hedefinin altında kalan ve o gün alım etiketi olan hisselere gider, satış yok, kalanı nakit. Trade türündeki pozisyonlar sayılmaz. Sınanmadı. Sonraki yayına kalan: kapanan işlemlerden net kârı otomatik okumak (şimdi yalnız uyarı metni var, tutarı kullanıcı yazar).

- Kâr zinciri (erdem 23:38 "Olur"; sonraki sürüm): trade kârı %50 Tema, %30 altın+gümüş (80/20), %20 Agresif. Agresif bütün birikimin %20'sini geçerse aşan kısım 50:30 oranıyla Tema ve metale. Uzun vade kârı satılmaz. Bütün oran ve yönler `ZINCIR` sabitinde. 80/20 dayanağı: GLD/SLV 2006-2026, yalnız altın %8,2/−%46, 80/20 %7,9/−%51, 50/50 %7,0/−%59. Sınama (2011-2026, zincir/rapor.md, düzen f): bizim liste %19,2/−%32 (şişik), S&P üyeleri %8,5/−%22; baştan SPY %14,2/−%34. Üstünlük kanıtlı değil; ekranda yazıyor. Agresif sepet vekille ölçüldü, altın/gümüş yarı yarıya alındı (80/20 zincir içinde denenmedi).

## Şirket incelemesi (erdem, 24 Ara 00:21 TR: "yaptığı işleri oku, ne kadar satıyor, birden fazla müşterisi var mı, haberleri oku")
- 46 şirket SEC 10-Q/10-K, şirket duyurusu ve son 3 ayın haberiyle okundu. `INCELE`: seviye (3 güçlü, 2 orta, 1 zayıf) + müşteri satırı, ekranda görünür. Zayıf yalnız "Yarının işleri"nde ve en çok %1; `denetle()` zorlar.
- Çıkan: SYM (gelirin %87'si Walmart), ABCL (ürün satışı yok, bir ilacını 1. fazdan sonra bıraktı, son aşama 2027'de başlıyor), UUUU (zarar büyüyor, VAC alımı için para ve yeni hisse gerek). Giren: MU 5, POWL 4, GKOS 3, TER 3, OUST 2.
- Pay değişen: FPS 4→5, DCTH 2→3; SNDK CRDO ONTO 4→3, NBIS SEI CAI 3→2, RKLB 5→4, KTOS HAWK 4→3; LPTH HSAI 1→2, INFQ XE BEAM 2→1.
- HATA DÜZELTİLDİ: "Walmart dışı sipariş defteri 22,3 milyar $" yanlıştı. 10-K: defterin ~%47'si Walmart, 11,5 milyar $'ı kendi ortak girişimi. Aynı yanlış `engine/key_pf.py` 103-105 ve `key_pf_en.py` 56'da (Tema portföyü) duruyor; dosya sahibi Uzun vade düzeltmeli.
- Teyit edilemeyen: ONTO müşteri payları, S'nin en büyük bayisi, SEI'nin 3. çeyrek müşteri payı, CAI'nin 5 Kasım düşüşünün nedeni.
- 23 Ara kapanışıyla en az tutar 15.730 $ (zorlayan MU), etiketler AL 9, KADEMELİ 10, BEKLE 14.

## Küçük şirketler (erdem, 24 Ara 01:00 TR: "gen çalışmaları, fiziksel ai, uzaydan da küçük ama büyüme potansiyeli yüksek şirketler ekleyelim")
- "Küçük" sınırı benim seçimim: piyasa değeri ~0,3–5 milyar $, günlük işlem en az 10 milyon $. 134 şirketin SEC verisi tarandı, öne çıkanların 10-Q'su ve haberleri okundu.
- Giren (%12): gen CRSP 2, CDNA 2, PGEN 1; fiziksel yapay zekâ ALNT 2, AMPX 1; uzay BKSY 2, PL 2.
- Yer açmak için birer puan inen: SNDK CLS VST FPS STRL POWL RKLB HAWK NTRA CAI NOVT S. "Yarının işleri" %10 tavanı değişmedi; yeni gelenler satışı olan ya da onaylı ürünü bulunan şirketler, o bölüme girmedi.
- Alınmayan: LUNR (büyüme satın almadan, kendi işi +%6; Ay görevi 2027'ye kaldı), FLY (9 ayda ~270 milyon $ nakit yaktı), VOYG (borç ve zarar), PRCT (çeyrekte 26,5 milyon $ zarar, toplu dava), VCYT (test sayısı beklentinin altında, bir ayda −%37), NTLA STOK QURE (satış yok), AGLT (9 ayda 360 bin $ gelir), SERV RR KITT (küçük satış), RDW YSS (büyüme yok).
- Dikkat: PGEN'in rakibi VOCERYQ (Inovio) Kasım başında hızlandırılmış FDA onayı aldı. PL müşteri payları (%17, %10) basından, 10-Q'dan teyit edilemedi. CDNA patent temyizi karara bağlanmamış görünüyor (karar haberi bulunamadı).

## En az parayla alım tablosu (erdem, 24 Ara 01:04 TR)
- `agEnAzPlan(M)`: "En az gereken para" kartında iki katlanır tablo (tam adet, kesirli adet), Agresif ve Tema için. Hesap `uvPara.dagit`; satırlar + artan nakit = toplam. app.js ve portfoy-araci.js'e dokunulmadı.
- Kesirli en az tutar artık adet yuvarlandıktan sonra da her emrin 1 $'ı geçtiği ilk tam dolar (100 $ yetmiyordu, Agresif 103 $, Tema 52 $).
- 23 Ara kapanışıyla en az tam adet: Agresif 16.610 $ (zorlayan MU); Tema 11.430 $ (22-23 Ara fiyatları, zorlayan GEV).

## 252 sonrası düzeltmeler (24 Ara)
- Tema en az tutarı canlıda 11.430 yerine 22.750 $ çıkıyordu. Neden: `uvDagit` artan parayı payı zaten dolu hisselere de veriyordu; bu hisse +%20'yi aşınca o tutar elenip arama bir sonraki uygun tutara, iki katına atlıyordu. ±%2 fiyat oynamasında eski hesap Tema 10.790–23.710 $, Agresif 15.920–26.840 $ veriyordu.
- Düzeltme `docs/portfoy-araci.js` (Portföy aracı kolunun dosyası, Genel Müdür isteğiyle; sahibine not): ağırlıklı portföyde artan para bir hisseyi hedefin +%20'sinin üstüne çıkarmaz, nakit kalır; en az tutar doğrudan 10 $'a yuvarlı tutarda sınanır. Eşit ağırlıklı "Bu portföyü kur" aynı.
- Etiketi hesaplanamayan (200 günden kısa geçmiş) hisse BEKLE değil VERİ YOK yazar: Agresif'te HAWK, FRVO, XE; Tema'da SPCX. Parası ayrılır, alım yapılmaz.

## Sınama
- Etiket üstünlük göstermedi (AL, 12 ayda −2,2 puan).
- Kademeli (3 eşit parça, 0/21/42 gün) ile tek seferde, 982 hisse, 2011-2025, 252 gün: %16,3 / %17,9; ortalama en kötü düşüş −%18,3 / −%19,5. Kademeli getiriyi biraz düşürür, düşüşü biraz azaltır. Hisse havuzunda batanlar eksik, bekleyen nakde faiz sayılmadı.

## Başka kolların dosyaları: `agresif-portfoy-kanca.patch`
`git apply docs/notlar/agresif-portfoy-kanca.patch`, sonra `node tests/agresif_pf.cjs`.
- Tasarım, `docs/app.js`: cpfHTML kancası, wanted(), keyAct() ilk satırı, rzK() iki rozet. `docs/index.html`: script satırı. Sekme taşınınca cpfHTML kancasının yeri Tasarım'ın.
- Portföy aracı, `docs/portfoy-araci.js`: ağırlıklı dağıtım, `uvPortfoyEnAz`, `uvPara`. Ağırlık yoksa eski sonuç aynı.
- Koordinatör, `docs/sw.js`: SHELL'e `agresif-pf.js`. APPV ve önbellek adı artırılmadı.
- Motor ABD, `engine/app_build.py` (summary `agresif_pf`, Haftalık öneri etiketi eşitleme), `engine/wl_list.py`, `engine/alerts.py` (`agresif`).
- Etiketler ve Agresif listesi ilk analizden sonra dolar; o zamana kadar bölümler boştur.

## İki sekme (erdem, 24 Ara 07:28 TR: "Agresif ve tema portföyü sekmeler şeklinde yap çok uzun olmuş")
- Portföy ekranının üstünde Agresif | Tema (`data-pftab`, seçim `pfTab` kaydında, ilk açılış Agresif). Dokunarak ya da kaydırarak geçilir. Alt menüye düğme eklenmedi.
- "Paranı nasıl dağıtırsın" (kâr zinciri dahil) iki portföyde ortak: sekmelerin altında, katlı.
- Tema'da her tema katlı; adı, payı ve hisseleri kapalıyken görünür (eski çipler ve özet kartının yerine). Takvim, Son değişiklikler ve yöntem notu da katlı. Bilgi silinmedi.
- Her şey kapalıyken sayfa boyu 390 px telefonda 11.500 px'ten Agresif ~1.470, Tema ~1.340 px'e indi.
- Tasarım kolunun dosyaları: `docs/app.js` (cpfHTML, temaHTML, pfTab, kaydırma, kılavuz metni), `docs/style.css` (tek satır). Ayrı commit.

## Benzerlik satırı (erdem, 25 Ara 22:43 TR)
- İki sekmede de para önerisinin altında tek satır: Tema ve Agresif birlikte inip çıkıyor (`pfBenzerHTML`, `docs/app.js`, Tasarım'ın dosyası).
- Bağıntı 0,89 sabit (`PF_BENZER`): pay dağıtımı sınaması, günlük getiri 2017-2026; 2024'ten beri 0,94. Listeler çok değişirse yeniden ölçülmeli. Ortak hisse sayısı ekranda o günkü listelerden hesaplanır.

## Yazıdaki temalardan eklemeler (erdem, 27 Ara 2026 21:58 TR: "Bu yazıyı göz önüne alarak agresiflere hisse ekle"; @Venu_7_ iki X gönderisi)
- Yazıdan giren: GH 3, GMAB 2, PLTR 2, SNOW 2, SHOP 2, DASH 2. Kolun kendi adayı: TWST 2, BLLN 2. Toplam 48 hisse / 10 bölüm; yeni bölüm `uyg` (katları varsayım).
- PLTR, SNOW, SHOP yazılım şirketi: erdem 22:03 TR "Yapılsın" dedi. İstisna yalnız bu üçü ve yalnız Agresif; `uzun_secim.yazilim` kuralı değişmedi.
- Pay inen: MU 5→3; birer puan CLS CRDO ONTO VST FPS RKLB KTOS NTRA DCTH NOVT TER OUST S NTSK MP. Çıkan yok.
- Alınmayan: TXG (son çeyrek gelir +%1, hisse bir yılda 4,2 kat), XBI (hisse değil, fon). Kendi adaylarımdan RDDT, LMND, RXRX, ABSI, SERV, UPST elendi.
- Teyit edilemeyen: TWST, BLLN ve SHOP'ta en büyük müşterinin payı. PLTR'de "yeni iş +%6" basından.
- Fiyatlar ve `ASOF` 24 Ara kapanışına alındı; "o günden bugüne" getirisi buradan yeniden başlar.
- Tema ile günlük benzerlik (bugünkü paylar geriye sabit): 2017–26 0,894→0,890, 2024'ten beri 0,950→0,943. `PF_BENZER` 0,89 kaldı. Ortak hisse 8, Agresif'teki payları %26→%17.
- En az tam adet 24 Ara kapanışıyla ~25.010 $ (önce 16.670 $): hisse sayısı ve 280–300 $'lık hisseler artırdı. MU %4'te kalsa ~31.780 $ oluyordu ve fiyat oynayınca 18.700–33.000 $ arası zıplıyordu; %3'te 24.000–26.000 $.

## Fiyatı gelmeyen hisse (ChatGPT bulgusu, issue #19, 27 Ara 2026; doğrulandı)
- Hata: fiyat boş ya da bozuk gelince motor ASOF fiyatını güncel fiyat yerine koyuyordu; hisse getiride %0 görünüyor, `eski` da işaretlenmiyordu (ekran `eski`yi zaten okumuyordu).
- Düzeltme: geçerli fiyat yoksa `close` None, `eski` True. Ekran satırda "Fiyat yok", getiri satırının altında "Eksik: fiyatı olan 47/48 hisse, toplam pay %98" yazar; getiri yalnız fiyatı olanların payıyla hesaplanır. O hisse alım tablosuna ve para önerisine girmez; elinde varsa kâr zinciri sınırında sayılmadığı yazılır. Canlı fiyat gelince geri döner.
- Sürüm geçişi (ChatGPT, doğrulandı): motor çıktısına `surum=2` eklendi. Alan yoksa (eski veri) ekran getiriyi vermez, "bir sonraki analizden sonra gösterilir" yazar. Yeni motor + eski ekran: getiri boş kalır, ekran bozulmaz.
- Eski veride tutar hesabı (ChatGPT, doğrulandı): kapanış artık tek yerden (`agKapanis`) okunur. Sürümsüz veride referansa eşit kapanış, canlı fiyat ya da analiz satırı yoksa boş sayılır; para önerisi, üstüne ekleme, en az tutar, alım tabloları, zincir ve satır aynı kuralı kullanır.
- Yayın erdem'in onayını bekliyor.

## Geniş taramadan 6 hisse (erdem 27 Ara 2026 23:11 TR "Ekle ekle")
- 1.363 ABD hissesi iki temada tarandı (gerekçe ve elenenler: belge, "Geniş tarama"). Giren: HNGE 2, HTFL 2, CBLL ALMR LIFE PTRN 1. Toplam 54 hisse / 10 bölüm.
- Birer puan inen: XENE NAMS HALO DCTH BLLN STRL POWL VST. Çıkan yok. Sağlık payı (biyo + tani) %32→%33.
- PTRN: satışın %83'ü Amazon'un ABD sitesinden; Amazon müşteri değil satış kanalı sayıldı, seviye ORTA, pay %1. LIFE: üç sigorta şirketi ~%88 (2025).
- ALMR Nisan 2026'da halka açıldı, 200 kapanışı dolana kadar VERİ YOK yazar (~Şubat 2027).
- Tema benzerliği 2017–26 0,890→0,896; `PF_BENZER` 0,90 yapıldı (docs/app.js, ayrı commit). Ortak hisse 8. En az tam adet ~25.010 $ aynı.
