# Sınama 61 · Uzun taban kırılımı (haftalık / aylık mum) — sonuç

Ön kayıt: ONKAYIT_s61.md (b8353aa0, ek 84b14a02). Betik s61_uzun_taban.py. Sonuç sonuc_s61_uzun_taban.json (koşu 52841068162, bot commit 3ee6352e).
Olay: kapanış önceki N mumun zirvesini ilk kez geçer (haftalık 52 / aylık 24 mum), zirve ≥ M mum önce, derinlik aralıkta. Giriş ertesi açılış, maliyet %0,4.
Kıyas: aynı gün o günkü S&P üyelerinden rastgele 5 hisse, aynı çıkış. Karar evreni U2 (o günkü S&P 500), üç başlangıç fazı.

## Ön kayıt kararı: 36 seçenekten 3'ü "aday" (hepsi taban, ortalama altı çıkışı)
Şart: rastgele farkı üç fazda artı, yıl kümeli t ≥ 2, 4 on yılın ≥ 3'ünde artı, portföy düşüşü SPY al-tut'tan (−%55,2) kötü değil.

| Seçenek (U2) | Rastgeleye fark (faz 0/1/2) | t | İşlem başı ort. / medyan | İsabet | Portföy yıllık / düşüş | 45 g artı |
|---|---|---|---|---|---|---|
| Haftalık, 3 ay, ortalama altı çıkış | +1,3 / +1,1 / +0,8 puan | 2,88 / 2,00 / 2,13 | +%1,9..2,4 / +%1,4..2,2 | %55-58 | ölçülmedi | ölçülmedi |
| Haftalık, 12 ay, ortalama altı çıkış | +3,7 / +3,1 / +2,6 | 3,41 / 2,69 / 3,10 | +%6,1..6,5 / −%3,1..−3,6 | %43 | 8,2 / 10,3 / 9,3 · −26 / −27 / −22 | .57 / .64 / .61 (ort .60) |
| Aylık, 12 ay, ortalama altı çıkış | +5,6 / +5,1 / +5,9 | 2,67 / 2,92 / 3,15 | +%8,6..9,0 / −%0,8..−1,5 | %47-48 | 10,0 / 10,2 / 9,7 · −24 / −22 / −23 | .60 / .64 / .60 (ort .61) |

SPY al-tut aynı dönemde yıllık %10,2, düşüş −%55,2. Ortalama altı çıkış: kapanış haftalıkta 40 hafta / aylıkta 10 ay ortalamasının altına inince ertesi açılış.

## Okuma
- Üstünlük gerçek ama küçük: rastgele hisseye göre işlem başı +1..+6 puan; isabet %50'nin altında, kazanç az sayıda büyük işlemden.
- Portföy (sinyal başına %10, en çok 10 pozisyon) SPY al-tut'tan az kazandırıyor (yıllık 8-10 vs 10,2), düşüşü yarı (−22..−27 vs −55).
- Fincan (çanak) alt kümesi hiçbir seçenekte rastgeleyi geçmedi; çoğunda eksi. Sabit süre (süre sonu) ve taban altı stop çıkışları t ≥ 2'yi üç fazda tutturamadı (aylık 12 ay en yakın: t 1,77-2,87).
- U0 (bugünkü havuz) yalnız bilgi: haftalık ortalama altı 3 seçenek geçiyor, aylık hiçbiri.
- Karar erdem'in: uzun vade trade olarak "SPY'den az kazanç, yarı düşüş" profili.

## Düzeltme 31 Ara (ChatGPT #33 yorum 8240430503; aa40999f, sonuç e06711cc) — YUKARIDAKİ TABLONUN YERİNE BU GEÇERLİ
İki hata: portföy boyutu o günün kapanışıyla hesaplanıyordu (giriş açılışta) → açılışta bilinen değer (önceki kapanış), o günün çıkış nakdi ertesi güne;
rastgele kıyasın uzun ortalaması günlük rolling idi, olayınki mum ortalaması → tek tanım (uzun_ort, 40 hafta / 10 ay mum kapanışı).
Ön kayıt kararıyla aday 3 → 2:

| Seçenek (U2) | Rastgeleye fark (faz 0/1/2) | t | Portföy yıllık | Düşüş | 45 g artı |
|---|---|---|---|---|---|
| Haftalık, 12 ay, ortalama altı çıkış | +3,4 / +3,1 / +3,0 | 3,27 / 2,19 / 3,12 | 8,5 / 10,0 / 10,6 | −26,5 / −24,8 / −23,5 | .58 / .61 / .65 (ort .61) |
| Aylık, 12 ay, taban altı stop (yeni) | +6,2 / +6,1 / +6,2 | 2,14 / 2,50 / 2,43 | 11,9 / 13,0 / 11,0 | −27,4 / −19,9 / −27,6 | .63 / .64 / .62 (ort .63) |

