# Uygulama entegrasyonu

Algoritma, uygulamanin iki sekilde kullanabilecegi bir tahmin motoru olarak paketlendi. Ikisi de ayni JSON'u uretir.
Sonuclar yatirim tavsiyesi degildir; cikti icindeki `uyari` alani arayuzde gosterilmelidir.

## 1) HTTP servisi (her dilden: mobil, web, masaustu)
```
pip install -r requirements.txt
uvicorn api.server:app --host 0.0.0.0 --port 8000        # veya: docker build -t phantom . && docker run -p 8000:8000 phantom
```
| Uc | Aciklama |
|---|---|
| `GET /durum` | S&P 500 + 11 sektor icin guncel durum ve tahmin |
| `GET /durum/{sembol}` | Tek sembol. Listede olmayan ABD sembolleri (ornegin AAPL) istek aninda indirilir |
| `GET /gecmis/{sembol}?gun=250` | Grafik icin gunluk durum ve bayrak gecmisi |
| `POST /guncelle` | Veriyi simdi yenile (arka planda, 30-60 sn). `PF_API_KEY` tanimliysa `X-API-Key` basligi gerekir |
| `GET /saglik` | Servis ve veri tarihi |
| `GET /docs` | Etkilesimli API dokumani (Swagger). Sema: `api/openapi.json` |

Veri, `PF_AUTO_REFRESH_H` saatten (varsayilan 12) eskiyse ilk istekte arka planda kendiliginden yenilenir; istekler o sirada eski veriyle yanitlanir.
ABD piyasasi kapandiktan sonra gunde bir yenileme yeterlidir (kurallar gunluk kapanisla calisir).

## 2) Python modulu (uygulamanin arka ucu Python ise)
```python
from phantom_direction.engine import Engine
eng = Engine("data"); eng.refresh()
eng.predict("SPY"); eng.predict_all(); eng.history("XLK", days=250)
```

## Cikti alanlari (`api/ornek_durum_SPY.json` tam ornek)
| Alan | Anlam |
|---|---|
| `durum` | `NORMAL`, `AYI` veya `FIRSAT` (durum makinesinin o gunku durumu) |
| `sinyal.kod` | Arayuzde gosterilecek ozet: `normal`, `ayi`, `firsat_guclu`, `firsat_zayif`, `erken_firsat_guclu`, `erken_firsat_zayif` |
| `bayraklar` | Son ERKEN FIRSAT, teyitli FIRSAT ve SOK bayraklari: tarih, kac islem gunu once, o gunku kalite puani; `taze` = son 20 islem gunu icinde |
| `firsat_kalite_puani` | 0-3 puan ve uc kosulun tek tek degeri/esigi (enflasyon, VIX zirvesi, kredi farki) |
| `makro`, `opsiyon`, `teknik` | Gerekceyi gostermek icin ham gostergeler; `teknik` icinde 6 ay / 1 yil / 5 yil getirileri ve zirveden uzaklik |
| `tahmin.ufuklar` | Bugunku kosul gecmiste goruldugunde sonraki 6 ay / 1 yil / 5 yilda ne oldu: ornek sayisi, ortalama ve medyan getiri, yukselis olasiligi, kotu/iyi senaryo (%10 / %90 dilim), en az %10 kayip olasiligi |
| `tahmin.karsilastirma_tum_gunler` | Ayni olcutlerin kosulsuz (herhangi bir gun) degerleri; farki gostermek icin |
| `dogrulanmis_varlik` | `false` ise sembol tekil hissedir; kurallar yalnizca endeks ve sektor ETF'lerinde sinandi |

Oranlar ondalik kesirdir (0.0678 = %6,78). Olasiliklar gecmis sikliktir; `ornek_sayisi` kucukse (ornegin 11) arayuzde bunu belirtmek dogru olur.

## Tasarim notlari
- Kurallar surum 4'te dondurulmustur; motor esik ogrenmez veya degistirmez. `tahmin` istatistikleri `phantom_direction/istatistik.json` dosyasindan okunur
  ve `python run_final.py && python run_final_v4.py && python ufuk_analizi.py` ile yeniden uretilebilir.
- Look-ahead testi: `tests/test_engine.py::test_no_lookahead` veriyi gecmis bir tarihte keser ve o gunun durumunun tam veriyle ayni ciktigini dogrular.
- Veri kaynaklari ucretsizdir (Yahoo Finance, FRED, SF Fed). Yahoo'nun kullanim kosullari ticari kullanimi kisitlar; uygulama yayinlanacaksa
  lisansli bir fiyat kaynagina gecmek gerekir. Degistirilecek tek yer `phantom_direction/data.py`.
- Test: `pytest tests/`
