# "Opus 5.6 ile 7/24 otomatik trader" yazısındaki stratejilerin sınaması

23 Aralık 2026. Yalnız sınama; canlı kurala, uygulamaya, yayına dokunulmadı. Ölçütler sonuçtan önce yazıldı (ON_KAYIT.md, 7b3a385).

## Sonuç
- **Yazıda gerçek bir getiri ya da sınama sonucu yok.** Tek örnek "illustrative" (temsili) diye verilmiş; grafikler modelin kıyas puanları.
- **Yazının stratejilerinden bağlanacak bir şey çıkmadı.** Hiçbiri SPY'yi geçmedi.
- **Piyasa durumu ayrımı 2 haftalıkta işe yaramadı.** 2 aylıkta riski azaltıyor görünüyor, ama bizim hisse havuzunda getiriyi de neredeyse yarıya indiriyor. Bağlanmasını önermiyorum.
- **Devre kesici önerilmez.** 2 aylıkta son dönemde düşüşü azalttı ama getiriden götürdü; 1996-2009'da ikisini de kötüleştirdi.

Sayılar: yıllık getiri % / en büyük düşüş %. Üç başlangıç gününün ortalama hesabı (para üçe bölünüp üç ayrı günde başlatılmış gibi); tek hesapta düşüş daha büyük olur.
Hisse grubu aksi yazılmadıkça o günkü S&P 500 üyeleri (614 hisse, fiyatı bulunan batanlar dahil). Ertesi açılışta giriş, %0,2 maliyet.
SPY: 2010-2026 13,6/−33,7; 1996-2009 6,0/−55,2. Aynı hisseleri eşit tut: 2010-2026 13,5/−40,0 (Motor ABD baz hattı).

## 1. Mevcut kurallarımızın üstüne eklenince

| | 2 hafta 2010-26 | 2 hafta 1996-09 | 2 ay 2010-26 | 2 ay 1996-09 |
|---|---|---|---|---|
| Bugünkü kural | 1,5/−30,8 | 5,6/−25,7 | 6,3/−33,5 | 14,8/−25,2 |
| Yazının durum kapısı | 1,0/−27,3 | 4,3/−6,5 | 8,0/−17,9 | 11,0/−9,2 |
| + FOMC ve istihdam öncesi alım yok | 1,0/−25,1 | (ölçülmedi) | 7,4/−17,2 | (ölçülmedi) |
| Sağlık oranı (son 30 gün / uzun ortalama) | 1,2/−21,6 | 2,0/−16,2 | 5,6/−25,4 | 11,4/−14,9 |
| Devre kesici (−%2, −%4, −%6, oynaklık) | 1,5/−33,7 | 4,9/−22,4 | 4,9/−26,7 | 10,9/−27,5 |
| Kapı + sağlık + kesici | 1,2/−14,5 | 3,0/−6,5 | 6,9/−13,4 | 8,5/−9,1 |
| İşlem riskini yarıya indirmek | 0,7/−26,4 | 4,7/−13,5 | 7,3/−25,4 | 10,9/−20,3 |

- **Hiçbiri ön kayıtlı YARIYOR ölçütünü geçmedi.** Yazının adaylarında bugünkü kurala göre 2010-26 aylık farkın en yüksek t değeri 1,36 (yalnız hesap kaybı kuralları, 2 hafta).
- **Devre kesici:** 2 aylıkta 2010-26'da düşüşü 7 puan azaltıp yılda 1,4 puan götürdü. Aynı düşüşe yalnız pozisyon küçülterek inmek 7,1 getiri bırakıyordu (kesici 4,9).
  Kilit sonrası yeniden başlama 5 seans; 20 seansla da sonuç benzer (5,5/−23,4 ve 9,9/−29,1).
