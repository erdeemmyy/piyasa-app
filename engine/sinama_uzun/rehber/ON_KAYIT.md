# Rehber puanı sınaması: ön kayıt

23 Aralık 2026, sonuçlara bakılmadan yazıldı. İstek: erdem'in "Uzun Vadeli Hisse Seçimi, Puanlama ve Eleme Rehberi" PDF'i. Yalnız sınama.

## Düzen
`../plan/` ile aynı: iki hisse grubu (bizim liste; o günkü S&P 500 üyeleri), Ocak 2011 – 18 Aralık 2026 ve 2017-2026, karar hafta sonu kapanışı, işlem ertesi açılış, %0,2 maliyet, 8 başlangıç haftası, dondurulmuş fiyat. Yalnız o gün dosyalanmış bilanço kullanılır.
SEC kayıtları eksik borç etiketleri için yeniden indirildi, 19 Aralık 2026'dan sonra dosyalananlar sınamada atılır. fs2, önceki rapordaki hâliyle aynıdır.

## Finans kurumları
SEC sektör kodu 6000-6499 ve 6700-6799 (6798 GYO hariç) bütün kollardan çıkarılır; taban ve eşit tut da aynı hisselerle yeniden koşulur.

## Rehber puanı (eşikler PDF'den, aralar doğrusal)
- **ROIC (%30):** 0,79 × faaliyet kârı (12 ay) / (özsermaye + borç − nakit). Bugün, 1 ve 2 yıl önceki değerlerin ortalaması (en az biri olmalı). Sermaye ≤ 0 ise kâr artıysa %20, eksiyse %0 sayılır; her yıl −%50 ile %100 arasına sıkıştırılır. Noktalar: 5→30, 10→60, 15→80, 20→100; 5 altı 0.
- **Serbest nakit (%25):** marj %60 (0→15, 5→45, 12→75, 20→100; eksi 0) + büyüme %40 (0→40, 8→70, 15→100; eksi 0). Büyüme: 3 yıllık bileşik; başlangıç ≤ 0 ya da yoksa yıllık. Bugünkü nakit eksiyse 0. Başlangıç ≤ 0 iken bugün artıysa büyüme tanımsız, yalnız marj sayılır.
- **Net borç/FAVÖK (%25):** net nakit 100; 0→99, 1→85, 2→65, 3,5→30, 6→0. FAVÖK ≤ 0: net nakit varsa 29, net borç varsa 0.
- **PEG (%20):** F/K (12 ay) / gerçekleşmiş hisse başı kâr büyümesi (3 yıllık bileşik; yoksa yıllık). 0→100, 1→90, 1,5→70, 2→45, 3→20; 3 üstü, zarar ya da eksi büyüme 0. Rehber *beklenen* büyüme istiyor; geçmiş tahmin verimiz yok.
- **Veto:** son iki 12 aylık nakit akışı eksi ya da net borç/FAVÖK > 4,5 (net borçluyken FAVÖK ≤ 0 dahil) → puan en çok 55.
- **Eksik veri 0 sayılmaz:** eksik parçanın ağırlığı diğerlerine dağıtılır; ROIC, nakit, borçtan en az ikisi yoksa puan yok. Borç etiketi 400 gün içinde yoksa: 12 aylık faiz gideri yoksa ya da gelirin %0,1'inden azsa borç 0, değilse borç **bilinmiyor**.

## Kollar (hepsi B düzeni: en yüksek 20, sırası 40 dışına düşen çıkar)
- T: fs2 (taban)
- 1a: rehber puanı, PEG'siz (birincil) · 1b: gerçekleşmiş büyümeli PEG'li
- 2: 0,5 × fs2 + 0,5 × rehber puanının yüzdeliği (PEG'siz)
- 3: fs2, kırmızı bayraklı hisse listeye giremez, bayrak yiyen çıkar
- 3A: aynı eleme canlı çekirdek kuralda (A düzeni; kıyası A tabanı)

**Kırmızı bayrak:** (i) nakit akışı iki yıl üst üste eksi, (ii) net borç/FAVÖK > 4,5, (iii) bölünmeye göre düzeltilmiş ağırlıklı hisse sayısı 3 yılda > %20 arttı. Verisi bilinmeyen bayrak yemez.

## Karar ölçütü
- **Geçti:** tabandan iki grupta ve iki dönemde de iyi, 2011-2026'da iki grupta da t ≥ 2.
- **Sınırda:** dört ölçümde de iyi ama t şartı yok.
- **Geçmedi:** kalan her şey.

## Kendi ekim: uyarı olarak işe yarar mı
Getiri kolundan ayrı. Her çeyrek sonunda bayraklı ve bayraksız hisselerin sonraki 12 ayda %40'tan çok düşme oranı ve ortalama getirisi; ayrıca rehberde 80 üstü ve 50 altı hisselerin sonraki 12 ay getirisi. Batanlar veride az olduğundan bayrağın yararı olduğundan küçük görünebilir. Uyarı "işe yarar" sayılır: iki grupta da büyük düşüş oranı bayraksızın en az 1,5 katıysa ve çeyrek bazlı fark t ≥ 2 (örtüşme için NW 4 gecikme).

## Bugünkü listeler
origin/main'deki Haftalık öneriler (`uzun_otuz.SECIM`) ve Ana liste (`longterm.json`), bugüne kadar dosyalanan bilançolarla. PEG'siz ve PEG'li puan, bayraklar; finans kurumu, zarar eden ve verisi olmayan ayrı yazılır.

## Sonuçlara bakmadan eklenen iki netleştirme (23 Aralık, veri kontrolünde)
- Hisse sayısı 3 yılda 10 kattan çok değişmiş görünüyorsa (dosyada bin/adet birimi karışmış, ör. GRMN) bilinmiyor sayılır.
- PEG'deki piyasa değeri, bilanço dosyalandıktan sonraki bölünmelerle düzeltilir (SITM gibi).
