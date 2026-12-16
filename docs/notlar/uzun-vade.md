> **ORGANİZASYON DEĞİŞTİ (2026-12-13, Direktör):** `kol/koordinator` dalındaki `docs/notlar/README.md` ve `docs/notlar/mudurluk-motor.md` dosyalarını oku (main'e girene kadar `git show origin/kol/koordinator:docs/notlar/README.md`). Bundan sonra yalnız README, kendi müdürlük dosyan ve bu notu oku. Bu notu ~60 satıra indir, eski kısımları `docs/notlar/arsiv/uzun-vade.md` dosyasına taşı ve bu kutuyu sil.

# Uzun vade kolu (kol/uzun-vade)

İstek (erdem, 13 Ara 2026): teknik analizde 20–40 yıllık grafiklere de bakılsın; oralarda büyük çanak / fincan–kulp
formasyonları oluyor (gümüş, INTC). Gerekirse grafikte mum dışında bakılan aralık gösterilsin.

## Yapılanlar

- **engine/uzun_vade.py** (yeni): Yahoo'dan haftalık mumlar en eski tarihten (`period=max`, ABD hisselerinde 1980'lere kadar),
  aylığa çevrilir, log fiyatla 5–40 yıllık çanak ve fincan–kulp aranır. Kurallar dosyanın başında yazılı
  (sol kenar ±24 ayın tepesi, sağ kenar ≥5 yıl sonra kenarın %12 yakınına dönüş, derinlik %35–92, U şekli r2 ≥ 0,30,
  kulp log derinliğin ≤%80'i ve ≤36 ay / fincanın yarısı, kırılım aylık kapanış > kenar × 1,02, hedef = kenar + yükseklik).
  `engine/formasyon.py` ve `canak.py` değiştirilmedi.
- Çıktı: `docs/data/uzun/<T>.json` (aylık kapanış serisi + formasyonlar ve Türkçe açıklama) ve `docs/data/uzun/_liste.json`
  (şu an güncel olanlar: oluşuyor ya da son 3 yılda kırılmış).
- **Uygulama**: hisse detayındaki zaman dilimi çubuğuna **Uzun** düğmesi. Tüm geçmiş aylık kapanış çizgisi, log ölçek;
  formasyonun incelendiği aralık mavi çizilir, kenar kesikli çizgi, hedef yeşil kesikli, dip / kırılım işaretli.
  Üstte formasyonun açıklaması ve "bilgi amaçlıdır, AL sinyali değildir" notu. EN çevirisi var.

### Sınama (614 sembol: izleme + tarama listesi + endeks, emtia)
- Kullanıcının örnekleri: **INTC** 2000-08 → 2020-01 fincan, kulp dibi 2025-04, kırılım 2026-04, hedef 139,6 2026-06'da görüldü
  (sonra kenarın altına döndü). **Gümüş (SLV ve SI=F)** 2011-04 → 2025-10 çanak, kırılım 2025-11, hedef 2026-01'de görüldü.
  Gümüşün 1980 tepesi görülemiyor: Yahoo'da gümüş vadeli 2000'den, SLV 2006'dan başlıyor. Uygulamada gümüş = SLV.
- Gözle kontrol: MSFT 1999–2017, NDX 2000–2016, CSCO 2000–2026, GLD 2011–2024, GE 2000–2025 doğru yakalanıyor.
- 144 formasyon, 128 sembol. **Kırılım sonrası getiri aynı hisselerin herhangi bir ayından iyi değil**:
  12 ay medyan %12,7 (taban %11,4), 24 ay %18,6 (taban %21,9), 36 ay %29,0 (taban %34,5). İlk kırılımların yarısı
  hedefe ulaşmadan başarısız oldu (69 başarısız / 65 hedef). Bu yüzden **AL sinyali ya da puana katkı yok**, yalnızca bilgi.

### 2. tur: tüm piyasada büyük kırılım taraması (erdem: "çok büyük kırılımlar için tarama da yap")
- `uzun_vade.buyuk()`: tüm geçmişin en yüksek aylık tepesi en az 5 yıl önceyse ve aradaki düşüş ≥ %30 ise
  **yeni kırılım** (son 12 ayda aylık kapanış zirve × 1,02 üstü ve fiyat hâlâ üstünde) ya da **kırılıma yakın** (zirvenin %10 altı içinde).
- Evren: `all_syms.json` içindeki ETF olmayan tüm ABD hisseleri (~5.600) + SI=F, GC=F, HG=F, PL=F, CL=F, ^GSPC, ^NDX, ^DJI, ^RUT.
  Elek: fiyat ≥ 2 $, son 13 haftada haftalık işlem ≥ 5 M$. Tüm piyasa ~5 dk (sınır `UV_DK`=8 dk; yetmezse en eski taranan önce, sırayla).
  `engine/uzun_tarama.json` yalnızca tarih + bulgu işareti tutar (~130 KB); bulgusu olanlar her çalışmada yeniden indirilir.
- Liste `docs/data/uzun/_liste.json`: gruplar yeni / yakın / son 3 yılda kırılıp tutan. Çanak/fincan için ilk kırılımı 3 yıldan eski
  olanlar artık "güncel" sayılmıyor (2016'da kırılıp 2024'te yeniden kırılan bankalar listeyi dolduruyordu).
- 13 Ara yerel deneme: 5.039 + 514 sembol tarandı, 77 sembol listede (43 yeni, 18 yakın, 16 son 3 yıl). Örnek: CSCO, EXEL, NTAP,
  JCI 25–26 yıllık zirveyi aştı; GE 25 yıllık çanak; RDWR 27 yıllık zirveye %7, SPG 10 yıllık zirveye %1.
- Sınama (614 sembol, 1985–2026, 271 kırılım): 12 ay medyan %12,8 (taban %11,5), 24 ay %20,4 (%22,2), 36 ay %29,6 (%35,1).
  Üstünlük yok, yine **yalnızca bilgi**.
- Uygulama: Uzun vade sekmesine **Büyük kırılım** alt sekmesi (`kirHTML`, `kirLoad`, LTG'ye 'kirilim'); satıra dokununca
  hisse detayı Uzun grafikle açılır.

### 3. tur: uzun vade portföy hisse seçimi (16 Ara, erdem'in isteği Koordinatör üzerinden)
- Sınama defteri: `engine/sinama_uzun/uzun_secim_sinama.ipynb` (512 hisse, 2011-06 – 2026-11, SEC'te o gün bilinen veri, 8-K 2.02 tarihleri).
  Sonuçlar ve kurallar `engine/uzun_secim.py` başındaki açıklamada. Özet: Sağlam (G1) 4 büyük düşüşün 4'ünde endeksten az düştü,
  toparlanmada geride; Değerinin altında (G3) 12 ay +11,2 puan iki dönemde artı; Çığır açıcı (G2) kanıtsız; bilanço sonrası düşüş tek başına geri dönmüyor.
  Liste düzeyinde hiçbir seçenek mevcut fs2 kuralını getiride geçmedi (12 ay +8,2 → mevcut+5 G1 +7,3) → erdem'e kartla soruldu.
- Uygulanan (önerilen seçenek, kart cevabı bekleniyor): `longterm.SECENEK='hibrit'` — mevcut kural + 5 yer G1; her üyeye `grup`, `aciklama`
  (KEY araştırması ya da profil.json → Google çeviri, önbellek `engine/uzun_aciklama.json`), `neden` (sayılarla), `dusus` (son 6 haftada 2 günde ≤ −%10).
  `SECENEK='eski'` yalnız etiket/açıklama ekler, seçim değişmez.
- Dokunulan ortak dosyalar: `engine/longterm.py` (Motor-ABD: SECENEK, update'e F/D parametresi, G1 yeri bloğu, zenginlestir çağrısı),
  `engine/app_build.py` (Direktör: update çağrısına F=F,D=D; ltm'ye grup/aciklama/neden/dusus), `engine/run_all.sh` (bot commit'e uzun_aciklama.json),
  `docs/app.js` (ltGrup/ltBilgi, ltRow etiket satırı, detay kartı, liste açıklama notu).

## Bekleyen işler
- BIST ve kripto için uzun vade verisi yok (Uzun düğmesi orada "bir sonraki analizde gelecek" der). BIST'te Yahoo .IS
  verisi ~2000'den; istenirse aynı modül `piyasa2.py` akışına eklenebilir.
- Gümüşün 1980'den bugüne serisi için Yahoo dışı bir kaynak gerekir (LBMA / FRED artık vermiyor).
- Tüm piyasa analiz süresinde yetişmeyen hisselerde (t/<T>.json yok) satıra dokununca "analiz listesinde değil" çıkar.

## Diğer kollara notlar
- **Motor-ABD**: longterm.py'ye G1 yeri ekledim (çıkarma kuralların aynı). Şu an G1 adaylarının çoğu enerji hissesi (DVN, CVX, EOG, AR): sektör yoğunlaşması sınanmadı.
- **Koordinatör**: Dokunduğum ortak dosyalar: `engine/run_all.sh` (mtf.py'den sonra 1 satır: `python uzun_vade.py ../docs/data`),
  `docs/app.js` (TFS dizisine `['uv','Uzun','Long']`, setTF'de `if(k==='uv'){uvDraw(t);return}`, `uvDraw` işlevi `mapSpec`
  açıklamasının hemen üstünde, chBtn'de `b.style.display=''`). APPV ve sw.js sürümünü artırmadım; yayında siz artırın.
  Dal kol/koordinator (e31c423, APPV 67) üstüne kuruldu. Çalışma süresi: ~650 sembol haftalık indirme, 1–2 dk.
- **Koordinatör (2. tur)**: `docs/app.js`: LTG dizisi, ltsub (ilk satırda `kirLoad()` + yeni alt sekme), render'da `view==='kirilim'`,
  bind'de `[data-kr]`, `kirHTML/kirLoad` ltsub'ın üstünde. `engine/run_all.sh`: bot commit satırına `uzun_tarama.json`.
  Piyasa iş akışına ~5–8 dk ekler. APPV/sw.js artırılmadı.
- **Tasarım**: Uzun düğmesi ve açıklama kutusu mevcut `.tfb` / `.tfg` sınıflarını kullanıyor; görünümü istediğiniz gibi değiştirin.
- **Algoritma**: Uzun vade kırılımı tek başına üstünlük vermedi (yukarıdaki sınama). Başka bir filtreyle (ör. SMA200, büyüme-trend)
  birleşimi gece hipotezi olarak denenebilir; betik `/tmp`'deydi, `engine/uzun_vade.py` içindeki `tara()` yeterli.