- **2 aylıkta durum kapısı** (ve onu içeren "kapı + sağlık + kesici") ön kayıtlı "riski düşürüyor" ölçütünü geçti. Bu yüzden sonradan üç kontrol ekledim:
  - Aynı kapıyı takvimde rastgele kaydırınca (300 kez) getiri/düşüş oranı 2010-26'da 288'inden, 1996-2009'da 300'ünden iyi. Kapı açıkken işlem başı 0,35 R, kapalıyken 0,20 R (t 1,85); eski dönemde 0,43 ve 0,28 (t 1,44).
  - Tek hesapla bakınca düşüş kazancı güvenilmez: üç başlangıç gününde −43, −22, −21 (kapısız −31, −31, −45). İlkinde daha kötü.
  - Bizim hisse havuzunda (bugün yaşayanlar, düzey şişik) 18,8/−34,5 → 10,5/−18,9; fark aleyhte (t −2,5). Rastgele kaydırmanın 87'sinden (2010-26) ve 67'sinden (1996-2009) iyi, 95 eşiği altında.
  - Karar: SINIRDA. Azalmanın büyük kısmı daha az işlem yapmaktan geliyor (kapı günlerin %32'sinde açık).

## 2. Yazının stratejileri tek başına

| Strateji | 2010-26 | 1996-09 | Ne bulundu |
|---|---|---|---|
| A sıkışma kırılımı | −1,7/−49,9 | −1,7/−41,6 | Sinyal o günkü hisselerden 5 günde %0,03 fazla getiriyor (t 1,1); maliyet yiyor. 100 rastgelenin 7'sinden iyi |
| A, yalnız izinli durumda | 0,1/−24,7 | −1,2/−22,6 | 200 rastgele kaydırmanın 158'inden iyi, yetersiz |
| B sektör ETF çiftleri | işlem yok denecek kadar az | işlem başı −%0,27 | Yazının şartı (72 saatten kısa yarı ömür) 5.472 pencerenin 11'inde tuttu. Şart 10 güne gevşeyince 841 işlem, yine zarar (son dönem −%0,15) |
| B kripto çiftleri | 0 işlem | veri yok | 628 pencerenin hiçbirinde şart tutmadı; gevşek şartla 65 işlem, −%0,29 |
| C vadeli/fonlama farkı | ölçülemedi | ölçülemedi | Fonlama geçmişine erişim yok |
| D bilanço sonrası devam | 4,5/−25,5 | 0,3/−26,5 | 100 rastgelenin 97'sinden iyi ama SPY'nin çok gerisinde; maliyet iki katına çıkınca 0,3 |
| D, yalnız oynaklık artışında | 2,2/−13,5 | −0,4/−23,3 | 5 günlük getiri +%0,93, diğer günlerde +%0,32 (t 2,9). Aynı günkü hisselere göre fark +%0,30 ve +%0,11 (t 1,7) |
| Masa (A+B+D, durum + sağlık) | −0,2/−5,5 | −1,0/−15,0 | Zamanın neredeyse tamamında nakitte |

D'de sınayıp yeni bulduğum tek şey: olumlu bilanço tepkisi, piyasa gerginken daha çok devam ediyor; iki dönemde de aynı yön. Tek başına portföy olarak yetmiyor (bilanço günleri 2004'ten beri var).
Bu üç stratejide boş nakde faiz sayılmadı; mevcut kuralların hesabında sayılıyor.

## 3. Yazının doğrulama kapılarından bizde eksik olanlar

| Kapı | 2 hafta | 2 ay | SPY |
|---|---|---|---|
| 45 günlük pencerelerin en az %70'i artıda (2010-26) | %56, kalır | %59, kalır | %79 |
| Maliyet iki katında (%0,4) da artı | −1,5, kalır | 5,8, geçer | |
| Diğer listeyle günlük ilişki 0,35 altı | 0,72, kalır | 0,72, kalır | |

