# Portföy aracı kolu (kol/portfoy-araci)

İstek (erdem, 15 Ara 2026): yatırımcıdan para, süre, beklenti, risk ve alan bilgisini alıp portföy kuran, hangi hisseye ne kadar para yatırılacağını söyleyen araç. Ayrı "Araç" sekmesinde duracak (erdem menü kararı A: alt menü Özet · İşlemler · Uzun vade · Portföy · Araç · Daha fazla).
Onay: erdem, 15 Ara 10:44 TR, "Evet, taslaktaki gibi kur". Öneri ve görsel proje dosyalarında: `portfoy-araci/oneri.md`, `taslak.png`.

## Yapılanlar
- `engine/portfoy_araci/sinama.py`: dağılım sınaması, sonucu `sonuc.json`. Kapsam: hisse/tahvil/nakit 1991-2026 + ABD piyasa kuralı v1 (`buyume_trend.sinyaller`), sektör fonlarıyla eşit / oynaklığa ters / momentum karşılaştırması, 2x erime, altın, BIST TL karışımları (2005-2026). Elle çalışır, iş akışında çalışmaz.
- `engine/portfoy_araci/veri.py`: `docs/data/portfoy_araci.json` dosyasını yazar. İçeriği: ABD ve BIST uzun vade listeleri (summary.json'dan; sektör Yahoo'dan alınıp `sektor.json` önbelleğinde tutulur), IEF/SGOV/SPY fiyatları, gram altın TL, ABD piyasa kuralı durumu (`buyume_trend.json`) ve sınama özetleri. Kullanıcının parası bu dosyada yok.
- `docs/portfoy-araci.js`: `window.paHTML()` ve `window.paBind()`, görünüm adı `arac`. 5 soru, dağılım, geçmiş rakamlar, uyarılar ve "ne alacaksın" listesi (adet + tutar) var. Cevaplar ve para yalnız localStorage `pa` anahtarında tutulur.
  - Kural: hisse payı = min(süre, düşüş). Süre <1/1-3/3-5/5-10/10+ yıl → %20/40/60/80/100. Düşüş %10/20/30/40+ → %20/60/80/100.
  - ABD: kalanın %90'ı IEF, %10'u SGOV. Kural "Çık" derse hisse payı IEF'e gider.
  - BIST: herkese %40 hisse / %60 altın (erdem kararı 15 Ara 17:17 TR: 2005-2026'da en çok kazandıran karışım, yıllık %26,4, en büyük düşüş −%28).
  - Hisseler Uzun vade listesi sırasıyla, seçilen alanlarda, eşit tutarda, en çok 10 tane (ABD'de hisse başına en az 500 $, BIST'te 10.000 ₺). Artan para, tutarı en düşük hisseye birer adet eklenerek dağıtılır, kalanı nakde/altına gider.
  - Uyarılar: geçmiş en büyük düşüş kullanıcının sınırını aşıyorsa uyarır, beklenti karşılanmıyorsa uyarır, Ocak'ta dengeleme hatırlatır, kaldıraçlı ETF eklenmez.
  - "Hisseleri Portföyüme ekle": Portföy'e `kind:'uzun'` kaydı yazar (`suggest(t,'uzun')` seviyeleri, yoksa listedeki stop ve kademe). Portföy'de zaten olan hisseyi atlar, sonra `syncPF(true)` çağırır.
- Sınama yerelde yapıldı: test kabuğunda ABD, BIST, Genel ve kripto görünümleri denendi, konsolda hata yok. Gerçek uygulamada (app.js kancasıyla) denenmedi; kanca Tasarım'da.

## Modlar (erdem 15 Ara 18:49 TR onayı: "Evet, 4 modu ekle")
- `engine/portfoy_araci/modlar.py` → `modlar.json`: TL ile, 2005-02 – 2026-12, çıta TL mevduat (1 aya kadar vadeli, TCMB EVDS yıllık ortalaması, ortakalan.io tablosu, brüt) yıllık %19,4.
  Sağlam (mevduat 40 / altın 30 / ABD 15 / BIST 15) %26,4 / −%21 · Dengeli (20/30/25/25) %28,3 / −%24 · Agresif (altın 30 / ABD 50 / BIST 20) %31,5 / −%30 · Dolar + Altın (ABD 50 / altın 50) %32,4 / −%33. Dördü de her 5 yıllık dönemde mevduatı geçti.
- Araçta: Genel ve ABD görünümünde sayfa "Mod seç" kartlarıyla açılır. "Kendim seçeyim" bugünkü 5 soruyu açar ("‹ Modlar" ile geri döner). BIST görünümünde modlar gösterilmez (BIST görünümünde ABD içeriği olmaz kuralı), orada 5 soru akışı kalır.
- Mod hesabı TL: mevduat, altın (gram), ABD hisse (USD/TRY ile $'a çevrilir; ABD uzun vade listesi; kural "Çık" ise IEF), BIST hisse (BIST uzun vade listesi). Adetten artan mevduata gider. Hisse fiyatı payından büyükse o hisse atlanır.
- `veri.py`: `fon.usdtry` ve `modlar` (ağırlık + sınama özetleri + `FAIZ_BUGUN`) eklendi. **FAIZ_BUGUN elle güncellenir** (politika faizi, 1 ay mevduat, ay). Faiz değişince güncelleyin.

## 18 Ara: tutar TL ya da $, getiriler dolar cinsinden (erdem 13:16 TR)
- Tutar kutusu artık mod seçiminin üstünde. ₺ / $ seçilebiliyor; para birimi değişince tutar o günkü kurla çevriliyor. İçeride TL'ye çevrilip kuruşa yuvarlanıyor (`tutarTL`). Kur `fon.usdtry`'den (veri.py, Yahoo TRY=X) geliyor.
- Mod kartlarında tutar girilince her payın parası seçili birimde yazıyor ("Altın 3.000 $").
- Getiriler önce $, sonra ₺. `modlar.py` her mod için `usd` (portföyün günlük TL değeri o günün kuruyla $'a çevrildi) ve `mevduat_usd` yazıyor. 2005–2026 dolar cinsinden: TL mevduat %1,0/yıl (−%77), Sağlam %6,9 (−%35), Dengeli %8,5 (−%26), Agresif %11,3 (−%25), Dolar+Altın %12,0 (−%20). `izgara.json` da dolar sütunlarını içeriyor.
- ABD hisse seçimi: payından pahalı hisseler kesirli, diğerleri tam adet.

## Bekleyen
- Tasarım: sekme ve kanca (aşağıda).
- Koordinatör: run_all.sh satırı, bot commit listesi, sw.js SHELL listesi (aşağıda).
- Mevduat çıtasının yıllık serisi `modlar.py` içinde elle yazılı (MEVDUAT sözlüğü); her yıl başında bir önceki yılın ortalaması eklenmeli. Ortamda ortakalan.io ve finansmetre.com erişimi açık.
- Bildirim: kural "Çık" olduğunda ve Ocak dengelemesinde bildirim gönderilmiyor; şimdilik yalnız sayfada gösteriliyor. İstenirse Portföy kolu yapar (aşağıdaki not).
- Hisse sepetinin (uzun vade listesi, eşit ağırlık) kendi geçmiş getirisi ölçülmedi; ekranda gösterilen rakamlar S&P fonu + tahvil karışımına ait ve ekranda böyle yazıyor.

## Diğer kollara notlar
- **Tasarım** (app.js ve index.html sizin; ben dokunmadım):
  - index.html'de analist.js satırının altına `portfoy-araci.js` script etiketi (defer) eklenecek.
  - render'a `view==='arac'&&window.paHTML?window.paHTML():''` eklenecek.
  - bind'e `if(view==='arac'&&window.paBind)window.paBind();` eklenecek.
  - Alt menüde `data-v="arac"` düğmesi.
  - Sayfanın geri düğmesi yok. Satırlardaki `data-t`'yi uygulamanın kendi bind'i openStock'a bağlıyor. Satır içi script ve yeni dış adres yok, CSP değişmez.
- **Koordinatör**:
  - `engine/run_all.sh`'de analist.py yaz satırından sonra `python portfoy_araci/veri.py ../docs/data || echo "portföy aracı verisi yazılamadı"` satırı eklenecek. Bu satır ABD ve BIST summary.json yazıldıktan sonra gelmeli.
  - Bot commit listesine `portfoy_araci/sektor.json` eklenecek (sektör önbelleği; yoksa her çalışmada ~40 Yahoo çağrısı yapılır).
  - `docs/sw.js` SHELL listesine `portfoy-araci.js` eklenecek.
  - APPV ve sw.js sürümüne dokunmadım.
- **Portföy**: Araç, Portföy'e `{t, side:'LONG', kind:'uzun', entry, qty, date, stop, t1, t2, zones, src:'Portföy aracı', note, hit:{}, srcStop, stop0, id}` kaydı ekliyor (pfsave ile aynı alanlar). Biçim değişirse haber verin. Kural "Çık" ve Ocak dengelemesi için bildirim isterseniz veri `data/portfoy_araci.json` → `kural.cik`'te.
- **Motor ABD / Motor BIST / Uzun vade**: Araç `summary.json` → `longterm.members` (t, close, zones, stop) okuyor. Alan adları değişirse `engine/portfoy_araci/veri.py`'yi güncelleyin ya da bana yazın.
- **Algoritma**: Piyasa kuralı v2'ye geçilirse araç bunu `buyume_trend.json` → `durum` üzerinden kendiliğinden alır. Sınamadaki geçmiş rakamlar v1 ile hesaplandı; v2'ye geçilirse `sinama.py` yeniden çalıştırılmalı.

## 18 Ara · para kuralı (Decimal / tamsayı kuruş)
- docs/portfoy-araci.js: tüm tutarlar tamsayı alt birimde (kuruş, cent); çarpma/bölme BigInt. Kayan nokta yalnız ekranda gösterirken (nf).
- Yuvarlama: oranla bölüştürme ROUND_HALF_EVEN (banker's rounding), artan kuruş en büyük paya → paylar toplamı girilen tutara tam eşit. Kur çevirisi ve adet hesabı aşağı yuvarlanır, artan kuruş mevduat/nakit kalemine. Fiyat 2 hane, kur 4 hane.
- Sınırlar: boş/negatif/geçersiz giriş = 0 ("Önce tutarı gir"); 1 trilyondan büyük reddedilir; kur yok/0/NaN → ABD payı mevduatta + not, $ giriş kabul edilmez; fiyat yok → o kalem alınmaz; veri dosyası gelmezse "bir sonraki analizde".
- Kayıt: localStorage 'pa' artık paraA{pz} ve tutarA (alt birim). Eski para{pz}/tutar bir kez çevrilir.
- engine/portfoy_araci/veri.py: fon fiyatı, gram altın, usdtry Decimal + ROUND_HALF_EVEN; geçersiz değer None. modlar.py/izgara.py/sinama.py para değil getiri istatistiği (oran) hesaplar, float kalır.
- Denetim: /tmp betiği 5000 rastgele bölüştürme + 4 mod × ₺/$ × 8 tutar + kendim akışı: kalemler toplamı = girilen tutar (kuruş), hepsi tamsayı.

## 18 Ara akşam · süre + beklenti (erdem onayı 21:55 TR "Olur yayınla")
- Mod sonucu artık sabit mod oranı değil: süre (5 seçenek) hisse tavanı 20/40/60/80/100; beklenti ($ yıllık %8-12, %15+) tavan içinde getirisi yeten, en büyük düşüşü (dolar ve TL'nin kötüsü) en az karışım (izgara, 286). Ulaşılamazsa açık uyarı + gereken süre. Modlar = varsayılan beklenti (Sağlam 8, Dengeli 9, Agresif 11, Dolar+Altın 12; Dolar+Altın yalnız ABD+altın).
- Kayıp kartı: en kötü dönem, en kötü 1 yıl, süre kadar tutunca en kötü sonuç ve zararla biten dönem oranı ($, tutar olarak; kur yoksa TL).
- Hisse: süre <3 yıl ya da ABD payı <900 $ → SPY (kesirli); BIST <3 yıl ya da <15.000 ₺ → BIST 100 fonu. Tutar oranı değiştirmez.
- izgara.py: 1/3/5/10 yıllık tutma alanları (aylık, dolar). veri.py izgara'yı portfoy_araci.json'a yazar (~25 KB). izgara.py veri değişince elle çalıştırılır (run_all.sh'de yok).

## 18 Ara gece · kendi yazdığı beklenti + gerçekleşme ihtimali (erdem 23:53 TR)
- Beklenti artık serbest yüzde (x.bekP, yüzdenin yüzde biri, 0 < ≤ %100; boş/negatif/çok büyük uyarı).
- İhtimal = 2005–2026'da seçilen süre (1/3/5/10 yıl) kadar tutulan, her ay başında başlayan dönemlerin yüzde kaçında karışımın yıllık getirisi ($) ≥ beklenti. izgara.json 'olas' (0..%40, tam yüzde; ara değer doğrusal).
- "Çok riskli": ihtimal < %50 ya da en kötü dönem ($) ≤ −%30.
- Seçim kuralı SECKURAL='B' (ihtimali en yükseğe 5 puan yakın olanlardan düşüşü en az). 'A' = 18 Ara onaylı eski kural. B/A seçimi erdem'e soruldu; cevap A ise tek satır.

## 19 Ara gece · hedefe ulaştıran karışım (erdem 23:57–23:59 TR)
- Hisse tavanı kalktı ("elinden geleni yap, sonra riskli de"); KURAL B: en yüksek kazanma ihtimaline 5 puan yakın olanlardan düşüşü en az. BIST'e öncelik yok, tek varlık seçilebilir.
- Gümüş eklendi (SI=F × USD/TRY): ızgara 5 varlık, 1001 karışım; dosyaya yalnız seçilebilen 105 karışım yazılır (izgara.py secilenler, JS secK ile aynı kural; JS kuralı değişirse izgara.py da değişmeli). veri.py gram_gumus_tl.
- Para birimi: tutar $ → hedef/ihtimal/kayıp $; ₺ → ₺ (olas_tl, tl_* alanları). Kur yoksa ₺.
- Bugünkü faiz: ₺ hedef, süre < 3 yıl ve hedef ≤ FAIZ_BUGUN.mevduat_1ay → TL mevduat %100, riskli karışım önerilmez; dolar geçmişi yazılır.
- Kaybetme ihtimali = süre sonunda başlangıçtan az biten dönem oranı. "Riskli" = kazanma < %50 ya da en kötü dönem ≤ −%30 (hedef biriminde).

## 19 Ara 00:18 TR · tek sayfa, karışık piyasa
- Para planı modları her piyasa görünümünde (Genel, ABD, BIST, kripto) aynı sayfa; ABD + BIST karışık önerebilir (erdem istisnası). Sayfa içi seçenek "Hangi borsadan hisse?": Karışık (veri seçer, varsayılan) · Yalnız ABD · Yalnız BIST (x.pzf). Dolar + Altın modunda uygulanmaz.
- izgara.py secilenler bu filtreleri de kapsar (196 seçilebilir karışım, ~300 KB). Seçim kuralı değişince: python portfoy_araci/izgara.py --secim (ham sonuç /tmp'de varsa) ya da tam koşu.
- Açık BIST modları kartı (…1eFNR9ByYBVZG9GV5GCk7K) bununla gereksiz: Yalnız BIST seçeneği aynı işi görür.

## 20 Ara: denetim #8 (ChatGPT issue #8) düzeltmesi — yayın erdem onayını bekliyor, Koordinatör'e VERİLMEDİ
- veri.py liste artık uzun vade üyelerinin hedefini taşıyor: `hedef` = summary longterm members `targets` ilk 2.
- hisseSec: canlı fiyatı (fy) stop'un altına inmiş liste hissesi seçilmez, sonuçta "Stop seviyesinin altına inen X seçilmedi." notu çıkar (longterm.py bu hisseyi ancak bir sonraki analizde listeden atıyordu).
- "Hisseleri Portföyüme ekle": ekleme anında stop altındaki hisse için LONG kaydı açılmaz, toast'ta "stop altında, eklenmedi: X". suggest() t1/t2 vermezse t1/t2 uzun vade hedefinden dolar (eskiden null).
- Portföy kolu notu: kayıt biçimi aynı (t, side, kind, entry, qty, stop, t1, t2, zones, src, note, hit, srcStop, stop0, id); tek fark araçtan gelen uzun kayıtlarda t1/t2 artık boş değil → pfGuide H1/hedef satırları bu kayıtlarda da çalışır.
- Sınama: unit.js, giris.js, t2, yeni stop.js (birim) ve t10.js (tarayıcı: stop üstü hisse seçilmedi, hesap sonrası fiyatı düşen hisse eklenmedi, t1/t2 dolu) geçti.
- Düzeltme 2 (20 Ara, denetim): stopAlti artık `px <= stop` (ltStatus ile aynı; fiyat stopa eşitse STOP). Ekle düğmesinde suggest() farklı stop verirse o son stop da denetlenir. Sınır testi 69,99/70,00/70,01 (stop 70) → atla/atla/al. Ayrıca filter(stopAlti) dizin argümanını stop sanıyordu, s=>stopAlti(s) yapıldı.

## 21 Ara: Uzun vade portföyünü kur hesaplayıcısı (erdem: "min para miktarı ve elimizdeki para ile ne kadar ne almamız gerekiyor")
- docs/portfoy-araci.js: window.uvKurHTML(members, pz) → `<div id="uvk">…</div>`; olaylar belge düzeyinde (app.js render'ına bağlı değil). Durum localStorage 'pa': uvA{abdUSD,abdTL,bistTL} (alt birim), uvPb, uvKes.
- Hedef eşit tutar. En az para: (1) her hisseden 1 adet = fiyatlar toplamı, (2) eşit paya yakın tam adet = her hissenin tutarı eşit payın ±%20'si içinde kalan en küçük tutar (%1 adımlarla taranır, 10'a yukarı yuvarlanır). Kesirli (yalnız ABD) binde bir adet, aşağı. Tam adette artan para en düşük tutarlı ve fiyatı sığan hisseye birer adet eklenerek harcanır. Stop'ta/altında ya da fiyatsız hisse alınmaz. ABD'de ₺ girişi kurla aşağı çevrilir.
- TASARIM'A KANCA (app.js ltHTML, Portföy listesinin hemen altı): `${typeof uvKurHTML==='function'&&(L.members||[]).length?katla('uvkur',LN('Bu portföyü kur: ne kadar, ne alınır','Build this portfolio: how much, what to buy'),'',uvKurHTML(L.members,MK==='bist'?'bist':'abd')):''}`
- Testler: /tmp/pa/uvk.js (3000 rastgele tutar: toplam = girilen, artan bir adete yetmez, tamsayı), t11.js (iPhone boyu TR/EN, ABD/BIST, kesirli, ₺).
