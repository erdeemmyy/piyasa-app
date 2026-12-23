# Portföy sekmesinin içeriği: Agresif + Tema, alım etiketi, tutar önerisi (23 Ara 2026)

İstek (erdem, 23 Ara): 23:06 agresif sektörel uzun vade portföyü; 23:08 en az gereken para; 23:21 "alım zamanı geldiğinde uyarı ver, kademeli alım al tut gibi; yüksek potansiyel listesinden de alabilirsin"; 23:24 Tema + Agresif ayrı "Portföy" sekmesi, nakit ve para olarak öneri, "hemen yayınla". Menü Tasarım'da, yayın Koordinatör'de.

## Bu daldaki dosyalar
- `engine/agresif_pf.py`: 27 hisse / 8 sektör, tek veri kaynağı. Son değişiklik: HALO %3 girdi, RXRX çıktı, ABCL %3 → %2. `BOZULAN`: tezi bozan olay elle yazılır, ekranda TEZ BOZULDU çıkar.
- `docs/agresif-pf.js`: `agParaHTML()` tutar önerisi, `agPfHTML()` Agresif bölümü, `agEnAzHTML(M)` en az para, `agEtiket(t)` ortak etiket, `agBildir()` uyarı. BIST ve kripto görünümünde bölümler boş döner.
- `tests/agresif_pf.cjs`: kanca yaması uygulanmadan geçmez.

## Kurallar
- Etiket: `uzun_akis.oneri` (Haftalık öneriler kuralı), değişmesi için 3 kapanış. İZLE burada BEKLE diye yazılır. Tema, Agresif ve Haftalık öneriler'de aynı hisse aynı etiketi taşır (`haftalik_esitle`). Elinde varsa TUT; satma nedeni yalnız `BOZULAN` ile gelir.
- Uyarı: BEKLE'den alıma geçince hisse başına bir kez (30 gün); eldeki hisseye gitmez. Mevcut "Kırılım bildirimi" ayarına bağlı.
- Tutar: tamsayı cent. AL payın tamamı, KADEMELİ 1/3, BEKLE 0. Etiketi alım ama fiyatı o gün iki ortalamanın altına inen hisse de alınmaz. Nakit = BEKLE payı + KADEMELİ'nin kalanı + adetten artan. Şimdi + nakit = girilen tutar. Adet aşağı yuvarlanır. Para planı ABD kuralı "Çık" ise alım 0. Yarı yarıya bölüşüm ve nakit oranı sınanmadı; ekranda yazıyor.

## Sınama
- Etiket üstünlük göstermedi (AL, 12 ayda −2,2 puan).
- Kademeli (3 eşit parça, 0/21/42 gün) ile tek seferde, 982 hisse, 2011-2025, 252 gün: %16,3 / %17,9; ortalama en kötü düşüş −%18,3 / −%19,5. Kademeli getiriyi biraz düşürür, düşüşü biraz azaltır. Hisse havuzunda batanlar eksik, bekleyen nakde faiz sayılmadı.

## Başka kolların dosyaları: `agresif-portfoy-kanca.patch`
`git apply docs/notlar/agresif-portfoy-kanca.patch`, sonra `node tests/agresif_pf.cjs`.
- Tasarım, `docs/app.js`: cpfHTML kancası, wanted(), keyAct() ilk satırı, rzK() iki rozet. `docs/index.html`: script satırı. Sekme taşınınca cpfHTML kancasının yeri Tasarım'ın.
- Portföy aracı, `docs/portfoy-araci.js`: ağırlıklı dağıtım, `uvPortfoyEnAz`, `uvPara`. Ağırlık yoksa eski sonuç aynı.
- Koordinatör, `docs/sw.js`: SHELL'e `agresif-pf.js`. APPV ve önbellek adı artırılmadı.
- Motor ABD, `engine/app_build.py` (summary `agresif_pf`, Haftalık öneri etiketi eşitleme), `engine/wl_list.py`, `engine/alerts.py` (`agresif`).
- Etiketler ve Agresif listesi ilk analizden sonra dolar; o zamana kadar bölümler boştur.
