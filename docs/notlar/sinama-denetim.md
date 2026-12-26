# Sınama denetimi (yalnız rapor, 22 Aralık 2026)

- İstek: erdem, "her fikir kötü, bizim algoritma hep iyi çıkıyor; testi mi değiştirsek". Tam rapor: `sinama-denetim-rapor.md`.
- Yapılan: `engine/sinama_denetim/` altındaki betikler (motor kodunu içe aktarır, hiçbir motor dosyası değişmedi), sonuçlar `sonuc/`.
- Sonuç: bizi kayıran hesap hatası bulunmadı; ama düzen 2 aylıkta +0,20R'lik gerçek bir üstünlüğü dağınık işarette %7-12, gerçekçi kümelenmiş işarette %0 geçiriyor. Eşit şartta canlı kural rakip girişlerin çoğundan ayırt edilemiyor; ayarda kullanılmamış hisselerde üstünlük yok.
- Bekleyen: erdem yeni sınama düzenini isterse Motor ABD kurar. Hiçbir şey yayına verilmedi; ChatGPT denetimi yok.
- Motor ABD'ye not (karar Genel Müdür ve erdem'de): sınama tabanı uygulamadaki kural değil (2 aylıkta formasyon, 20 milyon $ sınır); taban tek tarama başlangıç günüyle alınıyor; canlı sıralama kendi t ≥ 1,64 şartını geçmiyor (1,38).
- Yeniden koşmak için: kod ağacı `/tmp/ma` (kol/motor-abd), veri `/tmp/sd` (indir.py, sentetik.py). Sıra: havuz → d4 → d5 (faz 0/1/2) → d17, d6, d7, d11, d13, d16; sahte piyasa d15; kullanılmamış hisseler onar_u3 (u3b evreni) → d14; kilit testi test_kilit.py. Hesap float'tır, yalnız araştırma içindir; Decimal motorla farkı en çok 4e-14 (d1.py).
- 26 Aralık: ChatGPT'nin issue #28 bulguları düzeltildi (d6 kilidi portföyün içine alındı; d14 geçmişten silme kaldırıldı, seçim kaydı eklendi; d3 kümelenmiş işaret, d5 üç faz ve tek likidite şartı). Ana sonuç değişmedi, rakamlar raporun başındaki tabloda. Bölüm 8 kararı erdem'de.
- 26 Aralık, ikinci tur (8085400072): onar_u3 sınıflandırması hacme dokunmadan önce yapılıyor (3 hissede ilk tarih değişti, d14 getirileri aynı); d3 grupları yalnız geçmiş korelasyonla (2 aylık +0,20R %0 aynı, 2 haftalık +0,10R %32 → %0). Test: test_ileri.py.
