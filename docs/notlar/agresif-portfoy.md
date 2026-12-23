# Agresif portföy ve "En az gereken para" satırı (23 Ara 2026)

İstek (erdem, 23 Ara): 23:06 "agresif uzun vade çok getirecek bir portföy yap, tema portföyü gibi sektörel"; 23:08 "tema ve agresif portföy için min ne kadar lazım, onu da açıklama olarak yaz"; 23:11 "Onaylıyorum" (listeyi görmeden). Liste 23 Ara'da thread'e yazıldı. Yayın Koordinatör'de.

## Bu dalda (yalnız yeni dosyalar)
- `engine/agresif_pf.py`: tek veri kaynağı. 27 hisse / 8 sektör, ağırlık, tez, risk, satma nedeni (TR/EN), kaynak, 3 yıllık varsayım katları. `denetle()` toplam %100 ve tavanları (tek hisse %5, biyotek %3) denetler. Durum dosyası yok, run_all.sh değişmez.
- `docs/agresif-pf.js`: `agPfHTML()` Tema portföyü ekranında katlanır bölüm, `agEnAzHTML(M)` en az tutar satırı. Yeni sekme yok.
- `tests/agresif_pf.cjs`: 390 px, TR/koyu + EN/açık. Kanca yaması uygulanmadan geçmez.

## Başka kolların dosyaları: dokunulmadı, `agresif-portfoy-kanca.patch` içinde
Uygulama: `git apply docs/notlar/agresif-portfoy-kanca.patch`, sonra `node tests/agresif_pf.cjs`.
- Portföy aracı, `docs/portfoy-araci.js`: uvDagit/uvSap isteğe bağlı ağırlık (`w`) alır, yoksa eşit: "Bu portföyü kur" sonucu aynı. Yeni `window.uvPortfoyEnAz`.
- Tasarım, `docs/app.js`: cpfHTML'de tek satır kanca; wanted() agresif hisselerin canlı fiyatını da ister. `docs/index.html`: script satırı.
- Koordinatör, `docs/sw.js`: SHELL'e `agresif-pf.js`. APPV ve önbellek adı artırılmadı.
- Motor ABD, `engine/app_build.py`: summary.json `agresif_pf` alanı. `engine/wl_list.py`: 27 hisse taramaya girer (yalnız STRL yeniydi).

## Hesap
En az tutar = tam adetle her pay hedefin ±%20'si içinde kalan en küçük tutar (tamsayı cent, 10 $'a yukarı). 23 Ara fiyatıyla Agresif 12.450 $ (STRL yükseltiyor), Tema 11.430 $ (GEV). Kesirli: en küçük pay %2, en az emir 1 $ ise 50 $. 1,5 $ komisyon örnektir.

## Bekleyen / notlar
- erdem listeyi değiştirirse yalnız `engine/agresif_pf.py` değişir. Liste sınanmadı; katlar varsayımdır.
- Uzun vade kolu: LEGN hâlâ AGRESIF ve HIKAYE listelerinde. 22 Ara'da FDA rakip tedaviyi (anito-cel) onayladı, hisse o gün ~%12 düştü; tahmin yeniden bakılmalı.
