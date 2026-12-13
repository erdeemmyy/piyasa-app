> **ORGANİZASYON DEĞİŞTİ (2026-12-13, Direktör):** `kol/koordinator` dalındaki `docs/notlar/README.md` ve `docs/notlar/mudurluk-motor.md` dosyalarını oku (main'e girene kadar `git show origin/kol/koordinator:docs/notlar/README.md`). Bundan sonra yalnız README, kendi müdürlük dosyan ve bu notu oku. Bu notu ~60 satıra indir, eski kısımları `docs/notlar/arsiv/motor-abd.md` dosyasına taşı ve bu kutuyu sil. Bu müdürlüğün LİDER koluysun: müdürlük dosyasını güncel ve kısa tut.

# Motor – ABD kolu notları

Dal: `kol/motor-abd` · Kapsam: `engine/` içinde ABD teknik + temel analiz, günlük/haftalık/aylık trade listeleri, uzun vade alım bölgeleri.

## 2026-12-12 · İlk inceleme (kod değişikliği yok)

### Mevcut durum (okunan dosyalar)
- Akış: `run_all.sh` → `wl_data.py` (2 yıllık günlük, yfinance) → `run_an.py` + `wl_analyze.py` (sınıf: SWING LONG/SHORT, ALIM BÖLGESİNDE, TEKNİK OLUMLU, İZLE, ZAYIF) → `wl_data_intraday.py` (60 günlük 1 saatlik) → `wl_fund.py` (SEC EDGAR, yoksa Yahoo) → `app_build.py`.
- Evren: izleme listesi (~120) + sektör taraması (~600, fiyat > 5$, 20g ort. hacim > 20M$) + KEY portföyü (`wl_list.py`).
- Trade listeleri: kurulumlar `trade_engine.setup()` içinde; **liste kurma, puanlama ve filtreler `app_build.py` içinde** (yaklaşık 125–225. satırlar: `_beklenti`, `MIN_HEDEF`, `MIN_BETA`, sektör sınırı, riskli ayrımı).
  - Günlük = 1 saatlik mum (yön 4 saatlik), Haftalık = 4 saatlik (yön günlük), Aylık = günlük (yön haftalık).
  - Hisse short'ları listeden çıkarılmış (sınamada her yıl zarar).
- Sınama sonuçları (`app_build.py` içindeki TRADE_TEST, 9 Ara 2026):
  - Aylık: +0,22R, %44 kazanan, 4 yılın hepsi artıda → **gerçek bir avantaj var**.
  - Haftalık: +0,08R, 2024 ekside → zayıf.
  - Günlük: **−0,003R** (sıfır) → bu liste şu haliyle kullanıcıya avantaj sağlamıyor.
- Temel skor (`wl_fund.fscore`): son çeyrek gelir büyümesi, son çeyrek faaliyet marjı, FCF, net nakit, sabit F/S ve F/K eşikleri. Sektöre göre değil, ivme yok, hisse seyrelmesi yok, **hiç sınanmamış**.
- Uzun vade listesi (`longterm.py`): 8 Ara'da 25 kişilik sınır tek seferde doldu; sınır dolunca daha iyi aday gelse de yer açılmıyor. Alım kademeleri günlük pivotlardan; **sınanmamış**.
- Bilanço tarihi (`swing_kural.bilanco`): yalnızca kontrol listesinde gösteriliyor; elde tutma süresine denk gelen kurulum listede kalıyor (boşluk riski stopu anlamsız kılar).

### İlk iyileştirme önerileri (onay bekliyor, öncelik sırasıyla)
1. **Bilanço filtresi:** haftalık/aylık kurulumda bilanço elde tutma süresine denk geliyorsa normal listeden çıkar, "Riskli"ye taşı (nedeniyle). Küçük, geri alınabilir.
2. **Günlük listeyi dürüstleştir:** sınama ≈0R. Ya "deneysel" etiketi + yalnız "güçlü" bant, ya da 4 saatlik + günlük yön uyumu şartı. Seçenekler önce sınanır.
3. **Temel skor v2:** sektör içi yüzdelik değerleme (F/S, EV/FAVÖK), büyüme ivmesi (son 2 çeyrek), FCF marjı, hisse seyrelmesi cezası, "Rule of 40". SEC `filed` tarihine göre (ileriye bakmadan) sınanır.
4. **Uzun vade listesi:** (a) dolu listede rotasyon (aday skoru en zayıf üyeden belirgin iyiyse değiştir), (b) A1–A3 kademelerine dokunuştan sonra 3/6/12 ay getiri sınaması, (c) haftalık seviyeler (40 haftalık ort., haftalık destek) ekle.
5. **Haftalık pencere:** piyasa rejimi filtresi (SPY 200 günlük altındayken liste daralt) sınansın.
6. **Kod düzeni:** ABD liste kurma mantığını `app_build.py`'den yeni `engine/abd_liste.py` modülüne taşı; `app_build.py` yalnızca çağırsın. Böylece tasarım kolu ile `app_build.py` çakışması azalır.

## 2026-12-12 · Sınama 1: bilanço filtresi → UYGULANMADI (kanıt yetersiz)
Betik: `engine/sinama_abd/bilanco_sinama.py` (Actions "Sinama ABD"). Aylık pencere app_build filtreleriyle yeniden oynatıldı; 467 hisse, Ara 2022 – Eki 2026, 5.443 işlem.
Bilanço tarihleri: SEC 8-K madde 2.02 dosyalama günleri.
- Yeniden oynatma doğrulaması: ortalama +0,20R (uygulamadaki sınama +0,22R) → betik motoru doğru taklit ediyor.
- Bilanço 30 işlem günü içinde: +0,179R (n=2.627) · bilanço yok: +0,223R (n=2.810). Fark −0,044R, t = −1,35 (anlamlı değil).
- İki dönemde yön aynı (−0,02R / −0,07R) ama yıllara göre karışık (2024 ve 2026'da bilançolu daha iyi).
- Boşluk kaybı (−1,2R'den kötü) çok nadir: %0,3 / %0,1.
- Karar: kurulumların yarısını 0,04R için listeden atmak doğru değil. Mevcut davranış (kontrol listesinde uyarı) kalıyor; motor değişmedi.
- Not: "Tetik bekliyor" + bilanço alt grubu zayıf (+0,11R / +0,29R, n≈220); küçük örnek, ileride tekrar bakılabilir.

## 2026-12-12 · Sınama 2+5: günlük/haftalık pencere → filtre UYGULANDI (app_build.py)
Betik: `engine/sinama_abd/kisa_sinama.py`. 505 hisse, 1 saatlik veri Ara 2024 – Ara 2026 (iki dönem: < / ≥ 1 Tem 2025).
- Yeniden oynatma: günlük −0,017R (n=36.786), haftalık +0,056R (n=28.896) — uygulamadaki sınamaya yakın.
- Her iki dönemde ve her yılda iyileştiren tek seçenek: **'orta' bandı ve 'Tetik bekliyor' tipini çıkarmak**.
  - Haftalık: +0,056R → +0,074R (d1 +0,081, d2 +0,069; 2024/2025/2026 hepsi daha iyi).
  - Günlük: −0,017R → −0,001R (hâlâ başa baş; arayüz zaten "başa baş" uyarısı gösteriyor).
  - Aylık (sınama 1 verisi): 'orta' bant çıkınca +0,20R → +0,24R, dört yılın hepsi daha iyi (2026: +0,12 → +0,20). Aylıkta 'Tetik bekliyor' kötü değil, kalıyor.
- Rejim (5. madde): SPY 200 günlük altındayken kurulumlar daha KÖTÜ değil, daha iyi çıktı (haftalık +0,33R, n=1.842; ama yalnız 2025 Nisan ve 2026 Nisan dipleri). Listeyi daraltan rejim filtresi uygulanmadı.
- Günlük pencerede hiçbir seçenek iki dönemde de artıya geçmedi → günlük liste için "kazanç beklenmez" uyarısı doğru; kaldırılması kullanıcı kararı.
- `app_build.py` değişikliği (yalnız 2 satır, liste filtresi): `b_[1] in ('zayıf','orta')` ve günlük/haftalıkta `Tetik bekliyor` atlanır.
- 13 Ara: "Geçmiş sınamada başarı" kartı (TRADE_TEST['pencere']) yeni filtreli sınamayla güncellendi: günlük −0,002R (n=21.154), haftalık +0,074R (n=16.758), aylık +0,237R (n=2.492, 2023–2026 hepsi artıda).

## 2026-12-13 · Sınama 3: temel skor → v2 UYGULANDI (temel2.py, longterm.py, app_build.py)
Betik: `engine/sinama_abd/temel_sinama.py`. 520 hisse, 2019-06 – 2026-06 ay sonları (37.095 gözlem); SEC kayıtları yalnız o gün dosyalanmışsa kullanıldı.
Ölçü: sonraki 6/12 ay SPY'ye göre fazla getiri; aylık sıra korelasyonu (IC) ve üst %20 farkı; dönemler ≤2022 / ≥2023.
- **Eski fscore işe yaramıyor:** 12 ay IC +0,019 / −0,011; fscore ≥ 60 (uzun vade eşiği) olanlar evrenden kötü (ortalama +6,2% vs +15,8% / +25,0%).
- Tek tek etkenler: iki dönemde de sağlam olan yalnız **değerleme** (düşük EV/Satış, F/S: IC +0,13 / +0,05, t ≥ 2,5). Kârlılık (marjlar) bu dönemde ters çalıştı; büyüme sıralamada karışık ama üst %20 iki dönemde de iyi.
- **v2 = ucuzluk (EV/Satış) + büyüme yüzdeliklerinin ortalaması** ("makul fiyatlı büyüme"): 12 ay IC +0,061 (t 4,9) / +0,076 (t 9,6); beşte birlik dilimler iki dönemde de neredeyse tekdüze artıyor. fs2 ≥ 70 medyanı evrenden +1,4 / +8,1 puan iyi.
- Uyarı: evren bugünün listesi (hayatta kalma yanlılığı). Bu yanlılık pahalı büyümeyi kayırır; ucuzluk etkeni buna rağmen çıktığı için güvenilirliği daha yüksek.
- Uygulama:
  - `engine/temel2.py` (yeni): `hesapla(R)` her hisseye `fs2` (0–100) yazar.
  - `longterm.py`: fs2 varsa ekleme fs2 ≥ 70, çıkarma fs2 < 40, sıralama 0,6·fs2 + 0,4·teknik. fs2 yoksa (BIST yolu, `piyasa2.py`) eski kural aynen çalışır.
  - `app_build.py`: fs2 hesaplanıyor; satır puanında temel bileşen fs2 (yoksa eski fs); `rows` ve uzun vade üyelerine `fs2` alanı eklendi.
  - Eski `fs` alanı ve `wl_fund.fscore` değişmedi (all_stocks, BIST ve arayüz kullanmaya devam ediyor).
- Beklenen etki: ilk çalışmada mevcut uzun vade üyelerinden fs2 < 40 olanlar "temel skor v2 40 altına düştü" gerekçesiyle çıkarılacak, haftalık değerlendirmede yerlerine fs2 ≥ 70 adaylar girecek.

## 2026-12-13 · Sınama 4: uzun vade alım kademeleri + rotasyon
Betik: `engine/sinama_abd/kademe_sinama.py`. 518 hisse, 2019-06 – 2026-06 ay sonları; `wl_analyze.analyze()` her ay sonu o güne kadarki veriyle yeniden çalıştırıldı.
12 ay SPY'ye göre fazla getiri (ortalama / medyan), dönemler ≤2022 / ≥2023:
- Evren: +10,7 / +15,6 (medyan −0,7 / −7,7)
- Eski kural (fs ≥ 60 + kademede + trend): +4,2 / +1,7 → evrenden kötüydü.
- Yeni kural (fs2 ≥ 70 + kademede + trend): +13,5 / +22,9 (medyan +0,7 / −3,7) → eski kurala göre belirgin iyi (fs2 geçişi doğrulandı).
- fs2 ≥ 70 + trend, kademe ŞARTI OLMADAN: +16,7 / +32,6 (medyan +0,4 / −2,2).
- fs2 ≥ 70 + kademe DIŞI + trend: +19,8 / +41,4 (medyan +0,4 / +0,4).
- Kademede olmak tek başına da evrenden kötü (+6,8 vs +13,4). Yorum: alım kademesini beklemek, güçlü hisselerde fırsatı kaçırtıyor (momentum etkisi).
- Çıkış kuralları (stop altı kapanış / en üst hedef, 12 ay): yeni kuralda %58 hedef, %35 stop, %7 süre doldu.
- **Uygulandı:** rotasyon (`longterm.py`): liste doluysa, puanı (0,6·fs2 + 0,4·teknik) en zayıf üyeden ≥ 10 yüksek aday onun yerine geçer, haftada en çok 3. Dayanak: fs2 dilimleri getiriyi tekdüze sıralıyor.
- **Karar bekliyor:** kademe şartını kaldırmak. Ortalamalar iki dönemde de kaldırmayı destekliyor, medyanlar ilk dönemde karışık. Bu, listenin anlamını değiştirdiği için kullanıcıya soruldu. Kademeler (A1–A3) her durumda kademeli alım seviyesi olarak gösterilmeye devam eder.

## 2026-12-13 · Düzeltme: aylık bant ataması
Yeniden oynatma betikleri "geniş stop" etkenini uygulamadan farklı pencereye uyguluyordu (`app_build._beklenti` bu etkeni aylık pencerede uygular). Düzeltilmiş bantlarla:
- 'orta' bandı çıkarmak yine üç pencerede, iki dönemde ve her yılda iyileştiriyor (aylık +0,197 → +0,204R; haftalık +0,055 → +0,074R; günlük −0,019 → −0,002R). Karar değişmedi.
- Aylık kart sayısı düzeltildi: **+0,204R, n=4.869** (önceki +0,237R / 2.492 yanlış bant atamasından geliyordu). Betikler düzeltildi.

## 2026-12-13 · Sınama 7: formasyon.py kırılımları → BAĞLANMADI
Betik: `engine/sinama_abd/formasyon_sinama.py`. 538 hisse, 1.905 kırılım; her 5 günde son 400 mumla `formasyon.bull_patterns()` (ileriye bakmadan).
İşlem kuralı: giriş kırılım kapanışı, stop formasyonun stop'u, H2 formasyon hedefi, 40 gün, takip.py kuralları.
- İkili dip: +0,042R (n=1.063; ≤2024 +0,054, ≥2025 +0,033) · TOBO: −0,008R (n=665) · Çanak: +0,13R (n=55, az) · Fincan-kulp: n=6.
- 20/60 gün fazla getiri rastgele gün temel oranıyla aynı (ikili dip +1,1% / +1,9%; temel +0,9% / +2,4%).
- Filtreler (trend şablonu, kırılım hacmi, zirveye yakınlık, R/Ö ≥ 2) anlamlı fark yaratmadı.
- Karar: aylık pencerenin mevcut kurulumları (+0,20R) çok daha iyi; formasyon kırılımları trade listesine eklenmedi. Formasyonlar grafikte bilgi olarak kalabilir (patterns2/canak, değişmedi).

## 2026-12-13 · 6. madde: liste kuralları `engine/abd_liste.py`'ye taşındı
`app_build.py`'den taşınanlar: `riskp`, `MIN_HEDEF`, `MIN_BETA`, `HIZLI_ATR`, `MIN_ATR`, `BEKLENTI0`, `ETKEN`, `BANT`, `TRADE_TEST`, `MIN_STOP_GUNLUK`, `_beklenti`, `SEKTOR_SINIR`, `_cesitli`; yeni `elendi()` (orta/zayıf bant ve 1s/4s tetik elemesi).
`app_build.py` bunları tek satırla içe aktarıyor; davranış aynı. `_beta` (veriye bağlı) app_build'de kaldı. Bundan sonra ABD liste kuralı değişiklikleri yalnız `abd_liste.py`'de olacak.

## Bekleyen işler
- Kullanıcı "hepsi, sırayla" dedi (2026-12-12). 1–7 tamam. 4'te kademe şartını kaldırma kararı kullanıcıda.
- 6. madde `app_build.py`'ye tek seferlik dokunuş gerektirir: Koordinatör onayı ile yapılacak.

## Diğer kollara notlar
- **Koordinatör:** 13 Ara: liste sabitleri ve filtreleri `engine/abd_liste.py`'ye taşındı (app_build.py'de tek import satırı). Birleştirirken app_build.py'de bu bloğa başka dalda dokunulduysa çakışma çıkabilir. Önceki: `app_build.py`'de 2 satırlık liste filtresi değişti (12 Ara, aşağıdaki sınama 2). ABD trade listelerinin tüm filtreleri `app_build.py` içinde. Bu dosyaya dokunmadan önce buraya yazacağım; 6. maddeyle bu bağımlılığı kaldırmayı öneriyorum.
- **Algoritma:** formasyon.py kırılımları (ikili dip, TOBO) olay çalışmasında temel orandan iyi çıkmadı (sınama 7); büyüme-trend tarafında temel skor v2 (EV/Satış + büyüme) sonuçları `sinama_abd/sonuc_temel.json`'da. Eski not: 2, 3, 4b ve 5. maddeler sınama gerektiriyor. Sınamayı Motor-ABD kendi dalında yapabilir ya da hipotez olarak sana bırakabilir; hangisi olacağını kullanıcı/koordinatör belirlesin. Önerilen ilk hipotez: "Bilanço süresine denk gelen aylık kurulumların ortalama R'si, denk gelmeyenlerden düşük."
- **Tasarım:** `summary.json` satırlarında ve uzun vade üyelerinde yeni `fs2` alanı var (0–100, "makul fiyatlı büyüme"); arayüzde "Temel skor" yerine/yanında gösterilebilir. Eski `fs` sınamada getiriyi sıralamadı.
- **Tasarım (eski not):** Günlük listenin sınama sonucu ≈0R; arayüzde bu listeye "deneysel" etiketi gerekebilir (2. madde onaylanırsa haber vereceğim).
- **BIST/Kripto:** `longterm.py` değişti ama fs2 yoksa eski kural aynen çalışıyor; BIST yolu etkilenmez. `trade_engine.py` ve `swing_kural.py` ortak; bunlarda değişiklik yaparsam burada önceden belirteceğim.

## 2026-12-13 · Hata ve ders
c8fd21a'da `app_build.py` satır 46'ya eklediğim yorum aynı satırdaki `a=...; mt=...` atamalarını yorum içine aldı → 72 sürümünde NameError. Koordinatör main'de düzeltti (2665688); dal main ile birleştirildi. Bundan sonra her motor değişikliğinden önce `pyflakes` ile tanımsız ad kontrolü yapıyorum.

## 2026-12-13 · Fırsat rejiminde short listesi kapatıldı (çelişki düzeltmesi)
Çelişki tarama kolunun bulgusu: swing satırı "Fırsat rejimi … short yok" diyor, short listesinde ise kurulum vardı.
Hisse short'ları zaten listede değil; görünenler makro (SPY, QQQ, GLD, SLV, BTC) short'larıydı. Metindeki kural kullanıcının swing raporundan geliyor, niyet açık.
- `abd_liste.short_acik(REJ)`: rejim 'firsat' ise False. `app_build.py` TR kurulurken short listesi bu durumda boş.
- Getiri etkisi: makro short'ları hiç sınanmadı (hisse short'ları −0,14R); örnek çok az olduğu için ayrı sınama yapılmadı, kural metne uyduruldu.
- **Tasarım'a not:** short listesi boşken arayüz "hisselerde açığa satış kaldırıldı" metnini gösteriyor; fırsat rejiminde "fırsat rejiminde short yok" demesi daha doğru olur (`S.swing.mod==='firsat'`).

## 2026-12-13 · Uzun vade: alım kademesi şartı kaldırıldı (ABD) — kullanıcı onayı
Kullanıcı: "Hangi yöntem bana daha çok para kazandıracaksa onu seçelim" → "Kaldır".
- `longterm.update(..., kademe_sart=True)` parametresi eklendi; varsayılan eski davranış. `app_build.py` ABD için `kademe_sart=False` geçiyor.
- ABD ekleme koşulu: fs2 ≥ 70, fiyat ≥ 0,85 × SMA200, tamamlanmış ayı formasyonu yok, en az bir alım kademesi var. A1–A3 kaydedilip kademeli alım seviyesi olarak gösterilmeye devam eder.
- Dayanak (sınama 4): şartsız +16,7 / +32,6 puan, şartlı +13,5 / +22,9 (12 ay SPY'ye göre ortalama fazla getiri, ≤2022 / ≥2023).
- **BIST/Kripto'ya not:** aynı şartı BIST için kaldıracaksanız `longterm.py`'ye dokunmanıza gerek yok; `piyasa2.py`'deki `longterm.update(...)` çağrısına `kademe_sart=False` eklemeniz yeterli.

## 2026-12-13 · Sınama 4b: ayı rejiminde kademe şartı geri geliyor → UYGULANDI
Betik: `engine/sinama_abd/rejim_kademe_sinama.py` (kademe paneli + SPY 200 günlük durumu; 16 ay SPY 200 altı: 2020 Şub–Nis, 2022, 2023 Eki, 2025 Mar–Nis, 2026 Mar).
12 ay SPY'ye göre fazla getiri (fs2 ≥ 70 + trend):
- SPY 200 altındaki aylarda şartlı daha iyi: ortalama +33,4 vs +25,3 (≤2022 +25,8 vs +20,6; ≥2023 +69,0 vs +51,4), medyan +1,3 vs −3,0, geride kalan %49 vs %54, en kötü %5 −49 vs −53. 2020'de şartsız daha iyiydi (tek istisna).
- Birleşik kural (ayıda şartlı, değilse şartsız): ortalama +25,3 (şartsız +24,7), medyan +0,1 (−0,8); iki dönemde eşit ya da daha iyi, 2022 girişleri +19,6 (şartsız +13,0).
- Uygulama: `app_build.py` → `longterm.update(..., kademe_sart=(REJ['spy200'] is False))`. Kullanıcının "düşüşlerde daha mı çok kaybediyorum" sorusuna yanıt olarak düşüş tarafını iyileştiriyor.
- Uyarı: ayı ayı sayısı az (212 gözlem); kural gece sınamalarıyla izlenmeli.

## 2026-12-13 · Elde tutma süresi tek tanıma indirildi (tutma.py)
Önce: sınama 3/10/40 işlem günü, takip.py 7/30 takvim günü, swing_kural.py 5/10/30. Şimdi hepsi `engine/tutma.py` → TUTMA = günlük 3, haftalık 10, aylık 40 işlem günü (sınamayla aynı).
- `takip.py`: yeni kayıtların bitişi `tutma.bitis()` (hafta sonu atlanır). Eski kayıtlar kendi bitiş tarihleriyle biter. Takip özetine `sure` ve `birim` alanı eklendi.
- `swing_kural.py`: bilanço kontrolü SURE = TUTMA.
- BIST de aynı takip.py ve swing_kural.py'yi kullandığı için BIST takip süreleri de 10/40 işlem günü oldu.
- **Tasarım'a not:** `docs/app.js` takip kutusunda süre hâlâ sabit `haftalik?7:30` (satır ~381 ve ~392). Bunun yerine `S.takip[w].sure` (işlem günü) kullanılmalı; ilerleme için `k.bitis` zaten doğru tarihi veriyor.

## 2026-12-13 · Sınama 8: süre sonunda kârdaki işlem → "stop girişe, bir süre daha" UYGULANDI
Betik: `engine/sinama_abd/uzatma_sinama.py` (kisa_sinama yeniden oynatması, süre 2 katına uzatıldı). İşlem başına R (≤ / ≥ Tem 2025):
- Haftalık: kapat +0,075 · stop girişe + uzat +0,101 (+0,117 / +0,088) · yarısını sat + iz süren +0,083
- Aylık: kapat +0,236 · stop girişe + uzat +0,246 (+0,223 / +0,280) · yarısını sat +0,238
- Günlük: kapat 0,000 · stop girişe + uzat +0,010 · yarısını sat +0,007
- Süre sonu kârda olan işlemler (haftalık %38, aylık %24): uzatınca en kötü %5 yine ≈ 0R (stop girişte). Kazanma oranı düşer (başa baş çıkışlar), ortalama artar.
- Uygulama: `takip.py` → süre sonunda kârdaysa `uzatildi=True`, `bitis2` (bir süre daha), stop = giriş; başa baş çıkışta `basabas=True`. Arşivleme `bitis2`'ye göre. `UZAT` bayrağı ile kapatılabilir.
- `summary.json` → `sure_sonu = {metin, kural}` (portföy kartı bunu gösterir).
- **Tasarım'a not:** takip satırında `k.uzatildi` ise "Süre doldu, kârda: stop girişe çekildi, {k.bitis2}'e kadar izleniyor"; `k.basabas` ise stop çıkışı "girişten (başa baş)" diye yazılmalı.
