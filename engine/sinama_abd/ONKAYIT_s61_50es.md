# Sınama 61 — 50 eşle yeniden ölçüm, ön kayıt (31 Ara 2026, sonuç görülmeden yazıldı)

Neden: 5 rastgele eşle aday kümesi eş çekilişine duyarlı çıktı (tohum 61-66: 5/4/2/2/4/2 aday; RAPOR_s61 9. bölüm). Genel Müdür onayı: "50 hisseyle yeniden ölç; yalnız sınama ayarı".
Uygulamaya / AL kuralına hiçbir şey eklenmez; karar erdem'in.

Değişen tek şey: her sinyal için aynı gün o günkü uygun S&P üyelerinden 5 yerine 50 rastgele eş (yerine koymadan; uygun üye 50'den azsa hepsi).
Aynı kalan: betik s61_uzun_taban.py (tanımlar ONKAYIT_s61.md), evren U2 (o günkü S&P 500, sinyal günü ≥ 1996-01-02), maliyet %0,4, ortak takvim,
sabit fiyat kopyası (girdi sha256 7aa7ad16…, koşudan koşuya yeniden indirme yok). U0 koşulmaz (hayatta kalma yanlılığı; bilgi bile değil).
Tohumlar: 61, 62, 63 (eş çekilişi). Portföy eş seçiminden bağımsızdır (tohumdan etkilenmez); 9 çıkış/vade seçeneğinin hepsinde ölçülür.

Karar (HAM değerlerle; yuvarlama yalnız gösterimde), bir seçenek bir tohumda "aday" ise üç fazın HEPSİNDE:
1. rastgele farkı (sinyal − 50 eşin ortalaması) > 0
2. yıl kümeli t ≥ 2
3. dört on yılın en az üçünde rastgele farkı > 0
4. portföy en büyük düşüşü ≥ SPY al-tut düşüşü (−55,2)
ve 5. portföy 45 günlük dönemlerde artı payı (artı sayısı / dönem sayısı), üç faz ortalaması ≥ 0,60.
Sağlam aday = üç tohumun üçünde de aday. Raporlanan: 36 seçeneğin (2 aralık × 2 tür taban/fincan × 3 vade × 3 çıkış) hepsi, her tohum ve faz için
ham t, rastgele farkı, on yıl artı sayısı, portföy yıllık/düşüş, 45 g payı, aday/değil; sonuç nasıl çıkarsa çıksın.
Ayrıca 5 eşli sonuçla (aynı veri, tohum 61-66) yan yana.

Ek (31 Ara 16:20 UTC, koşudan ÖNCE; #33 denetim isteği): eşler her olay için ayrı RNG ile çekilir: tohum + crc32("hisse|sinyal günü|tür|aralık|faz");
uygun üye listesi sıralanır. Böylece bir olay değişince diğer olayların eşleri kaymaz. (Önceki koşulardaki tek RNG akışı kaldırıldı.)
