# PR #16 (uzun vade deney sepeti) incelemesi — 20 Ara 2026, kol/uzun-vade

**Sınanabilen kısım:** haber dışındaki puan (kalite 30, büyüme 20, trend 15, piyasa 10, değer 10). Veri SEC'ten, her tarihte o gün bilinen değerlerle alındı. Dönem 2011-01 – 2026-09 (189 ay), 522 hisse. Sinyal ay sonunda; alım ertesi seansta; maliyet her yön %0,1.
Evren bugünkü hisselerden oluşuyor (hayatta kalma yanlılığı). Bu yüzden asıl kıyas aynı evrenin eşit ağırlıklı getirisi.

| Sepet (2011–2026) | Yıllık % | En büyük düşüş % | t (evrene göre) | t (puanı olan evrene göre) |
|---|---|---|---|---|
| PR kuralı: ≥65, en çok 20, %5, gerisi nakit | 21,1 | −23,0 | −0,41 | 0,76 |
| Aynı seçim, tam yatırım | 23,4 | −23,5 | 0,38 | 1,68 |
| PR kuralı, yazılım hariç | 19,8 | −23,0 | −0,79 | 0,36 |
| Evren eşit ağırlık | 21,9 | −26,9 | | |
| Puanı olan evren eşit ağırlık | 18,8 | −25,5 | | |
| SPY / QQQ | 13,7 / 18,1 | −23,8 / −33,7 | | |

Dönemlere göre (PR kuralı, evrene karşı yıllık fark): 2011–14 +2,4; 2015–18 −5,2; 2019–22 −8,4; 2023–26 +10,1. İşaret dönemden döneme değişiyor. Ortalama nakit %5,6.
**Sonuç:** Habersiz puan aynı evreni geçmiyor: üstünlük yok.

**Sınanamayan kısım:** haber puanı. Tarihli başlık arşivi yok. Uygulama hisse başına yalnız son 6 başlığı tutuyor, eskileri siliniyor. Etiketler yalnız İngilizce kalıplardan çıkıyor. Bu yüzden haber puanı ancak ileriye dönük izlenerek sınanabilir.

**PR'ın kendi sorunları:**
- Çıktı docs/data'ya her gece üzerine yazılıyor ve geçmişi tutulmuyor. Bu haliyle ileriye dönük ölçüm de yapılamaz.
- "Haberli" sepet, son 30 günde kalıba uyan başlığı olmayan hisseyi almıyor. PR'ın kendi testinde 23 hisseden yalnız 2'si haber puanı alıyor.
- Yazılım şirketleri hariç tutulmuyor (proje kuralı KARARLAR #13).
- Piyasa puanı (QQQ) her hisseye aynı ekleniyor. Sıralamayı değiştirmiyor, yalnız eşiği geçen hisse sayısını oynatıyor.

Yeniden üretmek için: `python engine/sinama_uzun/deney16/deney16_sinama.py <önbellek>`. Sonuçlar deney_sepet_ozet.csv ve deney_sepet_donem.csv dosyalarında.