Düştü: haftalık 3 ay ortalama altı (t 2,76 / 1,19 / 2,07; portföy 6,2 / 4,9 / 5,8), aylık 12 ay ortalama altı (t 1,97 / 2,90 / 2,82; portföy 10,1 / 11,0 / 10,1).
Aday kümesinin tek düzeltmeyle değişmesi sonucun eşiğe yakın ve kırılgan olduğunu gösteriyor. SPY al-tut %10,2 / −%55,2. Fincan yine hiçbir seçenekte geçmedi.

## 2. düzeltme 31 Ara (ChatGPT #33 yorum 8243993089; 2d5716ca, sonuç 9212454c) — GEÇERLİ SONUÇ BU
Rastgele kıyasın taban altı stopu olaylar() ile aynı tanıma alındı (girişten önce kapanan sinyal mumu hariç, önceki son_n mumun dibi; aynı faz/mum sınırları).
Önceden rastgele tarafta sinyal mumunun günleri de dahildi. Ön kayıt kararıyla aday yine 2, ama küme değişti:
- Haftalık 12 ay ortalama altı: aday kaldı. Fark +3,7/+3,2/+2,7 puan, t 3,37/2,74/3,12; portföy 7,8/10,0/9,0, düşüş −31,7/−24,8/−29,4; 45 g ort .60.
- Aylık 12 ay ortalama altı: yeniden aday. Fark +5,6/+5,2/+6,1, t 2,61/2,93/3,36; portföy 10,1/10,5/10,1, düşüş −23,6/−22,4/−23,0; 45 g ort .62.
- Aylık 12 ay taban altı stop: düştü (faz 0 t 2,14 → 1,91); portföy 11,9/12,3/11,0, düşüş −27/−22/−28.
Not: olay tarafının portföyü de koşudan koşuya ±1 puan oynuyor (Yahoo verisi her koşuda yeniden iniyor). Aylık 12 ay iki çıkış da eşik (t 2) çevresinde; kırılgan.

## 3. düzeltme 31 Ara (ChatGPT #33 yorum 8245134399; d9c0a3c9, sonuç 879c2b29) — GEÇERLİ SONUÇ BU
(a) 400 gün geçmiş şartı tüm veri uzunluğu yerine giriş gününde (geleceğe bakma kaldırıldı). (b) Karar ham oranlarla; yuvarlama yok.
Önceki bölümdeki "haftalık 12 ay 45 g ort .60" yuvarlanmıştı: ham 0,5977 < 0,60 → 2d5716ca sonucunda o seçenek ADAY DEĞİLDİ (tek aday aylık 12 ay ortalama altı, ham 0,6227).
Yeni koşuda tüm şartları (rastgele farkı artı, t ≥ 2, on yılın ≥ 3'ü artı, düşüş SPY'den iyi, 45 g ham ort ≥ 0,60) geçen 3 seçenek:
| Seçenek (U2) | Fark (puan) | t | Portföy yıllık | Düşüş | 45 g ham (ort) |
|---|---|---|---|---|---|
| Haftalık 12 ay ortalama altı | +3,2 / +3,5 / +3,1 | 3,22 / 2,93 / 2,99 | 7,9 / 10,6 / 8,4 | −25,3 / −25,4 / −26,4 | 0,587 / 0,624 / 0,622 (0,6110) |
| Aylık 12 ay taban altı stop | +6,8 / +6,6 / +6,8 | 2,41 / 2,65 / 2,63 | 11,9 / 12,3 / 11,3 | −27,4 / −22,1 / −26,6 | 0,634 / 0,636 / 0,634 (0,6347) |
| Aylık 12 ay ortalama altı | +6,0 / +6,3 / +6,3 | 2,54 / 3,16 / 3,12 | 10,1 / 10,5 / 10,1 | −23,6 / −22,4 / −23,0 | 0,587 / 0,665 / 0,622 (0,6247) |
SPY al-tut %10,2 / −%55,2. Dört düzeltme boyunca aday kümesi 3 → 2 → 2 (farklı) → 3 oldu: eşiğe yakın, kırılgan. Bağlanmadı; erdem kararı.

