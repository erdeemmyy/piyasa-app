# Uzun vade kolu (kol/uzun-vade) · Motor Müdürlüğü

## Durum (16 Ara 2026)
- Uzun grafik (5–40 yıllık çanak/fincan-kulp, `engine/uzun_vade.py`) ve Büyük kırılım taraması main'de. Sınamada üstünlük yok → yalnız bilgi.
- Yeni: uzun vade listesinde hisse grupları (`engine/uzun_secim.py`): Sağlam (G1), Değerinin altında (G3), Çığır açıcı (G2, araştırma seçimi),
  her üyeye ne yapıyor / neden seçildi / son düşüş notu. `longterm.SECENEK='hibrit'`: mevcut fs2 kuralı + G1/G4/G2 4'er yer, toplam 20. Kullanıcı kararı bekliyor (KARARLAR #9).
- Sınama: `engine/sinama_uzun/uzun_secim_sinama.ipynb` (512 hisse, 2011–2026, SEC'te o gün bilinen veri). Özet `uzun_secim.py` başında.
  Liste düzeyinde hiçbir seçenek mevcut kuralı getiride geçmedi (12 ay evrene göre +8,2 → hibrit +7,3 puan); hibrit 2020'de −36 % (mevcut −39 %).
- 16 Ara 2. istek (erdem): çığır açıcı geçmişle değil ileriye dönük tezle seçilsin. G2 = KEY araştırması (`key_pf.RESEARCH`) tezleri,
  her temadan en yüksek ağırlıklı biri, `G2_YER=5` (şu an MU, RKLB, NTRA, GEV, KRMN); neden metninde tez + başlıca risk, "araştırma seçimi" etiketi.
- %50 yıllık hedef sınaması (2011–2026, şişik evren): 25 hisse %31,4 (−24), 10 hisse %35,2 (−34), 5 hisse %38,8 (−39), momentum ilk 5 %39,5 (−55).
  Hiçbir düzen %50'ye ulaşmadı; yoğunlaşma düşüşü hızla büyütüyor → liste 25'te kaldı.
- 16 Ara 3. istek (erdem, "SanDisk gibi ucuz, çok yükselebilecek; biyotek, robotik"): G4 Ucuz yenilikçi = yenilikçi evren (KEY + claude_pf inov kovaları)
  + F/S ucuz yarı + son çeyrek büyümesi ≥ %10, çeyrek ivmesine göre, `G4_YER=5`. Sınama: 12 ay +5,7 puan (+0,5 · +20,7); liste mevcut 15 + G1 5 + G4 5
  %31,3/yıl, düşüş −21,2 (mevcut −24,2). Panelde Kasım 2026 adayları: LUNR, BMRN, NOVT, KTOS, ZBRA. app.js LTG_AD'a G4 eklendi.
- 16 Ara 4. istek ("sayıyı biraz azalt, iyiler ve sektörler kalsın, tipleri ekle"): hibritte liste 20 (`longterm.LISTE_N`), G1/G4/G2 4'er yer,
  ana kural bir sektörden en çok 3 ekler; fazlalık gruplarda olmayan en zayıftan (kalabalık sektör önce) çıkar. Sınama: 20 (12+4+4) %33,5/−23,7,
  25 ana %31,4/−24,2; 12'ye inince en kötü yıl −17. Kart (KARARLAR #9) bu mesajla cevaplandı sayıldı: hibrit.
- 16 Ara 5. istek ("izlemene gerek yok, başarılarını ve getirilerini tahmin edip seç"): G2 = `uzun_secim.TAHMIN` (her araştırma hissesi için kritik iş,
  başarı olasılığı, başarıda/başarısızlıkta 3-5 yıllık kat) → beklenen kata göre ilk 4, temadan en çok 2: RKLB 2,25 · ASTS 2,1 · RVMD 2,1 · OUST 2,0
  (sonra LEU 1,9, MDGL 1,9). Tahmindir, sınanmadı; araştırma tezi güncellenince TAHMIN de güncellenmeli.
- 16 Ara 6. istek ("başka hisseler bul, sektörel ayır, agresif, değerlemesi düşük çığır açıcı"): `uzun_secim.AGRESIF` 15 hisse, 5 sektör
  (biyotek IONS HALO BMRN · robotik MBLY PRCT NOVT · uzay LUNR BKSY RDW · yapay zekâ APLD SMCI SITM · enerji/savunma ONDS RCAT TLN), her birine
  tahmin; Uzun vade sekmesinde ayrı "Agresif" alt sekmesi (listeye girmez). Tahmindir, sınanmadı.
  Aynı gün 25'e çıktı (+AXSM SRPT AUR GXO PL VSAT CLS FN VST ATRO). Tüm tez/açıklama metinleri TR/EN (AGRESIF_EN, TAHMIN_EN, neden_en,
  aciklama_en, dusus_en; KEY tez/risk gtx ile TR→EN önbellekli); app.js ltBilgi/agHTML/LTG_AD dil seçimine göre.
