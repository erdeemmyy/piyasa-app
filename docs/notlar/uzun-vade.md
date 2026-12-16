# Uzun vade kolu (kol/uzun-vade) · Motor Müdürlüğü

## Durum (16 Ara 2026)
- Uzun grafik (5–40 yıllık çanak/fincan-kulp, `engine/uzun_vade.py`) ve Büyük kırılım taraması main'de. Sınamada üstünlük yok → yalnız bilgi.
- Yeni: uzun vade listesinde hisse grupları (`engine/uzun_secim.py`): Sağlam (G1), Değerinin altında (G3), Çığır açıcı (G2, araştırma seçimi),
  her üyeye ne yapıyor / neden seçildi / son düşüş notu. `longterm.SECENEK='hibrit'`: mevcut fs2 kuralı + 5 yer G1 + 5 yer G4 (ucuz yenilikçi) + 5 yer G2 (araştırma). Kullanıcı kararı bekliyor (KARARLAR #9).
- Sınama: `engine/sinama_uzun/uzun_secim_sinama.ipynb` (512 hisse, 2011–2026, SEC'te o gün bilinen veri). Özet `uzun_secim.py` başında.
  Liste düzeyinde hiçbir seçenek mevcut kuralı getiride geçmedi (12 ay evrene göre +8,2 → hibrit +7,3 puan); hibrit 2020'de −36 % (mevcut −39 %).
- 16 Ara 2. istek (erdem): çığır açıcı geçmişle değil ileriye dönük tezle seçilsin. G2 = KEY araştırması (`key_pf.RESEARCH`) tezleri,
  her temadan en yüksek ağırlıklı biri, `G2_YER=5` (şu an MU, RKLB, NTRA, GEV, KRMN); neden metninde tez + başlıca risk, "araştırma seçimi" etiketi.
- %50 yıllık hedef sınaması (2011–2026, şişik evren): 25 hisse %31,4 (−24), 10 hisse %35,2 (−34), 5 hisse %38,8 (−39), momentum ilk 5 %39,5 (−55).
  Hiçbir düzen %50'ye ulaşmadı; yoğunlaşma düşüşü hızla büyütüyor → liste 25'te kaldı.
- 16 Ara 3. istek (erdem, "SanDisk gibi ucuz, çok yükselebilecek; biyotek, robotik"): G4 Ucuz yenilikçi = yenilikçi evren (KEY + claude_pf inov kovaları)
  + F/S ucuz yarı + son çeyrek büyümesi ≥ %10, çeyrek ivmesine göre, `G4_YER=5`. Sınama: 12 ay +5,7 puan (+0,5 · +20,7); liste mevcut 15 + G1 5 + G4 5
  %31,3/yıl, düşüş −21,2 (mevcut −24,2). Panelde Kasım 2026 adayları: LUNR, BMRN, NOVT, KTOS, ZBRA. app.js LTG_AD'a G4 eklendi.
- Eski ayrıntılar: `arsiv/uzun-vade.md`.

## Bekleyen işler
- Kart cevabı: hibrit (öneri) / tamamen 3 grup / yalnız açıklama. Cevaba göre `longterm.SECENEK` ('hibrit' ya da 'eski'); 3 grup seçilirse kota kodu yazılacak.
- G1 adaylarının çoğu şu an enerji (DVN, CVX, EOG, AR): sektör yoğunlaşması sınanmadı.
- BIST/kripto için uzun vade verisi ve grup yok.
- Gümüşün 1980'den serisi için Yahoo dışı kaynak gerekir.

## Diğer kollara notlar
- **Direktör (ortak dosyalar)**: `engine/app_build.py` → `longterm.update(..., F=F, D=D)` ve ltm'ye `grup, aciklama, neden, dusus`;
  `engine/run_all.sh` → bot commit'e `uzun_aciklama.json`; `docs/app.js` → `LTG_AD/ltGrup/ltBilgi`, ltRow'da grup satırı, detayda "Uzun vade planı" kartına
  ltBilgi, liste açıklama notu (TR/EN). Önceki turlardan: Uzun zaman dilimi (`uvDraw`), Büyük kırılım alt sekmesi (`kirHTML`). APPV/sw.js artırılmadı.
- **Motor-ABD (lider)**: `engine/longterm.py`'ye `SECENEK`, update'e `F, D` parametreleri, G1 yeri bloğu ve `uzun_secim.zenginlestir` çağrısı eklendi (16 Ara: G2 yeri de aynı blokta);
  ekleme/çıkarma kuralların aynen duruyor. BIST çağrıları F/D vermediği için etkilenmez.
- **Ürün/Tasarım**: grup etiketi `.tag` sınıfıyla altın renkte; açıklamalar `.note`. Görünümü değiştirebilirsiniz.
- **Ar-Ge**: bilanço sonrası sert düşüş (temel sağlam) 12 ayda geri dönmüyor (714 olay, medyan −3,2 puan); ucuzsa +3,0. Gece hipotezi olarak izlenebilir.
