# Uzun vade puanlama rehberi bizim puanla yan yana

23 Aralık 2026. Yalnız sınama: kural, liste ve yayın değişmedi. ChatGPT denetimi yok. Tanımlar ve geçme ölçütü sonuçlardan önce yazıldı (`ON_KAYIT.md`, b95a057).

## Kısa cevap

1. **Rehber mantıklı ama bizim puanın yerine geçecek kadar kanıtlı değil.** S&P'de bizimkinden yılda 4,1 puan iyi, bizim listede 1,1 puan geride. İki fark da şansla açıklanabilir (t 0,9 ve −0,2).
2. **İki puan farklı şey ölçüyor.** Bizim fs2 "satışına göre ucuz ve hızlı büyüyen"i, rehber "kârlı, nakit üreten, borcu az"ı arıyor. Sıralamalar arasında ilişki neredeyse sıfır (−0,07 ve 0,01).
3. **Tek puanda karıştırmak işe yaramadı,** iki grupta da bizimkinden geride.
4. **Kırmızı bayrak getiri artırmıyor ama uyarı olarak çalışıyor:** bayraklı hisselerin sonraki 12 ayda %40'tan çok düşme oranı bizim listede 2,3 kat, S&P'de 1,6 kat.

## Fark ne

| | Bizim fs2 | Rehber |
|---|---|---|
| Neye bakar | şirket değeri/satış ucuzluğu + yıllık satış büyümesi | ROIC, serbest nakit, borç, PEG |
| Nasıl puanlar | o günkü hisseler arasında sıra | sabit eşikler |
| Zarar eden şirket | yüksek puan alabilir | çoğunlukla 50 altı kalır |
| Listenin dönmesi (yılda, bizim liste) | 2,2 kat | 0,95 kat |

## Karşılaştırma, 2011-2026

Yıllık getiri / en büyük düşüş, %. Hepsi en yüksek 20 hisse, sırası 40 dışına düşen çıkar. Finans kurumları hepsinden çıkarıldı (rehberin kendi şartı), bu yüzden taban önceki rapordan biraz farklı. t: 2 ve üstü zor şans demek.

**Bizim liste** (bugünden geriye seçildiği için şişik)

| | Getiri / düşüş | Eşit tutmaya fark (t) | SPY'ye fark (t) | Bizim puana fark (t) |
|---|---|---|---|---|
| Bizim puan (fs2) | 22,3 / −42 | +3,6 (0,8) | +8,7 (1,8) | – |
| Rehber, PEG'siz | 21,2 / −35 | +2,5 (0,9) | +7,6 (2,6) | −1,1 (−0,2) |
| Rehber, PEG'li | 19,4 / −36 | +0,7 (0,3) | +5,8 (2,1) | −2,9 (−0,5) |
| fs2 + rehber karışımı | 20,2 / −38 | +1,5 (0,6) | +6,6 (2,2) | −2,1 (−0,4) |
| fs2, bayraklılar elendi | 19,7 / −44 | +1,0 (0,3) | +6,1 (1,6) | −2,6 (−0,9) |
| Eşit tut | 18,7 / −37 | – | +5,1 (2,7) | – |
| SPY | 13,6 / −34 | | | |

**O günkü S&P 500 üyeleri** (daha adil, yine biraz iyimser)

| | Getiri / düşüş | Eşit tutmaya fark (t) | SPY'ye fark (t) | Bizim puana fark (t) |
|---|---|---|---|---|
| Bizim puan (fs2) | 13,3 / −44 | +0,4 (0,1) | −0,3 (−0,1) | – |
| Rehber, PEG'siz | 17,5 / −37 | +4,5 (1,5) | +3,8 (1,6) | +4,1 (0,9) |
| Rehber, PEG'li | 16,0 / −31 | +3,0 (1,1) | +2,4 (1,0) | +2,7 (0,6) |
| fs2 + rehber karışımı | 11,9 / −37 | −1,1 (−0,5) | −1,7 (−0,8) | −1,4 (−0,5) |
| fs2, bayraklılar elendi | 13,2 / −42 | +0,2 (0,1) | −0,4 (−0,1) | −0,1 (−0,1) |
| Eşit tut | 13,0 / −38 | – | −0,6 (−0,5) | – |
| SPY | 13,6 / −34 | | | |

Canlı çekirdek kuralda bayrak elemesi: bizim liste 18,5 → 15,5 (t −1,4), S&P 9,1 → 10,2 (t 1,1).

**Ön kayıtlı ölçüte göre:** 1a, 1b, 2, 3 ve 3A'nın hiçbiri geçmedi, "sınırda" da değil; hepsi en az bir grupta tabanın gerisinde. 2017-2026 aynı yönü gösteriyor (`sonuc/`).

**Rehberin S&P'deki artısı birkaç hisseye dayanıyor.** En çok kazandıran üçü (NVDA, FTNT, LRCX) çıkınca 17,5 → 13,5, yani eşit tutma düzeyi. Olumlu yanı: eşit tutmayı dört alt dönemin dördünde de iki grupta geçmiş (+0,3 ile +7,3). fs2'nin artısı ise 2019 sonrasında (bizim liste) ve 2023 sonrasında (S&P) toplanıyor.

## Kırmızı bayrak uyarı olarak

