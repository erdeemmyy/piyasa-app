# Sınama denetimi (yalnız rapor, 22 Aralık 2026)

- İstek: erdem, "her fikir kötü, bizim algoritma hep iyi çıkıyor; testi mi değiştirsek". Tam rapor: `sinama-denetim-rapor.md`.
- Yapılan: `engine/sinama_denetim/` altındaki betikler (motor kodunu içe aktarır, hiçbir motor dosyası değişmedi), sonuçlar `sonuc/`.
- Sonuç: bizi kayıran hesap hatası bulunmadı; ama düzen 2 aylıkta +0,20R'lik gerçek bir üstünlüğü yalnız %7-12 geçiriyor. Eşit şartta canlı kural rakip girişlerin çoğundan ayırt edilemiyor; ayarda kullanılmamış hisselerde üstünlük yok.
- Bekleyen: erdem yeni sınama düzenini isterse Motor ABD kurar. Hiçbir şey yayına verilmedi; ChatGPT denetimi yok.
- Motor ABD'ye not (karar Genel Müdür ve erdem'de): sınama tabanı uygulamadaki kural değil (2 aylıkta formasyon, 20 milyon $ sınır); taban tek tarama başlangıç günüyle alınıyor; canlı sıralama kendi t ≥ 1,64 şartını geçmiyor (1,38).
- Yeniden koşmak için: kod ağacı `/tmp/ma` (kol/motor-abd), veri `/tmp/sd` (indir.py, sentetik.py). Sıra: havuz → d4 → d5 → d12, d6, d7, d11, d13; sahte piyasa d15; temizleme d14. Hesap float'tır, yalnız araştırma içindir; Decimal motorla farkı en çok 4e-14 (d1.py).