- **Eklemeye değer üçü de.** Maliyeti %0,5'e kadar ölçüyorduk ama geçme şartı değildi. Pencere payı ve iki listenin ilişkisi hiç ölçü olmamıştı.
- 100 rastgele hisse stratejisinin hiçbiri %70 pencere şartını geçmedi; kapı rastgeleyi eliyor.
- **Yazıda eksik olan:** SPY kıyası. SPY kendisi pencere kapısını geçiyor; yani yalnız bu kapılarla "SPY tutmaktan kötü" bir yöntem geçebilir. Bizde bu kıyas var, kalmalı.
- 0,35 ilişki: 2 hafta ve 2 ay listeleri ayrı iki strateji değil, büyük ölçüde aynı bahis.
- Boşluk kuralı: bizde 2 hafta için 20, 2 ay için 120 işlem günü olmalı (en uzun tutuşun iki katı). Bu yalnız ayar seçilen sınamalarda gerekir.
- Kelly: 2 haftalıkta maliyet sonrası işlem başı ortalama 0,002 R (yaklaşık sıfır); Kelly hesabı bu listeye fiilen para ayırmaz.

## 4. Kendi aday fikirlerim (bağlanmaya hazır değil)
- **Boştaki parayı SPY'de tutmak** (önceden yazılıydı): 2 ay 2010-26 6,3 → 11,0/−36,1 (t 3,2); 2 hafta 1,5 → 4,9/−36,6 (t 2,8). 1996-2009'da 14,8 → 13,0 ve düşüş −58. Kazanç SPY'nin kendisinden geliyor, yine SPY'nin gerisinde.
- **Durum kapısı + boştaki para SPY'de, 2 ay** (sonradan denendi): 15,0/−35,0, SPY 13,6/−33,7; fark t 1,0, yani kanıt değil. 1996-2009 10,4/−55,9. İncelenmeye değer tek birleşim; ayrı ön kayıt ve bizim havuzda tekrar gerekir.
- **VIX kısa vadelinin üç aylığı aşması** tek başına kapı: yaramadı (2 ay 5,9, 2 hafta 1,0).
- **Bilanço sonrası + oynaklık artışı:** ileriye dönük kâğıt izleme adayı.
- **İşlem karnesi (sanal hesap):** işe yarar ama getiri için değil, ölçüm için. Üç alan yeter: girişteki piyasa durumu, planlanan ile gerçekleşen giriş fiyatı farkı, işlem içindeki en iyi/en kötü nokta. 2 haftalık maliyet iki katında eksiye döndüğü için fiyat farkını ölçmek önemli.

## Sınırlar
- Yazı 4 saatlik mum ve 4 saat-5 gün tutuş anlatıyor; 4 saatlik uzun geçmiş olmadığından günlük mumla sınandı. Yön verimliliği 0,30, "erken" 5 gün, sıkışma pencereleri benim seçimim. 0,20 ve 0,40 ile 2 ay sonucu benzer (7,5/−22,1 ve 7,2/−16,0).
- "Yatay" durum geri kalan günler olarak tanımlandı; bunların ancak %47'si dar yatay tanımına uyuyor.
- FOMC günleri bellekten, istihdam günleri kuralla; CPI takvimi yok. Bu yüzden o satır yalnız bilgi.
- Çıkmış S&P hisselerinin çoğunun fiyatı yok; düzeyler hâlâ iyimser.
- 11 aday × 2 liste ve 3 strateji denendi; tek tek olumlu görünen sayılar tesadüf olabilir.
- Hesap kontrolü: portföy kodum özellikler kapalıyken Motor ABD'nin portfoy_mtm'iyle birebir aynı eğriyi verdi (fark 0). Mevcut kural satırları baz hattı da tekrarladı (1,6/−30,6 ve 6,3/−33,5).
- Ön kayıttan sapma: bölüm 1'deki üç kontrol, bölüm 4'teki birleşim sonradan eklendi. FOMC satırı yalnız 2010-26.

Tekrar çalıştırma: SINAMA_ABD=<kol/motor-abd>/engine/sinama_abd CALISMA=<boş klasör>; hazirla.py, hazirla.py bilanco, canli_kapi.py, strateji.py, ek_g1.py, ek_u0.py. Sonuçlar sonuc_*.json.