Bayrak: iki yıl üst üste eksi serbest nakit, net borç/FAVÖK > 4,5, ya da hisse sayısı 3 yılda > %20 artmış. Her çeyrek sonundan sonraki 12 ay, 2011-2025:

| | %40'tan çok düşen, bizim liste | S&P | Ortalama 12 ay getiri, bizim / S&P |
|---|---|---|---|
| Bayraklı | %8,8 | %4,6 | 26,4 / 13,3 |
| Bayraksız | %3,8 | %2,8 | 19,8 / 14,8 |
| Fark | 2,3 kat (t 3,9) | 1,6 kat (t 2,2) | |

- Uyarı ölçütünü (iki grupta ≥ 1,5 kat, t ≥ 2) **geçti**. Üç bayraktan iki grupta da tek başına t ≥ 2 veren yalnız hisse sayısının artması (2,9 ve 2,1 kat).
- Getiri tarafı bizim listede ters: bayraklılar ortalamada **daha çok** kazandırmış. Bunun bir kısmı yanıltıcı, çünkü batan bayraklı şirketler listede yok. Uyarı "sat" değil, "risk yüksek" demektir.

## Bugünkü listeler

23 Aralık fiyatı, son dosyalanan bilançolar. Puan PEG'siz.

| | Haftalık öneriler (60) | Ana liste (18) |
|---|---|---|
| 80 üstü | 12: MU, SNDK, CRDO, WDC, INOD, CLS, ALAB, STX, FRNM, ATEN, OSPN, VRT | 2: EOG, GEV |
| 50 altı | 27: NTSK, SENS, CBIO, NTRA, NAMS, LSCC, LITE, CEG, BETA, S, INSM, RKLB, VST, TLN, LPTH, AAOI, TTMI, AXGN, GFS, KTOS, OUST, ABCL, UUUU, IPGP, SGHT, MP, RAPP | 8: RKLB, KTOS, OUST, ET, HPE, LUNR, SEI, HHH |
| Arada (50-80) | 4: SYM, FPS, VCYT, NVT | 4: ELF, AR, ACAD, ASTS |
| Puanlanamadı | 17: LEGN, SMMT, PEPG, DMRA, LAES, ALNY, GMAB, ALM, KOD, IMTX, QGEN, NBIS, GKOS, DYN, COHR, TSEM, PSQL | 4: ASND, CVX, TEM, TER |
| Kırmızı bayrak | 24: SENS, CBIO, NTRA, CRDO, NAMS, LITE, SYM, BETA, ALAB, INSM, RKLB, TLN, LPTH, AAOI, GKOS, AXGN, COHR, KTOS, OUST, ABCL, UUUU, SGHT, MP, RAPP | 7: RKLB, KTOS, OUST, TEM, LUNR, ASTS, SEI |

- Finans kurumu yok. Bayrakların ayrımı `sonuc/bugun.csv`'de.
- **Puanlanamayanlar risksiz demek değil.** Çoğu ya geliri olmayan biyoteknoloji ya da SEC'e çeyreklik veri vermeyen yabancı şirket.
- ALAB (puanı 100) ve TEM yakın zamanda halka açıldı; hisse artışı bayrağının bir kısmı bundan, gerçek seyreltmeden değil.
- GFS'nin verisi 2025 sonu, CEG'inki Haziran 2026: SEC'te daha yenisi okunamadı.

## Kendi fikrim (ön kayıtta yok, sonuçları gördükten sonra denedim)

İki puanı tek sayıya karıştırmak yerine **paranın yarısını fs2 listesine, yarısını rehber listesine** koymak (40 hisse):

| | Getiri / düşüş | Eşit tutmaya fark (t) | Bizim puana fark (t) |
|---|---|---|---|
| Bizim liste | 22,3 / −35 | +3,6 (1,6) | −0,1 (0,0) |
| S&P | 15,7 / −36 | +2,7 (1,7) | +2,4 (1,0) |

Getiriyi düşürmeden en büyük düşüşü iki grupta da 7 puan azaltıyor, çünkü iki liste farklı zamanlarda iyi gidiyor. Sonradan bulunduğu için kanıt sayılmaz; en fazla "canlıya almadan izlenmeye değer". Düşüşteki azalmanın bir kısmı 20 yerine 40 hisse tutmaktan geliyor olabilir, bunu ayrıca ölçmedim.

## Sınırlar

- PEG için geçmiş analist tahmini yok; gerçekleşmiş kâr büyümesi kullanıldı. Rehberin asıl istediği PEG ölçülemedi.
- Rehberin öteki bayrakları (denetçi/CFO istifası, tek müşteri, hisseyle ödeme, alacak artışı) ölçülmedi.
- Hisse-haftaların %82'sine puan verilebildi. Eksik veri 0 sayılmadı, ağırlığı dağıtıldı.
- Bankalar ayrı puan ister; burada puanlanmadı.
- Bu düzen bizim puana göre yılda birkaç puandan küçük farkı güvenle göremez: "kanıt yok", "işe yaramaz" demek değildir.

## Denetim

Puan ayrı yazılmış düz bir hesapla 400 rastgele bilançoda karşılaştırıldı: fark yok. Yalnız o gün dosyalanmış veri kullanıldı.

Yeniden koşma: `indir.py` → `puan.py` → `sinama.py` (biz, sp) → `bugun.py` → `ek.py`.
