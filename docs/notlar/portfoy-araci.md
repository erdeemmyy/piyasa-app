# Portföy aracı kolu (kol/portfoy-araci)

İstek (erdem, 15 Ara 2026): yatırımcıdan para, süre, beklenti, risk ve alan bilgisi alıp portföy kuran, hangi hisseye ne kadar para yatırılacağını söyleyen araç; ayrı bir "tool" sekmesi.

## Yapılanlar (1. adım: öneri)
- `engine/portfoy_araci/sinama.py`: dağılım sınaması (hisse/tahvil/nakit 1991-2026 + ABD piyasa kuralı; sektör fonlarıyla eşit / oynaklığa ters / momentum; 2x erime; altın; BIST TL karışımları). Sonuç `engine/portfoy_araci/sonuc.json`.
- Öneri ve görsel: proje dosyaları `portfoy-araci/oneri.md`, `taslak.png`. erdem onayı bekleniyor.

## Bekleyen
- erdem onayından sonra: `docs/portfoy-araci.js` (hesap telefonda, para bilgisi localStorage'da kalır), Koordinatör'e teslim.

## Diğer kollara notlar
- **Tasarım**: araç ayrı sekme/sayfa olacak; menüdeki yerini yeni menü düzeninizde siz belirleyin. Taslakta "Araçlar" diye bir yer gösterildi, yalnız örnek.
- **Portföy**: "Hepsini Portföyüme ekle" düğmesi mevcut portföy kaydına adet + fiyatla yazacak; uygulamadan önce biçimi sizinle netleştireceğim.
- **Motor ABD / Uzun vade**: araç uzun vade listesini (longterm.json üyeleri) okur, seçim kuralına dokunmaz. Sektör bilgisi için hisse verisindeki alanı kullanacağım.
