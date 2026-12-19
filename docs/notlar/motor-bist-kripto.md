> **ORGANİZASYON DEĞİŞTİ (2026-12-13, Direktör):** `kol/koordinator` dalındaki `docs/notlar/README.md` ve `docs/notlar/mudurluk-motor.md` dosyalarını oku (main'e girene kadar `git show origin/kol/koordinator:docs/notlar/README.md`). Bundan sonra yalnız README, kendi müdürlük dosyan ve bu notu oku. Bu notu ~60 satıra indir, eski kısımları `docs/notlar/arsiv/motor-bist-kripto.md` dosyasına taşı ve bu kutuyu sil.

# Kol: Motor – BIST/Kripto

Kapsam: BIST verisi ve haberleri, Kripto sekmesi (temel analiz yok, az haber).
Dosyalarım: `engine/piyasa2.py`, `engine/pazar.py`, `engine/bist_kaynak.py` (yeni), `engine/bist_fund.py`, `engine/bist_kural.py`, `engine/bist_dt.py`, `engine/yon2.py` (BIST/kripto kısmı).
Dokunmadıklarım: `docs/` (Tasarım kolu), `engine/bist_kod/` ve kullanıcının zip'indeki `bist/`, `kripto/` klasörleri (Koordinatör karşılaştırıyor).

## 1. Mevcut durum (12 Aralık 2026, main @ cb9cdf9 ve 12:13 TR Actions çalışması)

| | BIST | Kripto |
|---|---|---|
| Evren | 280 (sabit liste; Yahoo keşfi 401 "Invalid Crumb" ile düştü) | 1846 (Yahoo hazır listesi çalıştı) |
| Eleği geçen / analiz | 276 / 276 | 1222 / 1205 |
| Temel veri | 88/90 yenilendi (Yahoo) | yok (istenmiyor) |
| Haber | 12 hisse haberi (Google Haberler, güvenilir yayıncı süzgeci) | 0 |
| Uzun vade listesi | 2 | yok |
| Kurulum (gün/hafta/ay) | 6 / 2 / 5 | 13 / 5 / 4 |
| Süre | 99 sn (22 dk bütçe) | 250 sn (16 dk bütçe) |

`bist_dt.py` (dip/tepe modeli) 01:19 TR koşusunda sorunsuz çalıştı (20 sn): tepe olasılığı 0,009, 20 gün içinde dip 0,607 (%89'luk dilim, eşik 0,705 → sinyal yok). `bist_kural.py` hata vermedi.

## 2. Bulunan sorunlar

1. **Önbellekler hiç kaydedilmiyor (kritik, ortak dosya).** `run_all.sh` sonundaki `git add $(ls ... fundcache 2>/dev/null)` satırında `ls` klasörün içini `fundcache:` başlığıyla listeliyor; git `pathspec 'fundcache:'` hatasıyla tüm `add`'i reddediyor. Sonuç: `takip_bist.json`, `takip_kripto.json`, `longterm_bist.json`, `fundcache_bist/`, `bist_evren.json`, `kripto_evren.json`, `bist_abd_durum.json` ve ABD tarafının `fundcache/`, `all_syms.json`, `bilanco.json` dosyaları hiçbir çalışmada depoya girmedi (son kayıttaki "Untracked files" listesi). Takip defteri her gün sıfırdan başlıyor, temel veri her çalışmada yeniden çekiliyor (ABD'de 1006/1500), BIST evren yedeği hiç oluşmuyor.
   Düzeltme tek kelime: `ls` → `ls -d`. `run_all.sh` ortak dosya olduğu için dokunmadım; Koordinatöre not.
2. **BIST evreni 280'de takılı.** `pazar.kesif('bist')` Yahoo `screen` ucunu çağırıyor, GitHub'da 401/429 alıyor (~60 sn boşa bekleme, 180+ hata satırı). Yedek dosya da (1. madde yüzünden) yok. Borsa İstanbul'da ~600 hisse var.
3. **BIST haberleri zayıf.** Hisse başına Google Haberler sorgusu (`"THYAO" hisse`) + yayıncı süzgeci 120 hissede yalnız 12 güncel haber verdi. Şirket açıklamalarının asıl kaynağı KAP hiç kullanılmıyor.
4. **Kriptoda tokenleştirilmiş hisse/ETF sızıyor.** Asıl neden: fiyat karşılaştırması için okunan `all.json` kripto adımında henüz yok, aynı `try` içindeki `summary.json` da bu yüzden hiç okunmuyordu ("ABD fiyatları okunamadı: FileNotFoundError") → fiyat eleği hiç çalışmıyordu. Kurulum ve detay dosyalarında `NFLXB`, `COHRB`, `METAX37055`, `META40780`, `UNHON`, `ABTON`, `EWT` görüldü. Nedenler: `B` son eki kontrol edilmiyor; fiyat eşiği %2 (az işlem gören token fiyatı daha çok sapıyor); karşılaştırma yalnız ~550 ABD satırıyla yapılıyor (kripto, 11 bin sembollük tüm piyasa taramasından önce çalışıyor).
5. **Kripto evreni çok gürültülü.** Eleği geçen 1222 coinin çoğu günlük 100 bin $ hacimli çöp/meme. Kurulumlar 1 M$ likiditeyle sınırlı ama liste, arama ve yön kartındaki "200 gün üstü coin %" genişliği bu gürültüyü içeriyor.
6. **Kripto haberi sıfır.** Arayüz `summary.news.market` doluysa "Gündem" bölümünü zaten çiziyor; motor kripto için hiç doldurmuyor.

## 3. Uygulananlar (kullanıcı onayı 13 Aralık 2026: "hepsi ama kripto tarafına habere gerek yok")

- **A** `run_all.sh` `ls -d` düzeltmesi: Koordinatör kendi dalında yaptı (kol/koordinator). Bu dalda yok.
- **B BIST evreni** (`pazar.kesif`, `bist_kaynak.tv_evren/kap_evren`): sıra TradingView tarayıcısı → KAP şirket listesi → Yahoo. İlk ikisinden biri 300+ hisse verirse Yahoo hiç denenmez (401/429 fırtınası biter). Sonuç `bist_evren.json`'a yazılır; A ile kalıcı olur.
- **C BIST haberleri** (`piyasa2.py` haber bölümü, `bist_kaynak.kap_bildirim/kisa_ad`): KAP'tan son 7 günün tüm şirket bildirimleri tek istekte (`/tr/api/disclosure/members/byCriteria`), hisse başına en çok 5. Google Haberler sorgusu `("THYAO" OR "Turk Hava Yollari") (hisse OR borsa)`; şirket adı keşiften (TradingView/KAP) gelir. Hisse detayında KAP + haber yeniden eskiye en çok 8 kayıt; akışta hisse başına 1 KAP + 2 haber, son 7 gün. Ayarlar: `KAP_GUN`, `BIST_HABER_N`.
- **D Kripto kopya eleği** (`pazar.hisse_kopyasi`, `abd_dizini`): `B` son eki; fiyat eşiği %2 → %5; `summary.json` artık ayrı okunuyor (yukarıdaki hata); `all_syms.json` (tüm ABD dizini, A ile kalıcı olur) varsa: son ekli kod bir ABD hissesine denk gelip token adı şirket adını taşıyorsa ya da kod birebir bir ABD fonunun koduysa elenir. Elle yazılan kripto listesindeki coinler 3. kurala takılmaz. Sahte veriyle sınandı: NFLXB, COHRB, METAX, UNHON, ABTON, EWT elendi; ARB, LINK, OP, BTC kaldı.
- **E Kripto evreni**: listede kalma eşiği günlük 100 bin $ → 500 bin $; yön kartındaki "200 gün üstü coin %" yalnız 1 M$ üstü likit coinlerden.
- **F Kripto haberi**: kullanıcı istemedi, yapılmadı.

**Sınanmadı:** Bu oturumun ağı TradingView, KAP, Google ve Yahoo'ya kapalı; canlı uçları deneyemedim. Hepsi hata olursa sessizce eski yola düşer (BIST evreni sabit liste/önbellek, haber yalnız Google). İlk Actions koşusunda bakılacak satırlar: `evren keşfi (bist) kaynak:`, `KAP bildirimleri: … kayıt`, `BIST haber: KAP … · Google …`, `kopya eleği için ABD fiyatı:`, `hisse kopyası elendi:`.

## 3b. BIST canlı fiyat (13 Aralık 2026, kullanıcı seçimi: "İkisi birden")

**Sorun:** `fiyat.yml` 5 dakikada bir kurulu, ama GitHub zamanlanmış işleri kısıtlıyor; 11 Aralık seansında bot yalnızca 07:45, 09:31, 10:35, 12:02, 13:39, 15:15 UTC'de çalıştı (~1,5 saat arayla). Yahoo verisi de 15 dk gecikmeli (`exchangeDataDelayedBy=15`). Ekrandaki BIST fiyatı 1,5 saatten fazla bayat kalabiliyordu.
**Sınır:** Ücretsiz bütün BIST kaynakları 15 dk gecikmeli (Borsa İstanbul lisans kuralı; TradingView `update_mode = delayed_streaming_900`). Gecikmesiz veri yalnız lisanslı ücretli sağlayıcılarda var.

**Kurulan:**
- `docs/bist-canli.js` (yeni dosya, app.js'ten sonra yüklenir): BIST ve Genel sekmesinde, uygulama açıkken TradingView tarayıcısından 625 hisse + XU100/XU030/XBANK tek istekte (~40 KB). Seans içinde BIST'te 30 sn, Genel'de 60 sn, seans dışında 10 dk arayla. TradingView sitemize CORS izni veriyor; gövde `text/plain` olduğu için ön kontrol yok. Üst üste 2 hata olursa yedek dosyayı okur, ara sıra TradingView'i yeniden dener. Rozet "● ~15 dk" (üzerine gelince kaynak görünür). app.js'e dokunmaz; `qApply` ve `qBadge` işlevlerini kullanır.
- `engine/bist_canli.py` + `.github/workflows/fiyat-bist.yml`: yedek bot. 09:50 TR'de başlar (11:30 ve 14:00 yedek başlangıç), seans sonuna (18:15) kadar kendi içinde dakikada bir `fiyat-bist` dalına `qb.json` yazar (tek commit, force push). Depo herkese açık olduğu için Actions dakikası ücretsiz. `fiyat.yml`'nin yazdığı `fiyat/qb.json` (Yahoo) olduğu gibi duruyor.
- **Sınandı (Actions, canlı site):** bot 3 tur yazdı; tarayıcıda normalde kaynak TradingView, 628 sembol, rozet "● ~15 dk"; TradingView engellenince kaynak "bot", yine 628 sembol; sayfa hatası yok. Piyasa kapalıyken sınandı; seans içi akış ilk iş gününde izlenmeli.

**Koordinatör/Tasarım için entegrasyon (docs dosyalarına dokunmadım):**
1. `docs/index.html`: `<script src="app.js" defer></script>` satırının hemen ALTINA `<script src="bist-canli.js" defer></script>`
2. `docs/sw.js`: `SHELL` listesine `'bist-canli.js'` ekle ve önbellek sürümünü (`pf-v65`) bir artır.
3. İsteğe bağlı: `fiyat.yml` artık BIST için gerekli değil; `fiyat.py` içindeki BIST bölümü kalabilir (üçüncü yedek).

## 3c. BIST uzun vade: neden az hisse ve BIST'e özgü temel skor sınaması (13 Aralık 2026)

**Huni (13 Ara sabah, 588 hisse):** likidite 173 · temel veri yok 25 · **temel skor düşük 316** · trend 55 · formasyon/kademe 15 · geçen 4. Liste ilk kez 13 Ara'da değerlendirildi (önceden kayıt hatası), ekleme haftada bir.
**Bulunan veri hatası:** `fundcache_bist`'te 480 kaydın 451'inde `para='para?'` (Yahoo `.info` Actions'ta 401) → `shares` boş → BIST'te değerleme puanları (en çok 20 puan) hiç verilmiyor, USD raporlayan şirketler (ör. THYAO) TL'ye çevrilmiyor. Fiilî tavan 80; 60 eşiği bu yüzden zor.
**Sınama** (`engine/bist_temel_sinama.py`; Haziran oluşumu, 12 ay USD getiri, likit %60, yıllık tablolar FY2022–2025, büyüme kullanılmadan):

| Oluşum | Evren | Mevcut kural | BIST kalite+değer (en iyi %20) | Yalnız kalite | Yalnız değer |
|---|---|---|---|---|---|
| Haz 2023 | +47,0 | +26,3 (3 hisse) | +71,7 | +71,2 | +65,1 |
| Haz 2024 | −13,1 | −18,5 | −9,2 | −19,0 | −19,2 |
| Haz 2025 | +44,5 | +44,6 | +11,3 | +106,5 | +8,0 |
| Haz 2026 (yarım) | −48,8 | −44,5 | −36,8 | −45,0 | −36,7 |
| 3 tam yıl ort. | +26,2 | +17,5 | +24,6 | +52,9 | +18,0 |

Beşte birlik dilimler tekdüze değil (Q1 19,9 · Q2 17,7 · Q3 27,9 · Q4 40,7 · Q5 24,6). **Sonuç: kanıtlanmadı, motora girmedi.** Yeni skor mevcut kuraldan 2/3 yılda iyi ama evreni geçemiyor; "yalnız kalite"nin ortalaması tek yıla (2025: +106) dayanıyor. Dönem sayısı (3 tam yıl) karar için az.
**Öneriler:** (1) Uzun geçmişli BIST mali tablo kaynağıyla (İş Yatırım, 2008'den) sınamayı 15+ yıla çıkar. (2) Hisse sayısı ve raporlama para birimini TradingView'den al (veri hatası). Ancak bu BIST'te değerleme puanlarını açar ve listeye girmeyi kolaylaştırır, yani bir kural değişikliği. Önce sınanmalı.

## 3d. BIST uzun vade: veri düzeltmeleri ve uzun geçmiş sınaması (13 Aralık 2026)

**Veri düzeltmeleri (uygulandı, `bist_fund.tv_duzelt`, `piyasa2.py`):** hisse sayısı TradingView'den (`total_shares_outstanding`); dolar/avro raporlayanlar TradingView'deki TL yıllık gelirle oranlanıp TL'ye çevriliyor (6 şirket, ör. THYAO). Temel veri yenileme sınırı 160 → 700 (bütün evren; süre sınırı 480 sn). Liste 10 hisseden kısayken her çalışmada değerlendirme (ilk kurulumda haftalık bekleme yok).
**Etki (13 Ara verisiyle):** temel skor ≥60 olan 40 → 133 / 437; listeye girecek 4 → 15: TUPRS, ZRGYO, EGPRO, HRKET, RYSAS, AKSA, DOCO, ALARK, AKSGY, AGESA, KRONT, AKFIS, CCOLA, KNFRT, ASELS. Yalnız "alım kademesinde" şartına takılan 18 (ORGE, LOGO, DZGYO, MHRGY, KRDMD, ARSAN, AHGAZ, GARAN, ENERY, EBEBK, TCKRC, PGSUS, BRSAN, RYGYO, MPARK, TAVHL, HALKB, VAKBN).
Not: THYAO hâlâ 51; `wl_fund.fscore`'daki "F/K<4 ve F/S<1,2 ise hisse sayısı güvenilmez" eleği ucuz BIST hisselerinde değerlemeyi siliyor (ABD kolunun dosyası, dokunmadım).

**Uzun geçmiş sınaması** (`isy_mali.py` + `bist_temel_sinama.py`; İş Yatırım yıllık tablolar 2007–2025, 607 şirket; Haziran oluşumu, 12 ay, USD, trend şartlı; 17 yıl 2009–2025; bileşik yıllık):
| Seçim | Yıllık | En kötü yıl | Evreni geçtiği yıl | İlk yarı / ikinci yarı evrene fark |
|---|---|---|---|---|
| Likit BIST (trend şartlı) | %11,0 | −22,5 | – | – |
| Bugünkü kural | %8,6 | −22,2 | – | – |
| Bugünkü kural + değerleme (veri düzeltmesi) | %8,2 | −22,5 | 8/17 | −1,8 / −0,7 |
| Kalite + değer (BIST içi en iyi %20) | %12,4 | −18,0 | 9/17 | +4,4 / −1,8 |
| Yalnız kalite | %14,5 | −21,6 | 8/17 | −1,9 / +10,7 |
| Yalnız değer | %12,4 | −20,0 | 9/17 | +6,6 / −3,1 |
Zamanlama (yalnız kalite seçimiyle; tek seferde alım %14,6): 3 dilim zamana yayılmış %11,6 · düşüşte dilim %8,7 (en kötü yıl −17) · genel gösterge açıkken al %12,0 · genel gösterge kapanınca sat %4,2 · + teknik %8,9 · alım kademesini bekle %8,7. Bugünkü kuralda da kademe beklemek %9,1 → %5,9.
**Sonuç:** hiçbir kural değişikliği "net iyi" değil (yarılarda tutarsız). Kademe bekleme ve kademeli/genel gösterge zamanlaması BIST'te de getiriyi düşürüyor. Haber geçmişi yok, sınanamaz. Kalite skoru umut verici ama ikinci yarıya dayanıyor → erdem'e soruldu.
**Dönüş yapan riskli hisse taraması** (`bist_donus_sinama.py`, 2008–2026): TEMEL 1.184 sinyal; 252 günde ortalama +%33,6 ama evrene göre medyan −23 puan, evreni geçen %30, −%30 altı %26 (batan hisseler veride yok, gerçek sonuç daha kötü). GENEL/D60/HACIMSIZ kurguları da negatif. KTLEV hiç sinyal vermedi. **Girmedi.**
**BofA (aracı kurum dağılımı):** Borsa İstanbul lisanslı, kişi başı ücretli (Fintables ₺299+₺290/ay, Midas/Matriks). Ücretsiz düzenli kaynak ve geçmiş arşiv yok; haber sitelerinin günlük "ilk 5" yazıları sınama için yetersiz. Sınanamadı.
İş Yatırım verisi dala kaydedilemedi (push çakışması); `python isy_mali.py arastirma/isy_mali.csv` ~20–30 dk'da yeniden üretir.

## 3e. BIST uzun vade kuralı değişti: kalite skoru, kademe şartı yok (13 Aralık 2026)

erdem: "Hangi yöntem bana daha çok para kazandıracaksa onu seçelim" → sınamada en yüksek getiri: yalnız kalite + tek seferde giriş (%14,6/yıl; eski kural %8,6, likit BIST %11,0).
- Yeni dosya `engine/longterm_bist.py`; `piyasa2.py` artık `longterm.py`'yi BIST için çağırmıyor (ABD'nin ortak dosyasına dokunulmadı, çakışma yok).
- Giriş: kalite (özkaynak kârlılığı, faaliyet marjı, serbest nakit/varlık, düşük borç/özkaynak; son mali yıl) BIST likit evreninde en iyi %20 + fiyat ≥ 0,85×SMA200 + ayı formasyonu yok. En çok 30 hisse. Kademe şartı yok; A1–A3, hedef ve stop bilgi olarak duruyor.
- Çıkış: kalite sırası en iyi %30 dışına düşerse (sınamada yıllık yenileme vardı; %20/%30 aralığı sınanmamış bir ayrıntı).
- Canlı veriyle (13 Ara) liste 17 hisse: LOGO, RYGYO, KRGYO, ATATP, AGESA, ORGE, PCILT, EGPRO, MHRGY, AKSGY, RYSAS, ADGYO, ZRGYO, ASELS, KLSYN, OZSUB, DOCO. En iyi %20'deki 78 hisseden 61'i trend şartına takıldı (ASTOR, KTLEV, TRALT, ENKAI, MAVI …).
- Dikkat: listede çok GYO var; GYO'larda değer artışı kârı özkaynak kârlılığını şişirebilir. Sınamada GYO ayrımı yapılmadı.
- **Geri alma şartı:** üstünlük çoğunlukla 2017–2025'ten geliyor. Düzenli sınamada (bist_temel_sinama.py) kalite seçimi likit BIST'in gerisine düşerse eski kurala (`longterm.py`, kademe şartı Motor-ABD'nin `kademe_sart` parametresiyle) dönülecek.
- Tasarım için: BIST `summary.longterm` üyelerinde yeni `kal` alanı (kalite skoru 0–100) ve `longterm.kural='kalite'` var; liste kaliteye göre sıralı. Ekranda "Temel skor" yerine BIST'te "Kalite" göstermek doğru olur.

## 3f. GYO düzeltmesi sınaması (13 Aralık 2026)

58 GYO (kod sonu GYO/GY ya da adı "gayrimenkul yatırım"). 2009–2025, trend şartlı, yıllık bileşik (kalite seçimi düzeltmesiz %14,5; likit BIST %11,0):
| Düzeltme | Yıllık | En kötü yıl | Seçimde GYO payı | Düzeltmesizi geçtiği yıl |
|---|---|---|---|---|
| Yok (bugünkü) | %14,5 | −21,6 | %16 | – |
| GYO'da nakit ölçüleri (işletme nakit akışı/özkaynak) | %14,6 | −21,9 | %11 | 8/17 |
| GYO'lar kendi içinde sıralanır | %15,2 | −19,9 | %11 | 10/17 |
| GYO hariç | %15,2 | −21,8 | %0 | 10/17 |
| Değer artışı kârdan ayıklanır | sınanamadı: İş Yatırım özet tablosunda ayrı satır yok (hepsi 0) |
Farklar küçük (+0,1…+0,7 puan/yıl), yılların yarısında öne geçiyor → net iyi değil, erdem'e soruldu. Kod hazır: `longterm_bist.GYO_MOD` ('yok' | 'nakit' | 'ayri' | 'haric'), varsayılan 'yok'.
Canlı liste (13 Ara): yok 17 hisse / 6 GYO (RYGYO, KRGYO, MHRGY, AKSGY, ADGYO, ZRGYO) · ayri 14 / 3 GYO (KRGYO, ADGYO, DZGYO; çıkan RYGYO, MHRGY, AKSGY, ZRGYO) · nakit 16 / 4 GYO (KRGYO, ADGYO, DZGYO, RYGYO; + KRONT) · haric 13 / 0 GYO (+ KRONT, MPARK).
İş Yatırım verisi artık dalda: `engine/arastirma/isy_mali.csv` (607 şirket, 2007–2025).

## 4. Diğer kollara notlar

- **Koordinatör:** A senin dalında. B ve D'nin kalıcı önbelleği (bist_evren.json, all_syms.json) A'ya bağlı. Yeni dosya `engine/bist_kaynak.py` pakete girmeli; yeni pip bağımlılığı yok (requests zaten var). Bu daldaki değişiklikler yalnız pazar.py, piyasa2.py, bist_kaynak.py ve bu not.
- **Motor – ABD:** `fundcache/`, `all_syms.json`, `bilanco.json` hiç kaydedilmiyor (madde A). Ayrıca `all_syms.json` kaydedilince kripto kopya eleği onu da okuyacak (öneri D).
- **Tasarım:** BIST hisse detayındaki haberlerde artık `src='KAP'` kayıtları var (bağlantı kap.org.tr/tr/Bildirim/…). "Kaynak: Yahoo Finance / Google News" yazısı (app.js ~558) BIST'te "KAP / Google Haberler" olmalı; KAP satırlarına küçük bir rozet iyi olur. Kripto haberi kullanıcı istemediği için yok.
- **Algoritma:** BIST için `bist_kural.py` rapor değerleriyle (TEST sözlüğü) sabit; kripto kurulum sınaması 2025–2026'da başa baş/eksi (pazar.py `test`). Kripto için kural araştırması değerli olur.

## 5. Bekleyen işler
- Birleştirmeden sonraki ilk seans günü: `Fiyat BIST` iş akışının 09:50'de başladığını ve telefonda fiyatların 30 sn'de bir değiştiğini kontrol et.
- Birleştirmeden sonraki ilk Actions koşusunda yukarıdaki log satırlarını kontrol et; TradingView ya da KAP reddederse başlıkları/uçları gözden geçir.
- BIST evreni ~600'e çıkınca BIST süresi (şu an ~100 sn / 22 dk bütçe) ve temel veri sırası (`BIST_FUND_N`=160) izlenmeli.

## 3g. GYO yeniden analizi: değer artışı ayıklandı (13 Ara 2026, erdem: "Gyo lar bi sıkıntı varsa tekrar analiz edilsin")
- Sorun bulundu: GYO net kârının büyük kısmı yatırım amaçlı gayrimenkul DEĞER ARTIŞI (İş Yatırım XI_29 kalemi 3HA "Yatırım Faaliyetlerinden Gelirler"; nakit değil). Ertelenmiş vergi (3IC) de kârı oynatıyor.
- 2025, değer artışı / net kâr ve esas faaliyet ROE (3DF/özkaynak) ↔ bildirilen ROE: RYGYO %62, %3,6 ↔ %30,6 · KRGYO %120, %7,0 (serbest nakit −%15) · MHRGY %213, %1,7 · AKSGY %77, %6,8 (NAV iskontosu %66, orta)
  · ADGYO 2025 zarar, %2,7, NAV'ın %33 üstünde · ZRGYO değer artışı yok, %13,1 (en sağlamı ama trend dışı) · DZGYO %185, esas faaliyet zararda.
- Sınama 2009–2025 (bist_temel_sinama.py, isy_mali + GYO kalemleri arastirma/gyo_analiz.py): düzeltmesiz %14,5 (en kötü −21,6) · ayri %15,2 · haric %15,2 (−21,8)
  · kal_cek (GYO ROE = esas faaliyet) %14,8 · kal_cek_ayri %14,2 · **kal_cek_nav (GYO'lar kendi içinde: esas faaliyet ROE, marj, işletme nakdi/özkaynak, serbest nakit/varlık, borç, defter/piyasa) %15,4, en kötü −19,5, 10/17 yıl önde** · kal_filtre %14,7.
  Not: 3HA geçmişte çoğu GYO'da boş (değer artışı payı medyanı 2009–2021 ≈ 0), fark asıl 2022 sonrası; farklar küçük ama bütün GYO düzeltmeleri düzeltmesizden iyi.
- Motora girdi: longterm_bist.GYO_MOD='cekirdek'. GYO verisi İş Yatırım'dan (gyo_isy(), engine/gyo_isy.json 7 gün önbellek, ≤120 sn) + TradingView piyasa değeri; alınamazsa 'ayri'ya düşer.
  Canlı deneme: liste 17 → 11, GYO 6 → 0 (RYGYO, KRGYO, MHRGY, AKSGY, ADGYO, ZRGYO çıkar). GYO içinde en iyiler VKGYO, SRVGY, AHSGY, HLGYO, YGGYO, TRGYO ama şu an trend şartını geçmiyor.
- Geri dönüş: GYO_MOD='yok' tek satır. Düzenli sınamada 'yok'un gerisine düşerse geri alınır.
- Koordinatör'e: gyo_isy.json run_all.sh git add listesinde yok (önbellek kalıcı değil, her çalışmada ~35 istek; sorun değil, istenirse eklenir).

## 3h. Tasarım'a not: EN modda motordan gelen Türkçe metinler (Çelişki 101, madde 7)
Bu metinler motordan geliyor; docs/i18n.js P listesine (Tasarım'ın dosyası) şu çiftler eklenirse EN modda çevrilir. Sayılar metnin içinde kalır, parça çevirisi yeterli.
- kripto Riskli nedeni (kripto_kural.NEDEN, tam cümle): 'BTC 50 günlük ortalamasının altında: bu rejimde kripto kurulumları geçmişte zarar ettirdi' → 'BTC below its 50-day average: crypto setups lost money in this regime in the past' ; '(2025-26 işlem başı ort.' → '(2025-26 avg. per trade'
- BIST Riskli nedeni (swing_kural, Motor ABD ile ortak): 'piyango profili:' → 'lottery profile:' ; 'son 21 günde tek günde' → 'single-day gain in the last 21 days of' ; 'yükseliş (evrenin en üst %20’si)' → '(top 20% of universe)' ; 'hisseye özgü oynaklık evrenin en üst %20’sinde' → 'stock-specific volatility in the top 20% of universe'
- BIST uzun vade ekleme nedeni (longterm_bist): 'kalite skoru' → 'quality score' ; "BIST içinde ilk" → 'top in BIST:' ; "GYO'lar içinde ilk" → 'top among REITs:' ; 'değer artışı hariç' → 'excluding revaluation gains' ; 'esas faaliyet kârlılığı' → 'core operating return on equity' ; 'özkaynak kârlılığı' → 'return on equity' ; 'faaliyet marjı' → 'operating margin'
- BIST uzun vade çıkarma nedeni: 'kalite sırası en iyi %30 dışına düştü' → 'quality rank fell out of the top 30%' ; 'GYO: değer artışı ayıklanınca kalite sırası en iyi %30 dışında' → 'REIT: quality rank outside the top 30% once revaluation gains are removed' ; '(skor' → '(score'
- Eski ABD uzun vade kayıtları ('makul fiyatlı büyüme 40 altına' vb.) longterm.py'den (Motor ABD).
Not: uzun vade nedenleri artık ek almadan yazılıyor ("BIST içinde ilk %5"), EN'de "%5'i" artığı kalmaz.

## 3i. Genel karar ↔ kurulum tutarlılığı (Çelişki 101 madde 2, ARTMS; 14 Ara 2026)
- Sorun: BIST/kripto kurulum listesinde ABD'deki sınama elemesi yok; genel kararı ALMA (cls ZAYIF / BEKLE ya da SWING SHORT) veya ZD ↓↓↓ olan hisse en iyi kurulum olabiliyordu.
- Sınama (engine/arastirma/bist_kurulum_sinama.py; 143 likit BIST hissesi, 2016–2025, günlük/aylık pencere, 40 iş günü, %0,2 maliyet): 4.667 kurulum, ort %3,89, ort +0,36R, %46 kazanan.
  Genel ALMA 17 kurulum (%2,84; 2021–25 −%3,1), ↓↓↓ 15 kurulum (%4,48; 2021–25 −%2,2) → seyrek, örnek küçük. Çıkarınca hepsi %3,89, haftalık ilk 15 %3,76 → %3,75: sonuç değişmiyor.
  1 saatlik / 4 saatlik pencereler uzun geçmişle sınanamaz (Yahoo saatlik veri 2 yıl); aynı kural uygulanıyor.
- Uygulama (piyasa2.py): bu kurulumlar "En iyi kurulumlar"dan Riskli'ye iner, neden: "genel görünüm ALMA: haftalık trend aşağı / üç zaman diliminde düşüş (↓↓↓); kurulum trende karşı".
- Yan bulgu: BIST'te "Geri çekilme" türü daha zayıf (%1,9, +0,24R) ama kârda; çıkarılmadı.
- Tasarım'a (i18n): 'genel görünüm ALMA:' → 'overall view DON'T BUY:' ; 'üç zaman diliminde düşüş' → 'downtrend on all three timeframes' ; 'haftalık trend aşağı' → 'weekly trend down' ; 'kurulum trende karşı' → 'setup is against the trend'

## 3j. Kripto haberleri açıldı, scam süzgeciyle (14 Ara 2026, erdem: "Kripto haberleri boş olmasın ama haberler de scam haber olmasın mantıklı haberleri yayınla"; 13 Ara'daki "habere gerek yok" kararının yerine geçer)
- engine/kripto_haber.py + piyasa2.py (PZ=='kripto'). Kaynak: Google Haberler RSS, son 7 gün, İngilizce + Türkçe, YALNIZ güvenilir yayıncılar
  (EN: Reuters, Bloomberg, CNBC, CoinDesk, The Block, Decrypt, Blockworks, DL News, FT, WSJ, AP, Axios, Fortune, Barron's, MarketWatch, Economist, Forbes, BI, Guardian, BBC, NYT, CNN;
  TR: AA, Bloomberg HT, Dünya, Ekonomim, NTV, Habertürk, CNBC-e, TRT, Ekonomist, Hürriyet, Milliyet, Sözcü, BBC).
- Elenen: basın bülteni dağıtıcıları ve tanıtım ağırlıklı siteler (kara liste), başlıkta presale / airdrop / "100x" / "next bitcoin" / fiyat tahmini / "best crypto to buy" / sponsorlu / "ön satış" / "uçacak" vb.,
  veri sayfaları (price chart, "Current price of …"). Coin haberi: başlıkta coin adı ya da BÜYÜK harfli kodu geçmeli (NEAR, LINK gibi sıradan kelime adlarında tam ad).
- Canlı deneme (Actions): piyasa 40 haber, hepsi gerçek gelişme (ETF, SEC/AB düzenlemesi, Fed, kuantum güvenliği, borsalar); BTC 6, ETH 3, SOL 2, XRP 4, SUI 1 haber.
  Güvenilir kaynakta haberi olmayan coinler (BNB, DOGE, ADA, AVAX, PEPE… kaynakları 24/7 Wall St., CryptoPotato, Benzinga vb.) bilerek habersiz kalır.
- Yeni dış adres yok (veri motorda toplanıyor; CSP değişmez). Tasarım'ın "Kripto için haber gösterilmiyor" satırı yalnız liste boşken çıkıyor, haber gelince kendiliğinden kaybolur.
- Tasarım'a: (1) kripto görünümünde Finnhub anahtarı varsa arayüz finnhub "crypto" haberlerini süzgeçsiz ekliyor (app.js liveMarket); aynı süzgeç uygulanmalı ya da kriptoda kapatılmalı.
  (2) Haberler → hisseler sekmesindeki "İzleme ve tarama listesindeki hisselerin…" ve boş liste metni kriptoda "coinlerin" olmalı; boş metin artık "Güvenilir kaynakta son günlerde haber yok" gibi olmalı.

## 3k. Tek takip kuralına geçiş (14 Ara 2026, erdem: kırılım olunca takibe al, AL ver, stop/hedef göster, fiyat düşünce BEKLE'ye dönmesin; haftalık ve aylık için de)
- piyasa2.py TAKIP_KURAL=tek → takip.py'nin ABD ile aynı kuralı: günlük/haftalık/aylık 3/10/40 iş günü takipte, listeden düşse de; BEKLE → AL → TUT → KAPANDI; teknik bozulma çıkışı yok; süre sonunda kârdaysa stop girişe.
- Sınama (engine/arastirma/bk_takip_sinama.py; 120 varlık, 2017–2025, takip.degerlendir birebir, 12.682 kayıt):
  BIST aylık +0,368R (eski +0,307R) · BIST haftalık +0,220R (+0,209R) · kripto aylık +0,308R (+0,292R) · kripto haftalık +0,263R (+0,255R).
  Tek istisna: kripto aylık 2022–25 +0,151R (eski +0,178R). Haftalık pencere günlük kurulumlarla yaklaşık (4 saatlik geçmiş veri yok).
- Açık eski kayıtlar yeni kuralla devam eder (bozulma çıkışı artık uygulanmaz); kapanmış kayıtlar değişmez.
- Motor ABD ekleri (e591295: aylıkta kırılım kapanışında hemen AL, stop boşlukla geçilince açılıştan çıkış) BIST/kriptoda da sınandı (arastirma/bk_takip2_sinama.py, 12.538 kurulum):
  BIST aylık +0,377R → +0,411R (toplam +1662 → +1893R) · kripto aylık +0,322 → +0,326R · haftalık pencerelerde yalnız boşluk etkisi (BIST +0,229 → +0,220R; daha gerçekçi ölçüm, kural farkı değil). Ekler kalır, çelişki yok.

## 3l. Kısa vade: günlük mum, 1s ve 4s kaldırıldı (15 Ara 2026, erdem: "günlük kısmı kapansın haftalık ve aylık gelsin")
- ABD ile aynı anahtar düzeni (Motor ABD 81a3f9b, Tasarım 38c1f41): kısa vade 'haftalik' anahtarında, GÜNLÜK MUM (yön haftalık, min R/R 2,0, hedef ≥ %10), 10 iş günü, kırılım kapanışında AL (takip kv kaydı).
  'gunluk' boş gelir; eski gunluk takip kayıtları takip.py'de haftalik'e taşınır (w_eski). pazar.py test.haftalik.mum='günlük' (arayüz KV bayrağı) + sınama kartı: BIST Ara 2023–Ara 2026 5.855 kurulum +0,19R, %39 kazanan; kripto 650 kurulum +0,17R. Kriptoda "Geri çekilme" bu pencerede de çıkarılır (aylıktaki gibi). Açık eski takip kayıtları süreleri dolana kadar sürer.
- Sınama (engine/arastirma/bk_tf_sinama.py; son ~2 yıl, saatlik verinin olduğu dönem; takip.degerlendir; 12.436 kurulum):
  BIST: 1 saatlik (eski günlük) +0,15R / işlem başı %+0,49 · 4 saatlik (eski haftalık) +0,12R / %+0,49 · günlük mum kapanışta AL +0,14R / %+1,88 (6 yarıyılın 4'ünde 4s'ten önde; stop geniş olduğu için % getiri 4 kat).
  Kripto (yalnız 2025–26): 1 saatlik −0,05R · 4 saatlik −0,06R / %−0,47 · günlük mum +0,01R / %−0,46 → kısa vade kriptoda zayıf; günlük mum daha kötü değil, tek kural için geçildi.
- Düzeltme: piyasa2.py SAATLIK_DOSYA pazar başına ayrı (ABD'nin saatlik AL kayıtları BIST/kripto takip defterine karışabiliyordu).
- Tasarım'a: değişiklik gerekmez (38c1f41 trade_test.pencere.haftalik.mum==='günlük' ile çalışıyor).

## 3m. Liste sırası ve 2. hedefte devam (15 Ara 2026; şema kolunun bulgusu, Koordinatör)
- Sınama: engine/arastirma/bk_sira_sinama.py; 2017–2026, 21.500 kurulum, günlük mum, kapanışta AL, takip.degerlendir; her gün ilk 3 / ilk 5.
- Sıralama (işlem başı % getiri, ilk 3): BIST kısa vade eski puan %+2,27 · hacim %+2,45 · sırasız %+2,99 | BIST aylık %+4,69 · %+5,50 · %+5,60 |
  kripto kısa vade %+6,00 · %+7,41 · %+6,57 | kripto aylık %+9,35 · %+10,89 · %+9,34. Eski puanın sıralama gücü yok (üst-alt yarı farkı BIST aylık −0,03R).
  Hacim sırası eski puandan 8/8 önde; BIST'te sırasız ortalamadan iyi değil (sıralama gücü zayıf). → piyasa2.py ABD ile aynı: hacim_kat sırası.
- 2. hedefte devam (takip.DEVAM; kod pazar ayırmıyor, BIST/kriptoda da çalışıyordu): açık ↔ kapalı BIST kısa vade +0,267 ↔ +0,250R (15/20 yarıyıl) · BIST aylık +0,492 ↔ +0,391R (14/20)
  · kripto kısa vade +0,349 ↔ +0,295R (11/20) · kripto aylık +0,446 ↔ +0,344R (15/20). Kural kalır. Motor ABD'ye: takip.py yorumundaki "yalnız ABD" ifadesi artık BIST/kripto için de sınandı.
- Not (Tasarım/Koordinatör): BIST/kriptoda puan hâlâ satırda görünüyor (puan_gizli ABD'nin risk etiketine bağlı); puanın sıralama gücü yok.
- 19 Ara (Teknik analiz kolu, erdem "hepsine uygula"): all_stocks.bir artık t/<T>.json'a `ts` (günlük formasyon çizimi), mtf'ye `ts_w`/`ts_mo` yazar; piyasa2 `ek()` gün içi `ts_m15/ts_h1/ts_h4` yazar (ts_formasyon.uygulama_i). Hepsi try içinde, yalnız çizim; satır/AL mantığı aynı. Kapsam tablosu docs/notlar/teknik-analiz.md.
