# Boşluk bilgisi canlı kurala parametre olarak: ön kayıt (23 Aralık 2026, sonuçlar görülmeden yazıldı)

Yalnız sınama; canlı kural değişmez. Düzen Motor ABD Sınama 47/49 ile aynı: canlı 2 haftalık ve 2 aylık kural, ertesi açılışta giriş, %0,2 maliyet, 3 başlangıç günü ve ortalaması, U0 (bizim havuz, yukarı yanlı) ve U2 (o günkü S&P 500 üyeleri, tarafsız). Ana dönem 2010-2026; 1996-2009 kontrol. Tek seferde tek değişiklik.

## Tanımlar (yalnız kurulum günü kapanışına kadarki veri)
- Dolmamış yukarı boşluk: açılış, önceki kapanıştan en az 0,5 ATR yukarıda ve fiyat o günden beri önceki kapanışa hiç inmemiş. Son 60 gün. "Taban" = o önceki kapanış.
- Dolmamış aşağı boşluk: tersi, son 250 gün. "Tavan" = o önceki kapanış.

## Adaylar
- **S1 sıralama:** son 5 günde oluşmuş dolmamış yukarı boşluğu olan kurulumlar öne alınır; kendi içlerinde sıra yine hacim katı.
- **S2 eleme:** tabanı fiyatın en çok 2 ATR altında olan dolmamış yukarı boşluk varsa AL yok; sıradaki girer.
- **S3 yarım boy:** S2'deki durumda risk yarıya iner.
- **S4 stop:** taban fiyatın 0,5-3 ATR altındaysa stop tabanın 0,1 ATR altına konur (pozisyon boyu yeni stopa göre).
- **S5 hedef:** en yakın dolmamış aşağı boşluğun tavanı, fiyatın 1 ATR üstü ile canlı 2. hedef arasındaysa 2. hedef o tavan olur.
- **Kendi fikrim K1, erken çıkış:** son 5 günde oluşmuş boşlukla alınan hissede kapanış boşluğun tabanının altına inerse o kapanışta çıkılır (kırılım geri verildi).

## Karar
"Eklensin" demek için bir listede hepsi birden: 2010-2026'da 3 gün ortalaması U0'da ve U2'de boşluksuz kuraldan iyi, ikisinde de aylık fark NW t ≥ 1,64; ikisinde de 3 günün en az 2'sinde iyi; en büyük düşüş 3 puandan fazla kötüleşmez; 1996-2009'da iki havuzda da geri düşmez. S1 ve S2 için ek olarak rastgele işaretle (aynı ay, aynı sayı, 20 tekrar) p ≤ 0,05.
12 karşılaştırma iki havuzda yapılıyor; tek havuzda iyi çıkan "kanıt değil" yazılır. Baz hat Motor ABD'nin yayımlanan sayılarını (U0 8,8 ve 17,8; U2 1,5 ve 6,3) yaklaşık tutmazsa sonuç yorumlanmaz.