- 16 Ara 7. istek: sektöre basınca o bölüme git: Uzun vade listesi sektöre göre gruplu (ltSektor, ltm'ye sector), Agresif ve KEY portföyünde
  sektör/tema çipleri; `data-jump` → scrollIntoView.
- Canlı düzeltme (156/157 sonrası): Agresif 21/25 → likidite filtresi (run_an: 20M$/gün) 4 hisseyi eliyordu; `wl_list.KEYPF`'e AGRESIF eklendi (muaf).
  ACAD'ın Yahoo profili boş → `uzun_secim.ELLE` + ad fallback. Alt sekme adları EN (ltsub).
- Eski ayrıntılar: `arsiv/uzun-vade.md`.

- 16 Ara 19:00 (erdem, Anthropic–Arm robot filosu haberi; haber X gönderisi, doğrulanmadı): "çığır açıcı" kelimesi kalktı → G2 "Araştırma seçimi"/
  "Research pick", Agresif başlığı "Agresif hisseler". Uzun vade listesine G5 Robotik 2 yer (`ROBOT_EVREN` ARM TER ISRG SYM OUST, TAHMIN'e ARM eklendi;
  şu an ARM, ISRG). Agresif robotik 8 hisse (+CGNX SERV HSAI). Tahmindir, sınanmadı.
- Haber doğrulandı (anthropic.com/news/model-hardware-standard-arm, 16 Ara 2026; ortaklar Arm, Universal Robots=TER, Infineon, NXP, AWS, Oracle;
  araştırma önizlemesi). TER tahmini yükseldi (2,2 kat) → robotik yeri TER + ARM. Agresif'e AGLT (Agility, insansı robot, Nasdaq Kasım 2026) eklendi.
- Agresif'e 6. sektör "Sıradaki dalga (öngörü)": AMKR ONTO FORM POET GLW HUBS (paketleme, test, optik, cam alt taban, yazılım). Günlük öngörü taraması
  (zamanlanmış görev trig_016PRwjotwjG7npPcw3ky94z, hafta içi) AGRESIF/TAHMIN'e ekleme yapar.

## Bekleyen işler
- Sektör sınırı (3) sınanmadı (panelde sektör yok).
- KEY araştırması (key_pf.RESEARCH) değişince `TAHMIN` tablosu güncellenmeli (yeni hisse tahminsiz seçilmez).
- G1 adaylarının çoğu şu an enerji (DVN, CVX, EOG, AR): sektör yoğunlaşması sınanmadı.
- BIST/kripto için uzun vade verisi ve grup yok.
- Gümüşün 1980'den serisi için Yahoo dışı kaynak gerekir.

## Diğer kollara notlar
- **Direktör (ortak dosyalar)**: 16 Ara `engine/wl_list.py` KEYPF'e uzun_secim.AGRESIF (likidite muafiyeti). `engine/app_build.py` → `longterm.update(..., F=F, D=D)` ve ltm'ye `grup, aciklama, neden, dusus`;
  `engine/run_all.sh` → bot commit'e `uzun_aciklama.json`; `docs/app.js` → `LTG_AD/ltGrup/ltBilgi`, ltRow'da grup satırı, detayda "Uzun vade planı" kartına
  ltBilgi, liste açıklama notu (TR/EN); 16 Ara: app_build summary.longterm.agresif, app.js agHTML + LTG 'agresif' alt sekmesi. Önceki turlardan: Uzun zaman dilimi (`uvDraw`), Büyük kırılım alt sekmesi (`kirHTML`). APPV/sw.js artırılmadı.
- **Motor-ABD (lider)**: `engine/longterm.py`'ye `SECENEK`, update'e `F, D` parametreleri, G1 yeri bloğu ve `uzun_secim.zenginlestir` çağrısı eklendi (16 Ara: G2 yeri de aynı blokta);
  ekleme/çıkarma kuralların aynen duruyor. BIST çağrıları F/D vermediği için etkilenmez.
- **Ürün/Tasarım**: grup etiketi `.tag` sınıfıyla altın renkte; açıklamalar `.note`. Görünümü değiştirebilirsiniz.
- **Ar-Ge**: bilanço sonrası sert düşüş (temel sağlam) 12 ayda geri dönmüyor (714 olay, medyan −3,2 puan); ucuzsa +3,0. Gece hipotezi olarak izlenebilir.
- 16 Ara 19:30 UTC (erdem: "hikâyesi güzel olsun, para akmaya başlamış mı, fonlar/şirket sahipleri almış mı bak; tek alana yönelme, fon yöneticisi gibi küçük şirketlere de"): engine/uzun_akis.py (YENİ: Yahoo insiderTransactions/institutionOwnership/fundOwnership + hacim akışı + funds.json; üç işaret akış/fon/içeriden; bilgi, sınanmadı). uzun_secim.agresif() her hisseye akis, akis_tr, akis_en ekler; app.js agHTML ✓ işaretleri + tek satır. Agresif 7. bölüm "Küçük şirketler (para girişi)": TTMI FPS SEI VIA SENS LEGN UUUU INOD KGS HHH (575 adaylık ekran: 0,3-8 milyar $, çeyrek büyüme >%20, gelir >50 M$; ≥2 işaretli 131'den, alan başı ≤2). Agresif 45 hisse. Günlük tarama trig_01AZoFSGkhAJXQtXFxDHXH94 (eski trig_01C1… kapalı).
- Direktör'e not: uzun_akis çalışma başına ~45 Yahoo quoteSummary + 1 toplu indirme yapar (agresif() içinde, longterm.update sırasında); hata olursa satır gizlenir.
- 16 Ara 19:45 UTC: KARARLAR #13 yazılım yasağı (siber hariç): uzun_secim.yazilim()/SIBER, ozellik gruplarında, g2/robot adaylarında, agresif()'te; longterm.py hibritte yazılım üye çıkar + aday alınmaz (Motor-ABD dosyası, not). Agresif: HUBS, VIA çıktı; S (dalga), ATEN (kucuk) girdi. Günlük tarama trig_01… yeniden (aşağıda).
- 16 Ara 19:55 UTC (erdem: "sektörleri tara, 30 hisse seç, para akımı + hikâye puanla, ayrı sekme, sektörleri yaz, haftalık sunum"; "biyoteknolojide yapay zekâ kullananlar"): engine/uzun_otuz.py (HIKAYE 41 hisse/10 sektör, puan = hikâye×5 + uzun_akis.puan; OTUZ_N=30), agresif() → summary.longterm.agresif.otuz; app.js otHTML + LTG 'otuz' alt sekmesi "Seçilmiş"/"Top picks". Tarama 713 hisse. wl_list KEYPF'e HIKAYE eklendi (Direktör dosyası). Haftalık sunum + tarama görevi.
- 16 Ara 20:00 UTC (erdem: "başka parametreleri de kat, 60 hisse olsun"): c2098ad uzun_akis._temel/temel_puan (büyüme 8, ileri F/K ya da F/S 8, analist hedefi 7, 200g trend 6, net nakit 6, açığa satış >%20 −2; eşikler benim seçimim, sınanmadı); puan = hikâye×3,5 + akış×0,6 + temel (100). OTUZ_N=60, HIKAYE 67 (+26). app.js otHTML temel satırı. Haftalık görev trig_01RRBxdzgNyXSyRJHNkh1NVE (eski trig_01MwYf… kapalı). Quote modülleri arttı, istek sayısı aynı (~110 quoteSummary).
- 16 Ara 20:50 UTC (erdem: "bunları yatırım tavsiyesi olarak ver, haftada bir güncelle, yanlarına teknik ve açıklama yaz, uzun vadede uygun isimle göster"): alt sekme "Haftalık öneriler"/"Weekly picks"; uzun_otuz.SECIM (haftanın 60'ı, sıra sabit; haftalık görev yeniler), uzun_akis._teknik/oneri/teknik_metin (50/200g, 52h zirve, RSI14, 1a/12a; AL/KADEMELİ AL/İZLE, sınanmadı). İlk hafta: 20 AL, 9 KADEMELİ AL, 31 İZLE. KARARLAR #14.
- 16 Ara 21:15 UTC (erdem: "fiyatı yükselmemiş biyoteknoloji ve yapay zekâ/robotik/sensörde bir sonraki aşama hisselerini puanlayıp ekle"): 461 hisse yeniden tarandı (biyotek, medikal, çip, donanım, robotik), 178'i yükselmemiş; HIKAYE +21 (PEPG LEGN ALNY IONS KURA RAPP TYRA CELC CAI FRNM CLS GFS RMBS CAMT LPTH IPGP PSQL OUST ONDS UMAC MIR; 88 toplam). uzun_otuz.erken_mi (12a < +%25 ve zirveden ≤ −%25), ERKEN_N 25 → summary...otuz.erken, app.js "Henüz yükselmemişler · bir sonraki aşama" bölümü. Haftalık 60 değişmedi (Cumartesi yenilenir).
- 17 Ara 06:40 UTC (Çelişki 17 Ara bulgusu, Genel Müdür): "Son değişiklikler" gerekçeleri İngilizce modda Türkçe kalıyordu → app.js ltRsn (longterm/KEY gerekçelerinin 58 biçiminin hepsi çevriliyor; Uzun vade + KEY günlüğü). ARM/RVMD ekle-çıkar döngüsü GERÇEK (yalnız kayıt hatası değil): G2/G5 tez yerleri fs2'ye bakmadan ekliyor, longterm.py 1. adım (fs2<40) bir sonraki çalışmada çıkarıyor; yerlerine çıkan DAL OKE KDP boşuna çıktı, liste 18. Kural kararı erdem'de (Genel Müdür'e yazıldı); dokunulmadı.
- 17 Ara günlük tarama: 558 küçük/orta şirket (0,3-8 milyar $, çeyrek büyüme >%20) uzun_akis ile ölçüldü, 3 işaretli yok. Agresif +2 (47): AXTI (dalga, InP alt taban darboğazı; yalnız fon işareti, Çin ihracat izni riski), DCTH (kucuk, karaciğer kemoterapisi; akış+fon). ACCV elendi (Ekim halka arzı: fon/içeriden işaretleri halka arz alımı, Olympus satışı). Tahminler sınanmadı.
- 17 Ara 11:05 UTC (erdem: "uzun vadede sektörlere basınca oraya gitsin, bütün sekmelerde"): Haftalık öneriler'de sektör çipleri ve satırdaki sektör adı o sektörü süzer (store otSek, "Tümü" ile kalkar; henüz yükselmemişler de süzülür). Uzun vade ve Agresif çipleri zaten başlığa kaydırıyordu; data-jump artık satıra tıklamayı tetiklemiyor. KEY portföyü tema çipleri de kaydırıyor; Büyük kırılım ve Büyük yatırımcılar'da sektör yok.
- 17 Ara 11:40 UTC (erdem 4 X ekran görüntüsü + "bunları oku, araştır, 60 hisseye göre seç"): RR ARBE KITT SERV (0,04-0,16 milyar $, zirveden −%83…−%99) ve TSLA (1,4 trilyon $, büyüme ~0) ölçüt dışı. Yapay zekâ ilaç keşfi: BCG 2024 Faz 1 %80-90, Faz 2 ~%40 (10 molekül) doğrulandı → RXRX 7→5, ABCL 7→6 hikâye. Robot kolu/görüş + veri merkezi gücü adayları HIKAYE'ye: HSAI ZBRA CGNX AEIS POWL (puan 42-53, 60'a giremedi; kesim TLN 53). SECIM 17 Ara yenilendi: giren LEGN PEPG ALNY CLS GFS FRNM LPTH IPGP OUST, çıkan TER USAR OKTA ZS BE LUNR NVMI LEU RXRX.
- 17 Ara 11:45 UTC (erdem ad toparlama onayı; Tasarım 1b88060 ekran adları): motor metinleri yeni adlarla: longterm.py G2 gerekçesi/yer kaydı "geleceğe dönük seçim" (Motor-ABD dosyası), uzun_secim GRUP_AD G2 "Geleceğe dönük seçim"/"Forward-looking pick", key_pf.py "Tema portföyü" adı ve kuruluş kaydı (KEY dosyası). Eski günlük kayıtları app.js ltRsn/LT_YENI ile ekranda yeni adla (TR+EN); "Uzun vade planı" kartındaki gerekçe de. Ekrandaki sabit etiketler Tasarım'da.
- 17 Ara 11:50 UTC (Tasarım notu): Tema portföyü tema adları/gerekçeleri İngilizce: key_pf.THEMES_EN → themes[].name_en/why_en; app.js cpfHTML çip, özet satırı, bölüm başlığı ve gerekçe dile göre. Hisse metinleri (ne yapar, tez, katalizör, alıcılar) hâlâ yalnız Türkçe.
- 17 Ara: Tema portföyü hisse kartları İngilizce: engine/key_pf_en.py (RESEARCH_EN 24 hisse: ne yapar/tez/katalizör/risk/alıcı; CALENDAR_EN 17 satır). key_pf.py (KEY dosyası) yalnız içe aktarır ve *_en alanlarını dışa verir; app.js cpfHTML + hisse detayındaki KEY tez kartı EN modda bunları gösterir. Etiketler i18n.js P sözlüğünde zaten vardı. KEY RESEARCH metni değişirse key_pf_en.py de güncellenmeli (eksikse TR gösterilir).
- 18 Ara günlük tarama: 558 küçük/orta şirket (0,3-8 milyar $, çeyrek büyüme >%20) uzun_akis ile ölçüldü: 3 işaretli 3 (VIA yazılım, LBTYK telekom, LTC REIT; hikâye yok). Agresif +3 (50, hepsi kucuk): XENE (epilepsi başvurusu FDA'da, depresyonda 3. faz olumlu 16 Ara; CEO+CFO 1,7 M$ aldı; tek işaret, Eylül psikiyatrik yan etki riski), HAWK (uzaydan radyo sinyali istihbaratı; gelir +%84; fon+içeriden, Mayıs halka arzı), CARL (yapay zekâ ile kişiye özel omurga implantı; gelir +%65; akış+fon, içeriden satış). AEHR (6 ayda 13 içeriden satış) ve UAMY (hacim çöktü, zirveden −%84) elendi. Tahminler sınanmadı.
- 19 Ara haftalık tarama: 10 sektörde 718 hisse bulundu, yazılım elenince 673 ölçüldü (uzun_akis). HIKAYE 98 (+LAES DMRA INOD ALM APLD; OKLO 6→5, 55 içeriden satış). SECIM 19 Ara: giren DMRA LAES INOD ALM RAPP PSQL, çıkan GRAL CRWD BEP ASTS KYMR IONQ. Öneri: 18 AL / 18 KADEMELİ AL / 24 İZLE; henüz yükselmemişler 24 (ilk: ASTS IONQ IONS USAR HSAI). Puan ve öneri kuralı sınanmadı.
- 19 Ara (denetim D04 sonrası, Koordinatör): "fs2<40 → çıkar" kuralı Newey-West ile sınandı: engine/sinama_uzun/fs2_cikis_nw.py (+json). 70'te gir/40'ta çık, 2019-06..2026-06, 164 çıkış: çıkarılanlar kalanlardan KÖTÜ DEĞİL (6a fark +4,9 puan t_nw 0,73; 12a +18,4 t_nw 0,80; dönemler ters işaretli, hiçbiri anlamlı). 30/50 eşikleri de anlamsız. Kurala dokunulmadı; karar erdem'in.
- 19 Ara ayrıntılı sınama (erdem "uzun vade çok önemli, detaylı çalışma, daha fazla getiri"; Koordinatör): engine/sinama_uzun/derin/ (RAPOR.md, uzfeat.py, uzanaliz.py, defter, csv). 522 hisse, 2010-12..2026-11, SEC o gün bilinen + Yahoo. Evren eşit ağırlık %21,6 vs SPY %13,6 (≈8 puan hayatta kalma yanlılığı). Mevcut Ana liste kuralı evrene göre +1,1 (t 0,51). Adaylar: S1 en yüksek fs2'li 20 sıradan düşünce değiş (+11,5, t 2,47, 2015-18 −6) ve fs2/fs + momentum (+6/+9, t 2,0-2,2). Haftalık öneri AL etiketi 12 ayda evrenin −2,2 gerisinde (t −2,07). Para akışı kanıtsız; yazılım hariç geçmişte getiriyi düşürdü; küçük şirket güçlü ama büyük olasılıkla yanlılık. Kural değişmedi.
