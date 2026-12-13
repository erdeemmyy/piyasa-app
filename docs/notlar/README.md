# Kol notları

Her kol yalnızca kendi dalında (`kol/<ad>`) çalışır ve işini bitirince buraya kendi dosyasını yazar:

| Kol | Dal | Not dosyası |
|---|---|---|
| Koordinatör | kol/koordinator | koordinator.md |
| Motor – ABD | kol/motor-abd | motor-abd.md |
| Motor – BIST/Kripto | kol/motor-bist-kripto | motor-bist-kripto.md |
| Kullanılabilirlik ve tasarım | kol/tasarim | tasarim.md |
| Portföy ve bildirimler | kol/portfoy | portfoy.md |
| Algoritma araştırma | kol/algoritma | algoritma.md |
| Uzun vade formasyonları | kol/uzun-vade | uzun-vade.md |

Her not dosyasında üç başlık olsun: **Yapılanlar**, **Bekleyen işler**, **Diğer kollara notlar**.
Başka kolun dosyasına dokunmak gerekiyorsa önce notuna yaz, dokunma. Ortak dosyalar (özellikle
`engine/app_build.py`, `docs/app.js`, `docs/sw.js` sürüm numarası) birleştirmede koordinatör tarafından çözülür.

Not: `docs/` GitHub Pages'te yayınlandığı için bu notlar da sitede açık durur; gizli bilgi yazmayın.

## Sürüm adı
Her yayının bir numarası (APPV, sw.js pf-vNN) ve bir adı (app.js `APPN`) vardır. Yayın kaydı kök dizindeki
`SURUMLER.md` dosyasındadır; koordinatör her yayında buraya numara, ad ve kısa içerik listesi ekler.
