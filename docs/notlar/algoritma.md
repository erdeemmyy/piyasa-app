# Algoritma araştırma ve test kolu (kol/algoritma)

Kural: kanıtlanmamış hiçbir kural motora girmez. Bu kol motor dosyalarını yalnızca okur; öneriler bu dalda ve bu notta kalır.

## Hedef (erdem, 12 Ara 2026)
ABD ve BIST için **ayrı ayrı** dip/tepe al-sat uyarısı veren bir algoritma bulmak. Her türlü parametre denenecek, motordaki
mevcut kuraldan geçmiş veride daha iyi olana kadar testler sürecek. İki piyasanın sonucu ayrı raporlanır.

## Yapılanlar (12 Ara 2026)
- Motor incelendi: dip/tepe tarafında mevcut olanlar
  - `dt_poz.py` kademeli pozisyon kuralı (tepe uyarısında azalt, dipte al). Motorun kendi sınaması: S&P 500 2001-2026,
    **%7,6 yıllık, en büyük düşüş −%49, Sharpe 0,50** (al-tut %6,6 / −%57 / 0,43). Kazancın tamamı 2001-2013'ten; 2014-2026'da al-tut biraz daha iyi.
  - Hisse dip/tepe modeli: sinyal sonrası fazla getiri tamamen piyasa zamanlaması, hisse seçimi değeri yok (ABD ve BIST).
  - BIST endeks modeli (`bist_kod`): "20 gün içinde dip" sinyali sonrası 60g +%6,9 (tüm günler +%0,8), tepe bölgesi sonrası −%2,5; yalnız 25 dönüm.
  - `tf_an.py` AL/BEKLE/ALMA puanı: kendi docstring'i "geçmişte sınanmış bir getiri beklentisi değildir" diyor. Sonraki hipotez adayı.
- Test altyapısı yazıldı: `engine/algoritma/`
  - `veri.py`: Yahoo'dan ABD (^GSPC 1990+, VIX, izleme listesi hisseleri) ve BIST (XU100 + bist_kod evreni, USD'ye çevrilmiş, bölünme hataları
    bist_kod/bist/veri.py ile temizlenmiş). Önbellek `engine/algoritma/veri/` depoya girmez.
  - `kurallar.py`: 8 kural ailesi, ~1.200 parametre kombinasyonu (RSI, Bollinger, ATR uzaklığı, zirveden düşüş + dönüş teyidi, nedensel zigzag,
    hacim doruğu, MACD dönüşü, VIX korku doruğu).
  - `degerlendir.py`: pozisyon kuralı olarak motorun `dt_poz.politika` fonksiyonu aynen kullanılır (kıyas adil olsun diye); sinyal t kapanışı,
    işlem t+1, %0,1 maliyet, nakit getirisi 0. Olay çalışması: sinyal sonrası 20/60/120 gün, hisselerde endekse göre.
  - `tara.py`: endeks taraması (kural × parametre × 4 politika, iki yarı ayrı), en iyi dip × en iyi tepe çaprazı, **yürüyen seçim**
    (her yıl yalnızca geçmişe bakarak en iyiyi seç, o yıl uygula: binlerce deneme arasından şanslıyı seçme yanılgısını ölçer), hisse olay taraması.
  - Sentetik veriyle uçtan uca çalıştı (ABD ~1 dk). Sentetik denemede yürüyen seçim al-tutu geçemedi: altyapı aşırı uydurmayı yakalıyor.

## "Daha iyi" ölçütü
- Endeks: yürüyen seçimin örneklem dışı Sharpe'ı tabandan yüksek **ve** en büyük düşüşü daha küçük, **iki yarıda da**.
  Taban ABD: dt_poz sınaması + al-tut. Taban BIST: bist_kod modelinin örneklem dışı sinyalleri (aynı politika ile yeniden hesaplanır).
- Hisse: dip sinyali sonrası 60g endekse göre getiri tüm günlerden yüksek, tepe sinyali sonrası düşük, iki yarıda da.

## Bekleyen işler
- **Gerçek veriyle ilk tam tur yapılmadı**: bu oturumun ağında Yahoo kapalı. Veri yolu kullanıcı kararını bekliyor
  (GitHub Actions'ta çalıştırma ya da Yahoo izinli ortam).
- Gece görevi: her gece tek hipotez seç, test et, sonucu bu dosyaya ekle. Kurulumu veri yolu netleşince.
- Sıradaki hipotezler: (1) tf_an AL/BEKLE/ALMA eşiklerinin (±15) getiri ayrıştırması, (2) wl_analyze sınıflarının (SWING LONG, ALIM BÖLGESİNDE,
  TEKNİK OLUMLU, İZLE, ZAYIF/BEKLE) sonraki 20/60 gün getirisi, (3) yeni formasyon.py'deki ikili dip ve TOBO (kol/koordinator dalında).

## Diğer kollara notlar
- Koordinatör: `engine/algoritma/` yalnız araştırma kodudur, run_all.sh'e eklenmemeli. `engine/algoritma/veri/` ve `sonuclar/*_sentetik_*` .gitignore'da.
- Motor kolları: dt_poz.py, bist_kod/sonuclar/oos_*.csv ve wl_list.py okunuyor; bunların biçimi değişirse bu nota yazın.