## 4. düzeltme 31 Ara (ChatGPT #33 yorum 8246283103; 66ac531a, sonuç 85bcb164) — GEÇERLİ SONUÇ BU
(a) rast()'taki tüm-veri uzunluğu kısayolu kaldırıldı (iki fonksiyon da yalnız giriş günü şartı). (b) 5 rastgele eş uygunluk elemesinden SONRA seçiliyor
(girişte veri, ≥400 gün geçmiş, ertesi gün var): artık her olayda 5 eş (bes_pay 1,0, en az 5, eşsiz olay 0). (c) 45 g payı ham artı/toplam sayıyla saklanıyor.
Eksik vade (12 ay dolmadan veri biten): haftalık 70-79 olay (eşlerde 5 katı), aylık 38-41 olay; çıkış son veri gününde.
Ham kararla tüm şartları geçen 2 seçenek:
| Seçenek (U2) | Fark (puan) | t | Portföy yıllık | Düşüş | 45 g artı/toplam (ort) |
|---|---|---|---|---|---|
| Haftalık 12 ay ortalama altı | +3,4 / +2,9 / +3,3 | 2,97 / 2,27 / 3,01 | 8,7 / 9,7 / 9,0 | −28,5 / −25,5 / −29,8 | 103/172, 109/173, 109/172 (0,6209) |
| Aylık 12 ay ortalama altı | +5,2 / +5,4 / +6,0 | 2,65 / 2,99 / 2,73 | 10,1 / 10,5 / 9,5 | −23,6 / −22,4 / −23,0 | 101/172, 115/173, 103/172 (0,6169) |
Düştü: aylık 12 ay taban altı stop (faz 0 t 1,95; portföy 11,9/12,3/11,8). SPY al-tut %10,2 / −%55,2. Aday kümesi düzeltmelerle 3→2→2→3→2: eşikte, kırılgan.

