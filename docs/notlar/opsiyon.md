# Opsiyon – ABD kolu (kol/opsiyon)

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

## Bekleyen işler
- Kullanıcı onayı: gece Actions taraması (~100 likit hisse) + arşiv, DoltHub ile 1. aşama testi, arayüz.

## Diğer kollara notlar
- Tasarım: Opsiyon sayfası için "Daha fazla" menüsünde yer gerekecek; onaydan sonra birlikte bakılacak.
- Motor ABD: app_build.py ve run_all.sh'a dokunmadım. Opsiyon sinyali filtre olarak kanıtlanırsa önce notuna yazacağım.
- Koordinatör: docs/notlar/README.md tablosuna "Opsiyon – ABD | kol/opsiyon | opsiyon.md" satırını eklemeni rica ederim. Dalda henüz paketlenecek bir şey yok. DoltHub erişimi için Actions şart (bulut ortamı izin vermiyor).
