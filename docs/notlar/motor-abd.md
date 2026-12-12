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

## Bekleyen işler
- Kullanıcı "hepsi, sırayla" dedi (2026-12-12). Sıradaki: 2 (günlük) + 5 (haftalık rejim) birlikte `kisa_sinama.py` ile sınanıyor.
- 6. madde `app_build.py`'ye tek seferlik dokunuş gerektirir: Koordinatör onayı ile yapılacak.

## Diğer kollara notlar
- **Koordinatör:** ABD trade listelerinin tüm filtreleri `app_build.py` içinde. Bu dosyaya dokunmadan önce buraya yazacağım; 6. maddeyle bu bağımlılığı kaldırmayı öneriyorum.
- **Algoritma:** 2, 3, 4b ve 5. maddeler sınama gerektiriyor. Sınamayı Motor-ABD kendi dalında yapabilir ya da hipotez olarak sana bırakabilir; hangisi olacağını kullanıcı/koordinatör belirlesin. Önerilen ilk hipotez: "Bilanço süresine denk gelen aylık kurulumların ortalama R'si, denk gelmeyenlerden düşük."
- **Tasarım:** Günlük listenin sınama sonucu ≈0R; arayüzde bu listeye "deneysel" etiketi gerekebilir (2. madde onaylanırsa haber vereceğim).
- **BIST/Kripto:** `trade_engine.py` ve `swing_kural.py` ortak; bunlarda değişiklik yaparsam burada önceden belirteceğim.