## 5. düzeltme 31 Ara (ChatGPT #33 yorum 8247445583; f972c649, sonuç 5afe2c45) — GEÇERLİ SONUÇ BU
(a) Uygunluk üç yerde aynı: giriş günü verisi var ve ≥ 400 gün geçmiş (rast() ve uygun()'daki "ertesi gün de olsun" şartı kalktı).
(b) Ortak takvim kesimi: tüm hisseler SPY'nin son gününe (2026-12-18) kırpılıyor; vade durumu takvimden: 'eksik' (kesime kadar takvimde süre yok) / 'erken' (hissenin verisi kesimden önce bitiyor).
Eksik 12 ay: haftalık 71/79/70 olay, eşlerde 355/395/350 (tam 5×, aynı takvim); aylık 41/41/38 ve 205/205/190. 'Erken' biten: olayda ve eşlerde 0.
Ham kararla tüm şartları geçen 3 seçenek:
| Seçenek (U2) | Fark (puan) | t | Portföy yıllık | Düşüş | 45 g artı/toplam (ort) |
|---|---|---|---|---|---|
| Haftalık 12 ay ortalama altı | +3,5 / +3,0 / +3,1 | 3,40 / 2,23 / 3,01 | 8,6 / 10,6 / 8,8 | −27,5 / −25,4 / −29,8 | 103/172, 108/173, 111/172 (0,6228) |
| Aylık 12 ay taban altı stop | +6,5 / +6,7 / +6,5 | 2,12 / 2,81 / 2,17 | 12,4 / 13,0 / 11,8 | −29,9 / −19,9 / −26,6 | 115/172, 110/173, 113/172 (0,6538) |
| Aylık 12 ay ortalama altı | +6,0 / +6,0 / +5,8 | 2,27 / 3,13 / 2,10 | 10,2 / 11,0 / 9,5 | −23,6 / −22,4 / −23,0 | 105/172, 112/173, 103/172 (0,6189) |
SPY al-tut %10,2 / −%55,2. Aday kümesi düzeltmeler boyunca 3→2→2→3→2→3; aylık seçeneklerin t'si 2,1 çevresinde: kırılgan.

## Sınırlama (31 Ara): U2 paneli tam değil
"Erken biten 0" çünkü batan/satın alınan hisseler panelde yok (sp500_fiyat_durum.csv.gz): endeksten çıkış kaydı 916 (875 sembol); fiyatlı 150 kayıt (143 sembol); fiyatsız 766 kayıt (736 sembol): Yahoo verisi yok 576 (552), ilk işlem üyelikten sonra 186 (180), açıklanamayan uçurum 4 (4). Toplam 1.419 üyelik kaydı, 1.338 sembol.
30 Haziran'da 500 üyeden fiyatlı olan: 2000 %39, 2005 %47, 2010 %60, 2015 %69, 2020 %85, 2025 %94. Hayatta kalma yanlılığı U2'de de var (özellikle 2010 öncesi);
rastgeleye fark aynı panelden olduğu için kısmen korunur, portföy getirisi/düşüşü muhtemelen iyimser. Düzeltme için batan şirketli veri (Norgate/Sharadar, ücretli) gerekir.

## 6. düzeltme 31 Ara (ChatGPT #33 yorum 8248666830; 4b13b4c6, sonuç 31788e11) — GEÇERLİ SONUÇ BU
Kesim ve takvim işçilere argüman olarak geçiyor (global yok). Aynı veriyle fork ve spawn ayrı koşuldu: log "fork ve spawn sonuçları AYNI" (sonuc_s61_uzun_taban_spawn.json).
'eksik' (takvim) ve 'erken' (hissenin kendi verisi) iki bağımsız bayrak: 12 ayda eksik haftalık 71/79/70 olay (eşlerde 5×), aylık 41/41/38; erken her yerde 0 (panel sınırlaması bölümüne bak).
Aday kümesi aynı (3): haftalık 12 ay ortalama altı (t 3,41/2,23/3,02; pf 7,9/10,6/8,4, −25/−25/−26; 45 g 0,6112), aylık 12 ay taban altı (t 2,13/2,81/2,35; pf 11,9/12,3/11,3, −27/−22/−28; 0,6402), aylık 12 ay ortalama altı (t 2,28/3,14/2,19; pf 10,1/10,5/9,9, −24/−22/−23; 0,6189). Küçük farklar Yahoo verisinin yeniden inmesinden.

## 7. düzeltme 31 Ara (ChatGPT #33 yorum 8249918142; d8faa92a + 7ee71018, sonuç ae0d8107) — GEÇERLİ SONUÇ BU
Vade sonu artık ortak takvimde sabit: giriş + uf takvim seansı (hissenin satır sayısından değil). Ara boşluk (takvimde olup hissede olmayan seans), fazla satır (hissede olup takvimde olmayan) ve erken bitiş ayrı sayılıyor; fork/spawn farkı koşuyu hatayla durduruyor.
DİKKAT: d8faa92a ara sonucu HATALI: takvim yalnız SPY'den alınıyordu, SPY verisi 29 Oca 1993'te başlıyor → 1989-93 girişlerinin vadesi yanlıştı (haftalık 12 ay ort. altı t 3,41→2,90 gibi farklar bundandı). 7ee71018: SPY öncesi seanslar paneldeki hisselerin yarısından fazlasında satırı olan hafta içi günlerden (1.031 seans, 1989-01-03'ten).
Gerçek paneldeki etki: U2'de tüm olay ve eşlerde boşluk 0, fazla 0, takvim dışı giriş 0, erken 0 → vade tanımı değişikliği sonucu değiştirmiyor. Haftalık sonuçlar 31788e11 ile birebir aynı; aylıkta küçük fark (olay 578→579, faz2 t 2,35→2,23) Yahoo verisinin yeniden inmesinden.
Aday kümesi aynı (3): haftalık 12 ay ort. altı (t 3,41/2,23/3,02; 45 g 0,6112), aylık 12 ay taban altı (t 2,13/2,81/2,23; pf 12,4/12,3/11,0, −30/−22/−28; 0,6422), aylık 12 ay ort. altı (t 2,27/3,14/2,66; pf 10,2/10,5/10,1; 0,6305).

## 8. tanı 31 Ara (ChatGPT #33 yorum 8252503835; s61_fark.py 34d957eb, sonuç 95f77b4a)
Önceki bölümdeki iki yanlışı düzeltiyorum:
(1) 7. bölümde "1989-93 girişlerinin vadesi yanlıştı, t 3,41→2,90 bundan" yazdım: YANLIŞ. U2 olayları zaten 1996-01-02'den başlıyor (sp500_yarim.BAS), takvim eklemesi vadeyi değiştiremez. Aynı sabit veriyle (tek indirme) üç sürüm koşuldu (4b13b4c6 satır sayısı vadesi, d8faa92a SPY takvimi, 7ee71018 ortak takvim): haftalık üç fazda 7.165 olayın hepsinde çıkış günü ve getiri birebir aynı; 18 karar satırının (U2 taban, 2 aralık × 3 vade × 3 çıkış) hepsinde t, n, portföy, düşüş, 45 g aynı; aday kümesi üçünde de aynı 3. Yani sürümler arası fark KODDAN DEĞİL. Aynı kod (7ee71018) iki ayrı koşuda farklı aylık sonuç verdi (ae0d8107: faz2 t 2,23; 95f77b4a: 2,35) → fark koşudan koşuya değişen girdiden: U2'deki D0 dışı hisselerin fiyatı (sp500_yarim.indir) her koşuda Yahoo'dan yeniden iniyor, önbelleğe alınmıyor. Hangi hissenin değiştiği ölçülmedi (eski indirmeler saklanmadı). Aylık olay düzeyi karşılaştırma betikteki faz tipi hatasıyla boş çıktı (faz '0' yazı, olması gereken 0 sayı); aylık için kanıt özet düzeyinde.
(2) Eksik vade sayısını "olaylarda 1.126, eşlerde 5.630" diye vermiştim: YANLIŞ, üç vadeyi ve hepsi/alt grupları birlikte topluyordu. Doğrusu U2, 6 faz toplamı: 12 ay hepsi 368 olay / 1.840 eş (taban 340/1.700 + fincan 28/140); 6 ay 134/670; 3 ay 61/305.
Geçerli sayılar 7. bölümdekiyle aynı (aday 3: haftalık 12 ay ort. altı; aylık 12 ay taban altı; aylık 12 ay ort. altı). Öneri: koşular arası oynamayı bitirmek için U2 fiyatlarını da sabit kopyaya almak (gunluk_1989.pkl gibi).

## 9. sabit veri, tam olay karşılaştırması, ham t ve eş tohumu 31 Ara (ChatGPT #33 yorumları 8255096042, 8256439275)
Kod: 932c41f2 (U2 fiyatı sabit kopya `u2_fiyat_1989.pkl`, actions/cache `fiyat-u2-20261231`; faz türü düzeltildi), 2b717782 (süzgeç sonrası tam olay tablosu + tohum), 83a35499 (ham t). Sonuçlar: A 42b650c8, B baffae91'in sonucu, C ddb08fba, E 26f8674a. Girdi sha256 tüm koşularda 7aa7ad16….
Tekrar üretilebilirlik: A = B (sonuc_s61_fark.json tüm alanlar aynı). C = E: 6 grubun tam olay tablosu (sinyal günü ≥ 1996-01-02 ve U2 üyesi; kimlik, 9 çıkış günü, 9 getiri) aynı sha256, `s61_olaylar_U2.csv.gz` içeriği bayt bayt aynı (6.582 olay, sha cb97038c…).
Sürümler: aynı veriyle 4b13b4c6 / d8faa92a / 7ee71018 tam olay tablosu 6 grubun 6'sında aynı sha256 (haftalık 1.436/1.429/1.485, aylık 718/748/766 olay).
Karar artık HAM değerlerle (t, rast_fark, on yıl, portföy düşüşü ham alanlarda; yuvarlanmış yalnız gösterim). Eskiden t 1,998 "2,00" yazılıp geçiyordu: tohum 63'te aylık 12 ay taban altı faz0 ham t 1,998 → ham kararla aday değil.
Eş tohumu duyarlılığı (aynı veri, aynı kod, yalnız 5 rastgele eşin RNG tohumu değişiyor; ham t ile aday sayısı): 61→5, 62→4, 63→2, 64→2, 65→4, 66→2. Altı tohumda da aday: yalnız haftalık 12 ay ort. altı (ham t en düşük 2,035) ve aylık 12 ay ort. altı (en düşük 2,261). Aylık 6 ay ort. altı 3/6, aylık 12 ay süre 3/6, aylık 12 ay taban altı 4/6 tohumda aday.
3→5 nedeni: 95f77b4a ile 42b650c8 arasında girdi farklıydı (U2 aylık olay sayısı 578/605/618 → 579/604/617; 95f77b4a'da girdi sha kaydı yok). Eklenen ikisi: aylık 6 ay ort. altı (t faz0 1,63 → 2,35) ve aylık 12 ay süre (1,79/1,90/2,05 → 2,15/2,18/2,59). Tohum testi, t'nin eş çekilişine bu büyüklükte duyarlı olduğunu aynı veride gösteriyor (ör. aylık 12 ay süre faz0: 1,20…2,59). Eş seçimi tek RNG akışından sırayla yapıldığı için bir olayın eklenmesi/çıkması sonraki tüm eşleri değiştirir (kod okuması; ayrıca ölçülmedi).
Sonuç: sağlam aday 2 (haftalık 12 ay ort. altı, aylık 12 ay ort. altı); diğer 3'ü eş çekilişine bağlı. Öneri: karar için eş sayısını artırmak (5 → ör. 50) ya da tohumlar üstünden karar; erdem kararı.

## 10. 50 eşle yeniden ölçüm 31 Ara (ön kayıt ONKAYIT_s61_50es.md bf9d8534 + 94a33511; betik s61_50es.py; sonuç a8c296d9) — GEÇERLİ SONUÇ BU
Değişen yalnız kıyas: her sinyale aynı gün 50 rastgele uygun S&P üyesi (her olayda 50/50 bulundu), eşler olay başına ayrı RNG (tohum + olay kimliği). Aynı sabit veri (girdi sha 7aa7ad16…), U2, kararlar ham değerle. Tohum 61/62/63. Uygulamaya bir şey eklenmedi.
SONUÇ: üç tohumda da aynı 3 aday: haftalık taban 12 ay ort. altı, aylık taban 12 ay taban altı, aylık taban 12 ay ort. altı. Başka hiçbir seçenek hiçbir tohumda aday değil. (5 eşte tohuma göre 2-5 aday oynuyordu.) Fincan 18 seçenekte de aday değil.
Tablo (36 seçenek; aday = kaç tohumda; t = 3 tohum × 3 faz ham t en düşük..en yüksek; portföy ve 45 g eşten bağımsız, faz 0/1/2):

| seçenek | aday | t min..max | portföy yıllık % | en büyük düşüş % | 45 g artı payı (ort.) |
|---|---|---|---|---|---|
| haftalik taban 3a sure | 0/3 | 0,01..1,35 | 6,74/5,73/6,63 | -29,25/-28,26/-25,62 | 0,63 |
| haftalik taban 3a taban_alti | 0/3 | 0,85..2,37 | 6,82/5,50/6,69 | -20,35/-25,10/-24,02 | 0,60 |
| haftalik taban 3a ortalama_alti | 0/3 | 1,63..3,13 | 6,23/5,41/5,72 | -20,04/-22,87/-23,46 | 0,58 |
| haftalik taban 6a sure | 0/3 | -0,86..0,43 | 7,72/6,94/8,16 | -36,42/-42,17/-33,13 | 0,63 |
| haftalik taban 6a taban_alti | 0/3 | 0,31..1,45 | 8,30/6,75/8,21 | -33,03/-31,49/-29,67 | 0,63 |
| haftalik taban 6a ortalama_alti | 0/3 | 1,49..2,25 | 6,76/5,94/6,58 | -28,37/-28,57/-25,77 | 0,59 |
| haftalik taban 12a sure | 0/3 | 0,38..1,77 | 8,58/8,96/10,10 | -46,05/-45,29/-48,25 | 0,67 |
| haftalik taban 12a taban_alti | 0/3 | 1,46..2,32 | 9,97/6,95/10,59 | -36,23/-37,87/-31,30 | 0,64 |
| haftalik taban 12a ortalama_alti | 3/3 | 2,64..3,30 | 8,70/10,57/9,14 | -28,76/-25,38/-29,77 | 0,62 |
| haftalik fincan 3a sure | 0/3 | -2,62..0,31 | 0,65/0,75/0,25 | -5,84/-6,84/-8,44 | 0,28 |
| haftalik fincan 3a taban_alti | 0/3 | -2,06..0,27 | 0,58/0,40/0,21 | -6,49/-12,06/-8,89 | 0,26 |
| haftalik fincan 3a ortalama_alti | 0/3 | -1,28..1,15 | 0,62/0,54/0,21 | -5,69/-10,35/-9,22 | 0,26 |
| haftalik fincan 6a sure | 0/3 | -0,59..0,74 | 1,75/1,44/1,78 | -9,32/-8,04/-9,10 | 0,39 |
| haftalik fincan 6a taban_alti | 0/3 | -0,12..0,28 | 1,51/1,01/1,63 | -9,16/-9,48/-11,42 | 0,35 |
| haftalik fincan 6a ortalama_alti | 0/3 | 0,37..1,57 | 1,56/1,07/1,49 | -8,60/-8,37/-9,19 | 0,35 |
| haftalik fincan 12a sure | 0/3 | -1,98..-1,36 | 2,26/2,08/2,38 | -10,46/-19,56/-20,87 | 0,48 |
| haftalik fincan 12a taban_alti | 0/3 | -1,10..-0,71 | 2,19/1,49/2,12 | -8,70/-10,17/-13,21 | 0,43 |
| haftalik fincan 12a ortalama_alti | 0/3 | -0,09..1,36 | 2,15/1,13/1,84 | -8,86/-9,93/-10,64 | 0,38 |
| aylik taban 3a sure | 0/3 | 0,44..2,08 | 3,74/5,29/4,47 | -26,13/-20,92/-30,99 | 0,60 |
| aylik taban 3a taban_alti | 0/3 | 0,73..1,69 | 3,78/4,91/4,47 | -21,01/-21,79/-21,74 | 0,59 |
| aylik taban 3a ortalama_alti | 0/3 | 0,97..1,71 | 3,79/5,05/4,07 | -17,12/-19,91/-20,97 | 0,56 |
| aylik taban 6a sure | 0/3 | 0,35..2,33 | 8,69/8,37/6,71 | -29,73/-32,69/-36,83 | 0,64 |
| aylik taban 6a taban_alti | 0/3 | 0,67..2,44 | 7,69/8,44/6,62 | -24,07/-26,70/-29,72 | 0,63 |
| aylik taban 6a ortalama_alti | 0/3 | 1,69..2,53 | 7,36/7,71/6,93 | -19,45/-18,75/-20,28 | 0,62 |
| aylik taban 12a sure | 0/3 | 1,84..2,77 | 13,00/12,40/11,13 | -31,39/-21,01/-32,75 | 0,64 |
| aylik taban 12a taban_alti | 3/3 | 2,11..2,83 | 12,43/12,96/10,97 | -29,89/-19,91/-27,59 | 0,64 |
| aylik taban 12a ortalama_alti | 3/3 | 2,47..3,02 | 10,21/10,95/10,09 | -23,64/-22,37/-23,04 | 0,62 |
| aylik fincan 3a sure | 0/3 | 0,33..1,54 | 0,94/1,50/1,19 | -10,46/-12,64/-10,28 | 0,39 |
| aylik fincan 3a taban_alti | 0/3 | 0,85..2,39 | 0,82/1,62/1,23 | -10,46/-8,76/-10,28 | 0,39 |
| aylik fincan 3a ortalama_alti | 0/3 | 1,01..3,01 | 0,63/1,52/1,24 | -13,07/-8,41/-10,24 | 0,38 |
| aylik fincan 6a sure | 0/3 | 0,20..2,17 | 2,39/3,04/2,53 | -20,36/-16,36/-11,25 | 0,47 |
| aylik fincan 6a taban_alti | 0/3 | 0,59..2,53 | 1,89/2,69/2,39 | -15,36/-10,59/-10,57 | 0,45 |
| aylik fincan 6a ortalama_alti | 0/3 | 0,77..3,02 | 1,54/2,15/2,32 | -10,25/-9,13/-10,24 | 0,42 |
| aylik fincan 12a sure | 0/3 | -0,52..1,36 | 3,97/4,78/4,37 | -34,24/-36,20/-30,42 | 0,57 |
| aylik fincan 12a taban_alti | 0/3 | 0,55..2,18 | 3,40/4,46/4,26 | -21,42/-21,77/-16,03 | 0,56 |
| aylik fincan 12a ortalama_alti | 0/3 | 0,50..2,33 | 1,93/3,29/3,02 | -17,14/-13,03/-11,68 | 0,48 |

SPY al-tut düşüşü −55,2. Sınırlama (bölüm 'Sınırlama'): U2 paneli eksik (çıkan üyelerin çoğu fiyatsız), portföy rakamları iyimser olabilir.

## 11. portföy tabanı düzeltmesi 1 Oca 2027 (ChatGPT #33 yorum 8269961946; kod 49aa6198, sonuç 2d709243) — GEÇERLİ SONUÇ BU, 10. bölümün portföy sütunlarının yerini alır
Portföyün yıllık getirisi, düşüşü ve 45 günlük dönemleri ilk alım gününün kapanışından başlıyordu; artık taban ve ilk zirve ilk alımdan önceki 100.000 sermaye, 45 g dönemler oradan hizalı, yıllık üs (nokta sayısı − 1) seans. Birim test test_s61_portfoy.py (sabit fiyat, 504 seans, tek %10 pozisyon: yıllık −%0,01996, düşüş −%0,03992; eski kod −%0,00998 / −%0,01996 verip testi geçemiyor).
Aynı veri, aynı eşler (t'ler birebir aynı). Sağlam aday kümesi DEĞİŞMEDİ (3/3 tohum): haftalık taban 12 ay ort. altı, aylık taban 12 ay taban altı, aylık taban 12 ay ort. altı. 36 seçenekte aday sayısı değişen yok. Etki küçük: yıllık getiri 324 değerde değişti, tüm seçeneklerde en çok 0,048 puan (haftalık fincan 12 ay süre, faz 2, tohum 63: %2,38468 → %2,43242), üç adayda en çok 0,012 puan; düşüş aynı (1 Oca düzeltme, #33 yorum 8271968012: önce "±0,01" yazmıştım, yalnız tohum 61'e bakmıştım); 45 g payı haftalık 12 ay ort. altı 0,6151→0,6093, aylık 12 ay ort. altı 0,6247→0,6402. Haftalık 6 ay ort. altı 45 g şartını geçti ama t şartını yine geçmiyor (aday değil).

| seçenek | aday | t min..max | portföy yıllık % | en büyük düşüş % | 45 g artı payı (ort.) |
|---|---|---|---|---|---|
| haftalik taban 3a sure | 0/3 | 0,01..1,35 | 6,74/5,72/6,63 | -29,25/-28,26/-25,62 | 0,62 |
| haftalik taban 3a taban_alti | 0/3 | 0,85..2,37 | 6,83/5,49/6,69 | -20,35/-25,10/-24,02 | 0,60 |
| haftalik taban 3a ortalama_alti | 0/3 | 1,63..3,13 | 6,24/5,40/5,73 | -20,04/-22,87/-23,46 | 0,59 |
| haftalik taban 6a sure | 0/3 | -0,86..0,43 | 7,72/6,93/8,17 | -36,42/-42,17/-33,13 | 0,63 |
| haftalik taban 6a taban_alti | 0/3 | 0,31..1,45 | 8,30/6,73/8,21 | -33,03/-31,49/-29,67 | 0,62 |
| haftalik taban 6a ortalama_alti | 0/3 | 1,49..2,25 | 6,76/5,93/6,59 | -28,37/-28,57/-25,77 | 0,60 |
| haftalik taban 12a sure | 0/3 | 0,38..1,77 | 8,58/8,94/10,10 | -46,05/-45,29/-48,25 | 0,66 |
| haftalik taban 12a taban_alti | 0/3 | 1,46..2,32 | 9,97/6,94/10,59 | -36,23/-37,87/-31,30 | 0,64 |
| haftalik taban 12a ortalama_alti | 3/3 | 2,64..3,30 | 8,70/10,56/9,14 | -28,76/-25,38/-29,77 | 0,61 |
| haftalik fincan 3a sure | 0/3 | -2,62..0,31 | 0,65/0,74/0,30 | -5,84/-6,84/-8,44 | 0,28 |
| haftalik fincan 3a taban_alti | 0/3 | -2,06..0,27 | 0,58/0,39/0,26 | -6,49/-12,06/-8,89 | 0,26 |
| haftalik fincan 3a ortalama_alti | 0/3 | -1,28..1,15 | 0,61/0,54/0,25 | -5,69/-10,35/-9,22 | 0,26 |
| haftalik fincan 6a sure | 0/3 | -0,59..0,74 | 1,75/1,43/1,83 | -9,32/-8,04/-9,10 | 0,39 |
| haftalik fincan 6a taban_alti | 0/3 | -0,12..0,28 | 1,51/1,00/1,68 | -9,16/-9,48/-11,42 | 0,34 |
| haftalik fincan 6a ortalama_alti | 0/3 | 0,37..1,57 | 1,56/1,06/1,54 | -8,60/-8,37/-9,19 | 0,34 |
| haftalik fincan 12a sure | 0/3 | -1,98..-1,36 | 2,26/2,07/2,43 | -10,46/-19,56/-20,87 | 0,47 |
| haftalik fincan 12a taban_alti | 0/3 | -1,10..-0,71 | 2,19/1,48/2,17 | -8,70/-10,17/-13,21 | 0,42 |
| haftalik fincan 12a ortalama_alti | 0/3 | -0,09..1,36 | 2,15/1,13/1,88 | -8,86/-9,93/-10,64 | 0,37 |
| aylik taban 3a sure | 0/3 | 0,44..2,08 | 3,74/5,28/4,48 | -26,13/-20,92/-30,99 | 0,59 |
| aylik taban 3a taban_alti | 0/3 | 0,73..1,69 | 3,79/4,90/4,48 | -21,01/-21,79/-21,74 | 0,58 |
| aylik taban 3a ortalama_alti | 0/3 | 0,97..1,71 | 3,80/5,05/4,07 | -17,12/-19,91/-20,97 | 0,57 |
| aylik taban 6a sure | 0/3 | 0,35..2,33 | 8,69/8,36/6,71 | -29,73/-32,69/-36,83 | 0,64 |
| aylik taban 6a taban_alti | 0/3 | 0,67..2,44 | 7,69/8,44/6,63 | -24,07/-26,70/-29,72 | 0,62 |
| aylik taban 6a ortalama_alti | 0/3 | 1,69..2,53 | 7,36/7,71/6,93 | -19,45/-18,75/-20,28 | 0,62 |
| aylik taban 12a sure | 0/3 | 1,84..2,77 | 13,00/12,39/11,13 | -31,39/-21,01/-32,75 | 0,64 |
| aylik taban 12a taban_alti | 3/3 | 2,11..2,83 | 12,43/12,95/10,98 | -29,89/-19,91/-27,59 | 0,64 |
| aylik taban 12a ortalama_alti | 3/3 | 2,47..3,02 | 10,22/10,95/10,10 | -23,64/-22,37/-23,04 | 0,64 |
| aylik fincan 3a sure | 0/3 | 0,33..1,54 | 0,94/1,50/1,19 | -10,46/-12,64/-10,28 | 0,39 |
| aylik fincan 3a taban_alti | 0/3 | 0,85..2,39 | 0,82/1,62/1,23 | -10,46/-8,76/-10,28 | 0,38 |
| aylik fincan 3a ortalama_alti | 0/3 | 1,01..3,01 | 0,63/1,52/1,24 | -13,07/-8,41/-10,24 | 0,37 |
| aylik fincan 6a sure | 0/3 | 0,20..2,17 | 2,39/3,03/2,54 | -20,36/-16,36/-11,25 | 0,47 |
| aylik fincan 6a taban_alti | 0/3 | 0,59..2,53 | 1,89/2,69/2,39 | -15,36/-10,59/-10,57 | 0,45 |
| aylik fincan 6a ortalama_alti | 0/3 | 0,77..3,02 | 1,54/2,15/2,32 | -10,25/-9,13/-10,24 | 0,42 |
| aylik fincan 12a sure | 0/3 | -0,52..1,36 | 3,97/4,78/4,37 | -34,24/-36,20/-30,42 | 0,58 |
| aylik fincan 12a taban_alti | 0/3 | 0,55..2,18 | 3,40/4,45/4,27 | -21,42/-21,77/-16,03 | 0,55 |
| aylik fincan 12a ortalama_alti | 0/3 | 0,50..2,33 | 1,93/3,29/3,03 | -17,14/-13,03/-11,68 | 0,47 |
