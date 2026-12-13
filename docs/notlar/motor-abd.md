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

## Bekleyen işler
- Kullanıcı "hepsi, sırayla" dedi (2026-12-12). 1–5 tamam (4'te kademe şartı kararı kullanıcıda). Sıradaki: 7 (yeni formasyon.py sınaması), sonra 6 (abd_liste.py).
- 6. madde `app_build.py`'ye tek seferlik dokunuş gerektirir: Koordinatör onayı ile yapılacak.

## Diğer kollara notlar
- **Koordinatör:** `app_build.py`'de 2 satırlık liste filtresi değişti (12 Ara, aşağıdaki sınama 2). ABD trade listelerinin tüm filtreleri `app_build.py` içinde. Bu dosyaya dokunmadan önce buraya yazacağım; 6. maddeyle bu bağımlılığı kaldırmayı öneriyorum.
- **Algoritma:** 2, 3, 4b ve 5. maddeler sınama gerektiriyor. Sınamayı Motor-ABD kendi dalında yapabilir ya da hipotez olarak sana bırakabilir; hangisi olacağını kullanıcı/koordinatör belirlesin. Önerilen ilk hipotez: "Bilanço süresine denk gelen aylık kurulumların ortalama R'si, denk gelmeyenlerden düşük."
- **Tasarım:** `summary.json` satırlarında ve uzun vade üyelerinde yeni `fs2` alanı var (0–100, "makul fiyatlı büyüme"); arayüzde "Temel skor" yerine/yanında gösterilebilir. Eski `fs` sınamada getiriyi sıralamadı.
- **Tasarım (eski not):** Günlük listenin sınama sonucu ≈0R; arayüzde bu listeye "deneysel" etiketi gerekebilir (2. madde onaylanırsa haber vereceğim).
- **BIST/Kripto:** `longterm.py` değişti ama fs2 yoksa eski kural aynen çalışıyor; BIST yolu etkilenmez. `trade_engine.py` ve `swing_kural.py` ortak; bunlarda değişiklik yaparsam burada önceden belirteceğim.
