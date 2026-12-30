# Sınama 59 ön kaydı (issue #33, 30 Ara 2026; sonuç görülmeden yazıldı)

Soru: ChatGPT'nin daralan taban kuralı (dal deney/chatgpt-saglam-olusum, 53f26b9a) mevcut canlı kuraldan iyi mi; ayarlanırsa nasıl?
Betik: s59_daralan_taban.py. Kural kodu birebir kopya; vektörel sürüm sentetik veride 2 hissede iki yönde de birebir eşleşti (fark 0), canlı koşuda her hisse/fazda ilk 25 adayda yeniden denetlenir.

Düzen (mevcut canlı kural sınamasıyla aynı): U0 (canlı havuz) ve U2 (o günkü S&P 500); 3 tarama fazı; canlı ≥5 $ ve 20 M$ işlem tutarı; canlı oynaklık/beta kapısı;
2 haftalık = günde ilk 3, %1 risk, 10 g; 2 aylık = 3 günde bir ilk 1, hedef ×1,5, 60 g, %2 (SPY<200&>50 %1), SPY<200&<50 AL yok; ertesi açılış; %0,2 maliyet; bono.
Mevcut havuz canlıdaki gibi kama/üçgen formasyon kurulumlarını İÇERİR (2 aylıkta canlı gibi dışarıda).

Seçenekler (6 seçenek × 2 liste × 2 evren = 24 karşılaştırma, her biri 3 fazda):
- yeni: #33 aynen (daralma sırası, hacim şartı yok)
- A: mevcut AL kuralı aynen, sıra daralma yüzdesine göre (aday elenmez)
- B: mevcut (1,3× hacimli kırılım) + daralma şartı (son 5 gün aralığı < önceki 15)
- yeni+hacim: #33 + kırılım günü hacmi ≥ 1,3× 20 g ortalama
- C: #33, daralma eşiği gevşek: son 5 gün aralığı < 1,2 × önceki 15 (tek eşik)
- K (kendi adayım): #33 kuralı, sıra hacim katına göre

Ölçüler: ANA 2010-26 / YAKIN 2017-26 / ESKİ 1996-2009 yıllık getiri ve en büyük düşüş; işlem sayısı; seçilen kurulumların isabeti (net %0,4 sonrası artı payı, 2010-26);
500 $ tek pozisyon hesabı (1,50 $ + 10 bp); mevcuta göre aylık fark NW t; kural 23 üç şartı:
Ş1 %0,4 maliyette ANA yıllık > 0 ve mevcuttan iyi; Ş2 45 günlük dönemlerin ≥ %70'i artı; Ş3 aynı seçeneğin iki listesi arasında aylık korelasyon < 0,7.
Karar kuralı: bir seçenek ancak iki evrende, üç fazın hepsinde mevcuttan iyi ve üç şartı geçerse "öneri" denir; aksi halde canlı kural değişmez. Yayın yok.
