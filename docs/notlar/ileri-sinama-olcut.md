# 2 haftalık "20 gün + hedef ×2" ileri sınaması: önceden kayıtlı ölçütler (erdem onayı 20 Ara 2026 01:51 UTC, "Başlat")

Algoritma sınama kolu ve Motor ABD birlikte hazırladı (Motor ABD'nin girdisi: /mnt/project-files/motor-abd/ileri-izleme-algoritma-sinamaya.md). Onay erdem'de. Ölçütler sonuç görülmeden yazıldı. Onaydan sonra değiştirilmez; değişirse yeni tarih ve gerekçesiyle yazılır.

## Ne sınanıyor
- Canlı kural değişmez: 10 iş günü, hedef ×1, 1. hedefte yarısı satılır.
- Aday kural: 20 iş günü, hedefler ref'ten 2 kat uzak, trend filtresi yok.
  - 1. hedefte yarısı satılır, stop yerinde kalır.
  - 2. hedefte kapanış EMA20'nin üstündeyse izleyen stopa geçilir.
  - 20. günde kârdaysa stop bir kez girişe çekilir ve 20 gün daha tutulur.
  - Adım adım tanım: Motor ABD dosyası, bölüm 1 (portfoy_mtm.yol).
- Her AL sinyali iki çıkışla birden izlenir (eşleştirilmiş). İkisinde de giriş ertesi gün açılış, aynı stop, %0,2 gidiş-dönüş maliyet. Fark yalnız çıkıştan gelir.
- Gölge izlemeyi sanal hesap (paper.py) fiyatlardan yapar. Takip ekranı ve bildirimler değişmez. Sanal hesapta 4. hesap "2 haftalık 20g×2" açılır.

## Örneklem
- 19 Aralık 2026 ve sonrasında 2 haftalık listede ilk kez AL olan sinyaller. Daha önce açılmış kayıtlar sayılmaz.
- Birincil grup: her gün hacim sırasındaki ilk 3 AL (gerçek kullanım).

## Ölçüler
1. **Birincil:** işlem başına ΔR = R(aday) − R(canlı). Kapanan eşleşmiş işlemlerin ortalaması alınır. t değeri Newey-West ile hesaplanır, çünkü aynı günün sinyalleri birbirine bağlı.
2. **İkincil:** iki sanal hesabın getirisi, en büyük düşüşü ve aynı dönemde SPY.
3. **Risk raporu (erdem istedi), hedef ve gerçekleşen ayrı ayrı:**
   - işlem başına hedef risk ve gerçekleşen kayıp R'si;
   - açılış boşluğuyla stopu aşan zararların sayısı ve R'si;
   - hedef ve gerçekleşen oynaklık;
   - açık risk tavanı ve gerçekleşen açık risk.

## Süre
- 500 eşleşmiş kapanan işlem ya da 12 ay (18 Aralık 2027), hangisi önce gelirse. En erken 6 ay.
- Aylık ara rapor verilir; ara raporda karar verilmez.

## Karar ölçütleri
- **Adaya geçiş önerilir:** iki şart birlikte sağlanmalı:
  - ΔR için tek yönlü t ≥ 1,64;
  - aday hesabın en büyük düşüşü, canlı hesabınkinden en çok 5 puan derin.
- **Kanıt yetersiz, canlı kural kalır:** 0 ≤ t < 1,64.
- **Canlı kural kalır:** t < 0.
- **Güvenlik durdurması:** aylık bakışta ΔR t ≤ −2 çıkarsa ya da aday hesabın düşüşü %25'ten derin olursa izleme durur ve erdem'e bildirilir.
- Erken kazanç durdurması yoktur.
- Sonuç ne çıkarsa rakamlarıyla raporlanır. Karar erdem'indir.

## Tarihsel dayanak (1993-2026, ilk 3, %0,2 maliyet, 12.338 eşleşmiş işlem)
- ΔR ortalaması +0,103, std 0,867. Canlı kural 0,066R, aday 0,169R.
- Yarıyıl pencerelerinin %71'inde ΔR > 0. Kayan 6 aylık pencerelerde ΔR'nin %5'lik dilimi −0,152, %10'luk dilimi −0,120.
- Tarihteki fark gerçekse geçme olasılığı (güç): 150 işlemde ~%46, 284'te ~%64, 500'de ~%85.
- Fark aslında sıfırsa yanlışlıkla geçme olasılığı ~%5.
- Hesap: Motor ABD verisinden; Algoritma sınama kolu formülle kontrol etti (500 işlemde beklenen t 2,66).

## Sınırlar (önceden kabul)
- Tarihsel eşleşmeler, iki portföyün de nakit yetip aldığı işlemlerden oluşuyor; ileri sınama tüm ilk 3 sinyallerini kullanır.
- SPY 200/50 kuralı iki kurala da aynı uygulanır. Ayı döneminde AL gelmezse süre uzayabilir; 12 ay sınırı geçerli.
- Takip ekranındaki R kapanış girişlidir. Bu sınamanın R'si açılış girişlidir; ikisi birbirine eşit olmaz.
