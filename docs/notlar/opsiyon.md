> **ORGANİZASYON DEĞİŞTİ (2026-12-13, Direktör):** `kol/koordinator` dalındaki `docs/notlar/README.md` ve `docs/notlar/mudurluk-motor.md` dosyalarını oku (main'e girene kadar `git show origin/kol/koordinator:docs/notlar/README.md`). Bundan sonra yalnız README, kendi müdürlük dosyan ve bu notu oku. Bu notu ~60 satıra indir, eski kısımları `docs/notlar/arsiv/opsiyon.md` dosyasına taşı ve bu kutuyu sil.

# Opsiyon – ABD kolu (kol/opsiyon)

**Özet:** Bilanço ve oynaklık stratejileri sınamada geçemedi. erdem'in isteğiyle, sınanmış rakamlarıyla birlikte 3 aylık call önerileri ve takip kuralları eklendi (3. tur). Yeni literatür turu sürüyor.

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

## İkinci tur sınama (13 Ara 2026) — yine hiçbir şey entegre edilmedi
Kod: `engine/opsiyon/sina2.py`, `sina3.py`; sonuç: `veri/sonuc3.json`. Getiriler opsiyon primine göre %.
4. **Bilanço öncesi call (erdem: bilançosu yakın, iyi açıklama ihtimali, teknik olumlu):** Yahoo bilanço geçmişi (2.222 olay,
   2019-26). Call DoltHub IV ile BS'den fiyatlandı, gidiş-dönüş maliyet %10. Ortalama: tümü −%9,2 / −%5,0; teknik olumlu −%10,5 / −%4,1;
   son 4 bilançoda 4 beat −%8,8 / −%7,8; ikisi birden −%10,8 / −%7,8. Gerçek zincir fiyatlarıyla (375 olay): orta fiyat +%4,8 (medyan −%19),
   bid/ask ile −%10,8. Bilançonun gerçekten beat edeceğini bilsek bile −%2,6 / +%1,2 (IV çöküşü kazancı yiyor). → Kullanılmaz.
5. **Piyasa dibi sonrası 3 aylık ATM call:** Dip kuralı vekili: S&P 500 son 20 günde zirveden ≥%10 aşağıda ve VIX ≥ 30, kapanış 20g ortalamanın
   üstüne dönünce (2000-2026, 26 sinyal; projenin ML dip modeli değil, geçmiş sinyal dosyası yok). IV ≈ hisse HV × VIX/SPY HV, maliyet %6.
   Call ortalaması +%7,7 (medyan −%51, isabet %39), aynı hisseyi almak +%7,6 (medyan +%4,8, isabet %63). Teknik olumlu filtresi call'da −%2,0.
   26 sinyalin 13'ünde call zararda. → Hisse almaktan iyi değil, çok daha riskli. Kullanılmaz.
6. **Bilançodan 3 gün önce straddle alımı (Gao-Xing-Zhang):** gerçek zincir, 220 olay (209'u 2023-26). Orta fiyat −%0,5, fark çeyreği −%6,8,
   ask/bid −%13,1. Makaledeki etki küçük/likit olmayan hisselerde; bizim büyük hisselerde yok. → Kullanılmaz.
7. **Put eğimi:** DoltHub toplu sorgusu zaman aşımına düştü; hisse-gün bazlı dar sorguyla yeniden çekiliyor (DoltHub'da ayın ilk günlerinde zincir olan yalnız ~28 ay var).

## Üçüncü tur: takip kuralları ve uygulamaya eklenen opsiyon önerileri (13 Ara 2026)
erdem açıkça istedi: "opsiyon önerisi gelsin, riskini puanla, ihtimal ve getirisini söyle, portföye eklendikten sonra takip et, kademeli al/sat ver".
Sınama (`engine/opsiyon/sina4.py`, `veri/sonuc4.json`): 3 aylık ATM call, günlük BS yeniden fiyatlama, maliyet %6, getiri prime göre.
| Strateji / takip | Ortalama | Ortanca | Kârda | İlk yarı / son yarı ort. |
|---|---|---|---|---|
| Trend (teknik olumlu, 2019-26, 1.925 işlem) vadeye tut | +%35 | −%57 | %41 | +23 / +46 |
| Trend, kademeli sat (+%50 yarı, +%100 kalanın yarısı) | +%16 | +%25 | %55 | +12 / +19 |
| Trend, kademeli al (−%30'da yarım ekle) | +%42 | −%53 | %42 | +29 / +53 |
| Trend, aynı hisse (karşılaştırma, sermayeye göre) | +%4,7 | +%2,7 | %58 | |
| Dip dönüşü (2000-26, 26 sinyal) vadeye tut | +%7,7 | −%51 | %39 | −1 / +21 |
| Dip, kademeli sat | +%0,7 | +%2,1 | %50 | −5 / +9 |
Stop (−%50) ve 21 gün kala kapatma ortalamayı düşürdü, eklenmedi. Uyarı: trend testi 2019-26 boğa dönemi ve bugünkü büyük şirketler
(hayatta kalma yanlılığı); call getirisi büyük ölçüde kaldıraçlı hisse getirisi, opsiyona özgü bir avantaj kanıtlanmadı.

Eklenenler:
- `engine/opsiyon/oneri.py`: günlük en çok 12 öneri (dip sinyali etkinse dip, değilse trend), kontrat (~3 ay ATM call), risk puanı 1-10,
  kâr olasılığı (IV'ye göre vadede başabaş üstü), sınanmış isabet/ortalama/ortanca, vade içinde bilanço uyarısı; önerilen her kontrat
  `engine/opsiyon/takip.json`'da kâğıt üzerinde takip edilir (canlı başarı kaydı). Çıktı `docs/data/opsiyon.json`.
- `docs/opsiyon.js` (yeni): Opsiyon sayfası; opsiyon portföyü localStorage `opf` (Portföy kolunun verisine dokunmaz), günlük tavsiye
  (tut / kademeli sat / kademeli al) ve güncel risk puanı.

## Diğer kolların dosyalarına dokunulan yerler (Koordinatör ve ilgili kollar için)
- `engine/run_all.sh` (Motor): `python opsiyon/oneri.py ../docs/data || echo ...` artık EN BAŞTA (CUT satırından hemen sonra, `mkdir -p ../docs/data` ile). Neden: 96'nın tam analizinde (run 49124322644) Yahoo crumb isteği 429 aldı, opsiyon zincirleri boş döndü, 0 öneri çıktı. Git add listesine `opsiyon/takip.json`.
- oneri.py: boş zincirde 15 sn ve 45 sn bekleyip yeniden dener; atlananları sayıp log'a yazar (`opsiyon adaylar … sayac …`); en çok 24 geçerli adayda durur; o gün hiç zincir gelmezse son geçerli öneriler tarihiyle gösterilir (sayfada not çıkar).
- `docs/app.js` (Tasarım): APPV 95→96; Özet sayfasına "Opsiyon → Öneriler" bölümü (ABD/Genel); `data-goops` bağlama; render'da `view==='opsiyon'`;
  MOREV'e 'opsiyon'; eski Daha fazla listesine satır (menü artık alt çubukta yok).
- `docs/index.html`: `opsiyon.js` script satırı. `docs/sw.js`: önbellek pf-v96 ve SHELL'e opsiyon.js.
- Tasarım: sayfa mevcut sınıflarla (card, note, dsec, why, btn) yazıldı; yer ve görünüm değiştirilebilir.

## Bekleyen işler
- Bilanço adayı likit hisselerde yeniden sınanmalı: veri biriktikçe (her bilanço sezonu ~400 olay) ya da daha geniş likit evrenle.
- "Opsiyon veri" iş akışı (.github/workflows/opsiyon-veri.yml) elle ya da dal itmesiyle çalışır; GitHub zamanlanmış
  çalışmayı yalnız main'den başlatır. Sürekli güncel veri için iş akışına `schedule` eklenip main'e alınması gerekir (Koordinatör).
- Arayüz: veri sayfası (IV, beklenen hareket, put/call, olağandışı işlem) sinyal içermediği için yine eklenebilir; kullanıcı kararı.

## Diğer kollara notlar
- Tasarım: Opsiyon sayfası için "Daha fazla" menüsünde yer gerekecek; onaydan sonra birlikte bakılacak.
- Motor ABD: app_build.py ve run_all.sh'a dokunmadım. Opsiyon sinyali filtre olarak kanıtlanırsa önce notuna yazacağım.
- Koordinatör: docs/notlar/README.md tablosuna "Opsiyon – ABD | kol/opsiyon | opsiyon.md" satırını eklemeni rica ederim. Dalda henüz paketlenecek bir şey yok. DoltHub erişimi için Actions şart (bulut ortamı izin vermiyor).

## 13 Ara akşam · "Göremedim" incelemesi → 99 · Opsiyon Girişi
- Canlı (v98): data/opsiyon.json 12 öneri (16:21 UTC, eski=false). Sayfa çalışıyor.
- Sorun: ⚙ (Ayarlar) ekranında Opsiyon girişi YOKTU; tek giriş Özet'teki "Opsiyon" bölümüydü ve o yalnız ABD/Genel piyasa seçiliyken görünüyor. BIST/Kripto seçiliyken uygulamada hiç giriş yoktu (moreHTML alt menüden erişilemiyor).
- Düzeltme (kol/opsiyon): docs/app.js setHTML başına "Sayfalar" kartı + "◇ Opsiyon önerileri (ABD)" düğmesi (data-goops, piyasadan bağımsız); docs/opsiyon.js sayfa başına "‹ Geri" (Özet'e döner); APPV 99 "Opsiyon Girişi", sw pf-v99. BIST Özet'ine ABD içeriği konmadı (94 · Yerli kuralı).
- Tarayıcı sınaması (Actions, canlı veriyle): BIST'te ⚙→Opsiyon 12 kart; ABD'de Özet 2 giriş + ⚙ 1; Geri çalışıyor; JS hatası yok.

## 13 Ara 19:10 UTC · Literatür turu 3 (gerçek alış/satış fiyatıyla), veri 2019-05 → 2023-05 (42 ay, ~81 hisse)
- Put eğimi (Xing-Zhang-Zhao): etki yok, işaret ters (21g LS +%0,07 t 0,07; 63g −%1,1). GEÇMEDİ.
- Goyal-Saretto (HV12/IV, aylık ATM straddle, uzun ask / kısa bid, vadede içsel değer; sina6.py): orta fiyatla +%12,4/ay (t 2,2), gerçek dolumla −%3,5/ay (2019-21 −7,2, 2022-23 +1,7). Medyan straddle aralığı %8,6. GEÇMEDİ (maliyet kârı yiyor).
- Call-put IV farkı (Cremers-Weinbaum, hisse sinyali): 21g yüksek-düşük beşli +%1,62/ay t 2,53, isabet %62; 63g +%1,41. Yalnız ilk dönem var → 2023-26 verisi çekiliyor (run 49151053661), ikinci dönemde tutarsa ABD hisse/opsiyon filtresi olarak önerilecek.

## 13 Ara 19:35 UTC · 100 · İşlemlerde Opsiyon (erdem: "Opsiyonu işlemler ABD ye ekle")
- **Tasarım koluna not:** İşlemler alt sekmelerine (docs/app.js) dokunuldu. ABD/Genel seçiliyken TRG'ye 'opsiyon' eklenir (Günlük / Haftalık / Aylık / Riskli / Opsiyon N). BIST/Kripto'da yok (94 kuralı). subtabs() opsiyon sayısını window.opsSay()'den alır; render'da opsiyon görünümü subtabs()+opsHTML(); go('trade') kayıtlı tradeWin TRG'de yoksa 'gunluk'a döner.
- opsiyon.js: opsRender yalnız #ops'u yeniler (alt sekmeler kalır); İşlemler içindeyken Geri düğmesi gizli; ⚙ girişi duruyor. APPV 100, sw pf-v100.
- Actions tarayıcı sınaması (canlı veri): ABD ve Genel'de alt sekme "Opsiyon 12", 12 kart, portföye ekle çalışıyor, İşlemler'e dönünce Opsiyon açık kalıyor; BIST'te sekme yok, eski tradeWin=opsiyon → Günlük; JS hatası yok.

## 13 Ara 20:50 UTC · Vade yaklaşırken fiyat opsiyon pozisyonuna çekiliyor mu? (erdem isteği)
- Literatür: Ni-Pearson-Poteshman 2005 (JFE): vade günü opsiyonlu hisselerin kapanışı strike'larda kümelenir; sebep piyasa yapıcının delta hedge'i + manipülasyon; getiriye etkisi vade başına ~0,17 puan. Avellaneda-Lipkin 2003 mekanizma modeli. Haftalık opsiyonlarda da sürüyor (Zhang-Chen-Cai 2015). "Max pain" (alıcıların toplam kazancının en düşük olduğu fiyat) için akademik sağlam test yok.
- Bizim sınama (sina7_pin.py, 88 hisse, 2015-26, bölünme düzeltilmiş gerçek fiyat): $5 strike katına %10 adımdan yakın kapanış: 3. cuma %22,8 / diğer cumalar %20,3 (2015-20), %21,5 / %20,0 (2021-26). Etki VAR ama küçük (+1,5 puan); yönü söylemez, alım-satım kuralı olmaz.
- Put/call ağırlığı → yön (max pain) testi için geçmiş açık pozisyon (OI) verisi gerekiyor; DoltHub'da OI yok. Bu yüzden engine/opsiyon/maxpain.py her analizde Yahoo'dan en yakın 2 vade + aylık vade için max pain, yakın put/call OI, en büyük OI strike'ını kaydediyor (veri/maxpain.csv.gz; run_all.sh'ta oneri.py'den sonra). `python maxpain.py deg` vadesi gelenleri değerlendirir (yön isabeti, max pain'e yaklaşma, put ağır / call ağır getiri). İlk görüntü 13 Ara: 224 satır. Hisselerde Pzt/Çar/Cuma vadesi olduğu için birkaç haftada yüzlerce gözlem birikir.
- Dikkat: düşüş sonrası max pain çoğunlukla fiyatın üstünde (bugün neredeyse hepsi). Değerlendirmede genel ortalamaya dönüşten ayırmak için hisse başına kıyas yapılmalı.

## 13 Ara 21:30 UTC · 101 · Riskli Ucuz Opsiyon (erdem: "riskli ucuz opsiyonlar öner uzun vade çok kazandıracak ... iyi bir bilanço")
- Sınama sina8_ucuz.py → veri/sonuc8.json (2019-26, 88 hisse, aylık giriş, BS + DoltHub ATM IV, maliyet %10). 1 yıl %20 OTM call, son 4 bilançoda beklenti üstü: vadeye tut kârda %27 / %40 (2019-22 / 2023-26), ortanca −%100, ortalama +%19 / +%214; +%200'de yarısını sat: kârda %43 / %58. Yıllar: 2020 +140, 2021 +8, 2022 −49, 2024 +125, 2025 +151. Piyasaya bağlı piyango; filtreler (trend, beat, ucuz prim) "hepsi"ni geçmiyor. Hayatta kalma yanlılığı (bugünkü büyük şirketler) ve boğa piyasası uyarısı.
- oneri.py ucuz(): en çok 40 hisseye bakar (teknik olumlu + düşük oynaklık önce), son 4 bilanço beat şartı, ~365 gün (270-500) vade, ~%20 OTM, aralık ≤%25, prim ≤%8; en çok 6; risk ≥9. Kâğıt takibe tur 'ucuz' ile girer, kural +%200'de yarısını sat. Yahoo vermezse son geçerli liste (T['son_ucuz']).
- opsiyon.js: "Riskli ucuz opsiyonlar (uzun vade)" bölümü (piyango uyarısı + sınama + yıllar), ucuzKart, portföyde ucuz pozisyon için +%200 kuralı; alt sekme sayısı ucuz dahil. APPV 101, sw pf-v101.
- Klinik/şirket olayı takvimi: ücretsiz erişilebilir kaynak yok, kullanılmadı.

## 13 Ara 21:55 UTC · 103 · Opsiyon Netliği (Çelişki taraması: ORTA 3, KÜÇÜK 6 ve 8)
- İki ölçü ayrı etiketlendi: "Vadede kârda olma ihtimali" (bugünkü örtük oynaklıktan) ve "Geçmiş sınamada kârla kapanan" (aynı tip, takip kuralıyla). Sayfanın başında ikisinin tanımı var.
- EN modu: opsiyon.js kendi metinlerini window.LANG'a göre veriyor (L(tr,en)); i18n.js'e dokunulmadı. app.js'te Özet opsiyon kartı, ⚙ "Pages" düğmesi ve İşlemler alt sekmesi "Options" İngilizce. Sayılar dil yerel ayarıyla.
- Türkçe ek hatası ("%6’i") yok: yüzdeler ek almadan yazılıyor ("prim / hisse fiyatı: %6").
- Tasarım koluna not: i18n.js'te 'Not'→'Note' eşlemesi İngilizce cümlelerdeki "Not" kelimesini bozuyor ("Not investment advice" → "Note investment advice"); opsiyon tarafında cümleyi değiştirerek kaçındım.

## 13 Ara 23:20 UTC · Tur 3 ikinci dönem (egim2 2019-05 → 2026-12, 85 ay)
- Call-put IV farkı (Cremers-Weinbaum) 21g LS: 2019-22 +%1,62/ay (t 2,53) → 2023-26 −%1,21 (t −1,63). İşaret döndü, GEÇMEDİ.
- Put eğimi: 2019-22 etkisiz, 2023-26 teorinin tersi (dik eğim daha iyi, t −3,4). Tutarsız, GEÇMEDİ.
- Goyal-Saretto gerçek bid/ask, 83 ay: orta fiyat +%11,8/ay (t 3,0) ama gerçek dolum −%3,8/ay. GEÇMEDİ.
- Sıradaki fikir: Vasquez vade yapısı (volatility_history'de farklı vadeli IV varsa), Cboe tarzı sistematik prim satışı ETF'lerde (BXM/PUT) gerçek fiyatla.

## 14 Ara 00:00 UTC · OI kaydı analizden ayrıldı
- 13 Ara akşam iki Piyasa çalışmasında (49166054788, 49168086560) analiz sonundaki maxpain.py 106/106 hata verdi (Yahoo kısıtlaması; başta çalışan oneri.py sorunsuz: 12 öneri + 6 ucuz).
- Çözüm: run_all.sh'tan maxpain satırı çıkarıldı; .github/workflows/opsiyon-oi.yml ayrı iş akışı (hafta içi 13:30 UTC = 16:30 TR, kendi eşzamanlılık grubu, bot olarak engine/opsiyon/veri/maxpain.csv.gz commit eder, 4 kez pull --rebase --autostash -X ours + push dener). maxpain.py artık oneri.opsiyonlar ile 429'da bekleyip yeniden deniyor ve ilk 3 hatayı yazdırıyor. Bulutta deneme: 224 satır, 0 hata.

## 14 Ara 14:20 UTC · 117 · Opsiyon Fiyat Filtresi (erdem: 1 opsiyon fiyatı aralıkları 0-300 … 3000-5000, diğerleri)
- "1 kontrat fiyatı" = alış (ask) × 100 hisse, $. Kartlarda "1 kontrat: X$" yazıyor.
- oneri.py: adaylar tahmini kontrat fiyatına (0,4·S·σ·√T·100) göre aralıklara dağıtılıp sırayla denenir (en çok 48 geçerli, aralık başına 8); J['havuz'] her aralıktan en iyi 6 öneri, J['aralik'] sınırlar. Ana liste (Tümü) eskisi gibi en düşük riskli 12. Yahoo boş dönerse son havuz (T['son_havuz']). Ucuz grup 12'ye, bakılan 50'ye çıktı (Tümü'de ilk 6).
- opsiyon.js: "1 kontrat fiyatı" düğmeleri (Tümü + 8 aralık, sayılarıyla; localStorage 'opsAr'), filtre bugünkü önerilere ve riskli ucuz bölüme uygulanır; boş aralıkta öneri olan aralıklar yazılır. TR/EN.
- Not: ABD piyasası açılmadan (14:30 UTC öncesi) Yahoo'da bid 0 → kontrat_yok; gece analizinde sorun yok.

## 14 Ara 20:25 UTC · 118 · Opsiyon Fiyat Aralığı (erdem: "min ve maks olarak gireyim")
- Fiyat filtresi artık "En az $" / "En çok $" kutuları + Göster (Enter da çalışır); hazır aralık düğmeleri kaldı ve kutulara yazar. Boş kutu = sınırsız; min>max ise yer değiştirir. localStorage 'opsFiyat' {min,max} (eski 'opsAr' kullanılmıyor). Boş sonuçta en yakın alt/üst öneri fiyatı yazılır. Riskli ucuz bölüme de uygulanır.
- oneri.py: havuz artık tüm geçerli adaylar (en çok 48; aday toplama aralık başına en çok 8), serbest aralıkta eksik kalmasın.

## 14 Ara 21:30 UTC · Bilanço öncesi call + risk kategorileri + kısa metin (erdem: "bilançoda çok artabilecek hisseler de ekle, risklerine göre kategorize et puanla, çok açıklama yazma")
- Sınama sina9_bilanco.py → veri/sonuc9.json (2.221 olay 2019-26; bilançodan önceki gün ~1 aylık call al, ertesi gün sat; BS + DoltHub IV, maliyet %10). Hiçbir seçim kârlı değil: hepsi −9,2/−5,0; geçmiş tepki ort>%2 −14/−10; ≥3 artı + 4 beat −13/−17; en iyisi ≥3 artı + teknik olumlu, %5 yukarı call: −0,9 / −4,2, kârla kapanan %42/%32. Hisse tepkisi seçimle öngörülemiyor.
- erdem istediği için eklendi (en az kötü kural, sınama rakamı bölüm başında): oneri.py bilanco_grup(): teknik olumlu + son 4 bilanço tepkisinin ≥3'ü artı + bilanço 2-30 gün içinde; vadesi bilançodan ≥5 gün sonra, ~%5 yukarı call, aralık ≤%20; en çok 8; risk ≥8. Kâğıt takip tur 'bilanco', bilanço sonrası gün "sat" ve kapanır. J['bilanco'], J['bil_ist']. 14 Ara: bilanço sezonu dışında, 0 aday (bilançosu 30 gün içinde ve teknik olumlu tek hisse CCL).
- opsiyon.js: risk kategorisi (puan 1-5 düşük, 6 orta, 7-8 yüksek, 9-10 çok yüksek; opsiyonlar arasında) kartta "Yüksek risk · 7/10" ve filtrede düğmeler (sayılarıyla, fiyat filtresiyle birlikte; localStorage 'opsFiyat' {min,max,risk}). Kartlar kısaldı (1 kontrat · başabaş · tek satır ek bilgi); uzun uyarı ve sınama metinleri "Açıklama" altında katlı (silinmedi). Yeni bölüm "Bilanço öncesi (kısa süreli)". APPV/sw değiştirilmedi (Koordinatör).

## 18 Ara · Makaleler (erdem'in 2 PDF'i)
- SWP-4085 = Bertsimas & Popescu (MIT Sloan WP 4085, 1999), "On the relation between option and stock prices: a convex optimization approach". Konu: dayanak fiyatının momentlerinden (ve diğer opsiyon fiyatlarından) opsiyon fiyatı için arbitrajsız alt/üst sınır. Hisse yönü tahmini İÇERMİYOR → Motor ABD'ye iletilecek bulgu yok.
- Uygulanan: "kâr ihtimali" artık modelden bağımsız, zincirden: P(S_T > başabaş) = −dC/dK (Breeden-Litzenberger), fiyatlar önce arbitrajsız (strike'a göre azalan) yapılır. Zincirde yeterli strike yoksa eski Black-Scholes (IV) değeri. Eski değer `kar_bs` alanında. oneri.py zincir_olas(); ana öneriler, ucuz ve bilanço grubu.
- Düzeltme (Koordinatör bulgusu): ilk sürüm eğimi X'in yarım aralık solunda ölçüyordu (+6-7 puan şişme). Artık her aralığın eğimi orta noktasına konup X'te doğrusal ara değerleniyor. Sentetik BS zincirinde (S=100, %30, 3 ay, 5$ aralık) zincir/gerçek: 95 0,604/0,605 · 100 0,472/0,470 · 105 0,348/0,344 · 112 0,205/0,203.
- Karşılaştırma, düzeltme sonrası (3 ay ATM, zincir/BS %): AAPL 37/31, KO 37/34, NVDA 32/30, PFE 33/32, JPM 37/33, TSLA 34/31, MCD 34/32, XOM 34/31. Zincir genelde birkaç puan yüksek (faiz ve eğim dahil). Bu bir piyasa fiyatlaması, kesin tahmin değil; sayfadaki tanım güncellendi.
- w10925.pdf bozuk geldi (425 baytlık "403 Forbidden" sayfası). erdem'den yeniden istendi. Opsiyon hacminin hisse getirisini öngörmesi gibi bir konuysa maxpain toplayıcısına put/call hacmi eklenip ileriye dönük sınanabilir; sonuç önce Koordinatör'e.
- w10925 = Pan & Poteshman (2004), "The Information in Option Volume for Future Stock Prices" (Koordinatör'ün kaynakça araması; tam metin henüz okunmadı). Ana bulgu: put/call hacim oranı düşük hisseler sonraki hafta iyi. Ancak sinyal halka açık olmayan "alıcının açtığı pozisyon" verisine dayanıyor. Geçmiş hacim verimiz yok, bu yüzden ileriye dönük sınanacak: maxpain.py artık cvol/pvol kaydediyor (13:30 UTC = önceki seans hacmi). `python maxpain.py hacim` en düşük ve en yüksek put payı beşlilerinin 5 günlük getiri farkını ölçer. En az 20 gün veri gerekiyor (≈ Ocak ortası). Sonuç önce Koordinatör'e gidecek, hisse kuralına dokunulmayacak.
- Pan-Poteshman tam metin okundu (RFS 2006, 1990-2001 CBOE). Gizli "açılış-alım" put/call oranı: düşük-yüksek beşli farkı ertesi gün +42 bp (t 28,6), haftada >%1; derin OTM sözleşmelerde en güçlü. HALKA AÇIK sinyal (Lee-Ready alıcı hacmi, 1990-96): tek başına ertesi gün 30 bp, 2. gün −3,6 (t −1,7, kayboluyor), 6-20. günlerde ters dönüyor; gizli sinyalle birlikte konunca 5 bp (t 1,7), anlamsız. Yazarlara göre bu bir piyasa verimsizliği değil, gizli bilgi. Bizim elimizdeki veri (Yahoo toplam hacim, alıcı/satıcı ayrımı yok, ertesi sabah görülüyor) makaledeki halka açık sinyalden de zayıf → beklenti: kullanılabilir kenar yok. Yine de ucuz olduğu için ileri sınama sürüyor: hacim_deg 1 ve 5 gün, giriş kayıt gününün AÇILIŞI, tüm hacim + yalnız OTM hacim (cvol_otm/pvol_otm eklendi). Hisse kuralına öneri yok.

## 18 Ara · Ucuz, yüksek risk, hedefli (erdem: "fiyatı düşük riski büyük mantıklı opsiyonlar", "%10 için girmeyelim", "min %60-70")
- oneri.hedefli(): motorun AÇIK AL verdiği ABD hisseleri (engine/takip.json, LONG, durum acik). Vade ≥ işlem bitişi + 14 gün. Hisse işlem bitişinde 1. hedefteyse (BS, bugünkü IV) en az +%70 kazandıran kullanım fiyatlarından EN DÜŞÜĞÜ (tutma ihtimali en yüksek). Kaldıraçlı/ETF hariç (history_metadata instrumentType). Alanlar: hedef_kazanc, t2_kazanc, stop_kayip, kayip_olasiligi (vadede başabaş altı; zincir, BS'den 15 puan sapıyorsa BS), risk 9. Satış: +%70, hisse stopu, işlem bitişi. Kâğıt kaydında kapanır (hedef_sat). SINANMAMIŞ etiketiyle; opsiyon katmanı sınanmadı.
- 18 Ara canlı deneme: 10 öneri, 33$-8.450$; hedef kazanç +%70…+%470, stopta −%78…−%99, zarar ihtimali %61-76.
- "%60-70" işlem başına kazanç hedefi diye okundu (başarı oranı değil); erdem'e taslakla soruldu.

## 18 Ara · OCC put/call sınaması (sina10_occ.py → veri/sonuc10_occ.json)
- Veri: marketdata.theocc.com volume-query, günlük TÜM hisseler raporu (symbolType=ALL), hesap türü C müşteri / F kurum / M piyasa yapıcı, call/put. Açılış/kapanış ve alıcı/satıcı ayrımı YOK. 2024-12-18 … 2026-12-17, 501 işlem günü, en hacimli 600 hisse (ETF'ler all_syms.json ile çıkarıldı).
- Sinyal D kapanışı sonrası → giriş D+1 açılış; piyasadan arındırılmış; düşük−yüksek put payı beşlisi; put payı ve anormal put payı (kendi 20g ortalamasından fark).
- Sonuç: hiçbiri anlamlı değil, yıllar arasında işaret dönüyor. Müşteri put payı 1g −2,1 bp (t −0,5; 2025 +1,5 / 2026 −6,0), 5g −3,9 bp (t −0,1), 20g −8,8 bp (t −0,05). Müşteri anormal 1g +1,5 (t 0,6), 5g +5,2 (t 0,2). Kurum ve piyasa yapıcı da |t|<1,8. → Entegre edilmedi, Motor ABD'ye iletilecek bir şey yok. Makaledeki etki gizli açılış-alım verisine bağlı; halka açık veriyle bugün kenar yok.
- 18 Ara erdem: "Sen yine de koy her gün verisiyle test edelim test ettikçe güncellersin". → engine/opsiyon/occ.py: opsiyon-oi.yml'de (hafta içi 13:30 UTC) eksik günleri çeker (veri/occ/YYYYMMDD.csv.gz, müşteri c/p, hisse, ≥100 kontrat; 501 gün tohum ~7 MB, günde ~13 KB), sınamayı yeniler (ppa/pp 1/5/20g, tüm/son 12 ay/son 3 ay), veri/occ_ozet.json yazar (call/put ağırlığı en çok artan 10'ar hisse). oneri.py J['occ']; sayfada "Opsiyon akışı · sınanmamış · bilgi". AL-SAT'a bağlı değil. avantaj bayrağı: ppa_5g t≥2 ve son 12 ay t≥1,5 → olursa önce Koordinatör'e rakamlarla.
- Güvenilirlik sınamaları (sina11_occ.py → veri/sonuc11_occ.json, 2025-01…2026-12, giriş D+1 açılış, piyasadan arındırılmış): en hacimli 200 hisse ppa 1g −0,1 bp (t 0,0), 5g −4,9 (t −0,2); 200-600. hisseler 1g +5,2 bp (t 1,87; 2025 +2,5 / 2026 +8,0), 5g +4,1 (t 0,2); uç %10 dilim ppa 1g +4,5 (t 1,4), 5g −6,0; olağandışı hacim günleri (≥3× 20g ort.) pp 1g −2,1, 5g +7,6 (t 0,1); yalnız alım tarafı 1g +2,3 (t 1,3). 18 sınama içinde tek sınırda sonuç küçük hisselerde 1 gün; günlük ~5 bp, küçük hisselerin alış-satış farkı bunu yer, çoklu sınama düzeltmesinde anlamsız. Makaledeki "halka açık sinyal yalnız 1 gün" bulgusuyla uyumlu. occ.py artık bunu da her gün izliyor (kucuk_ppa_1g). Entegre edilmedi.
- 18 Ara erdem: "Yok opsiyonlar için geliştirme yap sadece" → OCC akışı hisse için izlenmez, yalnız opsiyon tarafı. sina12_occ_ops.py (→ veri/sonuc12_occ_ops.json): DoltHub günlük ATM IV (94 büyük hisse) + OCC müşteri put payı (son 5 gün), 2025-26. Call ağırlığı en yüksek beşli − en düşük: IV sonraki 1 gün +0,2 puan (t 5,1), 5 gün +0,4 (t 2,4), 20 gün +0,9 (t 1,5), 60 gün +0,2 (t 0,2); 3 aylık ATM call model getirisi (maliyetsiz) 1g +%1,1 (t 3,2), 5g +%3,4 (t 1,95), 20g +%10,7 (t 1,4), 60g +%21,6 (t 0,8); hisse getirisi farkı yok (t ≤1,2). Yorum: müşteri call talebi IV'yi birkaç gün yukarı itmeye devam ediyor (talep baskısı), etki kısa; önerilerimiz 1-3 ay tutulduğu için anlamlı kenar yok; 5 günlük alım-satım ATM call alış-satış farkıyla (%2-5) sınırda. Entegre edilmedi. Model fiyatı yerine gerçek fiyatla ileri sınama için maxpain.py artık ATM call bid/ask/IV kaydediyor (atm_k, atm_bid, atm_ask, atm_iv).

## 18 Ara · Kırılım sonrası ucuz call (erdem fikri) — sina13_kirilim.py → veri/sonuc13_kirilim.json
- Kırılım: kapanış > önceki 50g zirve, hacim ≥1,5× 20g ort., kapanış > 200g ort. Opsiyon 3 aylık ATM ve %10 OTM call, BS; maliyet ±%3 prim; çıkış 20/40 iş günü ya da +%100. A: DoltHub gerçek IV, 94 büyük hisse, 2019-26 (asıl ölçü). B: OCC'deki 600 hisse, 2005-26, IV yerine HV×1,15 (bilanço çevresinde IV primi yok → B'nin bilanço sonuçları geçersiz; hayatta kalan yanlılığı büyük).
- A, %10 OTM, 40 gün ortalama: rastgele gün +14,7, kırılım +13,8 (kırılımın katkısı YOK), kırılım+boğa +15,0. Ucuz opsiyon (IV/HV kendi 1y medyanının altı): kırılım+ucuz +23,1 vs kırılım+pahalı +5,1 (8 yılın 7'sinde ucuz önde; 2022 hariç); rastgele+ucuz +21,1 vs pahalı +8,1 (6/8 yıl). Düşük fiyat (<20$) n=133: +21,3 ama yarılar 31/9. Kırılım+boğa+ucuz+bilanço n=396 +38,9 ama ilk yarı +5,6 / son yarı +58,8; aynı süzgeç rastgele günde +24,8; yıllar karışık (2021 −11, 2022 −3).
- Yorum: kırılım opsiyon için kenar vermiyor; tutarlı tek etki "ucuz opsiyon" (IV/HV düşük). Ancak gerçek fiyatlı Goyal-Saretto (IV−HV) daha önce geçmemişti ve model fiyatında IV ölçüm gürültüsü ucuzluğu abartabilir → SINIRDA, Koordinatör'e rakamlarla yazıldı; bağlanmadı.

## 18 Ara · Kendi aday koşullarım (erdem: "Bu fikirleri senin bulman lazım") — sina14_adaylar.py → veri/sonuc14_adaylar.json
- 94 hisse, gerçek IV, 2019-26, her 5. gün bir olay (31.606), 3 ay %10 OTM call, 40 gün / +%100, maliyet ±%3. Tüm olaylar ort. +%13,8. "fark" = koşul − tümü; yıl = 8 yılın kaçında tümünü geçti.
- erdem'in: E1 kırılım −2,2 (3/8), E2 boğa +2,2 (1/8), E3 ucuz IV/HV +4,8 (7/8; ilk yarı −1,0, son +9,9), E4 bilanço vadede −2,9 (2/8).
- Benim: K1 IV sırası düşük (kendi 1y aralığının alt %20'si) +16,0 (7/8; yarılar +17,6/+14,4; ortanca +%42; kârda %53). K8 K1+boğa +16,7 (7/8). K5 sıkışma (HV20/HV100<0,7, 50g üstü) +6,2 (5/8). K2 bilanço sonrası olumlu tepki +3,2 (4/7, n 630). K9 K2+K1 +11,9 (n 266, yarılar +36/−0,2). K3 momentum −2,5. K4 trendde geri çekilme −5,2. K6 piyasa dipten dönüş −22,9.
- K1 ayrıştırma: hisse 40g getirisi aynı (+3,3 vs +3,0); IV 40 günde +3,8 puan (tümü +0,2) ve düşük IV'de kaldıraç yüksek (IV sabit tutulunca +44,8 vs +24,1) → kazanç boğa sürüklenmesinin kaldıracı + IV'nin ortalamaya dönüşü. UYARI: DoltHub IV ~1 aylık ATM; 3 aylık opsiyonu bununla fiyatlamak, IV düşükken (vade yapısı yukarı eğimli) girişi ucuz gösterir → K1 abartılı olabilir. Gerçek 3 aylık fiyatla doğrulanmadan bağlanmadı; maxpain ATM bid/ask kaydı + öneri kâğıt kaydıyla ileri sınanacak.
- 18 Ara erdem: "Sil kurallar ve geçmiş sınamayı" → opsiyon.js'ten 'Kurallar ve geçmiş sınama' bölümü (tür kartları, Takip kuralları, Önerilerin canlı kaydı) kaldırıldı. Motor istatistik/kayit üretmeye devam ediyor (opsiyon.json). Takip kuralı metni Koordinatör üzerinden Tasarım'ın kılavuzuna.
- 18 Ara 22:00 UTC HATA DÜZELTMESİ: run 50385338141'de takip döngüsü çöktü (borsadan çıkmış hisse, boş fiyat serisi → IndexError, opsiyon.json yazılmadı). son_fiyat() boş seride None; takip döngüsünde kayıt başına try (SAY['hata']).
- 19 Ara erdem onayı ("1 eklensin"): oneri.iv_sira() IV sırası (DoltHub iv.csv + maxpain atm_iv, en yakın vade; son 1 yıl, ≥100 gün, son veri ≤7 gün) → her öneride iv_sira/iv_etiket (ucuz ≤0,2, pahali ≥0,8, orta). Ana öneriler ve riskli ucuz: ucuz olanlar öne; seçim kuralı aynı. Kartta 'Opsiyon ucuz/pahalı (kendi geçmişine göre)' (TR/EN, üzerine gelince açıklama). Hedefli liste hisseleri çoğunlukla 94'lük IV evreninde olmadığı için etiketsiz kalabilir.
- TASARIM'A NOT (19 Ara): docs/opsiyon.js'te turuncu kalan iki yer var; renk ölçeği kararı Tasarım'da. (1) Risk kategorisi renkleri RKR: Düşük var(--g), Orta var(--o,#e09a2b), Yüksek #e8622c, Çok yüksek var(--r). (2) Öneri kartında "vadeden önce bilanço" uyarısı var(--o). Seçtiğiniz renkleri yazarsanız Opsiyon kolu uygular. "Opsiyon pahalı" etiketi --mute'a çekildi (54a86b7).

## 20 Ara · Küçük Bütçe (GitHub #5, erdem "Hepsi evet")
- engine/opsiyon/kucuk.py: işlem başına ≤500 $ (kontrat ask×100 + 0,65 $ giriş + 0,65 $ çıkış rezervi), Decimal, 1 sent, ROUND_HALF_UP, bütçe kontrolü yuvarlamadan sonra (500,00 kabul, 500,01 ret). Tek bacaklı long call, tam kontrat. Süzgeç: vade 15-90 g (≈30 ve ≈60 günlük iki vade), K hissenin %0-25 üstü, bid>0 ve ask≥bid, makas ≤%25, açık poz. ≥100, son işlem ≤3 gün. Dilimler ≤25/50/100/200/300/500 (üst sınır dahil), dilim başına piyasa kâr ihtimaline göre 8, aynı hisse+vadeden tek. Aday: teknik olumlu HISSE + motorun açık AL verdiği ≤150 $ hisseler (ilk 30).
- Kart: en çok kayıp (toplam maliyet), komisyonlu başabaş, vadede net 2×/3×/5× için hisse hareketi, piyasa ihtimali, makas, açık poz., son işlem; açıklamada zaman erimesi, oynaklık düşüşü, 100 hisseye dönüşme ve gereken sermaye. Bütçe seçimi localStorage 'opsButce' (25/50/100/200/300/500 ya da özel ≤500); varsayılan seçim yok. Kâğıt kaydı tur 'kucuk': giriş ask, değerleme bid, 2×'te ya da vadeye 7 gün kala sat.
- Testler: python engine/opsiyon/test_kucuk.py (sınır, ücretle aşım, 1/2 kontrat, yuvarlama, dilim, gerekli fiyat). Sınanmamış; gerçek geçmiş zincir verisi yetersiz (bilanco_zincir 2.588 kaydın 375'i tam).

## 20 Ara · OCC küçük hisse sınamasında ileriye bakma düzeltildi
- sina11_occ.py ve occ.py sina(): büyük/küçük grup artık her gün yalnız önceki 60 seansın ortalama müşteri hacmiyle (eskisi tüm dönem ortalaması = ileriye bakma, ChatGPT #6 bulgusu). Eski sürüm `python sina11_occ.py eski` → veri/sonuc11_occ_eski.json.
- Küçük hisse ppa 1g: eski +5,2 bp t 1,87 (2025 +2,5, 2026 +8,0) → yeni +7,1 bp t 2,52 (2025 +3,2, 2026 +10,9). Üç dilim 1g +4,5/1,39 → +6,3/2,02. 5g ve 20g yine yok.
- Yorum: düzeltme bulguyu zayıflatmadı, ama 18 denemeden biri; 1 günlük 7 bp işlem maliyetinin altında. Entegre yok, günlük izlemede kalıyor.

## 20 Ara · #6/#7 sınaması (sina15_67.py, rapor docs/arastirma/opsiyon-rapor-6-7.md)
- Ön kayda göre: akış (A1/A2/A3) ve kırılım (B3, B4) geçmedi; A3∩B4 1 gün, ölçülemedi. Ölçütü geçen yalnız IV düşük/sıkışma put'ları (B1, B2, B1+B2) ama mutlak zararda, taban karşılaştırmasında yalnız B1+B2 put +19 $ kalıyor (2020/2026'ya dayalı). Model fiyatı (skew yok) + hayatta kalan yanlılığı. Entegre yok.
- İşlem defteri 24 MB, repoda değil: /mnt/project-files/opsiyon/islemler15_67.csv.gz.

## 20 Ara · Küçük Bütçe düzeltmesi (ChatGPT bulgusu, denetim kolu doğruladı)
- gerekli_fiyat çıkış komisyonunu iki kez sayıyordu. Yeni: S = K + (kat × fiilen ödenen giriş + 0,65)/100, giriş = ask×100 + 0,65; gösterilen fiyat ROUND_CEILING (K=10, ask=1: tam 11,013, gösterilen 11,02). gerekli_fiyat_tam yuvarlamasız.
- son_islem(): lastTradeDate satır bazında; NaT/bozuk/ileri tarih → bayat sayılır, hissenin diğer satırları kesilmez. Testler test_kucuk.py (7/7).

## 25 Ara · Fidelity sunumu (erdem "Opsiyon için güncelleme yap") — YAYINDA DEĞİL, erdem görecek
- oneri.py seviye_ekle(): kartlara 3 aylık destek/direnç (63 gün en düşük/yüksek kapanış, bilgi). opsiyon.js: svy()/plan() satırları (trend/dip ve küçük bütçe kartlarında çıkış planı).
- sina16_ta.py: sunum fikirleri (direnç kullanım fiyatı, spread, Bollinger daralması/yaslanma/çıkış, SMA63) + K2/K3/K4. Hiçbiri ölçütü geçmedi; K4 182 gün geçti ama model/hayatta kalan yanlılığına şüpheli. Bugünkü trend kuralı da 45 günlük %70 şartını geçmiyor (%64,5). Rapor docs/arastirma/opsiyon-fidelity-degerlendirme.md.
