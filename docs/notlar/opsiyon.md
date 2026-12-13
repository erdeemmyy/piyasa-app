> **ORGANİZASYON DEĞİŞTİ (2026-12-13, Direktör):** `kol/koordinator` dalındaki `docs/notlar/README.md` ve `docs/notlar/mudurluk-motor.md` dosyalarını oku (main'e girene kadar `git show origin/kol/koordinator:docs/notlar/README.md`). Bundan sonra yalnız README, kendi müdürlük dosyan ve bu notu oku. Bu notu ~60 satıra indir, eski kısımları `docs/notlar/arsiv/opsiyon.md` dosyasına taşı ve bu kutuyu sil.

# Opsiyon – ABD kolu (kol/opsiyon)

**Özet:** Üç opsiyon algoritması adayı sınandı, hiçbiri açıkça iyi çıkmadı; motora ve arayüze hiçbir şey eklenmedi.

## Yapılanlar (13 Ara 2026)
- `engine/opsiyon/tara.py`: prototip. Motora ve run_all.sh'a bağlı değil. Her hisse için Yahoo opsiyon zincirinden
  ~30 günlük ATM örtük oynaklık (IV), vadeye kadar beklenen hareket (ATM straddle / fiyat), 20 günlük gerçekleşen
  oynaklık (HV), IV/HV, put/call hacim ve açık pozisyon oranı, put eğimi (%10 OTM put IV − ATM IV) ve olağandışı
  hacim (hacim ≥ 500 ve > 2× açık pozisyon) çıkarır, `opsiyon.json` yazar.
- Sınandı (gerçek çalıştırma): bulut oturumunda 20 hisse 38 sn, GitHub Actions'ta 5 hisse 9 sn, hatasız.
- Sınandı (GitHub Actions): DoltHub `post-no-preference/options` ücretsiz erişilebilir. `volatility_history`
  tablosunda hisse başına günlük IV ve HV geçmişi var (AAPL: 2019-02-09 → 2026-12-11, 1339 gün).
  `option_chain` tablosu web API'den büyük sorguda zaman aşımına düşüyor; ya hisse/tarih bazlı küçük sorgu ya da `dolt clone` gerekir.
- CBOE cdn uçları Actions'tan 307 (yönlendirme) döndü, kullanılmadı.
- Geçici test iş akışı silindi.

## Veri kaynakları
| Kaynak | Ne verir | Maliyet | Durum |
|---|---|---|---|
| Yahoo (yfinance) | Canlı zincir: fiyat, IV, hacim, açık pozisyon | Ücretsiz, ~15 dk gecikmeli, resmi değil | Bulut + Actions'ta çalışıyor |
| DoltHub post-no-preference/options | Günlük IV/HV geçmişi (2019→), günlük zincir arşivi | Ücretsiz | Actions'ta çalışıyor, bulutta engelli |
| Kendi arşivimiz | tara.py çıktısını her gün saklamak (putcall.json gibi) | Ücretsiz | Önerildi |
| Polygon, ORATS, Tradier, CBOE DataShop, OptionMetrics | Kurumsal kalite geçmiş | Ücretli | Denenmedi |

## Öneri (onay bekliyor)
Uygulama: "Daha fazla" menüsüne **Opsiyon** sayfası + hisse detayına küçük opsiyon kartı (IV, IV sırası, beklenen
hareket, put/call, olağandışı işlemler). Listeler: pahalı opsiyonlar (prim satışı adayı), ucuz opsiyonlar,
olağandışı işlemler, bilanço öncesi beklenen hareket.

Algoritma adayları (literatür, henüz sınanmadı):
1. Oynaklık primi: IV çoğu zaman sonradan gerçekleşen oynaklıktan yüksek → IV sırası yüksekken prim satışı (covered call / nakit teminatlı put).
2. Opsiyondan hisse sinyali: dik put eğimi düşük getiriyle (Xing-Zhang-Zhao 2010), call−put IV farkı (Cremers-Weinbaum 2010),
   IV−HV farkı (Bali-Hovakimian 2009), yüksek opsiyon/hisse hacmi (Johnson-So 2012). Motor ABD listelerine filtre olabilir.
3. Bilanço: piyasanın beklediği hareket ile gerçekleşen hareket karşılaştırması (IV çöküşü).
Sınama: engine/algoritma yürüyen test düzeneği. 1. aşama DoltHub IV geçmişi + Yahoo fiyatıyla (opsiyon fiyatı gerekmez).
Eğim ve put/call geçmişi DoltHub'da yok: bunlar için kendi arşivimiz birikmeli. Strateji kâr/zararı için ya DoltHub
zinciri ya da tarihsel IV ile Black-Scholes yaklaşımı (yaklaşım olduğu raporda yazılır).

## Sınama sonuçları (13 Ara 2026) — hiçbir aday entegre edilmedi
Veri: DoltHub IV geçmişi (94 hisse/ETF, 2019-02 → 2026-12, 113 bin gün), DoltHub bilanço takvimi (2.604 olay), Yahoo fiyatları.
Yarılar: 2019-22 / 2023-26. Kod: `engine/opsiyon/sina.py`, sonuç: `engine/opsiyon/veri/sonuc.json`.
1. **Prim satışı (1 aylık ATM put/straddle, fiyat = DoltHub IV ile Black-Scholes, %5 maliyet):** put satışı iki yarıda artı
   (aylık %0,58 / %0,62) ama aynı hisseleri düz tutmaktan kötü (Sharpe 0,49 vs 0,70; 1,24 vs 1,61). Straddle satışı eksi.
   IV sırası / IV-HV / trend filtreleri iki yarıda tutarlı iyileştirme vermedi. → Kullanılmaz.
2. **IV verisinden hisse sinyali (IV-HV, IV/HV, IV değişimi, IV sırası; aylık beşte birlik dilimler):** her ölçüt iki yarıda
   işaret değiştiriyor (ör. IV sırası uzun-kısa Sharpe −0,90 / +0,76). → Kullanılmaz.
3. **Bilanço straddle satışı:** yaklaşık hesapta (IV'den) iki yarıda artı çıktı, gerçek zincir fiyatlarıyla doğrulandı:
   375 bilançoda gerçek alış-satış fiyatı var (neredeyse hepsi 2024-26; DoltHub eski zincirleri seyrek).
   Prim başına getiri: orta fiyatla +%5,2, fark çeyreği ödenince −%4,3, alışta bid/kapanışta ask −%13,8.
   Straddle alış-satış farkı medyanı %11,7. Yalnız likit olanlar (fark < %5, 50 olay) +%7,9 / +%5,1 / +%2,3 ama örneklem
   küçük ve örneklem dışı dönem yok. "Beklenen hareket geçmişten büyükse sat" filtresi sonucu kötüleştirdi. → Şimdilik kullanılmaz.

## Bekleyen işler
- Bilanço adayı likit hisselerde yeniden sınanmalı: veri biriktikçe (her bilanço sezonu ~400 olay) ya da daha geniş likit evrenle.
- "Opsiyon veri" iş akışı (.github/workflows/opsiyon-veri.yml) elle ya da dal itmesiyle çalışır; GitHub zamanlanmış
  çalışmayı yalnız main'den başlatır. Sürekli güncel veri için iş akışına `schedule` eklenip main'e alınması gerekir (Koordinatör).
- Arayüz: veri sayfası (IV, beklenen hareket, put/call, olağandışı işlem) sinyal içermediği için yine eklenebilir; kullanıcı kararı.

## Diğer kollara notlar
- Tasarım: Opsiyon sayfası için "Daha fazla" menüsünde yer gerekecek; onaydan sonra birlikte bakılacak.
- Motor ABD: app_build.py ve run_all.sh'a dokunmadım. Opsiyon sinyali filtre olarak kanıtlanırsa önce notuna yazacağım.
- Koordinatör: docs/notlar/README.md tablosuna "Opsiyon – ABD | kol/opsiyon | opsiyon.md" satırını eklemeni rica ederim. Dalda henüz paketlenecek bir şey yok. DoltHub erişimi için Actions şart (bulut ortamı izin vermiyor).
