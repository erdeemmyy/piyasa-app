# Analist ve fon favorileri (dal: kol/analist)

İstek (erdem, 15 Ara): ABD ve BIST için fonların ve analistlerin en çok "al" dediği hisseler bir sayfada; her birinin üstünde teknik durumu yazsın. Bildirimlerin ikinci bölümünde güncellenen analist hedefleri olsun. Kullanıcı dostu kalsın.

## Durum (15 Ara)
- `engine/analist.py`: `cek` Yahoo'dan analist verisini çeker (önbellek `engine/analist_cache.json`, satır başına bir hisse), `yaz` teknik durum + 13F + takip ile birleştirip yazar:
  ABD `docs/data/analist.json`, BIST `docs/data/bist/analist.json`. Önbellek bulut oturumunda dolduruldu (ABD 1105 aday + BIST 583 hisse, 75 sn; Yahoo kısıtlamadı).
- Sayfa: `docs/analist.js` (Daha fazla → "★ Analist ve fon favorileri"; kriptoda yok). ABD'de Analistler / Fonlar (13F) sekmesi, "Yalnız teknik olumlu" süzgeci; Genel'de ABD/BIST seçimi. Satıra dokununca hisse analizi açılır.
- Sıralama: "al" diyen analist oranı (güçlü al + al) / toplam, eşitlikte analist sayısı. En az 10 (ABD) / 5 (BIST) analist. ABD aday evreni: piyasa değeri ≥ 5 milyar $ + analiz listesi.
- Teknik satır motorun kendi analizinden: sınıf (cls), 50/200 günlük ortalama konumu, haftalık trend, RSI, açık takip kaydı, risk etiketi → Teknik olumlu / kararsız / zayıf. Bilgi; al sinyali değil.
- Fonlar (yalnız ABD): mevcut `funds.json` (10 büyük fonun 13F'i, çeyreklik, ~45 gün gecikmeli). ≥2 fonun aldığı ya da ≥3 fonun en büyük 15 pozisyonunda olan hisseler.
- Hedef değişiklikleri (bildirimlerin 2. bölümü, Portföy kolu gösterir): `analist.json` → `hedef = {tarih, gun:14, liste:[{t, kurum, eski, yeni, tav, tarih, eski_tav, hareket}]}`.
  ABD: Yahoo kurum bazlı (Morgan Stanley 210→240 gibi). BIST: Yahoo kurum vermiyor → `kurum:'Analist ortalaması'`, ortalama hedefin günden güne %1–35 değişimi (ilk olaylar ikinci günlük çalışmadan sonra).

## Kaynak doğrulaması
- ABD: Yahoo quoteSummary (financialData, recommendationTrend, upgradeDowngradeHistory) ücretsiz, bulutta ve Actions'ta çalışıyor. 13F: SEC (funds.py, Motor kolu).
- BIST: Yahoo yalnız dağılım + ortalama/yüksek/düşük hedef. Kurum adı yok. BIST fon (TEFAS/KAP) pozisyonları için ücretsiz güvenilir kaynak bu ortamda yok; uydurulmadı, sayfada açıkça yazıyor.
- Dikkat: bazı hisselerde ortalama hedef fiyatın çok üstünde (ör. CLS, TURSG). Kontrol edildi: bölünme/bedelsiz değil, fiyat hızlı düştü ve analistler hedef düşürmedi. Sayfada "hedef geride kalabilir" notu var.

## Bekleyen işler
- İlk canlı çalışmadan sonra kontrol: `analist abd: favori 30, fon N, hedef değişikliği N` satırı Actions günlüğünde; teknik satır çoğu hissede dolu mu.
- İstenirse: favori listesinin ana sayfada kısa özeti (Tasarım'a önerilmeli).

## Diğer kollara notlar
- Koordinatör (ortak dosyalar, dokundum, 3 küçük değişiklik):
  `engine/run_all.sh`: `python analist.py cek` (funds.py'den sonra), `python analist.py yaz ../docs/data` (profil.py'den sonra), git add listesine `analist_cache.json`.
  `docs/app.js`: MOREV'e 'analist', moreHTML'e menü satırı, render'a `window.anHTML`, bind'e `window.anBind` (opsiyon ile aynı kalıp). `docs/index.html`: `<script src="analist.js" defer>` (aynı köken; CSP değişmedi, yeni dış adres yok).
  `docs/sw.js` SHELL listesine `'analist.js'` eklenmeli (çevrimdışı açılış için); dokunmadım. APPV/pf-vNN'e dokunmadım.
- Portföy: biçim yukarıda; summary yerine `pzDir(pz)+'analist.json'` → `.hedef`. Genel'de iki dosya birleşir.
- Tasarım: sayfa mevcut sınıflarla (row, chip, seg, note) yapıldı; yeni CSS yok.
