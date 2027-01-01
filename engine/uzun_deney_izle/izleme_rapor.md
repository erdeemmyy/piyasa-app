# Uzun vade deneme sepetleri · ileri izleme (2027-01-01)

ChatGPT PR #16 (deney/uzun-vade-coklu) sepetleri, kural 0c163476'da donduruldu. Yalnız kâğıt ölçüm, uygulamaya bağlı değil.
10.000 $, ücretsiz, nakit faizsiz, Yahoo düzeltilmiş kapanış. Geçiş günü fiyatı olmayan eski pozisyon ilk fiyatlı güne kadar tutulur.
Fiyatı hiç alınamayan: yok.

Giriş protokolleri (ana tablo = veri):
- veri (KULLANILAN): görüntünün veri kapanışından sonraki ilk seansın kapanışı; görüntü daha geç alındıysa görüntüden sonraki ilk seans (geç olanı).
- gözlem (PR #16): görüntünün alındığı gün ya da sonraki ilk seans gözlem, giriş bir sonraki seansın kapanışı.

| Görüntü (veri kapanışı) | Alındı | Giriş · veri | Giriş · gözlem | Habersiz sepet | Haberli sepet | Tam skor | Ana liste |
|---|---|---|---|---|---|---|---|
| 2026-12-18 | 2026-12-21T05:46Z | 2026-12-21 | 2026-12-22 | AMPH, EXLS, RMD, VNT | boş | 0/7290 | 18 hisse |
| 2026-12-31 | 2027-01-01T05:49Z | henüz yok | henüz yok | AMPH, EXLS, IDXX, TW | boş | 0/7318 | 18 hisse |

Protokol veri (kullanılan):

| Portföy | Biçim | Son değer $ | Getiri % | En büyük düşüş % |
|---|---|---|---|---|
| Sepet · habersiz | donuk | 10011.45 | 0.11 | -0.33 |
| Sepet · habersiz | kural | 10011.45 | 0.11 | -0.33 |
| Sepet · haberli | donuk | 10000.00 | 0.0 | 0.0 |
| Sepet · haberli | kural | 10000.00 | 0.0 | 0.0 |
| Sepet · habersiz (haberli evren) | donuk | 10000.00 | 0.0 | 0.0 |
| Sepet · habersiz (haberli evren) | kural | 10000.00 | 0.0 | 0.0 |
| Uzun vade ana liste | donuk | 9414.38 | -5.86 | -5.86 |
| Uzun vade ana liste | kural | 9414.38 | -5.86 | -5.86 |
| SPY | donuk | 9889.68 | -1.1 | -2.27 |
| SPY | kural | 9889.68 | -1.1 | -2.27 |

Protokol gözlem (PR #16, karşılaştırma):

| Portföy | Biçim | Son değer $ | Getiri % | En büyük düşüş % |
|---|---|---|---|---|
| Sepet · habersiz | donuk | 9989.12 | -0.11 | -0.32 |
| Sepet · habersiz | kural | 9989.12 | -0.11 | -0.32 |
| Sepet · haberli | donuk | 10000.00 | 0.0 | 0.0 |
| Sepet · haberli | kural | 10000.00 | 0.0 | 0.0 |
| Sepet · habersiz (haberli evren) | donuk | 10000.00 | 0.0 | 0.0 |
| Sepet · habersiz (haberli evren) | kural | 10000.00 | 0.0 | 0.0 |
| Uzun vade ana liste | donuk | 9662.46 | -3.38 | -3.75 |
| Uzun vade ana liste | kural | 9662.46 | -3.38 | -3.75 |
| SPY | donuk | 9927.40 | -0.73 | -2.27 |
| SPY | kural | 9927.40 | -0.73 | -2.27 |

Aylık getiri % (protokol veri, donuk biçim):

| Portföy | 2026-12 |
|---|---|
| Sepet · habersiz | 0.11 |
| Sepet · haberli | 0.0 |
| Sepet · habersiz (haberli evren) | 0.0 |
| Uzun vade ana liste | -5.86 |
| SPY | -1.1 |

Verisi kesilen (son fiyatında tutuldu): yok

Not: tek dönem, az sayıda ay; birkaç ayda fark istatistik olarak anlamlı sayılmaz.
