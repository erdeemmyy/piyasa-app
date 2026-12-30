# Sınama 58 ön kaydı: teknoloji öncelikli sektör ve orta ölçek kırılım süzgeçleri (issue #32, ChatGPT 8225179613 / 8225406833 bağımsız tekrarı)

Yazıldı: 30 Ara 2026, sonuçlar görülmeden. Yalnız araştırma; canlı kural değişmez. Kod: `s58_teknoloji.py`.

## Evren
- **S&P 500 (ana):** o günkü üyeler (sp500_fiyat_durum, kurulum_u2_f0/f1/f2 birleşimi = her işlem günü), 1996-2026.
- **Orta ölçek vekili:** canli_havuz(_f1,_f2) içinde o gün S&P 500 üyesi OLMAYAN hisseler. Gerçek S&P 400 üyeliği elimizde yok; bu evren bugünkü
  liste (hayatta kalma yanlılığı) ve orta+küçük karışık. Ayrı raporlanır, sonuç zayıf kanıt sayılır.
- Kurulum: yalnız `canlı:Kırılım` (hacimli 20 g kırılım), canlı fiyat ≥ 5 $ ve 20 g işlem tutarı ≥ 20 milyon $ süzgeci (esle_aday.lik_maske).
- Hedef/stop: kurulumdaki canlı değerler (entry, stop, t1, t2), değişmeden.
- Sektör: SEC SIC kodundan 11 sektöre sabit eşleme (`sektor11`), sonuçlar görülmeden yazıldı. Teknoloji = SIC 3570-3579, 3660-3679, 3820-3829, 7370-7379.

## Giriş, ufuk, süzgeçler
- Taban: sinyalin ertesi açılışı (açılış stop altı ya da 1. hedef üstüyse işlem yok). Ufuk 10 ve 40 seans.
- **S1 daralma** (10 ve 40 seans): kırılımdan önceki 5 günün ort. (yüksek−düşük)/kapanış < önceki 15 günün. Bilgi sinyal gününde biliniyor.
- **S2 tutunma** (10 ve 40 seans): ertesi kapanış eski 20 g direncin (sinyalden önceki 20 gün en yüksek) üstünde. Ertesi günün kapanışı gerektiği için
  giriş İKİNCİ açılış; kıyas tabanı da gecikmeli (ertesi gün stop ya da 1. hedefe değen kurulum iki tarafta da atılır).
- Sonuç ölçüsü: ufuk içinde 1. hedef / 2. hedef / stop'a ilk değme (aynı mumda stop ve hedef → stop sayılır; sayısı raporlanır).
  İşlem getirisi: canlı çıkış kuralı (portfoy_mtm.yol: 1. hedefte yarı satış, stop, 2. hedefte devam/izleyen, süre sonu uzatma), ufuk = tutma süresi.

## Hesaplar (maliyet ve kaçan yükseliş AYRI)
- **500 $ tek pozisyon** (ChatGPT tanımı): giriş gününe göre sıralı, aynı gün göreli hacimde (hk) ilk tek hisse, pozisyon kapanmadan yenisi yok,
  kesirli adet, emir başına 1,50 $ + 10 bp (alış ve satış), nakitte faiz yok, Decimal (ROUND_HALF_EVEN). 3 sürüm: maliyetsiz (brüt), yalnız 10 bp, tam.
- **%1 riskli çok pozisyon** (portfoy_mtm.portfoy): her giriş günü göreli hacimde ilk 3, %1 risk, tek işlem ≤ %50, maliyet 0 / %0,2 / %0,4.
- **Maliyet etkisi** = brüt − net (aynı işlem listesi). **Kaçan yükseliş** = süzgecin attığı işlemlerin brüt ortalama getirisi ve sayısı, ayrıca
  süzgeçli ve süzgeçsiz brüt hesap farkı (maliyetsiz, yani yalnız seçim etkisi).

## Dönemler ve geçme ölçütü
- ESKİ 1996-2009, YENİ 2010-2026; ek bilgi 2013-2018 (ChatGPT dönemi, ölçüte girmez).
- Bir süzgeç bir bölümde (sektör × ufuk) ancak İKİ dönemde de şunların hepsini sağlarsa "geçti": 1. hedef isabeti yüksek, 2. hedef isabeti düşük değil,
  tabanın kazanan sayısının ≥ yarısı korunur, işlem başı brüt ortalama getiri yüksek, 500 $ tam maliyetli hesap sonu yüksek ve en büyük düşüş daha
  kötü değil, %1 riskli hesap %0,2 maliyette yıllık getiri yüksek ve %0,4'te (2× maliyet) de yüksek.
- Sayaç: 2 süzgeç × 2 ufuk × (Teknoloji, diğer 10 sektör, tüm S&P, orta ölçek vekili) = 52 sınama. Birincil: Teknoloji (4 sınama).
  Çoklu sınama düzeltmesi yapılmaz; 52'de 2-3 rastlantı geçişi beklenir, bu yüzden birincil dışındaki tek geçişler bulgu sayılmaz.
